# South African Mobile Banking Competitive Benchmarking

**What do South African customers want from a mobile banking app, and what makes them unhappy?**
An end-to-end analysis of 2,500 public Google Play reviews across five anonymised banking cohorts, built with Python, MySQL, NLP, statistics and Streamlit.

### 👉 [Open the live dashboard](https://sa-banking-sentiment-analysis.streamlit.app)

---

## The Business Problem

A hypothetical **challenger bank** is preparing to enter the South African market. Before launch, it needs answers to three questions:

1. What do customers value in a mobile banking app?
2. Which product failures cause the most dissatisfaction?
3. What quality standards should the bank set before launch?

This project answers them by analysing **2,500 Google Play reviews** (500 per cohort, Banks A to E), combining star ratings, VADER sentiment, SQL analysis, statistical testing and topic modelling.

---

## Key Results

| Metric | Result |
|---|---:|
| Reviews analysed | **2,500** (5 cohorts × 500) |
| Observation period | September to December 2026 |
| Highest average rating | **Bank A: 4.22 / 5** |
| Lowest average rating | **Bank D: 3.55 / 5** |
| Largest stability complaint cluster | **Bank D: 71 reviews** |
| Highest rating-text mismatch rate | **Bank C: 8.40%** |
| Candidate rating-text mismatches | **164 (6.56%)** |
| Statistical difference across cohorts | **Significant** (p = 0.0002 for both ratings and sentiment) |

### What this means

- **Bank A is the satisfaction benchmark.** It leads on rating (4.22), ahead of Bank E (4.13) and Bank B (4.08).
- **Bank D is the clear outlier.** It has the lowest rating (3.55), the lowest sentiment (VADER ≈ 0.20) and the most stability complaints. Its rating confidence interval (3.39 to 3.71) sits below every other cohort.
- **Access and reliability drive complaints.** Negative reviews repeatedly mention login failures, install and device-compatibility problems, slow loading and post-update regressions.
- **Star ratings don't always match the text.** 164 reviews were flagged as possible disagreements and need manual review before being treated as confirmed dissatisfaction.
- **Raw monthly counts can mislead.** Low-star reviews rose from 41 (September) to 237 (November), but the low-star *share* fell from 47.13% to 20.02%, largely because the sample covers different cohorts in different months.

### Recommended launch guardrails

These are project recommendations, not industry benchmarks.

| Priority | Action | Proposed KPI | Evidence |
|---|---|---|---|
| App stability | Phased releases, regression testing, crash monitoring, rollback | Crash-free sessions ≥ 99.5%; rollback within 30 min | Bank D: 71 Stability & Updates reviews |
| Transactions and card security | Reliable authentication and OTP delivery, self-service card controls | Transaction success ≥ 99.8%; auth failure rate < 1% | Cards & Security complaints (Banks C and E) |
| Feedback monitoring | Review-triage process for rating-text mismatches | Review 100% of candidate mismatches within 5 business days | 164 candidate disagreements |
| Notification management | Granular notification preferences, promo frequency limits | Opt-out rate < 10%; promo spam complaints < 2% | Bank B's negative notification sentiment (-0.62) |

> **Data scope:** Banks A to E are anonymised analytical cohorts, not confirmed representations of specific brands. Public Google Play reviews give directional product-quality signals only. They do not represent market share, revenue share or every active customer.

---

## Interactive Dashboard

**Live app: https://sa-banking-sentiment-analysis.streamlit.app**

| Tab | What you can do |
|---|---|
| Cohort benchmarking | Compare star ratings, sentiment and candidate mismatches across the five cohorts |
| Operational friction | Explore complaint categories through heatmaps and mismatch analysis |
| Monthly trends | Examine review volumes, low-star shares and changes in sample composition |
| Review explorer | Search and filter reviews, then download the selection as CSV |

Run it locally:

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

---

## Detailed Findings

### 1. Customer satisfaction and statistical validation

Kruskal-Wallis permutation tests (5,000 permutations) show that ratings and sentiment differ significantly across cohorts.

| Measure | H-statistic | Permutation p-value |
|---|---:|---:|
| Star ratings | 47.498 | 0.0002 |
| VADER compound sentiment | 48.593 | 0.0002 |

This is an omnibus test: it shows that differences exist somewhere among the cohorts, but not which pairs differ. Pairwise post-hoc tests would be needed for that.

| Cohort | Reviews | Avg. rating (95% bootstrap CI) | Avg. VADER (95% bootstrap CI) | Candidate mismatches |
|---|---:|---:|---:|---:|
| **Bank A** | 500 | 4.22 (4.09 to 4.34) | 0.37 (0.34 to 0.41) | 26 (5.20%) |
| **Bank E** | 500 | 4.13 (4.00 to 4.26) | 0.36 (0.32 to 0.39) | 36 (7.20%) |
| **Bank B** | 500 | 4.08 (3.95 to 4.22) | 0.32 (0.28 to 0.35) | 25 (5.00%) |
| **Bank C** | 500 | 4.01 (3.87 to 4.15) | 0.34 (0.30 to 0.37) | 42 (8.40%) |
| **Bank D** | 500 | 3.55 (3.39 to 3.71) | 0.20 (0.16 to 0.24) | 35 (7.00%) |

### 2. Operational friction

Complaints were grouped into four categories: **Stability & Updates**, **Cards & Security**, **UX & Complexity** and **Notifications & Marketing**.

| Cohort | Key observation |
|---|---|
| Bank A | Highest average rating (4.22), the satisfaction benchmark |
| Bank B | Lowest mismatch rate (5.00%), 31 Stability & Updates reviews, strongly negative notification sentiment (-0.6213) |
| Bank C | Highest mismatch rate (8.40%), 29 Cards & Security reviews |
| Bank D | Lowest rating (3.55), lowest VADER (≈ 0.20), 71 Stability & Updates reviews |
| Bank E | Second-highest rating (4.13), 22 Stability & Updates and 22 Cards & Security reviews |

### 3. Rating-text disagreement

Star ratings were paired with VADER sentiment to flag reviews where the two disagree.

| Cohort | Candidate mismatches | Rate |
|---|---:|---:|
| Bank A | 26 | 5.20% |
| Bank B | 25 | 5.00% |
| Bank C | 42 | 8.40% |
| Bank D | 35 | 7.00% |
| Bank E | 36 | 7.20% |
| **Total** | **164** | **6.56%** |

These are algorithmic candidates, not confirmed hidden dissatisfaction. Sarcasm, mixed opinions, emojis and banking terminology can all cause errors in lexicon-based sentiment analysis.

### 4. Monthly trends and sample composition

| Month | Total reviews | Low-star (≤ 2) | Low-star share | Avg. stars |
|---|---:|---:|---:|---:|
| September 2026 | 87 | 41 | 47.13% | 3.16 |
| October 2026 | 219 | 64 | 29.22% | 3.71 |
| November 2026 | 1,184 | 237 | 20.02% | 4.07 |
| December 2026 | 1,010 | 212 | 20.99% | 4.05 |

September and October were dominated by Bank D (September: Bank D only; October: Bank D 211, Bank C 8), while all five cohorts appear in November and December. The dataset holds a fixed number of the most recent reviews per bank, so calendar coverage is uneven.

**Implication:** track low-star *share* alongside raw complaint counts, and account for cohort mix when comparing months.

### 5. Topic modelling (TF-IDF + NMF)

Applied to **508 low-star reviews** (≤ 2 stars, text longer than 10 characters), five topics emerged:

| Topic | Reviews | Theme | Key terms |
|---|---:|---|---|
| 1 | 106 | Device compatibility and download failures | `download`, `phone`, `compatible`, `cannot`, `slow` |
| 2 | 201 | Core app and login failures | `work`, `working`, `login`, `money`, `install` |
| 3 | 46 | App opening and loading delays | `open`, `account`, `takes`, `long`, `forever` |
| 4 | 113 | Login, access and forced branch visits | `log`, `cannot`, `branch`, `account`, `access` |
| 5 | 42 | Post-update regressions | `update`, `issues`, `updating`, `opening` |

Topic labels are analyst interpretations of high-weight terms, not manually verified categories.

### Visualisation gallery

**Customer sentiment by cohort**
![Bank Sentiment Comparison](docs/images/10-bank-sentiment-comparison.png)

**Operational friction heatmap**
![Bank Friction Heatmap](docs/images/11-bank-friction-heatmap.png)

**Monthly sentiment trend**
![Monthly Sentiment Trend](docs/images/12-monthly-sentiment-trend_2.png)

**Statistical benchmarks and confidence intervals**
![Statistical Benchmarks and Monthly Volume](docs/images/13-statistical-benchmarks-ci.png)

---

## How It Was Built

### Technology stack

| Category | Tools |
|---|---|
| Language | Python 3.10+ |
| Data collection | `google-play-scraper` |
| Cleaning and manipulation | Pandas, NumPy |
| Database | MySQL, SQLAlchemy, PyMySQL |
| Sentiment | VADER (`vaderSentiment`) |
| Statistics | Kruskal-Wallis permutation tests, bootstrap and Wilson confidence intervals |
| NLP | TF-IDF, Non-negative Matrix Factorisation (NMF) |
| Visualisation | Matplotlib, Plotly |
| Dashboard | Streamlit |
| Reporting | PDF, HTML, PowerPoint, Power BI-ready CSV |
| Environment | Jupyter Notebook, Git and GitHub |

### Analytical workflow

| Stage | File | Description |
|---|---|---|
| 1. Data collection | `01_data_collection.ipynb` | Collects 2,500 public reviews, applies request delays, hashes reviewer identifiers |
| 2. Cleaning and EDA | `02_cleaning_and_eda.ipynb` | Removes duplicates, standardises text and timestamps, examines rating distributions |
| 3. Database engineering | `03_load_mysql.ipynb` | Loads cleaned data into a four-table MySQL schema |
| 4. Sentiment and friction | `04_sentiment_and_friction.ipynb` | Scores VADER sentiment, flags mismatches, classifies complaints |
| 5. Visualisation | `05_visualizations.ipynb` | Runs SQL rollups and builds charts |
| 6. Statistics and topics | `statistical_and_topic_analysis.py` | Confidence intervals, permutation tests, sample composition, NMF topics |
| 7. Dashboard | `streamlit_app.py` | Interactive cohort, friction, trend and review views |

### MySQL schema

| Table | Responsibility |
|---|---|
| `bank_metadata` | Anonymised cohort identifiers and metadata |
| `bank_reviews` | Cleaned review text, star ratings, timestamps |
| `sentiment_analysis` | VADER compound scores and candidate disagreement flags |
| `friction_categories` | Operational complaint classifications linked to reviews |

Automated validation confirmed zero orphan records.

### Stakeholder deliverables

| Deliverable | Description |
|---|---|
| Streamlit dashboard | Four-tab app for exploring reviews, cohorts, friction and trends |
| Business problem brief | One-page brief defining the challenger-bank problem and data strategy |
| Findings report | PDF and HTML with findings, statistical tests, charts and recommendations |
| Executive presentation | Seven-slide PowerPoint deck |
| Power BI-ready dataset | Clean CSV export for BI reporting |
| Manual validation dataset | Stratified 200-review sample for evaluating VADER performance |

---

<details>
<summary><strong>Reproduce the project (click to expand)</strong></summary>

### Prerequisites

- Python 3.10 or later
- MySQL Server
- Git
- Jupyter

### Steps

**1. Clone the repository**

```bash
git clone https://github.com/ImTshepi98/sa-banking-sentiment.git
cd sa-banking-sentiment
```

**2. Install dependencies**

```bash
pip install -r requirements-pipeline.txt
```

**3. Configure MySQL credentials**

Copy `.env.example` to `.env` and fill in your details. Never commit `.env` to GitHub.

```env
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=your_username
MYSQL_PASSWORD=your_password
MYSQL_DB=sa_banking_sentiment
```

**4. Create the database schema**

Run `sql/01_create_tables.sql`, then `sql/02_seed_bank_metadata.sql`.

**5. Run the notebooks in order**

`01_data_collection` → `02_cleaning_and_eda` → `03_load_mysql` → `04_sentiment_and_friction` → `05_visualizations`

**6. Run statistical analysis and topic modelling**

```bash
python src/statistical_and_topic_analysis.py
```

**7. Evaluate sentiment classification**

After manually filling the `manual_label` column in the validation dataset:

```bash
python src/evaluate_vader_validation.py
```

This reports precision, recall and F1-score.

**8. Launch the dashboard**

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

**9. Rebuild stakeholder reports**

```bash
python src/build_presentation.py
python src/build_pdfs.py
```

</details>

<details>
<summary><strong>Repository structure (click to expand)</strong></summary>

```text
sa-banking-sentiment/
├── .streamlit/
│   └── config.toml
├── data/
│   ├── raw/
│   │   └── sa_banks_reviews_raw.csv
│   └── processed/
│       ├── sa_banks_reviews_cleaned.csv
│       ├── powerbi_reviews_export.csv
│       └── vader_validation_sample_200.csv
├── docs/
│   └── images/
├── notebooks/
│   ├── 01_data_collection.ipynb
│   ├── 02_cleaning_and_eda.ipynb
│   ├── 03_load_mysql.ipynb
│   ├── 04_sentiment_and_friction.ipynb
│   └── 05_visualizations.ipynb
├── reports/
│   ├── business_problem_brief.pdf
│   ├── findings_report.html
│   ├── findings_report.pdf
│   ├── sa_banking_benchmarking_deck.pptx
│   └── statistical_analysis_summary.json
├── sql/
│   ├── 01_create_tables.sql
│   ├── 02_seed_bank_metadata.sql
│   ├── 03_analytical_queries.sql
│   └── 04_sentiment_friction_rollups.sql
├── src/
│   ├── build_pdfs.py
│   ├── build_presentation.py
│   ├── evaluate_vader_validation.py
│   └── statistical_and_topic_analysis.py
├── .env.example
├── requirements.txt
├── requirements-pipeline.txt
├── streamlit_app.py
└── README.md
```

</details>

---

## Limitations

- **Sampling bias:** Public reviews may over-represent very positive or very negative experiences.
- **Uneven temporal coverage:** A fixed number of recent reviews per cohort gives uneven monthly representation.
- **Anonymised cohorts:** Banks A to E are analytical labels, not brand-level market rankings.
- **VADER limitations:** It can misread sarcasm, banking terminology, emojis and mixed opinions.
- **Candidate mismatches:** The 164 flagged reviews need manual validation.
- **Topic interpretation:** NMF labels are analyst interpretations, not verified categories.
- **Statistical scope:** Omnibus Kruskal-Wallis results don't identify which pairs of cohorts differ.
- **Proposed KPIs:** Launch guardrails are recommendations informed by observed complaints, not validated industry standards.

## Future Improvements

- Complete the manual annotation of the 200-review sample and publish precision, recall and F1.
- Run pairwise post-hoc tests with multiple-testing correction.
- Expand collection periods to improve temporal coverage.
- Add a scheduled ingestion pipeline to monitor feedback over time.
- Compare VADER with a domain-adapted transformer sentiment model.
- Validate topic stability through manual review.
- Add a Power BI companion report.
- Track quality indicators over multiple quarters against the proposed guardrails.

---

**Focus:** Data Analytics · SQL · Python · MySQL · NLP · Statistical Analysis · Business Intelligence · Data Visualisation

**Author:** Tshepiso Promise Lewele
