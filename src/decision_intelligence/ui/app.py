import os

import httpx
import streamlit as st

API_URL = os.getenv("API_URL", "http://localhost:8000")
st.set_page_config(page_title="Decision Intelligence", page_icon="◈", layout="wide")
st.title("Enterprise Decision Intelligence")
st.caption("Tool-backed investigation across commerce, customers, knowledge, and finance")
question = st.text_area("Executive question", "Why did German revenue fall last month?")
if st.button("Run investigation", type="primary"):
    with st.spinner("Specialist agents are investigating…"):
        try:
            response = httpx.post(
                f"{API_URL}/v1/investigations", json={"question": question}, timeout=120
            )
            response.raise_for_status()
            report = response.json()
            st.success("Verified report ready")
            st.subheader("Executive summary")
            st.write(report["executive_summary"])
            c1, c2, c3 = st.columns(3)
            impact = report["financial_impact"]
            c1.metric("Revenue change", f"€{impact['revenue_change']:,.0f}")
            c2.metric("Estimated recovery", f"€{impact['estimated_monthly_recovery']:,.0f}/mo")
            c3.metric("3-month ROI", f"{impact['estimated_roi']:.1f}×")
            st.subheader("Root causes")
            for cause in report["root_causes"]:
                st.write(f"- {cause}")
            st.subheader("Recommendations")
            for rec in report["recommendations"]:
                st.write(f"- {rec}")
            with st.expander("Evidence and verification"):
                st.json(
                    {
                        "evidence": report["evidence"],
                        "verification": report["verification"],
                        "usage": {
                            "tokens": report["token_usage"],
                            "cost_usd": report["estimated_cost_usd"],
                        },
                    }
                )
        except httpx.HTTPError as exc:
            st.error(f"API request failed: {exc}")
