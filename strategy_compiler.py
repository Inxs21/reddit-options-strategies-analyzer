import json
import os
import csv
from datetime import datetime
from collections import defaultdict
from config import OUTPUT_DIR


def _ensure_output_dir():
    os.makedirs(OUTPUT_DIR, exist_ok=True)


def _timestamp() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")


def deduplicate(strategies: list[dict]) -> list[dict]:
    """Remove near-duplicate strategies (same name + ticker + same Reddit URL)."""
    seen = set()
    unique = []
    for s in strategies:
        key = (
            s.get("strategy_name", "").lower(),
            s.get("ticker", "").upper(),
            s.get("reddit_url", ""),
        )
        if key not in seen:
            seen.add(key)
            unique.append(s)
    return unique


def rank_strategies(strategies: list[dict]) -> list[dict]:
    """Sort strategies by confidence then by Reddit score."""
    confidence_order = {"high": 0, "medium": 1, "low": 2}
    return sorted(
        strategies,
        key=lambda s: (
            confidence_order.get(s.get("confidence", "low"), 2),
            -s.get("reddit_score", 0),
        ),
    )


def save_json(strategies: list[dict], filename: str | None = None) -> str:
    _ensure_output_dir()
    filename = filename or f"strategies_{_timestamp()}.json"
    path = os.path.join(OUTPUT_DIR, filename)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(strategies, f, indent=2, ensure_ascii=False)
    return path


def save_csv(strategies: list[dict], filename: str | None = None) -> str:
    _ensure_output_dir()
    filename = filename or f"strategies_{_timestamp()}.csv"
    path = os.path.join(OUTPUT_DIR, filename)

    flat_fields = [
        "strategy_name", "strategy_type", "ticker", "direction",
        "entry_conditions", "exit_conditions", "max_profit", "max_loss",
        "risk_reward", "capital_required", "claimed_result", "timeframe",
        "notes", "confidence", "reddit_url", "reddit_score", "reddit_author",
        "subreddit",
    ]

    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=flat_fields, extrasaction="ignore")
        writer.writeheader()
        for s in strategies:
            writer.writerow({k: s.get(k, "") for k in flat_fields})
    return path


def group_by_strategy_type(strategies: list[dict]) -> dict[str, list[dict]]:
    groups: dict[str, list[dict]] = defaultdict(list)
    for s in strategies:
        name = s.get("strategy_name", "Unknown")
        groups[name].append(s)
    return dict(groups)


def summary_report(strategies: list[dict]) -> str:
    if not strategies:
        return "No strategies found."

    total = len(strategies)
    by_confidence = defaultdict(int)
    by_type = defaultdict(int)
    by_subreddit = defaultdict(int)
    high_conf = []

    for s in strategies:
        by_confidence[s.get("confidence", "unknown")] += 1
        by_type[s.get("strategy_name", "Unknown")] += 1
        by_subreddit[s.get("subreddit", "?")] += 1
        if s.get("confidence") == "high":
            high_conf.append(s)

    lines = [
        f"STRATEGY ANALYSIS SUMMARY",
        f"=" * 50,
        f"Total strategies found: {total}",
        f"",
        f"By confidence:",
        f"  High:   {by_confidence['high']}",
        f"  Medium: {by_confidence['medium']}",
        f"  Low:    {by_confidence['low']}",
        f"",
        f"By subreddit:",
    ]
    for sub, count in sorted(by_subreddit.items(), key=lambda x: -x[1]):
        lines.append(f"  r/{sub}: {count}")

    lines += ["", "Top strategy types:"]
    for name, count in sorted(by_type.items(), key=lambda x: -x[1])[:10]:
        lines.append(f"  {name}: {count}")

    if high_conf:
        lines += ["", "HIGH CONFIDENCE STRATEGIES:"]
        for s in high_conf[:5]:
            lines.append(f"  * {s['strategy_name']} on {s.get('ticker','?')} - {s.get('claimed_result','?')}")
            lines.append(f"    Source: {s.get('reddit_url','')}")

    return "\n".join(lines)


def _s(val) -> str:
    """Stringify and strip non-ASCII for Windows terminal safety."""
    return str(val).encode("ascii", errors="ignore").decode("ascii")


def format_strategy_card(s: dict) -> str:
    lines = [
        f"+- {_s(s.get('strategy_name','Unknown')).upper()} " + "-" * 40,
        f"|  Ticker:      {_s(s.get('ticker','?'))}",
        f"|  Direction:   {_s(s.get('direction','?'))}  |  Type: {_s(s.get('strategy_type','?'))}",
        f"|  Confidence:  {_s(s.get('confidence','?')).upper()}",
        f"|  Claimed:     {_s(s.get('claimed_result','N/A'))}",
        f"|  Capital:     {_s(s.get('capital_required','N/A'))}",
        f"|  Max Profit:  {_s(s.get('max_profit','N/A'))}  |  Max Loss: {_s(s.get('max_loss','N/A'))}",
        f"|  Risk/Reward: {_s(s.get('risk_reward','N/A'))}",
        f"|  Timeframe:   {_s(s.get('timeframe','N/A'))}",
        f"|",
    ]

    if s.get("legs"):
        lines.append("|  LEGS:")
        for leg in s["legs"]:
            lines.append(
                f"|    {_s(leg.get('action','?')).upper()} {_s(leg.get('quantity','1'))}x "
                f"{_s(leg.get('strike','?'))} {_s(leg.get('type','?')).upper()} "
                f"exp {_s(leg.get('expiration','?'))}"
            )
        lines.append("|")

    if s.get("entry_conditions"):
        lines.append(f"|  ENTRY:  {_s(s['entry_conditions'])}")
    if s.get("exit_conditions"):
        lines.append(f"|  EXIT:   {_s(s['exit_conditions'])}")
    if s.get("notes"):
        lines.append(f"|  NOTES:  {_s(s['notes'])[:200]}")

    if s.get("replication_steps"):
        lines.append("|")
        lines.append("|  HOW TO REPLICATE:")
        for step in s["replication_steps"]:
            lines.append(f"|    {_s(step)}")

    lines.append(f"|")
    lines.append(f"|  Source: r/{_s(s.get('subreddit','?'))} | Score: {s.get('reddit_score',0)}")
    lines.append(f"|  URL: {_s(s.get('reddit_url',''))}")
    lines.append("+" + "-" * 60)
    return "\n".join(lines)
