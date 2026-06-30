"""
Lightweight SQLite persistence layer.

Tables:
- submissions: every artifact a learner submits, with behavioral metadata
- evaluations: Claude's scoring output for each submission
- skill_profile: rolling, queryable skill state per learner per concept
"""

import sqlite3
import json
from contextlib import contextmanager
from pathlib import Path

from app.core.config import settings

DB_PATH = Path(settings.DATABASE_PATH)
DB_PATH.parent.mkdir(parents=True, exist_ok=True)


@contextmanager
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db():
    with get_db() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS submissions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                learner_id TEXT NOT NULL,
                persona TEXT NOT NULL,
                scenario_id TEXT NOT NULL,
                submitted_work TEXT NOT NULL,
                time_spent_seconds INTEGER,
                attempt_number INTEGER DEFAULT 1,
                hints_used INTEGER DEFAULT 0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS evaluations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                submission_id INTEGER NOT NULL,
                overall_score INTEGER,
                correctness_score INTEGER,
                efficiency_score INTEGER,
                readability_score INTEGER,
                edge_case_score INTEGER,
                concepts_demonstrated TEXT,
                concepts_missing TEXT,
                narrative_feedback TEXT,
                behavioral_flag TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (submission_id) REFERENCES submissions (id)
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS skill_profile (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                learner_id TEXT NOT NULL,
                concept TEXT NOT NULL,
                confidence_score REAL DEFAULT 0,
                evidence_count INTEGER DEFAULT 0,
                last_updated TEXT DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(learner_id, concept)
            )
        """)
        conn.execute("""
            CREATE TABLE IF NOT EXISTS skill_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                learner_id TEXT NOT NULL,
                concept TEXT NOT NULL,
                score_at_time REAL NOT NULL,
                recorded_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)


def save_submission(learner_id, persona, scenario_id, submitted_work,
                     time_spent_seconds, attempt_number, hints_used):
    with get_db() as conn:
        cur = conn.execute("""
            INSERT INTO submissions
                (learner_id, persona, scenario_id, submitted_work,
                 time_spent_seconds, attempt_number, hints_used)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (learner_id, persona, scenario_id, submitted_work,
              time_spent_seconds, attempt_number, hints_used))
        return cur.lastrowid


def save_evaluation(submission_id, result: dict, behavioral_flag: str):
    with get_db() as conn:
        conn.execute("""
            INSERT INTO evaluations
                (submission_id, overall_score, correctness_score, efficiency_score,
                 readability_score, edge_case_score, concepts_demonstrated,
                 concepts_missing, narrative_feedback, behavioral_flag)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            submission_id,
            result["overall_score"],
            result["correctness_score"],
            result["efficiency_score"],
            result["readability_score"],
            result["edge_case_score"],
            json.dumps(result["concepts_demonstrated"]),
            json.dumps(result["concepts_missing"]),
            result["narrative_feedback"],
            behavioral_flag,
        ))


def upsert_skill_profile(learner_id: str, concept: str, score_delta: float):
    """
    Rolling update: nudge confidence score toward new evidence,
    weighted by how much evidence we've already seen (so early
    submissions move the needle more than the 50th).

    Also appends a point-in-time entry to skill_history, so drift
    (improvement or decay on the same concept over time) can be
    computed later -- the rolling average alone doesn't preserve
    the trajectory, only the current state.
    """
    with get_db() as conn:
        row = conn.execute(
            "SELECT confidence_score, evidence_count FROM skill_profile "
            "WHERE learner_id = ? AND concept = ?",
            (learner_id, concept)
        ).fetchone()

        if row is None:
            conn.execute("""
                INSERT INTO skill_profile (learner_id, concept, confidence_score, evidence_count)
                VALUES (?, ?, ?, 1)
            """, (learner_id, concept, score_delta))
            new_score = score_delta
        else:
            old_score, count = row["confidence_score"], row["evidence_count"]
            new_count = count + 1
            # weighted moving average — newer evidence matters, but doesn't whiplash the score
            new_score = (old_score * count + score_delta) / new_count
            conn.execute("""
                UPDATE skill_profile
                SET confidence_score = ?, evidence_count = ?, last_updated = CURRENT_TIMESTAMP
                WHERE learner_id = ? AND concept = ?
            """, (new_score, new_count, learner_id, concept))

        conn.execute("""
            INSERT INTO skill_history (learner_id, concept, score_at_time)
            VALUES (?, ?, ?)
        """, (learner_id, concept, score_delta))


def get_skill_profile(learner_id: str):
    with get_db() as conn:
        rows = conn.execute("""
            SELECT concept, confidence_score, evidence_count, last_updated
            FROM skill_profile
            WHERE learner_id = ?
            ORDER BY confidence_score ASC
        """, (learner_id,)).fetchall()
        return [dict(r) for r in rows]


def get_submission_history(learner_id: str):
    with get_db() as conn:
        rows = conn.execute("""
            SELECT s.*, e.overall_score, e.narrative_feedback, e.behavioral_flag
            FROM submissions s
            LEFT JOIN evaluations e ON e.submission_id = s.id
            WHERE s.learner_id = ?
            ORDER BY s.created_at DESC
        """, (learner_id,)).fetchall()
        return [dict(r) for r in rows]


def get_concept_drift(learner_id: str, concept: str):
    """
    Returns the full point-in-time history for one learner/concept pair,
    oldest first -- the raw material for showing whether a skill improved
    or decayed since it was last tested.
    """
    with get_db() as conn:
        rows = conn.execute("""
            SELECT score_at_time, recorded_at
            FROM skill_history
            WHERE learner_id = ? AND concept = ?
            ORDER BY recorded_at ASC
        """, (learner_id, concept)).fetchall()
        return [dict(r) for r in rows]


def get_all_drift_summary(learner_id: str):
    """
    For every concept this learner has evidence on, compute a simple
    drift signal: first recorded score vs. most recent recorded score.
    Only meaningful with 2+ data points per concept -- concepts with a
    single submission are marked as having no drift signal yet.
    """
    with get_db() as conn:
        concepts = conn.execute("""
            SELECT DISTINCT concept FROM skill_history WHERE learner_id = ?
        """, (learner_id,)).fetchall()

    summary = []
    for row in concepts:
        concept = row["concept"]
        history = get_concept_drift(learner_id, concept)
        if len(history) < 2:
            summary.append({
                "concept": concept,
                "data_points": len(history),
                "first_score": history[0]["score_at_time"] if history else None,
                "latest_score": history[-1]["score_at_time"] if history else None,
                "delta": None,
                "trend": "insufficient_data",
            })
            continue
        first = history[0]["score_at_time"]
        latest = history[-1]["score_at_time"]
        delta = round(latest - first, 1)
        trend = "improving" if delta > 5 else "declining" if delta < -5 else "stable"
        summary.append({
            "concept": concept,
            "data_points": len(history),
            "first_score": first,
            "latest_score": latest,
            "delta": delta,
            "trend": trend,
        })
    return summary


def get_all_learner_ids():
    """All distinct learner_ids that have at least one skill_profile entry --
    the roster for the org-wide heatmap."""
    with get_db() as conn:
        rows = conn.execute("""
            SELECT DISTINCT learner_id FROM skill_profile ORDER BY learner_id
        """).fetchall()
        return [r["learner_id"] for r in rows]


def get_org_heatmap_data():
    """
    Every learner's full skill_profile, structured for a learner x concept
    grid -- the raw material for the org-wide heatmap. Aggregation/shaping
    into a grid happens in the service layer, this just returns the flat
    rows efficiently in one query.
    """
    with get_db() as conn:
        rows = conn.execute("""
            SELECT learner_id, concept, confidence_score, evidence_count
            FROM skill_profile
            ORDER BY learner_id, concept
        """).fetchall()
        return [dict(r) for r in rows]
