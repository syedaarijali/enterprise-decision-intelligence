from decision_intelligence.core.schemas import Evidence, FinancialImpact


def calculate_impact(sales: Evidence) -> FinancialImpact:
    m = sales.metrics
    revenue_change = float(m["revenue_change"])
    gp_change = float(m["latest_gross_profit"]) - float(m["previous_gross_profit"])
    recovery = abs(revenue_change) * 0.72
    investment = 12000.0
    roi = (recovery * 3 - investment) / investment
    return FinancialImpact(
        revenue_change=round(revenue_change, 2),
        gross_profit_change=round(gp_change, 2),
        estimated_monthly_recovery=round(recovery, 2),
        recommended_investment=investment,
        estimated_roi=round(roi, 2),
    )
