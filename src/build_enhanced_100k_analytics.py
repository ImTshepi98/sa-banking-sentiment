"""Enhanced 100k analytics, pairwise post-hoc tests, co-occurrence matrix,
payday seasonality, example review extraction, and 4 publication PNG charts.

Outputs:
    data/processed/dashboard_rating_tone_matrix_100k.csv
    data/processed/dashboard_cooccurrence_100k.csv
    data/processed/dashboard_payday_100k.csv
    reports/pairwise_posthoc_100k.json
    reports/example_reviews_100k.json
    docs/images/17-100k-diverging-ratings.png
    docs/images/18-100k-rating-vs-tone-matrix.png
    docs/images/19-100k-slope-2500-vs-100k.png
    docs/images/20-100k-complaint-cooccurrence.png
"""

from __future__ import annotations

import itertools
import json
import math
import re
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap


PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_100K = PROJECT_ROOT / "data" / "raw" / "sa_banks_reviews_100k_raw.csv"
CLEAN_GZ = PROJECT_ROOT / "data" / "processed" / "sa_banks_reviews_100k_cleaned.csv.gz"
DATA_DIR = PROJECT_ROOT / "data" / "processed"
REPORTS_DIR = PROJECT_ROOT / "reports"
IMAGES_DIR = PROJECT_ROOT / "docs" / "images"

# Cohesive premium banking palette
NAVY = "#142D4E"
COBALT = "#2463B5"
TEAL = "#087F8C"
VIOLET = "#7653A6"
AMBER = "#A66A12"
SLATE = "#526A83"
RUST = "#9E3B33"
RUST_SOFT = "#C97A40"
MIST = "#B8C7D6"
BLUE_SOFT = "#5291C4"
CANVAS = "#F4F7FB"
WHITE = "#FFFFFF"
GRID = "#E6ECF3"

BANK_COLORS = {
    "Bank E": NAVY,
    "Bank A": COBALT,
    "Bank B": VIOLET,
    "Bank C": SLATE,
    "Bank D": AMBER,
}

# Strict complaint-only regexes (excludes positive words like "simple" / "user friendly")
NEG_PATTERNS = {
    "Stability & Updates": re.compile(
        r"\b(crash|crashes|crashing|freeze|freezes|freezing|stuck|glitch|bug|bugs|"
        r"update|updated|updates|updating|loading|slow|down|error|fail|failed|failing|"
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
        r"\b(notification|notifications|notify|alert|alerts|sms|push|popup|pop up|"
        r"spam|promo|promotional|advert|ads|marketing|offers|calls)\b",
        re.I,
    ),
    "Ease of Use (Negative)": re.compile(
        r"\b(confusing|complicated|cluttered|difficult|hard to|frustrating|unfriendly|"
        r"not user friendly|annoying|too many steps|bad design|terrible layout|cannot find)\b",
        re.I,
    ),
}

# Brand-name redaction for safe public display of example snippets
BRAND_REDACT_RE = re.compile(
    r"\b(fnb|first national bank|capitec|standard bank|sbg|nedbank|absa|barclays|tymebank|discovery bank)\b",
    re.I,
)


def mann_whitney_u_test(x: np.ndarray, y: np.ndarray) -> dict:
    """Tie-corrected normal-approximation Mann-Whitney U test + rank-biserial effect size."""
    n1, n2 = len(x), len(y)
    combined = np.concatenate([x, y])
    ranks = pd.Series(combined).rank(method="average").to_numpy()
    r1 = ranks[:n1].sum()
    u1 = r1 - n1 * (n1 + 1) / 2.0
    mu = n1 * n2 / 2.0

    # Tie correction
    _, counts = np.unique(combined, return_counts=True)
    n_tot = n1 + n2
    tie_term = np.sum(counts**3 - counts) / (n_tot * (n_tot - 1))
    var = (n1 * n2 / 12.0) * ((n_tot + 1) - tie_term)
    z = (u1 - mu) / math.sqrt(var) if var > 0 else 0.0
    p_two = math.erfc(abs(z) / math.sqrt(2.0))
    # Rank-biserial correlation: positive means x > y
    r_rb = (2.0 * u1) / (n1 * n2) - 1.0
    return {
        "U": round(float(u1), 1),
        "z": round(float(z), 3),
        "p_raw": float(p_two),
        "rank_biserial_r": round(float(r_rb), 4),
    }


def holm_bonferroni(pairs: list[dict]) -> list[dict]:
    m = len(pairs)
    order = sorted(range(m), key=lambda i: pairs[i]["p_raw"])
    running_max = 0.0
    for rank_i, idx in enumerate(order):
        adj = min(1.0, pairs[idx]["p_raw"] * (m - rank_i))
        running_max = max(running_max, adj)
        pairs[idx]["p_holm"] = float(running_max)
        pairs[idx]["significant_005"] = bool(running_max < 0.05)
    return pairs


def main() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)

    df = pd.read_csv(CLEAN_GZ)
    raw = pd.read_csv(RAW_100K, usecols=["review_id", "review_date"])
    raw["review_date"] = pd.to_datetime(raw["review_date"], errors="coerce")
    df = df.merge(raw, on="review_id", how="left")
    df["clean_text"] = df["clean_text"].fillna("").astype(str)
    df["is_mismatch"] = df["is_mismatch"].astype(bool)

    summary = json.loads((REPORTS_DIR / "statistical_analysis_100k_summary.json").read_text(encoding="utf-8"))

    # 1. Pairwise Mann-Whitney U post-hoc tests (star ratings across all 10 bank pairs)
    banks = sorted(df["bank_label"].unique())
    pairs = []
    for a, b in itertools.combinations(banks, 2):
        xa = df.loc[df["bank_label"] == a, "score"].to_numpy(dtype=float)
        xb = df.loc[df["bank_label"] == b, "score"].to_numpy(dtype=float)
        res = mann_whitney_u_test(xa, xb)
        res["pair"] = f"{a} vs {b}"
        res["mean_diff"] = round(float(xa.mean() - xb.mean()), 4)
        pairs.append(res)
    pairs = holm_bonferroni(pairs)
    pairs.sort(key=lambda r: abs(r["rank_biserial_r"]), reverse=True)
    (REPORTS_DIR / "pairwise_posthoc_100k.json").write_text(json.dumps(pairs, indent=2), encoding="utf-8")
    print("[OK] Pairwise Mann-Whitney U tests saved (10 pairs, Holm-Bonferroni corrected)")

    # 2. 5 x 3 Rating vs Written Tone Matrix
    matrix = (
        df.groupby(["score", "text_sentiment"], as_index=False)
        .size()
        .rename(columns={"size": "review_count"})
    )
    matrix.to_csv(DATA_DIR / "dashboard_rating_tone_matrix_100k.csv", index=False)

    # 3. Multi-label complaint co-occurrence matrix (negative reviews: score <= 2)
    neg_df = df[df["score"] <= 2].copy()
    cats = list(NEG_PATTERNS.keys())
    mat = np.zeros((len(neg_df), len(cats)), dtype=int)
    texts = neg_df["clean_text"].tolist()
    for j, cat in enumerate(cats):
        pat = NEG_PATTERNS[cat]
        mat[:, j] = [1 if pat.search(txt) else 0 for txt in texts]
    cooc = mat.T @ mat
    cooc_df = pd.DataFrame(cooc, index=cats, columns=cats)
    cooc_df.to_csv(DATA_DIR / "dashboard_cooccurrence_100k.csv")

    # 4. Day-of-month payday / month-end seasonality rollup
    df["day_of_month"] = df["review_date"].dt.day
    payday = (
        df.dropna(subset=["day_of_month"])
        .groupby("day_of_month", as_index=False)
        .agg(
            total_reviews=("review_id", "count"),
            low_star_reviews=("score", lambda s: int((s <= 2).sum())),
        )
    )
    payday["day_of_month"] = payday["day_of_month"].astype(int)
    payday["low_star_share_pct"] = (100.0 * payday["low_star_reviews"] / payday["total_reviews"]).round(2)
    payday.to_csv(DATA_DIR / "dashboard_payday_100k.csv", index=False)

    # 5. Extract 3 safe, anonymised real example review snippets
    def pick_snippet(sub: pd.DataFrame, sort_col: str, asc: bool) -> dict:
        cand = sub[(sub["clean_text"].str.len().between(45, 220))].sort_values(sort_col, ascending=asc)
        row = cand.iloc[0]
        safe_txt = BRAND_REDACT_RE.sub("[bank]", row["clean_text"]).strip()
        return {
            "bank_label": str(row["bank_label"]),
            "score": int(row["score"]),
            "vader_compound": round(float(row["vader_compound"]), 3),
            "review_month_ym": str(row["review_month_ym"]),
            "thumbs_up": int(row["thumbs_up"]),
            "app_version": str(row["app_version"]),
            "text": safe_txt,
        }

    examples = {
        "hidden_bug": pick_snippet(df[df["is_mismatch"] & (df["score"] >= 4)], "vader_compound", True),
        "positive_low_star": pick_snippet(df[df["is_mismatch"] & (df["score"] <= 2)], "vader_compound", False),
        "clear_stability": pick_snippet(
            df[(df["score"] == 1) & (df["friction_category"] == "Stability & Updates")],
            "thumbs_up", False,
        ),
    }
    (REPORTS_DIR / "example_reviews_100k.json").write_text(json.dumps(examples, indent=2), encoding="utf-8")

    # ------------------------------------------------------------------
    # CHART 17: Diverging Stacked Bar Chart (centred on 3 stars)
    # ------------------------------------------------------------------
    order = ["Bank E", "Bank A", "Bank B", "Bank C", "Bank D"]
    pct = pd.crosstab(df["bank_label"], df["score"], normalize="index").mul(100).reindex(order)

    fig, ax = plt.subplots(figsize=(11.2, 4.4), dpi=160)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(WHITE)
    y = np.arange(len(order))

    # Centre 3-star neutral bar around 0
    s1, s2, s3, s4, s5 = pct[1], pct[2], pct[3], pct[4], pct[5]
    ax.barh(y, -s3 / 2, color=MIST, height=0.58, label="3 stars (neutral)")
    ax.barh(y, s3 / 2, color=MIST, height=0.58)
    ax.barh(y, -s2, left=-s3 / 2, color=RUST_SOFT, height=0.58, label="2 stars")
    ax.barh(y, -s1, left=-(s3 / 2 + s2), color=RUST, height=0.58, label="1 star")
    ax.barh(y, s4, left=s3 / 2, color=BLUE_SOFT, height=0.58, label="4 stars")
    ax.barh(y, s5, left=s3 / 2 + s4, color=NAVY, height=0.58, label="5 stars")

    for i, b in enumerate(order):
        neg_tot = s1.iloc[i] + s2.iloc[i]
        pos_tot = s4.iloc[i] + s5.iloc[i]
        ax.text(-(s3.iloc[i] / 2 + neg_tot) - 2.0, i, f"{neg_tot:.1f}%", va="center", ha="right", fontsize=9.5, fontweight="bold", color=RUST)
        ax.text((s3.iloc[i] / 2 + pos_tot) + 2.0, i, f"{pos_tot:.1f}%", va="center", ha="left", fontsize=9.5, fontweight="bold", color=NAVY)

    ax.axvline(0, color=NAVY, linewidth=1.2, linestyle="-")
    ax.set_yticks(y)
    ax.set_yticklabels(order, fontsize=10.5, fontweight="bold", color=NAVY)
    ax.invert_yaxis()
    ax.set_xlim(-42, 108)
    ax.set_xlabel("← Negative Ratings (1 to 2 stars)   |   Positive Ratings (4 to 5 stars) →", fontsize=10, color=NAVY)
    ax.set_title("Rating Polarisation Across 100,000 Reviews (Diverging Bar Centred on 3 Stars)", fontsize=12.5, fontweight="bold", color=NAVY, pad=12)
    ax.grid(axis="x", color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, -0.25), ncol=5, frameon=False, fontsize=9)
    plt.tight_layout()
    fig.savefig(IMAGES_DIR / "17-100k-diverging-ratings.png", dpi=160, bbox_inches="tight", facecolor=CANVAS)
    plt.close(fig)

    # ------------------------------------------------------------------
    # CHART 18: 5x3 Star Rating vs Written Tone Matrix
    # ------------------------------------------------------------------
    piv = matrix.pivot(index="score", columns="text_sentiment", values="review_count").reindex(
        index=[5, 4, 3, 2, 1], columns=["Negative", "Neutral", "Positive"], fill_value=0
    )
    arr = piv.to_numpy()
    fig, ax = plt.subplots(figsize=(8.6, 4.6), dpi=160)
    fig.patch.set_facecolor(CANVAS)
    cmap = LinearSegmentedColormap.from_list("navy_cobalt", ["#F4F7FB", "#D6E6F2", "#8BB9D8", COBALT, NAVY])
    im = ax.imshow(arr, cmap=cmap, aspect="auto")
    ax.set_xticks(np.arange(3))
    ax.set_xticklabels(["Negative Tone", "Neutral Tone", "Positive Tone"], fontsize=10, fontweight="bold", color=NAVY)
    ax.set_yticks(np.arange(5))
    ax.set_yticklabels(["5 stars", "4 stars", "3 stars", "2 stars", "1 star"], fontsize=10, fontweight="bold", color=NAVY)
    vmax = arr.max()
    for i, sc in enumerate([5, 4, 3, 2, 1]):
        for j, sent in enumerate(["Negative", "Neutral", "Positive"]):
            val = arr[i, j]
            is_mm = (sc >= 4 and sent == "Negative") or (sc <= 2 and sent == "Positive")
            txt = f"{val:,}\n({100*val/100_000:.1f}%)" + ("\n[Mismatch]" if is_mm else "")
            col = WHITE if val > vmax * 0.52 else NAVY
            ax.text(j, i, txt, ha="center", va="center", fontsize=8.8, fontweight="bold" if is_mm else "normal", color=col)
            if is_mm:
                rect = plt.Rectangle((j - 0.48, i - 0.48), 0.96, 0.96, fill=False, edgecolor=AMBER, linewidth=2.2, linestyle="--")
                ax.add_patch(rect)
    ax.set_title("Star Rating vs. Written Review Tone (n = 100,000; 6,522 Flagged Mismatches)", fontsize=11.5, fontweight="bold", color=NAVY, pad=12)
    plt.tight_layout()
    fig.savefig(IMAGES_DIR / "18-100k-rating-vs-tone-matrix.png", dpi=160, bbox_inches="tight", facecolor=CANVAS)
    plt.close(fig)

    # ------------------------------------------------------------------
    # CHART 19: Slope Chart (2,500 Snapshot -> 100k Full -> Recent Overlap)
    # ------------------------------------------------------------------
    snap_2500 = {"Bank A": 4.22, "Bank E": 4.13, "Bank B": 4.08, "Bank C": 4.01, "Bank D": 3.55}
    full_100k = {r["bank_label"]: r["mean_score"] for r in summary["bank_statistics"]}
    ov_stats = {r["bank_label"]: r["mean_score"] for r in summary["overlap_bank_statistics"]}

    fig, ax = plt.subplots(figsize=(10.2, 4.9), dpi=160)
    fig.patch.set_facecolor(CANVAS)
    ax.set_facecolor(WHITE)
    xs = [0, 1, 2]
    for b in ["Bank E", "Bank A", "Bank B", "Bank C", "Bank D"]:
        ys = [snap_2500[b], full_100k[b], ov_stats[b]]
        lw = 3.0 if b in ("Bank E", "Bank A") else 2.0
        ax.plot(xs, ys, marker="o", markersize=8, linewidth=lw, color=BANK_COLORS[b])
        ax.text(-0.07, ys[0], f"{b}  {ys[0]:.2f}", ha="right", va="center", fontsize=9.2, fontweight="bold", color=BANK_COLORS[b])
        ax.text(2.07, ys[2], f"{ys[2]:.2f}  {b}", ha="left", va="center", fontsize=9.2, fontweight="bold", color=BANK_COLORS[b])

    ax.axhline(4.5, color=TEAL, linestyle="--", linewidth=1.2, alpha=0.8)
    ax.text(1.0, 4.53, "Proposed target (4.50)", ha="center", va="bottom", fontsize=8.5, color=TEAL, fontweight="bold")
    ax.set_xticks(xs)
    ax.set_xticklabels(["Initial Snapshot\n(n = 2,500)", "Full Dataset\n(n = 100,000)", "Recent Overlap\n(2024-06 to 2026-12)"], fontsize=10, fontweight="bold", color=NAVY)
    ax.set_xlim(-0.48, 2.48)
    ax.set_ylim(3.40, 4.78)
    ax.set_ylabel("Average Star Rating", fontsize=10, color=NAVY)
    ax.set_title("Why Sample Size Matters: Bank Rankings Shift From 2,500 to 100,000 Reviews", fontsize=12, fontweight="bold", color=NAVY, pad=12)
    ax.grid(axis="y", color=GRID, linewidth=0.6)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.tight_layout()
    fig.savefig(IMAGES_DIR / "19-100k-slope-2500-vs-100k.png", dpi=160, bbox_inches="tight", facecolor=CANVAS)
    plt.close(fig)

    # ------------------------------------------------------------------
    # CHART 20: Multi-Label Negative Complaint Co-Occurrence Heatmap
    # ------------------------------------------------------------------
    short_cats = ["Stability &\nUpdates", "Cards &\nSecurity", "Notifications &\nMarketing", "Ease of Use\n(Negative)"]
    c_arr = cooc_df.to_numpy()
    fig, ax = plt.subplots(figsize=(8.6, 4.6), dpi=160)
    fig.patch.set_facecolor(CANVAS)
    im = ax.imshow(c_arr, cmap=cmap, aspect="auto")
    ax.set_xticks(np.arange(len(short_cats)))
    ax.set_xticklabels(short_cats, fontsize=9.2, fontweight="bold", color=NAVY)
    ax.set_yticks(np.arange(len(short_cats)))
    ax.set_yticklabels(short_cats, fontsize=9.2, fontweight="bold", color=NAVY)
    cmax = c_arr.max()
    for i in range(c_arr.shape[0]):
        for j in range(c_arr.shape[1]):
            v = c_arr[i, j]
            ax.text(j, i, f"{v:,}", ha="center", va="center", fontsize=9.5, fontweight="bold",
                    color=WHITE if v > cmax * 0.52 else NAVY)
    ax.set_title("Overlapping Complaints Inside 1- and 2-Star Reviews (Diagonal = Total)", fontsize=11.5, fontweight="bold", color=NAVY, pad=12)
    plt.tight_layout()
    fig.savefig(IMAGES_DIR / "20-100k-complaint-cooccurrence.png", dpi=160, bbox_inches="tight", facecolor=CANVAS)
    plt.close(fig)

    print("[OK] Saved charts 17, 18, 19, 20 to docs/images/")
    print("\n=== TOP CO-OCCURRING NEGATIVE PAIRS ===")
    for i in range(len(cats)):
        for j in range(i + 1, len(cats)):
            print(f"  {cats[i]} + {cats[j]}: {c_arr[i, j]:,}")


if __name__ == "__main__":
    main()
