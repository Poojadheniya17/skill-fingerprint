"""
Case file PDF export -- reuses the same pattern proven in production for
the Florida Maxima / Tripp project (scoring engine -> LLM interpretation ->
ReportLab PDF), applied here to a verified skill report instead of a
personality assessment report.

Generates a document a talent leader can actually hand to someone, or
attach to a hiring decision -- the literal artifact, not just an on-screen
chat answer.
"""

from io import BytesIO
from datetime import datetime

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable
)
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT, TA_CENTER

from app.core.database import get_skill_profile, get_submission_history
from app.services.readiness_service import evaluate_readiness
from app.knowledge_base.role_profiles import get_role_profile

INK = colors.HexColor("#1F3A5F")
INK_SOFT = colors.HexColor("#3A6EA5")
PAPER_DIM = colors.HexColor("#EFF4FA")
RULE = colors.HexColor("#B8CCE4")
RED = colors.HexColor("#C0392B")
GREEN = colors.HexColor("#2D6E4E")


def _style(name, size=10, color=colors.black, bold=False, italic=False,
           leading=14, align=TA_LEFT, space_after=4):
    font = "Helvetica-Bold" if bold else "Helvetica-Oblique" if italic else "Helvetica"
    return ParagraphStyle(name, fontName=font, fontSize=size, textColor=color,
                          leading=leading, alignment=align, spaceAfter=space_after)


def generate_case_file_pdf(learner_id: str, role_id: str = None) -> bytes:
    buf = BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=letter,
                            topMargin=0.6 * inch, bottomMargin=0.6 * inch,
                            leftMargin=0.65 * inch, rightMargin=0.65 * inch)

    story = []

    title_style = _style("title", size=22, color=INK, bold=True, leading=26, space_after=2)
    subtitle_style = _style("subtitle", size=10, color=INK_SOFT, italic=True, space_after=14)
    section_style = _style("section", size=12, color=INK, bold=True, space_after=6)
    body_style = _style("body", size=10, leading=14, space_after=6)
    label_style = _style("label", size=8.5, color=INK_SOFT, bold=True, space_after=2)

    story.append(Paragraph("Skill Fingerprint — Case File", title_style))
    story.append(Paragraph(
        f"Verified skill report for {learner_id} · generated "
        f"{datetime.now().strftime('%B %d, %Y')}", subtitle_style))
    story.append(HRFlowable(width="100%", thickness=1.2, color=INK, spaceAfter=14))

    profile = get_skill_profile(learner_id)
    history = get_submission_history(learner_id)

    story.append(Paragraph("Evidence basis", section_style))
    if history:
        story.append(Paragraph(
            f"This report is built from {len(history)} real submitted work artifact(s), "
            f"each evaluated against a grounded concept rubric and a behavioral signal "
            f"layer. Nothing below is self-reported.", body_style))
    else:
        story.append(Paragraph(
            "This skill profile has recorded evidence but no individual submission "
            "transcripts are stored for this learner_id (demo/seeded profile). Live "
            "learners accumulate a full submission log automatically.", body_style))
    story.append(Spacer(1, 8))

    if role_id:
        readiness = evaluate_readiness(learner_id, role_id)
        if "error" not in readiness:
            role = readiness["role"]
            story.append(Paragraph(f"Readiness — {role['title']}", section_style))
            story.append(Paragraph(role["description"], body_style))

            verdict_color = GREEN if readiness["is_ready"] else RED
            verdict_text = "READY" if readiness["is_ready"] else "NOT YET READY"
            story.append(Paragraph(
                f'<font color="{verdict_color.hexval()}"><b>{verdict_text}</b></font> '
                f'— {readiness["required_met"]}/{readiness["required_total"]} required '
                f'concepts met', body_style))

            req_data = [["Concept", "Required", "Current", "Status"]]
            for r in readiness["required_results"]:
                status = "✓ met" if r["met"] else "△ gap"
                req_data.append([
                    r["concept"].replace("_", " ").title(),
                    str(r["threshold"]),
                    str(r["current_score"]),
                    status,
                ])
            req_table = Table(req_data, colWidths=[2.4*inch, 1.1*inch, 1.1*inch, 1.1*inch])
            req_table.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), INK),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("GRID", (0, 0), (-1, -1), 0.5, RULE),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, PAPER_DIM]),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]))
            story.append(req_table)
            story.append(Spacer(1, 14))

    story.append(Paragraph("Verified skill profile", section_style))
    if not profile:
        story.append(Paragraph("No verified submissions yet.", body_style))
    else:
        profile_data = [["Concept", "Confidence", "Evidence", "Last updated"]]
        for p in profile:
            profile_data.append([
                p["concept"].replace("_", " ").title(),
                f'{p["confidence_score"]:.1f}',
                str(p["evidence_count"]),
                p["last_updated"][:10],
            ])
        profile_table = Table(profile_data, colWidths=[2.2*inch, 1.2*inch, 1.1*inch, 1.2*inch])
        profile_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), INK),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("GRID", (0, 0), (-1, -1), 0.5, RULE),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, PAPER_DIM]),
            ("TOPPADDING", (0, 0), (-1, -1), 6),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ]))
        story.append(profile_table)
    story.append(Spacer(1, 14))

    story.append(Paragraph("Submission log", section_style))
    if not history:
        story.append(Paragraph(
            "No individual submission transcripts on file for this learner_id.",
            body_style))
    else:
        for h in history[:8]:
            entry_style = _style("entry", size=9.5, leading=13, space_after=2)
            story.append(Paragraph(
                f'<b>{h["scenario_id"].replace("_", " ").title()}</b> '
                f'({h["persona"]}) — score {h.get("overall_score", "N/A")} — '
                f'{h["created_at"][:10]}', entry_style))
            if h.get("narrative_feedback"):
                story.append(Paragraph(h["narrative_feedback"][:280], _style(
                    "feedback", size=8.5, color=colors.HexColor("#5C5142"),
                    italic=True, leading=12, space_after=8)))

    story.append(Spacer(1, 16))
    story.append(HRFlowable(width="100%", thickness=0.5, color=RULE, spaceAfter=4))
    story.append(Paragraph(
        "Generated by Skill Fingerprint — evidence-based, chat-native skill "
        "verification. Every score traces back to a stored submission, "
        "evaluation, and behavioral context.", _style(
            "footer", size=7.5, color=INK_SOFT, italic=True, align=TA_CENTER)))

    doc.build(story)
    pdf_bytes = buf.getvalue()
    buf.close()
    return pdf_bytes
