"""
Lightweight knowledge base for the Data Analyst persona (SQL scenarios).

This is intentionally simple (no vector DB) for the MVP — keyword-matched
retrieval against a small curated concept library. This is the seam where
you'd swap in Pinecone + embeddings (like DocMind) to scale to more personas
and a much larger concept library without changing the evaluation flow.
"""

SQL_CONCEPTS = {
    "window_functions": {
        "name": "Window Functions",
        "summary": (
            "Window functions (ROW_NUMBER, RANK, DENSE_RANK, LAG, LEAD) compute "
            "values across a set of rows related to the current row, without "
            "collapsing rows like GROUP BY does. Used for running totals, "
            "rankings within partitions, and period-over-period comparisons."
        ),
        "common_mistake": (
            "Using GROUP BY + a subquery to simulate ranking instead of RANK()/"
            "DENSE_RANK() — works but is harder to read and often slower."
        ),
    },
    "joins": {
        "name": "Joins (INNER/LEFT/RIGHT/FULL)",
        "summary": (
            "INNER JOIN returns only matching rows. LEFT JOIN keeps all rows "
            "from the left table even without a match. Choosing the wrong join "
            "type silently drops or duplicates data."
        ),
        "common_mistake": (
            "Using INNER JOIN when the intent was to keep unmatched rows "
            "(e.g., customers with zero orders), silently excluding them from results."
        ),
    },
    "null_handling": {
        "name": "NULL Handling",
        "summary": (
            "NULL is not a value — it's the absence of one. Comparisons like "
            "`column = NULL` always evaluate to unknown/false. Use IS NULL / "
            "IS NOT NULL, and be deliberate with COALESCE for default values."
        ),
        "common_mistake": (
            "Writing `WHERE column != NULL` expecting it to filter NULLs, "
            "when it silently returns zero rows for that condition."
        ),
    },
    "aggregation": {
        "name": "Aggregation & GROUP BY",
        "summary": (
            "Every non-aggregated column in SELECT must appear in GROUP BY. "
            "Aggregate functions (SUM, COUNT, AVG) collapse multiple rows into one."
        ),
        "common_mistake": (
            "Forgetting to GROUP BY a dimension, causing aggregates to compute "
            "over the entire table instead of per-group."
        ),
    },
    "subqueries": {
        "name": "Subqueries & CTEs",
        "summary": (
            "Common Table Expressions (WITH clause) and subqueries let you "
            "break complex logic into named, readable steps. CTEs are generally "
            "preferred for readability over deeply nested subqueries."
        ),
        "common_mistake": (
            "Deeply nesting subqueries instead of using a CTE, making the "
            "query hard to read, debug, and maintain."
        ),
    },
    "data_cleaning": {
        "name": "Data Cleaning (TRIM, CAST, deduplication)",
        "summary": (
            "Real-world data is messy: inconsistent casing, stray whitespace, "
            "wrong types, duplicate rows. Production queries account for this "
            "before aggregating, not after."
        ),
        "common_mistake": (
            "Aggregating directly on messy text fields (e.g., grouping by a "
            "category column with inconsistent capitalization), silently "
            "splitting what should be one group into several."
        ),
    },
}


def retrieve_relevant_concepts(scenario_tags: list[str]) -> list[dict]:
    """
    Given a scenario's tagged concepts, retrieve the reference material.
    In the full version this becomes embedding-based semantic retrieval
    (Pinecone) over a much larger concept library, exactly like DocMind's
    RAG pipeline — same pattern, different domain.
    """
    return [SQL_CONCEPTS[tag] for tag in scenario_tags if tag in SQL_CONCEPTS]
