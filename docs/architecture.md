# Architecture

```mermaid
flowchart LR
    U[Executive user] --> UI[Streamlit]
    UI --> API[FastAPI]
    API --> P[Supervisor / Planner]
    P --> S[SQL Analyst]
    S --> F[Feedback Agent]
    F --> K[Knowledge Retrieval]
    K --> R[Finance / ROI]
    R --> C[Critic / Verifier]
    C --> X[Executive Report]
    S --> DB[(PostgreSQL)]
    F --> DB
    K --> DB
    X --> DB
```

LangGraph owns the typed state and deterministic execution order. Each specialist returns a validated Pydantic object. The SQL and feedback specialists invoke the guarded database query tool, retrieval ranks internal documents, finance calculates traceable impact, and the critic checks temporal alignment, source corroboration, and arithmetic.

