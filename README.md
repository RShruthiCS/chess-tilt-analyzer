# chess-tilt-analyzer

**Do chess players tilt after losing, and does it change what they play?**

This project looks for an answer in real games from the [Lichess API](https://lichess.org/api), using 80 players across four rating tiers. It will end as a public dashboard of group results.

> **Status:** in progress. The repo is set up; data collection is next. There are no results yet.

## Questions
1. How does performance change after one loss, and after two or more in a row?
2. Do players leave their usual openings after losing?
3. Which openings do better than expected, by color and rating tier?
4. Do these patterns differ between bullet, blitz, rapid and classical?

## Approach
- **Measure:** `score_diff = actual_score - expected_score`. A win scores 1, a draw 0.5 and a loss 0. The expected score comes from the two players' ratings, so beating a much weaker player counts for little.
- **Sample:** 20 players at random from each tier (under 1500, 1500-1699, 1700-1999, 2000+). Names are found through recent Lichess arenas, and tiers come from each player's blitz rating.
- **Games:** up to 500 recent games per player, downloaded once so the results stay fixed.
- **Sessions:** a gap of 30 minutes or more starts a new session, and losing streaks reset with it.
- **Data quality:** casual and aborted games are flagged, not deleted, and filtered out in SQL at the end.
- **Uncertainty:** confidence intervals resample players, not games, because games by the same player are related.
- **Privacy:** usernames stay out of Git. Anything public uses IDs such as `P001`.

## Limitations
- The sample is players who enter arenas, not all Lichess players.
- Ratings lag behind current form, so a slump or hot streak can look like tilt or hide it.
- Players who stop after a loss have no next game in that session, so only those who kept playing are measured.
- Comparing games after wins and after losses within a limited history is slightly biased, and can hide a small effect.
- Some groups, especially classical, may have too few games for a clear answer.
- A drop after losses would be consistent with tilt, but would not prove it.

## Tech stack
Python (`requests`, `pandas`, `pyarrow`) and SQL (DuckDB). Planned: `matplotlib` and Streamlit for the dashboard.

## Planned structure
```text
chess-tilt-analyzer/
├── data/
│   ├── raw/                    # Players and raw games (ignored by Git)
│   ├── processed/              # Clean dataset (ignored by Git)
│   └── results/                # Small CSVs for the dashboard
├── src/
│   ├── lichess_api.py          # Shared request helper with rate limiting
│   ├── sample_players.py       # Picks 20 players per tier
│   ├── fetch_games.py          # Downloads each player's games
│   ├── parse_games.py          # Turns each game into one flat row
│   ├── build_dataset.py        # Builds games.parquet
│   └── analyze.py              # Runs the SQL and saves results
├── sql/
│   ├── sessions_and_tilt.sql   # Sessions, streaks and player state
│   ├── opening_switching.sql   # Unusual opening choices
│   └── openings_summary.sql    # Performance by opening and color
├── app.py                      # Streamlit dashboard
├── requirements.txt
└── README.md
```

## Setup
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```
