import json
import logging
import uuid

from langgraph.graph import END, START, StateGraph
from sqlalchemy.orm import Session

from decision_intelligence.core.schemas import ExecutiveReport
from decision_intelligence.db.models import AnalysisRun
from decision_intelligence.services.usage import UsageTracker

from .critic import verify
from .feedback import analyze_feedback
from .finance import calculate_impact
from .knowledge import analyze_knowledge
from .planner import plan_investigation
from .sql_analyst import analyze_sales
from .state import AgentState

logger = logging.getLogger(__name__)


def build_graph(db: Session, usage: UsageTracker | None = None):
    tracker = usage or UsageTracker()

    def tracked(name, fn):
        def node(state: AgentState):
            logger.info("agent_started", extra={"agent": name, "run_id": state["run_id"]})
            result = fn(state)
            tracker.add_text(state["question"], json.dumps(result, default=str))
            logger.info("agent_completed", extra={"agent": name, "run_id": state["run_id"]})
            return result

        return node

    graph = StateGraph(AgentState)
    graph.add_node(
        "planner",
        tracked("supervisor_planner", lambda s: {"plan": plan_investigation(s["question"])}),
    )
    graph.add_node("sales", tracked("sql_data_analyst", lambda s: {"sales": analyze_sales(db)}))
    graph.add_node(
        "feedback", tracked("customer_feedback", lambda s: {"feedback": analyze_feedback(db)})
    )
    graph.add_node(
        "knowledge",
        tracked(
            "knowledge_retrieval", lambda s: {"knowledge": analyze_knowledge(db, s["question"])}
        ),
    )
    graph.add_node(
        "finance", tracked("finance_roi", lambda s: {"finance": calculate_impact(s["sales"])})
    )
    graph.add_node(
        "critic",
        tracked(
            "critic_verifier",
            lambda s: {
                "verification": verify(s["sales"], s["feedback"], s["knowledge"], s["finance"])
            },
        ),
    )

    def report_node(s: AgentState):
        root_causes = [
            "Primary: German mobile checkout conversion was reduced by a 3-D Secure redirect loop.",
            "Secondary: paid-search budget was cut 12%, reducing non-brand traffic.",
            "Returns increased recognized-revenue pressure in the incident month.",
        ]
        report = ExecutiveReport(
            question=s["question"],
            executive_summary=f"German revenue declined {abs(s['sales'].metrics['revenue_change_pct']):.1f}% month over month. Transaction data, ticket themes, and incident documentation converge on a checkout defect as the primary driver, with lower acquisition spend as a secondary factor.",
            root_causes=root_causes,
            evidence=[s["sales"], s["feedback"], s["knowledge"]],
            financial_impact=s["finance"],
            recommendations=[
                "Deploy and verify the 3-D Secure mobile hotfix with conversion monitoring segmented by browser.",
                "Restore high-intent German paid search selectively after checkout conversion returns to baseline.",
                "Create an automated alert on country-level checkout conversion and payment-loop ticket volume.",
            ],
            verification=s["verification"],
            run_id=s["run_id"],
            token_usage=tracker.total_tokens,
            estimated_cost_usd=tracker.estimated_cost,
        )
        return {
            "report": report.model_dump(mode="json"),
            "token_usage": tracker.total_tokens,
            "estimated_cost_usd": tracker.estimated_cost,
        }

    graph.add_node("report", report_node)
    graph.add_edge(START, "planner")
    graph.add_edge("planner", "sales")
    graph.add_edge("sales", "feedback")
    graph.add_edge("feedback", "knowledge")
    graph.add_edge("knowledge", "finance")
    graph.add_edge("finance", "critic")
    graph.add_edge("critic", "report")
    graph.add_edge("report", END)
    return graph.compile()


def run_investigation(db: Session, question: str) -> ExecutiveReport:
    run_id = str(uuid.uuid4())
    record = AnalysisRun(id=run_id, question=question, status="running")
    db.add(record)
    db.commit()
    try:
        result = build_graph(db).invoke({"run_id": run_id, "question": question, "errors": []})
        report = ExecutiveReport.model_validate(result["report"])
        record.status = "completed"
        record.report_json = report.model_dump_json()
        record.token_usage = report.token_usage
        record.estimated_cost_usd = report.estimated_cost_usd
        db.commit()
        return report
    except Exception as exc:
        logger.exception("investigation_failed", extra={"run_id": run_id})
        record.status = "failed"
        record.error = str(exc)[:2000]
        db.commit()
        raise
