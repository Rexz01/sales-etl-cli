import csv
import sqlite3
from typing import Dict

def _parse_discount(raw :str) -> float:
    val=(raw or"").strip()
    if val=="" or val.upper()=="NULL":
        return 0.0
    num= float(val)
    if num<0:
        raise ValueError(f"Discount cannot be negative: {num}")
    return num
def import_orders_csv(db_path: str, csv_path: str) -> Dict[str, int]:
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON")
    cur = conn.cursor()
    inserted = updated = skipped = 0

    try:
        conn.execute("BEGIN TRANSACTION")
        with open(csv_path, "r", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                order_id = row["order_id"].strip()
                customer_id = row["customer_id"].strip()
                order_date = row["order_date"].strip()
                amount = float(row["amount"].strip())
                discount = _parse_discount(row.get("discount", ""))
                status = row["status"].strip().upper()

                existing=cur.execute("select  status from orders where order_id=?",(order_id,)).fetchone()

                if existing is not None:
                    if existing[0]=="PENDING" and status=="COMPLETED":
                        cur.execute("update orders set status=? where order_id=?",(status,order_id))    
                        updated += 1
                    else:
                        skipped += 1
                    continue

                cur.execute("""
                    INSERT OR REPLACE INTO orders (order_id, customer_id, order_date, amount, discount, status)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (order_id, customer_id, order_date, amount, discount, status))
                inserted += 1
        conn.commit()
    except Exception :
        conn.rollback()
        raise   
    finally:
         conn.close()
    return {"inserted": inserted, "updated": updated, "skipped": skipped}
    