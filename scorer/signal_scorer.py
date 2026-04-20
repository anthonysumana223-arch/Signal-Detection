"""
scorer/signal_scorer.py — Computes a confidence score (0–100) for each ParsedArticle.

Scoring breakdown:
  - Strong keyword match   → +25 per keyword (capped at 2)
  - Moderate keyword match → +12 per keyword (capped at 3)
  - Weak keyword match     → +5  per keyword (capped at 3)
  - Numeric hiring signal  → +20 per number found (capped at 2)
  - Large number bonus     → +10 if any figure > 1000
  - Title keyword hit      → +10
  - Recency bonus          → +8  if published within 7 days
  Final score is clamped to [0, 100].
"""

from datetime import datetime, timezone
from dataclasses import dataclass
from typing import Optional

from config import SCORE_WEIGHTS, MIN_SCORE_TO_EMIT
from parser.article_parser import ParsedArticle
from utils.helpers import setup_logger, days_since

logger = setup_logger(__name__)


@dataclass
class ScoredSignal:
    company: str
    signal_type: str
    source_url: str
    title: str
    matched_keywords: list[str]
    numeric_signals: list[int]
    signal_score: int
    detected_at: str
    reason: str
    published: Optional[datetime]


def _build_reason(parsed: ParsedArticle, score: int) -> str:
    parts = []
    if parsed.strong_matches:
        parts.append(f"Strong keywords: {', '.join(parsed.strong_matches[:3])}")
    if parsed.numeric_signals:
        parts.append(f"Numeric signals: {', '.join(str(n) for n in parsed.numeric_signals[:3])}")
    if parsed.moderate_matches:
        parts.append(f"Moderate keywords: {', '.join(parsed.moderate_matches[:3])}")
    if parsed.title_has_keyword:
        parts.append("Keyword found in headline")
    if not parts:
        parts.append("General hiring-related content detected")
    return "; ".join(parts) + f" (score={score})"


def score_article(parsed: ParsedArticle) -> Optional[ScoredSignal]:
    """
    Score a ParsedArticle and return a ScoredSignal, or None if score < threshold.
    """
    w = SCORE_WEIGHTS
    score = 0

    # Strong keywords (cap at 2 matches)
    strong_count = min(len(parsed.strong_matches), 2)
    score += strong_count * w["strong_keyword"]

    # Moderate keywords (cap at 3)
    moderate_count = min(len(parsed.moderate_matches), 3)
    score += moderate_count * w["moderate_keyword"]

    # Weak keywords (cap at 3)
    weak_count = min(len(parsed.weak_matches), 3)
    score += weak_count * w["weak_keyword"]

    # Numeric hiring signals (cap at 2)
    numeric_count = min(len(parsed.numeric_signals), 2)
    score += numeric_count * w["numeric_signal"]

    # Large-number bonus
    if any(n > 1000 for n in parsed.numeric_signals):
        score += w["large_number"]

    # Title hit bonus
    if parsed.title_has_keyword:
        score += w["title_match"]

    # Recency bonus (≤ 7 days old)
    age = days_since(parsed.published)
    if age is not None and age <= 7:
        score += w["recency_bonus"]

    # Clamp
    score = min(score, w["max_score"])

    if score < MIN_SCORE_TO_EMIT:
        return None

    all_matched = (
        parsed.strong_matches
        + parsed.moderate_matches
        + parsed.weak_matches
    )

    from utils.helpers import now_iso
    return ScoredSignal(
        company=parsed.company,
        signal_type="mass_hiring",
        source_url=parsed.link,
        title=parsed.title,
        matched_keywords=list(dict.fromkeys(all_matched)),   # dedup, preserve order
        numeric_signals=parsed.numeric_signals,
        signal_score=score,
        detected_at=now_iso(),
        reason=_build_reason(parsed, score),
        published=parsed.published,
    )


def score_articles(parsed_articles: list[ParsedArticle]) -> list[ScoredSignal]:
    """Score a batch and return only signals above the threshold, sorted by score desc."""
    signals = []
    for p in parsed_articles:
        sig = score_article(p)
        if sig:
            signals.append(sig)
    signals.sort(key=lambda s: s.signal_score, reverse=True)
    return signals
