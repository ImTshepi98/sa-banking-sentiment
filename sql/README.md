# Advanced SQL Analytics (`sql/`)

This folder contains the MySQL schema, seed scripts, baseline aggregations, and advanced analytical queries supporting the **100,000-review South African mobile banking study** (Banks A to E, November 2020 to December 2026).

*Note: MySQL query result screenshots are not included in this repository yet. Every script is provided directly so the full analytical layer can be inspected and reproduced.*

## Script Execution Order

| Order | Script | Purpose |
| :---: | --- | --- |
| 1 | [`01_create_tables.sql`](01_create_tables.sql) | Creates the normalised 4-table schema (`bank_metadata`, `bank_reviews`, `sentiment_analysis`, `friction_categories`). |
| 2 | [`02_seed_bank_metadata.sql`](02_seed_bank_metadata.sql) | Seeds cohort metadata for anonymised Banks A to E. |
| 3 | [`03_analytical_queries.sql`](03_analytical_queries.sql) | Baseline star rating, tone, and review volume summaries. |
| 4 | [`04_sentiment_friction_rollups.sql`](04_sentiment_friction_rollups.sql) | Aggregated sentiment and friction category rollups. |
| 5 | [`05_advanced_100k_analytics.sql`](05_advanced_100k_analytics.sql) | **Showcase BI query suite** using CTEs, window functions, release-regression ranking, and data-quality audits. |

## What `05_advanced_100k_analytics.sql` Answers

Each query serves a concrete launch-readiness or operational decision:

| # | Query | SQL Techniques Used | Business Question & Key Insight |
| :---: | --- | --- | --- |
| **1** | **Cohort KPI Scorecard** | CTE, `INNER JOIN`, `RANK() OVER`, `MAX() OVER`, `CASE` | *How does each bank compare to the leader and launch guardrails?* Ranks Banks A to E, calculates the exact star gap vs the leader (`Bank E: 4.62 / 5`), and flags each cohort against the launch bar (`avg_rating >= 4.50`, `low_star_share_pct <= 10.0`, `mismatch_rate_pct <= 5.0`). |
| **2** | **Monthly Trends & Rolling Average** | CTE, `DATE_FORMAT`, `LAG() OVER`, rolling `AVG() OVER` (`ROWS BETWEEN 2 PRECEDING AND CURRENT ROW`) | *Are ratings improving or sliding over a fair shared period?* Filters strictly to the **5-bank overlap window (`2024-06` onwards, `69,991` rows)** and computes month-over-month change alongside a 3-month rolling average to smooth short-term noise. |
| **3** | **Negative Friction Share** | CTE, `INNER JOIN`, `SUM() OVER (PARTITION BY bank_label)` | *Which operational issues dominate genuine complaints?* Isolates **1- and 2-star reviews (`score <= 2`)** and excludes `Unclassified` rows so each bank's complaint mix reflects real friction rather than positive praise. |
| **4** | **Release-Regression Detection** | CTE, `COALESCE`/`NULLIF`/`TRIM`, `HAVING COUNT(*) >= 100`, `RANK() OVER (PARTITION BY bank_label)` | *Which app updates triggered the worst complaint waves?* Screens out sparse versions (`n < 100`) and `Unknown` tags, surfacing the top 15 worst releases by low-rating share (such as `Bank C v3.39.2` at `68.6%` and `Bank B v3.1.5` at `68.3%`). |
| **5** | **Data-Quality Reconciliation Audit** | `UNION ALL`, `LEFT JOIN ... IS NULL`, `COUNT(DISTINCT)` | *Did loading produce missing links or duplicates?* Verifies row-count parity between `bank_reviews` and `sentiment_analysis`, checks for **zero orphan rows**, and confirms **zero duplicate `review_id`s** across the 100,000-row table. |

## How to Run Locally

1. Ensure MySQL 8.0+ is installed (window functions and CTEs require MySQL 8.0 or later).
2. Create a database and run the scripts in order (`01` through `05`) after loading the cleaned CSV into your tables:
   ```sql
   CREATE DATABASE sa_banking_sentiment;
   USE sa_banking_sentiment;
   SOURCE sql/01_create_tables.sql;
   SOURCE sql/02_seed_bank_metadata.sql;
   -- Load cleaned 100k dataset into bank_reviews, sentiment_analysis, and friction_categories
   SOURCE sql/03_analytical_queries.sql;
   SOURCE sql/04_sentiment_friction_rollups.sql;
   SOURCE sql/05_advanced_100k_analytics.sql;
   ```
3. To inspect the Python-side equivalent data-quality checks without MySQL, run `python src/validate_pipeline.py` from the project root (`10 / 10 PASSED`).

Back to the **[main project README](../README.md)**.
