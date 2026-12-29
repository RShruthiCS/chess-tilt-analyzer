import json
import time
from datetime import date
from pathlib import Path

import pandas as pd
from lichess_api import BASE, request

OUT = Path("data/raw/players.csv")
if OUT.exists():
    raise SystemExit("players.csv already exists. Delete it to resample.")

# Step 2: list recently finished arenas
FORMATS = ("bullet", "blitz", "rapid")

r = request("GET", f"{BASE}/api/tournament")
finished = r.json()["finished"]

arenas = []
for t in finished:
    if t["variant"]["key"] == "standard" and t["perf"]["key"] in FORMATS:
        arenas.append(t)

print(f"Kept {len(arenas)} of {len(finished)} finished arenas")

# Step 3: collect usernames
names = set()
for t in arenas:
    r = request("GET", f"{BASE}/api/tournament/{t['id']}/results", params={"nb": 200}, ndjson=True)
    for line in r.text.splitlines():
        if line.strip():
            player = json.loads(line)
            names.add(player["username"].lower())
    time.sleep(1)

print(f"Collected {len(names)} usernames")

# Step 4: look up the players, 300 at a time
names = sorted(names)
users = []
for i in range(0, len(names), 300):
    batch = names[i:i + 300]
    r = request("POST", f"{BASE}/api/users", data=",".join(batch))
    users.extend(r.json())
    time.sleep(1)

print(f"Looked up {len(users)} players")

def get_tier(rating):
    if rating < 1500: return "Under 1500"
    if rating < 1700: return "1500-1699"
    if rating < 2000: return "1700-1999"
    return "2000+"

# Step 5: filter players and assign tiers
rows = []
for user in users:
    perfs = user.get("perfs", {})
    blitz = perfs.get("blitz", {})

    if user.get("disabled") or user.get("tosViolation"):
        continue
    if user.get("title") == "BOT":
        continue
    # skip if no blitz games, or if the blitz rating is provisional
    if blitz.get("games",0) == 0 or blitz.get("prov"):
        continue
    # skip if total games are under 200
    total = 0
    for f in ("bullet", "blitz", "rapid", "classical"):
        total += perfs.get(f, {}).get("games", 0)

    if total < 200:
        continue
    
    rows.append({
        "username": user["id"],
        "blitz_rating": blitz["rating"],
        "tier": get_tier(blitz["rating"]),
    })

candidates = pd.DataFrame(rows)
print(candidates["tier"].value_counts())

# Step 6: pick 20 players per tier and save
candidates = candidates.sort_values("username")
players = candidates.groupby("tier").sample(n=20, random_state=42)
players = players.reset_index(drop=True)
players["player_id"] = [f"P{i:03d}" for i in range(1, len(players) + 1)]

arena_rows = []
for t in arenas:
    arena_rows.append({
        "arena_id": t["id"],
        "name": t["fullName"],
        "format": t["perf"]["key"],
        "sampled_on": date.today(),
    })

# players.csv is saved last, so it only exists if everything worked
pd.DataFrame(arena_rows).to_csv("data/raw/arenas.csv", index=False)
players.to_csv(OUT, index=False)
print(f"Saved {len(players)} players to {OUT}")
