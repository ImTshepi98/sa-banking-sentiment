"""Generate three publication-grade 100k charts in the unified Navy/Teal/Slate palette.

Outputs:
    docs/images/14-100k-cohort-benchmarks.png
    docs/images/15-100k-overlap-trends.png
    docs/images/16-100k-friction-and-releases.png
"""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data" / "processed"
REPORTS_DIR = PROJECT_ROOT / "reports"
IMAGES_DIR = PROJECT_ROOT / "docs" / "images"
IMAGES_DIR.mkdir(parents=True, exist_ok=True)

NAVY = "#0A1F33"
TEAL = "#1C7C8C"
SLATE_MID = "#476B84"
SLATE = "#64748B"
SLATE_LIGHT = "#94A3B8"
GRID = "#E2E8F0"
CANVAS = "#F5F7FA"
WHITE = "#FFFFFF"

BANK_COLORS = {
    "Bank E": NAVY,
    "Bank A": TEAL,
    "Bank B": SLATE_MID,
    "Bank C": SLATE,
    "Bank D": SLATE_LIGHT,
}

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "axes.edgecolor": "#CBD5E1",
    "axes.linewidth": 0.8,
})


def build_chart_14(summary: dict) -> Path:
    stats = sorted(summary["bank_statistics"], key=lambda r: r["mean_score"], reverse=True)
    labels = [r["bank_label"] for r in stats]
    ratings = [r["mean_score"] for r in stats]
    err_lo = [r["mean_score"] - r["score_ci95"][0] for r in stats]
    err_hi = [r["score_ci95"][1] - r["mean_score"] for r in stats]
    low_pct = [r["low_star_share_pct"] for r in stats]
    mm_pct = [r["mismatch_rate_pct"] for r in stats]
    colors = [BANK_COLORS[b] for b in labels]

    fig, axes = plt.subplots(1, 3, figsize=(13.6, 4.4), dpi=160)
    fig.patch.set_facecolor(CANVAS)

    # Panel 1: Avg Star Rating (95% CI)
    ax = axes[0]
    ax.set_facecolor(WHITE)
    y = np.arange(len(labels))
    ax.barh(y, ratings, color=colors, height=0.58)
    ax.errorbar(ratings, y, xerr=[err_lo, err_hi], fmt="none", ecolor=NAVY, elinewidth=1.4, capsize=3)
    ax.axvline(4.5, color=TEAL, linestyle="--", linewidth=1.3, label="Launch target (4.50)")
    for i, v in enumerate(ratings):
        ax.text(v + 0.06, i, f"{v:.2f}", va="center", fontsize=9.5, fontweight="bold", color=NAVY)
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=10, fontweight="bold", color=NAVY)
    ax.invert_yaxis()
    ax.set_xlim(0, 5.35)
    ax.set_title("Avg Star Rating (95% Bootstrap CI)", fontsize=10.5, fontweight="bold", color=NAVY, pad=10)
    ax.grid(axis="x", color=GRID, linestyle="-", linewidth=0.6)
    ax.set_axisbelow(True)
    ax.legend(loc="lower right", fontsize=8, frameon=True, facecolor=WHITE)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    # Panel 2: Low-Star Share (<= 2 stars)
    ax = axes[1]
    ax.set_facecolor(WHITE)
    ax.barh(y, low_pct, color=colors, height=0.58)
    ax.axvline(10.0, color=TEAL, linestyle="--", linewidth=1.3, label="Target (<= 10%)")
    for i, v in enumerate(low_pct):
        ax.text(v + 0.6, i, f"{v:.1f}%", va="center", fontsize=9.5, fontweight="bold", color=NAVY)
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=10, color=SLATE)
    ax.invert_yaxis()
    ax.set_xlim(0, 34.5)
    ax.set_title("Low-Star Share (<= 2 Stars, %)", fontsize=10.5, fontweight="bold", color=NAVY, pad=10)
    ax.grid(axis="x", color=GRID, linestyle="-", linewidth=0.6)
    ax.set_axisbelow(True)
    ax.legend(loc="lower right", fontsize=8, frameon=True, facecolor=WHITE)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    # Panel 3: Candidate Mismatch Rate (%)
    ax = axes[2]
    ax.set_facecolor(WHITE)
    ax.barh(y, mm_pct, color=colors, height=0.58)
    ax.axvline(5.0, color=TEAL, linestyle="--", linewidth=1.3, label="Target (<= 5%)")
    for i, v in enumerate(mm_pct):
        ax.text(v + 0.2, i, f"{v:.2f}%", va="center", fontsize=9.5, fontweight="bold", color=NAVY)
    ax.set_yticks(y)
    ax.set_yticklabels(labels, fontsize=10, color=SLATE)
    ax.invert_yaxis()
    ax.set_xlim(0, 10.6)
    ax.set_title("Candidate Disagreement Rate (%)", fontsize=10.5, fontweight="bold", color=NAVY, pad=10)
    ax.grid(axis="x", color=GRID, linestyle="-", linewidth=0.6)
    ax.set_axisbelow(True)
    ax.legend(loc="lower right", fontsize=8, frameon=True, facecolor=WHITE)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)

    fig.suptitle(
        "SA Mobile Banking Benchmarks (n = 100,000 Unique Reviews, 20,000 per Cohort)",
        fontsize=12.5, fontweight="bold", color=NAVY, y=0.99,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.93])
    out = IMAGES_DIR / "14-100k-cohort-benchmarks.png"
    fig.savefig(str(out), dpi=160, bbox_inches="tight", facecolor=CANVAS)
    plt.close(fig)
    return out


def build_chart_15(monthly_df: pd.DataFrame) -> Path:
    ov = monthly_df[monthly_df["in_overlap_window"]].copy().sort_values("review_month_ym")
    months = sorted(ov["review_month_ym"].unique())
    tick_idx = list(range(0, len(months), 4))
    tick_lbls = [months[i] for i in tick_idx]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.4, 4.5), dpi=160)
    fig.patch.set_facecolor(CANVAS)

    for ax in (ax1, ax2):
        ax.set_facecolor(WHITE)
        ax.grid(axis="y", color=GRID, linewidth=0.6)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    for b in ["Bank E", "Bank A", "Bank B", "Bank C", "Bank D"]:
        sub = ov[ov["bank_label"] == b].set_index("review_month_ym").reindex(months)
        x = np.arange(len(months))
        lw = 2.3 if b in ("Bank E", "Bank A") else 1.5
        ax1.plot(x, sub["avg_rating"], label=b, color=BANK_COLORS[b], linewidth=lw)
        ax2.plot(x, sub["low_star_share_pct"], label=b, color=BANK_COLORS[b], linewidth=lw)

    ax1.axhline(4.5, color=TEAL, linestyle="--", linewidth=1.2)
    ax1.set_ylim(2.4, 5.05)
    ax1.set_xticks(tick_idx)
    ax1.set_xticklabels(tick_lbls, rotation=25, ha="right", fontsize=8.5, color=NAVY)
    ax1.set_ylabel("Avg Star Rating", fontsize=9.5, color=NAVY)
    ax1.set_title("Monthly Average Star Rating", fontsize=11, fontweight="bold", color=NAVY, pad=10)
    ax1.legend(loc="lower left", ncol=3, fontsize=8, frameon=True, facecolor=WHITE)

    ax2.axhline(10.0, color=TEAL, linestyle="--", linewidth=1.2)
    ax2.set_xticks(tick_idx)
    ax2.set_xticklabels(tick_lbls, rotation=25, ha="right", fontsize=8.5, color=NAVY)
    ax2.set_ylabel("Low-Star Share (%)", fontsize=9.5, color=NAVY)
    ax2.set_title("Monthly Low-Star Share (<= 2 Stars, %)", fontsize=11, fontweight="bold", color=NAVY, pad=10)

    fig.suptitle(
        "Fair 5-Bank Overlap Window Trends (2024-06 to 2026-12, n = 69,991 Reviews)",
        fontsize=12.5, fontweight="bold", color=NAVY, y=0.99,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.93])
    out = IMAGES_DIR / "15-100k-overlap-trends.png"
    fig.savefig(str(out), dpi=160, bbox_inches="tight", facecolor=CANVAS)
    plt.close(fig)
    return out


def build_chart_16(friction_df: pd.DataFrame, versions_df: pd.DataFrame) -> Path:
    f = friction_df[friction_df["friction_category"] != "Unclassified"]
    pivot = f.pivot_table(
        index="bank_label", columns="friction_category", values="review_count", aggfunc="sum", fill_value=0
    )
    pivot = pivot.reindex(["Bank E", "Bank A", "Bank B", "Bank C", "Bank D"])

    top_v = versions_df.head(8).copy().iloc[::-1]
    v_labels = [f"{r.bank_label}  v{r.app_version}" for r in top_v.itertuples()]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.6, 4.6), dpi=160, gridspec_kw={"width_ratios": [1.15, 1.0]})
    fig.patch.set_facecolor(CANVAS)

    # Heatmap
    data = pivot.to_numpy()
    from matplotlib.colors import LinearSegmentedColormap
    cmap = LinearSegmentedColormap.from_list("navy_teal", ["#F5F7FA", "#DCE9EE", "#78B1BF", TEAL, NAVY])
    im = ax1.imshow(data, cmap=cmap, aspect="auto")
    ax1.set_xticks(np.arange(len(pivot.columns)))
    ax1.set_xticklabels(
        [c.replace(" & ", "\n& ") for c in pivot.columns],
        fontsize=8.8, color=NAVY, fontweight="bold",
    )
    ax1.set_yticks(np.arange(len(pivot.index)))
    ax1.set_yticklabels(pivot.index, fontsize=9.8, color=NAVY, fontweight="bold")
    vmax = data.max()
    for i in range(data.shape[0]):
        for j in range(data.shape[1]):
            val = data[i, j]
            txt_col = WHITE if val > vmax * 0.55 else NAVY
            ax1.text(j, i, f"{val:,}", ha="center", va="center", fontsize=9.5, fontweight="bold", color=txt_col)
    ax1.set_title("Friction Category Counts (Excl. Unclassified)", fontsize=10.8, fontweight="bold", color=NAVY, pad=10)
    cbar = fig.colorbar(im, ax=ax1, fraction=0.04, pad=0.03)
    cbar.ax.tick_params(labelsize=8, colors=SLATE)

    # Top flagged app versions
    ax2.set_facecolor(WHITE)
    y = np.arange(len(v_labels))
    bar_cols = [NAVY if i >= len(v_labels) - 3 else TEAL for i in range(len(v_labels))]
    ax2.barh(y, top_v["low_star_share_pct"], color=bar_cols, height=0.62)
    for i, (pct, n) in enumerate(zip(top_v["low_star_share_pct"], top_v["review_count"])):
        ax2.text(pct + 1.0, i, f"{pct:.1f}% (n={n})", va="center", fontsize=8.8, fontweight="bold", color=NAVY)
    ax2.set_yticks(y)
    ax2.set_yticklabels(v_labels, fontsize=9, fontweight="bold", color=NAVY)
    ax2.set_xlim(0, 86)
    ax2.set_xlabel("Low-Star Share (<= 2 Stars, %)", fontsize=9.5, color=NAVY)
    ax2.set_title("Most Flagged App Versions (n >= 100 Reviews)", fontsize=10.8, fontweight="bold", color=NAVY, pad=10)
    ax2.grid(axis="x", color=GRID, linewidth=0.6)
    ax2.set_axisbelow(True)
    ax2.spines["top"].set_visible(False)
    ax2.spines["right"].set_visible(False)

    fig.suptitle(
        "Operational Friction & Release-Regression Diagnostics (n = 100,000 Reviews)",
        fontsize=12.5, fontweight="bold", color=NAVY, y=0.99,
    )
    plt.tight_layout(rect=[0, 0, 1, 0.93])
    out = IMAGES_DIR / "16-100k-friction-and-releases.png"
    fig.savefig(str(out), dpi=160, bbox_inches="tight", facecolor=CANVAS)
    plt.close(fig)
    return out


def main() -> None:
    summary = json.loads((REPORTS_DIR / "statistical_analysis_100k_summary.json").read_text(encoding="utf-8"))
    monthly = pd.read_csv(DATA_DIR / "dashboard_monthly_100k.csv")
    friction = pd.read_csv(DATA_DIR / "dashboard_friction_100k.csv")
    versions = pd.read_csv(DATA_DIR / "dashboard_versions_100k.csv")

    p14 = build_chart_14(summary)
    p15 = build_chart_15(monthly)
    p16 = build_chart_16(friction, versions)
    for p in (p14, p15, p16):
        print(f"[OK] {p} ({p.stat().st_size:,} bytes)")


if __name__ == "__main__":
    main()
