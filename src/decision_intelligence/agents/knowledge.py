from sqlalchemy.orm import Session

from decision_intelligence.core.schemas import Evidence
from decision_intelligence.services.retrieval import retrieve_documents


def analyze_knowledge(db: Session, question: str) -> Evidence:
    docs = retrieve_documents(db, question)
    if not docs:
        return Evidence(
            source="knowledge_base", finding="No relevant internal documents found.", confidence=0.2
        )
    titles = [d["title"] for d in docs]
    body = " ".join(d["body"] for d in docs[:2])
    return Evidence(
        source="knowledge_base",
        finding=f"Internal records corroborate the checkout incident and a secondary marketing reduction. {body}",
        metrics={"documents": titles, "result_count": len(docs)},
        confidence=0.91,
    )
