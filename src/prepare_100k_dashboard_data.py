"""Process the completed 100,000-review dataset into fast, dashboard-ready artifacts.

Inputs:
    data/raw/sa_banks_reviews_100k_raw.csv

Outputs:
    data/processed/sa_banks_reviews_100k_cleaned.csv.gz   (fast compressed full dataset for Review Explorer)
    data/processed/dashboard_monthly_100k.csv             (monthly cohort rollups for Trends & KPIs)
    data/processed/dashboard_friction_100k.csv            (bank x friction category rollups)
    data/processed/dashboard_versions_100k.csv            (top app versions with low-star diagnostics)
    reports/statistical_analysis_100k_summary.json        (headline KPIs, CIs, Kruskal-Wallis tests, overlap window)
"""

from __future__ import annotations

import json
import math
import re
import time
from pathlib import Path

import numpy as np
import pandas as pd
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer


PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_100K = PROJECT_ROOT / "data" / "raw" / "sa_banks_reviews_100k_raw.csv"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
REPORTS_DIR = PROJECT_ROOT / "reports"

OUT_CLEAN_GZ = PROCESSED_DIR / "sa_banks_reviews_100k_cleaned.csv.gz"
OUT_MONTHLY = PROCESSED_DIR / "dashboard_monthly_100k.csv"
OUT_FRICTION = PROCESSED_DIR / "dashboard_friction_100k.csv"
OUT_VERSIONS = PROCESSED_DIR / "dashboard_versions_100k.csv"
OUT_SUMMARY = REPORTS_DIR / "statistical_analysis_100k_summary.json"

SEED = 42
N_BOOT = 2000

FRICTION_RULES = {
    "Stability & Updates": re.compile(
        r"\b(crash|crashes|crashing|freeze|freezes|freezing|stuck|glitch|bug|bugs|"
        r"update|updated|updates|updating|loading|slow|down|error|fail|failed|failing|open|"
        r"not working|doesn't work|doesnt work|won't open|wont open|black screen|hang|lag)\b",
        re.I,
    ),
    "Cards & Security": re.compile(
        r"\b(card|cards|pin|otp|biometric|fingerprint|face id|login|log in|sign in|"
        r"password|security|fraud|scam|hacked|unauthorized|block|blocked|locked|verify|"
        r"verification|auth|authenticate|authentication|decline|declined|virtual card)\b",
        re.I,
    ),
    "Notifications & Marketing": re.compile(
        r"\b(notification|notifications|notify|alert|alerts|sms|email|push|popup|pop up|"
        r"spam|promo|promotional|advert|ads|marketing|offer|offers|call|calls|message|messages)\b",
        re.I,
    ),
    "UX & Complexity": re.compile(
        r"\b(confusing|complicated|cluttered|interface|ui|ux|design|layout|steps|"
        r"difficult|hard to|find|menu|navigation|navigate|button|screen|"
        r"user friendly|unfriendly|simple|busy)\b",
        re.I,
    ),
}


def classify_text_sentiment(compound: float) -> str:
    if compound >= 0.05:
        return "Positive"
    if compound <= -0.05:
        return "Negative"
    return "Neutral"


def classify_friction(text: str) -> str:
    if not text:
        return "Unclassified"
    for cat, pat in FRICTION_RULES.items():
        if pat.search(text):
            return cat
    return "Unclassified"


def bootstrap_mean_ci(values: np.ndarray, n_boot: int = N_BOOT, seed: int = SEED) -> tuple[float, float, float]:
    rng = np.random.default_rng(seed)
    n = len(values)
    # Vectorized chunked bootstrap for speed on 20k rows per bank
    means = np.empty(n_boot, dtype=float)
    chunk = 200
    for start in range(0, n_boot, chunk):
        end = min(start + chunk, n_boot)
        idx = rng.integers(0, n, size=(end - start, n))
        means[start:end] = values[idx].mean(axis=1)
    return float(values.mean()), float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def wilson_ci(k: int, n: int, z: float = 1.959963984540054) -> tuple[float, float]:
    if n == 0:
        return 0.0, 0.0
    p = k / n
    denom = 1.0 + (z * z) / n
    center = (p + (z * z) / (2 * n)) / denom
    half = (z * math.sqrt((p * (1 - p) + (z * z) / (4 * n)) / n)) / denom
    return max(0.0, center - half), min(1.0, center + half)


def kruskal_wallis_h(groups: list[np.ndarray]) -> float:
    all_vals = np.concatenate(groups)
    ranks = pd.Series(all_vals).rank(method="average").to_numpy()
    n_total = len(all_vals)
    _, counts = np.unique(all_vals, return_counts=True)
    tie_corr = 1.0 - np.sum(counts**3 - counts) / (n_total**3 - n_total)
    h_stat = 0.0
    idx = 0
    for g in groups:
        ni = len(g)
        ri = ranks[idx : idx + ni].sum()
        h_stat += (ri**2) / ni
        idx += ni
    h_stat = (12.0 / (n_total * (n_total + 1))) * h_stat - 3.0 * (n_total + 1)
    if tie_corr > 0:
        h_stat /= tie_corr
    return float(h_stat)


def chi2_sf_df4(x: float) -> float:
    """Exact survival function P(X >= x) for chi-square with df = 4."""
    if x <= 0:
        return 1.0
    # For df = 4, P(X >= x) = (1 + x/2) * exp(-x/2)
    return float((1.0 + 0.5 * x) * math.exp(-0.5 * x))


def main() -> None:
    t0 = time.time()
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)

    print(f"[INFO] Loading {RAW_100K} ...")
    df = pd.read_csv(RAW_100K)
    df = df.drop_duplicates(subset=["review_id"]).reset_index(drop=True)
    df["review_date"] = pd.to_datetime(df["review_date"], errors="coerce")
    df = df.dropna(subset=["review_date", "score"]).copy()
    df["score"] = df["score"].astype(int)
    df["review_month_ym"] = df["review_date"].dt.strftime("%Y-%m")
    df["clean_text"] = df["content"].fillna("").astype(str).str.strip()
    df["app_version"] = df["app_version"].fillna("Unknown").astype(str).str.strip()
    df.loc[df["app_version"] == "", "app_version"] = "Unknown"
    df["thumbs_up"] = pd.to_numeric(df["thumbs_up"], errors="coerce").fillna(0).astype(int)
    df["word_count"] = df["clean_text"].str.split().str.len().astype(int)

    # VADER scoring
    print(f"[INFO] Scoring VADER sentiment on {len(df):,} reviews ...")
    analyzer = SentimentIntensityAnalyzer()
    df["vader_compound"] = [
        round(analyzer.polarity_scores(txt)["compound"], 4) if txt else 0.0
        for txt in df["clean_text"].tolist()
    ]
    df["text_sentiment"] = df["vader_compound"].apply(classify_text_sentiment)
    df["is_mismatch"] = (
        ((df["score"] >= 4) & (df["text_sentiment"] == "Negative"))
        | ((df["score"] <= 2) & (df["text_sentiment"] == "Positive"))
    )
    df["is_low_star"] = df["score"] <= 2

    # Friction classification
    print("[INFO] Classifying operational friction categories ...")
    df["friction_category"] = [classify_friction(txt) for txt in df["clean_text"].tolist()]

    # Determine common overlap start month where ALL 5 banks are present
    bank_min_months = df.groupby("bank_label")["review_month_ym"].min()
    overlap_start = str(bank_min_months.max())
    overlap_end = str(df["review_month_ym"].max())
    print(f"[INFO] Common 5-bank overlap window: {overlap_start} to {overlap_end}")

    # Save compact compressed CSV for fast Review Explorer loading
    keep_cols = [
        "review_id", "bank_label", "review_month_ym", "score", "vader_compound",
        "text_sentiment", "is_mismatch", "friction_category", "app_version",
        "thumbs_up", "clean_text",
    ]
    df[keep_cols].to_csv(OUT_CLEAN_GZ, index=False, compression="gzip", encoding="utf-8")

    # Monthly rollup (bank x month)
    monthly = (
        df.groupby(["review_month_ym", "bank_label"], as_index=False)
        .agg(
            total_reviews=("review_id", "count"),
            low_star_reviews=("is_low_star", "sum"),
            mismatch_reviews=("is_mismatch", "sum"),
            avg_rating=("score", "mean"),
            avg_vader=("vader_compound", "mean"),
        )
        .sort_values(["review_month_ym", "bank_label"])
    )
    monthly["low_star_share_pct"] = (100.0 * monthly["low_star_reviews"] / monthly["total_reviews"]).round(2)
    monthly["mismatch_rate_pct"] = (100.0 * monthly["mismatch_reviews"] / monthly["total_reviews"]).round(2)
    monthly["in_overlap_window"] = monthly["review_month_ym"] >= overlap_start
    monthly.to_csv(OUT_MONTHLY, index=False, encoding="utf-8")

    # Friction rollup (bank x category)
    friction = (
        df.groupby(["bank_label", "friction_category"], as_index=False)
        .agg(
            review_count=("review_id", "count"),
            low_star_count=("is_low_star", "sum"),
            avg_rating=("score", "mean"),
            avg_vader=("vader_compound", "mean"),
            mismatch_count=("is_mismatch", "sum"),
        )
    )
    friction.to_csv(OUT_FRICTION, index=False, encoding="utf-8")

    # App version diagnostics (versions with >= 100 reviews per bank)
    ver = (
        df[df["app_version"] != "Unknown"]
        .groupby(["bank_label", "app_version"], as_index=False)
        .agg(
            review_count=("review_id", "count"),
            low_star_count=("is_low_star", "sum"),
            avg_rating=("score", "mean"),
            avg_vader=("vader_compound", "mean"),
            min_month=("review_month_ym", "min"),
            max_month=("review_month_ym", "max"),
        )
    )
    ver = ver[ver["review_count"] >= 100].copy()
    ver["low_star_share_pct"] = (100.0 * ver["low_star_count"] / ver["review_count"]).round(2)
    ver = ver.sort_values(["low_star_share_pct", "review_count"], ascending=[False, False])
    ver.to_csv(OUT_VERSIONS, index=False, encoding="utf-8")

    # Per-bank stats & statistical tests (full 100k + overlap window)
    banks = sorted(df["bank_label"].unique())
    bank_stats = []
    score_groups = []
    vader_groups = []
    for b in banks:
        sub = df[df["bank_label"] == b]
        scores = sub["score"].to_numpy(dtype=float)
        vaders = sub["vader_compound"].to_numpy(dtype=float)
        score_groups.append(scores)
        vader_groups.append(vaders)
        s_m, s_lo, s_hi = bootstrap_mean_ci(scores)
        v_m, v_lo, v_hi = bootstrap_mean_ci(vaders)
        mm_k = int(sub["is_mismatch"].sum())
        mm_n = len(sub)
        mm_lo, mm_hi = wilson_ci(mm_k, mm_n)
        low_k = int(sub["is_low_star"].sum())
        bank_stats.append({
            "bank_label": b,
            "n": mm_n,
            "mean_score": round(s_m, 4),
            "score_ci95": [round(s_lo, 4), round(s_hi, 4)],
            "mean_vader": round(v_m, 4),
            "vader_ci95": [round(v_lo, 4), round(v_hi, 4)],
            "low_star_count": low_k,
            "low_star_share_pct": round(100.0 * low_k / mm_n, 2),
            "mismatch_count": mm_k,
            "mismatch_rate_pct": round(100.0 * mm_k / mm_n, 2),
            "mismatch_ci95_pct": [round(100.0 * mm_lo, 2), round(100.0 * mm_hi, 2)],
            "min_date": sub["review_date"].min().strftime("%Y-%m-%d"),
            "max_date": sub["review_date"].max().strftime("%Y-%m-%d"),
        })

    kw_score_h = kruskal_wallis_h(score_groups)
    kw_vader_h = kruskal_wallis_h(vader_groups)
    kw_score_p = chi2_sf_df4(kw_score_h)
    kw_vader_p = chi2_sf_df4(kw_vader_h)

    # Overlap window summary (fair apples-to-apples comparison across all 5 banks)
    df_ov = df[df["review_month_ym"] >= overlap_start]
    ov_stats = []
    for b in banks:
        sub = df_ov[df_ov["bank_label"] == b]
        ov_stats.append({
            "bank_label": b,
            "n": int(len(sub)),
            "mean_score": round(float(sub["score"].mean()), 4) if len(sub) else None,
            "mean_vader": round(float(sub["vader_compound"].mean()), 4) if len(sub) else None,
            "low_star_share_pct": round(100.0 * float(sub["is_low_star"].mean()), 2) if len(sub) else None,
            "mismatch_rate_pct": round(100.0 * float(sub["is_mismatch"].mean()), 2) if len(sub) else None,
        })

    summary = {
        "dataset_rows": int(len(df)),
        "banks": len(banks),
        "overall_mean_score": round(float(df["score"].mean()), 4),
        "overall_mean_vader": round(float(df["vader_compound"].mean()), 4),
        "overall_low_star_count": int(df["is_low_star"].sum()),
        "overall_low_star_share_pct": round(100.0 * float(df["is_low_star"].mean()), 2),
        "total_candidate_mismatches": int(df["is_mismatch"].sum()),
        "overall_mismatch_rate_pct": round(100.0 * float(df["is_mismatch"].mean()), 2),
        "date_min": df["review_date"].min().strftime("%Y-%m-%d"),
        "date_max": df["review_date"].max().strftime("%Y-%m-%d"),
        "overlap_start_month": overlap_start,
        "overlap_end_month": overlap_end,
        "overlap_total_rows": int(len(df_ov)),
        "kruskal_wallis_score": {"H": round(kw_score_h, 2), "df": 4, "p_value": kw_score_p},
        "kruskal_wallis_vader": {"H": round(kw_vader_h, 2), "df": 4, "p_value": kw_vader_p},
        "bank_statistics": bank_stats,
        "overlap_bank_statistics": ov_stats,
        "runtime_seconds": round(time.time() - t0, 1),
    }
    OUT_SUMMARY.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    print(f"\n[DONE in {summary['runtime_seconds']}s]")
    print(f"  {OUT_CLEAN_GZ.name}: {OUT_CLEAN_GZ.stat().st_size:,} bytes")
    print(f"  {OUT_MONTHLY.name}: {len(monthly):,} rows")
    print(f"  {OUT_FRICTION.name}: {len(friction):,} rows")
    print(f"  {OUT_VERSIONS.name}: {len(ver):,} rows")
    print(f"  {OUT_SUMMARY.name}: written")
    print("\n=== HEADLINE 100K BENCHMARKS ===")
    for s in bank_stats:
        print(
            f"  {s['bank_label']}: rating={s['mean_score']:.2f} {s['score_ci95']} | "
            f"vader={s['mean_vader']:.3f} | low_star={s['low_star_share_pct']:.2f}% | "
            f"mismatch={s['mismatch_rate_pct']:.2f}% ({s['mismatch_count']:,})"
        )
    print(f"\nKruskal-Wallis score: H={kw_score_h:.2f}, p={kw_score_p:.2e}")
    print(f"Kruskal-Wallis VADER: H={kw_vader_h:.2f}, p={kw_vader_p:.2e}")


if __name__ == "__main__":
    main()
