from pathlib import Path
from datetime import datetime, timedelta
import random

import pandas as pd
from faker import Faker


# === Configuration ===

SEED = 42

NUM_CUSTOMERS = 1000
NUM_PRODUCTS = 100
NUM_ORDERS = 10000

START_DATE = datetime(2026, 9, 1)
NUM_DAYS = 90

OUTPUT_DIR = Path(__file__).resolve().parents[1] / "data" / "raw"

random.seed(SEED)

fake = Faker("fr_FR")
fake.seed_instance(SEED)

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# === Customers ===

customers = [
    {
        "customer_id": i,
        "name": fake.name(),
        "email": f"customer{i}@example.com",
        "city": fake.city()
    }
    for i in range(1, NUM_CUSTOMERS + 1)
]


# === Products ===

categories = [
    "Electronics",
    "Clothing",
    "Home",
    "Sports",
    "Beauty"
]

products = []

for i in range(1, NUM_PRODUCTS + 1):

    category = random.choice(categories)

    products.append({
        "product_id": i,
        "name": f"{category} Product {i}",
        "category": category,
        "price_cents": random.randint(500, 50000)
    })


# === Orders, Order Items and Payments ===

orders = []
order_items = []
payments = []

item_id = 1

for order_id in range(1, NUM_ORDERS + 1):

    customer_id = random.randint(1, NUM_CUSTOMERS)

    order_date = START_DATE + timedelta(
        days=random.randrange(NUM_DAYS),
        seconds=random.randrange(86400)
    )

    selected_products = random.sample(
        products,
        k=random.randint(1, 4)
    )

    total_amount = 0

    for product in selected_products:

        quantity = random.randint(1, 3)
        unit_price = product["price_cents"]

        subtotal = quantity * unit_price
        total_amount += subtotal

        order_items.append({
            "item_id": item_id,
            "order_id": order_id,
            "product_id": product["product_id"],
            "quantity": quantity,
            "unit_price_cents": unit_price,
            "subtotal_cents": subtotal
        })

        item_id += 1

    orders.append({
        "order_id": order_id,
        "customer_id": customer_id,
        "order_date": order_date,
        "total_amount_cents": total_amount
    })

    payments.append({
        "payment_id": order_id,
        "order_id": order_id,
        "amount_cents": total_amount,
        "payment_method": random.choice([
            "credit_card",
            "paypal",
            "bank_transfer"
        ]),
        "status": "paid"
    })


# === Export datasets ===

datasets = {
    "customers": customers,
    "products": products,
    "orders": orders,
    "order_items": order_items,
    "payments": payments
}

for name, records in datasets.items():

    df = pd.DataFrame(records)

    df.to_csv(
        OUTPUT_DIR / f"{name}.csv",
        index=False
    )

    print(f"{name}: {len(df)} rows generated")

print("\nDataset generation completed successfully!")