"""
GET /api/drift/{learner_id} -- drift summary across all concepts.
GET /api/drift/{learner_id}/{concept} -- full point-in-time history for one concept.
"""

from fastapi import APIRouter

from app.core.database import get_all_drift_summary, get_concept_drift

router = APIRouter()


@router.get("/{learner_id}")
def drift_summary(learner_id: str):
    return {"learner_id": learner_id, "drift": get_all_drift_summary(learner_id)}


@router.get("/{learner_id}/{concept}")
def drift_for_concept(learner_id: str, concept: str):
    history = get_concept_drift(learner_id, concept)
    return {"learner_id": learner_id, "concept": concept, "history": history}
