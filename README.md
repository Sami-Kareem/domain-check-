# Daily Expiring / Pending-Delete Domain Monitor

Self-hosted Python tool that scrapes domain lists from [ExpiredDomains.net](https://www.expireddomains.net), applies client filter rules, and exports matching `.com` domains to a daily Excel file.

**Notify only** — no auto-registration or backordering. Purchase decisions stay manual.

---

## What it does

| Feature | Status |
|---------|--------|
| Pending Delete domains (0–5 day window) | Working |
| Expiring domains (30–60 day window) | Needs correct list URL on ExpiredDomains.net |
| `.com` only, max 15 chars, letters only | Working |
| Keyword matching | Working |
| Excel export | Working |
| Telegram delivery | Planned (separate step — not in repo yet) |
| Daily 6:00 PM GMT+1 schedule | Manual setup via cron (see below) |

---

## Requirements

- **Python 3.10+**
- **Free ExpiredDomains.net account** — [Register](https://www.expireddomains.net/register/) · [Login](https://member.expireddomains.net/login/)
- **macOS / Linux / Windows** (tested on macOS)

---

## Project structure

```
domain-monitor/
├── config.py                  # URLs, filters, CSS selectors
├── filters.py                 # Domain filter rules
├── scraper.py                 # Playwright scraper
├── excel_export.py            # Excel writer
├── keywords.txt               # Keyword list (editable)
├── requirements.txt           # Python dependencies
├── step1_login.py             # One-time manual login
├── step2_inspect_selectors.py # Debug page selectors
├── step3_scrape_and_export.py # Main pipeline
├── sessions/                  # Saved login cookies (gitignored)
├── output/                    # Generated Excel files (gitignored)
└── debug/                     # Screenshots/HTML from step 2 (gitignored)
```

---

## Installation

### 1. Clone or copy the project

```bash
cd "/path/to/domain-monitor"
```

### 2. Create a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate        # macOS / Linux
# .venv\Scripts\activate         # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
playwright install chromium
```

---

## Quick start (3 steps)

Run these once in order, then repeat **Step 3** daily.

### Step 1 — Login and save session

```bash
python step1_login.py
```

1. A browser opens to the ExpiredDomains.net login page.
2. Log in with your account.
3. Return to the terminal and press **Enter**.
4. Cookies are saved to `sessions/expireddomains_session.json`.

Re-run this if scraping fails with a login or session error.

---

### Step 2 — Verify selectors (optional)

```bash
python step2_inspect_selectors.py
```

Opens the Pending Delete list, prints row counts, and saves debug files:

- `debug/pending_delete.png`
- `debug/pending_delete.html`

Use this if the site layout changes and scraping returns 0 rows. Update `SELECTORS` in `config.py` if needed.

---

### Step 3 — Scrape, filter, export Excel

```bash
python step3_scrape_and_export.py
```

**Pipeline:**

1. Scrape Pending Delete list (`.com`, 0–5 days)
2. Scrape Expiring list (`.com`, 30–60 days — may return 0 rows)
3. Apply filters from `filters.py` and `keywords.txt`
4. Save `output/domains_YYYY-MM-DD.xlsx`

**Example output:**

```
Total scraped (before filter): 125
After filters: 1
Excel saved: output/domains_2026-07-10.xlsx
```

Low match counts (0–5 per day) are normal with strict filters.

---

## Filter rules

Applied in Python after scraping (`filters.py` + `keywords.txt`).

| Rule | Setting |
|------|---------|
| TLD | `.com` only |
| Pending Delete | 0–5 days until end date |
| Expiring | 30–60 days until end date |
| Max length | 15 characters (label only, no `.com`) |
| Characters | Letters only — no numbers, no hyphens |
| Keywords | At least one match from `keywords.txt` (substring, case-insensitive) |

**Default keywords** (`keywords.txt`):

```
systems, group, partner, management, solutions, service,
consulting, communications, building, development, construction
```

Edit `keywords.txt` anytime — one keyword per line. Lines starting with `#` are ignored.

---

## Configuration

Edit `config.py` to tune behavior:

| Setting | Default | Description |
|---------|---------|-------------|
| `PENDING_DELETE_URL` | Pre-filtered `.com` + 0–5 days | Pending Delete list URL |
| `EXPIRING_URL` | Pre-filtered `.com` + 30–60 days | Expiring list URL |
| `MAX_LENGTH` | `15` | Max domain label length |
| `MAX_PAGES_PER_LIST` | `5` | Pages scraped per list (increase for more results) |
| `EXPIRING_MIN_DAYS` / `EXPIRING_MAX_DAYS` | `30` / `60` | Expiring date window |

### Expiring list note

ExpiredDomains.net’s Pending Delete feed only covers domains within roughly **0–15 days** of deletion. The Expiring URL (30–60 days) often returns **0 rows**. To fully cover the 30–60 day window, find the correct list URL on the site (log in → apply filters → copy URL from the address bar) and paste it into `EXPIRING_URL`.

---

## Excel output

**File:** `output/domains_YYYY-MM-DD.xlsx`

| Column | Description |
|--------|-------------|
| Domain | Full domain name |
| Status | `Pending Delete` or `Expiring` |
| End Date | Deletion/expiry date from the site |
| Days Left | Days until end date |
| Length | Character count of the label |
| Matched Keywords | Keywords found in the name |

---

## Telegram setup (planned)

Telegram is **not wired into the code yet**. When ready:

### 1. Create a bot

1. Message [@BotFather](https://t.me/BotFather) on Telegram.
2. Send `/newbot` and follow the prompts.
3. Save the **bot token**.

### 2. Get your chat ID

1. Start a chat with your bot (`/start`).
2. Run:

```bash
curl "https://api.telegram.org/botYOUR_BOT_TOKEN/getUpdates"
```

3. Copy the `"id"` from the `"chat"` object.

### 3. Create `.env` (local only — never commit)

```env
TELEGRAM_BOT_TOKEN=your_bot_token_here
TELEGRAM_CHAT_ID=your_chat_id_here
```

### 4. Test manually

```bash
curl -s -X POST "https://api.telegram.org/botYOUR_BOT_TOKEN/sendMessage" \
  -d "chat_id=YOUR_CHAT_ID" \
  -d "text=Domain Monitor test"
```

A future `step4_telegram.py` will send the daily Excel without changing steps 1–3.

---

## Daily schedule (6:00 PM GMT+1)

After Telegram is added, use cron on the client machine:

```bash
mkdir -p logs
crontab -e
```

Add:

```cron
0 18 * * * TZ=Europe/Paris cd "/path/to/domain-monitor" && .venv/bin/python step3_scrape_and_export.py >> logs/run.log 2>&1
```

Replace `/path/to/domain-monitor` with your actual project path.

For Excel-only (no Telegram yet), the line above is enough.

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| `Session not found` | Run `python step1_login.py` |
| `0 rows` scraped | Session expired — re-login; or check `SELECTORS` in `config.py` |
| Expiring list warning / 0 rows | Expected until `EXPIRING_URL` is corrected |
| Very few matches (0–5) | Normal — filters are strict; try increasing `MAX_PAGES_PER_LIST` |
| `playwright` browser error | Run `playwright install chromium` |
| Login page instead of list | Re-run step 1 to refresh session cookies |

---

## Security

- **Do not commit** `sessions/`, `.env`, or `output/*.xlsx` — they are in `.gitignore`.
- Session files contain login cookies; treat them like passwords.
- Rotate Telegram bot token via BotFather if leaked.

---

## Dependencies

| Package | Purpose |
|---------|---------|
| `playwright` | Browser automation for login and scraping |
| `openpyxl` | Excel file generation |
| `python-dotenv` | Reserved for future Telegram / `.env` support |

---

## License & data source note

This tool uses the ExpiredDomains.net **member area** via browser automation. For production or commercial use, confirm compliance with their terms of service. A licensed third-party domain data API can replace `scraper.py` later while keeping `filters.py` and `excel_export.py` unchanged.

---

## Workflow summary

```
step1_login.py          →  Save session cookies
        ↓
step2_inspect_selectors →  Verify CSS selectors (optional)
        ↓
step3_scrape_and_export →  Scrape → Filter → Excel
        ↓
step4_telegram.py       →  Send Excel to Telegram (coming soon)
```
