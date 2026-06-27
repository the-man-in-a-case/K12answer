"""C 端答题会话：开始 / 提交 / 查询状态 / 结果引导 / 报告查看。"""
from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request
from sqlalchemy.orm import Session

from app.api.deps import rate_limit
from app.core.config import settings
from app.core.database import get_db
from app.core.security import make_report_token, verify_report_token
from app.models import AnswerSession, Question, QuizSet
from app.schemas.session import (
    ResultGuideResponse,
    SessionStartRequest,
    SessionStartResponse,
    SessionStatusResponse,
    SessionSubmitRequest,
)
from app.services import scoring
from app.services.report import generate_report_for_session
from app.services.shortcode import generate_session_id

router = APIRouter(prefix="/api/session", tags=["session"])


@router.post("/start", response_model=SessionStartResponse)
def start_session(
    body: SessionStartRequest, request: Request, db: Session = Depends(get_db)
):
    rate_limit(f"start:{request.client.host if request.client else 'x'}", 20, 60)
    quiz = db.get(QuizSet, body.quiz_set_id)
    if not quiz or not quiz.is_published:
        raise HTTPException(status_code=404, detail="测验不存在或未发布")
    sid = generate_session_id(db)
    session = AnswerSession(
        id=sid,
        quiz_set_id=body.quiz_set_id,
        child_nickname=body.child_nickname[:50],
        child_age=body.child_age,
        gender=body.gender[:10],
        status="answering",
        raw_answers=[],
        dimension_scores={},
    )
    db.add(session)
    db.commit()
    return SessionStartResponse(session_id=sid)


@router.post("/{session_id}/submit", response_model=SessionStatusResponse)
def submit_session(
    session_id: str,
    body: SessionSubmitRequest,
    background: BackgroundTasks,
    request: Request,
    db: Session = Depends(get_db),
):
    rate_limit(f"submit:{request.client.host if request.client else 'x'}", 20, 60)
    session = db.get(AnswerSession, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="会话不存在")
    if session.status in ("scoring", "report_ready", "claimed"):
        return SessionStatusResponse(
            session_id=session_id, status=session.status
        )

    quiz = db.get(QuizSet, session.quiz_set_id)
    questions = (
        db.query(Question).filter(Question.quiz_set_id == session.quiz_set_id).all()
    )

    raw_answers = [a.model_dump() for a in body.answers]
    scores = scoring.compute_dimension_scores(quiz, questions, raw_answers)

    session.raw_answers = raw_answers
    session.dimension_scores = scores
    session.status = "scoring"
    db.commit()

    # 后台异步生成报告（不阻塞响应，2G 内存友好）
    background.add_task(generate_report_for_session, session_id)

    return SessionStatusResponse(session_id=session_id, status="scoring")


@router.get("/{session_id}/status", response_model=SessionStatusResponse)
def session_status(session_id: str, db: Session = Depends(get_db)):
    session = db.get(AnswerSession, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="会话不存在")
    return SessionStatusResponse(
        session_id=session_id,
        status=session.status,
        error_message=session.error_message,
    )


@router.get("/{session_id}/guide", response_model=ResultGuideResponse)
def result_guide(session_id: str, db: Session = Depends(get_db)):
    """结果引导页：二维码 + 答题 ID + 引导文案。"""
    session = db.get(AnswerSession, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="会话不存在")
    hint = (
        f"扫码加果绒的微信，把神秘代码 {session_id} 发给它，"
        "就能拿到专属于宝贝的成长报告啦！"
    )
    return ResultGuideResponse(
        session_id=session_id,
        status=session.status,
        qrcode_url=settings.WECHAT_QRCODE_URL,
        claim_hint=hint,
    )


@router.get("/report/{token}")
def view_report(token: str, db: Session = Depends(get_db)):
    """凭报告 token 查看完整报告（公众号返回的 H5 链接调用）。"""
    session_id = verify_report_token(token)
    if not session_id:
        raise HTTPException(status_code=403, detail="链接无效")
    session = db.get(AnswerSession, session_id)
    if not session:
        raise HTTPException(status_code=404, detail="报告不存在")
    if session.status not in ("report_ready", "claimed"):
        raise HTTPException(status_code=425, detail="报告尚未生成完成")
    quiz = db.get(QuizSet, session.quiz_set_id)
    return {
        "session_id": session.id,
        "child_nickname": session.child_nickname,
        "child_age": session.child_age,
        "gender": session.gender,
        "quiz_title": quiz.title if quiz else "",
        "quiz_theme": quiz.theme if quiz else "",
        "report": session.report,
    }


def issue_report_token(session_id: str) -> str:
    return make_report_token(session_id)
