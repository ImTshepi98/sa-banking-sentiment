USE sa_bank_reviews_db;

WITH bank_stats AS (
    SELECT
        r.bank_label,
        m.platform,
        COUNT(*) AS total_reviews,
        ROUND(AVG(r.score), 2) AS avg_star_rating,
        SUM(CASE WHEN r.score <= 2 THEN 1 ELSE 0 END) AS low_star_reviews,
        SUM(CASE WHEN r.score >= 4 THEN 1 ELSE 0 END) AS high_star_reviews,
        SUM(CASE WHEN r.score <= 2 THEN r.thumbs_up ELSE 0 END) AS low_star_thumbs_up,
        MIN(r.review_month) AS earliest_month,
        MAX(r.review_month) AS latest_month
    FROM bank_reviews r
    JOIN bank_metadata m
        ON r.bank_label = m.bank_label
    GROUP BY r.bank_label, m.platform
)
SELECT
    bank_label,
    total_reviews,
    avg_star_rating,
    low_star_reviews,
    ROUND(100.0 * low_star_reviews / total_reviews, 1) AS low_star_pct,
    ROUND(100.0 * high_star_reviews / total_reviews, 1) AS high_star_pct,
    low_star_thumbs_up,
    CONCAT(earliest_month, ' to ', latest_month) AS date_window
FROM bank_stats
ORDER BY avg_star_rating DESC, low_star_pct ASC
;

-- Q2. Month-over-Month Rating & Low-Star Shifts
USE sa_bank_reviews_db;

WITH monthly_metrics AS (
    SELECT
        bank_label,
        review_month,
        COUNT(*) AS monthly_reviews,
        ROUND(AVG(score), 2) AS avg_star_rating,
        ROUND(100.0 * SUM(CASE WHEN score <= 2 THEN 1 ELSE 0 END) / COUNT(*), 1) AS low_star_pct
    FROM bank_reviews
    GROUP BY bank_label, review_month
)
SELECT
    bank_label,
    review_month,
    monthly_reviews,
    avg_star_rating,
    LAG(avg_star_rating) OVER (
        PARTITION BY bank_label
        ORDER BY review_month
    ) AS prev_month_avg_rating,
    ROUND(
        avg_star_rating - LAG(avg_star_rating) OVER (
            PARTITION BY bank_label
            ORDER BY review_month
        ),
        2
    ) AS mom_rating_delta,
    low_star_pct,
    LAG(low_star_pct) OVER (
        PARTITION BY bank_label
        ORDER BY review_month
    ) AS prev_month_low_star_pct
FROM monthly_metrics
ORDER BY bank_label, review_month;

-- Q3. Top Community-Upvoted 1–2 Star Reviews per Bank
USE sa_bank_reviews_db;

WITH ranked_complaints AS (
    SELECT
        bank_label,
        review_id,
        review_month,
        score,
        thumbs_up,
        word_count,
        LEFT(clean_text, 140) AS text_preview,
        ROW_NUMBER() OVER (
            PARTITION BY bank_label
            ORDER BY thumbs_up DESC, review_date DESC, review_id ASC
        ) AS complaint_rank
    FROM bank_reviews
    WHERE score <= 2
      AND has_text = 1
)
SELECT
    bank_label,
    complaint_rank,
    review_id,
    review_month,
    score,
    thumbs_up,
    word_count,
    text_preview
FROM ranked_complaints
WHERE complaint_rank <= 3
ORDER BY bank_label, complaint_rank;

-- Q4. Star Rating vs. Review Length & Engagement Distribution
USE sa_bank_reviews_db;

WITH score_profile AS (
    SELECT
        bank_label,
        score,
        COUNT(*) AS review_count,
        ROUND(AVG(word_count), 1) AS avg_words,
        ROUND(AVG(thumbs_up), 2) AS avg_thumbs_up,
        MAX(thumbs_up) AS max_thumbs_up
    FROM bank_reviews
    GROUP BY bank_label, score
),
bank_totals AS (
    SELECT
        bank_label,
        SUM(review_count) AS total_bank_reviews
    FROM score_profile
    GROUP BY bank_label
)
SELECT
    s.bank_label,
    s.score,
    s.review_count,
    ROUND(100.0 * s.review_count / t.total_bank_reviews, 1) AS pct_of_bank,
    s.avg_words,
    s.avg_thumbs_up,
    s.max_thumbs_up
FROM score_profile s
JOIN bank_totals t
    ON s.bank_label = t.bank_label
ORDER BY s.bank_label, s.score;

-- Q5. High-Severity Review Volume & Polarity Skew by Bank (Next Analytical Step)
USE sa_bank_reviews_db;

WITH bank_kpis AS (
    SELECT
        bank_label,
        COUNT(*) AS total_reviews,
        SUM(CASE WHEN score = 1 THEN 1 ELSE 0 END) AS one_star_count,
        SUM(CASE WHEN score = 5 THEN 1 ELSE 0 END) AS five_star_count,
        SUM(CASE WHEN score <= 2 AND thumbs_up >= 10 THEN 1 ELSE 0 END) AS viral_complaints,
        ROUND(AVG(CASE WHEN score <= 2 THEN word_count END), 1) AS avg_low_star_words,
        ROUND(AVG(CASE WHEN score = 5 THEN word_count END), 1) AS avg_five_star_words
    FROM bank_reviews
    GROUP BY bank_label
)
SELECT
    bank_label,
    total_reviews,
    one_star_count,
    five_star_count,
    ROUND(1.0 * five_star_count / NULLIF(one_star_count, 0), 2) AS five_to_one_ratio,
    viral_complaints,
    avg_low_star_words,
    avg_five_star_words,
    ROUND(avg_low_star_words / NULLIF(avg_five_star_words, 0), 2) AS complaint_verbosity_ratio
FROM bank_kpis
ORDER BY five_to_one_ratio DESC;