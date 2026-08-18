import pytest

from decision_intelligence.services.sql_tool import (
    UnsafeQueryError,
    run_read_only_query,
    validate_read_only_sql,
)


@pytest.mark.parametrize(
    "query",
    [
        "DELETE FROM sales",
        "SELECT 1; DROP TABLE sales",
        "UPDATE sales SET quantity=0",
        "PRAGMA table_info(sales)",
    ],
)
def test_rejects_unsafe_sql(query):
    with pytest.raises(UnsafeQueryError):
        validate_read_only_sql(query)


def test_read_only_query_works(db):
    rows = run_read_only_query(db, "SELECT COUNT(*) AS count FROM sales")
    assert rows[0]["count"] > 0
