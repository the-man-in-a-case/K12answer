"""维度评分服务。

scoring_config（套卷级，JSON）示例：
{
  "dimensions": ["逻辑", "创造", "专注", "表达", "动手"],
  "normalize": "percent",          # percent: 归一化到 0-100；raw: 原始累加
  "max_per_dimension": null         # 可选，归一化时的人工上限
}

题目级 options 里每个选项可携带 dimension_scores，例如：
  {"key": "A", "label": "...", "dimension_scores": {"逻辑": 3, "专注": 1}}

html_animation / html_embed 题型直接通过 postMessage 回传 dimension_scores。
"""
from typing import Dict, List

from app.models import Question, QuizSet


def _accumulate(target: Dict[str, float], scores: Dict[str, float]) -> None:
    for dim, val in (scores or {}).items():
        try:
            target[dim] = target.get(dim, 0.0) + float(val)
        except (TypeError, ValueError):
            continue


def compute_dimension_scores(
    quiz_set: QuizSet,
    questions: List[Question],
    answers: List[dict],
) -> Dict[str, float]:
    """根据作答聚合各维度原始分，再按 scoring_config 归一化。

    answers: [{question_id, selected_keys, dimension_scores, payload}, ...]
    """
    config = quiz_set.scoring_config or {}
    declared_dims: List[str] = config.get("dimensions", []) or []

    q_by_id = {q.id: q for q in questions}

    raw: Dict[str, float] = {d: 0.0 for d in declared_dims}
    # 记录每个维度的理论最大分，用于 percent 归一化
    max_possible: Dict[str, float] = {d: 0.0 for d in declared_dims}

    # 计算理论最大分（每题取该维度上最高的选项分）
    for q in questions:
        if q.type in ("text_choice", "image_choice"):
            per_dim_max: Dict[str, float] = {}
            for opt in q.options or []:
                for dim, val in (opt.get("dimension_scores") or {}).items():
                    try:
                        v = float(val)
                    except (TypeError, ValueError):
                        continue
                    per_dim_max[dim] = max(per_dim_max.get(dim, 0.0), v)
            _accumulate(max_possible, per_dim_max)

    answer_by_q = {a.get("question_id"): a for a in answers}

    for qid, ans in answer_by_q.items():
        q = q_by_id.get(qid)
        if not q:
            continue
        if q.type in ("text_choice", "image_choice"):
            selected = set(ans.get("selected_keys") or [])
            for opt in q.options or []:
                if opt.get("key") in selected:
                    _accumulate(raw, opt.get("dimension_scores") or {})
        else:
            # html_animation / html_embed：信任前端回传（已在沙箱内产生）
            _accumulate(raw, ans.get("dimension_scores") or {})
            # 这类题的最大分难以预估，给 html 题一个标称上限以参与归一
            for dim, val in (ans.get("dimension_scores") or {}).items():
                try:
                    max_possible[dim] = max_possible.get(dim, 0.0) + max(
                        float(val), 5.0
                    )
                except (TypeError, ValueError):
                    continue

    # 合并所有出现过的维度
    all_dims = set(declared_dims) | set(raw.keys())
    result: Dict[str, float] = {}

    mode = config.get("normalize", "percent")
    for dim in all_dims:
        rv = raw.get(dim, 0.0)
        if mode == "percent":
            cap = config.get("max_per_dimension") or max_possible.get(dim, 0.0)
            if cap and cap > 0:
                result[dim] = round(min(rv / cap, 1.0) * 100, 1)
            else:
                result[dim] = round(rv, 1)
        else:
            result[dim] = round(rv, 1)

    return result
