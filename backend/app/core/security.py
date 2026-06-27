import hashlib
import hmac
from datetime import datetime, timedelta, timezone
from typing import Optional

from jose import JWTError, jwt
from passlib.context import CryptContext

from app.core.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


def create_access_token(subject: str, role: str = "admin") -> str:
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.JWT_EXPIRE_MINUTES)
    payload = {"sub": subject, "role": role, "exp": expire}
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=settings.JWT_ALGORITHM)


def decode_access_token(token: str) -> Optional[dict]:
    try:
        return jwt.decode(
            token, settings.JWT_SECRET, algorithms=[settings.JWT_ALGORITHM]
        )
    except JWTError:
        return None


# ----- 报告 H5 访问 token（轻量 HMAC 签名，无需登录即可凭码查看） -----
def make_report_token(session_id: str) -> str:
    sig = hmac.new(
        settings.REPORT_TOKEN_SECRET.encode(),
        session_id.encode(),
        hashlib.sha256,
    ).hexdigest()[:16]
    return f"{session_id}.{sig}"


def verify_report_token(token: str) -> Optional[str]:
    try:
        session_id, sig = token.rsplit(".", 1)
    except ValueError:
        return None
    expected = hmac.new(
        settings.REPORT_TOKEN_SECRET.encode(),
        session_id.encode(),
        hashlib.sha256,
    ).hexdigest()[:16]
    if hmac.compare_digest(sig, expected):
        return session_id
    return None
