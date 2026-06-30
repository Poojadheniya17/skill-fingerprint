"""
Scenario bank — realistic, job-like tasks (not generic textbook questions).
This is the "domain first, scenario driven" piece that mirrors Enqurious's
own stated philosophy.
"""

SCENARIOS = {
    "sales_top_n_per_region": {
        "id": "sales_top_n_per_region",
        "persona": "Data Analyst",
        "title": "Top 2 Products per Region",
        "prompt": (
            "You're given a `sales` table with columns "
            "(region, product, revenue, sale_date). Some product names have "
            "inconsistent casing (e.g., 'Laptop' vs 'laptop'), and a few rows "
            "have NULL revenue from failed transactions.\n\n"
            "Write a SQL query that returns the top 2 products by total "
            "revenue in each region, handling the data quality issues so "
            "they don't silently corrupt the ranking."
        ),
        "concept_tags": ["window_functions", "data_cleaning", "null_handling", "aggregation"],
        "schema_hint": "sales(region TEXT, product TEXT, revenue NUMERIC, sale_date DATE)",
    },
    "customer_churn_join": {
        "id": "customer_churn_join",
        "persona": "Data Analyst",
        "title": "Customers With No Recent Orders",
        "prompt": (
            "You have `customers` (customer_id, name, signup_date) and "
            "`orders` (order_id, customer_id, order_date). "
            "Write a query to find all customers who have never placed an "
            "order, or whose last order was more than 90 days ago."
        ),
        "concept_tags": ["joins", "null_handling", "subqueries"],
        "schema_hint": (
            "customers(customer_id INT, name TEXT, signup_date DATE); "
            "orders(order_id INT, customer_id INT, order_date DATE)"
        ),
    },
    "retry_safe_ingestion": {
        "id": "retry_safe_ingestion",
        "persona": "Data Engineer",
        "title": "Retry-Safe Order Ingestion Pipeline",
        "prompt": (
            "You're designing a pipeline that pulls new orders from an "
            "upstream orders API every 15 minutes and loads them into a "
            "warehouse `orders` table. The API occasionally times out "
            "mid-batch, and the pipeline needs to be re-run safely after "
            "any failure without creating duplicate or partial rows.\n\n"
            "Describe (in plain text or pseudocode) how you'd design this "
            "pipeline: how you track what's already been loaded, how you "
            "handle a partial-batch failure on retry, and how you'd detect "
            "if the upstream API silently changes its response schema."
        ),
        "concept_tags": ["idempotency", "incremental_loading", "schema_evolution", "failure_handling"],
        "schema_hint": (
            "orders(order_id TEXT PRIMARY KEY, customer_id TEXT, "
            "amount NUMERIC, created_at TIMESTAMP, loaded_at TIMESTAMP)"
        ),
    },
    "multi_source_quality_gate": {
        "id": "multi_source_quality_gate",
        "persona": "Data Engineer",
        "title": "Data Quality Gate for a Multi-Source Daily Load",
        "prompt": (
            "Three upstream systems (CRM, billing, support tickets) feed a "
            "daily batch job that lands data into tables your company's "
            "exec dashboards read directly every morning. One bad upstream "
            "extract last month silently corrupted the dashboard numbers "
            "for a full day before anyone noticed.\n\n"
            "Describe how you'd redesign this pipeline to prevent that from "
            "happening again — what checks run before data is allowed to "
            "reach the dashboard tables, what happens to a batch that fails "
            "a check, and how the pipeline stays reliable even if one of "
            "the three sources is late or partially broken."
        ),
        "concept_tags": ["data_quality_checks", "failure_handling", "orchestration"],
        "schema_hint": (
            "staging_crm, staging_billing, staging_tickets -> "
            "validated -> dashboard_facts"
        ),
    },
}


def get_scenario(scenario_id: str) -> dict:
    return SCENARIOS.get(scenario_id)


def list_scenarios(persona: str = None) -> list[dict]:
    if persona:
        return [s for s in SCENARIOS.values() if s["persona"] == persona]
    return list(SCENARIOS.values())
