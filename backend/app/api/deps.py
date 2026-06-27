import time
from collections import defaultdict, deque
from typing import Deque, Dict

from fastapi import Depends, Header, HTTPException, status

from app.core.security import decode_access_token


def get_current_admin(authorization: str = Header(default="")) -> dict:
    """校验 Bearer JWT，返回 payload。"""
    if not authorization.lower().startswith("bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="缺少认证信息"
        )
    token = authorization[7:].strip()
    payload = decode_access_token(token)
    if not payload:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="登录已过期，请重新登录"
        )
    return payload


# ----- 简单内存限流（C 端防刷），单 worker 场景足够 -----
_buckets: Dict[str, Deque[float]] = defaultdict(deque)


def rate_limit(key: str, max_calls: int = 30, window: float = 60.0) -> None:
    now = time.time()
    bucket = _buckets[key]
    while bucket and now - bucket[0] > window:
        bucket.popleft()
    if len(bucket) >= max_calls:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS, detail="操作太频繁，请稍后再试"
        )
    bucket.append(now)
