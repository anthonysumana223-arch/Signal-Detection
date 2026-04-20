"""
config.py — Central configuration for the Signal Detection system.
Modify this file to tune keywords, scoring, and sources.
"""

# ── Keywords ──────────────────────────────────────────────────────────────────

# High-weight keywords (strong signal)
STRONG_HIRING_KEYWORDS = [
    "mass hiring", "bulk hiring", "large scale hiring",
    "engineering hiring", "campus drive", "campus recruitment",
    "hiring spree", "talent acquisition", "recruitment drive",
    "hiring surge", "headcount expansion", "aggressive hiring",
]

# Medium-weight keywords (moderate signal)
MODERATE_HIRING_KEYWORDS = [
    "hiring", "recruitment", "expanding team", "scale up", "scaling up",
    "new office", "opening office", "expansion", "growing team",
    "job openings", "open positions", "we're hiring", "join our team",
    "talent hunt", "hiring freshers", "lateral hiring",
]

# Weak-signal keywords (low weight, still relevant)
WEAK_HIRING_KEYWORDS = [
    "jobs", "careers", "workforce", "employees", "staff", "headcount",
    "onboarding", "new hires", "talent", "roles", "vacancies",
]

# Numeric hiring signals — patterns that suggest scale
NUMERIC_PATTERNS = [
    r"\b(\d{3,6})\s*\+?\s*(engineers?|developers?|employees?|hires?|people|professionals?|freshers?|candidates?|staff)\b",
    r"\bhiring\s+(\d{3,6})\b",
    r"\b(\d{3,6})\s*new\s*(jobs?|positions?|roles?|hires?)\b",
    r"\bexpand(?:ing)?\s+(?:by\s+)?(\d{3,6})\b",
    r"\b(\d{1,2}),(\d{3})\s*(engineers?|employees?|hires?)\b",  # e.g., "1,000 engineers"
    r"\b(\d{1,2}k)\s*(engineers?|employees?|hires?)\b",         # e.g., "5k hires"
]

# ── Scoring weights ───────────────────────────────────────────────────────────

SCORE_WEIGHTS = {
    "strong_keyword":   25,   # per strong keyword match
    "moderate_keyword": 12,   # per moderate keyword match
    "weak_keyword":      5,   # per weak keyword match
    "numeric_signal":   20,   # per numeric hiring figure found
    "large_number":     10,   # bonus if number > 1000
    "title_match":      10,   # keyword found in article title
    "recency_bonus":     8,   # article published within last 7 days
    "max_score":       100,
}

# ── RSS feed templates ────────────────────────────────────────────────────────

RSS_FEED_TEMPLATES = [
    "https://news.google.com/rss/search?q={company}+hiring&hl=en-IN&gl=IN&ceid=IN:en",
    "https://news.google.com/rss/search?q={company}+recruitment+expansion&hl=en-IN&gl=IN&ceid=IN:en",
    "https://news.google.com/rss/search?q={company}+campus+drive&hl=en-IN&gl=IN&ceid=IN:en",
    "https://news.google.com/rss/search?q={company}+new+office+India&hl=en-IN&gl=IN&ceid=IN:en",
]

# ── HTTP settings ─────────────────────────────────────────────────────────────

REQUEST_TIMEOUT = 15         # seconds
MAX_ARTICLES_PER_COMPANY = 20
USER_AGENT = (
    "Mozilla/5.0 (compatible; SignalBot/1.0; +https://vikaas.ai)"
)

# ── Output settings ───────────────────────────────────────────────────────────

OUTPUT_DIR = "output"
JSON_OUTPUT_FILE = "output/signals.json"
SQLITE_OUTPUT_FILE = "output/signals.db"
MIN_SCORE_TO_EMIT = 15       # signals below this score are discarded
