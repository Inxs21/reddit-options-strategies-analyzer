#!/usr/bin/env python3
"""
Reddit Options Strategy Analyzer
Scrapes Reddit for options trading strategies, analyzes them with Groq AI (free),
and compiles actionable replication guides.
"""
import sys
import os
import argparse

import config
from reddit_scraper import scrape_all, search_reddit
from strategy_analyzer import analyze_posts
from strategy_compiler import (
    deduplicate, rank_strategies, save_json, save_csv,
    summary_report, format_strategy_card,
)


def _p(text: str) -> str:
    """Strip non-ASCII so Windows cp1252 terminal doesn't crash."""
    return str(text).encode("ascii", errors="ignore").decode("ascii")


def validate_env():
    if not config.GROQ_API_KEY or config.GROQ_API_KEY == "your_groq_api_key_here":
        print("ERROR: Missing GROQ_API_KEY in .env file")
        print("Get a free key at: https://console.groq.com")
        sys.exit(1)


def cmd_scan(args):
    print("=" * 60)
    print("  Reddit Options Strategy Scanner")
    print("=" * 60)

    subreddits = args.subreddits.split(",") if args.subreddits else None

    print(f"\nScraping Reddit ({args.sort} posts)...")
    posts = scrape_all(sort=args.sort, subreddits=subreddits)
    print(f"Scraped {len(posts)} relevant posts\n")

    if not posts:
        print("No posts matched strategy keywords. Try --sort new or different subreddits.")
        return

    print(f"Analyzing {len(posts)} posts with Groq AI...")
    strategies = analyze_posts(posts, progress_callback=_print_progress)

    strategies = deduplicate(strategies)
    strategies = rank_strategies(strategies)
    print(f"\nExtracted {len(strategies)} unique strategies")

    _display_and_save(strategies, args)


def cmd_search(args):
    print("=" * 60)
    print(f"  Searching Reddit: '{args.query}'")
    print("=" * 60)

    subreddits = args.subreddits.split(",") if args.subreddits else None

    print("\nSearching Reddit...")
    posts = search_reddit(args.query, subreddits=subreddits, limit=args.limit)
    print(f"Found {len(posts)} posts\n")

    if not posts:
        print("No results found. Try a different query.")
        return

    print(f"Analyzing {len(posts)} posts with Groq AI...")
    strategies = analyze_posts(posts, progress_callback=_print_progress)

    strategies = deduplicate(strategies)
    strategies = rank_strategies(strategies)
    print(f"\nExtracted {len(strategies)} unique strategies")

    _display_and_save(strategies, args)


def _print_progress(current, total, title):
    bar_len = 30
    filled = int(bar_len * current / total)
    bar = "#" * filled + "-" * (bar_len - filled)
    safe_title = title.encode("ascii", errors="ignore").decode("ascii")[:40].ljust(40)
    print(f"\r  [{bar}] {current}/{total}  {safe_title}", end="", flush=True)
    if current == total:
        print()


def _display_and_save(strategies, args):
    if not strategies:
        print("\nNo strategies extracted from the posts.")
        return

    print("\n" + "=" * 60)
    print("  STRATEGY SUMMARY TABLE")
    print("=" * 60)
    print(f"  {'Strategy':<25} {'Ticker':<8} {'Dir':<10} {'Conf':<8} {'Claimed':<20} {'Source'}")
    print("  " + "-" * 85)
    for s in strategies:
        print(
            f"  {_p(s.get('strategy_name','?'))[:25]:<25} "
            f"{_p(s.get('ticker','?'))[:8]:<8} "
            f"{_p(s.get('direction','?'))[:10]:<10} "
            f"{_p(s.get('confidence','?')).upper()[:6]:<8} "
            f"{_p(s.get('claimed_result','N/A'))[:20]:<20} "
            f"r/{_p(s.get('subreddit','?'))}"
        )

    if args.verbose or args.show_all:
        print()
        for s in strategies:
            print(format_strategy_card(s))
    else:
        print("\n(Use --verbose to see full strategy details)\n")
        if strategies:
            print("--- TOP STRATEGY ---")
            print(format_strategy_card(strategies[0]))

    print("\n" + summary_report(strategies))

    json_path = save_json(strategies)
    csv_path = save_csv(strategies)
    print(f"\nSaved:")
    print(f"  JSON: {json_path}")
    print(f"  CSV:  {csv_path}")


def cmd_view(args):
    import glob as glob_mod
    import json

    files = sorted(glob_mod.glob(os.path.join(config.OUTPUT_DIR, "*.json")), reverse=True)
    if not files:
        print("No saved strategy files found in ./strategies/")
        return

    if args.file:
        path = args.file
    else:
        print("Available strategy files:")
        for i, f in enumerate(files[:10], 1):
            print(f"  {i}. {os.path.basename(f)}")
        path = files[0]
        print(f"\nLoading latest: {os.path.basename(path)}")

    with open(path, encoding="utf-8") as f:
        strategies = json.load(f)

    strategies = rank_strategies(strategies)

    if args.confidence:
        strategies = [s for s in strategies if s.get("confidence") == args.confidence]
    if args.ticker:
        strategies = [s for s in strategies if args.ticker.upper() in s.get("ticker", "").upper()]
    if args.strategy_type:
        strategies = [s for s in strategies if args.strategy_type.lower() in s.get("strategy_name", "").lower()]

    print(f"{len(strategies)} strategies loaded\n")
    for s in strategies:
        print(format_strategy_card(s))


def build_parser():
    parser = argparse.ArgumentParser(
        prog="python main.py",
        description="Reddit Options Strategy Analyzer",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    scan_p = subparsers.add_parser("scan", help="Scan subreddits for strategies")
    scan_p.add_argument("--sort", choices=["hot", "new", "top", "rising"], default="hot")
    scan_p.add_argument("--subreddits", help="Comma-separated list (default: all configured)")
    scan_p.add_argument("--verbose", "-v", action="store_true", help="Show all strategy cards")
    scan_p.add_argument("--show-all", "-a", action="store_true")
    scan_p.set_defaults(func=cmd_scan)

    search_p = subparsers.add_parser("search", help="Search Reddit for a specific strategy")
    search_p.add_argument("query", help="e.g. 'iron condor SPX weekly'")
    search_p.add_argument("--subreddits", help="Comma-separated subreddits")
    search_p.add_argument("--limit", type=int, default=20, help="Posts per subreddit")
    search_p.add_argument("--verbose", "-v", action="store_true")
    search_p.add_argument("--show-all", "-a", action="store_true")
    search_p.set_defaults(func=cmd_search)

    view_p = subparsers.add_parser("view", help="View saved strategy files")
    view_p.add_argument("--file", "-f", help="Path to a specific JSON file")
    view_p.add_argument("--confidence", choices=["high", "medium", "low"])
    view_p.add_argument("--ticker", help="Filter by ticker symbol")
    view_p.add_argument("--strategy-type", help="Filter by strategy name substring")
    view_p.set_defaults(func=cmd_view)

    return parser


def main():
    validate_env()
    parser = build_parser()
    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
