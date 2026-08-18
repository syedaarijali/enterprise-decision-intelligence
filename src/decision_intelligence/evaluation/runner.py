from dataclasses import asdict, dataclass

from sqlalchemy.orm import Session

from decision_intelligence.agents.workflow import run_investigation


@dataclass
class EvaluationResult:
    question: str
    verification_passed: bool
    expected_evidence_coverage: float
    has_quantified_impact: bool
    score: float


def evaluate_german_revenue_case(db: Session) -> dict:
    question = "Why did German revenue fall last month?"
    report = run_investigation(db, question)
    expected = {"sales_database", "support_tickets", "knowledge_base"}
    actual = {item.source for item in report.evidence}
    coverage = len(expected & actual) / len(expected)
    quantified = report.financial_impact.revenue_change < 0
    score = (float(report.verification.passed) + coverage + float(quantified)) / 3
    return asdict(
        EvaluationResult(
            question, report.verification.passed, coverage, quantified, round(score, 3)
        )
    )
