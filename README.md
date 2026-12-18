# South African Mobile Banking Competitive Benchmarking

An end-to-end data analytics project investigating customer experience, product quality and operational friction across five anonymised South African mobile banking cohorts. Built using **Python, MySQL, SQL, Natural Language Processing (NLP), statistical analysis and Streamlit** to translate public customer reviews into actionable product and business recommendations.

---

## Interactive Dashboard

Explore the review dataset through an interactive Streamlit dashboard.

**Dashboard features:**
- **Cohort benchmarking:** Compare average star ratings, text sentiment and candidate rating-text disagreements across five banking cohorts.
- **Operational friction analysis:** Explore recurring customer complaints through category-level heatmaps and mismatch analysis.
- **Monthly trends:** Examine review volumes, low-star review shares and changes in sample composition.
- **Review explorer:** Search customer feedback, apply filters and download the selected reviews as CSV.

**Run locally:**

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

> The dashboard is designed for local execution. A public deployment link can be added here once the application is published.

---

## Project Overview

A hypothetical challenger bank preparing to enter the South African market needs to understand what customers value in mobile banking applications, which product failures generate dissatisfaction, and what quality standards should be established before launch.

This project addresses that business problem by analysing **2,500 Google Play Store reviews** across five anonymised banking cohorts (Banks A to E), with 500 reviews collected per cohort.

The analysis combines numerical star ratings with VADER-derived sentiment, SQL-based analytical queries, statistical testing and unsupervised topic modelling. It investigates customer satisfaction, recurring operational problems and potential disagreements between written feedback and numerical ratings.

The final objective is to translate customer feedback into practical recommendations for:
- Mobile application quality and reliability.
- Release management and regression testing.
- Authentication and transaction experiences.
- Customer feedback monitoring and review triage.
- Product prioritisation and launch performance targets.

> **Data scope:** Banks A to E are anonymised analytical cohorts, not confirmed representations of specific banking brands. Public Google Play reviews provide directional product-quality signals. They should not be interpreted as representative market share, revenue share or the experience of every active banking customer.

## Business Questions

1. Which banking cohort has the strongest customer satisfaction indicators to 
2. Are differences in star ratings and written-text sentiment statistically significant across cohorts to 
3. Which operational issues appear most frequently in negative customer feedback to 
4. How often do written reviews disagree with their corresponding star ratings to 
5. How do review volumes, low-star shares and cohort composition vary over time to 
6. What product-quality KPIs and release guardrails should a challenger bank consider before launch to 

---

## Executive Summary

| Metric | Result |
|---|---:|
| Google Play Store reviews | **2,500** |
| Banking cohorts | **5** |
| Reviews per cohort | **500** |
| Observation period | September to December 2026 |
| MySQL relational tables | **4** |
| Candidate rating-text disagreements | **164 (6.56%)** |
| Highest average star rating | **Bank A: 4.22/5** |
| Lowest average star rating | **Bank D: 3.55/5** |
| Highest candidate mismatch rate | **Bank C: 8.40%** |
| Largest stability complaint cluster | **Bank D: 71 reviews** |

### Key Findings

**1. Bank A leads on average customer ratings.**

Bank A achieved the highest average star rating (4.22/5), followed by Bank E (4.13/5) and Bank B (4.08/5).

**2. Bank D presents the clearest stability-related concern.**

Bank D recorded the lowest average rating (3.55/5), the lowest average VADER compound score (0.20), and 71 reviews classified under Stability & Updates.

**3. Bank C has the highest candidate rating-text disagreement rate.**

A total of 42 reviews (8.40%) were flagged as potential disagreements between numerical ratings and VADER-derived sentiment. These cases require manual validation before being treated as confirmed dissatisfaction.

**4. Monthly review volumes reveal a sample-composition effect.**

Low-star review counts increased from 41 in September to 237 in November. However, the low-star share decreased from 47.13% to 20.02%. This is partly explained by the changing composition of the collected sample: September and October were dominated by Bank D, while all five cohorts appeared in November and December.

**5. Negative feedback reveals recurring application-access problems.**

Topic modelling identified recurring themes involving device compatibility, application installation, login failures, loading delays, account access and post-update regressions.

---

## Technology Stack

| Category | Technologies |
|---|---|
| Programming | Python 3.10+ |
| Data Collection | Google Play Scraper (`google-play-scraper`) |
| Data Cleaning and Manipulation | Pandas, NumPy |
| Relational Database | MySQL |
| SQL Integration | SQLAlchemy, PyMySQL |
| Sentiment Analysis | VADER (`vaderSentiment`) |
| Statistical Analysis | Kruskal-Wallis permutation tests, bootstrap confidence intervals, Wilson confidence intervals |
| NLP and Topic Modelling | TF-IDF, Non-negative Matrix Factorisation (NMF) |
| Data Visualisation | Matplotlib, Plotly |
| Interactive Dashboard | Streamlit |
| Reporting | PDF, HTML, PowerPoint |
| Business Intelligence | Power BI-ready CSV export |
| Development Environment | Jupyter Notebook |
| Version Control | Git and GitHub |

---

## End-to-End Analytical Workflow

The project follows a reproducible pipeline consisting of five Jupyter notebooks, four SQL scripts, Python analysis utilities and an interactive dashboard.

| Stage | Implementation | Description |
|---|---|---|
| 1. Data Collection | `01_data_collection.ipynb` | Collects 2,500 public Google Play reviews, applies request delays and hashes reviewer identifiers. |
| 2. Data Cleaning and EDA | `02_cleaning_and_eda.ipynb` | Removes duplicates, standardises review text and timestamps, and examines rating distributions. |
| 3. Database Engineering | `03_load_mysql.ipynb` | Loads cleaned data into a four-table MySQL relational schema using SQLAlchemy. |
| 4. Sentiment and Friction Analysis | `04_sentiment_and_friction.ipynb` | Calculates VADER sentiment scores, identifies candidate rating-text disagreements and classifies operational complaints. |
| 5. Data Visualisation | `05_visualizations.ipynb` | Executes SQL rollups and generates analytical charts for cohort comparisons, friction patterns and monthly trends. |
| 6. Statistical Analysis | `statistical_and_topic_analysis.py` | Calculates confidence intervals, performs permutation tests, investigates monthly sample composition and applies TF-IDF + NMF topic modelling. |
| 7. Interactive Reporting | `streamlit_app.py` | Presents cohort benchmarks, operational friction, monthly trends and searchable customer reviews. |

### MySQL Database Design

The project uses a four-table relational structure to separate banking cohort metadata, customer reviews, sentiment analysis and operational complaint classifications.

| Table | Responsibility |
|---|---|
| `bank_metadata` | Stores anonymised banking cohort identifiers and metadata. |
| `bank_reviews` | Stores cleaned review text, star ratings and timestamps. |
| `sentiment_analysis` | Stores VADER compound scores and candidate disagreement flags. |
| `friction_categories` | Stores operational complaint classifications linked to reviews. |

**Data integrity:** Automated validation confirmed zero orphan records across the relational data.

---

## Key Analytical Findings

### 1. Customer Satisfaction and Statistical Validation

Kruskal-Wallis permutation tests were conducted to investigate whether customer ratings and VADER sentiment distributions differed across the five cohorts.

| Measure | H-statistic | Permutation p-value |
|---|---:|---:|
| Star ratings | 47.498 | 0.0002 |
| VADER compound sentiment | 48.593 | 0.0002 |

Both tests used **5,000 permutations** and indicate statistically significant differences across the five cohorts.

The Kruskal-Wallis test is an omnibus test: it establishes evidence of differences somewhere among the groups, but does not identify which individual pairs differ. Pairwise post-hoc testing would be required for those comparisons.

#### Cohort Benchmarking

| Cohort | Reviews | Average Rating (95% Bootstrap CI) | Average VADER (95% Bootstrap CI) | Candidate Mismatches |
|---|---:|---:|---:|---:|
| **Bank A** | 500 | 4.22 (4.09 to 4.34) | 0.37 (0.34 to 0.41) | 26 (5.20%) |
| **Bank E** | 500 | 4.13 (4.00 to 4.26) | 0.36 (0.32 to 0.39) | 36 (7.20%) |
| **Bank B** | 500 | 4.08 (3.95 to 4.22) | 0.32 (0.28 to 0.35) | 25 (5.00%) |
| **Bank C** | 500 | 4.01 (3.87 to 4.15) | 0.34 (0.30 to 0.37) | 42 (8.40%) |
| **Bank D** | 500 | 3.55 (3.39 to 3.71) | 0.20 (0.16 to 0.24) | 35 (7.00%) |

*Confidence intervals for average ratings and VADER scores are bootstrap intervals. Candidate mismatch rates use Wilson confidence intervals.*

Bank D's average-rating confidence interval (3.39 to 3.71) is below the intervals reported for the other cohorts. This supports its position as the clearest satisfaction outlier in the observed sample.

### 2. Operational Friction and Customer Feedback

Four operational friction categories were used to organise recurring customer complaints:

- Stability & Updates
- Cards & Security
- UX & Complexity
- Notifications & Marketing

#### Cohort-Level Findings

| Cohort | Key Observation |
|---|---|
| **Bank A** | Highest average rating (4.22), making it the satisfaction benchmark in this sample. |
| **Bank B** | Lowest candidate mismatch rate (5.00%), 31 Stability & Updates reviews and strongly negative notification sentiment (-0.6213 VADER compound). |
| **Bank C** | Highest candidate mismatch rate (8.40%) and 29 Cards & Security reviews. |
| **Bank D** | Lowest average rating (3.55), lowest average VADER score (approximately 0.20) and 71 Stability & Updates reviews. |
| **Bank E** | Second-highest average rating (4.13), with 22 Stability & Updates and 22 Cards & Security reviews. |

These findings provide directional evidence of where product teams could investigate reliability, authentication, customer communication and application usability.

### 3. Rating-Text Disagreement Analysis

Star ratings do not always communicate the same picture as the written review.

The project paired numerical ratings with VADER compound sentiment to flag potential disagreements for further investigation.

| Cohort | Candidate Mismatches | Mismatch Rate |
|---|---:|---:|
| Bank A | 26 | 5.20% |
| Bank B | 25 | 5.00% |
| Bank C | 42 | 8.40% |
| Bank D | 35 | 7.00% |
| Bank E | 36 | 7.20% |
| **Total** | **164** | **6.56%** |

Bank C recorded the highest mismatch rate, while Bank B recorded the lowest.

**Important distinction:** These 164 records are algorithmically flagged candidates, not confirmed examples of hidden dissatisfaction. Sarcasm, mixed opinions, emojis, banking terminology and limitations of lexicon-based sentiment analysis can produce incorrect classifications. Manual review is necessary to measure actual classification performance.

### 4. Monthly Trends and Sample Composition

The analysis revealed why raw review counts should not be interpreted without considering total volume and cohort composition.

| Month | Total Reviews | Low-Star Reviews (≤2) | Low-Star Share | Average Stars |
|---|---:|---:|---:|---:|
| September 2026 | 87 | 41 | 47.13% | 3.16 |
| October 2026 | 219 | 64 | 29.22% | 3.71 |
| November 2026 | 1,184 | 237 | 20.02% | 4.07 |
| December 2026 | 1,010 | 212 | 20.99% | 4.05 |

#### Monthly Cohort Composition

| Month | Cohort Composition |
|---|---|
| September | Bank D: 87 |
| October | Bank D: 211, Bank C: 8 |
| November | A: 113, B: 234, C: 323, D: 151, E: 363 |
| December | A: 387, B: 266, C: 169, D: 51, E: 137 |

Although the number of low-star reviews increased in November and December, the proportion of low-star reviews was substantially lower than in September and October.

This is partly explained by the collection methodology: the dataset contains a fixed number of the most recent reviews per bank, resulting in uneven calendar coverage because cohorts have different review volumes and review velocities.

**Business implication:** Product teams should monitor normalised measures such as low-star share alongside raw complaint counts. Monthly comparisons should also account for changes in the underlying cohort composition.

### 5. Unsupervised Topic Modelling: TF-IDF + NMF

To identify recurring complaint themes beyond the predefined friction categories, TF-IDF and Non-negative Matrix Factorisation (NMF) were applied to **508 low-star reviews** with ratings of two stars or below and review text longer than ten characters.

Five topics were extracted.

| Topic | Reviews | Identified Theme | Key Terms |
|---|---:|---|---|
| 1 | 106 | Device Compatibility & Download Failures | `download`, `phone`, `struggling`, `compatible`, `cannot`, `slow` |
| 2 | 201 | Core App & Login Failures | `work`, `working`, `login`, `money`, `install` |
| 3 | 46 | App Opening & Loading Delays | `open`, `account`, `takes`, `long`, `forever` |
| 4 | 113 | Login, Access & Forced Branch Visits | `log`, `cannot`, `branch`, `account`, `access` |
| 5 | 42 | Post-Update Regressions | `update`, `issues`, `updating`, `opening` |

The results suggest that application reliability and account access are recurring sources of customer frustration.

Topic labels are analyst interpretations of the highest-weight terms and should not be treated as manually verified classifications.

---

## Visualisation Gallery

### 1. Customer Sentiment by Banking Cohort

![Bank Sentiment Comparison](docs/images/10-bank-sentiment-comparison.png)

### 2. Operational Friction Heatmap

![Bank Friction Heatmap](docs/images/11-bank-friction-heatmap.png)

### 3. Monthly Customer Sentiment Trends

![Monthly Sentiment Trend](docs/images/12-monthly-sentiment-trend_2.png)

### 4. Statistical Benchmarks and Confidence Intervals

![Statistical Benchmarks and Monthly Volume](docs/images/13-statistical-benchmarks-ci.png)

---

## Business Recommendations: Challenger-Bank Launch Guardrails

The analysis was translated into proposed product-quality targets and operational recommendations for a hypothetical challenger bank.

These are **project recommendations**, not established industry benchmarks or guarantees of customer retention.

| Strategic Priority | Recommended Action | Proposed KPI / Guardrail | Evidence |
|---|---|---|---|
| Application Stability | Phased releases, regression testing, crash monitoring and rollback procedures. | Crash-free sessions ≥99.5%; rollback within 30 minutes. | Bank D: 71 Stability & Updates reviews. |
| Transaction and Card Security | Reliable authentication, OTP delivery and self-service card controls. | Transaction success ≥99.8%; authentication failure rate <1%. | Cards & Security complaint signals from Banks C and E. |
| Customer Feedback Monitoring | Establish a review-triage process for potential rating-text disagreements. | Review 100% of candidate mismatches within five business days. | 164 candidate disagreements. |
| Notification Management | Introduce granular notification preferences and promotional frequency limits. | Notification opt-out rate <10%; promotional spam complaints <2%. | Bank B's negative notification sentiment. |

### Stakeholder Deliverables

| Deliverable | Description |
|---|---|
| **Interactive Streamlit Dashboard** | Four-tab application for exploring customer reviews, cohort performance, operational friction and monthly trends. |
| **Business Problem Brief** | One-page brief defining the challenger-bank business problem and proposed data strategy. |
| **Findings Report** | PDF and HTML reports containing the analytical findings, statistical tests, visualisations and recommendations. |
| **Executive Presentation** | Seven-slide PowerPoint presentation communicating the business problem and key findings. |
| **Power BI-Ready Dataset** | Clean, structured CSV export for additional business intelligence reporting. |
| **Manual Validation Dataset** | Stratified 200-review sample for evaluating VADER classification performance. |

---

## Repository Structure

```text
sa-banking-sentiment/
│
├── .streamlit/
│   └── config.toml
│
├── data/
│   ├── raw/
│   │   └── sa_banks_reviews_raw.csv
│   └── processed/
│       ├── sa_banks_reviews_cleaned.csv
│       ├── powerbi_reviews_export.csv
│       └── vader_validation_sample_200.csv
│
├── docs/
│   └── images/
│       ├── 07-friction-categories-coverage.png
│       ├── 08-sentiment-friction-rollups.png
│       ├── 09-bank-friction-heatmap.png
│       ├── 10-bank-sentiment-comparison.png
│       ├── 11-bank-friction-heatmap.png
│       ├── 12-monthly-sentiment-trend_2.png
│       └── 13-statistical-benchmarks-ci.png
│
├── notebooks/
│   ├── 01_data_collection.ipynb
│   ├── 02_cleaning_and_eda.ipynb
│   ├── 03_load_mysql.ipynb
│   ├── 04_sentiment_and_friction.ipynb
│   └── 05_visualizations.ipynb
│
├── reports/
│   ├── business_problem_brief.pdf
│   ├── findings_report.html
│   ├── findings_report.pdf
│   ├── sa_banking_benchmarking_deck.pptx
│   └── statistical_analysis_summary.json
│
├── sql/
│   ├── 01_create_tables.sql
│   ├── 02_seed_bank_metadata.sql
│   ├── 03_analytical_queries.sql
│   └── 04_sentiment_friction_rollups.sql
│
├── src/
│   ├── build_pdfs.py
│   ├── build_presentation.py
│   ├── evaluate_vader_validation.py
│   └── statistical_and_topic_analysis.py
│
├── .env.example
├── requirements.txt
├── requirements-pipeline.txt
├── streamlit_app.py
└── README.md
```

---

## Reproducing the Project

### Prerequisites

- Python 3.10 or later.
- MySQL Server.
- Git.
- A compatible environment for running Jupyter notebooks.

### 1. Clone the Repository

```bash
git clone https://github.com/ImTshepi98/sa-banking-sentiment.git

cd sa-banking-sentiment
```

### 2. Install Dependencies

```bash
pip install -r requirements-pipeline.txt
```

### 3. Configure MySQL Credentials

Create a local `.env` file using `.env.example` as a template.

```env
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=your_username
MYSQL_PASSWORD=your_password
MYSQL_DB=sa_banking_sentiment
```

Never commit `.env` or database credentials to GitHub.

### 4. Create the Database Schema

Execute:

```text
sql/01_create_tables.sql
sql/02_seed_bank_metadata.sql
```

### 5. Execute the Analytical Pipeline

Run the notebooks sequentially:

```text
01_data_collection.ipynb
02_cleaning_and_eda.ipynb
03_load_mysql.ipynb
04_sentiment_and_friction.ipynb
05_visualizations.ipynb
```

### 6. Run Statistical Analysis and Topic Modelling

```bash
python src/statistical_and_topic_analysis.py
```

### 7. Evaluate Sentiment Classification

After manually labelling the `manual_label` column in the validation dataset:

```bash
python src/evaluate_vader_validation.py
```

The script evaluates classification performance using precision, recall and F1-score.

### 8. Launch the Interactive Dashboard

If you only want to run the Streamlit dashboard without installing the full pipeline dependencies:

```bash
pip install -r requirements.txt

streamlit run streamlit_app.py
```

### 9. Rebuild Stakeholder Reports

```bash
python src/build_presentation.py

python src/build_pdfs.py
```

---

## Limitations and Considerations

- **Sampling bias:** Public Google Play Store reviews may overrepresent customers with particularly positive or negative experiences. They do not represent all active mobile banking customers.
- **Uneven temporal coverage:** Collecting a fixed number of recent reviews per cohort creates uneven monthly representation because banks have different review volumes and review velocities.
- **Anonymised cohorts:** Banks A to E are analytical labels and should not be interpreted as confirmed brand-level market rankings.
- **VADER limitations:** VADER is a general-purpose sentiment lexicon and may misinterpret sarcasm, banking terminology, emojis and mixed opinions.
- **Candidate mismatches:** The 164 flagged disagreements require manual validation before they can be considered confirmed cases.
- **Topic interpretation:** NMF topic labels are analyst interpretations of word patterns, not independently verified complaint categories.
- **Statistical interpretation:** Significant omnibus Kruskal-Wallis results do not establish which individual cohort pairs differ. Additional post-hoc testing would be needed.
- **Proposed KPIs:** The launch guardrails are recommendations informed by the observed complaints, not validated industry standards.

## Future Improvements

- Complete manual annotation of the 200-review validation sample and publish measured precision, recall and F1-score.
- Conduct post-hoc pairwise statistical comparisons with appropriate multiple-testing correction.
- Expand the dataset using additional collection periods to improve temporal coverage.
- Introduce a scheduled ingestion pipeline to monitor changing customer feedback.
- Compare VADER with a domain-adapted transformer-based sentiment model.
- Evaluate topic stability and validate automatically generated topics through manual review.
- Publish the Streamlit dashboard and add a Power BI companion report.
- Track product-quality indicators over multiple quarters to assess whether proposed launch guardrails are being met.

---

**Project Focus:** Data Analytics | SQL | Python | MySQL | NLP | Statistical Analysis | Business Intelligence | Data Visualisation

**Author:** Tshepiso Promise Lewele
