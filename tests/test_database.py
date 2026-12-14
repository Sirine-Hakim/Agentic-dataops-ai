from pathlib import Path
import sqlite3

import pandas as pd
import pytest


BASE_DIR = Path(__file__).resolve().parents[1]

DB_PATH = BASE_DIR / "data" / "dataops.db"
DATA_DIR = BASE_DIR / "data" / "raw"


@pytest.fixture(scope="module")
def connection():

    assert DB_PATH.exists(), "Database does not exist"

    conn = sqlite3.connect(
        DB_PATH.as_uri() + "?mode=ro",
        uri=True
    )

    yield conn

    conn.close()


# Test 1: Database tables and data volumes
def test_database_tables_and_counts(connection):

    tables = [
        "customers",
        "products",
        "orders",
        "order_items",
        "payments"
    ]

    for table in tables:

        expected_count = len(
            pd.read_csv(DATA_DIR / f"{table}.csv")
        )

        actual_count = connection.execute(
            f"SELECT COUNT(*) FROM {table}"
        ).fetchone()[0]

        assert actual_count == expected_count


# Test 2: Database integrity
def test_database_integrity(connection):

    result = connection.execute(
        "PRAGMA integrity_check"
    ).fetchone()

    assert result[0] == "ok"

    violations = connection.execute(
        "PRAGMA foreign_key_check"
    ).fetchall()

    assert len(violations) == 0


# Test 3: Financial consistency
def test_database_financial_consistency(connection):

    query = """
        SELECT COUNT(*)
        FROM orders AS o

        LEFT JOIN (
            SELECT
                order_id,
                SUM(subtotal_cents) AS total
            FROM order_items
            GROUP BY order_id
        ) AS i ON o.order_id = i.order_id

        LEFT JOIN payments AS p
            ON o.order_id = p.order_id

        WHERE i.total IS NULL
           OR p.amount_cents IS NULL
           OR o.total_amount_cents != i.total
           OR o.total_amount_cents != p.amount_cents
    """

    inconsistent_orders = connection.execute(
        query
    ).fetchone()[0]

    assert inconsistent_orders == 0