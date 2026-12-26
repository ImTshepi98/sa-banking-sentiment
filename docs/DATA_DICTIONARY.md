# Data Dictionary: South African Mobile Banking Competitive Benchmarking (100k)

This document defines the grain, schema, data types, relationships, assumptions, and limitations across the raw dataset, processed dashboard artifacts, and MySQL relational model.

## Dataset Source and Scope

- **Source:** Public Google Play Store user reviews (South Africa locale: `country = "za"`, `lang = "en"`), collected via the unofficial `google-play-scraper` Python library in safe, resumable 2,500-review sessions (500 unique reviews per bank per run).
- **Scale:** `100,000` unique reviews (`20,000` per anonymised cohort, Banks A to E).
- **Observation Period:** `2020-11-12` to `2026-12-22`.
- **Fair 5-Bank Overlap Window:** `2024-06` to `2026-12` (`69,991` reviews where all five cohorts are simultaneously active).
- **Granularity:** One row represents one unique Google Play Store review submitted by a user for one banking app.

## 1. Raw Dataset (`data/raw/sa_banks_reviews_100k_raw.csv`)

| Column | Type | Nullable | Description | Example |
| --- | --- | :---: | --- | --- |
| `review_id` | `string (16-char hex)` | No | Primary key. SHA-256 hash of `bank_label + native reviewId` for collision-free anonymised deduplication. | `31a5432a69f60e9f` |
| `bank_label` | `string` | No | Anonymised banking cohort identifier (`Bank A` to `Bank E`). | `Bank E` |
| `review_date` | `datetime` | No | Timestamp when the review was posted on Google Play. | `2026-12-22 10:24:01` |
| `score` | `integer (1 to 5)` | No | User-assigned star rating from 1 (lowest) to 5 (highest). | `5` |
| `content` | `string` | Yes | Written review text with emails and SA phone numbers redacted via regex (`[REDACTED_EMAIL]`, `[REDACTED_PHONE]`). | `Easy to use and fast` |
| `thumbs_up` | `integer` | No | Helpful-vote count displayed on the Play Store. | `0` |
| `app_version` | `string` | Yes | App version reported by Play Store at review creation (`Unknown` when absent). | `3.39.2` |

## 2. Processed Dataset (`data/processed/sa_banks_reviews_100k_cleaned.csv.gz`)

Compact gzipped CSV (`3.95 MB`) powering the interactive Review Explorer in `streamlit_app.py`.

| Column | Type | Description |
| --- | --- | --- |
| `review_id` | `string` | Unique anonymised review identifier (PK). |
| `bank_label` | `string` | Anonymised banking cohort (`Bank A` to `Bank E`). |
| `review_month_ym` | `string (YYYY-MM)` | Categorical month bucket used to prevent continuous-axis plotting bugs. |
| `score` | `integer` | Star rating (`1` to `5`). |
| `vader_compound` | `float (-1.0 to +1.0)` | VADER compound polarity score for `clean_text` (`0.0` when text is empty). |
| `text_sentiment` | `string` | Categorical polarity: `Positive` (`>= 0.05`), `Neutral` (`-0.05` to `0.05`), `Negative` (`<= -0.05`). |
| `is_mismatch` | `boolean` | Candidate rating-text disagreement flag: `True` when (`score >= 4` and `Negative`) or (`score <= 2` and `Positive`). |
| `friction_category` | `string` | Keyword-assigned operational topic (`Stability & Updates`, `Cards & Security`, `Notifications & Marketing`, `UX & Complexity`, or `Unclassified`). |
| `app_version` | `string` | App version string (`Unknown` if blank/null). |
| `thumbs_up` | `integer` | Play Store helpful-vote count. |
| `clean_text` | `string` | Trimmed, PII-redacted written review text. |

## 3. Pre-Aggregated Dashboard Rollups (`data/processed/`)

| File | Grain | Key Measures |
| --- | --- | --- |
| `dashboard_monthly_100k.csv` | `review_month_ym x bank_label` | `total_reviews`, `low_star_reviews`, `mismatch_reviews`, `avg_rating`, `avg_vader`, `low_star_share_pct`, `mismatch_rate_pct`, `in_overlap_window` |
| `dashboard_friction_100k.csv` | `bank_label x friction_category` | `review_count`, `low_star_count`, `avg_rating`, `avg_vader`, `mismatch_count` |
| `dashboard_versions_100k.csv` | `bank_label x app_version` (`n >= 100`) | `review_count`, `low_star_count`, `avg_rating`, `avg_vader`, `low_star_share_pct`, `min_month`, `max_month` |

## 4. Relational Model (MySQL Schema)

| Table | Primary Key | Foreign Key | Purpose |
| --- | --- | --- | --- |
| `bank_metadata` | `bank_label` | None | Dimension table for anonymised cohorts. |
| `bank_reviews` | `review_id` | `bank_label -> bank_metadata.bank_label` | Core fact table of cleaned Play Store reviews. |
| `sentiment_analysis` | `review_id` | `review_id -> bank_reviews.review_id` | VADER scores and candidate mismatch flags. |
| `friction_categories` | `(review_id, category)` | `review_id -> bank_reviews.review_id` | Operational issue classifications linked to reviews. |

## Assumptions and Limitations

1. **Keyword classification nuance:** Rule-based friction tagging catches presence of words like `simple` or `user friendly`, meaning `UX & Complexity` can include **positive praise** (not solely complaints), especially for high-rated cohorts such as Bank E (`1,685` tags). Filter by `score <= 2` when isolating negative friction.
2. **Uneven temporal depth:** Collecting the `20,000` newest reviews per cohort produces deeper history for slower-velocity apps (Bank D back to `2020-11`) than faster-velocity apps (Bank B back to `2024-06`). Use the **fair 5-bank overlap window (`2024-06` to `2026-12`)** for cross-cohort time comparisons.
3. **Self-selection bias:** Public app store reviews over-represent extreme experiences and do not reflect market share, revenue share, or all active customers.
4. **Candidate disagreements:** `is_mismatch = True` (`6,522` reviews, `6.52%`) flags candidates for manual QA, not confirmed hidden dissatisfaction.
5. **Privacy & anonymisation:** Reviewer identities are not stored, `review_id` values are SHA-256 hashes, emails and SA phone numbers are redacted, and cohorts are labelled `Bank A` to `Bank E`.
