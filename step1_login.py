"""
STEP 1 — Manual login & save session

Run once (or when session expires):
    python step1_login.py

A browser opens. Log in to expireddomains.net yourself.
When you see the member dashboard, press Enter in the terminal.
Your cookies are saved so later scripts run without logging in again.
"""

from pathlib import Path

from playwright.sync_api import sync_playwright

from config import LOGIN_URL, SESSION_FILE


def main() -> None:
    SESSION_FILE.parent.mkdir(parents=True, exist_ok=True)

    print("=" * 60)
    print("STEP 1: Manual login to expireddomains.net")
    print("=" * 60)
    print(f"1. Browser will open: {LOGIN_URL}")
    print("2. Log in with your account (create free account if needed)")
    print("3. When logged in, come back here and press ENTER")
    print("=" * 60)

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False, slow_mo=100)
        context = browser.new_context()
        page = context.new_page()
        page.goto(LOGIN_URL, wait_until="domcontentloaded")

        input("\n>>> Press ENTER after you have logged in successfully... ")

        context.storage_state(path=str(SESSION_FILE))
        print(f"\nSession saved to: {SESSION_FILE}")
        print("Next: run  python step2_inspect_selectors.py")

        browser.close()


if __name__ == "__main__":
    main()
