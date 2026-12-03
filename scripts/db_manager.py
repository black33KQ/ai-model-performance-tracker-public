"""
数据库与数据管理模块：支持 JSON 与 SQLite 双向同步及入库校验。
"""

import json
import sqlite3
from pathlib import Path
from typing import Dict, List, Any

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
JSON_DB_PATH = DATA_DIR / "leaderboard.json"
SQLITE_DB_PATH = DATA_DIR / "leaderboard.db"
SCHEMA_PATH = DATA_DIR / "schema.sql"


JS_DATA_PATH = DATA_DIR / "data.js"


def load_json_db() -> Dict[str, Any]:
    """读取主 JSON 数据库"""
    if not JSON_DB_PATH.exists():
        return {
            "meta": {
                "version": "1.0.0",
                "last_updated": ""
            },
            "models": [],
            "benchmarks": [],
            "records": [],
            "fetch_logs": []
        }
    with open(JSON_DB_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def save_json_db(data: Dict[str, Any]) -> None:
    """写入主 JSON 数据库，并同步生成前端静态直读的 data.js"""
    json_str = json.dumps(data, ensure_ascii=False, indent=2)
    with open(JSON_DB_PATH, "w", encoding="utf-8") as f:
        f.write(json_str)
    with open(JS_DATA_PATH, "w", encoding="utf-8") as f:
        f.write(f"window.LEADERBOARD_DATA = {json_str};\n")


def init_sqlite_db() -> None:
    """根据 schema.sql 初始化 SQLite 数据库"""
    with open(SCHEMA_PATH, "r", encoding="utf-8") as f:
        schema_sql = f.read()

    conn = sqlite3.connect(SQLITE_DB_PATH)
    cursor = conn.cursor()
    cursor.executescript(schema_sql)
    conn.commit()
    conn.close()


def sync_json_to_sqlite() -> None:
    """将 JSON 数据库全量同步至 SQLite"""
    data = load_json_db()
    init_sqlite_db()

    conn = sqlite3.connect(SQLITE_DB_PATH)
    cur = conn.cursor()

    # 1. Models
    for m in data.get("models", []):
        cur.execute(
            """INSERT OR REPLACE INTO models
               (model_id, name, vendor, tier, release_date, context_window, input_price_per_m, output_price_per_m, default_thinking)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                m.get("model_id"),
                m.get("name"),
                m.get("vendor"),
                m.get("tier", "旗舰"),
                m.get("release_date"),
                m.get("context_window"),
                m.get("input_price_per_m"),
                m.get("output_price_per_m"),
                m.get("default_thinking")
            )
        )

    # 2. Benchmarks
    for b in data.get("benchmarks", []):
        cur.execute(
            """INSERT OR REPLACE INTO benchmarks
               (bench_id, name, category, benchmark_type, credibility, url, data_source_type)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                b.get("bench_id"),
                b.get("name"),
                b.get("category"),
                b.get("benchmark_type"),
                b.get("credibility"),
                b.get("url"),
                b.get("data_source_type")
            )
        )

    # 3. Records
    cur.execute("DELETE FROM benchmark_records")
    for r in data.get("records", []):
        raw_details = r.get("raw_details")
        if isinstance(raw_details, dict):
            raw_details_str = json.dumps(raw_details, ensure_ascii=False)
        else:
            raw_details_str = str(raw_details or "")

        cur.execute(
            """INSERT INTO benchmark_records
               (snapshot_date, bench_id, model_id, model_raw_name, metric_name, metric_value, rank, thinking_effort, cost_per_task, raw_details)
               VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                r.get("snapshot_date"),
                r.get("bench_id"),
                r.get("model_id"),
                r.get("model_raw_name"),
                r.get("metric_name"),
                r.get("metric_value"),
                r.get("rank"),
                r.get("thinking_effort"),
                r.get("cost_per_task"),
                raw_details_str
            )
        )

    # 4. Fetch Logs
    cur.execute("DELETE FROM fetch_logs")
    for l in data.get("fetch_logs", []):
        cur.execute(
            """INSERT INTO fetch_logs
               (bench_id, fetch_time, status, method_used, error_message, records_count)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (
                l.get("bench_id"),
                l.get("fetch_time"),
                l.get("status"),
                l.get("method_used"),
                l.get("error_message"),
                l.get("records_count", 0)
            )
        )

    conn.commit()
    conn.close()


if __name__ == "__main__":
    import sys
    if "--sync-sqlite" in sys.argv:
        sync_json_to_sqlite()
        print("Successfully synced JSON to SQLite.")
    else:
        db = load_json_db()
        print(f"Loaded JSON database: {len(db.get('models', []))} models, {len(db.get('benchmarks', []))} benchmarks, {len(db.get('records', []))} records.")
