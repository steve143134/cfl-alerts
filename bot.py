import os, json, requests, feedparser

TOPIC = os.environ.get("NTFY_TOPIC", "").strip()
FEEDS = [
    "https://3downnation.com/feed/",
    "https://news.google.com/rss/search?q=CFL+injury+OR+benched+OR+coach&hl=en-CA&gl=CA&ceid=CA:en",
]
TEST_MODE = False
KEYWORDS = ["injur", "bench", "pulled", "out for", "coach", "fired", "hired", "starter", "starting qb", "depth chart", "released", "signed", "suspend", "concussion", "acl", "placed on", "injured list", "practice roster", "retire", "traded", "trade", "benched", "replaced", "ruled out", "questionable", "doubtful"]


print("topic length:", len(TOPIC))
try:
    seen = set(json.load(open("seen_headlines.json")))
except Exception:
    seen = set()

sent = 0
for url in FEEDS:
    try:
        r = requests.get(url, timeout=15, headers={"User-Agent": "Mozilla/5.0"})
        feed = feedparser.parse(r.content)
        print(url, r.status_code, len(feed.entries), "entries")
    except Exception as e:
        print(url, "ERROR", e)
        continue
    for e in feed.entries:
        link = e.get("link", "")
        title = e.get("title", "")
        if link in seen:
            continue
        seen.add(link)
        if TEST_MODE or any(k in title.lower() for k in KEYWORDS):
            if sent >= 5:
                continue
            try:
                p = requests.post("https://ntfy.sh/" + TOPIC, data=title.encode("utf-8"), headers={"Title": "CFL"}, timeout=15)
                print("sent:", p.status_code, title)
                sent += 1
            except Exception as ex:
                print("send error", ex)

json.dump(sorted(seen), open("seen_headlines.json", "w"))
print("done, sent", sent)