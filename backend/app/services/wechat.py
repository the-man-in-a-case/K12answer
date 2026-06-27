"""微信公众号服务：签名校验、消息解析与被动回复 XML 构造。"""
import hashlib
import re
import time
from typing import Optional

from app.core.config import settings


def check_signature(signature: str, timestamp: str, nonce: str) -> bool:
    """公众号服务器配置 GET 校验。"""
    token = settings.WECHAT_TOKEN
    arr = sorted([token, timestamp, nonce])
    s = "".join(arr)
    digest = hashlib.sha1(s.encode("utf-8")).hexdigest()
    return digest == signature


def parse_message(xml_body: str) -> dict:
    """极简 XML 解析（公众号消息字段有限，避免引入额外依赖）。"""
    fields = {}
    for tag in (
        "ToUserName",
        "FromUserName",
        "CreateTime",
        "MsgType",
        "Content",
        "Event",
        "EventKey",
        "MsgId",
    ):
        m = re.search(
            rf"<{tag}>(?:<!\[CDATA\[)?(.*?)(?:\]\]>)?</{tag}>",
            xml_body,
            re.DOTALL,
        )
        if m:
            fields[tag] = m.group(1).strip()
    return fields


def build_text_reply(to_user: str, from_user: str, content: str) -> str:
    """构造被动回复文本消息 XML。to/from 相对公众号视角需互换。"""
    return (
        "<xml>"
        f"<ToUserName><![CDATA[{to_user}]]></ToUserName>"
        f"<FromUserName><![CDATA[{from_user}]]></FromUserName>"
        f"<CreateTime>{int(time.time())}</CreateTime>"
        "<MsgType><![CDATA[text]]></MsgType>"
        f"<Content><![CDATA[{content}]]></Content>"
        "</xml>"
    )


# ----- 业务文案（果绒口吻） -----
WELCOME_TEXT = (
    "嗨～我是果绒！🌼\n"
    "欢迎来到果绒成长小屋～\n"
    "把你做测验后拿到的神秘代码（像 GR-8F3K2 这样）发给我，\n"
    "我就把宝贝的专属成长报告送给你啦！💝"
)

CODE_PATTERN = re.compile(r"\bGR-[A-Z0-9]{5,7}\b", re.IGNORECASE)


def extract_code(content: str) -> Optional[str]:
    if not content:
        return None
    m = CODE_PATTERN.search(content.strip())
    return m.group(0).upper() if m else None
