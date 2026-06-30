"""
POST /api/evaluate — submit work for a scenario, get back scored, evidence-based
feedback. This is the core "verified skill intelligence" endpoint.
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.knowledge_base.scenarios import get_scenario, list_scenarios
from app.services.evaluation_service import evaluate_submission
from app.services.behavioral_analysis import analyze_behavior
from app.services.concept_normalizer import normalize_concept
from app.core.database import save_submission, save_evaluation, upsert_skill_profile

router = APIRouter()


class SubmissionRequest(BaseModel):
    learner_id: str
    scenario_id: str
    submitted_work: str
    time_spent_seconds: int = 0
    attempt_number: int = 1
    hints_used: int = 0


@router.get("/scenarios")
def get_scenarios(persona: str = None):
    """List available scenarios, optionally filtered by persona."""
    return {"scenarios": list_scenarios(persona)}


@router.get("/scenarios/{scenario_id}")
def get_single_scenario(scenario_id: str):
    scenario = get_scenario(scenario_id)
    if not scenario:
        raise HTTPException(status_code=404, detail="Scenario not found")
    return scenario


@router.post("/")
def submit_for_evaluation(req: SubmissionRequest):
    scenario = get_scenario(req.scenario_id)
    if not scenario:
        raise HTTPException(status_code=404, detail="Scenario not found")

    # 1. Persist the raw submission + behavioral telemetry
    submission_id = save_submission(
        learner_id=req.learner_id,
        persona=scenario["persona"],
        scenario_id=req.scenario_id,
        submitted_work=req.submitted_work,
        time_spent_seconds=req.time_spent_seconds,
        attempt_number=req.attempt_number,
        hints_used=req.hints_used,
    )

    # 2. Layer 1: artifact evaluation via Claude + RAG-grounded rubric
    evaluation = evaluate_submission(scenario, req.submitted_work)

    # 3. Layer 2: behavioral signal analysis
    behavior = analyze_behavior(req.time_spent_seconds, req.attempt_number, req.hints_used)

    # 4. Combine into a behavioral flag string for storage
    behavioral_flag = " | ".join(behavior["flags"])
    save_evaluation(submission_id, evaluation, behavioral_flag)

    # 5. Update rolling skill profile — score adjusted by behavioral confidence modifier
    # Concept names from the LLM are normalized to canonical snake_case IDs
    # here, so "Aggregation & GROUP BY" and "aggregation" always update the
    # same skill_profile row instead of fragmenting into separate entries.
    adjusted_score = max(0, min(100, evaluation["overall_score"] + behavior["confidence_modifier"] * 100))
    for concept in evaluation["concepts_demonstrated"]:
        upsert_skill_profile(req.learner_id, normalize_concept(concept), adjusted_score)
    for concept in evaluation["concepts_missing"]:
        # missing concepts pull the confidence score down for that concept specifically
        upsert_skill_profile(req.learner_id, normalize_concept(concept), max(0, adjusted_score - 40))

    return {
        "submission_id": submission_id,
        "evaluation": evaluation,
        "behavioral_signal": behavior,
        "adjusted_score": round(adjusted_score, 1),
    }
