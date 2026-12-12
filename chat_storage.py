"""SQLite persistence for chatbot conversation history."""

from __future__ import annotations

import json
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


DEFAULT_DB_PATH = Path(__file__).resolve().parent / "data" / "chatbot_history.sqlite3"


def _connect(db_path: Path = DEFAULT_DB_PATH) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            topic TEXT,
            difficulty TEXT,
            matched_question TEXT,
            score REAL,
            example TEXT,
            practice TEXT,
            explain_json TEXT,
            created_at TEXT NOT NULL
        )
        """
    )
    cols = {row["name"] for row in conn.execute("PRAGMA table_info(messages)").fetchall()}
    if "explain_json" not in cols:
        conn.execute("ALTER TABLE messages ADD COLUMN explain_json TEXT")
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS game_progress (
            level_id TEXT PRIMARY KEY,
            xp INTEGER NOT NULL,
            solved_at TEXT NOT NULL
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS mistakes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question TEXT NOT NULL,
            student_answer TEXT NOT NULL,
            correct_answer TEXT NOT NULL,
            explanation TEXT NOT NULL,
            topic TEXT NOT NULL,
            difficulty TEXT NOT NULL,
            created_at TEXT NOT NULL,
            resolved INTEGER NOT NULL DEFAULT 0
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS quiz_attempts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            question_id TEXT NOT NULL,
            topic TEXT NOT NULL,
            difficulty TEXT NOT NULL,
            is_correct INTEGER NOT NULL,
            created_at TEXT NOT NULL
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS daily_challenges (
            challenge_id TEXT PRIMARY KEY,
            completed_at TEXT NOT NULL
        )
        """
    )
    conn.commit()
    return conn


def save_message(
    role: str,
    content: str,
    topic: str | None = None,
    difficulty: str | None = None,
    matched_question: str | None = None,
    score: float | None = None,
    example: str | None = None,
    practice: str | None = None,
    top_matches: list[dict[str, Any]] | None = None,
    matched_terms: list[str] | None = None,
    db_path: Path = DEFAULT_DB_PATH,
) -> None:
    """Append a single chat message to the local SQLite database."""
    timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    explain_payload = None
    if top_matches is not None or matched_terms is not None:
        explain_payload = json.dumps(
            {"top_matches": top_matches or [], "matched_terms": matched_terms or []}
        )

    with closing(_connect(db_path)) as conn:
        conn.execute(
            """
            INSERT INTO messages (
                role, content, topic, difficulty, matched_question,
                score, example, practice, explain_json, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                role,
                content,
                topic,
                difficulty,
                matched_question,
                score,
                example,
                practice,
                explain_payload,
                timestamp,
            ),
        )
        conn.commit()


def load_messages(limit: int = 100, db_path: Path = DEFAULT_DB_PATH) -> list[dict[str, Any]]:
    """Load recent chat messages in chronological order."""
    with closing(_connect(db_path)) as conn:
        rows = conn.execute(
            """
            SELECT role, content, topic, difficulty, matched_question,
                   score, example, practice, explain_json
            FROM messages
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()

    messages = []
    for row in reversed(rows):
        item = dict(row)
        raw_explain = item.pop("explain_json", None)
        if raw_explain:
            try:
                parsed = json.loads(raw_explain)
                item["top_matches"] = parsed.get("top_matches", [])
                item["matched_terms"] = parsed.get("matched_terms", [])
            except json.JSONDecodeError:
                item["top_matches"] = []
                item["matched_terms"] = []
        else:
            item["top_matches"] = []
            item["matched_terms"] = []
        messages.append(item)
    return messages


def clear_messages(db_path: Path = DEFAULT_DB_PATH) -> None:
    """Delete all saved chat messages."""
    with closing(_connect(db_path)) as conn:
        conn.execute("DELETE FROM messages")
        conn.commit()


def save_game_solve(level_id: str, xp: int, db_path: Path = DEFAULT_DB_PATH) -> None:
    """Record a solved coding game level."""
    timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with closing(_connect(db_path)) as conn:
        conn.execute(
            """
            INSERT OR IGNORE INTO game_progress (level_id, xp, solved_at)
            VALUES (?, ?, ?)
            """,
            (level_id, xp, timestamp),
        )
        conn.commit()


def load_solved_levels(db_path: Path = DEFAULT_DB_PATH) -> dict[str, int]:
    """Return a mapping of solved level_id -> xp earned."""
    with closing(_connect(db_path)) as conn:
        rows = conn.execute("SELECT level_id, xp FROM game_progress").fetchall()
    return {row["level_id"]: int(row["xp"]) for row in rows}


def reset_game_progress(db_path: Path = DEFAULT_DB_PATH) -> None:
    """Clear all solved coding game levels."""
    with closing(_connect(db_path)) as conn:
        conn.execute("DELETE FROM game_progress")
        conn.commit()


def save_mistake(
    question: str,
    student_answer: str,
    correct_answer: str,
    explanation: str,
    topic: str,
    difficulty: str = "beginner",
    db_path: Path = DEFAULT_DB_PATH,
) -> None:
    timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with closing(_connect(db_path)) as conn:
        conn.execute(
            """
            INSERT INTO mistakes (question, student_answer, correct_answer, explanation, topic, difficulty, created_at, resolved)
            VALUES (?, ?, ?, ?, ?, ?, ?, 0)
            """,
            (question, student_answer, correct_answer, explanation, topic, difficulty, timestamp),
        )
        conn.commit()


def load_mistakes(include_resolved: bool = False, db_path: Path = DEFAULT_DB_PATH) -> list[dict[str, Any]]:
    with closing(_connect(db_path)) as conn:
        query = "SELECT * FROM mistakes" + ("" if include_resolved else " WHERE resolved = 0") + " ORDER BY id DESC"
        rows = conn.execute(query).fetchall()
    return [dict(row) for row in rows]


def mark_mistake_resolved(mistake_id: int, db_path: Path = DEFAULT_DB_PATH) -> None:
    with closing(_connect(db_path)) as conn:
        conn.execute("UPDATE mistakes SET resolved = 1 WHERE id = ?", (mistake_id,))
        conn.commit()


def save_quiz_attempt(
    question_id: str,
    topic: str,
    difficulty: str,
    is_correct: bool,
    db_path: Path = DEFAULT_DB_PATH,
) -> None:
    timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with closing(_connect(db_path)) as conn:
        conn.execute(
            """
            INSERT INTO quiz_attempts (question_id, topic, difficulty, is_correct, created_at)
            VALUES (?, ?, ?, ?, ?)
            """,
            (question_id, topic, difficulty, int(bool(is_correct)), timestamp),
        )
        conn.commit()


def load_quiz_stats(db_path: Path = DEFAULT_DB_PATH) -> list[dict[str, Any]]:
    with closing(_connect(db_path)) as conn:
        rows = conn.execute(
            "SELECT question_id, topic, difficulty, is_correct, created_at FROM quiz_attempts ORDER BY id DESC"
        ).fetchall()
    return [dict(row) for row in rows]


def save_daily_challenge(challenge_id: str, db_path: Path = DEFAULT_DB_PATH) -> None:
    timestamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with closing(_connect(db_path)) as conn:
        conn.execute(
            "INSERT OR IGNORE INTO daily_challenges (challenge_id, completed_at) VALUES (?, ?)",
            (challenge_id, timestamp),
        )
        conn.commit()


def load_completed_challenges(db_path: Path = DEFAULT_DB_PATH) -> set[str]:
    with closing(_connect(db_path)) as conn:
        rows = conn.execute("SELECT challenge_id FROM daily_challenges").fetchall()
    return {row["challenge_id"] for row in rows}
