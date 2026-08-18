# Enterprise Multi-Agent Decision Intelligence

A production-style reference platform that turns an executive question into a verified decision report by coordinating six tool-backed agents over realistic e-commerce data.

The included fictional company, **NordCart**, sells consumer products across Germany, France, the Netherlands, and the UK. Its reproducible dataset contains customers, products, orders, support tickets, and internal knowledge. The headline scenario is a German mobile checkout incident in May 2025.

## What is implemented

- LangGraph stateful orchestration with Supervisor/Planner, SQL Analyst, Customer Feedback, Knowledge Retrieval, Finance/ROI, and Critic/Verifier agents
- Structured Pydantic inputs and outputs across every agent boundary
- PostgreSQL production store and SQLite-compatible isolated tests
- Guarded read-only SQL tool (single SELECT/CTE, blocked mutation keywords, row cap, bound parameters)
- Retrieval over internal knowledge, quantitative ROI calculations, cross-source verification
- FastAPI endpoints, Streamlit executive UI, persisted run audit records
- Structured JSON logging, error persistence, usage and model-cost estimation
- Deterministic seed generator, evaluation harness, unit and end-to-end tests
- Human-readable sample CSVs under `data/`, plus the complete deterministic database generator
- Docker Compose and GitHub Actions CI

## Quick start with Docker

Requirements: Docker Desktop with Compose v2.

```bash
git clone <repository-url>
cd enterprise-decision-intelligence
cp .env.example .env
docker compose up --build
```

Open the UI at [http://localhost:8501](http://localhost:8501), API docs at [http://localhost:8000/docs](http://localhost:8000/docs), and health check at [http://localhost:8000/health](http://localhost:8000/health). Schema creation and idempotent seeding occur at API startup.

## Local Python installation

Use Python 3.11+.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -e ".[dev]"
python -m decision_intelligence.db.seed
uvicorn decision_intelligence.api.main:app --reload
```

In another terminal:

```bash
streamlit run src/decision_intelligence/ui/app.py
```

The default local configuration uses SQLite. Set `DATABASE_URL` from `.env.example` to use PostgreSQL outside Docker.

## API example

```bash
curl -X POST http://localhost:8000/v1/investigations \
  -H "Content-Type: application/json" \
  -d '{"question":"Why did German revenue fall last month?"}'
```

The response contains the executive summary, ranked root causes, source evidence and metrics, financial impact, recommendations, verifier checks, audit run ID, token count, and estimated cost.

## How the agents work

1. The **Supervisor/Planner** converts the question into a typed investigation plan.
2. The **SQL Analyst** calls the read-only SQL tool and computes recognized revenue, order, return, and margin changes.
3. The **Customer Feedback Agent** queries tickets and detects the dominant issue and sentiment pattern.
4. The **Knowledge Retrieval Agent** ranks incident, policy, and commercial documents against the question.
5. The **Finance/ROI Agent** calculates lost revenue, gross-profit impact, recovery scenario, investment, and ROI.
6. The **Critic/Verifier** checks time alignment, independent corroboration, and calculation traceability before report assembly.

See [docs/architecture.md](docs/architecture.md) for the diagram.

## Safety and production considerations

Application-level SQL validation allows only one SELECT/CTE, rejects comments and mutation/administrative keywords, binds parameters, and applies a hard row cap. In a real deployment, also give the application a PostgreSQL role with `SELECT` only on analytics views, configure statement timeouts, place secrets in a secrets manager, and add authentication/RBAC at the API gateway.

The default `LLM_PROVIDER=deterministic` makes the clean-clone demo reproducible and offline-capable. Agents still execute real tools and produce structured outputs; token/cost tracking estimates equivalent model usage. The configuration reserves an OpenAI model and key for a future model-backed planner without making the tested workflow depend on an external service.

## Tests and evaluation

```bash
pytest
ruff check src tests
```

Tests create a fresh temporary database and validate SQL safety, the complete LangGraph workflow, evidence coverage, quantitative impact, verifier output, and usage tracking. The evaluation case scores three dimensions: verified conclusion, all expected sources present, and quantified negative revenue impact.

## Repository map

```text
src/decision_intelligence/
  agents/       six specialists, state, LangGraph workflow
  api/          FastAPI application
  core/         configuration, logging, schemas
  db/           SQLAlchemy models, session, deterministic seed
  evaluation/   regression evaluation runner
  services/     SQL guard, retrieval, usage/cost tracking
  ui/           Streamlit interface
tests/          safety and end-to-end tests
docs/           architecture documentation
```

## Operational notes

- `AnalysisRun` records lifecycle state, report JSON, errors, tokens, and cost.
- Exceptions are logged with the run ID and persisted as failed runs; API clients receive stable messages.
- Seed generation is idempotent and deterministic.
- Stop the stack with `docker compose down`; add `-v` only when you intentionally want to erase PostgreSQL data.

## License

Provided as an educational reference implementation.
