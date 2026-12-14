import pytest

from tools.sql_tools import (
    get_database_schema,
    execute_sql
)


def test_get_database_schema():

    schema = get_database_schema()

    assert set(schema) == {
        "customers",
        "products",
        "orders",
        "order_items",
        "payments"
    }


def test_execute_sql():

    result = execute_sql(
        "SELECT COUNT(*) AS total FROM orders"
    )

    assert result["rows"] == [[10000]]


def test_row_limit():

    result = execute_sql(
        "SELECT * FROM orders",
        max_rows=5
    )

    assert result["returned_rows"] == 5
    assert result["truncated"] is True


def test_reject_write_query():

    with pytest.raises(ValueError):

        execute_sql("DELETE FROM orders")


def test_reject_write_with_cte():

    with pytest.raises(ValueError):

        execute_sql("""
            WITH selected AS (SELECT 1)
            DELETE FROM orders
            WHERE order_id = 1
        """)