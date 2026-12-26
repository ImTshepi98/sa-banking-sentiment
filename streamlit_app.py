"""Executive Streamlit dashboard for South African Mobile Banking Benchmarking (100,000 reviews).

Design system: Premium financial-services dashboard.
    Midnight navy, cobalt, deep teal and distinct accessible comparison accents.

Run locally:
    pip install -r requirements.txt
    streamlit run streamlit_app.py
"""

from __future__ import annotations

import inspect
import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


# ------------------------------------------------------------------
# Paths
# ------------------------------------------------------------------
PROJECT_ROOT = Path(__file__).resolve().parent
DATA_DIR = PROJECT_ROOT / "data" / "processed"
REPORTS_DIR = PROJECT_ROOT / "reports"

CLEAN_GZ_PATH = DATA_DIR / "sa_banks_reviews_100k_cleaned.csv.gz"
MONTHLY_PATH = DATA_DIR / "dashboard_monthly_100k.csv"
VERSIONS_PATH = DATA_DIR / "dashboard_versions_100k.csv"
STARS_PATH = DATA_DIR / "dashboard_stars_100k.csv"
SENTIMENT_PATH = DATA_DIR / "dashboard_sentiment_100k.csv"
MISMATCH_DIR_PATH = DATA_DIR / "dashboard_mismatch_dir_100k.csv"
FRICTION_SPLIT_PATH = DATA_DIR / "dashboard_friction_split_100k.csv"
SUMMARY_PATH = REPORTS_DIR / "statistical_analysis_100k_summary.json"

# ------------------------------------------------------------------
# Proposed launch targets (single source of truth)
# ------------------------------------------------------------------
TARGET_RATING = 4.50       # avg stars
TARGET_LOW_STAR = 10.0     # max % at 2 stars or below
TARGET_MISMATCH = 5.0      # max % candidate rating-text disagreements

EXPLORER_ROWS_SHOWN = 1_500
EXPLORER_ROWS_EXPORT = 25_000

# ------------------------------------------------------------------
# Premium banking design system
# ------------------------------------------------------------------
NAVY = "#142D4E"
COBALT = "#2463B5"
TEAL = "#087F8C"
VIOLET = "#7653A6"
AMBER = "#A66A12"
SLATE = "#3F5873"
SLATE_LIGHT = "#94A6BA"
BORDER = "#D8E1EB"
CANVAS = "#F4F7FB"
WHITE = "#FFFFFF"
TEXT_SECONDARY = "#1E3552"
GRID = "#E6ECF3"

BANK_PALETTE = {
    "Bank E": NAVY,
    "Bank A": COBALT,
    "Bank B": VIOLET,
    "Bank C": SLATE,
    "Bank D": AMBER,
}
BANK_DASH = {
    "Bank E": "solid",
    "Bank A": "dash",
    "Bank B": "dot",
    "Bank C": "dashdot",
    "Bank D": "longdash",
}
STAR_COLORS = {
    "1 star": "#9E3B33",
    "2 stars": "#C97A40",
    "3 stars": "#B8C7D6",
    "4 stars": "#5291C4",
    "5 stars": NAVY,
}
SENTIMENT_COLORS = {
    "Negative": "#9E3B33",
    "Neutral": "#B8C7D6",
    "Positive": TEAL,
}
MISMATCH_DIR_COLORS = {
    "High stars (4-5), Negative text": NAVY,
    "Low stars (1-2), Positive text": "#8BB9D8",
}
FRICTION_COLORS = {
    "Stability & Updates": NAVY,
    "Cards & Security": COBALT,
    "Notifications & Marketing": AMBER,
    "UX & Complexity": TEAL,
}
HEATMAP_SCALE = [
    [0.0, "#F4F7FB"],
    [0.25, "#D6E6F2"],
    [0.50, "#8BB9D8"],
    [0.75, COBALT],
    [1.0, NAVY],
]

st.set_page_config(
    page_title="SA Mobile Banking Benchmark (100k Reviews)",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    f"""
    <style>
      .stApp {{
        background-color: {CANVAS};
        color: {NAVY};
      }}
      .block-container {{
        padding-top: 1.9rem;
        padding-bottom: 2.8rem;
        max-width: 1300px;
      }}
      h1, h2, h3, h4 {{
        color: {NAVY};
        letter-spacing: -0.015em;
      }}
      p, li {{
        color: {TEXT_SECONDARY};
        font-size: 0.96rem;
        line-height: 1.56;
      }}
      [data-testid="stCaptionContainer"],
      [data-testid="stCaptionContainer"] p {{
        color: {SLATE} !important;
        font-size: 0.88rem !important;
        line-height: 1.48 !important;
      }}
      [data-testid="stWidgetLabel"] p {{
        color: {NAVY} !important;
        font-size: 0.92rem !important;
        font-weight: 600 !important;
      }}
      [data-testid="stRadio"] label,
      [data-testid="stCheckbox"] label,
      [data-testid="stToggle"] label {{
        color: {NAVY} !important;
        font-size: 0.93rem !important;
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
        padding: 15px 17px;
        box-shadow: 0 1px 2px rgba(20, 45, 78, 0.05);
      }}
      [data-testid="stMetricLabel"] p {{
        font-size: 0.83rem;
        font-weight: 700;
        color: {SLATE};
        text-transform: uppercase;
        letter-spacing: 0.04em;
      }}
      [data-testid="stMetricValue"] {{
        font-size: 1.85rem;
        font-weight: 700;
        color: {NAVY};
      }}
      [data-testid="stMetricDelta"] {{
        font-size: 0.86rem;
        color: {SLATE};
      }}
      .purpose-banner {{
        background: {WHITE};
        border: 1px solid {BORDER};
        border-left: 5px solid {NAVY};
        border-radius: 10px;
        padding: 15px 20px;
        margin: 0.45rem 0 1.15rem 0;
        line-height: 1.5;
      }}
      .purpose-banner strong {{ color: {NAVY}; }}
      .takeaway-card {{
        background: {WHITE};
        border: 1px solid {BORDER};
        border-top: 3px solid {NAVY};
        border-radius: 10px;
        padding: 14px 17px;
        margin-bottom: 11px;
      }}
      .takeaway-card:last-child {{ margin-bottom: 0; }}
      .takeaway-card.teal {{ border-top-color: {TEAL}; }}
      .takeaway-card.amber {{ border-top-color: {AMBER}; }}
      .takeaway-card.cobalt {{ border-top-color: {COBALT}; }}
      .takeaway-kicker {{
        font-size: 0.76rem;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: {TEAL};
        margin-bottom: 3px;
      }}
      .takeaway-title {{
        font-size: 1.06rem;
        font-weight: 700;
        color: {NAVY};
        margin-bottom: 5px;
      }}
      .takeaway-body {{
        font-size: 0.93rem;
        color: {TEXT_SECONDARY};
        line-height: 1.54;
      }}
      .kpi-status-pill {{
        display: inline-block;
        padding: 2px 8px;
        border-radius: 999px;
        font-size: 0.72rem;
        font-weight: 700;
      }}
      div[data-testid="stTabs"] [data-baseweb="tab-list"] {{
        gap: 6px;
        border-bottom: 1px solid {BORDER};
        padding-bottom: 2px;
      }}
      div[data-testid="stTabs"] button {{
        font-weight: 600;
        color: {SLATE};
        border-radius: 8px 8px 0 0;
        padding: 11px 18px;
        font-size: 0.94rem;
      }}
      div[data-testid="stTabs"] button[aria-selected="true"] {{
        color: {NAVY};
        background-color: {WHITE};
        border: 1px solid {BORDER};
        border-bottom: 2px solid {TEAL};
      }}
      /* Force calm teal on Streamlit widgets (zero default red) */
      span[data-baseweb="tag"] {{
        background-color: #E0F1F3 !important;
        color: {NAVY} !important;
        border: 1px solid #A8D0D6 !important;
        border-radius: 6px !important;
      }}
      span[data-baseweb="tag"] svg {{ fill: {TEAL} !important; }}
      div[data-baseweb="slider"] div[role="slider"] {{
        background-color: {TEAL} !important;
        border-color: {TEAL} !important;
      }}
      div[data-baseweb="checkbox"] input:checked + div {{
        background-color: {TEAL} !important;
        border-color: {TEAL} !important;
      }}
      div[data-baseweb="select"] > div:focus-within {{
        border-color: {TEAL} !important;
        box-shadow: 0 0 0 1px {TEAL} !important;
      }}
      .footer-box {{
        background: {WHITE};
        border: 1px solid {BORDER};
        border-radius: 10px;
        padding: 13px 18px;
        font-size: 0.90rem;
        color: {SLATE};
        line-height: 1.52;
        margin-top: 1.4rem;
      }}
    </style>
    """,
    unsafe_allow_html=True,
)


# ------------------------------------------------------------------
# Helpers
# ------------------------------------------------------------------
def _stretch_kwargs(fn) -> dict:
    if "use_container_width" in inspect.signature(fn).parameters:
        return {"use_container_width": True}
    return {"width": "stretch"}


_CHART_KW = _stretch_kwargs(st.plotly_chart)
_TABLE_KW = _stretch_kwargs(st.dataframe)


def show_chart(fig: go.Figure) -> None:
    st.plotly_chart(fig, config={"displayModeBar": False, "scrollZoom": False}, **_CHART_KW)


def show_table(df, **kwargs) -> None:
    st.dataframe(df, hide_index=True, **_TABLE_KW, **kwargs)


def style_fig(fig: go.Figure, height: int = 380, legend: bool = False) -> go.Figure:
    fig.update_layout(
        height=height,
        paper_bgcolor=WHITE,
        plot_bgcolor=WHITE,
        font=dict(family="Segoe UI, Inter, Arial, sans-serif", size=13, color=NAVY),
        title=dict(font=dict(size=16, color=NAVY), x=0.02, xanchor="left", y=0.955),
        margin=dict(t=60, b=52, l=30, r=26),
        showlegend=legend,
        hoverlabel=dict(bgcolor=NAVY, font_color=WHITE, font_size=13, bordercolor=NAVY),
    )
    fig.update_xaxes(
        fixedrange=True,
        showgrid=False, linecolor=BORDER,
        tickfont=dict(color=NAVY, size=12.5),
        title_font=dict(color=NAVY, size=12.5),
    )
    fig.update_yaxes(
        fixedrange=True,
        showgrid=True, gridcolor=GRID, zerolinecolor=BORDER, linecolor=BORDER,
        tickfont=dict(color=NAVY, size=12.5),
        title_font=dict(color=NAVY, size=12.5),
    )
    return fig


def bottom_legend(offset: float = -0.17) -> dict:
    return dict(orientation="h", yanchor="top", y=offset, xanchor="center", x=0.5, title=None)


def fmt_p(test: dict) -> str:
    p = test.get("p_value", test.get("p"))
    if p is None or p < 1e-4:
        return "p < 0.0001"
    return f"p = {p:.4f}"


def card(kicker: str, title: str, body: str, tone: str = "") -> str:
    return (
        f'<div class="takeaway-card {tone}">'
        f'<div class="takeaway-kicker">{kicker}</div>'
        f'<div class="takeaway-title">{title}</div>'
        f'<div class="takeaway-body">{body}</div>'
        f"</div>"
    )


# ------------------------------------------------------------------
# Cached data loading (tiny pre-aggregated rollups + lazy explorer CSV)
# ------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def load_rollups():
    summary = json.loads(SUMMARY_PATH.read_text(encoding="utf-8"))
    monthly = pd.read_csv(MONTHLY_PATH)
    monthly["in_overlap_window"] = monthly["in_overlap_window"].astype(bool)
    versions = pd.read_csv(VERSIONS_PATH)
    stars = pd.read_csv(STARS_PATH)
    stars["in_overlap"] = stars["in_overlap"].astype(bool)
    sentiment = pd.read_csv(SENTIMENT_PATH)
    sentiment["in_overlap"] = sentiment["in_overlap"].astype(bool)
    mm_dir = pd.read_csv(MISMATCH_DIR_PATH)
    mm_dir["in_overlap"] = mm_dir["in_overlap"].astype(bool)
    fr_split = pd.read_csv(FRICTION_SPLIT_PATH)
    fr_split["in_overlap"] = fr_split["in_overlap"].astype(bool)
    fr_split["is_neg"] = fr_split["is_neg"].astype(bool)
    return summary, monthly, versions, stars, sentiment, mm_dir, fr_split


REVIEW_COLUMNS = [
    "review_month_ym", "bank_label", "score", "vader_compound",
    "text_sentiment", "is_mismatch", "friction_category", "app_version", "thumbs_up", "clean_text",
]


@st.cache_data(show_spinner="Loading 100,000 reviews...")
def load_full_reviews() -> pd.DataFrame:
    df = pd.read_csv(
        CLEAN_GZ_PATH,
        usecols=REVIEW_COLUMNS,
        dtype={"bank_label": "category", "friction_category": "category", "text_sentiment": "category"},
    )
    df["clean_text"] = df["clean_text"].fillna("").astype(str)
    df["app_version"] = df["app_version"].fillna("Unknown").astype(str)
    df["is_mismatch"] = df["is_mismatch"].fillna(False).astype(bool)
    df["thumbs_up"] = pd.to_numeric(df["thumbs_up"], errors="coerce").fillna(0).astype(int)
    return df


try:
    summary, monthly_df, versions_df, stars_df, sentiment_df, mm_dir_df, fr_split_df = load_rollups()
except FileNotFoundError as exc:
    st.error("One or more pre-aggregated 100k rollup files are missing.")
    st.info(f"Details: {exc}")
    st.stop()


# ------------------------------------------------------------------
# Sidebar controls
# ------------------------------------------------------------------
st.sidebar.markdown(
    f"<h2 style='color:{NAVY}; margin-bottom:0.1rem;'>Dashboard Filters</h2>",
    unsafe_allow_html=True,
)
st.sidebar.caption("Pick banks and a date range below to update every chart.")
st.sidebar.divider()

all_banks = sorted(b["bank_label"] for b in summary["bank_statistics"])
selected_banks = st.sidebar.multiselect("Banks to compare", all_banks, default=all_banks)

WINDOW_LABELS = {
    "overlap": f"All 5 banks active ({summary['overlap_start_month']} to {summary['overlap_end_month']})",
    "all": f"All history ({summary['date_min'][:7]} to {summary['date_max'][:7]})",
}
window_key = st.sidebar.radio(
    "Time window",
    options=list(WINDOW_LABELS),
    format_func=WINDOW_LABELS.get,
    index=0,
    help="Overlap window ensures all five banks appear in every month for fair comparison.",
)
use_overlap = window_key == "overlap"

if not selected_banks:
    st.warning("Select at least one bank in the sidebar to display the dashboard.")
    st.stop()

# Filter rollups cleanly
m_filt = monthly_df[monthly_df["bank_label"].isin(selected_banks)].copy()
if use_overlap:
    m_filt = m_filt[m_filt["in_overlap_window"]]
m_filt = m_filt.sort_values(["bank_label", "review_month_ym"]).reset_index(drop=True)
m_filt["low_star_share_pct"] = 100.0 * m_filt["low_star_reviews"] / m_filt["total_reviews"]
m_filt["_rating_w"] = m_filt["avg_rating"] * m_filt["total_reviews"]
m_filt["_vader_w"] = m_filt["avg_vader"] * m_filt["total_reviews"]

bank_agg = m_filt.groupby("bank_label", as_index=False).agg(
    reviews=("total_reviews", "sum"),
    low_star=("low_star_reviews", "sum"),
    mismatches=("mismatch_reviews", "sum"),
    rating_sum=("_rating_w", "sum"),
    vader_sum=("_vader_w", "sum"),
)
bank_agg["avg_rating"] = bank_agg["rating_sum"] / bank_agg["reviews"]
bank_agg["avg_vader"] = bank_agg["vader_sum"] / bank_agg["reviews"]
bank_agg["low_star_pct"] = 100.0 * bank_agg["low_star"] / bank_agg["reviews"]
bank_agg["mismatch_pct"] = 100.0 * bank_agg["mismatches"] / bank_agg["reviews"]
bank_agg = bank_agg.sort_values("avg_rating", ascending=False).reset_index(drop=True)

# Merge full-history 95% CIs for the lollipop chart
ci_map = {r["bank_label"]: r["score_ci95"] for r in summary["bank_statistics"]}

total_rev = int(bank_agg["reviews"].sum())
overall_rating = float(bank_agg["rating_sum"].sum() / total_rev)
overall_low_pct = 100.0 * float(bank_agg["low_star"].sum()) / total_rev
overall_mm_pct = 100.0 * float(bank_agg["mismatches"].sum()) / total_rev

leader_row = bank_agg.iloc[0]
lowest_row = bank_agg.iloc[-1]
multi = len(bank_agg) > 1
rating_spread = float(leader_row["avg_rating"] - lowest_row["avg_rating"])
ordered_banks = bank_agg["bank_label"].tolist()

# ------------------------------------------------------------------
# Header & purpose banner
# ------------------------------------------------------------------
st.title("South African Mobile Banking: App Quality & Customer Feedback")
st.caption(
    "A automated tone scoring sentiment analysis and benchmarking study of 100,000 unique Google Play Store reviews "
    "(20,000 per anonymised bank, Banks A to E) to detect bad releases early, prioritise bug triage, and close the gap with top peers."
)

st.markdown(
    f"""
    <div class="purpose-banner">
      <strong>Business Problem &amp; Approach:</strong> When a mobile banking app update causes crashes, sign-in trouble, or delayed security codes, customers leave 1-star reviews and call support. By comparing <strong>written review sentiment</strong> with star ratings across <strong>100,000 reviews</strong>, this dashboard helps banking teams <strong>spot problem updates early, catch complaints hidden inside high ratings, and measure how they compare with leading banks</strong>.
    </div>
    <div style="display:flex; gap:10px; align-items:stretch; flex-wrap:wrap; margin:0 0 1.15rem 0;">
      <div style="flex:1; min-width:170px; background:{WHITE}; border:1px solid {BORDER}; border-top:3px solid {NAVY}; border-radius:8px; padding:10px 13px;">
        <div style="font-size:0.72rem; font-weight:700; color:{TEAL}; letter-spacing:0.06em; text-transform:uppercase;">Step 1 &rarr; Collect &amp; Read</div>
        <div style="font-size:0.95rem; font-weight:700; color:{NAVY};">100,000 Reviews</div>
        <div style="font-size:0.82rem; color:{SLATE};">Play Store + review tone</div>
      </div>
      <div style="display:flex; align-items:center; color:{TEAL}; font-weight:700; font-size:1.1rem;">&#10140;</div>
      <div style="flex:1; min-width:170px; background:{WHITE}; border:1px solid {BORDER}; border-top:3px solid {COBALT}; border-radius:8px; padding:10px 13px;">
        <div style="font-size:0.72rem; font-weight:700; color:{TEAL}; letter-spacing:0.06em; text-transform:uppercase;">Step 2 &rarr; Benchmark</div>
        <div style="font-size:0.95rem; font-weight:700; color:{NAVY};">Peer Gap &amp; Trends</div>
        <div style="font-size:0.82rem; color:{SLATE};">Compare to Bank E &amp; 4.50 goal</div>
      </div>
      <div style="display:flex; align-items:center; color:{TEAL}; font-weight:700; font-size:1.1rem;">&#10140;</div>
      <div style="flex:1; min-width:170px; background:{WHITE}; border:1px solid {BORDER}; border-top:3px solid {AMBER}; border-radius:8px; padding:10px 13px;">
        <div style="font-size:0.72rem; font-weight:700; color:{TEAL}; letter-spacing:0.06em; text-transform:uppercase;">Step 3 &rarr; Detect</div>
        <div style="font-size:0.95rem; font-weight:700; color:{NAVY};">Friction &amp; Releases</div>
        <div style="font-size:0.82rem; color:{SLATE};">Spot troubled app updates</div>
      </div>
      <div style="display:flex; align-items:center; color:{TEAL}; font-weight:700; font-size:1.1rem;">&#10140;</div>
      <div style="flex:1; min-width:170px; background:{WHITE}; border:1px solid {BORDER}; border-top:3px solid {TEAL}; border-radius:8px; padding:10px 13px;">
        <div style="font-size:0.72rem; font-weight:700; color:{TEAL}; letter-spacing:0.06em; text-transform:uppercase;">Step 4 &rarr; Triage</div>
        <div style="font-size:0.95rem; font-weight:700; color:{NAVY};">Review &amp; Fix</div>
        <div style="font-size:0.82rem; color:{SLATE};">Check mismatched feedback</div>
      </div>
    </div>
    """,
    unsafe_allow_html=True,
)

tab_overview, tab_trends, tab_friction, tab_playbook, tab_recs, tab_explorer = st.tabs([
    "1. Executive Overview",
    "2. Trends & Goals",
    "3. Friction & Releases",
    "4. Mismatched Reviews",
    "5. Recommendations",
    "6. Review Explorer",
])

# ------------------------------------------------------------------
# TAB 1: EXECUTIVE OVERVIEW
# ------------------------------------------------------------------
with tab_overview:
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Reviews Analysed", f"{total_rev:,}", "All 5 banks active" if use_overlap else "Full 2020 to 2026 history", delta_color="off")
    k2.metric(
        "Average Rating",
        f"{overall_rating:.2f} / 5",
        f"Spread: {rating_spread:.2f} ({leader_row['bank_label']} vs {lowest_row['bank_label']})" if multi else f"{leader_row['bank_label']} selected",
        delta_color="off",
    )
    k3.metric("Low-Star Share (<= 2)", f"{overall_low_pct:.1f}%", f"{int(bank_agg['low_star'].sum()):,} 1- or 2-star ratings", delta_color="off")
    k4.metric("Mismatched Reviews", f"{overall_mm_pct:.1f}%", f"{int(bank_agg['mismatches'].sum()):,} to review by hand", delta_color="off")

    st.markdown("<div style='height:0.55rem;'></div>", unsafe_allow_html=True)

    col_left, col_right = st.columns([1.05, 1.15], gap="medium")

    with col_left:
        # Lollipop benchmark chart (with 95% CI whiskers on full history)
        lol_df = bank_agg.sort_values("avg_rating", ascending=True).copy()
        fig_lol = go.Figure()
        for _, r in lol_df.iterrows():
            b = r["bank_label"]
            val = float(r["avg_rating"])
            col = BANK_PALETTE[b]
            fig_lol.add_shape(type="line", x0=3.0, x1=val, y0=b, y1=b, line=dict(color=BORDER, width=5))
            if not use_overlap and b in ci_map:
                lo, hi = ci_map[b]
                fig_lol.add_trace(go.Scatter(
                    x=[val], y=[b], mode="markers+text",
                    marker=dict(size=14, color=col, line=dict(width=1.5, color=WHITE)),
                    error_x=dict(type="data", symmetric=False, array=[hi - val], arrayminus=[val - lo], color=NAVY, thickness=2, width=5),
                    text=[f"  {val:.2f}"], textposition="middle right", textfont=dict(size=12, color=NAVY),
                    hovertemplate=f"<b>{b}</b><br>Avg: {val:.2f}/5<br>95% CI: [{lo:.2f}, {hi:.2f}]<extra></extra>",
                    showlegend=False,
                ))
            else:
                fig_lol.add_trace(go.Scatter(
                    x=[val], y=[b], mode="markers+text",
                    marker=dict(size=14, color=col, line=dict(width=1.5, color=WHITE)),
                    text=[f"  {val:.2f}"], textposition="middle right", textfont=dict(size=12, color=NAVY),
                    hovertemplate=f"<b>{b}</b><br>Avg: {val:.2f}/5<extra></extra>",
                    showlegend=False,
                ))

        fig_lol.add_vline(
            x=TARGET_RATING, line_dash="dash", line_color=TEAL, line_width=2,
            annotation_text=f"Launch bar ({TARGET_RATING:.2f})", annotation_position="top left",
            annotation_font=dict(color=TEAL, size=11),
        )
        title_suffix = " (range of certainty)" if not use_overlap else " (overlap window)"
        fig_lol.update_layout(
            title=f"Average Rating vs. Launch Target{title_suffix}",
            xaxis=dict(range=[3.0, 5.05], title="Average Star Rating (out of 5)"),
            yaxis=dict(title=""),
        )
        show_chart(style_fig(fig_lol, height=365))

    with col_right:
        # 100% stacked star-rating polarisation chart
        s_sub = stars_df[stars_df["bank_label"].isin(selected_banks)].copy()
        if use_overlap:
            s_sub = s_sub[s_sub["in_overlap"]]
        s_agg = s_sub.groupby(["bank_label", "score"], as_index=False)["review_count"].sum()
        s_tot = s_agg.groupby("bank_label")["review_count"].transform("sum")
        s_agg["pct"] = 100.0 * s_agg["review_count"] / s_tot
        s_agg["star_label"] = s_agg["score"].map({
            1: "1 star", 2: "2 stars", 3: "3 stars", 4: "4 stars", 5: "5 stars"
        })
        fig_polar = px.bar(
            s_agg,
            x="pct",
            y="bank_label",
            color="star_label",
            orientation="h",
            barmode="stack",
            category_orders={
                "bank_label": ordered_banks,
                "star_label": ["1 star", "2 stars", "3 stars", "4 stars", "5 stars"],
            },
            color_discrete_map=STAR_COLORS,
            title="Rating Polarisation: Share of 1-Star to 5-Star Reviews (%)",
            labels={"pct": "Share of reviews (%)", "bank_label": "", "star_label": ""},
            hover_data={"review_count": ":,", "pct": ":.1f"},
        )
        fig_polar.update_layout(xaxis_range=[0, 100], legend=bottom_legend(-0.20))
        show_chart(style_fig(fig_polar, height=365, legend=True))

    # 3 executive takeaway cards across the full width
    c_a, c_b, c_c = st.columns(3, gap="medium")
    with c_a:
        st.markdown(card(
            "Benchmark to beat",
            f"{leader_row['bank_label']} leads at {leader_row['avg_rating']:.2f} / 5",
            f"Only <strong>{leader_row['low_star_pct']:.1f}%</strong> of its reviews are 1 or 2 stars "
            f"(5-star dominant), proving reliable banking apps avoid bimodal anger.",
        ), unsafe_allow_html=True)
    with c_b:
        if multi:
            st.markdown(card(
                "Why polarisation matters",
                f"{lowest_row['bank_label']} trails by {rating_spread:.2f} stars",
                f"Nearly 1 in 4 reviews for Banks B, C, and D in full history is a <strong>1-star review</strong> "
                f"(21.8% to 23.0%) versus just <strong>5.4%</strong> for Bank E.",
                "amber",
            ), unsafe_allow_html=True)
        else:
            st.markdown(card(
                "Compare banks",
                "Select more banks to compare",
                "Add banks in the sidebar to see the leader, trailing bank, and rating spread.",
                "amber",
            ), unsafe_allow_html=True)
    with c_c:
        st.markdown(card(
            "Why 100k reversed the ranking",
            "Eliminates small-snapshot bias",
            "At 500 recent reviews/bank, Bank A led (4.22). At <strong>20,000 per bank</strong>, "
            "<strong>Bank E</strong> is the decisive #1 benchmark (4.62 overall, 4.63 overlap).",
            "teal",
        ), unsafe_allow_html=True)

    st.markdown("<div style='height:0.3rem;'></div>", unsafe_allow_html=True)
    st.markdown("#### Bank Comparison Table")
    show_table(
        bank_agg[["bank_label", "reviews", "avg_rating", "avg_vader", "low_star_pct", "mismatch_pct"]]
        .rename(columns={
            "bank_label": "Bank", "reviews": "Reviews", "avg_rating": "Average Rating",
            "avg_vader": "Review Tone", "low_star_pct": "Low-Star Share", "mismatch_pct": "Mismatched",
        })
        .style.format({
            "Reviews": "{:,}", "Average Rating": "{:.2f} / 5", "Review Tone": "{:.3f}",
            "Low-Star Share": "{:.1f}%", "Mismatched": "{:.1f}%",
        })
    )

# ------------------------------------------------------------------
# TAB 2: TRENDS & LAUNCH KPIs
# ------------------------------------------------------------------
with tab_trends:
    st.subheader("Suggested Goals for App Quality")
    st.caption("Shows how each bank measures up against three simple quality goals.")

    n_banks = len(bank_agg)
    pass_rating = bank_agg.loc[bank_agg["avg_rating"] >= TARGET_RATING, "bank_label"].tolist()
    pass_low = bank_agg.loc[bank_agg["low_star_pct"] <= TARGET_LOW_STAR, "bank_label"].tolist()
    pass_mm = bank_agg.loc[bank_agg["mismatch_pct"] <= TARGET_MISMATCH, "bank_label"].tolist()

    kp1, kp2, kp3 = st.columns(3)
    kp1.metric(f"Target: Average Rating >= {TARGET_RATING:.2f}", f"{len(pass_rating)} / {n_banks} banks", "Meets: " + (", ".join(pass_rating) or "none"), delta_color="off")
    kp2.metric(f"Target: Low-Star <= {TARGET_LOW_STAR:.1f}%", f"{len(pass_low)} / {n_banks} banks", "Meets: " + (", ".join(pass_low) or "none"), delta_color="off")
    kp3.metric(f"Target: Mismatch <= {TARGET_MISMATCH:.1f}%", f"{len(pass_mm)} / {n_banks} banks", "Meets: " + (", ".join(pass_mm) or "none"), delta_color="off")

    st.markdown("<div style='height:0.5rem;'></div>", unsafe_allow_html=True)

    # Single toggle: smoothed 3-month rolling average keeps all 5 banks easy to compare together
    smooth_3m = st.toggle("Smooth monthly lines (3-month average)", value=True)

    m_plot = m_filt.sort_values(["bank_label", "review_month_ym"]).copy()
    if smooth_3m:
        m_plot["plot_rating"] = m_plot.groupby("bank_label")["avg_rating"].transform(
            lambda s: s.rolling(3, min_periods=1).mean()
        )
        m_plot["plot_low"] = m_plot.groupby("bank_label")["low_star_share_pct"].transform(
            lambda s: s.rolling(3, min_periods=1).mean()
        )
        smooth_lbl = " (smoothed)"
    else:
        m_plot["plot_rating"] = m_plot["avg_rating"]
        m_plot["plot_low"] = m_plot["low_star_share_pct"]
        smooth_lbl = " (raw monthly)"

    panel_order = [b for b in ordered_banks if b in m_plot["bank_label"].unique()]

    def spread_label_positions(items: list[tuple[str, float]], min_gap: float) -> dict[str, float]:
        """Push right-edge end labels apart vertically so close lines never overlap."""
        items_sorted = sorted(items, key=lambda x: x[1])
        placed = []
        for name, y in items_sorted:
            if placed and y - placed[-1][1] < min_gap:
                y = placed[-1][1] + min_gap
            placed.append((name, y))
        return {name: y for name, y in placed}

    def build_comparison_line(col_name: str, title: str, target_y: float, target_band: tuple[float, float],
                              y_range: tuple[float, float], fmt_str: str, min_gap: float) -> go.Figure:
        fig = go.Figure()
        fig.add_hrect(y0=target_band[0], y1=target_band[1], fillcolor=TEAL, opacity=0.09, line_width=0)
        fig.add_hline(y=target_y, line_dash="dash", line_color=TEAL, line_width=1.4)

        last_points = []
        for b in panel_order:
            sub = m_plot[m_plot["bank_label"] == b]
            lw = 3.0 if b == leader_row["bank_label"] else 2.0
            fig.add_trace(go.Scatter(
                x=sub["review_month_ym"],
                y=sub[col_name],
                mode="lines",
                name=b,
                line=dict(color=BANK_PALETTE[b], width=lw),
                hovertemplate=f"<b>{b}</b><br>%{{x}}: {fmt_str}<extra></extra>",
            ))
            last_points.append((b, float(sub.iloc[-1][col_name])))

        label_y = spread_label_positions(last_points, min_gap=min_gap)
        for b, raw_y in last_points:
            sub = m_plot[m_plot["bank_label"] == b]
            last_x = sub.iloc[-1]["review_month_ym"]
            disp = fmt_str.replace("%{y", "{val").format(val=raw_y) if False else (
                f"{raw_y:.2f}" if col_name == "plot_rating" else f"{raw_y:.1f}%"
            )
            fig.add_annotation(
                x=last_x,
                y=label_y[b],
                text=f"<b>{b}</b>  {disp}",
                showarrow=False,
                xanchor="left",
                xshift=6,
                font=dict(size=10.5, color=BANK_PALETTE[b]),
            )

        style_fig(fig, height=390, legend=False)
        fig.update_layout(
            title=title,
            yaxis_range=list(y_range),
            margin=dict(t=56, b=46, l=28, r=108),
        )
        return fig

    c_left, c_right = st.columns(2, gap="medium")
    with c_left:
        fig_line = build_comparison_line(
            col_name="plot_rating",
            title=f"Monthly Average Star Rating{smooth_lbl}",
            target_y=TARGET_RATING,
            target_band=(TARGET_RATING, 5.15),
            y_range=(2.3, 5.15),
            fmt_str="%{y:.2f} / 5",
            min_gap=0.16,
        )
        show_chart(fig_line)

    with c_right:
        max_low = 55.0
        fig_low = build_comparison_line(
            col_name="plot_low",
            title=f"Monthly Low-Star Share (<= 2 Stars, %){smooth_lbl}",
            target_y=TARGET_LOW_STAR,
            target_band=(0.0, TARGET_LOW_STAR),
            y_range=(0.0, max_low),
            fmt_str="%{y:.1f}%",
            min_gap=max_low * 0.055,
        )
        show_chart(fig_low)

    # Plain-English "So what?" cards directly under trends
    tc1, tc2, tc3 = st.columns(3, gap="medium")
    with tc1:
        st.markdown(card(
            "How to read the shaded band",
            "Teal zone = Launch Target",
            f"Lines inside the soft teal band meet the proposed bar (<strong>&ge; {TARGET_RATING:.2f} stars</strong> "
            f"or <strong>&le; {TARGET_LOW_STAR:.0f}% low-star</strong>). Only Bank E stays consistently inside.",
            "teal",
        ), unsafe_allow_html=True)
    with tc2:
        st.markdown(card(
            "Trajectory insight",
            "Bank C shows recent recovery",
            "Bank C averages <strong>3.79</strong> across all history but rises to <strong>4.05</strong> in the "
            "2024-06 to 2026-12 overlap window, proving recent stability matters.",
            "cobalt",
        ), unsafe_allow_html=True)
    with tc3:
        st.markdown(card(
            "Why smoothing helps",
            "Makes real trends easier to see",
            "Averaging three months together stops one quiet month from looking like "
            "a permanent trend shift. Toggle it off above to inspect raw monthly dips.",
            "amber",
        ), unsafe_allow_html=True)

    st.markdown("<div style='height:0.5rem;'></div>", unsafe_allow_html=True)
    fig_vol = px.bar(
        m_filt, x="review_month_ym", y="total_reviews", color="bank_label", barmode="stack",
        color_discrete_map=BANK_PALETTE, title="Monthly Review Volume by Bank (context for chart noise)",
        labels={"review_month_ym": "", "total_reviews": "Reviews", "bank_label": ""},
    )
    fig_vol.update_layout(legend=bottom_legend(-0.20))
    show_chart(style_fig(fig_vol, height=290, legend=True))

# ------------------------------------------------------------------
# TAB 3: FRICTION & APP RELEASES
# ------------------------------------------------------------------
with tab_friction:
    st.subheader("Where Customers Experience Friction & Which Releases Regressed")
    neg_only = st.toggle(
        "Negative reviews only (score <= 2, recommended)",
        value=True,
        help="Removes 5-star praise matching keywords like 'simple' or 'user friendly' inside Ease of Use.",
    )

    f_sub = fr_split_df[
        fr_split_df["bank_label"].isin(selected_banks)
        & fr_split_df["friction_category"].ne("Unclassified")
    ]
    if use_overlap:
        f_sub = f_sub[f_sub["in_overlap"]]
    if neg_only:
        f_sub = f_sub[f_sub["is_neg"]]
    f_agg = f_sub.groupby(["bank_label", "friction_category"], as_index=False)["review_count"].sum()

    col_h, col_mix = st.columns([1.15, 1.0], gap="medium")
    with col_h:
        if f_agg.empty:
            st.info("No classified friction records for the current selection.")
        else:
            pivot = f_agg.pivot_table(
                index="bank_label", columns="friction_category", values="review_count", aggfunc="sum", fill_value=0
            ).reindex([b for b in ordered_banks if b in f_agg["bank_label"].unique()])
            fig_heat = px.imshow(
                pivot, text_auto=",", aspect="auto", color_continuous_scale=HEATMAP_SCALE,
                title="Friction Counts" + (" (1- and 2-Star Complaints)" if neg_only else " (All Tagged Reviews)"),
                labels={"x": "", "y": "", "color": "Reviews"},
            )
            fig_heat.update_layout(coloraxis_colorbar=dict(thickness=13, len=0.82))
            show_chart(style_fig(fig_heat, height=375))

    with col_mix:
        if not f_agg.empty:
            f_mix = f_agg.copy()
            f_mix["pct"] = 100.0 * f_mix["review_count"] / f_mix.groupby("bank_label")["review_count"].transform("sum")
            fig_mix = px.bar(
                f_mix, x="pct", y="bank_label", color="friction_category", orientation="h", barmode="stack",
                category_orders={"bank_label": ordered_banks},
                color_discrete_map=FRICTION_COLORS,
                title="Complaint Mix (% of Bank Classified Tags)",
                labels={"pct": "Share (%)", "bank_label": "", "friction_category": ""},
                hover_data={"review_count": ":,", "pct": ":.1f"},
            )
            fig_mix.update_layout(xaxis_range=[0, 100], legend=bottom_legend(-0.22))
            show_chart(style_fig(fig_mix, height=375, legend=True))

    st.markdown("#### App Updates with the Most Low Ratings (at least 100 reviews)")
    v_sub = versions_df[versions_df["bank_label"].isin(selected_banks)].copy()
    if v_sub.empty:
        st.info("No app-version data for the selected banks.")
    else:
        col_bub, col_tbl = st.columns([1.2, 1.0], gap="medium")
        with col_bub:
            fig_bub = px.scatter(
                v_sub, x="review_count", y="low_star_share_pct", size="low_star_count",
                color="bank_label", color_discrete_map=BANK_PALETTE,
                hover_name="app_version",
                hover_data={"bank_label": True, "review_count": ":,", "avg_rating": ":.2f", "low_star_share_pct": ":.1f", "min_month": True, "max_month": True},
                title="Release Risk Map (Top-Right = High Volume & High Failure)",
                labels={"review_count": "Total Reviews on Version", "low_star_share_pct": "Low-Star Share (%)", "bank_label": ""},
                size_max=28,
            )
            fig_bub.add_hline(y=TARGET_LOW_STAR, line_dash="dot", line_color=TEAL, line_width=1.4)
            fig_bub.update_layout(yaxis_range=[0, 80], legend=bottom_legend(-0.20))
            show_chart(style_fig(fig_bub, height=390, legend=True))

        with col_tbl:
            top_v = v_sub.sort_values("low_star_share_pct", ascending=False).head(12)
            show_table(
                top_v[["bank_label", "app_version", "review_count", "avg_rating", "low_star_share_pct"]].rename(
                    columns={"bank_label": "Bank", "app_version": "Version", "review_count": "Reviews",
                             "avg_rating": "Average", "low_star_share_pct": "Low-Rating %"}
                ).style.format({"Reviews": "{:,}", "Average": "{:.2f}", "Low-Rating %": "{:.1f}%"}),
                height=390,
            )

    st.markdown("#### Overlapping Complaints Inside 1- and 2-Star Reviews")
    st.caption("How to act on this: When two problems appear in the same review, fix them together (for example, updates that break sign-in).")
    cooc_path = DATA_DIR / "dashboard_cooccurrence_100k.csv"
    if cooc_path.exists():
        cooc_df = pd.read_csv(cooc_path, index_col=0)
        fig_cooc = px.imshow(
            cooc_df, text_auto=",", aspect="auto", color_continuous_scale=HEATMAP_SCALE,
            title="Problems Mentioned Together (Diagonal = Total Negative Reviews)",
            labels={"x": "", "y": "", "color": "Reviews"},
        )
        fig_cooc.update_layout(coloraxis_colorbar=dict(thickness=13, len=0.82))
        show_chart(style_fig(fig_cooc, height=340))

# ------------------------------------------------------------------
# TAB 4: MISMATCH AUDIT & STRATEGIC PLAYBOOK
# ------------------------------------------------------------------
with tab_playbook:
    st.subheader("Mismatched Reviews, Overall Review Tone & Recommended Actions")
    st.caption("Shows whether star ratings disagree with written comments, plus practical steps banks can take.")

    col_d, col_s = st.columns(2, gap="medium")
    with col_d:
        md = mm_dir_df[mm_dir_df["bank_label"].isin(selected_banks)].copy()
        if use_overlap:
            md = md[md["in_overlap"]]
        md_agg = md.groupby(["bank_label", "direction"], as_index=False)["review_count"].sum()
        if not md_agg.empty:
            fig_md = px.bar(
                md_agg, x="review_count", y="bank_label", color="direction", orientation="h", barmode="stack",
                category_orders={"bank_label": ordered_banks},
                color_discrete_map=MISMATCH_DIR_COLORS,
                title="Mismatched Reviews by Direction (Review Counts)",
                labels={"review_count": "Flagged Reviews", "bank_label": "", "direction": ""},
            )
            fig_md.update_layout(xaxis_range=[0, 1800], legend=bottom_legend(-0.22))
            show_chart(style_fig(fig_md, height=350, legend=True))

    with col_s:
        sv = sentiment_df[sentiment_df["bank_label"].isin(selected_banks)].copy()
        if use_overlap:
            sv = sv[sv["in_overlap"]]
        sv_agg = sv.groupby(["bank_label", "text_sentiment"], as_index=False)["review_count"].sum()
        if not sv_agg.empty:
            sv_agg["pct"] = 100.0 * sv_agg["review_count"] / sv_agg.groupby("bank_label")["review_count"].transform("sum")
            fig_sv = px.bar(
                sv_agg, x="pct", y="bank_label", color="text_sentiment", orientation="h", barmode="stack",
                category_orders={"bank_label": ordered_banks, "text_sentiment": ["Negative", "Neutral", "Positive"]},
                color_discrete_map=SENTIMENT_COLORS,
                title="Written Review Tone (%)",
                labels={"pct": "Share (%)", "bank_label": "", "text_sentiment": ""},
            )
            fig_sv.update_layout(xaxis_range=[0, 100], legend=bottom_legend(-0.22))
            show_chart(style_fig(fig_sv, height=350, legend=True))

    st.markdown("#### Star Rating vs. Written Review Tone (100,000 Reviews)")
    st.caption("How to act on this: Boxes with high stars but negative wording are hidden complaints worth checking first.")
    rt_path = DATA_DIR / "dashboard_rating_tone_matrix_100k.csv"
    if rt_path.exists():
        rt = pd.read_csv(rt_path)
        rt_piv = rt.pivot(index="score", columns="text_sentiment", values="review_count").reindex(
            index=[5, 4, 3, 2, 1], columns=["Negative", "Neutral", "Positive"], fill_value=0
        )
        rt_piv.index = ["5 stars", "4 stars", "3 stars", "2 stars", "1 star"]
        rt_piv.columns = ["Negative Wording", "Neutral Wording", "Positive Wording"]
        fig_rt = px.imshow(
            rt_piv, text_auto=",", aspect="auto", color_continuous_scale=HEATMAP_SCALE,
            title="Where Star Ratings Agree or Disagree With Written Comments",
            labels={"x": "", "y": "", "color": "Reviews"},
        )
        show_chart(style_fig(fig_rt, height=330))

    ex_path = REPORTS_DIR / "example_reviews_100k.json"
    if ex_path.exists():
        examples = json.loads(ex_path.read_text(encoding="utf-8"))
        st.markdown("#### Real Examples From the Dataset (Bank Names Removed)")
        ex1, ex2, ex3 = st.columns(3, gap="medium")
        with ex1:
            e = examples["hidden_bug"]
            st.markdown(card(
                f"Hidden complaint ({e['score']} stars)",
                f"{e['bank_label']}  |  {e['review_month_ym']}",
                f"&ldquo;{e['text']}&rdquo;",
                "amber",
            ), unsafe_allow_html=True)
        with ex2:
            e = examples["positive_low_star"]
            st.markdown(card(
                f"Positive words, low rating ({e['score']} star)",
                f"{e['bank_label']}  |  {e['review_month_ym']}",
                f"&ldquo;{e['text']}&rdquo;",
                "cobalt",
            ), unsafe_allow_html=True)
        with ex3:
            e = examples["clear_stability"]
            st.markdown(card(
                f"Most upvoted ({e['thumbs_up']:,} helpful votes)",
                f"{e['bank_label']}  |  v{e['app_version']}",
                f"&ldquo;{e['text']}&rdquo;",
                "teal",
            ), unsafe_allow_html=True)

# ------------------------------------------------------------------
# TAB 5: RECOMMENDATIONS (DEDICATED, HIGH-VISIBILITY ACTION CARDS)
# ------------------------------------------------------------------
with tab_recs:
    st.subheader("Recommended Action Plan")
    st.caption("Plain-English priorities based on 100,000 Google Play Store reviews, ordered from most urgent to ongoing.")

    # Quick summary strip showing priority counts
    rc1, rc2, rc3, rc4 = st.columns(4)
    rc1.metric("Total Actions", "4 Priorities", "Clear owners & goals", delta_color="off")
    rc2.metric("High Priority", "2 Actions", "App updates & security", delta_color="off")
    rc3.metric("Medium Priority", "1 Action", "Weekly feedback checks", delta_color="off")
    rc4.metric("Ongoing Goal", "1 Action", "Reach 4.50+ stars", delta_color="off")

    st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)

    # Row 1: Two High-Priority Cards
    col_r1, col_r2 = st.columns(2, gap="medium")
    with col_r1:
        st.markdown(
            f"""
            <div class="takeaway-card" style="border-top:5px solid {NAVY}; padding:18px 20px; min-height:255px;">
              <div class="takeaway-kicker" style="color:{NAVY};">1. High Priority &bull; Mobile Engineering</div>
              <div class="takeaway-title" style="font-size:1.15rem; margin-bottom:10px;">Release App Updates Gradually &amp; Catch Broken Versions Fast</div>
              <div class="takeaway-body">
                <strong>What we found:</strong> Stability and update issues cause the most 1- and 2-star complaints
                (Bank B: <strong>2,237</strong>, Bank D: <strong>2,120</strong>, Bank C: <strong>1,621</strong>).
                The worst updates saw <strong>60% to 69%</strong> low ratings.<br><br>
                <strong>What to do:</strong> Release updates to small groups first (5% &rarr; 25% &rarr; 100%),
                watch low ratings per version daily, and keep a fast undo plan.<br><br>
                <strong>Suggested goal:</strong> App stays open <strong>99.5%+</strong> of the time; undo bad updates in under <strong>30 minutes</strong>; keep low ratings at <strong>10% or less</strong>.
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col_r2:
        st.markdown(
            f"""
            <div class="takeaway-card" style="border-top:5px solid {COBALT}; padding:18px 20px; min-height:255px;">
              <div class="takeaway-kicker" style="color:{COBALT};">2. High Priority &bull; Security &amp; Cards Team</div>
              <div class="takeaway-title" style="font-size:1.15rem; margin-bottom:10px;">Make Sign-In, Security Codes &amp; Card Controls Rock Solid</div>
              <div class="takeaway-body">
                <strong>What we found:</strong> Card and security complaints are highest in Bank C (<strong>974</strong>)
                and Bank D (<strong>592</strong>), versus only <strong>149</strong> in Bank E.
                They also overlap with update failures in <strong>1,316</strong> reviews.<br><br>
                <strong>What to do:</strong> Add backup delivery for security codes, write clear error messages,
                and let users freeze or adjust cards directly in the app.<br><br>
                <strong>Suggested goal:</strong> Payment success <strong>99.8%+</strong>; sign-in failures under <strong>1%</strong>.
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)

    # Row 2: Medium Priority & Ongoing Cards
    col_r3, col_r4 = st.columns(2, gap="medium")
    with col_r3:
        st.markdown(
            f"""
            <div class="takeaway-card" style="border-top:5px solid {AMBER}; padding:18px 20px; min-height:235px;">
              <div class="takeaway-kicker" style="color:{AMBER};">3. Medium Priority &bull; Customer Support Team</div>
              <div class="takeaway-title" style="font-size:1.15rem; margin-bottom:10px;">Review Mismatched Feedback Every Week</div>
              <div class="takeaway-body">
                <strong>What we found:</strong> <strong>6,522</strong> reviews (6.5%) show a gap between stars and written wording,
                including <strong>2,280</strong> high-star reviews hiding real complaints.<br><br>
                <strong>What to do:</strong> Read mismatched feedback weekly instead of watching average stars alone,
                and finish checking the 200-review sample by hand.<br><br>
                <strong>Suggested goal:</strong> Check <strong>100%</strong> of flagged feedback within <strong>5 business days</strong>; keep mismatch rate at <strong>5% or less</strong>.
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    with col_r4:
        st.markdown(
            f"""
            <div class="takeaway-card" style="border-top:5px solid {TEAL}; padding:18px 20px; min-height:235px;">
              <div class="takeaway-kicker" style="color:{TEAL};">4. Ongoing &bull; Product &amp; Leadership</div>
              <div class="takeaway-title" style="font-size:1.15rem; margin-bottom:10px;">Close the Gap With the Leading Bank</div>
              <div class="takeaway-body">
                <strong>What we found:</strong> Bank E leads steadily at <strong>4.62 / 5</strong> (only <strong>5.4%</strong> 1-star ratings,
                <strong>42</strong> ease-of-use complaints, and <strong>40</strong> notification complaints).<br><br>
                <strong>What to do:</strong> Aim to match Bank A (<strong>4.33</strong>) first, then build toward Bank E (<strong>4.62</strong>)
                by keeping updates reliable and limiting unwanted promotional alerts.<br><br>
                <strong>Suggested goal:</strong> Average rating <strong>4.50+</strong>; notification turn-off rate under <strong>10%</strong>.
              </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height:0.65rem;'></div>", unsafe_allow_html=True)
    with st.expander("About the Numbers & Limits (100,000 reviews)"):
        st.markdown(
            """
- **Mismatched reviews:** Automated wording checks flag feedback to read by hand; they do not prove dissatisfaction on their own.
- **Compound issues:** When two problems appear in one review (such as updates breaking sign-in in 1,316 reviews), fixing only one will not stop complaints.
- **Important note:** Public Play Store reviews show directional customer feedback, not market share, revenue share, or every customer's experience.
- **Suggested goals:** Targets listed above are practical recommendations informed by observed peer results, not guaranteed outcomes.
"""
        )

# ------------------------------------------------------------------
# TAB 6: REVIEW EXPLORER
# ------------------------------------------------------------------
with tab_explorer:
    st.subheader("Search Individual Customer Reviews")
    st.caption("Inspect real customer wording behind any KPI, release spike, or mismatch pattern.")

    try:
        df_full = load_full_reviews()
    except FileNotFoundError:
        df_full = None
        st.error(f"Missing `{CLEAN_GZ_PATH.relative_to(PROJECT_ROOT)}`.")

    if df_full is not None:
        c1, c2, c3, c4 = st.columns([1.6, 1.0, 1.15, 0.85])
        with c1:
            query = st.text_input("Search wording", placeholder="e.g. crash, login, security code, update, card")
        with c2:
            topics = sorted(df_full["friction_category"].dropna().astype(str).unique())
            chosen_cat = st.selectbox("Friction topic", ["All topics"] + topics)
        with c3:
            mm_filter = st.selectbox(
                "Mismatch filter",
                ["All reviews", "High stars (4-5), Negative text", "Low stars (1-2), Positive text", "Any mismatch"],
            )
        with c4:
            rating_rng = st.slider("Star rating", 1, 5, (1, 5))
        high_impact = st.checkbox("High-impact reviews only (5+ helpful votes)", value=False)

        mask = df_full["bank_label"].isin(selected_banks) & df_full["score"].between(*rating_rng)
        if high_impact:
            mask &= df_full["thumbs_up"] >= 5
        if use_overlap:
            mask &= df_full["review_month_ym"].between(summary["overlap_start_month"], summary["overlap_end_month"])
        if chosen_cat != "All topics":
            mask &= df_full["friction_category"].astype(str) == chosen_cat
        if mm_filter == "Any mismatch":
            mask &= df_full["is_mismatch"]
        elif mm_filter == "High stars (4-5), Negative text":
            mask &= df_full["is_mismatch"] & (df_full["score"] >= 4)
        elif mm_filter == "Low stars (1-2), Positive text":
            mask &= df_full["is_mismatch"] & (df_full["score"] <= 2)
        if query.strip():
            mask &= df_full["clean_text"].str.contains(query.strip(), case=False, na=False, regex=False)
        res = df_full[mask]

        shown = min(len(res), EXPLORER_ROWS_SHOWN)
        st.write(f"**{len(res):,} matching reviews** (showing first {shown:,} for fast rendering).")
        show_table(
            res[REVIEW_COLUMNS].head(EXPLORER_ROWS_SHOWN).rename(columns={
                "review_month_ym": "Month", "bank_label": "Bank", "score": "Stars",
                "vader_compound": "automated tone scoring", "text_sentiment": "Review Tone", "is_mismatch": "Check Review",
                "friction_category": "Topic", "app_version": "Version", "thumbs_up": "Helpful Votes", "clean_text": "Comment",
            }),
            height=440,
            column_config={
                "Comment": st.column_config.TextColumn("Comment", width="large"),
                "Check Review": st.column_config.CheckboxColumn("Check Review"),
            },
        )
        export_rows = min(len(res), EXPLORER_ROWS_EXPORT)
        st.download_button(
            f"Download filtered reviews (CSV, {export_rows:,} rows)",
            data=res[REVIEW_COLUMNS].head(EXPLORER_ROWS_EXPORT).to_csv(index=False).encode("utf-8"),
            file_name="sa_banking_100k_filtered.csv",
            mime="text/csv",
            disabled=res.empty,
        )

# ------------------------------------------------------------------
# Footer
# ------------------------------------------------------------------
st.markdown(
    """
    <div class="footer-box">
      <strong>Scope & Methodology:</strong> 100,000 unique Google Play Store reviews (20,000 per anonymised bank, Banks A to E, 2020-11 to 2026-12).
      Public reviews provide directional product-quality signals, not market share or revenue share.
      Suggested goals are project recommendations informed by observed competitor friction, not validated industry standards.
    </div>
    """,
    unsafe_allow_html=True,
)
