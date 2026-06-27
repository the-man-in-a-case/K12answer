"""知识库检索（轻量 BM25，2G 内存友好，不引入向量库）。

按主题 + 关键词召回 KnowledgeBase 片段，供报告生成 RAG 使用。
"""
import math
import re
from collections import Counter
from typing import List

from sqlalchemy.orm import Session

from app.models import KnowledgeBase

try:
    import jieba

    _HAS_JIEBA = True
except Exception:  # pragma: no cover
    _HAS_JIEBA = False


def _tokenize(text: str) -> List[str]:
    text = (text or "").lower()
    if _HAS_JIEBA:
        tokens = [t.strip() for t in jieba.cut(text) if t.strip()]
    else:
        # 退化：中文按字、英文按词
        tokens = re.findall(r"[a-z0-9]+|[一-鿿]", text)
    return [t for t in tokens if len(t) >= 1]


def retrieve(
    db: Session, theme: str, query: str, top_k: int = 4
) -> List[KnowledgeBase]:
    """BM25 召回。优先同主题文档，不足时回退全部。"""
    docs = db.query(KnowledgeBase).filter(KnowledgeBase.theme == theme).all()
    if len(docs) < top_k:
        extra = (
            db.query(KnowledgeBase)
            .filter(KnowledgeBase.theme != theme)
            .all()
        )
        docs = docs + extra
    if not docs:
        return []

    corpus_tokens = [_tokenize(f"{d.title} {d.content}") for d in docs]
    doc_lens = [len(t) for t in corpus_tokens]
    avgdl = sum(doc_lens) / len(doc_lens) if doc_lens else 0.0
    N = len(docs)

    # 文档频率
    df: Counter = Counter()
    for tokens in corpus_tokens:
        for term in set(tokens):
            df[term] += 1

    q_terms = _tokenize(query)
    k1, b = 1.5, 0.75

    scored = []
    for idx, doc in enumerate(docs):
        tf = Counter(corpus_tokens[idx])
        dl = doc_lens[idx] or 1
        score = 0.0
        for term in q_terms:
            if term not in tf:
                continue
            idf = math.log(1 + (N - df[term] + 0.5) / (df[term] + 0.5))
            freq = tf[term]
            denom = freq + k1 * (1 - b + b * dl / (avgdl or 1))
            score += idf * (freq * (k1 + 1)) / (denom or 1)
        # 主题命中加权
        if doc.theme == theme:
            score += 0.5
        scored.append((score, doc))

    scored.sort(key=lambda x: x[0], reverse=True)
    return [d for s, d in scored[:top_k] if s > 0] or [d for _, d in scored[:top_k]]


def build_context(docs: List[KnowledgeBase], max_chars: int = 2400) -> str:
    """拼接为提示词中的【知识库片段】文本，控制长度防止超 token。"""
    parts = []
    used = 0
    for d in docs:
        snippet = f"【{d.title}】\n{d.content.strip()}"
        if used + len(snippet) > max_chars:
            snippet = snippet[: max(0, max_chars - used)]
        parts.append(snippet)
        used += len(snippet)
        if used >= max_chars:
            break
    return "\n\n".join(parts)
