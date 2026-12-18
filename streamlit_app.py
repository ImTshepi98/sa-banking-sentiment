"""Refined, customer-friendly Streamlit dashboard for South African mobile banking reviews.

Run locally:
    pip install -r requirements_dashboard.txt
    streamlit run streamlit_app.py

Expected inputs:
    data/processed/powerbi_reviews_export.csv
    reports/statistical_analysis_summary.json (optional)
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


PROJECT_ROOT = Path(__file__).resolve().parent
DATA_PATH = PROJECT_ROOT / "data" / "processed" / "powerbi_reviews_export.csv"
SUMMARY_PATH = PROJECT_ROOT / "reports" / "statistical_analysis_summary.json"

# Unified Navy + Teal + Slate palette matching .streamlit/config.toml and UI cards
NAVY = "#0A1F33"
SLATE_NAVY = "#102A43"
SLATE_TEXT = "#1B365D"
MUTED = "#334E68"
BORDER = "#DCE4EC"
BG_SOFT = "#F6F8FB"
WHITE = "#FFFFFF"

TEAL = "#1C7C8C"
TEAL_MID = "#3F97A6"
TEAL_SOFT = "#7FB8C4"
STEEL = "#9FB3C8"
BAR_NEUTRAL = "#D9E2EC"

BANK_COLORS = {
    "Bank A": NAVY,
    "Bank B": TEAL,
    "Bank C": TEAL_MID,
    "Bank D": MUTED,
    "Bank E": STEEL,
}

HEATMAP_SCALE = [
    [0.0, "#F4F7FA"],
    [0.25, "#D9E8EE"],
    [0.55, "#7FB8C4"],
    [0.80, "#1C7C8C"],
    [1.0, "#102A43"],
]

SCORE_SCALE = [
    [0.0, "#BCCCDC"],
    [0.35, "#7FB8C4"],
    [0.70, "#1C7C8C"],
    [1.0, "#102A43"],
]

st.set_page_config(
    page_title="Mobile Banking Customer Experience",
    page_icon="📱",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    f"""
    <style>
      .stApp {{
        background-color: {BG_SOFT};
        color: {SLATE_TEXT};
      }}
      .block-container {{
        padding-top: 2.2rem;
        padding-bottom: 3rem;
        max-width: 1320px;
      }}
      h1, h2, h3 {{
        color: {NAVY};
        letter-spacing: -0.01em;
      }}
      p, li, span {{
        color: {SLATE_TEXT};
      }}
      [data-testid="stSidebar"] {{
        background-color: {WHITE};
        border-right: 1px solid {BORDER};
      }}
      [data-testid="stMetric"] {{
        background: {WHITE};
        border: 1px solid {BORDER};
        border-top: 3px solid {TEAL};
        border-radius: 10px;
        padding: 16px 18px;
        box-shadow: 0 1px 3px rgba(16, 42, 67, 0.04);
      }}
      [data-testid="stMetricLabel"] p {{
        font-size: 0.85rem;
        font-weight: 600;
        color: {MUTED};
        margin-bottom: 4px;
      }}
      [data-testid="stMetricValue"] {{
        font-size: 1.75rem;
        font-weight: 700;
        color: {NAVY};
      }}
      [data-testid="stMetricDelta"] {{
        font-size: 0.84rem;
        color: {MUTED};
      }}
      .intro-card {{
        background: {WHITE};
        border: 1px solid {BORDER};
        border-left: 4px solid {TEAL};
        padding: 16px 20px;
        border-radius: 10px;
        margin: 0.6rem 0 1.2rem 0;
        line-height: 1.55;
        box-shadow: 0 1px 3px rgba(16, 42, 67, 0.03);
      }}
      .intro-card strong {{
        color: {NAVY};
      }}
      .insight-card {{
        background: #F0F6F8;
        border: 1px solid #D3E4EA;
        border-left: 4px solid {NAVY};
        padding: 14px 18px;
        border-radius: 8px;
        margin: 0.8rem 0 0.6rem 0;
        line-height: 1.5;
      }}
      .insight-card strong {{
        color: {NAVY};
      }}
      div[data-testid="stTabs"] [data-baseweb="tab-list"] {{
        gap: 6px;
        border-bottom: 1px solid {BORDER};
        padding-bottom: 4px;
      }}
      div[data-testid="stTabs"] button {{
        font-weight: 600;
        color: {MUTED};
        border-radius: 8px 8px 0 0;
        padding: 10px 16px;
      }}
      div[data-testid="stTabs"] button[aria-selected="true"] {{
        color: {NAVY};
        background-color: {WHITE};
        border: 1px solid {BORDER};
        border-bottom: 2px solid {TEAL};
      }}
      .footer-card {{
        background: {WHITE};
        border: 1px solid {BORDER};
        border-radius: 10px;
        padding: 14px 18px;
        font-size: 0.9rem;
        line-height: 1.55;
        color: {MUTED};
      }}
      .footer-card strong {{
        color: {NAVY};
      }}
      /* Replace Streamlit default red accent on sidebar filters with calm teal */
      span[data-baseweb="tag"] {{
        background-color: #E6F2F5 !important;
        color: {NAVY} !important;
        border: 1px solid #B7D5DD !important;
        border-radius: 6px !important;
      }}
      span[data-baseweb="tag"] svg {{
        fill: {TEAL} !important;
        color: {TEAL} !important;
      }}
      div[data-baseweb="slider"] div[role="slider"] {{
        background-color: {TEAL} !important;
        border-color: {TEAL} !important;
      }}
      div[data-baseweb="checkbox"] input:checked + div {{
        background-color: {TEAL} !important;
        border-color: {TEAL} !important;
      }}
      section[data-testid="stSidebar"] button:hover {{
        border-color: {TEAL} !important;
        color: {TEAL} !important;
      }}
      div[data-baseweb="select"] > div:focus-within {{
        border-color: {TEAL} !important;
        box-shadow: 0 0 0 1px {TEAL} !important;
      }}
    </style>
    """,
    unsafe_allow_html=True,
)


def style_figure(fig: go.Figure, height: int = 390, show_legend: bool = False) -> go.Figure:
    """Apply consistent calm typography, spacing, borders, and gridlines across charts."""
    fig.update_layout(
        height=height,
        paper_bgcolor=WHITE,
        plot_bgcolor=WHITE,
        font=dict(family="Segoe UI, Inter, Arial, sans-serif", size=12, color=SLATE_TEXT),
        title=dict(font=dict(size=15, color=NAVY), x=0.02, xanchor="left", y=0.96),
        margin=dict(t=56, b=46, l=28, r=24),
        showlegend=show_legend,
        hoverlabel=dict(bgcolor=NAVY, font_color=WHITE, font_size=12, bordercolor=NAVY),
    )
    fig.update_xaxes(
        showgrid=False,
        linecolor=BORDER,
        tickfont=dict(size=11.5, color=SLATE_TEXT),
        title_font=dict(size=12, color=MUTED),
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor="#EDF2F7",
        zeroline=True,
        zerolinecolor=BORDER,
        linecolor=BORDER,
        tickfont=dict(size=11.5, color=SLATE_TEXT),
        title_font=dict(size=12, color=MUTED),
    )
    return fig


REQUIRED_COLUMNS = {
    "review_id",
    "bank_label",
    "review_month_ym",
    "score",
    "vader_compound",
    "is_mismatch",
    "friction_category",
    "clean_text",
    "text_sentiment",
}


@st.cache_data
def load_data() -> pd.DataFrame:
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Could not find the review dataset at: {DATA_PATH}")

    data = pd.read_csv(DATA_PATH)
    missing = REQUIRED_COLUMNS.difference(data.columns)
    if missing:
        raise ValueError(
            "The review dataset is missing required columns: " + ", ".join(sorted(missing))
        )

    data["clean_text"] = data["clean_text"].fillna("").astype(str)
    data["review_month_ym"] = data["review_month_ym"].astype(str)
    data["score"] = pd.to_numeric(data["score"], errors="coerce")
    data["vader_compound"] = pd.to_numeric(data["vader_compound"], errors="coerce")

    if data["is_mismatch"].dtype != bool:
        data["is_mismatch"] = (
            data["is_mismatch"]
            .astype(str)
            .str.strip()
            .str.lower()
            .isin({"true", "1", "yes", "y"})
        )

    return data.dropna(subset=["score", "vader_compound"])


@st.cache_data
def load_summary() -> dict:
    if SUMMARY_PATH.exists():
        try:
            return json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError):
            return {}
    return {}


try:
    df = load_data()
except (FileNotFoundError, ValueError) as exc:
    st.error("The dashboard could not load its review data.")
    st.info(str(exc))
    st.stop()

summary = load_summary()


# ---------------------------------------------------------------------
# Sidebar filters
# ---------------------------------------------------------------------
st.sidebar.markdown(f"<h2 style='color:{NAVY}; margin-bottom:0.2rem;'>Explore the reviews</h2>", unsafe_allow_html=True)
st.sidebar.caption(
    "Filter by bank, month, feedback topic, or rating to inspect specific patterns."
)
st.sidebar.divider()

all_banks = sorted(df["bank_label"].dropna().unique().tolist())
all_months = sorted(df["review_month_ym"].dropna().unique().tolist())
all_categories = sorted(df["friction_category"].dropna().unique().tolist())

selected_banks = st.sidebar.multiselect(
    "Banks to compare",
    options=all_banks,
    default=all_banks,
    help="Choose one or more anonymised banking groups.",
)

selected_months = st.sidebar.multiselect(
    "Review period",
    options=all_months,
    default=all_months,
    help="Choose the months you want to include.",
)

selected_categories = st.sidebar.multiselect(
    "Feedback topics",
    options=all_categories,
    default=all_categories,
    help="Topics are grouped into areas such as stability, security, and usability.",
)

rating_range = st.sidebar.slider(
    "Customer star rating",
    min_value=1,
    max_value=5,
    value=(1, 5),
    help="Show reviews within the selected star-rating range.",
)

show_disagreements_only = st.sidebar.toggle(
    "Show rating/review disagreements only",
    value=False,
    help=(
        "Highlights reviews where automated text sentiment differs from the "
        "star rating. These are candidates for manual review."
    ),
)

filtered = df[
    df["bank_label"].isin(selected_banks)
    & df["review_month_ym"].isin(selected_months)
    & df["friction_category"].isin(selected_categories)
    & df["score"].between(rating_range[0], rating_range[1])
].copy()

if show_disagreements_only:
    filtered = filtered[filtered["is_mismatch"]]

st.sidebar.divider()
if st.sidebar.button("Reset all filters", use_container_width=True):
    st.rerun()


# ---------------------------------------------------------------------
# Header and KPI strip
# ---------------------------------------------------------------------
st.title("South African Mobile Banking: Customer Experience Benchmark")
st.caption(
    "Comparing public Google Play Store feedback across five anonymised banking groups "
    "to highlight strengths, friction points, and launch priorities."
)

st.markdown(
    """
    <div class="intro-card">
      <strong>About this dashboard</strong><br>
      Explore 2,500 public Google Play Store reviews collected between September and December 2026
      across anonymised cohorts (Banks A to E). Star ratings are paired with written review sentiment
      to surface recurring issues and potential disagreements that headline averages can hide.
    </div>
    """,
    unsafe_allow_html=True,
)

if filtered.empty:
    st.warning("No reviews match these filters. Select more banks, months, or feedback topics.")
    st.stop()

review_count = len(filtered)
average_rating = filtered["score"].mean()
disagreement_count = int(filtered["is_mismatch"].sum())
disagreement_rate = 100 * disagreement_count / review_count
low_rating_count = int((filtered["score"] <= 2).sum())
low_rating_rate = 100 * low_rating_count / review_count

st.subheader("At a glance")
k1, k2, k3, k4 = st.columns(4)
k1.metric("Reviews in view", f"{review_count:,}")
k2.metric("Average star rating", f"{average_rating:.2f} / 5")
k3.metric("Rating/review differences", f"{disagreement_count:,}", f"{disagreement_rate:.1f}% of shown", delta_color="off")
k4.metric("1- or 2-star reviews", f"{low_rating_count:,}", f"{low_rating_rate:.1f}% of shown", delta_color="off")

with st.expander("How to read these figures"):
    st.markdown(
        """
        - **Reviews in view:** Total reviews included after your current sidebar filters.
        - **Average star rating:** Mean Google Play Store rating out of 5 stars.
        - **Rating/review differences:** Reviews where automated text sentiment appears to disagree with the star rating. Treat these as candidates for manual review, not confirmed hidden dissatisfaction.
        - **1- or 2-star reviews:** Count and share of low-rated reviews inside the current selection.
        """
    )

st.markdown("<div style='height:0.6rem;'></div>", unsafe_allow_html=True)


# ---------------------------------------------------------------------
# Tabs
# ---------------------------------------------------------------------
tab_overview, tab_topics, tab_trends, tab_reviews = st.tabs(
    [
        "Bank comparison",
        "Customer feedback",
        "Changes over time",
        "Read customer reviews",
    ]
)


# ---------------------------------------------------------------------
# Tab 1: Bank comparison
# ---------------------------------------------------------------------
with tab_overview:
    st.subheader("How do the banks compare?")
    st.caption(
        "Average star ratings alongside the overall tone of written reviews for the selected cohorts."
    )

    cohort = (
        filtered.groupby("bank_label", as_index=False)
        .agg(
            review_count=("review_id", "count"),
            average_rating=("score", "mean"),
            average_text_sentiment=("vader_compound", "mean"),
            disagreement_count=("is_mismatch", "sum"),
        )
        .sort_values("average_rating", ascending=False)
    )
    cohort["disagreement_rate"] = 100 * cohort["disagreement_count"] / cohort["review_count"]

    left, right = st.columns(2, gap="medium")

    with left:
        rating_chart = px.bar(
            cohort,
            x="bank_label",
            y="average_rating",
            text=cohort["average_rating"].map(lambda v: f"{v:.2f}"),
            color="average_rating",
            color_continuous_scale=SCORE_SCALE,
            range_color=[3.4, 4.3],
            labels={"bank_label": "", "average_rating": "Average rating (out of 5)"},
            title="Average customer rating",
        )
        rating_chart.update_layout(coloraxis_showscale=False, yaxis_range=[0, 5.2])
        rating_chart.update_traces(textposition="outside", marker_line_width=0, textfont=dict(size=12, color=NAVY))
        st.plotly_chart(style_figure(rating_chart, height=390), use_container_width=True)
        st.caption("Higher values reflect better average star ratings within the selected reviews.")

    with right:
        vmax = max(0.5, float(cohort["average_text_sentiment"].max()) * 1.25)
        vmin = min(0.0, float(cohort["average_text_sentiment"].min()) * 1.25)
        sentiment_chart = px.bar(
            cohort,
            x="bank_label",
            y="average_text_sentiment",
            text=cohort["average_text_sentiment"].map(lambda v: f"{v:.3f}"),
            color="average_text_sentiment",
            color_continuous_scale=SCORE_SCALE,
            range_color=[0.12, 0.42],
            labels={"bank_label": "", "average_text_sentiment": "Mean VADER compound"},
            title="Overall tone of written reviews",
        )
        sentiment_chart.update_layout(coloraxis_showscale=False, yaxis_range=[vmin, vmax])
        sentiment_chart.update_traces(textposition="outside", marker_line_width=0, textfont=dict(size=12, color=NAVY))
        st.plotly_chart(style_figure(sentiment_chart, height=390), use_container_width=True)
        st.caption("Automated VADER polarity (-1 negative to +1 positive). This summarizes wording tone, not overall satisfaction.")

    if summary:
        score_test = summary.get("kruskal_wallis_score", {})
        sentiment_test = summary.get("kruskal_wallis_vader", {})
        with st.expander("Statistical comparison (full dataset, n = 2,500)"):
            st.write(
                "Kruskal-Wallis non-parametric tests check whether distributions differ significantly "
                "across the five banking groups in the full 2,500-review dataset."
            )
            st.write(
                f"**Star ratings:** H = {score_test.get('H', 'N/A')}, p = {score_test.get('perm_p_value', 'N/A')}  |  "
                f"**Written-review sentiment:** H = {sentiment_test.get('H', 'N/A')}, p = {sentiment_test.get('perm_p_value', 'N/A')}"
            )

    st.markdown("#### Summary comparison table")
    display_cohort = cohort.rename(
        columns={
            "bank_label": "Bank",
            "review_count": "Reviews",
            "average_rating": "Average rating",
            "average_text_sentiment": "Written-review sentiment",
            "disagreement_count": "Potential differences",
            "disagreement_rate": "Difference rate",
        }
    )
    st.dataframe(
        display_cohort.style.format(
            {
                "Average rating": "{:.2f} / 5",
                "Written-review sentiment": "{:.3f}",
                "Difference rate": "{:.1f}%",
            }
        ),
        use_container_width=True,
        hide_index=True,
    )


# ---------------------------------------------------------------------
# Tab 2: Customer feedback and mismatches
# ---------------------------------------------------------------------
with tab_topics:
    st.subheader("What are customers talking about?")
    st.caption(
        "Review counts by operational topic alongside candidate disagreements between star ratings and written text."
    )

    classified = filtered[filtered["friction_category"].ne("Unclassified")]
    left, right = st.columns([1.22, 1.0], gap="medium")

    with left:
        if not classified.empty:
            heatmap_data = pd.crosstab(classified["bank_label"], classified["friction_category"])
            heatmap = px.imshow(
                heatmap_data,
                text_auto=True,
                aspect="auto",
                color_continuous_scale=HEATMAP_SCALE,
                labels={"x": "", "y": "", "color": "Reviews"},
                title="Where customers report problems",
            )
            heatmap.update_traces(textfont=dict(size=12))
            heatmap.update_layout(coloraxis_colorbar=dict(title="Reviews", thickness=14, len=0.82))
            st.plotly_chart(style_figure(heatmap, height=410), use_container_width=True)
            st.caption("Darker cells indicate more reviews tagged to that topic. Unclassified reviews are excluded here.")
        else:
            st.info("No classified feedback topics match the current filters.")

    with right:
        disagreement = (
            filtered.groupby("bank_label", as_index=False)
            .agg(total_reviews=("review_id", "count"), differences=("is_mismatch", "sum"))
        )
        disagreement["difference_rate"] = 100 * disagreement["differences"] / disagreement["total_reviews"]
        disagreement = disagreement.sort_values("difference_rate", ascending=False)
        dmax = max(5.0, float(disagreement["difference_rate"].max()) * 1.25)

        mismatch_chart = px.bar(
            disagreement,
            x="bank_label",
            y="difference_rate",
            text=disagreement.apply(lambda r: f"{r['difference_rate']:.1f}% ({int(r['differences'])})", axis=1),
            color="bank_label",
            color_discrete_map=BANK_COLORS,
            labels={"bank_label": "", "difference_rate": "Share of reviews (%)"},
            title="When the stars and words differ",
        )
        mismatch_chart.update_layout(yaxis_range=[0, dmax])
        mismatch_chart.update_traces(textposition="outside", marker_line_width=0, textfont=dict(size=11.5, color=NAVY))
        st.plotly_chart(style_figure(mismatch_chart, height=410), use_container_width=True)
        st.caption("Higher rates highlight cohorts that warrant closer manual reading of written comments.")

    st.markdown(
        """
        <div class="insight-card">
          <strong>Why this matters</strong><br>
          Average ratings flatten specific failure modes. Pairing written feedback with star ratings helps
          product teams spot recurring operational complaints and candidate mismatches early.
        </div>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------
# Tab 3: Monthly trends and sample composition
# ---------------------------------------------------------------------
with tab_trends:
    st.subheader("How does customer feedback change over time?")
    st.caption(
        "Compare total monthly review volume, low-star counts, low-star share, and cohort composition together."
    )

    monthly = (
        filtered.groupby("review_month_ym", as_index=False)
        .agg(
            total_reviews=("review_id", "count"),
            low_ratings=("score", lambda vals: int((vals <= 2).sum())),
            average_rating=("score", "mean"),
        )
        .sort_values("review_month_ym")
    )
    monthly["low_rating_share"] = 100 * monthly["low_ratings"] / monthly["total_reviews"]

    left, right = st.columns(2, gap="medium")

    with left:
        trend = go.Figure()
        trend.add_bar(
            x=monthly["review_month_ym"],
            y=monthly["total_reviews"],
            name="All reviews",
            marker_color=BAR_NEUTRAL,
        )
        trend.add_bar(
            x=monthly["review_month_ym"],
            y=monthly["low_ratings"],
            name="1- or 2-star reviews",
            marker_color=TEAL,
        )
        trend.add_scatter(
            x=monthly["review_month_ym"],
            y=monthly["low_rating_share"],
            name="Low-rating share (%)",
            yaxis="y2",
            mode="lines+markers+text",
            text=monthly["low_rating_share"].map(lambda v: f"{v:.1f}%"),
            textposition="top center",
            textfont=dict(size=11.5, color=NAVY),
            line=dict(color=NAVY, width=2.4),
            marker=dict(size=7, color=NAVY),
        )
        smax = max(30.0, float(monthly["low_rating_share"].max()) * 1.32)
        trend.update_layout(
            title="Review activity and low ratings by month",
            barmode="group",
            xaxis=dict(type="category", title=""),
            yaxis=dict(title="Number of reviews"),
            yaxis2=dict(
                title="Low-rating share (%)",
                overlaying="y",
                side="right",
                range=[0, smax],
                showgrid=False,
                tickfont=dict(size=11.5, color=NAVY),
                title_font=dict(size=12, color=NAVY),
            ),
            legend=dict(orientation="h", yanchor="top", y=-0.16, xanchor="center", x=0.5),
        )
        st.plotly_chart(style_figure(trend, height=420, show_legend=True), use_container_width=True)
        st.caption("Bars show review counts; the line tracks the share of reviews rated 1 or 2 stars.")

    with right:
        monthly_mix = (
            filtered.groupby(["review_month_ym", "bank_label"], as_index=False)
            .size()
            .rename(columns={"size": "reviews"})
        )
        mix_chart = px.bar(
            monthly_mix,
            x="review_month_ym",
            y="reviews",
            color="bank_label",
            barmode="stack",
            color_discrete_map=BANK_COLORS,
            labels={"review_month_ym": "", "reviews": "Number of reviews", "bank_label": "Bank"},
            title="Cohort mix inside each month",
        )
        mix_chart.update_layout(
            xaxis_type="category",
            legend=dict(orientation="h", yanchor="top", y=-0.16, xanchor="center", x=0.5, title_text=""),
        )
        st.plotly_chart(style_figure(mix_chart, height=420, show_legend=True), use_container_width=True)
        st.caption("Shows whether all five banking groups are represented evenly in each month.")

    st.markdown(
        """
        <div class="insight-card">
          <strong>Important context on sample composition</strong><br>
          A jump in raw low-rated reviews does not automatically mean an app got worse.
          Here, total review volume grows sharply once all five banks enter November and December,
          while the earlier months are dominated by Bank D. Always read raw counts alongside the percentage share.
        </div>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------
# Tab 4: Review explorer
# ---------------------------------------------------------------------
with tab_reviews:
    st.subheader("Read what customers actually said")
    st.caption(
        "Search review wording for terms such as login, payment, card, crash, or notification, and download the filtered subset."
    )

    search_text = st.text_input(
        "Search within review comments",
        placeholder="For example: login, payment, OTP, card, or app crash",
        help="Searches written review text (case-insensitive).",
    )

    review_results = filtered.copy()
    if search_text.strip():
        review_results = review_results[
            review_results["clean_text"].str.contains(
                search_text.strip(),
                case=False,
                na=False,
                regex=False,
            )
        ]

    st.write(f"**{len(review_results):,} reviews** match your current filters and search.")

    columns_to_show = [
        "review_month_ym",
        "bank_label",
        "score",
        "text_sentiment",
        "is_mismatch",
        "friction_category",
        "clean_text",
    ]

    readable_reviews = review_results[columns_to_show].rename(
        columns={
            "review_month_ym": "Month",
            "bank_label": "Bank",
            "score": "Star rating",
            "text_sentiment": "Tone of comment",
            "is_mismatch": "Needs manual check",
            "friction_category": "Feedback topic",
            "clean_text": "Customer comment",
        }
    )

    st.dataframe(
        readable_reviews,
        use_container_width=True,
        hide_index=True,
        height=460,
        column_config={
            "Star rating": st.column_config.NumberColumn("Star rating", format="%d ⭐"),
            "Needs manual check": st.column_config.CheckboxColumn("Needs manual check"),
            "Customer comment": st.column_config.TextColumn("Customer comment", width="large"),
        },
    )

    csv_data = review_results[columns_to_show].to_csv(index=False).encode("utf-8")
    st.download_button(
        "Download filtered reviews (CSV)",
        data=csv_data,
        file_name="filtered_mobile_banking_reviews.csv",
        mime="text/csv",
    )


# ---------------------------------------------------------------------
# Footer
# ---------------------------------------------------------------------
st.markdown("<div style='height:1.2rem;'></div>", unsafe_allow_html=True)
st.markdown(
    """
    <div class="footer-card">
      <strong>About the data</strong><br>
      This analysis uses 2,500 public Google Play Store reviews collected between September and December 2026.
      Banks A to E are anonymised cohorts and are not linked to named banking brands.
      Reviews reflect directional user signals rather than market share, revenue share, or every customer's experience.
      Automated sentiment scores and topic tags may miss context, sarcasm, or banking-specific wording.
    </div>
    """,
    unsafe_allow_html=True,
)
