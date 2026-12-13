import os
import random
import sqlite3
from datetime import date, timedelta

DB_PATH = os.path.join("data", "sales.db")


def seed_database(db_path: str = DB_PATH) -> None:
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    if os.path.exists(db_path):
        os.remove(db_path)

    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE customers (
            customer_id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            region TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE orders (
            order_id TEXT PRIMARY KEY,
            customer_id TEXT NOT NULL,
            order_date TEXT NOT NULL,
            amount REAL NOT NULL,
            discount REAL NOT NULL DEFAULT 0.0,
            status TEXT NOT NULL,
            FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
        )
    """)

    regions = ["North", "South", "East", "West"]
    customers = [
        (f"CUST-{i:03d}", f"Client {i}", regions[(i - 1) % len(regions)])
        for i in range(1, 11)
    ]
    cur.executemany("INSERT INTO customers VALUES (?, ?, ?)", customers)

    random.seed(42)
    base_date = date(2026, 9, 1)
    orders = []
    for idx in range(1, 101):
        order_id = f"ORD-{1000 + idx}"
        cust_id = f"CUST-{random.randint(1, 10):03d}"
        dt = base_date + timedelta(days=random.randint(0, 89))
        o_date = dt.strftime("%d/%m/%Y") if idx % 4 == 0 else dt.isoformat()
        amount = round(random.uniform(120.0, 1500.0), 2)
        discount = round(random.choice([0.0, 10.0, 25.0, 50.0]), 2)
        status = random.choice(["COMPLETED", "COMPLETED", "COMPLETED", "CANCELLED"])
        if idx == 1:
            amount = 500.00
            status = "COMPLETED"
        elif idx == 5:
            status = "PENDING"
        orders.append((order_id, cust_id, o_date, amount, discount, status))

    cur.executemany("INSERT INTO orders VALUES (?, ?, ?, ?, ?, ?)", orders)
    cur.execute(""" create index if not EXISTS  idx_orders_status_norm_date on orders(
status,
case
	when instr(order_date ,'/')>0 then
	SUBSTR(order_date,7,4 )||'-'||SUBSTR(order_date ,4,2)||'-'||SUBSTR(order_date ,1,2)
	else order_date 
	end)""")
    conn.commit()
    conn.close()
    print(f"Seeded {len(orders)} orders into {db_path}")


if __name__ == "__main__":
    seed_database()
