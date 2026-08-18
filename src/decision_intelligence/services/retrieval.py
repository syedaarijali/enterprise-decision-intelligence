import re

from sqlalchemy import select
from sqlalchemy.orm import Session

from decision_intelligence.db.models import KnowledgeDocument


def retrieve_documents(db: Session, query: str, limit: int = 5) -> list[dict]:
    terms = {t.lower() for t in re.findall(r"[a-zA-Z]{4,}", query)} | {"germany"}
    docs = db.scalars(select(KnowledgeDocument)).all()
    scored = []
    for doc in docs:
        haystack = f"{doc.title} {doc.body} {doc.tags}".lower()
        score = sum(term in haystack for term in terms)
        if score:
            scored.append((score, doc))
    return [
        {"title": d.title, "body": d.body, "published_at": d.published_at.isoformat(), "score": s}
        for s, d in sorted(scored, key=lambda x: x[0], reverse=True)[:limit]
    ]
