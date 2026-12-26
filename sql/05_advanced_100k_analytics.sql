-- =========================================================================
-- 05_advanced_100k_analytics.sql
-- Purpose: Graduate BI / SQL Analyst showcase queries serving business
--          decisions for the South African challenger-bank launch study.
-- Features: CTEs, window functions (RANK, LAG, rolling AVG, SUM OVER),
--           release-regression detection, and data-quality reconciliation.
-- =========================================================================

-- 1. Cohort KPI Scorecard with Window Ranking & Spread vs. Leader
WITH cohort_metrics AS (
    SELECT
        r.bank_label,
        COUNT(*) AS total_reviews,
        ROUND(AVG(r.score), 2) AS avg_rating,
        ROUND(AVG(s.vader_compound), 3) AS avg_vader,
        ROUND(100.0 * SUM(CASE WHEN r.score <= 2 THEN 1 ELSE 0 END) / COUNT(*), 2) AS low_star_share_pct,
        ROUND(100.0 * SUM(CASE WHEN s.is_mismatch = 1 THEN 1 ELSE 0 END) / COUNT(*), 2) AS mismatch_rate_pct
    FROM bank_reviews r
    INNER JOIN sentiment_analysis s ON r.review_id = s.review_id
    GROUP BY r.bank_label
)
SELECT
    RANK() OVER (ORDER BY avg_rating DESC) AS quality_rank,
    bank_label,
    total_reviews,
    avg_rating,
    ROUND(avg_rating - MAX(avg_rating) OVER (), 2) AS gap_vs_leader_stars,
    avg_vader,
    low_star_share_pct,
    mismatch_rate_pct,
    CASE
        WHEN avg_rating >= 4.50 AND low_star_share_pct <= 10.0 AND mismatch_rate_pct <= 5.0
            THEN 'Meets Launch Bar'
        ELSE 'Below Launch Bar'
    END AS launch_kpi_status
FROM cohort_metrics
ORDER BY quality_rank;


-- 2. Monthly Trends with LAG (MoM Delta) and 3-Month Rolling Average
WITH monthly_cohort AS (
    SELECT
        DATE_FORMAT(r.review_date, '%Y-%m') AS review_month_ym,
        r.bank_label,
        COUNT(*) AS monthly_reviews,
        ROUND(AVG(r.score), 3) AS avg_rating,
        ROUND(100.0 * SUM(CASE WHEN r.score <= 2 THEN 1 ELSE 0 END) / COUNT(*), 2) AS low_star_share_pct
    FROM bank_reviews r
    WHERE DATE_FORMAT(r.review_date, '%Y-%m') >= '2024-06'   -- Fair 5-bank overlap window
    GROUP BY DATE_FORMAT(r.review_date, '%Y-%m'), r.bank_label
)
SELECT
    review_month_ym,
    bank_label,
    monthly_reviews,
    avg_rating,
    ROUND(
        avg_rating - LAG(avg_rating) OVER (PARTITION BY bank_label ORDER BY review_month_ym),
        3
    ) AS mom_rating_change,
    ROUND(
        AVG(avg_rating) OVER (
            PARTITION BY bank_label
            ORDER BY review_month_ym
            ROWS BETWEEN 2 PRECEDING AND CURRENT ROW
        ),
        3
    ) AS rolling_3m_avg_rating,
    low_star_share_pct
FROM monthly_cohort
ORDER BY bank_label, review_month_ym;


-- 3. Negative Friction Share Within Each Cohort (Isolating Score <= 2 Complaints)
WITH neg_friction AS (
    SELECT
        r.bank_label,
        f.category AS friction_category,
        COUNT(*) AS negative_reviews
    FROM bank_reviews r
    INNER JOIN friction_categories f ON r.review_id = f.review_id
    WHERE r.score <= 2
      AND f.category <> 'Unclassified'
    GROUP BY r.bank_label, f.category
)
SELECT
    bank_label,
    friction_category,
    negative_reviews,
    ROUND(
        100.0 * negative_reviews / SUM(negative_reviews) OVER (PARTITION BY bank_label),
        2
    ) AS share_of_cohort_complaints_pct
FROM neg_friction
ORDER BY bank_label, negative_reviews DESC;


-- 4. Release-Regression Detection by App Version (n >= 100 reviews)
WITH version_stats AS (
    SELECT
        bank_label,
        COALESCE(NULLIF(TRIM(app_version), ''), 'Unknown') AS app_version,
        COUNT(*) AS review_count,
        ROUND(AVG(score), 2) AS avg_rating,
        ROUND(100.0 * SUM(CASE WHEN score <= 2 THEN 1 ELSE 0 END) / COUNT(*), 2) AS low_star_share_pct,
        MIN(DATE_FORMAT(review_date, '%Y-%m')) AS first_seen_month,
        MAX(DATE_FORMAT(review_date, '%Y-%m')) AS last_seen_month
    FROM bank_reviews
    GROUP BY bank_label, COALESCE(NULLIF(TRIM(app_version), ''), 'Unknown')
    HAVING COUNT(*) >= 100 AND app_version <> 'Unknown'
)
SELECT
    bank_label,
    app_version,
    review_count,
    avg_rating,
    low_star_share_pct,
    first_seen_month,
    last_seen_month,
    RANK() OVER (PARTITION BY bank_label ORDER BY low_star_share_pct DESC) AS worst_release_rank
FROM version_stats
ORDER BY low_star_share_pct DESC
LIMIT 15;


-- 5. Data-Quality Reconciliation Audit (Zero Orphans & Row-Count Parity)
SELECT 'bank_reviews_total' AS check_name, COUNT(*) AS value FROM bank_reviews
UNION ALL
SELECT 'sentiment_analysis_total', COUNT(*) FROM sentiment_analysis
UNION ALL
SELECT 'orphan_sentiment_rows', COUNT(*)
FROM sentiment_analysis s
LEFT JOIN bank_reviews r ON s.review_id = r.review_id
WHERE r.review_id IS NULL
UNION ALL
SELECT 'duplicate_review_ids', COUNT(*) - COUNT(DISTINCT review_id) FROM bank_reviews;
