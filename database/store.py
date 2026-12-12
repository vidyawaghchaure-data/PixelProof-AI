"""SQLite storage for analysis history."""
import json
import sqlite3
from pathlib import Path

from config import Config


def _conn():
    Path(Config.HISTORY_DB).parent.mkdir(parents=True, exist_ok=True)
    con = sqlite3.connect(Config.HISTORY_DB)
    con.row_factory = sqlite3.Row
    con.execute(
        """CREATE TABLE IF NOT EXISTS analyses (
            id TEXT PRIMARY KEY,
            filename TEXT,
            media_type TEXT,
            ai_probability REAL,
            verdict TEXT,
            risk_level TEXT,
            created_at TEXT,
            result_json TEXT
        )"""
    )
    return con


def save(result: dict):
    with _conn() as con:
        con.execute(
            "INSERT OR REPLACE INTO analyses VALUES (?,?,?,?,?,?,?,?)",
            (
                result["id"], result["filename"], result["media_type"],
                result["ai_probability"], result["verdict"], result["risk_level"],
                result["created_at"], json.dumps(result),
            ),
        )


def get(rid: str):
    with _conn() as con:
        row = con.execute("SELECT result_json FROM analyses WHERE id=?", (rid,)).fetchone()
    return json.loads(row["result_json"]) if row else None


def list_recent(limit: int = 100):
    with _conn() as con:
        rows = con.execute(
            "SELECT id, filename, media_type, ai_probability, verdict, risk_level, created_at "
            "FROM analyses ORDER BY created_at DESC LIMIT ?", (limit,)
        ).fetchall()
    return [dict(r) for r in rows]


def delete(rid: str):
    with _conn() as con:
        con.execute("DELETE FROM analyses WHERE id=?", (rid,))


def stats():
    with _conn() as con:
        rows = con.execute("SELECT ai_probability, media_type, risk_level FROM analyses").fetchall()
    total = len(rows)
    return {
        "total": total,
        "ai_detected": sum(1 for r in rows if r["risk_level"] == "High"),
        "suspicious": sum(1 for r in rows if r["risk_level"] == "Medium"),
        "authentic": sum(1 for r in rows if r["risk_level"] == "Low"),
        "images": sum(1 for r in rows if r["media_type"] == "image"),
        "videos": sum(1 for r in rows if r["media_type"] == "video"),
        "avg_ai_probability": round(sum(r["ai_probability"] for r in rows) / total, 1) if total else 0,
    }
