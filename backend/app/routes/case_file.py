"""
GET /api/case-file/{learner_id} -- download a verified skill report as PDF.
Optional ?role_id=... includes a readiness gate section against that role.
"""

from fastapi import APIRouter
from fastapi.responses import Response

from app.services.case_file_pdf import generate_case_file_pdf

router = APIRouter()


@router.get("/{learner_id}")
def download_case_file(learner_id: str, role_id: str = None):
    pdf_bytes = generate_case_file_pdf(learner_id, role_id)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f'attachment; filename="{learner_id}_case_file.pdf"'
        },
    )
