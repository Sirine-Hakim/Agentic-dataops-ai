from pathlib import Path

import pandas as pd

from sqlalchemy import (
    create_engine,
    MetaData,
    Table,
    Column,
    Integer,
    String,
    DateTime,
    ForeignKey,
    CheckConstraint,
    event,
    select,
    func
)
from sqlalchemy.engine import URL


# === Configuration ===

BASE_DIR = Path(__file__).resolve().parents[1]

DATA_DIR = BASE_DIR / "data" / "raw"
DB_PATH = BASE_DIR / "data" / "dataops.db"

engine = create_engine(
    URL.create("sqlite", database=str(DB_PATH))
)

metadata = MetaData()


# === Enable foreign key constraints ===

@event.listens_for(engine, "connect")
def enable_foreign_keys(dbapi_connection, connection_record):

    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys = ON")
    cursor.close()


# === Customers table ===

customers = Table(
    "customers",
    metadata,

    Column("customer_id", Integer, primary_key=True),
    Column("name", String, nullable=False),
    Column("email", String, nullable=False, unique=True),
    Column("city", String, nullable=False)
)


# === Products table ===

products = Table(
    "products",
    metadata,

    Column("product_id", Integer, primary_key=True),
    Column("name", String, nullable=False),
    Column("category", String, nullable=False),
    Column("price_cents", Integer, nullable=False),

    CheckConstraint("price_cents > 0")
)


# === Orders table ===

orders = Table(
    "orders",
    metadata,

    Column("order_id", Integer, primary_key=True),

    Column(
        "customer_id",
        Integer,
        ForeignKey("customers.customer_id"),
        nullable=False
    ),

    Column("order_date", DateTime, nullable=False, index=True),
    Column("total_amount_cents", Integer, nullable=False),

    CheckConstraint("total_amount_cents >= 0")
)


# === Order items table ===

order_items = Table(
    "order_items",
    metadata,

    Column("item_id", Integer, primary_key=True),

    Column(
        "order_id",
        Integer,
        ForeignKey("orders.order_id"),
        nullable=False
    ),

    Column(
        "product_id",
        Integer,
        ForeignKey("products.product_id"),
        nullable=False
    ),

    Column("quantity", Integer, nullable=False),
    Column("unit_price_cents", Integer, nullable=False),
    Column("subtotal_cents", Integer, nullable=False),

    CheckConstraint("quantity > 0"),
    CheckConstraint("unit_price_cents >= 0"),
    CheckConstraint(
        "subtotal_cents = quantity * unit_price_cents"
    )
)


# === Payments table ===

payments = Table(
    "payments",
    metadata,

    Column("payment_id", Integer, primary_key=True),

    Column(
        "order_id",
        Integer,
        ForeignKey("orders.order_id"),
        nullable=False,
        unique=True
    ),

    Column("amount_cents", Integer, nullable=False),
    Column("payment_method", String, nullable=False),
    Column("status", String, nullable=False),

    CheckConstraint("amount_cents >= 0")
)


# === Create database and import data ===

def create_database():

    metadata.create_all(engine)

    with engine.begin() as conn:

        # Remove existing generated data
        # Children are deleted before parent tables
        for table in reversed(metadata.sorted_tables):
            conn.execute(table.delete())

        # Import CSV files
        for table in metadata.sorted_tables:

            csv_path = DATA_DIR / f"{table.name}.csv"

            df = pd.read_csv(csv_path)

            if table.name == "orders":
                df["order_date"] = pd.to_datetime(
                    df["order_date"]
                )

            records = df.to_dict(orient="records")

            conn.execute(table.insert(), records)

            row_count = conn.execute(
                select(func.count()).select_from(table)
            ).scalar_one()

            if row_count != len(df):
                raise ValueError(
                    f"Unexpected row count in {table.name}"
                )

            print(
                f"{table.name}: {row_count} records imported"
            )

        violations = conn.exec_driver_sql(
            "PRAGMA foreign_key_check"
        ).fetchall()

        if violations:
            raise ValueError(
                "Foreign key violations detected"
            )

    print(f"\nDatabase created successfully: {DB_PATH}")


if __name__ == "__main__":
    create_database()