from typing import Any, TypedDict

from decision_intelligence.core.schemas import (
    Evidence,
    FinancialImpact,
    InvestigationPlan,
    Verification,
)


class AgentState(TypedDict, total=False):
    run_id: str
    question: str
    plan: InvestigationPlan
    sales: Evidence
    feedback: Evidence
    knowledge: Evidence
    finance: FinancialImpact
    verification: Verification
    report: dict[str, Any]
    errors: list[str]
    token_usage: int
    estimated_cost_usd: float
