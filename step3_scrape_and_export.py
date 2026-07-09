"""
STEP 3 — Scrape lists, filter, save Excel

Run after step1 + step2 (selectors verified):
    python step3_scrape_and_export.py

This pulls Pending Delete + Expiring lists, applies your filters,
and writes output/domains_YYYY-MM-DD.xlsx
"""

from filters import days_until, filter_domains, load_keywords
from excel_export import save_to_excel
from scraper import scrape_list
from config import EXPIRING_URL, PENDING_DELETE_URL


def enrich(rows: list[dict]) -> list[dict]:
    for row in rows:
        d = days_until(row.get("end_date"))
        row["days_left"] = d if d is not None else ""
    return rows


def main() -> None:
    print("=" * 60)
    print("STEP 3: Scrape → Filter → Excel")
    print("=" * 60)

    keywords = load_keywords()
    print(f"Keywords loaded: {len(keywords)}")

    print("\n[1/2] Pending Delete list...")
    pending = scrape_list(PENDING_DELETE_URL, status_label="Pending Delete")

    print("\n[2/2] Expiring list...")
    expiring = scrape_list(EXPIRING_URL, status_label="Expiring")

    combined = pending + expiring
    print(f"\nTotal scraped (before filter): {len(combined)}")

    filtered = filter_domains(combined, keywords)
    filtered = enrich(filtered)
    filtered.sort(key=lambda r: (r.get("length") or 99, r.get("domain", "")))

    print(f"After filters: {len(filtered)}")

    if filtered:
        path = save_to_excel(filtered)
        print(f"\nExcel saved: {path}")
    else:
        print("\nNo domains matched filters. Check keywords/selectors/URLs.")

    print("\nDone. Excel is in the output/ folder.")


if __name__ == "__main__":
    main()
