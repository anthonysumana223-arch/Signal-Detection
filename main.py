#!/usr/bin/env python3
"""
main.py — CLI runner for the Signal Detection system.

Examples:
    # Run with defaults (data/companies.json)
    python main.py

    # Pass companies inline
    python main.py --companies "Infosys" "TCS" "Wipro"

    # Load from a custom JSON file
    python main.py --input data/companies.json

    # Output to a custom path
    python main.py --companies "Google India" --output results/my_signals.json

    # Quiet mode (errors only)
    python main.py --quiet

    # Show results summary table in terminal
    python main.py --summary
"""

import argparse
import json
import logging
import os
import sys
from dataclasses import asdict
from datetime import datetime

# ── Make sure project root is on sys.path ──────────────────────────────────────
sys.path.insert(0, os.path.dirname(__file__))

from signals.mass_hiring import detect_mass_hiring
from output.output_handler import save_signals
from utils.helpers import setup_logger

logger = setup_logger("main")


# ── CLI argument parsing ───────────────────────────────────────────────────────

def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="signal_detector",
        description="Vikaas.ai — Mass Hiring Signal Detector",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=__doc__,
    )
    group = p.add_mutually_exclusive_group()
    group.add_argument(
        "--companies", "-c",
        nargs="+",
        metavar="COMPANY",
        help="One or more company names to scan (space-separated).",
    )
    group.add_argument(
        "--input", "-i",
        metavar="FILE",
        default="data/companies.json",
        help="Path to a JSON file with a 'companies' key (default: data/companies.json).",
    )
    p.add_argument(
        "--output", "-o",
        metavar="FILE",
        default=None,
        help="Override the JSON output path (default: output/signals.json).",
    )
    p.add_argument(
        "--summary", "-s",
        action="store_true",
        help="Print a formatted results summary table to stdout after running.",
    )
    p.add_argument(
        "--quiet", "-q",
        action="store_true",
        help="Suppress info logs (errors only).",
    )
    p.add_argument(
        "--demo",
        action="store_true",
        help=(
            "Run on built-in mock articles (no network needed). "
            "Great for testing the full pipeline offline."
        ),
    )
    p.add_argument(
        "--min-score",
        type=int,
        default=None,
        metavar="N",
        help="Override the minimum confidence score threshold (0–100).",
    )
    return p


# ── Helpers ────────────────────────────────────────────────────────────────────

def load_companies_from_file(path: str) -> list[str]:
    if not os.path.exists(path):
        logger.error(f"Company file not found: {path}")
        sys.exit(1)
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    companies = data.get("companies", [])
    if not companies:
        logger.error("No 'companies' key or empty list in input file.")
        sys.exit(1)
    return companies


def print_summary(signals) -> None:
    if not signals:
        print("\n  ⚠  No signals detected above the minimum threshold.\n")
        return

    col_w = [30, 10, 55]
    sep = "  " + "─" * col_w[0] + "──" + "─" * col_w[1] + "──" + "─" * col_w[2]
    header = (
        f"\n  {'Company':<{col_w[0]}}  {'Score':>{col_w[1]}}  {'Reason':<{col_w[2]}}"
    )
    print(f"\n  {'═'*97}")
    print(f"  {'MASS HIRING SIGNALS DETECTED':^97}")
    print(f"  {'═'*97}")
    print(header)
    print(sep)
    for sig in signals:
        company = sig.company[:col_w[0]]
        reason = sig.reason[:col_w[2]]
        print(f"  {company:<{col_w[0]}}  {sig.signal_score:>{col_w[1]}}  {reason:<{col_w[2]}}")
    print(sep)
    print(f"\n  Total: {len(signals)} signal(s) detected.\n")


# ── Main ───────────────────────────────────────────────────────────────────────

def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    # Log level
    if args.quiet:
        logging.disable(logging.INFO)

    # Override minimum score if requested
    if args.min_score is not None:
        import config
        config.MIN_SCORE_TO_EMIT = args.min_score
        logger.info(f"Minimum score threshold set to {args.min_score}")

    # ── Demo mode (no network required) ───────────────────────────────────────
    if args.demo:
        logger.info("Running in DEMO mode with built-in mock articles …")
        import sys
        sys.path.insert(0, os.path.dirname(__file__))
        from data.mock_articles import MOCK_ARTICLES
        from parser.article_parser import parse_articles
        from scorer.signal_scorer import score_articles

        companies_in_mock = list(dict.fromkeys(a["company"] for a in MOCK_ARTICLES))
        logger.info(f"Mock companies: {', '.join(companies_in_mock)}")
        parsed = parse_articles(MOCK_ARTICLES)
        signals = score_articles(parsed)

        if signals:
            logger.info(f"Total signals detected: {len(signals)}")
        else:
            logger.warning("No signals found above the minimum threshold.")

        if args.output:
            import config
            config.JSON_OUTPUT_FILE = args.output
            os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)

        paths = save_signals(signals)
        logger.info(f"Results saved → JSON: {paths['json']}  |  SQLite: {paths['sqlite']}")

        if args.summary:
            print_summary(signals)
        return

    # ── Normal mode ────────────────────────────────────────────────────────────
    # Resolve company list
    if args.companies:
        companies = args.companies
    else:
        companies = load_companies_from_file(args.input)

    logger.info(f"Starting scan for {len(companies)} company/companies …")
    logger.info(f"Companies: {', '.join(companies)}")

    # Run signal detection
    signals = detect_mass_hiring(companies)

    if not signals:
        logger.warning("No signals found above the minimum threshold.")
    else:
        logger.info(f"Total signals detected: {len(signals)}")

    # Save outputs (override JSON path if user specified)
    if args.output:
        import config
        config.JSON_OUTPUT_FILE = args.output
        os.makedirs(os.path.dirname(args.output) or ".", exist_ok=True)

    paths = save_signals(signals)
    logger.info(f"Results saved → JSON: {paths['json']}  |  SQLite: {paths['sqlite']}")

    # Optional summary table
    if args.summary:
        print_summary(signals)


if __name__ == "__main__":
    main()
