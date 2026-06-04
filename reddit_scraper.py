import requests
import time
from datetime import datetime
from config import REDDIT_USER_AGENT, TARGET_SUBREDDITS, STRATEGY_KEYWORDS, POSTS_PER_SUBREDDIT, MIN_UPVOTES

SESSION = requests.Session()
SESSION.headers.update({"User-Agent": REDDIT_USER_AGENT})


def _get(url: str, params: dict = None) -> dict | None:
    try:
        resp = SESSION.get(url, params=params, timeout=15)
        if resp.status_code == 429:
            time.sleep(3)
            resp = SESSION.get(url, params=params, timeout=15)
        resp.raise_for_status()
        return resp.json()
    except Exception as e:
        print(f"  [warn] {e}")
        return None


def _is_strategy_post(title: str, body: str) -> bool:
    text = (title + " " + body).lower()
    return any(kw.lower() in text for kw in STRATEGY_KEYWORDS)


def _parse_post(post_data: dict, subreddit: str) -> dict | None:
    score = post_data.get("score", 0)
    title = post_data.get("title", "")
    body = post_data.get("selftext", "")

    if score < MIN_UPVOTES:
        return None
    if not _is_strategy_post(title, body):
        return None

    return {
        "id": post_data.get("id", ""),
        "subreddit": subreddit,
        "title": title,
        "author": post_data.get("author", "[deleted]"),
        "score": score,
        "upvote_ratio": post_data.get("upvote_ratio", 0),
        "url": f"https://reddit.com{post_data.get('permalink', '')}",
        "created_utc": datetime.utcfromtimestamp(post_data.get("created_utc", 0)).isoformat(),
        "selftext": body[:1500],
        "flair": post_data.get("link_flair_text") or "",
    }


def scrape_subreddit(subreddit_name: str, sort: str = "hot") -> list[dict]:
    data = _get(
        f"https://www.reddit.com/r/{subreddit_name}/{sort}.json",
        params={"limit": 50},
    )
    if not data:
        return []

    posts = []
    for child in data["data"]["children"]:
        post = _parse_post(child["data"], subreddit_name)
        if post:
            posts.append(post)
        if len(posts) >= POSTS_PER_SUBREDDIT:
            break
    return posts


def scrape_all(sort: str = "hot", subreddits: list[str] | None = None) -> list[dict]:
    targets = subreddits or TARGET_SUBREDDITS
    all_posts = []
    for sub in targets:
        try:
            posts = scrape_subreddit(sub, sort=sort)
            all_posts.extend(posts)
        except Exception as e:
            print(f"  [warn] Could not scrape r/{sub}: {e}")
    return all_posts


def search_reddit(query: str, subreddits: list[str] | None = None, limit: int = 15) -> list[dict]:
    targets = subreddits or TARGET_SUBREDDITS
    results = []
    for sub in targets:
        try:
            data = _get(
                f"https://www.reddit.com/r/{sub}/search.json",
                params={"q": query, "restrict_sr": "true", "sort": "relevance", "limit": limit},
            )
            if not data:
                continue
            for child in data["data"]["children"]:
                post = _parse_post(child["data"], sub)
                if post:
                    results.append(post)
        except Exception as e:
            print(f"  [warn] Search failed on r/{sub}: {e}")
    return results
