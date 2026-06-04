# Reddit Options Strategy Analyzer

Scrapes Reddit for options trading strategies (text, comments, screenshots), analyzes them with Claude AI, and compiles actionable replication guides.

## Quick Setup

1. **Double-click `setup.bat`** — installs dependencies and opens `.env` for you to fill in.

2. **Add your API keys to `.env`:**

   - **Reddit API** → go to https://www.reddit.com/prefs/apps, click "create another app", select **script**, fill in name and `http://localhost:8080` as redirect. Copy the client ID (under the app name) and secret.
   - **Anthropic API** → go to https://console.anthropic.com, create an API key.

3. **Run it:**

```bash
# Scan hot posts across all options subreddits
python main.py scan

# Scan top posts of the week
python main.py scan --sort top

# Search for a specific strategy
python main.py search "iron condor weekly SPX"
python main.py search "covered call profit"
python main.py search "wheel strategy"

# Show all strategy cards (detailed output)
python main.py scan --verbose

# Scan only specific subreddits
python main.py scan --subreddits options,thetagang

# View previously saved results
python main.py view
python main.py view --confidence high
python main.py view --ticker SPY
python main.py view --strategy-type "iron condor"
```

## What It Does

- Scrapes **r/options, r/thetagang, r/wallstreetbets, r/Daytrading, r/stocks** and more
- Filters posts by options strategy keywords (calls, puts, spreads, theta plays, etc.)
- Sends post text **and attached screenshots/images** to Claude for analysis
- Extracts for each strategy:
  - **Legs** (buy/sell, strike, expiration, quantity)
  - **Entry & exit conditions**
  - **Max profit / max loss / risk-reward**
  - **Capital required**
  - **Step-by-step replication guide**
  - **Confidence score** (high/medium/low based on claim credibility)
- Saves results as **JSON + CSV** in `strategies/` folder

## Output Files

All results saved to `strategies/`:
- `strategies_YYYYMMDD_HHMMSS.json` — full data with all fields
- `strategies_YYYYMMDD_HHMMSS.csv` — flat table, easy to open in Excel

## Subreddits Monitored

| Subreddit | Focus |
|-----------|-------|
| r/options | Options strategies, Greeks, analysis |
| r/thetagang | Theta/premium selling (CSP, CC, IC, wheel) |
| r/wallstreetbets | High-risk plays, YOLO trades (skepticism warranted) |
| r/Daytrading | Intraday strategies |
| r/stocks | Stock + options combo trades |
| r/investing | Long-term options strategies |
| r/optionstrading | General options discussion |

## Confidence Levels

- **HIGH** — Clear entry/exit rules, realistic returns, credible screenshot
- **MEDIUM** — Strategy is defined but some details are missing
- **LOW** — Vague, extraordinary claims, or unverifiable screenshot

> **Disclaimer:** This tool is for educational research only. Always do your own due diligence. Past profits shown on Reddit do not guarantee future results. Options trading involves significant risk of loss.
