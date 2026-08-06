import re
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path


DB_PATH = Path("database") / "memory.db"


def _connect():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)


def init_memory_db():
    with _connect() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS customer_profile (
                customer_id TEXT PRIMARY KEY,
                name TEXT,
                updated_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS conversation_turns (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )


def _now_iso():
    return datetime.now(timezone.utc).isoformat()


def extract_name(text: str):
    patterns = [
        r"\bmy name is ([A-Za-z][A-Za-z '-]{0,40})(?:[.!?,]|$)",
        r"\bcall me ([A-Za-z][A-Za-z '-]{0,40})(?:[.!?,]|$)",
    ]

    for pattern in patterns:
        match = re.search(pattern, text, flags=re.IGNORECASE)
        if match:
            return match.group(1).strip(" .")

    return None


def remember_customer_name(customer_id: str, name: str):
    with _connect() as conn:
        conn.execute(
            """
            INSERT INTO customer_profile (customer_id, name, updated_at)
            VALUES (?, ?, ?)
            ON CONFLICT(customer_id)
            DO UPDATE SET name = excluded.name, updated_at = excluded.updated_at
            """,
            (customer_id, name, _now_iso()),
        )


def get_customer_profile(customer_id: str):
    with _connect() as conn:
        row = conn.execute(
            "SELECT name FROM customer_profile WHERE customer_id = ?",
            (customer_id,),
        ).fetchone()

    return {"name": row[0]} if row else {"name": None}


def save_turn(customer_id: str, role: str, content: str):
    with _connect() as conn:
        conn.execute(
            """
            INSERT INTO conversation_turns (customer_id, role, content, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (customer_id, role, content, _now_iso()),
        )


def count_customer_contacts(customer_id: str, days: int = 7):
    since = datetime.now(timezone.utc) - timedelta(days=days)

    with _connect() as conn:
        row = conn.execute(
            """
            SELECT COUNT(*)
            FROM conversation_turns
            WHERE customer_id = ?
              AND role = 'user'
              AND created_at >= ?
            """,
            (customer_id, since.isoformat()),
        ).fetchone()

    return int(row[0])


def get_recent_turns(customer_id: str, limit: int = 6):
    with _connect() as conn:
        rows = conn.execute(
            """
            SELECT role, content, created_at
            FROM conversation_turns
            WHERE customer_id = ?
            ORDER BY id DESC
            LIMIT ?
            """,
            (customer_id, limit),
        ).fetchall()

    return [
        {"role": role, "content": content, "created_at": created_at}
        for role, content, created_at in reversed(rows)
    ]


def record_user_message(customer_id: str, content: str):
    init_memory_db()
    save_turn(customer_id, "user", content)

    name = extract_name(content)
    if name:
        remember_customer_name(customer_id, name)

    profile = get_customer_profile(customer_id)
    contact_count = count_customer_contacts(customer_id)
    recent_turns = get_recent_turns(customer_id)

    return {
        "customer_name": profile["name"],
        "contact_count_7d": contact_count,
        "recent_turns": recent_turns,
    }


def build_memory_context(customer_id: str):
    init_memory_db()
    profile = get_customer_profile(customer_id)
    recent_turns = get_recent_turns(customer_id)

    lines = []
    if profile["name"]:
        lines.append(f"Known customer name: {profile['name']}")

    if recent_turns:
        lines.append("Recent conversation:")
        for turn in recent_turns:
            lines.append(f"- {turn['role']}: {turn['content']}")

    return "\n".join(lines)
