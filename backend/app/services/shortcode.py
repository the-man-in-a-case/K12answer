import secrets

from sqlalchemy.orm import Session

from app.models import AnswerSession

# 避免易混字符 0/O/I/1
_ALPHABET = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"


def _random_code(length: int = 5) -> str:
    return "".join(secrets.choice(_ALPHABET) for _ in range(length))


def generate_session_id(db: Session, prefix: str = "GR") -> str:
    """生成唯一短码，形如 GR-8F3K2。"""
    for _ in range(20):
        candidate = f"{prefix}-{_random_code(5)}"
        exists = db.get(AnswerSession, candidate)
        if not exists:
            return candidate
    # 极端碰撞兜底：加长
    return f"{prefix}-{_random_code(7)}"
