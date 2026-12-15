from pathlib import Path
from contextlib import closing

import sqlite3
import json


BASE_DIR = Path(__file__).resolve().parents[1]

SOURCE_DB = BASE_DIR / "data" / "dataops.db"

INCIDENT_DIR = BASE_DIR / "data" / "incidents"
LOG_DIR = BASE_DIR / "data" / "logs"
EVALUATION_DIR = BASE_DIR / "data" / "evaluation"

INCIDENT_ID = "INC001"
INCIDENT_DATE = "2026-11-20"
MISSING_PAYMENTS = 30

INCIDENT_DB = INCIDENT_DIR / f"{INCIDENT_ID}.db"


def inject_missing_payments():

    # Create output directories
    for directory in [
        INCIDENT_DIR,
        LOG_DIR,
        EVALUATION_DIR
    ]:
        directory.mkdir(parents=True, exist_ok=True)

    if not SOURCE_DB.exists():
        raise FileNotFoundError("Clean database not found")

    # Recreate the generated incident snapshot
    INCIDENT_DB.unlink(missing_ok=True)

    # Copy the clean database
    with closing(
        sqlite3.connect(
            SOURCE_DB.as_uri() + "?mode=ro",
            uri=True
        )
    ) as source:

        with closing(
            sqlite3.connect(INCIDENT_DB)
        ) as target:

            source.backup(target)

    # Inject anomaly into the copied database only
    with closing(
        sqlite3.connect(INCIDENT_DB)
    ) as conn:

        conn.execute("PRAGMA foreign_keys = ON")

        query = """
            SELECT
                p.payment_id,
                p.order_id,
                p.amount_cents
            FROM payments p
            JOIN orders o
                ON p.order_id = o.order_id
            WHERE DATE(o.order_date) = ?
            ORDER BY p.order_id
            LIMIT ?
        """

        affected = conn.execute(
            query,
            (INCIDENT_DATE, MISSING_PAYMENTS)
        ).fetchall()

        if len(affected) != MISSING_PAYMENTS:
            raise ValueError("Not enough payments to inject incident")

        with conn:

            conn.executemany(
                "DELETE FROM payments WHERE payment_id = ?",
                [(row[0],) for row in affected]
            )

        missing_count = conn.execute("""
            SELECT COUNT(*)
            FROM orders o
            LEFT JOIN payments p
                ON o.order_id = p.order_id
            WHERE p.payment_id IS NULL
        """).fetchone()[0]

    # Generate ground truth for evaluation
    ground_truth = {
        "incident_id": INCIDENT_ID,
        "anomaly_type": "missing_payments",
        "affected_date": INCIDENT_DATE,
        "expected_missing_payments": MISSING_PAYMENTS,
        "affected_order_ids": [
            row[1] for row in affected
        ],
        "missing_amount_cents": sum(
            row[2] for row in affected
        ),
        "expected_root_cause": "ETL payment batch timeout"
    }

    (EVALUATION_DIR / f"{INCIDENT_ID}.json").write_text(
        json.dumps(ground_truth, indent=2),
        encoding="utf-8"
    )

    # Generate simulated ETL logs
    logs = [
        {
            "timestamp": "2026-11-21T02:00:00Z",
            "pipeline": "payments_ingestion",
            "run_id": "RUN001",
            "level": "INFO",
            "message": "Payment batch ingestion started."
        },
        {
            "timestamp": "2026-11-21T02:01:00Z",
            "pipeline": "payments_ingestion",
            "run_id": "RUN001",
            "level": "ERROR",
            "message": "Payment batch timeout. 30 records were not ingested."
        }
    ]

    log_path = LOG_DIR / f"{INCIDENT_ID}.jsonl"

    log_path.write_text(
        "\n".join(json.dumps(log) for log in logs) + "\n",
        encoding="utf-8"
    )

    print(f"Incident created: {INCIDENT_ID}")
    print(f"Missing payments: {missing_count}")
    print(f"Incident database: {INCIDENT_DB}")
    print("Clean database preserved.")


if __name__ == "__main__":
    inject_missing_payments()