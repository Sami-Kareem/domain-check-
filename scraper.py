"""Scrape domain rows from expireddomains.net list pages using CSS selectors."""

from datetime import datetime
from typing import Iterator

from playwright.sync_api import Page, sync_playwright

from config import MAX_PAGES_PER_LIST, SELECTORS, SESSION_FILE


def _parse_date(text: str) -> datetime | None:
    text = (text or "").strip()
    if not text or text == "-":
        return None
    for fmt in ("%Y-%m-%d", "%d.%m.%Y", "%m/%d/%Y"):
        try:
            return datetime.strptime(text, fmt)
        except ValueError:
            continue
    return None


def scrape_list_page(page: Page, status_label: str) -> list[dict]:
    """Read all visible rows from the current table page."""
    rows_data: list[dict] = []
    row_locator = page.locator(SELECTORS["row"])
    count = row_locator.count()

    for i in range(count):
        row = row_locator.nth(i)
        link = row.locator(SELECTORS["domain_link"])
        if not link.count():
            continue

        domain = link.first.inner_text().strip()
        if not domain or domain.lower() in ("domain", "name"):
            continue

        end_date = None
        end_sel = SELECTORS.get("end_date")
        if end_sel:
            cell = row.locator(end_sel)
            if cell.count():
                end_date = _parse_date(cell.first.inner_text())

        length_val = None
        len_sel = SELECTORS.get("length")
        if len_sel:
            cell = row.locator(len_sel)
            if cell.count():
                raw = cell.first.inner_text().strip()
                if raw.isdigit():
                    length_val = int(raw)

        rows_data.append(
            {
                "domain": domain,
                "status": status_label,
                "end_date": end_date,
                "length": length_val,
            }
        )

    return rows_data


def scrape_list(url: str, status_label: str) -> list[dict]:
    """Scrape one list URL with pagination."""
    if not SESSION_FILE.exists():
        raise FileNotFoundError(
            f"Session not found at {SESSION_FILE}. Run: python step1_login.py"
        )

    all_rows: list[dict] = []

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(storage_state=str(SESSION_FILE))
        page = context.new_page()
        page.goto(url, wait_until="networkidle", timeout=120_000)
        page.wait_for_timeout(2000)
        try:
            page.wait_for_selector(SELECTORS["domain_link"], timeout=30_000)
        except Exception:
            print(f"  Warning: no domain rows found on {status_label} list.")
            browser.close()
            return []

        for page_num in range(1, MAX_PAGES_PER_LIST + 1):
            print(f"  Scraping {status_label} page {page_num}...")
            batch = scrape_list_page(page, status_label)
            print(f"    -> {len(batch)} rows")
            all_rows.extend(batch)

            next_btn = page.locator(SELECTORS["next_page"])
            if not next_btn.count():
                break
            next_btn.first.click()
            page.wait_for_load_state("networkidle")
            page.wait_for_timeout(1500)

        browser.close()

    # Deduplicate by domain name
    seen: set[str] = set()
    unique: list[dict] = []
    for row in all_rows:
        key = row["domain"].lower()
        if key not in seen:
            seen.add(key)
            unique.append(row)
    return unique
