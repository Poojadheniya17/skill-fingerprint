"""
Seeds realistic-looking fake cohort data so the org heatmap has something
to show without requiring 10 real people to actually use the app first.

This is clearly a demo seed, not a claim about real users -- the learner_ids
are obviously synthetic (cohort_member_01 etc). Run once after init_db:

    python -m app.seed_demo_cohort
"""

import random
from app.core.database import init_db, upsert_skill_profile

random.seed(42)

SQL_CONCEPTS = ["window_functions", "joins", "null_handling", "aggregation", "subqueries", "data_cleaning"]
PIPELINE_CONCEPTS = ["idempotency", "schema_evolution", "incremental_loading", "failure_handling", "data_quality_checks", "orchestration"]

# Deliberately uneven so the heatmap shows real-looking strengths/weaknesses,
# not a flat random spread. Mirrors a plausible real cohort: most people are
# decent at fundamentals (joins, aggregation), most struggle with the same
# few advanced concepts (window functions, schema evolution) -- exactly the
# kind of pattern a talent leader would want surfaced.
CONCEPT_BASELINES = {
    "joins": 68,
    "aggregation": 72,
    "null_handling": 58,
    "window_functions": 38,
    "subqueries": 50,
    "data_cleaning": 55,
    "idempotency": 45,
    "schema_evolution": 32,
    "incremental_loading": 48,
    "failure_handling": 56,
    "data_quality_checks": 50,
    "orchestration": 40,
}

COHORT_SIZE = 9


def seed():
    init_db()

    for i in range(1, COHORT_SIZE + 1):
        learner_id = f"cohort_member_{i:02d}"

        # Each fake learner is biased toward one persona to look like a
        # real org with both Data Analysts and Data Engineers, not everyone
        # tested on everything.
        is_analyst = i <= 6
        concepts = SQL_CONCEPTS if is_analyst else PIPELINE_CONCEPTS

        for concept in concepts:
            baseline = CONCEPT_BASELINES[concept]
            # spread individual scores around the concept baseline so the
            # cohort average looks realistic, not identical across people
            individual_score = max(5, min(100, baseline + random.randint(-22, 22)))
            # simulate 1-3 submissions per concept per learner
            submissions = random.randint(1, 3)
            for _ in range(submissions):
                jittered = max(5, min(100, individual_score + random.randint(-8, 8)))
                upsert_skill_profile(learner_id, concept, jittered)

    print(f"Seeded {COHORT_SIZE} demo cohort members across "
          f"{len(SQL_CONCEPTS)} Data Analyst concepts and "
          f"{len(PIPELINE_CONCEPTS)} Data Engineer concepts.")
    print("Demo learner_ids: cohort_member_01 .. cohort_member_%02d" % COHORT_SIZE)


if __name__ == "__main__":
    seed()
