"""Statistical validation, Nov/Dec spike diagnostics, TF-IDF + NMF topic modelling,
manual validation sampling, and Power BI-ready export for SA Mobile Banking Benchmarking.

Uses only pandas, numpy, matplotlib, and vaderSentiment (zero scipy/sklearn required).

Outputs:
    data/processed/powerbi_reviews_export.csv
    data/processed/vader_validation_sample_200.csv
    reports/statistical_analysis_summary.json
    docs/images/13-statistical-benchmarks-ci.png
"""

from __future__ import annotations

import json
import math
import re
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from vaderSentiment.vaderSentiment import SentimentIntensityAnalyzer


PROJECT_ROOT = Path(__file__).resolve().parent.parent
CLEAN_CSV = PROJECT_ROOT / "data" / "processed" / "sa_banks_reviews_cleaned.csv"
POWERBI_CSV = PROJECT_ROOT / "data" / "processed" / "powerbi_reviews_export.csv"
VALIDATION_CSV = PROJECT_ROOT / "data" / "processed" / "vader_validation_sample_200.csv"
SUMMARY_JSON = PROJECT_ROOT / "reports" / "statistical_analysis_summary.json"
CHART_OUT = PROJECT_ROOT / "docs" / "images" / "13-statistical-benchmarks-ci.png"

SEED = 42
N_BOOT = 5000
N_PERM = 5000

STOPWORDS = {
    "the", "and", "to", "a", "i", "is", "it", "of", "for", "in", "my", "on", "not",
    "this", "app", "that", "you", "with", "be", "have", "but", "they", "are", "me",
    "so", "cant", "can't", "dont", "don't", "do", "no", "has", "was", "very", "get",
    "if", "or", "just", "im", "i'm", "all", "from", "at", "when", "even", "now",
    "it's", "its", "your", "out", "been", "up", "more", "what", "will", "about",
    "an", "as", "by", "we", "their", "them", "there", "then", "also", "like", "one",
    "use", "using", "used", "after", "only", "still", "always", "every", "time",
    "banking", "bank", "please", "good", "great", "bad", "worst", "service", "make",
    "am", "can", "had", "does", "doesn't", "doesnt", "did", "didn't", "didnt",
    "would", "could", "should", "got", "because", "too", "ve", "re", "ll", "m", "s", "t",
    "really", "keep", "keeps", "keeps", "having", "nothing", "since", "again", "back",
    "ever", "never", "need", "needs", "trying", "try", "give", "go", "going", "want",
    "new", "old", "same", "other", "why", "how", "which", "who", "over", "into",
}

FRICTION_RULES = {
    "Stability & Updates": re.compile(
        r"\b(crash|crashes|crashing|freeze|freezes|freezing|stuck|glitch|bug|bugs|"
        r"update|updated|updates|loading|slow|down|error|fail|failed|failing|open|"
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
        r"difficult|hard to|find|menu|navigation|navigate|button|screen|slow to navigate|"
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
    if not isinstance(text, str) or not text.strip():
        return "Unclassified"
    for cat, pat in FRICTION_RULES.items():
        if pat.search(text):
            return cat
    return "Unclassified"


def bootstrap_mean_ci(values: np.ndarray, n_boot: int = N_BOOT, seed: int = SEED) -> tuple[float, float, float]:
    rng = np.random.default_rng(seed)
    n = len(values)
    means = np.empty(n_boot, dtype=float)
    for i in range(n_boot):
        sample = values[rng.integers(0, n, size=n)]
        means[i] = sample.mean()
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

    # Tie correction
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


def kw_permutation_p(groups: list[np.ndarray], n_perm: int = N_PERM, seed: int = SEED) -> tuple[float, float]:
    observed = kruskal_wallis_h(groups)
    all_vals = np.concatenate(groups)
    sizes = [len(g) for g in groups]
    rng = np.random.default_rng(seed)
    exceed = 0
    for _ in range(n_perm):
        perm = rng.permutation(all_vals)
        pg = []
        s = 0
        for sz in sizes:
            pg.append(perm[s : s + sz])
            s += sz
        if kruskal_wallis_h(pg) >= observed - 1e-12:
            exceed += 1
    p_val = (exceed + 1) / (n_perm + 1)
    return observed, float(p_val)


def chi2_indep_stat(table: np.ndarray) -> float:
    row_sums = table.sum(axis=1, keepdims=True)
    col_sums = table.sum(axis=0, keepdims=True)
    total = table.sum()
    expected = row_sums @ col_sums / total
    mask = expected > 0
    return float(np.sum(((table[mask] - expected[mask]) ** 2) / expected[mask]))


def tfidf_nmf_topics(texts: list[str], n_topics: int = 5, top_words: int = 8, max_features: int = 600):
    tokenized = []
    df_counts: dict[str, int] = {}
    for t in texts:
        toks = [w for w in re.findall(r"[a-z]{3,}", str(t).lower()) if w not in STOPWORDS]
        tokenized.append(toks)
        for w in set(toks):
            df_counts[w] = df_counts.get(w, 0) + 1

    # Filter rare terms (min_df = 4) and take top max_features by document frequency
    vocab_items = [(w, c) for w, c in df_counts.items() if c >= 4]
    vocab_items.sort(key=lambda x: x[1], reverse=True)
    vocab = [w for w, _ in vocab_items[:max_features]]
    w2i = {w: i for i, w in enumerate(vocab)}

    n_docs = len(tokenized)
    n_terms = len(vocab)
    if n_docs < 10 or n_terms < 10:
        return []

    X = np.zeros((n_docs, n_terms), dtype=float)
    for di, toks in enumerate(tokenized):
        for w in toks:
            j = w2i.get(w)
            if j is not None:
                X[di, j] += 1.0

    # TF-IDF weighting + L2 row normalization
    idf = np.log((1 + n_docs) / (1 + np.count_nonzero(X, axis=0))) + 1.0
    X = X * idf
    norms = np.linalg.norm(X, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    X = X / norms

    # Multiplicative-update NMF
    rng = np.random.default_rng(SEED)
    W = np.abs(rng.normal(0.1, 0.05, size=(n_docs, n_topics))) + 1e-3
    H = np.abs(rng.normal(0.1, 0.05, size=(n_topics, n_terms))) + 1e-3
    eps = 1e-9
    for _ in range(120):
        H *= (W.T @ X) / (W.T @ W @ H + eps)
        W *= (X @ H.T) / (W @ H @ H.T + eps)

    dom_topic = np.argmax(W, axis=1)
    topics = []
    for k in range(n_topics):
        top_idx = np.argsort(H[k])[::-1][:top_words]
        terms = [vocab[j] for j in top_idx]
        count = int(np.sum(dom_topic == k))
        topics.append({"topic_id": k + 1, "doc_count": count, "top_terms": terms})
    return topics


def main() -> None:
    df = pd.read_csv(CLEAN_CSV)
    df["clean_text"] = df["clean_text"].fillna("")
    df["review_month_ym"] = pd.to_datetime(df["review_month"]).dt.strftime("%Y-%m")

    # Compute VADER polarity + candidate rating-text disagreements
    analyzer = SentimentIntensityAnalyzer()
    df["vader_compound"] = df["clean_text"].apply(
        lambda t: analyzer.polarity_scores(t)["compound"] if str(t).strip() else 0.0
    )
    df["text_sentiment"] = df["vader_compound"].apply(classify_text_sentiment)
    df["is_mismatch"] = (
        ((df["score"] >= 4) & (df["text_sentiment"] == "Negative"))
        | ((df["score"] <= 2) & (df["text_sentiment"] == "Positive"))
    )
    df["friction_category"] = df["clean_text"].apply(classify_friction)

    # Save Power BI-ready flat export
    export_cols = [
        "review_id", "bank_label", "review_date", "review_month_ym", "score",
        "star_sentiment", "vader_compound", "text_sentiment", "is_mismatch",
        "friction_category", "thumbs_up", "word_count", "clean_text",
    ]
    df[export_cols].to_csv(POWERBI_CSV, index=False, encoding="utf-8")

    # 1. Per-bank bootstrap 95% CIs for star rating & VADER, Wilson 95% CI for mismatch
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
        s_mean, s_lo, s_hi = bootstrap_mean_ci(scores)
        v_mean, v_lo, v_hi = bootstrap_mean_ci(vaders)
        mm_k = int(sub["is_mismatch"].sum())
        mm_n = len(sub)
        mm_lo, mm_hi = wilson_ci(mm_k, mm_n)
        bank_stats.append({
            "bank_label": b,
            "n": mm_n,
            "mean_score": round(s_mean, 4),
            "score_ci95": [round(s_lo, 4), round(s_hi, 4)],
            "mean_vader": round(v_mean, 4),
            "vader_ci95": [round(v_lo, 4), round(v_hi, 4)],
            "mismatch_count": mm_k,
            "mismatch_rate_pct": round(100.0 * mm_k / mm_n, 2),
            "mismatch_ci95_pct": [round(100.0 * mm_lo, 2), round(100.0 * mm_hi, 2)],
        })

    # 2. Kruskal-Wallis non-parametric tests (permutation p-value, 5,000 perms)
    kw_score_h, kw_score_p = kw_permutation_p(score_groups)
    kw_vader_h, kw_vader_p = kw_permutation_p(vader_groups)

    # 3. Monthly spike diagnostic (total volume vs low-star count vs low-star share vs bank mix)
    monthly_rows = []
    for ym, grp in df.groupby("review_month_ym"):
        n_total = len(grp)
        n_low = int((grp["score"] <= 2).sum())
        share_low = round(100.0 * n_low / n_total, 2)
        bank_mix = grp["bank_label"].value_counts().sort_index().to_dict()
        monthly_rows.append({
            "month": ym,
            "total_reviews": n_total,
            "low_star_reviews": n_low,
            "low_star_share_pct": share_low,
            "avg_score": round(float(grp["score"].mean()), 3),
            "avg_vader": round(float(grp["vader_compound"].mean()), 3),
            "bank_mix": {k: int(v) for k, v in bank_mix.items()},
        })

    # 4. TF-IDF + NMF topic modelling on low-star reviews (score <= 2) with text
    neg_texts = df.loc[(df["score"] <= 2) & (df["clean_text"].str.len() > 10), "clean_text"].tolist()
    topics = tfidf_nmf_topics(neg_texts, n_topics=5, top_words=8)

    # 5. Stratified 200-row manual validation sample (40 per bank, oversampling mismatches)
    rng = np.random.default_rng(SEED)
    val_parts = []
    for b in banks:
        sub = df[df["bank_label"] == b]
        mm = sub[sub["is_mismatch"]]
        non_mm = sub[~sub["is_mismatch"]]
        take_mm = min(15, len(mm))
        take_non = 40 - take_mm
        val_parts.append(mm.sample(n=take_mm, random_state=SEED))
        val_parts.append(non_mm.sample(n=take_non, random_state=SEED))
    val_df = pd.concat(val_parts, ignore_index=True).sample(frac=1.0, random_state=SEED)
    val_df_out = val_df[
        ["review_id", "bank_label", "score", "vader_compound", "text_sentiment", "is_mismatch", "clean_text"]
    ].copy()
    val_df_out["manual_label"] = ""
    val_df_out["notes"] = ""
    val_df_out.to_csv(VALIDATION_CSV, index=False, encoding="utf-8")

    # Save JSON summary
    summary = {
        "dataset_rows": int(len(df)),
        "total_candidate_mismatches": int(df["is_mismatch"].sum()),
        "kruskal_wallis_score": {"H": round(kw_score_h, 3), "perm_p_value": round(kw_score_p, 5), "n_perm": N_PERM},
        "kruskal_wallis_vader": {"H": round(kw_vader_h, 3), "perm_p_value": round(kw_vader_p, 5), "n_perm": N_PERM},
        "bank_statistics": bank_stats,
        "monthly_spike_diagnostics": monthly_rows,
        "nmf_topics_low_star": topics,
        "low_star_docs_modeled": len(neg_texts),
    }
    SUMMARY_JSON.parent.mkdir(parents=True, exist_ok=True)
    SUMMARY_JSON.write_text(json.dumps(summary, indent=2), encoding="utf-8")

    # 6. Render publication-grade 2-panel chart: docs/images/13-statistical-benchmarks-ci.png
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(13.2, 4.9), dpi=160)
    fig.patch.set_facecolor("#F8FAFC")

    # Panel A: Mean star rating with 95% bootstrap CI
    labels = [r["bank_label"] for r in bank_stats]
    means = [r["mean_score"] for r in bank_stats]
    err_lo = [r["mean_score"] - r["score_ci95"][0] for r in bank_stats]
    err_hi = [r["score_ci95"][1] - r["mean_score"] for r in bank_stats]
    colors = ["#15803D" if b == "Bank A" else "#C2410C" if b == "Bank D" else "#1B6B7A" for b in labels]

    y_pos = np.arange(len(labels))
    ax1.set_facecolor("#FFFFFF")
    ax1.errorbar(means, y_pos, xerr=[err_lo, err_hi], fmt="o", markersize=8, capsize=5,
                 elinewidth=2.2, color="#0F2942", ecolor="#1B6B7A", zorder=3)
    for i, (m, c) in enumerate(zip(means, colors)):
        ax1.scatter([m], [i], s=95, color=c, zorder=4)
        ax1.text(m, i - 0.28, f"{m:.2f}", ha="center", va="bottom", fontsize=9.5, fontweight="bold", color="#0F2942")
    ax1.set_yticks(y_pos)
    ax1.set_yticklabels(labels, fontsize=10, fontweight="bold", color="#1E293B")
    ax1.invert_yaxis()
    ax1.set_xlim(3.25, 4.55)
    ax1.set_xlabel("Mean Star Rating (with 95% Bootstrap CI)", fontsize=10, color="#1E293B")
    ax1.set_title(
        f"Star Rating Benchmarks (Kruskal-Wallis H={kw_score_h:.2f}, p={kw_score_p:.4f})",
        fontsize=11, fontweight="bold", color="#0F2942", pad=10,
    )
    ax1.grid(axis="x", linestyle="--", alpha=0.35, color="#94A3B8")
    for sp in ("top", "right"):
        ax1.spines[sp].set_visible(False)

    # Panel B: Monthly Total Volume vs Low-Star Count & Share %
    months = [r["month"] for r in monthly_rows]
    totals = [r["total_reviews"] for r in monthly_rows]
    lows = [r["low_star_reviews"] for r in monthly_rows]
    shares = [r["low_star_share_pct"] for r in monthly_rows]
    x = np.arange(len(months))

    ax2.set_facecolor("#FFFFFF")
    w = 0.36
    b1 = ax2.bar(x - w / 2, totals, width=w, color="#CBD5E1", edgecolor="#94A3B8", label="Total Reviews")
    b2 = ax2.bar(x + w / 2, lows, width=w, color="#C2410C", label="Low-Star (<=2 Stars)")
    for rect in b1:
        h = rect.get_height()
        ax2.text(rect.get_x() + rect.get_width() / 2, h + 15, f"{int(h)}", ha="center", va="bottom", fontsize=8.5, color="#334155")
    for rect in b2:
        h = rect.get_height()
        ax2.text(rect.get_x() + rect.get_width() / 2, h + 15, f"{int(h)}", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color="#C2410C")

    ax2_t = ax2.twinx()
    ax2_t.plot(x, shares, color="#0F2942", marker="o", linewidth=2.2, markersize=6, label="Low-Star Share (%)")
    for xi, sh in zip(x, shares):
        ax2_t.text(xi, sh + 1.8, f"{sh:.1f}%", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color="#0F2942")
    ax2_t.set_ylim(0, max(shares) * 1.45 if shares else 50)
    ax2_t.set_ylabel("Low-Star Share (%)", fontsize=10, color="#0F2942")
    ax2_t.spines["top"].set_visible(False)

    ax2.set_xticks(x)
    ax2.set_xticklabels(months, fontsize=10, fontweight="bold", color="#1E293B")
    ax2.set_ylabel("Review Count", fontsize=10, color="#1E293B")
    ax2.set_title("Monthly Total Volume vs. Low-Star Count & Share", fontsize=11, fontweight="bold", color="#0F2942", pad=10)
    ax2.grid(axis="y", linestyle="--", alpha=0.3, color="#94A3B8")
    ax2.spines["top"].set_visible(False)

    handles1, labels1 = ax2.get_legend_handles_labels()
    handles2, labels2 = ax2_t.get_legend_handles_labels()
    ax2.legend(handles1 + handles2, labels1 + labels2, loc="upper left", frameon=True, facecolor="#FFFFFF", fontsize=8.5)

    plt.tight_layout(pad=1.8)
    CHART_OUT.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(str(CHART_OUT), dpi=160, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig)

    print(json.dumps(summary, indent=2))
    print(f"\n[OK] Saved: {POWERBI_CSV}")
    print(f"[OK] Saved: {VALIDATION_CSV}")
    print(f"[OK] Saved: {SUMMARY_JSON}")
    print(f"[OK] Saved: {CHART_OUT}")


if __name__ == "__main__":
    main()
