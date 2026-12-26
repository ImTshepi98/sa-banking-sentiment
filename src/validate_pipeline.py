"""Automated data-quality validation suite for the 100,000-review dataset.

Usage:
    python src/validate_pipeline.py
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_100K = PROJECT_ROOT / "data" / "raw" / "sa_banks_reviews_100k_raw.csv"
CLEAN_GZ = PROJECT_ROOT / "data" / "processed" / "sa_banks_reviews_100k_cleaned.csv.gz"

EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
SA_PHONE_RE = re.compile(r"(?:\+27|0)[6-8][0-9]{8}\b")


def check(name: str, passed: bool, detail: str = "") -> bool:
    status = "PASS" if passed else "FAIL"
    print(f"[{status}] {name}" + (f"  ({detail})" if detail else ""))
    return passed


def main() -> None:
    all_ok = True
    print("=== PIPELINE DATA-QUALITY AUDIT (100k) ===\n")

    raw = pd.read_csv(RAW_100K)
    clean = pd.read_csv(CLEAN_GZ)

    all_ok &= check("Raw row count == 100,000", len(raw) == 100_000, f"got {len(raw):,}")
    all_ok &= check("Cleaned row count == 100,000", len(clean) == 100_000, f"got {len(clean):,}")
    all_ok &= check(
        "Raw unique review_ids == 100,000",
        raw["review_id"].nunique() == 100_000,
        f"dupes={int(raw['review_id'].duplicated().sum())}",
    )
    all_ok &= check(
        "Cleaned unique review_ids == 100,000",
        clean["review_id"].nunique() == 100_000,
        f"dupes={int(clean['review_id'].duplicated().sum())}",
    )

    counts = clean["bank_label"].value_counts().sort_index()
    balanced = len(counts) == 5 and all(v == 20_000 for v in counts.values)
    all_ok &= check("Balanced 20,000 per bank (A to E)", balanced, str(counts.to_dict()))

    valid_scores = clean["score"].between(1, 5).all() and clean["score"].notna().all()
    all_ok &= check("Star ratings strictly in 1 to 5 (no nulls)", bool(valid_scores))

    no_null_keys = clean[["review_id", "bank_label", "review_month_ym"]].notna().all().all()
    all_ok &= check("Zero nulls in key columns", bool(no_null_keys))

    vader_ok = clean["vader_compound"].notna().all() and clean["vader_compound"].between(-1.0, 1.0).all()
    all_ok &= check("VADER scores complete and in [-1, 1]", bool(vader_ok))

    texts = clean["clean_text"].fillna("").astype(str)
    leaked_emails = int(texts.str.contains(EMAIL_RE, regex=True).sum())
    leaked_phones = int(texts.str.contains(SA_PHONE_RE, regex=True).sum())
    all_ok &= check("Zero leaked emails", leaked_emails == 0, f"found={leaked_emails}")
    all_ok &= check("Zero leaked SA phone numbers", leaked_phones == 0, f"found={leaked_phones}")

    print("\nOverall status:", "ALL CHECKS PASSED" if all_ok else "ONE OR MORE CHECKS FAILED")
    sys.exit(0 if all_ok else 1)


if __name__ == "__main__":
    main()
