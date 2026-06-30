"""
GET /api/heatmap/ -- the org-wide skill heatmap. The single most
persuasive view for a talent leader: every learner x every concept,
cohort averages, weakest/strongest concepts across the team.
"""

from fastapi import APIRouter

from app.services.heatmap_service import build_org_heatmap

router = APIRouter()


@router.get("/")
def get_heatmap():
    return build_org_heatmap()
