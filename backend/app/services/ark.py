"""火山方舟（豆包）OpenAI 兼容接口封装。仅后端调用，绝不暴露给前端。"""
import json
import logging
from typing import Optional

from openai import OpenAI

from app.core.config import settings

logger = logging.getLogger("guorong.ark")

_client: Optional[OpenAI] = None


def get_client() -> OpenAI:
    global _client
    if _client is None:
        _client = OpenAI(
            api_key=settings.ARK_API_KEY,
            base_url=settings.ARK_BASE_URL,
            timeout=settings.ARK_TIMEOUT,
            max_retries=settings.ARK_MAX_RETRIES,
        )
    return _client


def is_configured() -> bool:
    return bool(settings.ARK_API_KEY and settings.ARK_MODEL)


def chat_json(system_prompt: str, user_prompt: str) -> dict:
    """调用大模型并要求返回 JSON。失败抛异常，由上层捕获。"""
    client = get_client()
    resp = client.chat.completions.create(
        model=settings.ARK_MODEL,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.7,
        response_format={"type": "json_object"},
    )
    content = resp.choices[0].message.content or "{}"
    return _safe_parse_json(content)


def _safe_parse_json(content: str) -> dict:
    content = content.strip()
    # 去除可能的 ```json 包裹
    if content.startswith("```"):
        content = content.strip("`")
        if content.lower().startswith("json"):
            content = content[4:]
    try:
        return json.loads(content)
    except json.JSONDecodeError:
        # 尝试截取第一个 { 到最后一个 }
        start = content.find("{")
        end = content.rfind("}")
        if start != -1 and end != -1 and end > start:
            try:
                return json.loads(content[start : end + 1])
            except json.JSONDecodeError:
                pass
        raise
