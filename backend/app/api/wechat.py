"""微信公众号回调：服务器配置校验 + 消息事件处理。"""
import logging

from fastapi import APIRouter, Depends, Request, Response
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import get_db
from app.core.security import make_report_token
from app.models import AnswerSession, WechatBinding
from app.services import wechat

logger = logging.getLogger("guorong.wechat")
router = APIRouter(prefix="/api/wechat", tags=["wechat"])


@router.get("")
def verify(signature: str = "", timestamp: str = "", nonce: str = "", echostr: str = ""):
    """公众号服务器配置 GET 校验。"""
    if wechat.check_signature(signature, timestamp, nonce):
        return Response(content=echostr, media_type="text/plain")
    return Response(content="invalid signature", status_code=403)


@router.post("")
async def receive(
    request: Request,
    signature: str = "",
    timestamp: str = "",
    nonce: str = "",
    db: Session = Depends(get_db),
):
    """接收公众号消息（明文/兼容模式）。"""
    if not wechat.check_signature(signature, timestamp, nonce):
        return Response(content="invalid signature", status_code=403)

    body = (await request.body()).decode("utf-8", errors="ignore")
    msg = wechat.parse_message(body)
    to_user = msg.get("ToUserName", "")
    from_user = msg.get("FromUserName", "")  # openid
    msg_type = msg.get("MsgType", "")

    reply = _handle_message(db, msg, from_user)
    xml = wechat.build_text_reply(to_user=from_user, from_user=to_user, content=reply)
    return Response(content=xml, media_type="application/xml")


def _handle_message(db: Session, msg: dict, openid: str) -> str:
    msg_type = msg.get("MsgType", "")

    # 关注事件
    if msg_type == "event" and msg.get("Event", "").lower() == "subscribe":
        return wechat.WELCOME_TEXT

    if msg_type != "text":
        return "把测验后拿到的神秘代码发给我（像 GR-8F3K2 这样）就能领取报告哦～ 🌼"

    content = msg.get("Content", "")
    code = wechat.extract_code(content)
    if not code:
        return (
            "嗯～我没找到神秘代码呢。\n"
            "请把做完测验后拿到的代码（像 GR-8F3K2）单独发给我吧！💛"
        )

    session = db.get(AnswerSession, code)
    if not session:
        return f"咦？没有找到代码 {code} 对应的报告，再核对一下代码有没有打对呀～ 🌼"

    if session.status == "answering" or session.status == "scoring":
        return "果绒还在认真分析宝贝的答案哦，请过一两分钟再把代码发给我～ 🍿"

    if session.status not in ("report_ready", "claimed"):
        return "报告还没准备好，请稍后再试～"

    # 领取绑定
    existing = (
        db.query(WechatBinding)
        .filter(WechatBinding.session_id == code)
        .first()
    )
    if existing and existing.openid != openid:
        return "这份报告已经被另一位家长领取啦～ 如果有疑问可以回复『人工』联系我们 💛"

    if not existing:
        db.add(WechatBinding(session_id=code, openid=openid))
        session.status = "claimed"
        db.commit()

    token = make_report_token(code)
    report_url = f"{settings.PUBLIC_BASE_URL}/report?token={token}"
    name = session.child_nickname or "宝贝"
    return (
        f"找到啦！这是 {name} 的专属成长报告 🎉\n"
        f"点开看看吧 👉 {report_url}\n\n"
        "报告里有果绒为宝贝准备的能力雷达图和成长小建议哦～ 💝"
    )
