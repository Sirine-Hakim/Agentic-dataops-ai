from pathlib import Path
from contextlib import closing

import sqlite3


BASE_DIR = Path(__file__).resolve().parents[1]

DATASETS = {
    "CLEAN": BASE_DIR / "data" / "dataops.db",
    "INC001": BASE_DIR / "data" / "incidents" / "INC001.db"
}


def connect_dataset(dataset_id):

    if dataset_id not in DATASETS:
        raise ValueError("Unknown dataset identifier")

    db_path = DATASETS[dataset_id]

    if not db_path.exists():
        raise FileNotFoundError("Dataset not found")

    conn = sqlite3.connect(
        db_path.as_uri() + "?mode=ro",
        uri=True
    )

    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA query_only = ON")

    return conn


def detect_missing_payments(
    dataset_id: str,
    max_examples: int = 10
) -> dict:
    """Detect orders without corresponding payments."""

    if not 1 <= max_examples <= 50:
        raise ValueError("max_examples must be between 1 and 50")

    with closing(connect_dataset(dataset_id)) as conn:

        total_orders = conn.execute(
            "SELECT COUNT(*) FROM orders"
        ).fetchone()[0]

        summary = conn.execute("""
            SELECT
                COUNT(*) AS missing_count,
                COALESCE(
                    SUM(o.total_amount_cents), 0
                ) AS missing_amount_cents
            FROM orders o
            LEFT JOIN payments p
                ON o.order_id = p.order_id
            WHERE p.payment_id IS NULL
        """).fetchone()

        examples = conn.execute("""
            SELECT
                o.order_id,
                o.order_date,
                o.total_amount_cents
            FROM orders o
            LEFT JOIN payments p
                ON o.order_id = p.order_id
            WHERE p.payment_id IS NULL
            ORDER BY o.order_id
            LIMIT ?
        """, (max_examples,)).fetchall()

        missing_count = summary["missing_count"]

        missing_rate = (
            missing_count / total_orders * 100
            if total_orders else 0
        )

        return {
            "dataset_id": dataset_id,
            "anomaly_type": "missing_payments",
            "total_orders": total_orders,
            "missing_count": missing_count,
            "missing_rate_percent": round(missing_rate, 2),
            "missing_amount_cents": summary["missing_amount_cents"],
            "sample_orders": [
                dict(row) for row in examples
            ]
        }


def detect_payment_mismatches(
    dataset_id: str
) -> dict:
    """Detect differences between order and payment amounts."""

    with closing(connect_dataset(dataset_id)) as conn:

        result = conn.execute("""
            SELECT
                COUNT(*) AS mismatch_count,
                COALESCE(
                    SUM(
                        ABS(o.total_amount_cents - p.amount_cents)
                    ), 0
                ) AS total_difference_cents
            FROM orders o
            JOIN payments p
                ON o.order_id = p.order_id
            WHERE o.total_amount_cents != p.amount_cents
        """).fetchone()

        return {
            "dataset_id": dataset_id,
            "anomaly_type": "payment_mismatch",
            "mismatch_count": result["mismatch_count"],
            "total_difference_cents":
                result["total_difference_cents"]
        }