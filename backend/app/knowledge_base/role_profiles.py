"""
Role readiness profiles -- defines what "ready for this role" means,
concretely, instead of leaving it to a free-text chat answer.

Each role specifies required concepts and the minimum confidence_score
threshold (from the rolling skill_profile) needed on each to count as
"demonstrated". This turns "am I ready for a Data Analyst role" from a
conversational guess into a real gate with cited evidence.
"""

ROLE_PROFILES = {
    "data_analyst_junior": {
        "id": "data_analyst_junior",
        "title": "Data Analyst (Junior)",
        "persona": "Data Analyst",
        "description": (
            "Can write correct, readable SQL for common reporting tasks and "
            "handles realistic data quality issues without being told to."
        ),
        "required_concepts": {
            "aggregation": 60,
            "joins": 55,
            "null_handling": 55,
        },
        "stretch_concepts": {
            "window_functions": 50,
            "data_cleaning": 50,
            "subqueries": 45,
        },
    },
    "data_analyst_senior": {
        "id": "data_analyst_senior",
        "title": "Data Analyst (Senior)",
        "persona": "Data Analyst",
        "description": (
            "Comfortable with window functions and multi-step query design, "
            "and proactively accounts for messy real-world data."
        ),
        "required_concepts": {
            "aggregation": 75,
            "joins": 70,
            "null_handling": 70,
            "window_functions": 65,
            "data_cleaning": 65,
        },
        "stretch_concepts": {
            "subqueries": 60,
        },
    },
    "data_engineer_junior": {
        "id": "data_engineer_junior",
        "title": "Data Engineer (Junior)",
        "persona": "Data Engineer",
        "description": (
            "Can design a basic pipeline that survives a partial failure "
            "without corrupting data, and explains the design clearly."
        ),
        "required_concepts": {
            "idempotency": 55,
            "failure_handling": 55,
        },
        "stretch_concepts": {
            "incremental_loading": 50,
            "schema_evolution": 45,
            "data_quality_checks": 45,
        },
    },
    "data_engineer_senior": {
        "id": "data_engineer_senior",
        "title": "Data Engineer (Senior)",
        "persona": "Data Engineer",
        "description": (
            "Designs production-grade pipelines: idempotent, schema-resilient, "
            "with validation gates and clear failure isolation across sources."
        ),
        "required_concepts": {
            "idempotency": 75,
            "failure_handling": 70,
            "data_quality_checks": 65,
            "schema_evolution": 60,
        },
        "stretch_concepts": {
            "incremental_loading": 60,
            "orchestration": 55,
        },
    },
}


def get_role_profile(role_id: str) -> dict:
    return ROLE_PROFILES.get(role_id)


def list_role_profiles(persona: str = None) -> list[dict]:
    if persona:
        return [r for r in ROLE_PROFILES.values() if r["persona"] == persona]
    return list(ROLE_PROFILES.values())
