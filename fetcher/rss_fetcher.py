"""
fetcher/rss_fetcher.py — Fetches and parses RSS feeds from Google News.

Returns a list of raw article dicts with title, link, published date, and summary.
"""

import time
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from typing import Optional
from urllib.parse import quote_plus

from config import (
    RSS_FEED_TEMPLATES,
    REQUEST_TIMEOUT,
    MAX_ARTICLES_PER_COMPANY,
    USER_AGENT,
)
from utils.helpers import setup_logger, clean_text

logger = setup_logger(__name__)


def _fetch_url(url: str) -> Optional[str]:
    """Download a URL and return raw text, or None on failure."""
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(req, timeout=REQUEST_TIMEOUT) as resp:
            return resp.read().decode("utf-8", errors="replace")
    except Exception as exc:
        logger.warning(f"Failed to fetch {url}: {exc}")
        return None


def _parse_rss(xml_text: str) -> list[dict]:
    """Parse an RSS XML string into a list of article dicts."""
    articles = []
    try:
        root = ET.fromstring(xml_text)
    except ET.ParseError as exc:
        logger.warning(f"XML parse error: {exc}")
        return articles

    channel = root.find("channel")
    if channel is None:
        return articles

    for item in channel.findall("item"):
        title_el = item.find("title")
        link_el = item.find("link")
        pub_el = item.find("pubDate")
        desc_el = item.find("description")

        title = clean_text(title_el.text or "") if title_el is not None else ""
        link = (link_el.text or "").strip() if link_el is not None else ""
        description = clean_text(desc_el.text or "") if desc_el is not None else ""

        published: Optional[datetime] = None
        if pub_el is not None and pub_el.text:
            try:
                published = parsedate_to_datetime(pub_el.text)
            except Exception:
                pass

        if title or link:
            articles.append(
                {
                    "title": title,
                    "link": link,
                    "published": published,
                    "summary": description,
                }
            )
    return articles


def fetch_articles_for_company(company: str) -> list[dict]:
    """
    Fetch news articles for a given company name using multiple RSS templates.
    Deduplicates by URL and caps at MAX_ARTICLES_PER_COMPANY.
    """
    encoded = quote_plus(company)
    seen_links: set[str] = set()
    all_articles: list[dict] = []

    for template in RSS_FEED_TEMPLATES:
        if len(all_articles) >= MAX_ARTICLES_PER_COMPANY:
            break

        url = template.format(company=encoded)
        logger.info(f"  Fetching RSS: {url}")
        raw = _fetch_url(url)
        if not raw:
            continue

        articles = _parse_rss(raw)
        for art in articles:
            link = art["link"]
            if link and link not in seen_links:
                seen_links.add(link)
                art["company"] = company
                all_articles.append(art)

        # Be polite to Google News — small sleep between requests
        time.sleep(1.0)

    logger.info(f"  → {len(all_articles)} unique articles fetched for '{company}'")
    return all_articles[:MAX_ARTICLES_PER_COMPANY]
