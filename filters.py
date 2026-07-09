"""Filter scraped domains by client rules."""

import re
from datetime import datetime, timezone
from pathlib import Path

from config import (
    ALLOW_HYPHENS,
    ALLOW_NUMBERS,
    EXPIRING_MAX_DAYS,
    EXPIRING_MIN_DAYS,
    KEYWORDS_FILE,
    MAX_LENGTH,
    TLD,
)


def load_keywords(path: Path | None = None) -> list[str]:
    path = path or KEYWORDS_FILE
    keywords = []
    for line in path.read_text(encoding="utf-8").splitlines():
        word = line.strip().lower()
        if word and not word.startswith("#"):
            keywords.append(word)
    return keywords


def parse_domain(full_name: str) -> tuple[str, str] | None:
    """Return (label, tld) e.g. ('iconbuilding', 'com') or None."""
    full_name = full_name.strip().lower().rstrip(".")
    if "." not in full_name:
        return None
    label, tld = full_name.rsplit(".", 1)
    return label, tld


def matched_keywords(label: str, keywords: list[str]) -> list[str]:
    """Return keywords found as substrings in the domain label (no spaces on sites)."""
    return [kw for kw in keywords if kw in label]


def passes_name_rules(label: str) -> bool:
    if len(label) > MAX_LENGTH:
        return False
    if not ALLOW_NUMBERS and re.search(r"\d", label):
        return False
    if not ALLOW_HYPHENS and "-" in label:
        return False
    if not re.fullmatch(r"[a-z]+", label):
        return False
    return True


def days_until(end_date: datetime | None) -> int | None:
    if end_date is None:
        return None
    now = datetime.now(timezone.utc)
    if end_date.tzinfo is None:
        end_date = end_date.replace(tzinfo=timezone.utc)
    return (end_date.date() - now.date()).days


def passes_status_window(status: str, end_date: datetime | None) -> bool:
    """
    Pending delete: keep if within ~5 days (when date known).
    Expiring: keep if 30–60 days out.
    If no date on page, keep row and rely on which list it came from.
    """
    days = days_until(end_date)
    if days is None:
        return True

    status = status.lower()
    if "pending" in status:
        return 0 <= days <= 5
    if "expiring" in status:
        return EXPIRING_MIN_DAYS <= days <= EXPIRING_MAX_DAYS
    return True


def filter_domains(
    rows: list[dict],
    keywords: list[str] | None = None,
) -> list[dict]:
    keywords = keywords or load_keywords()
    results = []

    for row in rows:
        parsed = parse_domain(row.get("domain", ""))
        if not parsed:
            continue

        label, tld = parsed
        if tld != TLD:
            continue
        if not passes_name_rules(label):
            continue

        hits = matched_keywords(label, keywords)
        if not hits:
            continue

        if not passes_status_window(row.get("status", ""), row.get("end_date")):
            continue

        row = dict(row)
        row["label"] = label
        row["matched_keywords"] = ", ".join(hits)
        row["length"] = len(label)
        results.append(row)

    return results
