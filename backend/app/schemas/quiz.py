from datetime import datetime
from typing import Any, List, Optional

from pydantic import BaseModel, Field


class QuestionBase(BaseModel):
    order: int = 0
    type: str = "text_choice"
    title: str = ""
    content: dict = Field(default_factory=dict)
    options: list = Field(default_factory=list)
    correct_answer: Optional[str] = None
    dimension_tags: list = Field(default_factory=list)


class QuestionCreate(QuestionBase):
    pass


class QuestionUpdate(BaseModel):
    order: Optional[int] = None
    type: Optional[str] = None
    title: Optional[str] = None
    content: Optional[dict] = None
    options: Optional[list] = None
    correct_answer: Optional[str] = None
    dimension_tags: Optional[list] = None


class QuestionOut(QuestionBase):
    id: int
    quiz_set_id: int

    model_config = {"from_attributes": True}


class QuestionPublic(BaseModel):
    """C 端答题用：不暴露 correct_answer 与维度分值细节给前端可见的逻辑。
    （仍下发 options，但前端只需展示，评分在后端。）"""

    id: int
    order: int
    type: str
    title: str
    content: dict
    options: list

    model_config = {"from_attributes": True}


class QuizSetBase(BaseModel):
    title: str
    theme: str = ""
    description: str = ""
    cover_image: str = ""
    age_min: int = 3
    age_max: int = 12
    scoring_config: dict = Field(default_factory=dict)
    is_published: bool = False


class QuizSetCreate(QuizSetBase):
    pass


class QuizSetUpdate(BaseModel):
    title: Optional[str] = None
    theme: Optional[str] = None
    description: Optional[str] = None
    cover_image: Optional[str] = None
    age_min: Optional[int] = None
    age_max: Optional[int] = None
    scoring_config: Optional[dict] = None
    is_published: Optional[bool] = None


class QuizSetOut(QuizSetBase):
    id: int
    created_at: datetime

    model_config = {"from_attributes": True}


class QuizSetDetail(QuizSetOut):
    questions: List[QuestionOut] = Field(default_factory=list)


class QuizSetPublic(BaseModel):
    """C 端获取套卷 + 题目（脱敏）。"""

    id: int
    title: str
    theme: str
    description: str
    cover_image: str
    age_min: int
    age_max: int
    questions: List[QuestionPublic]

    model_config = {"from_attributes": True}


class BulkImportQuestion(QuestionBase):
    pass


class BulkImportPayload(BaseModel):
    quiz_set: QuizSetBase
    questions: List[BulkImportQuestion]
