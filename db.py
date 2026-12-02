# db.py — SQLite Persistence & Offline Queue for CareGrid 360
import json
import sqlite3
from datetime import datetime
from pathlib import Path

DB_PATH = Path("caregrid.db")
OFFLINE_QUEUE_PATH = Path("offline_queue.json")


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS clinical_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                created_at TEXT NOT NULL,
                patient_label TEXT NOT NULL,
                language TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'Pending Clinician Review',
                clinician_note TEXT DEFAULT '',
                record_json TEXT NOT NULL,
                audit_json TEXT NOT NULL
            )
            """
        )
        conn.commit()


def save_record(patient_label: str, language: str, record: dict, audit: dict) -> int:
    init_db()
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO clinical_records
                (created_at, patient_label, language, status, record_json, audit_json)
            VALUES (?, ?, ?, 'Pending Clinician Review', ?, ?)
            """,
            (
                created_at,
                patient_label,
                language,
                json.dumps(record),
                json.dumps(audit),
            ),
        )
        conn.commit()
        return int(cursor.lastrowid)


def list_records() -> list[dict]:
    init_db()
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM clinical_records ORDER BY id DESC"
        ).fetchall()

    results = []
    for r in rows:
        results.append(
            {
                "id": r["id"],
                "created_at": r["created_at"],
                "patient_label": r["patient_label"],
                "language": r["language"],
                "status": r["status"],
                "clinician_note": r["clinician_note"],
                "record": json.loads(r["record_json"]),
                "audit": json.loads(r["audit_json"]),
            }
        )
    return results


def update_clinician_review(record_id: int, status: str, clinician_note: str) -> None:
    init_db()
    with get_connection() as conn:
        conn.execute(
            """
            UPDATE clinical_records
            SET status = ?, clinician_note = ?
            WHERE id = ?
            """,
            (status, clinician_note, record_id),
        )
        conn.commit()


def queue_offline_submission(payload: dict) -> int:
    queue = load_offline_queue()
    payload["queued_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    queue.append(payload)
    OFFLINE_QUEUE_PATH.write_text(json.dumps(queue, indent=2), encoding="utf-8")
    return len(queue)


def load_offline_queue() -> list[dict]:
    if not OFFLINE_QUEUE_PATH.exists():
        return []
    try:
        data = json.loads(OFFLINE_QUEUE_PATH.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except json.JSONDecodeError:
        return []


def clear_offline_queue() -> None:
    if OFFLINE_QUEUE_PATH.exists():
        OFFLINE_QUEUE_PATH.unlink()