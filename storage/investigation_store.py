import json
import uuid
import sqlite3
import argparse

from pathlib import Path
from datetime import datetime, timezone
from contextlib import contextmanager


BASE_DIR = Path(__file__).resolve().parents[1]

DB_PATH = BASE_DIR / "data" / "investigations.db"


SCHEMA = """
CREATE TABLE IF NOT EXISTS investigations (
    run_id TEXT PRIMARY KEY,
    incident_id TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    workflow_status TEXT NOT NULL,
    approval_status TEXT NOT NULL,
    reviewer TEXT,
    review_comment TEXT,
    decided_at TEXT,
    state_json TEXT NOT NULL,
    CHECK (
        approval_status IN (
            'pending',
            'approved',
            'rejected',
            'not_required'
        )
    )
)
"""


def utc_now():

    return datetime.now(timezone.utc).isoformat()


@contextmanager
def open_store(db_path=None):

    path = Path(db_path or DB_PATH)

    path.parent.mkdir(
        parents=True,
        exist_ok=True
    )

    connection = sqlite3.connect(path)

    connection.row_factory = sqlite3.Row

    try:

        with connection:

            connection.execute(SCHEMA)

            yield connection

    finally:

        connection.close()


def save_investigation(state, db_path=None):

    run_id = str(uuid.uuid4())

    timestamp = utc_now()

    approval_status = "not_required"

    if (
        state["status"] == "reported"
        and state["approval_required"]
    ):

        approval_status = "pending"

    with open_store(db_path) as connection:

        connection.execute(
            """
            INSERT INTO investigations (
                run_id,
                incident_id,
                created_at,
                updated_at,
                workflow_status,
                approval_status,
                state_json
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                run_id,
                state["incident_id"],
                timestamp,
                timestamp,
                state["status"],
                approval_status,
                json.dumps(
                    state,
                    ensure_ascii=False
                )
            )
        )

    return run_id


def get_investigation(run_id, db_path=None):

    with open_store(db_path) as connection:

        row = connection.execute(
            """
            SELECT *
            FROM investigations
            WHERE run_id = ?
            """,
            (run_id,)
        ).fetchone()

    if row is None:

        raise KeyError("Investigation not found")

    result = dict(row)

    result["state"] = json.loads(
        result.pop("state_json")
    )

    return result


def list_investigations(db_path=None):

    with open_store(db_path) as connection:

        rows = connection.execute(
            """
            SELECT
                run_id,
                incident_id,
                created_at,
                workflow_status,
                approval_status,
                reviewer
            FROM investigations
            ORDER BY created_at DESC
            """
        ).fetchall()

    return [dict(row) for row in rows]


def record_decision(
    run_id,
    decision,
    reviewer,
    comment="",
    db_path=None
):

    if decision not in {
        "approved",
        "rejected"
    }:

        raise ValueError("Invalid decision")

    if not reviewer.strip():

        raise ValueError("Reviewer is required")

    timestamp = utc_now()

    with open_store(db_path) as connection:

        cursor = connection.execute(
            """
            UPDATE investigations
            SET
                approval_status = ?,
                reviewer = ?,
                review_comment = ?,
                decided_at = ?,
                updated_at = ?
            WHERE run_id = ?
            AND approval_status = 'pending'
            """,
            (
                decision,
                reviewer,
                comment,
                timestamp,
                timestamp,
                run_id
            )
        )

        if cursor.rowcount != 1:

            raise ValueError(
                "Investigation not found or "
                "no pending approval"
            )

    return get_investigation(
        run_id,
        db_path
    )


def main():

    parser = argparse.ArgumentParser()

    commands = parser.add_subparsers(
        dest="command",
        required=True
    )

    commands.add_parser("list")

    show_parser = commands.add_parser("show")

    show_parser.add_argument("run_id")

    review_parser = commands.add_parser("review")

    review_parser.add_argument("run_id")

    review_parser.add_argument(
        "--decision",
        required=True,
        choices=["approved", "rejected"]
    )

    review_parser.add_argument(
        "--reviewer",
        required=True
    )

    review_parser.add_argument(
        "--comment",
        default=""
    )

    args = parser.parse_args()

    try:

        if args.command == "list":

            result = list_investigations()

        elif args.command == "show":

            result = get_investigation(
                args.run_id
            )

        else:

            result = record_decision(
                args.run_id,
                args.decision,
                args.reviewer,
                args.comment
            )

        print(
            json.dumps(
                result,
                indent=2,
                ensure_ascii=False
            )
        )

    except (ValueError, KeyError) as exc:

        parser.error(str(exc))


if __name__ == "__main__":

    main()