"""Evaluate VADER sentiment predictions against manually labelled reviews.

Instructions:
    1. Open data/processed/vader_validation_sample_200.csv.
    2. Fill in the `manual_label` column with one of: Positive, Neutral, Negative.
    3. Run: python src/evaluate_vader_validation.py
"""

from pathlib import Path
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent
VALIDATION_CSV = PROJECT_ROOT / "data" / "processed" / "vader_validation_sample_200.csv"
LABELS = ["Positive", "Neutral", "Negative"]


def main() -> None:
    df = pd.read_csv(VALIDATION_CSV)
    df["manual_label"] = df["manual_label"].fillna("").astype(str).str.strip().str.title()
    labelled = df[df["manual_label"].isin(LABELS)].copy()

    if labelled.empty:
        print(
            f"[INFO] No completed labels found yet in {VALIDATION_CSV}.\n"
            "Fill the `manual_label` column with Positive, Neutral, or Negative and re-run."
        )
        return

    y_true = labelled["manual_label"]
    y_pred = labelled["text_sentiment"].astype(str).str.strip().str.title()
    acc = (y_true == y_pred).mean()

    print(f"Evaluated {len(labelled)} manually labelled reviews")
    print(f"Overall Accuracy: {acc:.2%}\n")
    print(f"{'Class':<12} {'Precision':>10} {'Recall':>10} {'F1-Score':>10} {'Support':>10}")

    f1s = []
    weights = []
    for cls in LABELS:
        tp = int(((y_true == cls) & (y_pred == cls)).sum())
        fp = int(((y_true != cls) & (y_pred == cls)).sum())
        fn = int(((y_true == cls) & (y_pred != cls)).sum())
        support = int((y_true == cls).sum())
        prec = tp / (tp + fp) if (tp + fp) else 0.0
        rec = tp / (tp + fn) if (tp + fn) else 0.0
        f1 = (2 * prec * rec / (prec + rec)) if (prec + rec) else 0.0
        f1s.append(f1)
        weights.append(support)
        print(f"{cls:<12} {prec:>10.3f} {rec:>10.3f} {f1:>10.3f} {support:>10d}")

    macro_f1 = sum(f1s) / len(LABELS)
    weighted_f1 = sum(f * w for f, w in zip(f1s, weights)) / max(1, sum(weights))
    print(f"\nMacro F1-Score:    {macro_f1:.3f}")
    print(f"Weighted F1-Score: {weighted_f1:.3f}")


if __name__ == "__main__":
    main()
