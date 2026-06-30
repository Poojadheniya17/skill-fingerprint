"""
GET /api/profile/{learner_id} — the queryable skill intelligence endpoint.
Directly answers: "how do we link assessments to verified and queryable
skill intelligence?"
"""

from fastapi import APIRouter

from app.core.database import get_skill_profile, get_submission_history

router = APIRouter()


@router.get("/{learner_id}")
def get_profile(learner_id: str):
    profile = get_skill_profile(learner_id)
    history = get_submission_history(learner_id)

    weakest = profile[:3] if profile else []
    strongest = sorted(profile, key=lambda p: -p["confidence_score"])[:3] if profile else []

    return {
        "learner_id": learner_id,
        "skill_profile": profile,
        "weakest_concepts": weakest,
        "strongest_concepts": strongest,
        "total_submissions": len(history),
        "submission_history": history,
    }
