"""
parser/article_parser.py — Extracts hiring-related signals from raw article dicts.

Responsibilities:
  - Match keyword lists against title + summary text
  - Find numeric hiring figures via regex patterns
  - Return a ParsedArticle dataclass ready for scoring
"""

import re
from dataclasses import dataclass, field
from typing import Optional
from datetime import datetime

from config import (
    STRONG_HIRING_KEYWORDS,
    MODERATE_HIRING_KEYWORDS,
    WEAK_HIRING_KEYWORDS,
    NUMERIC_PATTERNS,
)
from utils.helpers import setup_logger, parse_k_notation

logger = setup_logger(__name__)


@dataclass
class ParsedArticle:
    company: str
    title: str
    link: str
    published: Optional[datetime]
    full_text: str                        # title + summary combined
    strong_matches: list[str] = field(default_factory=list)
    moderate_matches: list[str] = field(default_factory=list)
    weak_matches: list[str] = field(default_factory=list)
    numeric_signals: list[int] = field(default_factory=list)   # actual numbers found
    title_has_keyword: bool = False


def _find_keywords(text: str, keywords: list[str]) -> list[str]:
    """Return deduplicated list of keywords found in text."""
    found = []
    for kw in keywords:
        if re.search(r"\b" + re.escape(kw) + r"\b", text):
            found.append(kw)
    return found


def _find_numeric_signals(text: str) -> list[int]:
    """
    Extract numeric hiring quantities from text.
    Handles patterns like '500 engineers', '1,000 hires', '5k employees', etc.
    Returns a list of integers (may be empty).
    """
    numbers = []
    for pattern in NUMERIC_PATTERNS:
        for match in re.finditer(pattern, text, re.IGNORECASE):
            raw = match.group(1).replace(",", "")
            # Handle k-notation (e.g. "5k")
            if raw.lower().endswith("k"):
                val = parse_k_notation(raw)
            else:
                try:
                    val = int(raw)
                except ValueError:
                    val = None
            if val and val >= 100:   # ignore tiny numbers (not mass hiring)
                numbers.append(val)
    return list(set(numbers))


def parse_article(article: dict) -> ParsedArticle:
    """
    Parse a raw article dict (from the fetcher) into a ParsedArticle.
    The full_text is title + space + summary (both already lowercased by fetcher).
    """
    company = article.get("company", "")
    title = article.get("title", "")
    link = article.get("link", "")
    published = article.get("published")
    summary = article.get("summary", "")
    full_text = f"{title} {summary}".strip()

    strong = _find_keywords(full_text, STRONG_HIRING_KEYWORDS)
    moderate = _find_keywords(full_text, MODERATE_HIRING_KEYWORDS)
    weak = _find_keywords(full_text, WEAK_HIRING_KEYWORDS)
    numeric = _find_numeric_signals(full_text)

    # Check if any keyword appears in the title specifically
    title_hit = bool(
        _find_keywords(title, STRONG_HIRING_KEYWORDS)
        or _find_keywords(title, MODERATE_HIRING_KEYWORDS)
    )

    return ParsedArticle(
        company=company,
        title=title,
        link=link,
        published=published,
        full_text=full_text,
        strong_matches=strong,
        moderate_matches=moderate,
        weak_matches=weak,
        numeric_signals=numeric,
        title_has_keyword=title_hit,
    )


def parse_articles(articles: list[dict]) -> list[ParsedArticle]:
    """Batch-parse a list of raw article dicts."""
    return [parse_article(a) for a in articles]
