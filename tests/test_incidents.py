from pathlib import Path
from contextlib import closing

import sqlite3
import json


BASE_DIR = Path(__file__).resolve().parents[1]

CLEAN_DB = BASE_DIR / "data" / "dataops.db"

INCIDENT_DB = (
    BASE_DIR / "data" / "incidents" / "INC001.db"
)

GROUND_TRUTH = (
    BASE_DIR / "data" / "evaluation" / "INC001.json"
)


def execute_query(db_path, query):

    assert db_path.exists()

    with closing(
        sqlite3.connect(
            db_path.as_uri() + "?mode=ro",
            uri=True
        )
    ) as conn:

        return conn.execute(query).fetchall()


def test_clean_database_preserved():

    orders = execute_query(
        CLEAN_DB,
        "SELECT COUNT(*) FROM orders"
    )

    payments = execute_query(
        CLEAN_DB,
        "SELECT COUNT(*) FROM payments"
    )

    assert orders[0][0] == 10000
    assert payments[0][0] == 10000


def test_incident_database():

    orders = execute_query(
        INCIDENT_DB,
        "SELECT COUNT(*) FROM orders"
    )

    payments = execute_query(
        INCIDENT_DB,
        "SELECT COUNT(*) FROM payments"
    )

    violations = execute_query(
        INCIDENT_DB,
        "PRAGMA foreign_key_check"
    )

    assert orders[0][0] == 10000
    assert payments[0][0] == 9970
    assert violations == []


def test_incident_ground_truth():

    ground_truth = json.loads(
        GROUND_TRUTH.read_text(encoding="utf-8")
    )

    missing = execute_query(
        INCIDENT_DB,
        """
        SELECT o.order_id
        FROM orders o
        LEFT JOIN payments p
            ON o.order_id = p.order_id
        WHERE p.payment_id IS NULL
        """
    )

    missing_ids = {
        row[0] for row in missing
    }

    assert len(missing_ids) == 30

    assert missing_ids == set(
        ground_truth["affected_order_ids"]
    )

    assert len(missing_ids) == (
        ground_truth["expected_missing_payments"]
    )