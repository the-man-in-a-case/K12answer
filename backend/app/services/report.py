"""报告生成服务（系统的灵魂）。

流程：维度得分 + 作答 + 知识库 RAG → 火山豆包 → 结构化 JSON 报告。
作为 FastAPI BackgroundTask 在后台执行，避免阻塞答题提交。
"""
import json
import logging
from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.models import AnswerSession, Question, QuizSet
from app.services import ark, knowledge

logger = logging.getLogger("guorong.report")

SYSTEM_PROMPT = """你是"果绒成长测评师"，一位温暖、专业、懂儿童发展的成长顾问。\
你的任务是根据一个 3–12 岁孩子的答题结果，生成一份让家长感到专业、可信、被打动的个性化报告。

要求：
1. 语气温暖、鼓励、尊重孩子的独特性，绝不贬低任何孩子，"不适合"要表述为"现在更适合先培养某某能力"。
2. 所有结论必须基于提供的维度得分与作答，不要编造孩子没表现出的特质。
3. 必须参考提供的【知识库片段】来给出学习路径与兴趣培养方法，保持专业一致性。
4. 报告要自然地、不突兀地引导到"Scratch 编程学习"这一成长方向：说明它如何契合/补足孩子的能力维度，\
带来哪些成长好处（逻辑、创造、专注、问题解决等），以及具体如何开始。引导要像专业建议而非广告，先利他、再转化。
5. 严格输出符合给定 schema 的 JSON，不要输出多余文字。"""

OUTPUT_SCHEMA_HINT = """请严格输出如下结构的 JSON（字段名不可改动）：
{
  "summary": "一句温暖的总体结论",
  "dimensions": [
    {"name": "逻辑思维", "score": 78, "comment": "结合作答的具体点评"}
  ],
  "radar": {"labels": ["逻辑","创造","专注","表达","动手"], "values": [78,85,60,70,90]},
  "fit_for_scratch": {
    "verdict": "适合 | 部分适合 | 暂不适合",
    "why": "结合得分说明为什么",
    "if_fit": {"how_to_learn": "...", "benefits": "..."},
    "if_not_fit": {"how_to_improve": "如何先培养兴趣/能力", "bridge_path": "..."}
  },
  "illustrations": [{"type": "icon_list", "title": "...", "items": ["...", "..."]}],
  "next_step": "自然地引导到 Scratch 学习的下一步号召"
}"""


def _build_user_prompt(
    quiz_set: QuizSet,
    session: AnswerSession,
    questions: list,
    kb_context: str,
) -> str:
    q_by_id = {q.id: q for q in questions}
    answer_lines = []
    for ans in session.raw_answers or []:
        q = q_by_id.get(ans.get("question_id"))
        if not q:
            continue
        title = (q.title or q.content.get("text", ""))[:80]
        if q.type in ("text_choice", "image_choice"):
            sel = ans.get("selected_keys") or []
            labels = [
                o.get("label", o.get("key", ""))
                for o in (q.options or [])
                if o.get("key") in sel
            ]
            answer_lines.append(f"- 题目：{title}｜选择：{'、'.join(labels) or '未作答'}")
        else:
            answer_lines.append(
                f"- 互动题：{title}｜结果维度分：{json.dumps(ans.get('dimension_scores', {}), ensure_ascii=False)}"
            )

    gender_map = {"boy": "男孩", "girl": "女孩"}
    gender_cn = gender_map.get(session.gender, "孩子")

    return f"""【孩子信息】
昵称：{session.child_nickname or '小朋友'}
年龄：{session.child_age} 岁
性别：{gender_cn}

【测评套卷】
主题：{quiz_set.theme}
标题：{quiz_set.title}
适用年龄：{quiz_set.age_min}-{quiz_set.age_max} 岁

【各维度得分（0-100）】
{json.dumps(session.dimension_scores or {}, ensure_ascii=False, indent=2)}

【具体作答】
{chr(10).join(answer_lines) if answer_lines else '（无详细作答记录）'}

【知识库片段（请据此给出专业的学习路径与兴趣培养建议）】
{kb_context or '（暂无知识库内容，请基于儿童发展通识给出稳妥建议）'}

{OUTPUT_SCHEMA_HINT}
"""


def _fallback_report(session: AnswerSession, quiz_set: QuizSet) -> dict:
    """大模型不可用时的兜底报告，保证流程不中断。"""
    scores = session.dimension_scores or {}
    labels = list(scores.keys()) or ["逻辑", "创造", "专注", "表达", "动手"]
    values = [scores.get(k, 60) for k in labels]
    dims = [
        {"name": k, "score": scores.get(k, 60), "comment": f"{k}方面表现出独特的潜力。"}
        for k in labels
    ]
    name = session.child_nickname or "宝贝"
    return {
        "summary": f"{name}是个充满好奇心的孩子，在多个维度都展现了可爱的闪光点！",
        "dimensions": dims,
        "radar": {"labels": labels, "values": values},
        "fit_for_scratch": {
            "verdict": "部分适合",
            "why": "孩子在逻辑与创造维度已有不错基础，适合通过 Scratch 进一步成长。",
            "if_fit": {
                "how_to_learn": "从图形化积木入门，先做一个会动的小动画。",
                "benefits": "锻炼逻辑思维、创造力与专注力。",
            },
            "if_not_fit": {
                "how_to_improve": "可以先从趣味拼图、故事创作培养兴趣。",
                "bridge_path": "兴趣建立后再过渡到 Scratch 创作。",
            },
        },
        "illustrations": [
            {
                "type": "icon_list",
                "title": "果绒的小建议",
                "items": ["多鼓励、少打断", "陪孩子一起动手", "把学习变成游戏"],
            }
        ],
        "next_step": "想让宝贝的创造力被看见吗？和果绒一起，从第一个 Scratch 作品开始吧！",
        "_fallback": True,
    }


def generate_report_for_session(session_id: str) -> None:
    """后台任务入口：生成报告并写回数据库。"""
    db: Session = SessionLocal()
    try:
        session = db.get(AnswerSession, session_id)
        if not session:
            logger.warning("report: session %s not found", session_id)
            return
        quiz_set = db.get(QuizSet, session.quiz_set_id)
        questions = (
            db.query(Question)
            .filter(Question.quiz_set_id == session.quiz_set_id)
            .all()
        )

        # RAG 检索
        kb_context = ""
        try:
            docs = knowledge.retrieve(
                db,
                theme=quiz_set.theme if quiz_set else "",
                query=f"{quiz_set.theme if quiz_set else ''} Scratch 编程 学习路径 兴趣培养",
                top_k=4,
            )
            kb_context = knowledge.build_context(docs)
        except Exception as exc:  # noqa: BLE001
            logger.warning("report: kb retrieval failed: %s", exc)

        report: dict
        if ark.is_configured():
            try:
                user_prompt = _build_user_prompt(
                    quiz_set, session, questions, kb_context
                )
                report = ark.chat_json(SYSTEM_PROMPT, user_prompt)
                report = _normalize_report(report, session)
            except Exception as exc:  # noqa: BLE001
                logger.exception("report: ark call failed, using fallback: %s", exc)
                report = _fallback_report(session, quiz_set)
                report["_error"] = str(exc)[:200]
        else:
            logger.info("report: ARK not configured, using fallback")
            report = _fallback_report(session, quiz_set)

        session.report = report
        session.status = "report_ready"
        session.report_generated_at = datetime.now(timezone.utc)
        session.error_message = None
        db.commit()
        logger.info("report ready for session %s", session_id)
    except Exception as exc:  # noqa: BLE001
        logger.exception("report generation failed for %s", session_id)
        try:
            session = db.get(AnswerSession, session_id)
            if session:
                session.status = "report_ready"  # 仍给兜底，避免卡死
                session.report = _fallback_report(
                    session, db.get(QuizSet, session.quiz_set_id)
                )
                session.error_message = str(exc)[:200]
                session.report_generated_at = datetime.now(timezone.utc)
                db.commit()
        except Exception:  # noqa: BLE001
            db.rollback()
    finally:
        db.close()


def _normalize_report(report: dict, session: AnswerSession) -> dict:
    """校正/补全模型输出，保证前端渲染不崩。"""
    if not isinstance(report, dict):
        raise ValueError("model did not return a JSON object")
    report.setdefault("summary", "")
    report.setdefault("dimensions", [])
    # radar 兜底用真实得分
    scores = session.dimension_scores or {}
    if "radar" not in report or not isinstance(report.get("radar"), dict):
        labels = list(scores.keys())
        report["radar"] = {"labels": labels, "values": [scores[k] for k in labels]}
    report.setdefault("fit_for_scratch", {})
    report.setdefault("illustrations", [])
    report.setdefault("next_step", "")
    return report
