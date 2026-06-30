"""
Org-wide skill heatmap -- the leap from "individual feedback tool" to
"talent allocation decision support," directly answering TRACE point 4
("Deploy -- map top talent against key project requirements ensuring
right talent gets mapped to right projects").

Aggregates every learner's skill_profile into a learner x concept grid,
plus per-concept cohort averages so a talent leader can see at a glance
where the whole org is weak versus strong -- not just one person's report.
"""

from app.core.database import get_org_heatmap_data, get_all_learner_ids
from app.knowledge_base.sql_concepts import SQL_CONCEPTS
from app.knowledge_base.pipeline_concepts import PIPELINE_CONCEPTS

ALL_CONCEPTS = list(SQL_CONCEPTS.keys()) + list(PIPELINE_CONCEPTS.keys())


def build_org_heatmap():
    raw_rows = get_org_heatmap_data()
    learner_ids = get_all_learner_ids()

    grid = {learner_id: {} for learner_id in learner_ids}
    for row in raw_rows:
        grid[row["learner_id"]][row["concept"]] = {
            "confidence_score": round(row["confidence_score"], 1),
            "evidence_count": row["evidence_count"],
        }

    concepts_with_data = sorted({row["concept"] for row in raw_rows})

    cohort_averages = {}
    for concept in concepts_with_data:
        scores = [
            grid[learner_id][concept]["confidence_score"]
            for learner_id in learner_ids
            if concept in grid[learner_id]
        ]
        cohort_averages[concept] = round(sum(scores) / len(scores), 1) if scores else None

    weakest_concepts = sorted(
        [c for c in cohort_averages if cohort_averages[c] is not None],
        key=lambda c: cohort_averages[c]
    )[:3]
    strongest_concepts = sorted(
        [c for c in cohort_averages if cohort_averages[c] is not None],
        key=lambda c: -cohort_averages[c]
    )[:3]

    return {
        "learner_ids": learner_ids,
        "concepts": concepts_with_data,
        "grid": grid,
        "cohort_averages": cohort_averages,
        "weakest_concepts": weakest_concepts,
        "strongest_concepts": strongest_concepts,
        "total_learners": len(learner_ids),
    }
