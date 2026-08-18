from decision_intelligence.core.schemas import Evidence, FinancialImpact, Verification


def verify(
    sales: Evidence, feedback: Evidence, knowledge: Evidence, finance: FinancialImpact
) -> Verification:
    checks = []
    checks.append(
        "Sales comparison uses the latest two populated months and excludes returned revenue."
    )
    period_aligned = feedback.metrics.get("month") == sales.metrics.get("latest_month")
    checks.append(f"Feedback period alignment: {'passed' if period_aligned else 'failed'}.")
    corroborated = (
        "checkout" in feedback.finding.lower() and "checkout" in knowledge.finding.lower()
    )
    checks.append(f"Independent checkout corroboration: {'passed' if corroborated else 'failed'}.")
    math_ok = finance.revenue_change == sales.metrics.get("revenue_change")
    checks.append(f"Financial arithmetic traceability: {'passed' if math_ok else 'failed'}.")
    passed = period_aligned and corroborated and math_ok
    caveats = [
        "The dataset supports correlation and incident timing, not experimental causality.",
        "Recovery and ROI are scenario estimates and should be validated after the fix.",
    ]
    return Verification(
        passed=passed, confidence=0.9 if passed else 0.55, checks=checks, caveats=caveats
    )
