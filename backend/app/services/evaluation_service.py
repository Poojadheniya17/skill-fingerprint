"""
Groq API evaluation service (free tier, no billing required).

This is the production pattern reused from the Florida Maxima / Tripp
project (Typeform -> scoring engine -> LLM interpretation -> report),
applied to a new domain: grading real submitted technical work against
a rubric, grounded in retrieved concept reference material (lightweight RAG).

Uses Groq + LLaMA 3.3 70B instead of the Claude API to avoid requiring
paid credits for this demo. The prompts and JSON schema are
provider-agnostic -- swapping back to Claude later only requires changing
the client below, nothing else in the request/response flow changes.

Supports two personas with the same evaluation flow, different rubric
emphasis and concept libraries -- Data Analyst (SQL correctness/efficiency)
and Data Engineer (pipeline design judgment, reliability, failure handling).
"""

import json
from groq import Groq

from app.core.config import settings
from app.knowledge_base.sql_concepts import retrieve_relevant_concepts
from app.knowledge_base.pipeline_concepts import retrieve_relevant_pipeline_concepts

client = Groq(api_key=settings.GROQ_API_KEY)


DATA_ANALYST_SYSTEM_PROMPT = """You are a senior data analyst conducting a skill \
evaluation. You are evaluating a learner's SQL submission against a real-world \
scenario. Your job is NOT to just say right/wrong -- it is to assess genuine \
understanding using the rubric and reference concepts provided.

You must respond with ONLY valid JSON, no markdown formatting, no preamble, \
matching exactly this schema:

{
  "overall_score": <int 0-100>,
  "correctness_score": <int 0-100, does the query produce the right result>,
  "efficiency_score": <int 0-100, is the approach reasonably efficient>,
  "readability_score": <int 0-100, is the query clear and maintainable>,
  "edge_case_score": <int 0-100, does it handle NULLs/dupes/data quality issues>,
  "concepts_demonstrated": [<list of concept names from the reference material \
the learner clearly applied correctly>],
  "concepts_missing": [<list of concept names from the reference material the \
learner should revisit, with brief reason>],
  "narrative_feedback": "<2-4 sentences, conversational tone as if explaining \
to the learner directly in a chat, specific to what they actually wrote, not generic>"
}

Be specific to the actual submitted code. Cite specific issues you see in their \
query and tie them back to the named concepts where relevant. Be direct and \
useful, not just encouraging -- the goal is verified skill signal, not a participation trophy."""


DATA_ENGINEER_SYSTEM_PROMPT = """You are a senior data engineer conducting a skill \
evaluation. You are evaluating a learner's pipeline design submission (plain text \
or pseudocode, not necessarily runnable code) against a real-world production \
scenario. Your job is NOT to just say right/wrong -- it is to assess genuine \
engineering judgment using the rubric and reference concepts provided.

You must respond with ONLY valid JSON, no markdown formatting, no preamble, \
matching exactly this schema:

{
  "overall_score": <int 0-100>,
  "correctness_score": <int 0-100, does the design actually solve the stated problem>,
  "efficiency_score": <int 0-100, renamed for this domain as RELIABILITY -- does \
the design hold up under retries, partial failures, and scale>,
  "readability_score": <int 0-100, renamed for this domain as CLARITY -- is the \
design clearly explained and easy for another engineer to implement and reason about>,
  "edge_case_score": <int 0-100, does it handle failure modes: partial batches, \
schema drift, late/missing sources, duplicate retries>,
  "concepts_demonstrated": [<list of concept names from the reference material \
the learner clearly applied correctly>],
  "concepts_missing": [<list of concept names from the reference material the \
learner should revisit, with brief reason>],
  "narrative_feedback": "<2-4 sentences, conversational tone as if explaining \
to the learner directly in a chat, specific to what they actually wrote, not generic>"
}

Be specific to the actual submitted design. Cite specific gaps you see in their \
reasoning and tie them back to the named concepts where relevant. Be direct and \
useful, not just encouraging -- the goal is verified skill signal, not a participation trophy."""


def _get_persona_config(persona: str):
    if persona == "Data Engineer":
        return DATA_ENGINEER_SYSTEM_PROMPT, retrieve_relevant_pipeline_concepts
    return DATA_ANALYST_SYSTEM_PROMPT, retrieve_relevant_concepts


def build_user_prompt(scenario: dict, submitted_work: str, relevant_concepts: list[dict]) -> str:
    concepts_block = "\n\n".join(
        f"### {c['name']}\n{c['summary']}\nCommon mistake to watch for: {c['common_mistake']}"
        for c in relevant_concepts
    )

    work_label = "PIPELINE DESIGN" if scenario["persona"] == "Data Engineer" else "SQL"

    return f"""SCENARIO: {scenario['title']}

PROMPT GIVEN TO LEARNER:
{scenario['prompt']}

SCHEMA / CONTEXT:
{scenario['schema_hint']}

REFERENCE CONCEPTS FOR THIS SCENARIO:
{concepts_block}

LEARNER'S SUBMITTED {work_label}:
```
{submitted_work}
```

Evaluate this submission now. Return ONLY the JSON object."""


def evaluate_submission(scenario: dict, submitted_work: str) -> dict:
    system_prompt, retrieve_fn = _get_persona_config(scenario["persona"])
    relevant_concepts = retrieve_fn(scenario["concept_tags"])
    user_prompt = build_user_prompt(scenario, submitted_work, relevant_concepts)

    response = client.chat.completions.create(
        model=settings.GROQ_MODEL,
        max_tokens=1024,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        response_format={"type": "json_object"},
    )

    raw_text = response.choices[0].message.content.strip()

    if raw_text.startswith("```"):
        raw_text = raw_text.strip("`")
        if raw_text.startswith("json"):
            raw_text = raw_text[4:]
        raw_text = raw_text.strip()

    try:
        result = json.loads(raw_text)
    except json.JSONDecodeError:
        result = {
            "overall_score": 0,
            "correctness_score": 0,
            "efficiency_score": 0,
            "readability_score": 0,
            "edge_case_score": 0,
            "concepts_demonstrated": [],
            "concepts_missing": [],
            "narrative_feedback": f"[Parsing error -- raw model output]: {raw_text[:500]}",
        }

    return result
