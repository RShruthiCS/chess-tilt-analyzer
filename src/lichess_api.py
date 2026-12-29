import time
import requests

BASE = "https://lichess.org"
HEADERS = {"User-Agent": "chess-tilt-analyzer (student project)"}


def request(method, url, params=None, data=None, ndjson=False):
    headers = dict(HEADERS)
    if ndjson:
        headers["Accept"] = "application/x-ndjson"
    for attempt in range(5):
        r = requests.request(method, url, params=params, data=data,
                             headers=headers, timeout=120)
        if r.status_code == 429:
            print("Rate limited, waiting 65 seconds...")
            time.sleep(65)
            continue
        r.raise_for_status()
        return r
    raise RuntimeError(f"Still rate limited: {url}")