from typing import Any, Literal

from pydantic import BaseModel, Field


class InvestigationPlan(BaseModel):
    question: str
    country: str = "Germany"
    analyses: list[Literal["sales", "feedback", "knowledge", "finance"]]
    comparison: str = "latest two complete months"


class Evidence(BaseModel):
    source: str
    finding: str
    metrics: dict[str, Any] = Field(default_factory=dict)
    confidence: float = Field(ge=0, le=1)


class FinancialImpact(BaseModel):
    revenue_change: float
    gross_profit_change: float
    estimated_monthly_recovery: float
    recommended_investment: float
    estimated_roi: float


class Verification(BaseModel):
    passed: bool
    confidence: float = Field(ge=0, le=1)
    checks: list[str]
    caveats: list[str] = Field(default_factory=list)


class ExecutiveReport(BaseModel):
    question: str
    executive_summary: str
    root_causes: list[str]
    evidence: list[Evidence]
    financial_impact: FinancialImpact
    recommendations: list[str]
    verification: Verification
    run_id: str
    token_usage: int
    estimated_cost_usd: float


class QueryRequest(BaseModel):
    question: str = Field(min_length=5, max_length=1000)


class HealthResponse(BaseModel):
    status: str
    database: str
