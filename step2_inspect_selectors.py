"""
STEP 2 — Open the list page and test CSS selectors

Run after step1_login.py:
    python step2_inspect_selectors.py

This opens the Pending Delete list using your saved session,
prints how many rows match each selector, and saves a screenshot + HTML
so you can fix selectors in config.py if needed.
"""

from pathlib import Path

from playwright.sync_api import sync_playwright

from config import PENDING_DELETE_URL, SELECTORS, SESSION_FILE


def main() -> None:
    if not SESSION_FILE.exists():
        print("No session file found. Run:  python step1_login.py")
        return

    debug_dir = Path(__file__).parent / "debug"
    debug_dir.mkdir(exist_ok=True)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(storage_state=str(SESSION_FILE))
        page = context.new_page()

        print(f"Opening: {PENDING_DELETE_URL}")
        page.goto(PENDING_DELETE_URL, wait_until="networkidle", timeout=120_000)

        # Give dynamic table time to render
        page.wait_for_timeout(3000)

        table_sel = SELECTORS["table"]
        row_sel = SELECTORS["row"]
        link_sel = SELECTORS["domain_link"]

        table_count = page.locator(table_sel).count()
        row_count = page.locator(row_sel).count()
        print(f"\nSelector check:")
        print(f"  table '{table_sel}'     -> {table_count} match(es)")
        print(f"  rows  '{row_sel}'      -> {row_count} match(es)")

        # Sample first 5 domain names
        rows = page.locator(row_sel)
        print("\nFirst domains found:")
        for i in range(min(5, row_count)):
            row = rows.nth(i)
            link = row.locator(link_sel)
            if link.count():
                print(f"  - {link.first.inner_text().strip()}")
            else:
                print(f"  - (no link with selector '{link_sel}' in row {i})")

        page.screenshot(path=str(debug_dir / "pending_delete.png"), full_page=True)
        (debug_dir / "pending_delete.html").write_text(page.content(), encoding="utf-8")

        print(f"\nSaved debug/pending_delete.png and debug/pending_delete.html")
        print("If counts are 0, open the HTML in a browser, inspect the table,")
        print("and update SELECTORS in config.py")
        print("\nPress ENTER to close browser...")
        input()

        browser.close()


if __name__ == "__main__":
    main()
