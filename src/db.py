import os
import sqlite3
from datetime import datetime
from typing import Any, Dict, List


def _format_query_date(iso_date: str) -> str:
    parsed = datetime.strptime(iso_date, "%Y-%m-%d")
    return parsed.strftime("%Y-%m-%d")


def get_monthly_revenue(db_path: str, start_date: str, end_date: str) -> List[Dict[str, Any]]:
    query_file = os.path.join("queries", "monthly_summary.sql")
    with open(query_file, "r", encoding="utf-8") as f:
        sql = f.read()

    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()

    params = {
        "start_date": _format_query_date(start_date),
        "end_date": _format_query_date(end_date),
    }
    rows = [dict(row) for row in cur.execute(sql, params).fetchall()]
    conn.close()
    return rows
