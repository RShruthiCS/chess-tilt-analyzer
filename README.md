# chess-tilt-analyzer

A Python, SQL, and Pandas data analysis project that explores how chess players perform by opening, color, and emotional state ("tilt")—measuring **actual vs. expected Elo score** across winning and losing streaks using live data from the [Lichess API](https://lichess.org/api).

## Project Goals
- Pull and parse real game histories from Lichess with proper rate limiting (`429` handling + `User-Agent` header).
- Avoid survivorship bias by building a **stratified sample** of players across multiple rating tiers (e.g., U1500, U1700, U2000, and Open arenas) instead of only top leaderboard accounts.
- Analyze **opening performance** and **post-loss tilt** using Elo expected score (`actual_score - expected_score`) rather than raw win rate alone.
- Keep data integrity clean by **flagging** casual and aborted games (`is_rated`, `is_aborted`) instead of blindly dropping them.

## Tech Stack
- **Python:** `requests`, `json`, `pandas`
- **Environment:** Google Colab (exploration) & VS Code (local scripts)
- **Database & SQL:** DuckDB / SQLite *(planned: session grouping, streaks, and `LAG` window functions)*

## Repository Structure
```text
chess-tilt-analyzer/
├── data/
│   ├── raw/                    # Raw NDJSON games (ignored by Git)
│   └── processed/              # Clean tables / DB files (ignored by Git)
├── notebooks/
│   └── 01_explore_api.ipynb    # API testing, JSON parsing, and exploration
├── src/
│   ├── fetch_games.py          # Lichess API client with rate limiting
│   ├── parse_games.py          # Safe nested JSON parsing & flags
│   └── build_dataset.py        # Pandas transformation & Elo expected score
├── sql/
│   ├── sessions_and_tilt.sql   # Session breaks, streaks, tilt metrics
│   └── openings_summary.sql    # Performance by opening and color
├── .gitignore
├── requirements.txt
└── README.md