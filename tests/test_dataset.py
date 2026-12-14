from pathlib import Path

import pandas as pd
import pytest


DATA_DIR = Path(__file__).resolve().parents[1] / "data" / "raw"


# Load datasets
@pytest.fixture(scope="module")
def datasets():
    return {
        name: pd.read_csv(DATA_DIR / f"{name}.csv")
        for name in [
            "customers",
            "products",
            "orders",
            "order_items",
            "payments"
        ]
    }


# Test 1: Dataset sizes
def test_dataset_sizes(datasets):

    assert len(datasets["customers"]) == 1000
    assert len(datasets["products"]) == 100
    assert len(datasets["orders"]) == 10000
    assert len(datasets["payments"]) == 10000

    assert 10000 <= len(datasets["order_items"]) <= 40000


# Test 2: Missing values
def test_no_missing_values(datasets):

    for name, df in datasets.items():

        assert not df.isnull().any().any(), (
            f"Missing values detected in {name}"
        )


# Test 3: Primary key uniqueness
def test_primary_keys(datasets):

    primary_keys = {
        "customers": "customer_id",
        "products": "product_id",
        "orders": "order_id",
        "order_items": "item_id",
        "payments": "payment_id"
    }

    for name, key in primary_keys.items():

        assert datasets[name][key].is_unique, (
            f"Duplicate primary key in {name}"
        )


# Test 4: Referential integrity
def test_foreign_keys(datasets):

    customers = datasets["customers"]
    products = datasets["products"]
    orders = datasets["orders"]
    items = datasets["order_items"]
    payments = datasets["payments"]

    assert orders["customer_id"].isin(
        customers["customer_id"]
    ).all()

    assert items["order_id"].isin(
        orders["order_id"]
    ).all()

    assert items["product_id"].isin(
        products["product_id"]
    ).all()

    assert payments["order_id"].isin(
        orders["order_id"]
    ).all()


# Test 5: Financial consistency
def test_financial_consistency(datasets):

    items = datasets["order_items"]
    orders = datasets["orders"]
    payments = datasets["payments"]

    # Verify item subtotals
    assert (
        items["quantity"] * items["unit_price_cents"]
        == items["subtotal_cents"]
    ).all()

    # Verify order totals
    expected_totals = (
        items.groupby("order_id")["subtotal_cents"].sum()
    )

    actual_totals = (
        orders.set_index("order_id")["total_amount_cents"]
    )

    pd.testing.assert_series_equal(
        expected_totals.sort_index(),
        actual_totals.sort_index(),
        check_names=False
    )

    # Verify payment uniqueness
    assert payments["order_id"].is_unique

    # Verify payment amounts
    payment_totals = (
        payments.set_index("order_id")["amount_cents"]
    )

    pd.testing.assert_series_equal(
        payment_totals.sort_index(),
        actual_totals.sort_index(),
        check_names=False
    )