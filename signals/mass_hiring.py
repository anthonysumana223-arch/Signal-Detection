"""
signals/mass_hiring.py — Mass Hiring / Scale-Up Signal Detector

This is the top-level signal module.  It wires together:
  fetcher → parser → scorer → (returned as list[ScoredSignal])

Usage (direct):
    from signals.mass_hiring import detect_mass_hiring
    signals = detect_mass_hiring(["Infosys", "TCS", "Wipro"])
"""

from fetcher.rss_fetcher import fetch_articles_for_company
from parser.article_parser import parse_articles
from scorer.signal_scorer import score_articles, ScoredSignal
from utils.helpers import setup_logger

logger = setup_logger(__name__)


def detect_mass_hiring(companies: list[str]) -> list[ScoredSignal]:
    """
    Run the mass hiring detection pipeline for a list of company names.

    Pipeline:
      1. Fetch RSS news articles for each company
      2. Parse articles for hiring keywords and numeric signals
      3. Score each article and filter by minimum threshold
      4. Return sorted list of ScoredSignal objects

    Args:
        companies: List of company name strings (e.g. ["Infosys", "Google India"])

    Returns:
        List of ScoredSignal objects, sorted by score descending.
    """
    all_signals: list[ScoredSignal] = []

    for company in companies:
        logger.info(f"[{company}] Starting signal detection …")
        try:
            articles = fetch_articles_for_company(company)
            if not articles:
                logger.info(f"[{company}] No articles found — skipping.")
                continue

            parsed = parse_articles(articles)
            signals = score_articles(parsed)

            logger.info(f"[{company}] {len(signals)} signal(s) detected above threshold.")
            all_signals.extend(signals)

        except Exception as exc:
            logger.error(f"[{company}] Unexpected error: {exc}", exc_info=True)

    # Final sort across all companies
    all_signals.sort(key=lambda s: s.signal_score, reverse=True)
    return all_signals
