"""
GET /api/readiness/{learner_id}/{role_id} -- the real "am I ready" gate.
GET /api/readiness/roles -- list available role profiles.
"""

from fastapi import APIRouter, HTTPException

from app.services.readiness_service import evaluate_readiness
from app.knowledge_base.role_profiles import list_role_profiles

router = APIRouter()


@router.get("/roles")
def get_roles(persona: str = None):
    return {"roles": list_role_profiles(persona)}


@router.get("/{learner_id}/{role_id}")
def get_readiness(learner_id: str, role_id: str):
    result = evaluate_readiness(learner_id, role_id)
    if "error" in result:
        raise HTTPException(status_code=404, detail=result["error"])
    return result
