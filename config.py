import os
from dotenv import load_dotenv

load_dotenv()

REDDIT_USER_AGENT = "OptionsStrategyBot/1.0 by personal-use"
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Subreddits to monitor for options strategies
TARGET_SUBREDDITS = [
    "options",
]

# Keywords that signal a post likely contains a strategy
STRATEGY_KEYWORDS = [
    "strategy", "trade", "profit", "gain", "return", "play",
    "calls", "puts", "spread", "iron condor", "straddle", "strangle",
    "covered call", "cash secured put", "CSP", "CC", "wheel",
    "debit spread", "credit spread", "butterfly", "calendar spread",
    "LEAPS", "diagonal", "collar", "scalp", "swing",
    "IV crush", "theta", "delta", "gamma", "vega",
    "expiry", "expiration", "strike", "premium", "IV", "OTM", "ITM", "ATM",
]

# How many posts to fetch per subreddit per run
POSTS_PER_SUBREDDIT = 15

# Minimum upvotes for a post to be considered
MIN_UPVOTES = 10

# How many posts to bundle into one Groq API call
BATCH_SIZE = 5

# Where to save compiled strategies
OUTPUT_DIR = "strategies"
