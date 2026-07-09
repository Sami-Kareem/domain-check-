"""
Configuration for the domain monitor scraper.
Update SELECTORS after you inspect the page in Chrome DevTools (Step 3).
"""

from pathlib import Path

# --- Paths ---
BASE_DIR = Path(__file__).parent
SESSION_FILE = BASE_DIR / "sessions" / "expireddomains_session.json"
OUTPUT_DIR = BASE_DIR / "output"
KEYWORDS_FILE = BASE_DIR / "keywords.txt"

# --- Website URLs (member area — requires free account) ---
# Sign up: https://www.expireddomains.net/register/
# Login:  https://member.expireddomains.net/login/
LOGIN_URL = "https://member.expireddomains.net/login/"

# Pending Delete list (.com, final ~5-day deletion window)
PENDING_DELETE_URL = (
    "https://member.expireddomains.net/domains/pendingdelete/"
    "?flast=0&fonly=0&ftlds[]=2&fenddays=0&fenddaysmax=5"
)

# Expiring list (.com) — filter 30–60 days in Python via filters.py.
# Note: Pending Delete only lists domains within ~15 days of deletion, so this
# URL often returns 0 rows. Replace with the correct ExpiredDomains.net list URL
# once you find one that covers registration expiring 30–60 days out.
EXPIRING_URL = (
    "https://member.expireddomains.net/domains/pendingdelete/"
    "?flast=0&fonly=0&ftlds[]=2&fenddays=30&fenddaysmax=60"
)

# --- Domain filters (applied in Python after scraping) ---
MAX_LENGTH = 15
ALLOW_NUMBERS = False
ALLOW_HYPHENS = False
TLD = "com"

# Expiring window in days (only used if the page exposes end_date)
EXPIRING_MIN_DAYS = 30
EXPIRING_MAX_DAYS = 60

# --- CSS selectors ---
# You will verify/update these in Step 3 using DevTools.
# Right-click a domain name in the table → Inspect → copy selector.
SELECTORS = {
    # Main domain table on list pages
    "table": "table.base1",
    # Each data row (skip header)
    "row": "table.base1 tbody tr",
    # Domain name link inside a row (relative to row)
    "domain_link": "td.field_domain a",
    # Optional extra columns (update if your table differs)
    "end_date": "td.field_enddate",
    "length": "td.field_length",
    "backlinks": "td.field_bl",
}

# Pagination — "next page" link at bottom of table
SELECTORS["next_page"] = "a.next"

# How many pages to scrape per list (safety cap; increase once filters work)
MAX_PAGES_PER_LIST = 5
