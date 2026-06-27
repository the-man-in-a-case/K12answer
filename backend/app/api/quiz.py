"""C 端公开接口：获取套卷与题目（脱敏）。"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.models import QuizSet
from app.schemas.quiz import QuizSetPublic

router = APIRouter(prefix="/api/quiz", tags=["quiz-public"])


@router.get("/published", response_model=list[QuizSetPublic])
def list_published(db: Session = Depends(get_db)):
    sets = (
        db.query(QuizSet)
        .filter(QuizSet.is_published == True)  # noqa: E712
        .order_by(QuizSet.created_at.desc())
        .all()
    )
    return sets


@router.get("/{quiz_set_id}", response_model=QuizSetPublic)
def get_quiz(quiz_set_id: int, db: Session = Depends(get_db)):
    quiz = db.get(QuizSet, quiz_set_id)
    if not quiz or not quiz.is_published:
        raise HTTPException(status_code=404, detail="测验不存在或未发布")
    return quiz
