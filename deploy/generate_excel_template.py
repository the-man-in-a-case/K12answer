"""生成"批量导入题库"的 Excel 模板（含四种题型示例）。
用法：python deploy/generate_excel_template.py  → 生成 deploy/import_template.xlsx
对应后端接口：POST /api/admin/quiz-sets/import-excel?title=...&theme=...
"""
import json

from openpyxl import Workbook

HEADERS = [
    "order",
    "type",
    "title",
    "content_json",
    "options_json",
    "correct_answer",
    "dimension_tags_json",
]

ROWS = [
    [
        1,
        "text_choice",
        "你更喜欢做哪件事呀？",
        json.dumps({"text": "你更喜欢做哪件事呀？"}, ensure_ascii=False),
        json.dumps(
            [
                {"key": "A", "label": "搭积木", "dimension_scores": {"逻辑": 2, "动手": 3}},
                {"key": "B", "label": "画画", "dimension_scores": {"创造": 3}},
            ],
            ensure_ascii=False,
        ),
        "",
        json.dumps(["逻辑", "创造"], ensure_ascii=False),
    ],
    [
        2,
        "image_choice",
        "哪个图案排在最后？",
        json.dumps({"text": "看规律选图案"}, ensure_ascii=False),
        json.dumps(
            [
                {"key": "A", "label": "圆形", "media": "/assets/a.png", "dimension_scores": {"逻辑": 3}},
                {"key": "B", "label": "方形", "media": "/assets/b.png", "dimension_scores": {"逻辑": 1}},
            ],
            ensure_ascii=False,
        ),
        "A",
        json.dumps(["逻辑"], ensure_ascii=False),
    ],
    [
        3,
        "html_animation",
        "拖一拖小游戏",
        json.dumps({"html": "<button onclick=\"parent.postMessage({type:'GR_QUIZ_ANSWER',dimensionScores:{创造:5}},'*')\">点我</button>"}, ensure_ascii=False),
        "[]",
        "",
        json.dumps(["创造"], ensure_ascii=False),
    ],
    [
        4,
        "html_embed",
        "整套外部 HTML 题",
        json.dumps({"url": "https://example.com/game.html"}, ensure_ascii=False),
        "[]",
        "",
        json.dumps(["动手"], ensure_ascii=False),
    ],
]


def main() -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = "questions"
    ws.append(HEADERS)
    for row in ROWS:
        ws.append(row)
    out = "deploy/import_template.xlsx"
    wb.save(out)
    print(f"已生成 {out}")


if __name__ == "__main__":
    main()
