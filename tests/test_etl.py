import os
import shutil
import sqlite3
import tempfile
import pytest
from scripts.seed_db import seed_database
from src.db import get_monthly_revenue
from src.importer import import_orders_csv


def test_october_monthly_revenue_reconciles_mixed_dates_without_mutation():
    with tempfile.TemporaryDirectory() as tmpdir:
        db_file = os.path.join(tmpdir, "sales.db")
        seed_database(db_file)

        conn = sqlite3.connect(db_file)
        legacy_before = conn.execute(
            "SELECT COUNT(*) FROM orders WHERE order_date LIKE '%/%/%'"
        ).fetchone()[0]
        expected_total = conn.execute("""
            SELECT ROUND(SUM(amount - discount), 2)
            FROM orders
            WHERE status = 'COMPLETED'
              AND (
                CASE
                  WHEN instr(order_date, '/') > 0 THEN
                    substr(order_date, 7, 4) || '-' || substr(order_date, 4, 2) || '-' || substr(order_date, 1, 2)
                  ELSE order_date
                END
              ) BETWEEN '2026-10-01' AND '2026-10-31'
        """).fetchone()[0]
        conn.close()

        results = get_monthly_revenue(db_file, "2026-10-01", "2026-10-31")
        actual_total = round(sum(r["net_revenue"] for r in results), 2)
        assert actual_total == expected_total

        conn = sqlite3.connect(db_file)
        legacy_after = conn.execute(
            "SELECT COUNT(*) FROM orders WHERE order_date LIKE '%/%/%'"
        ).fetchone()[0]
        conn.close()
        assert legacy_after == legacy_before


def test_import_csv_handles_amendments_duplicates_and_null_discounts():
    with tempfile.TemporaryDirectory() as tmpdir:
        db_file = os.path.join(tmpdir, "sales.db")
        seed_database(db_file)
        csv_copy = os.path.join(tmpdir, "incoming.csv")
        shutil.copy(os.path.join("data", "incoming_orders.csv"), csv_copy)

        stats = import_orders_csv(db_file, csv_copy)
        assert stats == {"inserted": 3, "updated": 1, "skipped": 1}

        conn = sqlite3.connect(db_file)
        ord_1001_amt = conn.execute(
            "SELECT amount FROM orders WHERE order_id = 'ORD-1001'"
        ).fetchone()[0]
        ord_1005_status = conn.execute(
            "SELECT status FROM orders WHERE order_id = 'ORD-1005'"
        ).fetchone()[0]
        conn.close()

        assert ord_1001_amt == 500.00
        assert ord_1005_status == "COMPLETED"


def test_import_csv_rolls_back_atomically_on_corrupt_row():
    with tempfile.TemporaryDirectory() as tmpdir:
        db_file = os.path.join(tmpdir, "sales.db")
        seed_database(db_file)
        corrupt_csv = os.path.join(tmpdir, "corrupt.csv")
        shutil.copy(os.path.join("data", "incoming_orders_corrupt.csv"), corrupt_csv)

        with pytest.raises(ValueError):
            import_orders_csv(db_file, corrupt_csv)

        conn = sqlite3.connect(db_file)
        partial = conn.execute(
            "SELECT COUNT(*) FROM orders WHERE order_id = 'ORD-3001'"
        ).fetchone()[0]
        conn.close()
        assert partial == 0
