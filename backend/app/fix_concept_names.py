"""
One-time cleanup for databases created before concept name normalization
was added (see concept_normalizer.py). Merges any skill_profile rows keyed
by a display name (e.g. "Aggregation & GROUP BY") into the canonical
snake_case row (e.g. "aggregation"), using the same weighted-average logic
as upsert_skill_profile, then deletes the old display-name rows.

Safe to run multiple times -- a database with no display-name rows left
is a no-op.

Run with:
    python -m app.fix_concept_names
"""

from app.core.database import get_db
from app.services.concept_normalizer import normalize_concept, ALL_CONCEPTS


def fix_concept_names():
    with get_db() as conn:
        rows = conn.execute(
            "SELECT id, learner_id, concept, confidence_score, evidence_count "
            "FROM skill_profile"
        ).fetchall()

        fixed_count = 0
        for row in rows:
            canonical = normalize_concept(row["concept"])
            if canonical == row["concept"]:
                continue  # already correct

            existing = conn.execute(
                "SELECT confidence_score, evidence_count FROM skill_profile "
                "WHERE learner_id = ? AND concept = ?",
                (row["learner_id"], canonical),
            ).fetchone()

            if existing is None:
                # No canonical row yet -- just rename this one in place.
                conn.execute(
                    "UPDATE skill_profile SET concept = ? WHERE id = ?",
                    (canonical, row["id"]),
                )
            else:
                # Merge into the existing canonical row with a weighted
                # average, then delete the display-name duplicate.
                old_score = existing["confidence_score"]
                old_count = existing["evidence_count"]
                new_count = old_count + row["evidence_count"]
                merged_score = (
                    old_score * old_count + row["confidence_score"] * row["evidence_count"]
                ) / new_count
                conn.execute(
                    "UPDATE skill_profile SET confidence_score = ?, evidence_count = ? "
                    "WHERE learner_id = ? AND concept = ?",
                    (merged_score, new_count, row["learner_id"], canonical),
                )
                conn.execute("DELETE FROM skill_profile WHERE id = ?", (row["id"],))

            fixed_count += 1

        # Same cleanup for skill_history, so drift tracking stays consistent.
        history_rows = conn.execute(
            "SELECT id, concept FROM skill_history"
        ).fetchall()
        history_fixed = 0
        for row in history_rows:
            canonical = normalize_concept(row["concept"])
            if canonical != row["concept"]:
                conn.execute(
                    "UPDATE skill_history SET concept = ? WHERE id = ?",
                    (canonical, row["id"]),
                )
                history_fixed += 1

    print(f"Fixed {fixed_count} skill_profile row(s), {history_fixed} skill_history row(s).")


if __name__ == "__main__":
    fix_concept_names()
