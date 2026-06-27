from typing import Optional

from pydantic import BaseModel


class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    username: str
    role: str


class KnowledgeBase(BaseModel):
    title: str
    theme: str = ""
    content: str = ""
    source_file: str = ""


class KnowledgeCreate(KnowledgeBase):
    pass


class KnowledgeUpdate(BaseModel):
    title: Optional[str] = None
    theme: Optional[str] = None
    content: Optional[str] = None


class KnowledgeOut(KnowledgeBase):
    id: int

    model_config = {"from_attributes": True}


class DashboardStats(BaseModel):
    total_sessions: int
    completed_reports: int
    claimed: int
    funnel: dict
    quiz_popularity: list
