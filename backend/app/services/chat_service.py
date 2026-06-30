"""
Chat service -- lets a learner query their own skill profile conversationally,
matching E3A's stated design philosophy: meet people where they already are
(chat), not in a dashboard they have to log into.

"It also feels human to talk to 'somebody' straight via chat than logging
into an app to check progress." -- directly answering that line.

Uses Groq + LLaMA 3.3 70B (free tier) instead of the Claude API for this
demo, same reasoning as evaluation_service.py.
"""

from groq import Groq

from app.core.config import settings
from app.core.database import get_skill_profile, get_submission_history

client = Groq(api_key=settings.GROQ_API_KEY)

CHAT_SYSTEM_PROMPT = """You are a friendly, direct skill-coaching assistant. \
You have access to a learner's verified skill profile -- built from real \
submitted work, not self-reported skill claims. Speak conversationally, \
like a helpful colleague, not a corporate L&D bot. Be specific and reference \
actual concepts and scores from their profile. Keep responses concise \
(3-5 sentences) since this is a chat interface, not a report."""


def build_context_block(learner_id: str) -> str:
    profile = get_skill_profile(learner_id)
    history = get_submission_history(learner_id)

    if not profile:
        return "This learner has no verified submissions yet."

    profile_lines = "\n".join(
        f"- {p['concept']}: confidence {p['confidence_score']:.2f} "
        f"(based on {p['evidence_count']} submission(s))"
        for p in profile
    )

    recent = history[:3]
    recent_lines = "\n".join(
        f"- {r['persona']} scenario, score {r.get('overall_score', 'N/A')}, "
        f"flag: {r.get('behavioral_flag', 'none')}"
        for r in recent
    )

    return f"""LEARNER'S VERIFIED SKILL PROFILE (lower confidence = weaker, needs work):
{profile_lines}

RECENT SUBMISSIONS:
{recent_lines}"""


def chat_with_skill_profile(learner_id: str, user_message: str, conversation_history: list) -> str:
    context = build_context_block(learner_id)

    messages = [{"role": "system", "content": CHAT_SYSTEM_PROMPT}]
    for turn in conversation_history:
        messages.append({"role": turn["role"], "content": turn["content"]})

    messages.append({
        "role": "user",
        "content": f"{context}\n\nLearner's question: {user_message}"
    })

    response = client.chat.completions.create(
        model=settings.GROQ_MODEL,
        max_tokens=512,
        messages=messages,
    )

    return response.choices[0].message.content.strip()
