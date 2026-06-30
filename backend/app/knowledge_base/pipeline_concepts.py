"""
Lightweight knowledge base for the Data Engineer persona (pipeline design
scenarios). Same keyword-matched retrieval pattern as sql_concepts.py —
the seam where you'd swap in Pinecone + embeddings to scale, exactly like
DocMind's RAG pipeline applied to a second domain.
"""

PIPELINE_CONCEPTS = {
    "idempotency": {
        "name": "Idempotent Pipeline Design",
        "summary": (
            "A pipeline is idempotent if running it twice with the same input "
            "produces the same result as running it once — no duplicate rows, "
            "no double-counted aggregates. Critical for safe retries after a "
            "partial failure."
        ),
        "common_mistake": (
            "Using blind INSERT for incremental loads, so a retried run after "
            "a partial failure creates duplicate rows instead of upserting "
            "cleanly."
        ),
    },
    "schema_evolution": {
        "name": "Schema Evolution & Backward Compatibility",
        "summary": (
            "Upstream schemas change — new columns appear, types shift, fields "
            "get renamed. A resilient pipeline detects and handles this "
            "gracefully instead of crashing the whole run or silently dropping "
            "data."
        ),
        "common_mistake": (
            "Hardcoding a fixed column list, so a single upstream schema "
            "change silently drops new fields or crashes the entire job."
        ),
    },
    "incremental_loading": {
        "name": "Incremental / Delta Loading",
        "summary": (
            "Rather than reprocessing the full dataset every run, incremental "
            "loading tracks a watermark (timestamp or ID) and only pulls new "
            "or changed records, reducing cost and runtime as data grows."
        ),
        "common_mistake": (
            "Doing a full table reload every run, which works at small scale "
            "but becomes infeasible (cost, time) as the source table grows."
        ),
    },
    "failure_handling": {
        "name": "Failure Handling & Dead-Letter Queues",
        "summary": (
            "Bad records (malformed JSON, type mismatches, constraint "
            "violations) should be quarantined for inspection, not silently "
            "dropped and not allowed to crash the entire batch."
        ),
        "common_mistake": (
            "Wrapping the whole pipeline in a single try/except that skips "
            "the entire batch on any single bad record, losing otherwise-"
            "valid data alongside the bad row."
        ),
    },
    "data_quality_checks": {
        "name": "Data Quality Validation Gates",
        "summary": (
            "Before data lands in a downstream table consumers depend on, "
            "automated checks (row count sanity, null-rate thresholds, "
            "referential integrity) should gate the load — catching issues "
            "before they reach dashboards or models."
        ),
        "common_mistake": (
            "Loading data directly into the production table with no "
            "validation step, so a malformed upstream extract silently "
            "corrupts everything downstream."
        ),
    },
    "orchestration": {
        "name": "Orchestration & Dependency Management",
        "summary": (
            "Pipeline steps often have dependencies (transform must wait for "
            "extract; downstream tables wait for upstream ones). Explicit "
            "dependency graphs (Airflow, Dagster-style DAGs) make this "
            "reliable; ad-hoc cron scheduling does not."
        ),
        "common_mistake": (
            "Using fixed-time cron scheduling for dependent steps, so a slow "
            "upstream run causes the downstream step to read stale or "
            "incomplete data."
        ),
    },
}


def retrieve_relevant_pipeline_concepts(scenario_tags: list[str]) -> list[dict]:
    """Same retrieval pattern as retrieve_relevant_concepts, second domain."""
    return [PIPELINE_CONCEPTS[tag] for tag in scenario_tags if tag in PIPELINE_CONCEPTS]
