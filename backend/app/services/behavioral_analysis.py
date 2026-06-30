"""
Behavioral signal layer.

This is the part of TRACE Amit explicitly named but hadn't built:
"Discover - Extract key skill insights through analysis of learner work
AND learning behavior" — not just correctness, but how they got there.
"""

from app.core.config import settings


def analyze_behavior(time_spent_seconds: int, attempt_number: int, hints_used: int) -> dict:
    """
    Turns raw behavioral telemetry into a human-readable flag and a
    confidence modifier. This is what separates 'got the right answer'
    from 'understood the right answer' — directly answering the
    'assessments that don't reflect real ability' complaint.
    """
    flags = []
    confidence_modifier = 0.0

    if time_spent_seconds is not None:
        if time_spent_seconds < settings.FAST_SUBMIT_SECONDS and attempt_number == 1:
            flags.append(
                "Submitted unusually fast on first attempt — possible prior "
                "familiarity, pattern recall, or external assistance. Correctness "
                "alone may overstate genuine understanding here."
            )
            confidence_modifier -= 0.15
        elif time_spent_seconds > settings.SLOW_SUBMIT_SECONDS:
            flags.append(
                "Took significantly longer than typical — if the final answer "
                "is correct, this suggests real problem-solving rather than "
                "recall, which is a stronger signal of understanding."
            )
            confidence_modifier += 0.10

    if attempt_number >= settings.HIGH_ITERATION_COUNT:
        flags.append(
            f"Required {attempt_number} attempts before this submission — "
            "shows persistence, but also suggests the underlying concept "
            "wasn't solid on the first pass."
        )
        confidence_modifier -= 0.05

    if hints_used > 0:
        flags.append(
            f"Used {hints_used} hint(s) — factor this into how independently "
            "the learner could reproduce this without support."
        )
        confidence_modifier -= 0.05 * hints_used

    if not flags:
        flags.append("Normal pacing, no hints, reasonable attempt count — clean signal.")

    return {
        "flags": flags,
        "confidence_modifier": round(confidence_modifier, 3),
    }
