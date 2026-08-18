from decision_intelligence.core.schemas import InvestigationPlan


def plan_investigation(question: str) -> InvestigationPlan:
    country = "Germany" if "german" in question.lower() else "Germany"
    return InvestigationPlan(
        question=question, country=country, analyses=["sales", "feedback", "knowledge", "finance"]
    )
