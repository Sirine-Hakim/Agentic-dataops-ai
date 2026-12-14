from pathlib import Path
from contextlib import closing
from time import monotonic

import sqlite3


DB_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "dataops.db"
)

ALLOWED_TABLES = {
    "customers",
    "products",
    "orders",
    "order_items",
    "payments"
}


def connect_database():
    """Open the SQLite database in read-only mode."""

    connection = sqlite3.connect(
        DB_PATH.as_uri() + "?mode=ro",
        uri=True
    )

    connection.row_factory = sqlite3.Row

    connection.execute("PRAGMA query_only = ON")

    return connection


def get_database_schema():
    """Return table structures and foreign key relationships."""

    schema = {}

    with closing(connect_database()) as connection:

        for table in sorted(ALLOWED_TABLES):

            columns = connection.execute(
                f"PRAGMA table_info({table})"
            ).fetchall()

            foreign_keys = connection.execute(
                f"PRAGMA foreign_key_list({table})"
            ).fetchall()

            schema[table] = {
                "columns": [dict(row) for row in columns],
                "foreign_keys": [
                    dict(row) for row in foreign_keys
                ]
            }

    return schema


def sql_authorizer(action, arg1, arg2, database, source):
    """Restrict SQL operations to authorized reads."""

    if action == sqlite3.SQLITE_READ:

        if arg1 in ALLOWED_TABLES:
            return sqlite3.SQLITE_OK

        return sqlite3.SQLITE_DENY

    if action == sqlite3.SQLITE_FUNCTION:

        if (arg2 or "").lower() in {
            "load_extension",
            "readfile",
            "writefile"
        }:
            return sqlite3.SQLITE_DENY

        return sqlite3.SQLITE_OK

    if action in {
        sqlite3.SQLITE_SELECT,
        sqlite3.SQLITE_RECURSIVE
    }:
        return sqlite3.SQLITE_OK

    return sqlite3.SQLITE_DENY


def execute_sql(query: str, max_rows: int = 100):
    """Execute an authorized read-only SQL query."""

    query = query.strip()

    if not query:
        raise ValueError("SQL query cannot be empty")

    first_word = query.split(maxsplit=1)[0].upper()

    if first_word not in {"SELECT", "WITH"}:
        raise ValueError("Only read-only queries are allowed")

    if not isinstance(max_rows, int) or not 1 <= max_rows <= 500:
        raise ValueError("max_rows must be between 1 and 500")

    with closing(connect_database()) as connection:

        connection.set_authorizer(sql_authorizer)

        start_time = monotonic()

        # Interrupt expensive queries
        connection.set_progress_handler(
            lambda: int(monotonic() - start_time > 2),
            1000
        )

        try:
            cursor = connection.execute(query)

            columns = [
                column[0]
                for column in cursor.description
            ]

            rows = cursor.fetchmany(max_rows + 1)

            return {
                "columns": columns,
                "rows": [
                    list(row) for row in rows[:max_rows]
                ],
                "returned_rows": min(len(rows), max_rows),
                "truncated": len(rows) > max_rows
            }

        except sqlite3.DatabaseError as error:
            raise ValueError(
                f"SQL query rejected or failed: {error}"
            ) from error