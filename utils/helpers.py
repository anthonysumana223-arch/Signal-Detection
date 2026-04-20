"""
utils/helpers.py — Shared helper utilities for the signal detection system.
"""

import re
import logging
from datetime import datetime, timezone
from typing import Optional


def setup_logger(name: str, level: int = logging.INFO) -> logging.Logger:
    """Create a consistently formatted logger."""
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler()
        fmt = logging.Formatter(
            "%(asctime)s [%(levelname)s] %(name)s — %(message)s",
            datefmt="%H:%M:%S",
        )
        handler.setFormatter(fmt)
        logger.addHandler(handler)
    logger.setLevel(level)
    return logger


def now_iso() -> str:
    """Return current UTC time as an ISO-8601 string."""
    return datetime.now(timezone.utc).isoformat()


def clean_text(text: str) -> str:
    """Lowercase, collapse whitespace, strip HTML entities."""
    text = re.sub(r"<[^>]+>", " ", text)           # strip tags
    text = re.sub(r"&[a-z]+;", " ", text)           # strip HTML entities
    text = re.sub(r"\s+", " ", text).strip()
    return text.lower()


def normalize_company_name(name: str) -> str:
    """Return a URL-safe, lowercase query-friendly version of a company name."""
    return re.sub(r"[^\w\s]", "", name).strip()


def parse_k_notation(value: str) -> Optional[int]:
    """Convert '5k' → 5000, '1.5k' → 1500, etc."""
    match = re.fullmatch(r"([\d.]+)k", value.lower().strip())
    if match:
        return int(float(match.group(1)) * 1000)
    return None


def days_since(dt: Optional[datetime]) -> Optional[int]:
    """Return number of days between dt and now (UTC)."""
    if dt is None:
        return None
    now = datetime.now(timezone.utc)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return (now - dt).days


def truncate(text: str, max_len: int = 300) -> str:
    """Truncate text with an ellipsis if too long."""
    return text if len(text) <= max_len else text[:max_len].rstrip() + "…"
