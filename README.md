# 📡 Signal Detection System — Vikaas.ai

A **modular, serverless-style Python pipeline** that detects mass hiring and scale-up signals from public news sources (Google News RSS), scores them by confidence, and stores structured results as JSON and SQLite.

---

## 📁 Project Structure

```
signal_detection/
├── main.py                  # CLI entrypoint
├── api.py                   # Optional FastAPI REST wrapper
├── config.py                # All tunable settings (keywords, weights, thresholds)
├── requirements.txt         # Zero required installs (pure stdlib)
│
├── signals/
│   └── mass_hiring.py       # Top-level signal module (orchestrates pipeline)
│
├── fetcher/
│   └── rss_fetcher.py       # Fetches Google News RSS for each company
│
├── parser/
│   └── article_parser.py    # Extracts keywords & numeric signals from articles
│
├── scorer/
│   └── signal_scorer.py     # Computes 0–100 confidence scores
│
├── output/
│   └── output_handler.py    # Writes results to JSON + SQLite
│
├── utils/
│   └── helpers.py           # Shared utilities (logging, text cleaning, etc.)
│
└── data/
    ├── companies.json        # Default input: list of companies to scan
    └── sample_output.json    # Example of what output looks like
```

---

## ⚡ Quick Start (Zero Setup)

This project uses **only Python standard library** — no pip installs needed.

```bash
# 1. Clone or unzip the project
cd signal_detection

# 2. Run with default company list (data/companies.json)
python main.py --summary

# 3. That's it! Results saved to:
#    output/signals.json
#    output/signals.db
```

> **Requires Python 3.10+** (uses `list[str]` type hints in function signatures)

---

## 🖥️ CLI Usage

```bash
# Scan a custom list of companies (inline)
python main.py --companies "Infosys" "TCS" "Google India"

# Scan from a JSON file (default: data/companies.json)
python main.py --input data/companies.json

# Show a results summary table in the terminal
python main.py --summary

# Override output JSON path
python main.py --output results/april_signals.json

# Set a custom minimum confidence score (default: 15)
python main.py --min-score 30

# Quiet mode — suppress info logs
python main.py --quiet

# Combine flags
python main.py --companies "Wipro" "Meesho" --summary --min-score 20
```

### All CLI Flags

| Flag | Short | Default | Description |
|------|-------|---------|-------------|
| `--companies` | `-c` | — | Space-separated company names |
| `--input` | `-i` | `data/companies.json` | JSON file with `companies` key |
| `--output` | `-o` | `output/signals.json` | Override JSON output path |
| `--summary` | `-s` | off | Print results table to terminal |
| `--quiet` | `-q` | off | Suppress INFO logs |
| `--min-score` | — | `15` | Minimum score to emit a signal |

---

## 📂 Input Format

`data/companies.json`:
```json
{
  "companies": [
    "Infosys",
    "TCS",
    "Wipro",
    "Amazon India"
  ]
}
```

---

## 📤 Output Format

Each detected signal is stored as a JSON record:

```json
{
  "company": "Infosys",
  "signal_type": "mass_hiring",
  "source_url": "https://news.google.com/articles/...",
  "title": "infosys to hire 50000 freshers in fy2025 campus drive",
  "matched_keywords": ["campus drive", "hiring", "freshers"],
  "numeric_signals": [50000],
  "signal_score": 93,
  "detected_at": "2025-04-15T06:30:00+00:00",
  "reason": "Strong keywords: campus drive; Numeric signals: 50000; Keyword found in headline (score=93)"
}
```

Results are saved to **two places simultaneously**:
- `output/signals.json` — human-readable, easy to share
- `output/signals.db` — SQLite, queryable with any DB browser

---

## 🧠 Design Explanation

### Data Ingestion

For each company, **up to 4 Google News RSS feeds** are queried in parallel with different search
terms (e.g. `{company}+hiring`, `{company}+campus+drive`). Articles are:
- Deduplicated by URL
- Capped at 20 per company
- Politely fetched with a 1-second delay between requests

No paid APIs, no scraping of HTML pages — only public RSS feeds.

### Signal Scoring Logic

Each article is scored on a 0–100 scale:

| Component | Points | Cap |
|-----------|--------|-----|
| Strong keyword match (`mass hiring`, `campus drive`, etc.) | +25 each | 2 matches |
| Moderate keyword match (`hiring`, `expansion`, etc.) | +12 each | 3 matches |
| Weak keyword match (`jobs`, `careers`, etc.) | +5 each | 3 matches |
| Numeric hiring figure found (`500+`, `1000 engineers`, etc.) | +20 each | 2 numbers |
| Large number bonus (any figure > 1000) | +10 | once |
| Keyword found in article headline | +10 | once |
| Recency bonus (article ≤ 7 days old) | +8 | once |

Articles scoring below the threshold (`MIN_SCORE_TO_EMIT = 15`) are silently discarded.

### Assumptions & Limitations

- **Google News RSS rate limits:** Making too many requests in quick succession may result in
  temporary blocks. The built-in 1-second sleep mitigates this.
- **No full article text:** Only the RSS title + description snippet is parsed (not the full article
  body). Scores may undercount signals that are only visible in full-text.
- **English only:** Keywords and patterns are English-language only.
- **Company name ambiguity:** Searching "Apple" will return Apple Inc. news mixed with unrelated
  results. Prefer specific names like "Apple India" for precision.
- **No deduplication across runs:** Deduplication is by `(company, source_url)` — the same URL
  won't be double-counted between runs.

---

## 🌐 Optional: FastAPI REST Server

```bash
# Install extras
pip install fastapi uvicorn

# Start the server
uvicorn api:app --reload --port 8000

# Visit interactive docs
open http://localhost:8000/docs
```

### API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `POST` | `/detect` | Run detection for a list of companies |
| `GET` | `/signals` | Return all saved signals |
| `GET` | `/signals/{company}` | Filter signals by company |

#### Example POST request:
```bash
curl -X POST http://localhost:8000/detect \
  -H "Content-Type: application/json" \
  -d '{"companies": ["Infosys", "Wipro"], "min_score": 20}'
```

---

## 🔧 Configuration

All tunable settings live in `config.py`:

```python
# Scoring weights
SCORE_WEIGHTS = {
    "strong_keyword":   25,
    "moderate_keyword": 12,
    ...
}

# Minimum score to emit a signal
MIN_SCORE_TO_EMIT = 15

# Max articles fetched per company
MAX_ARTICLES_PER_COMPANY = 20
```

---

## 🗃️ Querying the SQLite Database

```bash
# Open with sqlite3 CLI
sqlite3 output/signals.db

# Example queries
SELECT company, signal_score, reason FROM signals ORDER BY signal_score DESC;
SELECT * FROM signals WHERE company = 'Infosys';
SELECT company, COUNT(*) as count FROM signals GROUP BY company;
```

---

## 🏗️ Extending the System

To add a new signal type (e.g. `office_expansion`):

1. Create `signals/office_expansion.py` with a `detect_office_expansion(companies)` function
2. Add relevant keywords to `config.py`
3. Import and call it from `main.py`

The modular design means each signal type is fully independent.
