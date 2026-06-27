from datetime import datetime
from typing import Any, List, Optional

from pydantic import BaseModel, Field


class AnswerItem(BaseModel):
    """单题作答。
    - choice 题：selected_keys 为选中的选项 key 列表
    - html_animation / html_embed：payload + dimension_scores 来自 postMessage
    """

    question_id: int
    selected_keys: List[str] = Field(default_factory=list)
    payload: dict = Field(default_factory=dict)
    dimension_scores: dict = Field(default_factory=dict)


class SessionStartRequest(BaseModel):
    quiz_set_id: int
    child_nickname: str = ""
    child_age: int = 0
    gender: str = ""


class SessionStartResponse(BaseModel):
    session_id: str


class SessionSubmitRequest(BaseModel):
    answers: List[AnswerItem]


class SessionStatusResponse(BaseModel):
    session_id: str
    status: str
    error_message: Optional[str] = None


class SessionOut(BaseModel):
    id: str
    quiz_set_id: int
    child_nickname: str
    child_age: int
    gender: str
    status: str
    dimension_scores: dict
    report: Optional[dict] = None
    error_message: Optional[str] = None
    created_at: datetime
    report_generated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class ResultGuideResponse(BaseModel):
    """C 端结果引导页所需信息。"""

    session_id: str
    status: str
    qrcode_url: str
    claim_hint: str
