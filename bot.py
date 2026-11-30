import feedparser
import requests
import json
import time
import os

NTFY_TOPIC = os.environ["NTFY_TOPIC"]
SEEN_FILE = "seen_headlines.json"

FEEDS = [
    "https://www.cfl.ca/feed/rss",
    "https://3downnation.com/feed/",
    "https://www.tsn.ca/rss/cfl.xml",
    "https://www.cbc.ca/webfeed/rss/rss-cfl",
]

TEAMS = {
    "lions": "BC Lions", "b.c.": "BC Lions",
    "stampeders": "Calgary Stampeders", "stamps": "Calgary Stampeders",
    "elks": "Edmonton Elks",
    "tiger-cats": "Hamilton Tiger-Cats", "ticats": "Hamilton Tiger-Cats",
    "alouettes": "Montreal Alouettes",
    "redblacks": "Ottawa Redblacks",
    "roughriders": "Saskatchewan Roughriders", "riders": "Saskatchewan Roughriders",
    "argonauts": "Toronto Argonauts", "argos": "Toronto Argonauts",
    "blue bombers": "Winnipeg Blue Bombers", "bombers": "Winnipeg Blue Bombers",
}

KEYWORDS = [
    "injur","a", "benched", "pulled", "sidelined", "questionable",
    "doubtful", "out for", "placed on", "depth chart",
    "starter", "starting", "replaced", "demoted", "promoted",
    "coach", "fired", "hired", "resigns", "released", "role",
]

def load_seen():
    if os.path.exists(SEEN_FILE):
        return set(json.load(open(SEEN_FILE)))
    return set()

def save_seen(seen):
    json.dump(sorted(seen), open(SEEN_FILE, "w"))

def match_teams(title):
    t = title.lower()
    return sorted({name for key, name in TEAMS.items() if key in t})

def is_relevant(title):
    t = title.lower()
    return any(k in t for k in KEYWORDS)

def send_alert(title, link, teams):
    team_str = ", ".join(teams) if teams else "CFL"
    try:
        requests.post(
            f"https://ntfy.sh/{NTFY_TOPIC}",
            data=title.encode("utf-8"),
            headers={
                "Title": f"CFL: {team_str}".encode("utf-8"),
                "Click": link,
                "Priority": "high",
                "Tags": "football",
            },
            timeout=15,
        )
    except Exception as e:
        print(f"Alert failed: {e}")

def check_feeds(seen):
    for url in FEEDS:
        try:
            resp = requests.get(url, timeout=15, headers={"User-Agent": "Mozilla/5.0"})
            feed = feedparser.parse(resp.content)
        except Exception as e:
            print(f"Skipping {url}: {e}")
            continue
        print(f"{url}: {len(feed.entries)} entries")
        for entry in feed.entries[:10]:
            eid = entry.get("id", entry.link)
            if eid in seen:
                continue
            seen.add(eid)
            if is_relevant(entry.title):
                send_alert(entry.title, entry.link, match_teams(entry.title))
                time.sleep(1)

if __name__ == "__main__":
    seen = load_seen()
    check_feeds(seen)
    save_seen(seen)
