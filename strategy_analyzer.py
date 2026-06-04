from groq import Groq
import json
from config import GROQ_API_KEY, BATCH_SIZE

client = Groq(api_key=GROQ_API_KEY)
MODEL = "llama-3.1-8b-instant"

SYSTEM_PROMPT = """You are an expert options trader. Extract every actionable options/trading strategy from the Reddit posts below.

Return a JSON array. Each item must have:
{
  "strategy_name": "e.g. Iron Condor, Covered Call, Wheel, Bull Put Spread",
  "strategy_type": "income|directional|neutral|hedge|speculative",
  "ticker": "symbol or 'various'",
  "direction": "bullish|bearish|neutral",
  "legs": [{"action":"buy|sell","type":"call|put|shares","strike":"price or ATM/OTM/ITM","expiration":"date or DTE","quantity":"N"}],
  "entry_conditions": "when to enter",
  "exit_conditions": "profit target or stop loss",
  "max_profit": "$ or %",
  "max_loss": "$ or undefined",
  "risk_reward": "ratio",
  "capital_required": "approx $",
  "claimed_result": "what poster claimed e.g. +$500, 40% win rate",
  "timeframe": "trade duration",
  "notes": "key tips or warnings",
  "replication_steps": ["Step 1","Step 2","Step 3"],
  "confidence": "high|medium|low",
  "post_id": "the POST_ID value from the post header"
}

confidence=high: clear rules + realistic returns. confidence=low: vague or >100% gains claimed quickly.
Return [] if no strategies found. Return ONLY valid JSON, no markdown."""


def _format_post(post: dict) -> str:
    lines = [
        f"POST_ID: {post['id']}",
        f"TITLE: {post['title']}",
        f"SCORE: {post['score']}",
        f"FLAIR: {post.get('flair', '')}",
    ]
    if post.get("selftext"):
        lines.append(f"BODY: {post['selftext'][:800]}")
    return "\n".join(lines)


def _analyze_batch(posts: list[dict]) -> list[dict]:
    combined = "\n\n---\n\n".join(_format_post(p) for p in posts)
    prompt = f"Analyze these {len(posts)} Reddit posts and extract all options strategies:\n\n{combined}"

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt},
            ],
            temperature=0.1,
            max_tokens=2048,
            response_format={"type": "json_object"},
        )
        raw = response.choices[0].message.content.strip()
        parsed = json.loads(raw)

        # Unwrap if Groq wrapped in an object
        if isinstance(parsed, dict):
            strategies = next((v for v in parsed.values() if isinstance(v, list)), [])
        else:
            strategies = parsed if isinstance(parsed, list) else []

        # Build a lookup so we can attach metadata from the right post
        post_by_id = {p["id"]: p for p in posts}

        for s in strategies:
            pid = s.pop("post_id", None)
            source = post_by_id.get(pid) or posts[0]
            s["reddit_url"] = source["url"]
            s["reddit_score"] = source["score"]
            s["reddit_author"] = source["author"]
            s["subreddit"] = source["subreddit"]

        return strategies

    except json.JSONDecodeError:
        return []
    except Exception as e:
        print(f"  [api error] {e}")
        return []


def analyze_posts(posts: list[dict], progress_callback=None) -> list[dict]:
    all_strategies = []
    batches = [posts[i:i + BATCH_SIZE] for i in range(0, len(posts), BATCH_SIZE)]

    completed = 0
    for batch in batches:
        strategies = _analyze_batch(batch)
        all_strategies.extend(strategies)
        completed += len(batch)
        if progress_callback:
            progress_callback(completed, len(posts), f"batch of {len(batch)}")

    return all_strategies
