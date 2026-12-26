# South African Mobile Banking: App Quality & Customer Feedback

**A customer feedback and sentiment analysis of 100,000 Google Play Store reviews (`20,000` per anonymised bank group, November 2020 to December 2026) showing what frustrates users, which app updates trigger complaint spikes, and how each bank compares.**

**[Live Dashboard](https://sa-banking-sentiment-analysis.streamlit.app)** | **[Written Findings Report](reports/written_findings_report.pdf)** | **[Slide Deck Preview](reports/stakeholder-slide-deck.md)** | **[Business Problem Brief](reports/business_problem_brief.pdf)** | **[Data Dictionary](docs/DATA_DICTIONARY.md)** | **[Methodology](docs/METHODOLOGY.md)** | **[Advanced SQL Guide](sql/README.md)**

## Executive Summary

When a mobile banking app update causes crashes, sign-in failures, or delayed security codes, customers leave 1-star reviews and turn to support channels. Because overall star averages lag behind emerging faults and can hide complaints written inside high ratings, this project pairs **star ratings** with **written review sentiment** across **100,000 public reviews** to help banking teams:

1. **Spot troubled app updates early** by tracking low-rating shares per app version.
2. **Focus on real complaints** by isolating 1- and 2-star reviews from positive praise.
3. **Catch mismatched feedback** where written wording disagrees with the star rating (`6,522` reviews flagged for human review).
4. **Benchmark fairly against peers** using balanced cohorts (`20,000` reviews per bank) and a shared 5-bank overlap window (June 2024 to December 2026, `69,991` reviews).

| Key Metric | Initial 2,500 Snapshot | Full 100,000 Dataset |
| --- | ---: | ---: |
| Unique reviews analysed | 2,500 (500 / bank) | **100,000 (20,000 / bank)** |
| Date span | Sep to Dec 2026 | **Nov 2020 to Dec 2026** |
| Shared 5-bank overlap window | Partial | **Jun 2024 to Dec 2026 (69,991 rows)** |
| Highest-rated bank | Bank A (4.22 / 5) | **Bank E (4.62 / 5)** |
| Low ratings (1 or 2 stars) | 22.16% | **20.13% (20,132 reviews)** |
| Mismatched reviews to check | 164 (6.56%) | **6,522 (6.52%)** |
| Automated quality checks | Basic | **10 / 10 PASSED (`src/validate_pipeline.py`)** |

## The Pipeline at a Glance

<p align="center">
  <img src="docs/images/project_outline.gif" alt="7-step end-to-end project pipeline" width="100%">
</p>

## Interactive Dashboard (`streamlit_app.py`)

Explore the live app at **[sa-banking-sentiment-analysis.streamlit.app](https://sa-banking-sentiment-analysis.streamlit.app)**, featuring six plain-English tabs: **1. Executive Overview**, **2. Trends & Goals**, **3. Friction & Releases**, **4. Mismatched Reviews**, **5. Recommendations**, and **6. Review Explorer** (with keyword search, mismatch-direction filter, and CSV export).

<p align="center">
  <img src="docs/images/21-streamlit-executive-overview.png" alt="Streamlit Executive Overview tab" width="100%">
</p>

<p align="center">
  <img src="docs/images/22-streamlit-trends-and-goals.gif" alt="Streamlit Trends and Goals interactive walkthrough" width="100%">
</p>

## Key Findings

### 1. Bank E Sets the Bar; Banks C and D Are Statistically Tied

| Bank | Average Rating | Review Tone | 1-Star Share | Low-Rating Share (`<= 2`) | Mismatched Reviews | Overlap Rating (`2024-06+`) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| **Bank E** | **4.62 / 5** | **0.453** | **5.35%** | **6.47%** | **3.71%** (741) | **4.63** (`n = 18,574`) |
| **Bank A** | **4.33 / 5** | 0.404 | 10.96% | 13.64% | 4.82% (964) | **4.33** (`n = 15,576`) |
| **Bank B** | 3.84 / 5 | 0.280 | 21.84% | 26.27% | 8.04% (1,608) | 3.84 (`n = 20,000`) |
| **Bank C** | 3.79 / 5 | 0.286 | 22.35% | 26.86% | 8.07% (1,615) | 4.05 (`n = 10,746`) |
| **Bank D** | 3.77 / 5 | 0.284 | 23.02% | 27.43% | 7.97% (1,594) | 3.65 (`n = 5,095`) |

![Why Sample Size Matters: 2,500 vs 100,000 Reviews](docs/images/19-100k-slope-2500-vs-100k.png)

*Nine of ten bank pairs differ significantly after Holm-Bonferroni correction. Only **Bank C vs Bank D** (`p = 0.9260`) shows no statistically significant difference across the full 100,000 reviews. See [docs/METHODOLOGY.md](docs/METHODOLOGY.md).*

### 2. Ratings Are Sharply Polarised

![Diverging Star Rating Polarisation](docs/images/17-100k-diverging-ratings.png)

Nearly **1 in 4 reviews** for Banks B, C, and D is a **1-star rating** (`21.8%` to `23.0%`), compared with **`5.4%` for Bank E**.

### 3. Stability and Security Issues Often Appear Together

![Overlapping Complaints in 1- and 2-Star Reviews](docs/images/20-100k-complaint-cooccurrence.png)

Multi-label analysis of 1- and 2-star reviews finds **`1,316` compound complaints** mentioning both **Stability & Updates** and **Cards & Security** in the same review (for example, updating the app and then failing to sign in or receive security codes).

### 4. Star Ratings Do Not Always Match Written Feedback

![Star Rating vs Written Review Tone Matrix](docs/images/18-100k-rating-vs-tone-matrix.png)

Across `6,522` flagged mismatched reviews (`6.52%`):
- **`2,280` (`35.0%`)** give **4 or 5 stars** with **negative wording** (hidden complaints, such as `5 stars, Bank A`: *"Bad service I used 120min but I didn't get help"*).
- **`4,242` (`65.0%`)** give **1 or 2 stars** with **positive wording** (likely accidental ratings or sarcasm, such as `1 star, Bank B`: *"[bank] is the best bank. I have been so happy with there service..."*).
- **Most upvoted complaint (`4,358` helpful votes):** `1 star, Bank B v3.8.0`: *"\"bug fixes and performance improvements\" Care to elaborate?"*

## Visualisation Gallery (100,000 Reviews)

![100k Cohort Benchmarks](docs/images/14-100k-cohort-benchmarks.png)
![Fair 5-Bank Overlap Trends](docs/images/15-100k-overlap-trends.png)
![Operational Friction and Flagged App Versions](docs/images/16-100k-friction-and-releases.png)

## Recommended Action Plan

| Priority | Evidence | Business Risk | Recommended Action | Suggested Goal |
| :---: | --- | --- | --- | --- |
| **High** | App updates trigger complaint spikes (`v3.39.2`: `68.6%`, `v3.1.5`: `68.3%`, `v3.1.7`: `67.3%` low ratings). | Broken releases drive waves of 1-star reviews and support pressure. | Roll out updates gradually (`5% -> 25% -> 100%`), test before release, and maintain a fast rollback plan. | App stays open `>= 99.5%`; rollback `< 30 min`; low ratings `<= 10%` |
| **High** | Cards & Security complaints peak in Bank C (`974` negative) and Bank D (`592`). | Sign-in and card failures block everyday banking tasks. | Improve security code delivery, error messages, and self-service card controls. | Payment success `>= 99.8%`; sign-in failures `< 1%` |
| **Medium** | `6,522` reviews show a gap between star rating and written wording (`2,280` hidden inside high ratings). | Relying on star averages alone hides real customer problems. | Triage flagged feedback weekly and complete the 200-review manual tone check sample. | Review `100%` weekly within `5` business days; rate `<= 5%` |
| **Ongoing** | Bank E maintains `4.62 / 5` with `5.4%` 1-star ratings and `40` notification complaints. | Reliable, low-friction apps earn long-term user trust. | Target Bank A parity (`4.33`) first, then Bank E (`4.62`). | Average rating `>= 4.50` |

## Reports & Deliverables

| Document | Audience | Contents |
| --- | --- | --- |
| [reports/written_findings_report.pdf](reports/written_findings_report.pdf) | Product, Operations & Risk | Written findings report covering background, methodology, detailed results, recommendations, and limitations. |
| [reports/stakeholder-slide-deck.md](reports/stakeholder-slide-deck.md) ([`.pptx`](reports/stakeholder_presentation.pptx)) | Senior Management | Slide-by-slide preview and downloadable 14-slide executive deck translating the analysis into priorities and launch guardrails. |
| [reports/business_problem_brief.pdf](reports/business_problem_brief.pdf) | Project Sponsors | Business problem brief framing the 100,000-review scope, key questions, and deliverables. |

## SQL Analytics

See the **[Advanced SQL Guide (`sql/README.md`)](sql/README.md)** for full documentation, execution order, and the business question behind each query. All scripts live in [`sql/`](sql/):
- [`sql/01_create_tables.sql`](sql/01_create_tables.sql): normalised 4-table schema (`bank_metadata`, `bank_reviews`, `sentiment_analysis`, `friction_categories`).
- [`sql/02_seed_bank_metadata.sql`](sql/02_seed_bank_metadata.sql): cohort metadata seed script.
- [`sql/03_analytical_queries.sql`](sql/03_analytical_queries.sql) & [`sql/04_sentiment_friction_rollups.sql`](sql/04_sentiment_friction_rollups.sql): baseline KPI and friction rollups.
- [`sql/05_advanced_100k_analytics.sql`](sql/05_advanced_100k_analytics.sql): CTEs, window functions (`RANK`, `LAG`, rolling 3-month `AVG`, `SUM OVER`), release-regression detection, and data-quality reconciliation.

*Note: MySQL query result screenshots are not included in this repository yet; all SQL scripts are provided directly for reproducible execution.*

## Technical Details & Reproduction

<details>
<summary><strong>Click to expand setup and reproduction steps</strong></summary>

- **Full methodology & pairwise post-hoc tests:** [docs/METHODOLOGY.md](docs/METHODOLOGY.md)
- **Data dictionary & schema:** [docs/DATA_DICTIONARY.md](docs/DATA_DICTIONARY.md)
- **Automated quality checks:** `python src/validate_pipeline.py` (`10 / 10 PASSED`)
- **Archived 2,500-review charts:** `docs/images/archive_2500/`

```bash
git clone https://github.com/ImTshepi98/sa-banking-sentiment.git
cd sa-banking-sentiment

# Run the interactive dashboard
pip install -r requirements.txt
streamlit run streamlit_app.py

# Regenerate pipeline data, charts, and animated GIF
pip install -r requirements-pipeline.txt
python src/validate_pipeline.py
python src/prepare_100k_dashboard_data.py
python src/build_100k_charts.py
python src/build_enhanced_100k_analytics.py
python src/build_pipeline_gif.py
```

</details>

## Limitations & Next Steps

- Public Google Play Store reviews reflect users who chose to post feedback, not market share, revenue, or every active customer.
- Banks A to E are anonymised analytical cohorts and do not represent confirmed brand-level rankings.
- Automated sentiment scoring can misread sarcasm, emojis, and banking jargon. **Manual tone validation is not yet completed**; a 200-review stratified sample is prepared at `data/processed/vader_validation_sample_200.csv` so accuracy can be measured directly by running `python src/evaluate_vader_validation.py` once human labels are filled in.
- Observed associations between app versions and low ratings do not establish root-cause engineering defects without internal crash logs and support tickets.

**Author:** Tshepiso Promise Lewele  |  **GitHub:** `ImTshepi98`
