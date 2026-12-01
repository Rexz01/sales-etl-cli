import csv
import sqlite3
from typing import Dict


def import_orders_csv(db_path: str, csv_path: str) -> Dict[str, int]:
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    inserted = 0

    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            discount = float(row["discount"])
            cur.execute(
                """
                INSERT INTO orders (order_id, customer_id, order_date, amount, discount, status)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    row["order_id"].strip(),
                    row["customer_id"].strip(),
                    row["order_date"].strip(),
                    float(row["amount"]),
                    discount,
                    row["status"].strip(),
                ),
            )
            conn.commit()
            inserted += 1

    conn.close()
    return {"inserted": inserted, "updated": 0, "skipped": 0}
