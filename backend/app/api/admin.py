"""B 端管理后台接口（JWT 鉴权）。"""
import io
import json

from fastapi import (
    APIRouter,
    Depends,
    HTTPException,
    Query,
    UploadFile,
)
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.api.deps import get_current_admin
from app.core.database import get_db
from app.core.security import create_access_token, verify_password
from app.models import (
    AdminUser,
    AnswerSession,
    KnowledgeBase,
    Question,
    QuizSet,
    WechatBinding,
)
from app.schemas.admin import (
    DashboardStats,
    KnowledgeCreate,
    KnowledgeOut,
    KnowledgeUpdate,
    LoginRequest,
    TokenResponse,
)
from app.schemas.quiz import (
    BulkImportPayload,
    QuestionCreate,
    QuestionOut,
    QuestionUpdate,
    QuizSetCreate,
    QuizSetDetail,
    QuizSetOut,
    QuizSetUpdate,
)

router = APIRouter(prefix="/api/admin", tags=["admin"])


# ===================== 鉴权 =====================
@router.post("/login", response_model=TokenResponse)
def login(body: LoginRequest, db: Session = Depends(get_db)):
    user = db.query(AdminUser).filter(AdminUser.username == body.username).first()
    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(status_code=401, detail="用户名或密码错误")
    token = create_access_token(subject=user.username, role=user.role)
    return TokenResponse(access_token=token, username=user.username, role=user.role)


# ===================== 套卷 CRUD =====================
@router.get("/quiz-sets", response_model=list[QuizSetOut])
def list_quiz_sets(_: dict = Depends(get_current_admin), db: Session = Depends(get_db)):
    return db.query(QuizSet).order_by(QuizSet.created_at.desc()).all()


@router.post("/quiz-sets", response_model=QuizSetOut)
def create_quiz_set(
    body: QuizSetCreate,
    _: dict = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    qs = QuizSet(**body.model_dump())
    db.add(qs)
    db.commit()
    db.refresh(qs)
    return qs


@router.get("/quiz-sets/{quiz_set_id}", response_model=QuizSetDetail)
def get_quiz_set(
    quiz_set_id: int,
    _: dict = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    qs = db.get(QuizSet, quiz_set_id)
    if not qs:
        raise HTTPException(status_code=404, detail="套卷不存在")
    return qs


@router.put("/quiz-sets/{quiz_set_id}", response_model=QuizSetOut)
def update_quiz_set(
    quiz_set_id: int,
    body: QuizSetUpdate,
    _: dict = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    qs = db.get(QuizSet, quiz_set_id)
    if not qs:
        raise HTTPException(status_code=404, detail="套卷不存在")
    for k, v in body.model_dump(exclude_unset=True).items():
        setattr(qs, k, v)
    db.commit()
    db.refresh(qs)
    return qs


@router.delete("/quiz-sets/{quiz_set_id}")
def delete_quiz_set(
    quiz_set_id: int,
    _: dict = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    qs = db.get(QuizSet, quiz_set_id)
    if not qs:
        raise HTTPException(status_code=404, detail="套卷不存在")
    db.delete(qs)
    db.commit()
    return {"ok": True}


# ===================== 题目 CRUD =====================
@router.post("/quiz-sets/{quiz_set_id}/questions", response_model=QuestionOut)
def add_question(
    quiz_set_id: int,
    body: QuestionCreate,
    _: dict = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    if not db.get(QuizSet, quiz_set_id):
        raise HTTPException(status_code=404, detail="套卷不存在")
    q = Question(quiz_set_id=quiz_set_id, **body.model_dump())
    db.add(q)
    db.commit()
    db.refresh(q)
    return q


@router.put("/questions/{question_id}", response_model=QuestionOut)
def update_question(
    question_id: int,
    body: QuestionUpdate,
    _: dict = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    q = db.get(Question, question_id)
    if not q:
        raise HTTPException(status_code=404, detail="题目不存在")
    for k, v in body.model_dump(exclude_unset=True).items():
        setattr(q, k, v)
    db.commit()
    db.refresh(q)
    return q


@router.delete("/questions/{question_id}")
def delete_question(
    question_id: int,
    _: dict = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    q = db.get(Question, question_id)
    if not q:
        raise HTTPException(status_code=404, detail="题目不存在")
    db.delete(q)
    db.commit()
    return {"ok": True}


# ===================== 批量导入 =====================
@router.post("/quiz-sets/import", response_model=QuizSetDetail)
def import_quiz_set(
    body: BulkImportPayload,
    _: dict = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """从 JSON 一次性导入整套题。"""
    qs = QuizSet(**body.quiz_set.model_dump())
    db.add(qs)
    db.flush()
    for idx, q in enumerate(body.questions):
        data = q.model_dump()
        if not data.get("order"):
            data["order"] = idx + 1
        db.add(Question(quiz_set_id=qs.id, **data))
    db.commit()
    db.refresh(qs)
    return qs


@router.post("/quiz-sets/import-excel", response_model=QuizSetDetail)
async def import_quiz_set_excel(
    file: UploadFile,
    title: str = Query("导入套卷"),
    theme: str = Query(""),
    _: dict = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """从 Excel 导入。列：order,type,title,content_json,options_json,correct_answer,dimension_tags_json"""
    try:
        from openpyxl import load_workbook
    except ImportError:
        raise HTTPException(status_code=500, detail="服务器缺少 openpyxl")

    raw = await file.read()
    wb = load_workbook(io.BytesIO(raw), read_only=True)
    ws = wb.active
    rows = list(ws.iter_rows(values_only=True))
    if not rows:
        raise HTTPException(status_code=400, detail="Excel 为空")
    header = [str(h).strip() if h else "" for h in rows[0]]

    def col(row, name, default=None):
        if name in header:
            return row[header.index(name)]
        return default

    def parse_json(val, default):
        if val in (None, ""):
            return default
        if isinstance(val, (dict, list)):
            return val
        try:
            return json.loads(val)
        except Exception:
            return default

    qs = QuizSet(title=title, theme=theme, is_published=False, scoring_config={})
    db.add(qs)
    db.flush()
    for i, row in enumerate(rows[1:], start=1):
        if all(c is None for c in row):
            continue
        db.add(
            Question(
                quiz_set_id=qs.id,
                order=int(col(row, "order", i) or i),
                type=str(col(row, "type", "text_choice") or "text_choice"),
                title=str(col(row, "title", "") or ""),
                content=parse_json(col(row, "content_json"), {}),
                options=parse_json(col(row, "options_json"), []),
                correct_answer=col(row, "correct_answer"),
                dimension_tags=parse_json(col(row, "dimension_tags_json"), []),
            )
        )
    db.commit()
    db.refresh(qs)
    return qs


# ===================== 知识库 =====================
@router.get("/knowledge", response_model=list[KnowledgeOut])
def list_knowledge(
    _: dict = Depends(get_current_admin), db: Session = Depends(get_db)
):
    return db.query(KnowledgeBase).order_by(KnowledgeBase.created_at.desc()).all()


@router.post("/knowledge", response_model=KnowledgeOut)
def create_knowledge(
    body: KnowledgeCreate,
    _: dict = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    kb = KnowledgeBase(**body.model_dump())
    db.add(kb)
    db.commit()
    db.refresh(kb)
    return kb


@router.put("/knowledge/{kb_id}", response_model=KnowledgeOut)
def update_knowledge(
    kb_id: int,
    body: KnowledgeUpdate,
    _: dict = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    kb = db.get(KnowledgeBase, kb_id)
    if not kb:
        raise HTTPException(status_code=404, detail="知识库条目不存在")
    for k, v in body.model_dump(exclude_unset=True).items():
        setattr(kb, k, v)
    db.commit()
    db.refresh(kb)
    return kb


@router.delete("/knowledge/{kb_id}")
def delete_knowledge(
    kb_id: int, _: dict = Depends(get_current_admin), db: Session = Depends(get_db)
):
    kb = db.get(KnowledgeBase, kb_id)
    if not kb:
        raise HTTPException(status_code=404, detail="知识库条目不存在")
    db.delete(kb)
    db.commit()
    return {"ok": True}


@router.post("/knowledge/upload", response_model=KnowledgeOut)
async def upload_knowledge_file(
    file: UploadFile,
    theme: str = Query(""),
    title: str = Query(""),
    _: dict = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    raw = await file.read()
    text = raw.decode("utf-8", errors="ignore")
    kb = KnowledgeBase(
        title=title or file.filename or "未命名文档",
        theme=theme,
        content=text,
        source_file=file.filename or "",
    )
    db.add(kb)
    db.commit()
    db.refresh(kb)
    return kb


# ===================== 答题情况 / 看板 =====================
@router.get("/sessions")
def list_sessions(
    status: str | None = Query(None),
    quiz_set_id: int | None = Query(None),
    limit: int = Query(50, le=200),
    offset: int = Query(0),
    _: dict = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    q = db.query(AnswerSession)
    if status:
        q = q.filter(AnswerSession.status == status)
    if quiz_set_id:
        q = q.filter(AnswerSession.quiz_set_id == quiz_set_id)
    total = q.count()
    items = (
        q.order_by(AnswerSession.created_at.desc()).offset(offset).limit(limit).all()
    )
    claimed_ids = {
        b.session_id
        for b in db.query(WechatBinding.session_id).all()
    }
    return {
        "total": total,
        "items": [
            {
                "id": s.id,
                "quiz_set_id": s.quiz_set_id,
                "child_nickname": s.child_nickname,
                "child_age": s.child_age,
                "gender": s.gender,
                "status": s.status,
                "claimed": s.id in claimed_ids,
                "created_at": s.created_at,
            }
            for s in items
        ],
    }


@router.get("/sessions/{session_id}")
def get_session_detail(
    session_id: str,
    _: dict = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    s = db.get(AnswerSession, session_id)
    if not s:
        raise HTTPException(status_code=404, detail="会话不存在")
    quiz = db.get(QuizSet, s.quiz_set_id)
    binding = (
        db.query(WechatBinding).filter(WechatBinding.session_id == session_id).first()
    )
    return {
        "id": s.id,
        "quiz_title": quiz.title if quiz else "",
        "quiz_theme": quiz.theme if quiz else "",
        "child_nickname": s.child_nickname,
        "child_age": s.child_age,
        "gender": s.gender,
        "status": s.status,
        "raw_answers": s.raw_answers,
        "dimension_scores": s.dimension_scores,
        "report": s.report,
        "error_message": s.error_message,
        "claimed": binding is not None,
        "claimed_at": binding.claimed_at if binding else None,
        "created_at": s.created_at,
        "report_generated_at": s.report_generated_at,
    }


@router.get("/dashboard", response_model=DashboardStats)
def dashboard(_: dict = Depends(get_current_admin), db: Session = Depends(get_db)):
    total = db.query(func.count(AnswerSession.id)).scalar() or 0
    completed = (
        db.query(func.count(AnswerSession.id))
        .filter(AnswerSession.status.in_(["report_ready", "claimed"]))
        .scalar()
        or 0
    )
    claimed = (
        db.query(func.count(AnswerSession.id))
        .filter(AnswerSession.status == "claimed")
        .scalar()
        or 0
    )
    started = total
    funnel = {
        "started": started,
        "report_ready": completed,
        "claimed": claimed,
    }
    popularity = (
        db.query(
            QuizSet.title, func.count(AnswerSession.id).label("cnt")
        )
        .join(AnswerSession, AnswerSession.quiz_set_id == QuizSet.id)
        .group_by(QuizSet.id)
        .order_by(func.count(AnswerSession.id).desc())
        .all()
    )
    return DashboardStats(
        total_sessions=total,
        completed_reports=completed,
        claimed=claimed,
        funnel=funnel,
        quiz_popularity=[{"title": t, "count": c} for t, c in popularity],
    )
