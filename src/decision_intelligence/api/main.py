import json

from fastapi import Depends, FastAPI, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from decision_intelligence.agents.workflow import run_investigation
from decision_intelligence.core.logging import configure_logging
from decision_intelligence.core.schemas import ExecutiveReport, HealthResponse, QueryRequest
from decision_intelligence.db.models import AnalysisRun, Base
from decision_intelligence.db.seed import seed_database
from decision_intelligence.db.session import SessionLocal, engine, get_db

configure_logging()
app = FastAPI(title="Enterprise Decision Intelligence API", version="1.0.0")


@app.on_event("startup")
def startup() -> None:
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        seed_database(db)


@app.get("/health", response_model=HealthResponse)
def health(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
        return HealthResponse(status="ok", database="connected")
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Database unavailable") from exc


@app.post("/v1/investigations", response_model=ExecutiveReport)
def investigate(request: QueryRequest, db: Session = Depends(get_db)):
    try:
        return run_investigation(db, request.question)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500, detail="Investigation failed; inspect structured logs"
        ) from exc


@app.get("/v1/investigations/{run_id}", response_model=ExecutiveReport)
def get_investigation(run_id: str, db: Session = Depends(get_db)):
    record = db.get(AnalysisRun, run_id)
    if not record or not record.report_json:
        raise HTTPException(status_code=404, detail="Completed investigation not found")
    return ExecutiveReport.model_validate(json.loads(record.report_json))
