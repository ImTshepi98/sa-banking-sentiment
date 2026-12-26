"""Automated, rate-limit-safe Play Store review collector (target: 100,000 unique reviews).

Designed for Windows Task Scheduler. Each invocation:
  1. Acquires a lock file so overlapping runs never collide.
  2. Collects up to 500 new unique reviews per bank (2,500 total per session).
  3. Deduplicates globally across both sa_banks_reviews_100k_raw.csv and sa_banks_reviews_raw.csv.
  4. Saves the master CSV atomically and pickles each bank's continuation token.
  5. Sends Gmail SMTP alerts on failures and once per milestone: 20k, 40k, 60k, 80k, 100k.

Usage:
    python src/run_collection_session.py               # Run one safe session
    python src/run_collection_session.py --test-email  # Verify SMTP email settings
"""

from __future__ import annotations

import argparse
import hashlib
import json
import logging
import os
import pickle
import random
import re
import smtplib
import ssl
import sys
import time
import traceback
from email.message import EmailMessage
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from google_play_scraper import Sort, reviews


PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env")

RAW_DIR = PROJECT_ROOT / "data" / "raw"
CHECKPOINT_DIR = RAW_DIR / "checkpoints"
LOG_DIR = PROJECT_ROOT / "logs"
RAW_DIR.mkdir(parents=True, exist_ok=True)
CHECKPOINT_DIR.mkdir(parents=True, exist_ok=True)
LOG_DIR.mkdir(parents=True, exist_ok=True)

LEGACY_CSV = RAW_DIR / "sa_banks_reviews_raw.csv"
MASTER_CSV = RAW_DIR / "sa_banks_reviews_100k_raw.csv"
MILESTONES_FILE = CHECKPOINT_DIR / "milestones_sent.json"
LOCK_FILE = CHECKPOINT_DIR / "session.lock"
LOG_FILE = LOG_DIR / "collection_100k.log"

# Targets and rate-limit settings
TARGET_PER_BANK = 20_000
SESSION_NEW_PER_BANK = 500
BATCH_SIZE = 200
BATCH_SLEEP_RANGE = (3.0, 6.0)
BANK_SLEEP_RANGE = (8.0, 15.0)
MAX_RETRIES = 4
BASE_BACKOFF_SECONDS = 30
MILESTONES = [20_000, 40_000, 60_000, 80_000, 100_000]

LANG = "en"
COUNTRY = "za"

BANK_APPS = {
    "Bank A": "za.co.fnb.connect.itt",
    "Bank B": "capitec.acuity.mobile.prod",
    "Bank C": "com.sbg.mobile.phone",
    "Bank D": "za.co.nedbank",
    "Bank E": "com.barclays.absa.banking",
}

COLUMNS = [
    "review_id",
    "bank_label",
    "review_date",
    "score",
    "content",
    "thumbs_up",
    "app_version",
]

EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b")
SA_PHONE_RE = re.compile(r"(?:\+27|0)[6-8][0-9]{8}\b")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    handlers=[
        logging.FileHandler(LOG_FILE, encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
log = logging.getLogger("collector_100k")


# ------------------------------------------------------------------
# Email alert helpers (Gmail SMTP SSL via .env credentials)
# ------------------------------------------------------------------
def send_google_webhook(subject: str, body: str) -> bool:
    """Send Gmail alert via your own Google Apps Script Web App (no App Password needed)."""
    webhook_url = os.getenv("GOOGLE_WEBHOOK_URL", "").strip().strip('"').strip("'")
    secret = os.getenv("GOOGLE_WEBHOOK_SECRET", "").strip().strip('"').strip("'")
    if not webhook_url:
        return False

    import urllib.request

    payload = json.dumps({
        "secret": secret,
        "subject": subject,
        "body": body,
    }).encode("utf-8")

    req = urllib.request.Request(
        webhook_url,
        data=payload,
        method="POST",
        headers={"Content-Type": "application/json"},
    )
    try:
        with urllib.request.urlopen(req, timeout=30) as resp:
            resp_text = resp.read().decode("utf-8", errors="ignore").strip()
            if 200 <= resp.status < 300 and "unauthorized" not in resp_text.lower():
                log.info("Google Apps Script email alert sent: %s", subject)
                return True
            log.error("Google Apps Script returned HTTP %s: %s", resp.status, resp_text[:200])
            return False
    except Exception as exc:
        log.error("Failed to send Google Apps Script alert '%s': %s", subject, exc)
        return False


def send_email(subject: str, body: str) -> bool:
    # Prefer Google Apps Script Web App if GOOGLE_WEBHOOK_URL is set in .env
    webhook_url = os.getenv("GOOGLE_WEBHOOK_URL", "").strip()
    if webhook_url:
        if send_google_webhook(subject, body):
            return True

    sender = os.getenv("ALERT_EMAIL_FROM", "").strip().strip('"').strip("'")
    app_password = os.getenv("ALERT_EMAIL_APP_PASSWORD", "").strip().strip('"').strip("'").replace(" ", "")
    recipient = os.getenv("ALERT_EMAIL_TO", sender).strip().strip('"').strip("'")
    smtp_host = os.getenv("ALERT_SMTP_HOST", "smtp.gmail.com").strip()
    custom_port = os.getenv("ALERT_SMTP_PORT", "").strip()

    if not sender or not app_password or not recipient:
        if not webhook_url:
            log.warning(
                "Alert skipped: set GOOGLE_WEBHOOK_URL (recommended) or Gmail ALERT_EMAIL_* variables in .env."
            )
        return False

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = sender
    msg["To"] = recipient
    msg.set_content(body)

    context = ssl.create_default_context()
    attempts = [(int(custom_port), "auto")] if custom_port else [(587, "starttls"), (465, "ssl")]
    errors = []

    for port, mode in attempts:
        try:
            if mode == "ssl" or (mode == "auto" and port == 465):
                with smtplib.SMTP_SSL(smtp_host, port, context=context, timeout=30) as server:
                    server.ehlo()
                    server.login(sender, app_password)
                    server.send_message(msg)
            else:
                with smtplib.SMTP(smtp_host, port, timeout=30) as server:
                    server.ehlo()
                    server.starttls(context=context)
                    server.ehlo()
                    server.login(sender, app_password)
                    server.send_message(msg)
            log.info("Email sent via %s:%d: %s", smtp_host, port, subject)
            return True
        except Exception as exc:
            errors.append(f"port {port} ({mode}): {exc}")
            log.warning("SMTP attempt failed on %s:%d (%s): %s", smtp_host, port, mode, exc)

    log.error("Failed to send email '%s': %s", subject, " | ".join(errors))
    return False


def load_sent_milestones() -> set[int]:
    if MILESTONES_FILE.exists():
        try:
            data = json.loads(MILESTONES_FILE.read_text(encoding="utf-8"))
            return {int(x) for x in data}
        except Exception:
            return set()
    return set()


def save_sent_milestones(sent: set[int]) -> None:
    tmp = MILESTONES_FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(sorted(sent), indent=2), encoding="utf-8")
    os.replace(tmp, MILESTONES_FILE)


def format_progress_text(df: pd.DataFrame) -> str:
    total = len(df)
    target_total = TARGET_PER_BANK * len(BANK_APPS)
    lines = [f"Overall total: {total:,} / {target_total:,} ({100.0 * total / target_total:.1f}%)", ""]
    for bank in BANK_APPS:
        cnt = int((df["bank_label"] == bank).sum()) if not df.empty else 0
        pct = 100.0 * cnt / TARGET_PER_BANK
        lines.append(f"  {bank}: {cnt:,} / {TARGET_PER_BANK:,} ({pct:.1f}%)")
    lines.append("")
    lines.append(f"Master CSV: {MASTER_CSV}")
    lines.append(f"Log file:   {LOG_FILE}")
    return "\n".join(lines)


def check_and_send_milestones(df: pd.DataFrame) -> None:
    total = len(df)
    sent = load_sent_milestones()
    updated = False
    for m in MILESTONES:
        if total >= m and m not in sent:
            label = f"{m // 1000}k"
            subject = f"[SA Banking 100k] Milestone reached: {label} unique reviews!"
            body = (
                f"Your automated Google Play Store collector has reached {total:,} unique reviews "
                f"(milestone: {label}).\n\n"
                f"{format_progress_text(df)}"
            )
            if m == 100_000:
                body += "\n\nAll 5 banks have reached 20,000 unique reviews. You can now disable the scheduled task."
            if send_email(subject, body):
                sent.add(m)
                updated = True
    if updated:
        save_sent_milestones(sent)


# ------------------------------------------------------------------
# Privacy, deduplication, and checkpoint helpers
# ------------------------------------------------------------------
def redact_pii(text: str) -> str:
    if not isinstance(text, str):
        return ""
    text = EMAIL_RE.sub("[REDACTED_EMAIL]", text)
    text = SA_PHONE_RE.sub("[REDACTED_PHONE]", text)
    return text


def normalize_text(text: str) -> str:
    return " ".join(str(text or "").split()).lower()


def make_fingerprint(bank_label: str, review_date, score, content: str) -> str:
    if pd.notna(review_date):
        dt = pd.to_datetime(review_date, errors="coerce")
        dt_str = dt.strftime("%Y-%m-%d %H:%M:%S") if pd.notna(dt) else str(review_date)
    else:
        dt_str = ""
    score_str = str(int(score)) if pd.notna(score) else ""
    return f"{bank_label}|{dt_str}|{score_str}|{normalize_text(content)}"


def make_review_id(bank_label: str, item: dict) -> str:
    native_id = item.get("reviewId")
    if native_id:
        raw_key = f"{bank_label}|{native_id}"
    else:
        raw_key = make_fingerprint(bank_label, item.get("at"), item.get("score"), item.get("content", ""))
    return hashlib.sha256(raw_key.encode("utf-8")).hexdigest()[:16]


def token_path_for(bank_label: str) -> Path:
    return CHECKPOINT_DIR / f"{bank_label.lower().replace(' ', '_')}_token.pkl"


def save_token(bank_label: str, token) -> None:
    path = token_path_for(bank_label)
    tmp = path.with_suffix(".tmp")
    with open(tmp, "wb") as f:
        pickle.dump(token, f)
    os.replace(tmp, path)


def load_token(bank_label: str):
    path = token_path_for(bank_label)
    if path.exists():
        try:
            with open(path, "rb") as f:
                return pickle.load(f)
        except Exception as exc:
            log.warning("%s: could not load token (%s); starting from newest.", bank_label, exc)
    return None


def load_master_df() -> pd.DataFrame:
    if MASTER_CSV.exists():
        df = pd.read_csv(MASTER_CSV, parse_dates=["review_date"])
        return df.drop_duplicates(subset=["review_id"]).reset_index(drop=True)
    return pd.DataFrame(columns=COLUMNS)


def save_master_df(df: pd.DataFrame) -> None:
    tmp = MASTER_CSV.with_suffix(".tmp")
    df.to_csv(tmp, index=False)
    os.replace(tmp, MASTER_CSV)


def build_global_seen_sets(df_master: pd.DataFrame) -> tuple[set[str], set[str]]:
    seen_ids: set[str] = set()
    seen_fps: set[str] = set()

    sources = [df_master]
    if LEGACY_CSV.exists():
        df_legacy = pd.read_csv(LEGACY_CSV, parse_dates=["review_date"])
        sources.append(df_legacy)
        log.info("Loaded %d legacy reviews for duplicate exclusion.", len(df_legacy))

    for src in sources:
        if src.empty:
            continue
        seen_ids.update(src["review_id"].astype(str).tolist())
        for row in src[["bank_label", "review_date", "score", "content"]].itertuples(index=False):
            seen_fps.add(make_fingerprint(row.bank_label, row.review_date, row.score, row.content))

    log.info("Global exclusion sets ready: %d IDs | %d fingerprints.", len(seen_ids), len(seen_fps))
    return seen_ids, seen_fps


# ------------------------------------------------------------------
# Lock helper (prevents overlapping Task Scheduler runs)
# ------------------------------------------------------------------
def acquire_lock() -> bool:
    if LOCK_FILE.exists():
        age_min = (time.time() - LOCK_FILE.stat().st_mtime) / 60.0
        if age_min < 40:
            log.info("Another session is still running (lock age %.1f min). Exiting cleanly.", age_min)
            return False
        log.warning("Removing stale lock file (age %.1f min).", age_min)
    LOCK_FILE.write_text(str(os.getpid()), encoding="utf-8")
    return True


def release_lock() -> None:
    try:
        if LOCK_FILE.exists():
            LOCK_FILE.unlink()
    except OSError:
        pass


# ------------------------------------------------------------------
# Fetcher with exponential backoff
# ------------------------------------------------------------------
def fetch_with_backoff(app_id: str, count: int, token):
    for attempt in range(MAX_RETRIES + 1):
        try:
            return reviews(
                app_id,
                lang=LANG,
                country=COUNTRY,
                sort=Sort.NEWEST,
                count=count,
                continuation_token=token,
            )
        except Exception as exc:
            if attempt >= MAX_RETRIES:
                raise RuntimeError(f"Max retries ({MAX_RETRIES}) exceeded: {exc}") from exc
            wait_s = BASE_BACKOFF_SECONDS * (2 ** attempt) + random.uniform(2.0, 10.0)
            log.warning("Retry %d/%d after error (%s). Sleeping %.1fs...", attempt + 1, MAX_RETRIES, exc, wait_s)
            time.sleep(wait_s)


def collect_500_for_bank(
    bank_label: str,
    app_id: str,
    seen_ids: set[str],
    seen_fps: set[str],
    existing_count: int,
) -> list[dict]:
    remaining = TARGET_PER_BANK - existing_count
    if remaining <= 0:
        log.info("%s already complete (%d / %d).", bank_label, existing_count, TARGET_PER_BANK)
        return []

    goal = min(SESSION_NEW_PER_BANK, remaining)
    token = load_token(bank_label)
    new_rows: list[dict] = []
    empty_pages = 0
    skipped_dupes = 0

    log.info("Starting %s: target +%d unique (%s).", bank_label, goal, "resumed" if token else "from newest")

    while len(new_rows) < goal:
        batch, next_token = fetch_with_backoff(app_id, BATCH_SIZE, token)
        if not batch:
            log.info("%s: Play Store returned no more reviews.", bank_label)
            save_token(bank_label, next_token)
            break

        added_page = 0
        for item in batch:
            body = redact_pii(item.get("content", ""))
            dt = item.get("at")
            score = item.get("score")
            rid = make_review_id(bank_label, item)
            fp = make_fingerprint(bank_label, dt, score, body)

            if rid in seen_ids or fp in seen_fps:
                skipped_dupes += 1
                continue

            seen_ids.add(rid)
            seen_fps.add(fp)
            new_rows.append({
                "review_id": rid,
                "bank_label": bank_label,
                "review_date": dt,
                "score": score,
                "content": body,
                "thumbs_up": item.get("thumbsUpCount", 0),
                "app_version": item.get("reviewCreatedVersion", None),
            })
            added_page += 1
            if len(new_rows) >= goal:
                break

        token = next_token
        save_token(bank_label, token)

        if added_page == 0:
            empty_pages += 1
            if empty_pages >= 8:
                log.info("%s: 8 consecutive duplicate pages; stopping safely.", bank_label)
                break
        else:
            empty_pages = 0

        log.info("  %s: +%d unique (session %d/%d, skipped dupes %d)", bank_label, added_page, len(new_rows), goal, skipped_dupes)

        if token is None:
            log.info("%s: reached oldest available review page.", bank_label)
            break

        if len(new_rows) < goal:
            time.sleep(random.uniform(*BATCH_SLEEP_RANGE))

    return new_rows


def run_session() -> int:
    if not acquire_lock():
        return 0

    failures: list[str] = []
    df_master = load_master_df()
    try:
        # Exit immediately if all banks already hit 20,000
        all_done = all(int((df_master["bank_label"] == b).sum()) >= TARGET_PER_BANK for b in BANK_APPS)
        if all_done and not df_master.empty:
            log.info("All banks have already reached %d unique reviews. Nothing to do.", TARGET_PER_BANK)
            check_and_send_milestones(df_master)
            return 0

        seen_ids, seen_fps = build_global_seen_sets(df_master)
        bank_items = list(BANK_APPS.items())
        session_added = 0

        for i, (bank_label, app_id) in enumerate(bank_items):
            existing_count = int((df_master["bank_label"] == bank_label).sum())
            try:
                rows = collect_500_for_bank(bank_label, app_id, seen_ids, seen_fps, existing_count)
            except Exception as exc:
                err_msg = f"{bank_label}: {exc}"
                log.error("Collection failed for %s", err_msg)
                failures.append(err_msg)
                rows = []

            if rows:
                df_new = pd.DataFrame(rows, columns=COLUMNS)
                df_master = pd.concat([df_master, df_new], ignore_index=True)
                df_master = df_master.drop_duplicates(subset=["review_id"]).reset_index(drop=True)
                save_master_df(df_master)
                session_added += len(rows)
                log.info("Saved %s: +%d rows | master total: %d", bank_label, len(rows), len(df_master))

            if i < len(bank_items) - 1:
                pause = random.uniform(*BANK_SLEEP_RANGE)
                log.info("Cooldown %.1fs before next bank...", pause)
                time.sleep(pause)

        log.info("Session complete: +%d unique reviews | master total: %d", session_added, len(df_master))
        check_and_send_milestones(df_master)

        if failures:
            send_email(
                f"[SA Banking 100k] Collection failure ({len(failures)} bank(s))",
                "One or more banks failed during the scheduled collection run.\n\n"
                "Errors:\n- " + "\n- ".join(failures) + "\n\n"
                + format_progress_text(df_master),
            )
            return 1

        return 0
    except Exception:
        tb = traceback.format_exc()
        log.error("Unhandled exception:\n%s", tb)
        send_email(
            "[SA Banking 100k] Collector crashed with unexpected error",
            f"Traceback:\n{tb}\n\n{format_progress_text(df_master)}",
        )
        return 1
    finally:
        release_lock()


def main() -> None:
    parser = argparse.ArgumentParser(description="Automated 100k Play Store review collector.")
    parser.add_argument("--test-email", action="store_true", help="Send a test email and exit.")
    args = parser.parse_args()

    if args.test_email:
        df = load_master_df()
        ok = send_email(
            "[SA Banking 100k] Test alert email",
            "Your email alerts are configured correctly!\n\n" + format_progress_text(df),
        )
        sys.exit(0 if ok else 1)

    sys.exit(run_session())


if __name__ == "__main__":
    main()
