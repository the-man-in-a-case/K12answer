from datetime import datetime, timezone

from sqlalchemy import (
    JSON,
    Boolean,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


def _now() -> datetime:
    return datetime.now(timezone.utc)


class QuizSet(Base):
    """题库套卷。"""

    __tablename__ = "quiz_set"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(200), nullable=False)
    theme: Mapped[str] = mapped_column(String(100), default="")  # 逻辑思维/创造力/编程潜质
    description: Mapped[str] = mapped_column(Text, default="")
    cover_image: Mapped[str] = mapped_column(String(500), default="")
    age_min: Mapped[int] = mapped_column(Integer, default=3)
    age_max: Mapped[int] = mapped_column(Integer, default=12)
    # JSON：定义维度与算分规则，见 services/scoring.py
    scoring_config: Mapped[dict] = mapped_column(JSON, default=dict)
    is_published: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=_now)

    questions: Mapped[list["Question"]] = relationship(
        back_populates="quiz_set",
        cascade="all, delete-orphan",
        order_by="Question.order",
    )


class Question(Base):
    """题目。type: text_choice / image_choice / html_animation / html_embed"""

    __tablename__ = "question"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    quiz_set_id: Mapped[int] = mapped_column(
        ForeignKey("quiz_set.id", ondelete="CASCADE"), index=True
    )
    order: Mapped[int] = mapped_column(Integer, default=0)
    type: Mapped[str] = mapped_column(String(30), default="text_choice")
    title: Mapped[str] = mapped_column(Text, default="")
    # content: {text, image_url, html, ...}
    content: Mapped[dict] = mapped_column(JSON, default=dict)
    # options: [{key,label,media,dimension_scores:{dim:val},...}]
    options: Mapped[list] = mapped_column(JSON, default=list)
    correct_answer: Mapped[str | None] = mapped_column(String(200), nullable=True)
    dimension_tags: Mapped[list] = mapped_column(JSON, default=list)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=_now)

    quiz_set: Mapped["QuizSet"] = relationship(back_populates="questions")


class AnswerSession(Base):
    """答题会话。id 为 6 位短码（公众号查询码）。"""

    __tablename__ = "answer_session"

    id: Mapped[str] = mapped_column(String(12), primary_key=True)  # 如 GR-8F3K2
    quiz_set_id: Mapped[int] = mapped_column(ForeignKey("quiz_set.id"), index=True)
    child_nickname: Mapped[str] = mapped_column(String(50), default="")
    child_age: Mapped[int] = mapped_column(Integer, default=0)
    gender: Mapped[str] = mapped_column(String(10), default="")  # boy/girl/other
    raw_answers: Mapped[list] = mapped_column(JSON, default=list)
    dimension_scores: Mapped[dict] = mapped_column(JSON, default=dict)
    # answering / scoring / report_ready / claimed
    status: Mapped[str] = mapped_column(String(20), default="answering", index=True)
    report: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    error_message: Mapped[str | None] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=_now)
    report_generated_at: Mapped[datetime | None] = mapped_column(
        DateTime, nullable=True
    )


class KnowledgeBase(Base):
    """学习知识库，供报告生成 RAG 检索。"""

    __tablename__ = "knowledge_base"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    title: Mapped[str] = mapped_column(String(200), default="")
    theme: Mapped[str] = mapped_column(String(100), default="", index=True)
    content: Mapped[str] = mapped_column(Text, default="")
    source_file: Mapped[str] = mapped_column(String(500), default="")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=_now)


class WechatBinding(Base):
    """公众号绑定记录：哪个微信用户领取了哪份报告。"""

    __tablename__ = "wechat_binding"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    session_id: Mapped[str] = mapped_column(
        ForeignKey("answer_session.id"), index=True
    )
    openid: Mapped[str] = mapped_column(String(100), index=True)
    claimed_at: Mapped[datetime] = mapped_column(DateTime, default=_now)


class AdminUser(Base):
    __tablename__ = "admin_user"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(50), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(String(200))
    role: Mapped[str] = mapped_column(String(20), default="admin")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=_now)
