from decision_intelligence.agents.workflow import run_investigation
from decision_intelligence.evaluation.runner import evaluate_german_revenue_case


def test_end_to_end_workflow(db):
    report = run_investigation(db, "Why did German revenue fall last month?")
    assert report.verification.passed
    assert report.financial_impact.revenue_change < 0
    assert len(report.evidence) == 3
    assert report.token_usage > 0
    assert "checkout" in report.executive_summary.lower()


def test_evaluation(db):
    result = evaluate_german_revenue_case(db)
    assert result["score"] == 1.0
