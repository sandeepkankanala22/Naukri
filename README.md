# Skill Trend Analyzer

Market intelligence tool for job seekers — analyze skill trends from Naukri job postings.

## Tech Stack

- **Backend:** Python, FastAPI, Playwright, Pandas
- **Frontend:** HTML, Bootstrap, JavaScript, Chart.js
- **Database:** SQLite

## Setup

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium
```

## Run

```bash
python run.py
```

Open **http://127.0.0.1:8010**

### Naukri scraping notes

- Uses **Microsoft Edge or Chrome** (falls back to Chromium).
- If scraping fails with "Access Denied", set `SCRAPER_HEADLESS = False` in `backend/config.py` and complete any verification in the browser window.
- Run from a normal home network if corporate VPN/firewall blocks Naukri.

### Manual JSON fallback

If auto-scrape fails:

1. Open Naukri in your browser and search your keyword.
2. Press **F12** → **Network** → filter `search`.
3. Click `jobapi/v3/search` → copy the **Response** JSON.
4. Paste into the app (multiple pages: paste each response separated by a blank line).
5. Click **Import JSON & Analyze**.

## Export

After analysis, use the dashboard buttons:

- **Export Excel** — `.xlsx` with sheets: Summary, What To Learn, Top Skills/Tools/Frameworks/Technologies/Cloud, Companies, Cities, Experience, Combinations, Jobs
- **Export CSV** — `.zip` containing `insights.csv` and `jobs.csv`

## Google Colab (manual JSON only)

Open **`Skill_Trend_Analyzer_Colab.ipynb`** in [Google Colab](https://colab.research.google.com/):

1. Run all cells top to bottom
2. Enter your keyword when prompted
3. Paste Naukri `jobapi/v3/search` JSON (type `END` when done)
4. Get the same dashboard + optional Excel/CSV download

No scraping in Colab — paste JSON from your browser DevTools.

## Project Structure

```
backend/      FastAPI app, config, API routes
frontend/     HTML, CSS, JS dashboard
scraper/      Naukri Playwright scraper (Phase 2)
analysis/     Skill extraction & insights (Phase 3)
database/     SQLite schema & helpers
exports/      CSV & Excel export (Phase 4)
```

## Phases

| Phase | Status | Description |
|-------|--------|-------------|
| 1 | Done | Foundation — structure, DB, API shell, UI |
| 2 | Done | Naukri scraper with Playwright |
| 3 | Done | Analysis engine — skills, tools, frameworks, learn list |
| 4 | Done | CSV (ZIP) & Excel export |
