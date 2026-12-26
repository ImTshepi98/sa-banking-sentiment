# Technical Methodology & Statistical Validation (100,000 Reviews)

This document holds the statistical, NLP, database, and data-quality details behind **South African Mobile Banking: App Quality & Customer Feedback**. The main `README.md` keeps the executive narrative concise and plain-English for business readers.

## 1. Data Collection & Dual Deduplication

- **Source:** Public Google Play Store reviews (`country = "za"`, `lang = "en"`) collected via `google-play-scraper` in automated, rate-limit-safe sessions (`src/run_collection_session.py`).
- **Rate-limit safety:** `BATCH_SIZE = 200`, jittered `3.0` to `6.0s` delays between batches, `8.0` to `15.0s` cooldown between banks, exponential backoff (`30s -> 60s -> 120s -> 240s`), pickled `continuation_token` checkpoints, atomic `.tmp` CSV writes, lock file, and Google Apps Script milestone emails (`20k`, `40k`, `60k`, `80k`, `100k`).
- **Dual deduplication:** Every record is checked against both (1) `review_id` (16-char SHA-256 hash of `bank_label + native reviewId`) and (2) a normalised content fingerprint (`bank_label | review_date | score | normalised_text`).
- **PII redaction:** Email addresses and South African mobile phone numbers are replaced with `[REDACTED_EMAIL]` and `[REDACTED_PHONE]`.

## 2. Automated Pipeline Data-Quality Audit (`src/validate_pipeline.py`)

All 10 automated assertions passed:
- Raw and cleaned row counts == `100,000`
- Unique `review_id`s == `100,000` (`0` duplicates)
- Exact balance: `20,000` reviews per bank (`Bank A` to `Bank E`)
- Star ratings strictly in `1` to `5` (`0` nulls)
- Zero nulls in key columns (`review_id`, `bank_label`, `review_month_ym`)
- `vader_compound` complete and bounded in `[-1.0, 1.0]`
- Zero leaked emails (`0`) and zero leaked SA phone numbers (`0`)

## 3. Omnibus & Pairwise Post-Hoc Statistical Tests

### Omnibus Kruskal-Wallis Tests (`n = 100,000`, `df = 4`)
- **Star ratings:** `H = 4,620.18, p < 0.0001`
- **VADER compound polarity:** `H = 2,952.50, p < 0.0001`

### Pairwise Mann-Whitney U Post-Hoc Tests (Star Ratings, Holm-Bonferroni Corrected)

Positive `rank_biserial_r` means the first bank ranks higher; negative means the second bank ranks higher.

| Pair | Mean Diff (Stars) | z-stat | Holm-Adjusted p-value | Effect Size (`r`) | Significant (p < 0.05) |
| --- | ---: | ---: | ---: | ---: | :---: |
| Bank C vs Bank E | -0.840 | -55.27 | < 0.0001 | -0.2545 | Yes |
| Bank D vs Bank E | -0.852 | -54.92 | < 0.0001 | -0.2523 | Yes |
| Bank B vs Bank E | -0.784 | -49.53 | < 0.0001 | -0.2236 | Yes |
| Bank A vs Bank C | +0.544 | +34.83 | < 0.0001 | +0.1671 | Yes |
| Bank A vs Bank D | +0.557 | +34.66 | < 0.0001 | +0.1659 | Yes |
| Bank A vs Bank B | +0.489 | +29.32 | < 0.0001 | +0.1385 | Yes |
| Bank A vs Bank E | -0.295 | -21.18 | < 0.0001 | -0.0872 | Yes |
| Bank B vs Bank D | +0.068 | +5.07 | < 0.0001 | +0.0254 | Yes |
| Bank B vs Bank C | +0.055 | +5.01 | < 0.0001 | +0.0252 | Yes |
| Bank C vs Bank D | +0.012 | +0.09 | 0.9260 | +0.0005 | **No** |

**Interpretation:** Nine of ten pairs differ significantly. Only **Bank C vs Bank D** (`p_holm = 0.926`, `r = 0.0005`) shows no statistically meaningful difference in star-rating distributions across the full 100k dataset.

## 4. Multi-Label Negative Complaint Co-Occurrence (`score <= 2`)

To remove positive-keyword noise (for example, `"simple"` inside `UX & Complexity`), `src/build_enhanced_100k_analytics.py` applies strict complaint-only multi-label regex matching on 1- and 2-star reviews:
- **Stability & Updates + Cards & Security:** `1,316` overlapping complaints (largest compound failure)
- **Stability & Updates + Ease of Use (Negative):** `486`
- **Cards & Security + Ease of Use (Negative):** `376`
- **Stability & Updates + Notifications & Marketing:** `177`
- **Cards & Security + Notifications & Marketing:** `154`
- **Notifications & Marketing + Ease of Use (Negative):** `70`

## 5. Limitations

- **Self-selection bias:** Public reviews over-represent extreme positive and negative experiences.
- **Uneven historical span:** Pulling the `20,000` newest reviews per bank stretches slower apps back to `2020-11` (Bank D) vs `2024-06` (Bank B). Use the common overlap window (`2024-06` to `2026-12`, `69,991` rows) for fair trend comparisons.
- **Lexicon limits:** VADER can misread sarcasm, emojis, and banking jargon. Complete the stratified 200-review annotation in `data/processed/vader_validation_sample_200.csv` and run `python src/evaluate_vader_validation.py` to publish precision, recall, and F1-score.
- **Anonymisation:** `Bank A` to `Bank E` are analytical cohorts, not confirmed brand-level market rankings.
