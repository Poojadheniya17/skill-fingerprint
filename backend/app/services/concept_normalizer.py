"""
Concept name normalization -- the LLM evaluation prompt returns concept
names in `concepts_demonstrated` / `concepts_missing` as human-readable
strings (e.g. "Aggregation & GROUP BY"), but the rest of the system
(role profiles, heatmap, scenarios, the chat context builder) keys
everything off the canonical snake_case concept ID (e.g. "aggregation").

Without normalization, every LLM evaluation silently creates a *second*,
disconnected concept entry under the display-name string instead of
updating the real one -- which is exactly the bug that made the org
heatmap appear empty for real cohort members while a separate
"Aggregation & GROUP BY" column accumulated all the live evaluation data
instead. This module is the single place that resolves either form back
to the canonical ID before anything gets persisted.
"""

from app.knowledge_base.sql_concepts import SQL_CONCEPTS
from app.knowledge_base.pipeline_concepts import PIPELINE_CONCEPTS

ALL_CONCEPTS = {**SQL_CONCEPTS, **PIPELINE_CONCEPTS}

# Build a reverse lookup: lowercased display name -> canonical snake_case id.
# e.g. "aggregation & group by" -> "aggregation"
_DISPLAY_NAME_TO_ID = {
    info["name"].strip().lower(): concept_id
    for concept_id, info in ALL_CONCEPTS.items()
}


def normalize_concept(raw: str) -> str:
    """
    Resolve a concept string from anywhere (LLM output, frontend, API
    caller) back to its canonical snake_case ID.

    Handles three cases:
    1. Already a valid canonical ID ("aggregation") -> returned as-is.
    2. A known display name ("Aggregation & GROUP BY") -> mapped to "aggregation".
    3. Anything else (LLM drift, typo, unknown concept) -> best-effort
       slugified fallback, so it's at least internally consistent rather
       than silently creating a near-duplicate of an existing concept.
    """
    if not raw:
        return raw

    cleaned = raw.strip()

    if cleaned in ALL_CONCEPTS:
        return cleaned

    lowered = cleaned.lower()
    if lowered in _DISPLAY_NAME_TO_ID:
        return _DISPLAY_NAME_TO_ID[lowered]

    # Fallback: slugify so at least repeated calls with the same unknown
    # string land on the same key, rather than fragmenting further.
    slug = (
        lowered
        .replace("&", "and")
        .replace("/", " ")
        .replace("-", " ")
    )
    slug = "_".join(part for part in slug.split() if part)
    return slug or cleaned
