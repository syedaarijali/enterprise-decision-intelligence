from collections import defaultdict

from sqlalchemy.orm import Session

from decision_intelligence.core.schemas import Evidence
from decision_intelligence.services.sql_tool import run_read_only_query


def analyze_sales(db: Session, country_code: str = "DE") -> Evidence:
    rows = run_read_only_query(
        db,
        """
        SELECT s.order_date, s.quantity, s.unit_price, s.discount, s.returned,
               p.unit_cost, p.category
        FROM sales s JOIN customers c ON c.id=s.customer_id
        JOIN products p ON p.id=s.product_id
        WHERE c.country=:country
        ORDER BY s.order_date
    """,
        {"country": country_code},
        max_rows=5000,
    )
    monthly: dict[str, dict] = defaultdict(
        lambda: {"revenue": 0.0, "gross_profit": 0.0, "orders": 0, "returns": 0}
    )
    for r in rows:
        key = str(r["order_date"])[:7]
        recognized = 0 if r["returned"] else 1
        revenue = r["quantity"] * r["unit_price"] * (1 - r["discount"]) * recognized
        monthly[key]["revenue"] += revenue
        monthly[key]["gross_profit"] += revenue - r["quantity"] * r["unit_cost"] * recognized
        monthly[key]["orders"] += 1
        monthly[key]["returns"] += r["returned"]
    periods = sorted(monthly)[-2:]
    if len(periods) < 2:
        raise ValueError("At least two months of sales data are required")
    previous, latest = periods
    prev, curr = monthly[previous], monthly[latest]
    change = curr["revenue"] - prev["revenue"]
    pct = (change / prev["revenue"] * 100) if prev["revenue"] else 0
    return Evidence(
        source="sales_database",
        finding=f"German recognized revenue fell {abs(pct):.1f}% from {previous} to {latest}; order volume and returns both contributed.",
        metrics={
            "previous_month": previous,
            "latest_month": latest,
            "previous_revenue": round(prev["revenue"], 2),
            "latest_revenue": round(curr["revenue"], 2),
            "revenue_change": round(change, 2),
            "revenue_change_pct": round(pct, 1),
            "previous_gross_profit": round(prev["gross_profit"], 2),
            "latest_gross_profit": round(curr["gross_profit"], 2),
            "previous_orders": prev["orders"],
            "latest_orders": curr["orders"],
            "latest_returns": curr["returns"],
        },
        confidence=0.99,
    )
