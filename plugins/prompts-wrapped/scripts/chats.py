"""Optional: adds the totals of your claude.ai chats (data export, conversations-000.zip).

It only counts conversations, messages, words, days, months, hours and attachments.
It never stores titles, summaries or the text of any message.
Usage: python3 -I chats.py path/conversations-000.zip --out wrapped-folder
"""
import collections
import datetime as dt
import json
import pathlib
import argparse
import zipfile
import sys

# Windows consoles default to a legacy code page; keep symbols like ≈ and · from crashing output.
for _s in (sys.stdout, sys.stderr):
    if hasattr(_s, "reconfigure"):
        _s.reconfigure(encoding="utf-8", errors="replace")

ap = argparse.ArgumentParser(description=__doc__)
ap.add_argument("zip")
ap.add_argument("--out", default=".")
a = ap.parse_args()
ZIP = pathlib.Path(a.zip).expanduser()
OUT = pathlib.Path(a.out) / "stats.json"
stats = json.loads(OUT.read_text(encoding="utf-8"))
YEAR = stats["year"]


def when(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone()


with zipfile.ZipFile(ZIP) as z:
    name = next(n for n in z.namelist() if n.endswith("conversations.json"))
    convs = json.loads(z.read(name).decode("utf-8"))

chats = msgs = words = files = longest = 0
months, hours, days = collections.Counter(), collections.Counter(), set()
for c in convs:
    mine = [m for m in c.get("chat_messages") or [] if m.get("sender") == "human" and when(m["created_at"]).year == YEAR]
    if not mine:
        continue
    chats += 1
    longest = max(longest, len(c["chat_messages"]))
    for m in mine:
        t = when(m["created_at"])
        msgs += 1
        words += len((m.get("text") or "").split())
        files += len(m.get("attachments") or []) + len(m.get("files") or [])
        months[t.month] += 1
        hours[t.hour] += 1
        days.add(t.date())

stats["chats"] = {
    "conversations": chats,
    "messages": msgs,
    "words": words,
    "files": files,
    "activeDays": len(days),
    "longestChat": longest,
    "bestMonth": max(months, key=months.get) if months else None,  # 1-12
    "peakHour": max(hours, key=hours.get) if hours else None,
    "monthsHistogram": [months.get(m, 0) for m in range(1, 13)],
}
OUT.write_text(json.dumps(stats, indent=2, ensure_ascii=False), encoding="utf-8")
OUT.with_suffix(".js").write_text("window.STATS = " + json.dumps(stats, ensure_ascii=False) + ";\n", encoding="utf-8")
print(json.dumps(stats["chats"], indent=2, ensure_ascii=False))
