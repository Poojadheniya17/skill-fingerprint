"""
Readiness gate -- turns "am I ready for X role" into a real, evidence-backed
gate instead of a free-text chat guess.

Compares a learner's rolling skill_profile confidence scores against a named
role's required thresholds, and returns a structured pass/fail with specific
cited gaps -- the same "verified, not self-reported" principle applied to a
hiring/staffing decision instead of a single concept score.
"""

from app.core.database import get_skill_profile
from app.knowledge_base.role_profiles import get_role_profile


def evaluate_readiness(learner_id: str, role_id: str) -> dict:
    role = get_role_profile(role_id)
    if not role:
        return {"error": f"Unknown role: {role_id}"}

    profile_rows = get_skill_profile(learner_id)
    profile_by_concept = {p["concept"]: p for p in profile_rows}

    required_results = []
    required_met = 0
    for concept, threshold in role["required_concepts"].items():
        entry = profile_by_concept.get(concept)
        score = entry["confidence_score"] if entry else 0
        evidence_count = entry["evidence_count"] if entry else 0
        met = score >= threshold
        if met:
            required_met += 1
        required_results.append({
            "concept": concept,
            "threshold": threshold,
            "current_score": round(score, 1),
            "evidence_count": evidence_count,
            "met": met,
        })

    stretch_results = []
    for concept, threshold in role.get("stretch_concepts", {}).items():
        entry = profile_by_concept.get(concept)
        score = entry["confidence_score"] if entry else 0
        evidence_count = entry["evidence_count"] if entry else 0
        stretch_results.append({
            "concept": concept,
            "threshold": threshold,
            "current_score": round(score, 1),
            "evidence_count": evidence_count,
            "met": score >= threshold,
        })

    total_required = len(role["required_concepts"])
    is_ready = required_met == total_required and total_required > 0

    gaps = [r for r in required_results if not r["met"]]

    return {
        "learner_id": learner_id,
        "role": {
            "id": role["id"],
            "title": role["title"],
            "description": role["description"],
        },
        "is_ready": is_ready,
        "required_met": required_met,
        "required_total": total_required,
        "required_results": required_results,
        "stretch_results": stretch_results,
        "gaps": gaps,
    }
