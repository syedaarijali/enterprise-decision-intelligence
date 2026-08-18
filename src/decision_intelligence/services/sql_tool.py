import re
from typing import Any

from sqlalchemy import text
from sqlalchemy.orm import Session

FORBIDDEN = re.compile(
    r"\b(insert|update|delete|drop|alter|truncate|create|grant|revoke|copy|call|execute|merge|vacuum|attach|pragma)\b",
    re.I,
)


class UnsafeQueryError(ValueError):
    pass


def validate_read_only_sql(query: str) -> str:
    normalized = query.strip().rstrip(";")
    if (
        ";" in normalized
        or not re.match(r"^(select|with)\b", normalized, re.I)
        or FORBIDDEN.search(normalized)
    ):
        raise UnsafeQueryError("Only one read-only SELECT/CTE statement is allowed")
    if "--" in normalized or "/*" in normalized:
        raise UnsafeQueryError("SQL comments are not allowed")
    return normalized


def run_read_only_query(
    db: Session, query: str, params: dict[str, Any] | None = None, max_rows: int = 200
) -> list[dict[str, Any]]:
    safe = validate_read_only_sql(query)
    wrapped = f"SELECT * FROM ({safe}) AS safe_query LIMIT {int(max_rows)}"
    rows = db.execute(text(wrapped), params or {}).mappings().all()
    return [dict(row) for row in rows]
