import base64
import os
import sys

import requests

from pixel import (BG, CYAN, VIOLET, PINK, PALETTE, HEART, STAR, DIAMOND, icon, panel, box, stars,
                   segbar, pix_text, pix_text_right, pix_text_center, text_width, svg_doc, cursor)

API_KEY = os.environ.get("WAKATIME_API_KEY")
if not API_KEY:
    print("WAKATIME_API_KEY is not set - leaving wakatime-stats.svg unchanged")
    sys.exit(0)

headers = {"Authorization": "Basic " + base64.b64encode(API_KEY.encode()).decode()}
resp = requests.get("https://wakatime.com/api/v1/users/current/stats/all_time?is_including_today=true",
                    headers=headers, timeout=60)
data = (resp.json() or {}).get("data") or {}
if not data:
    # WakaTime sometimes answers "still calculating" - keep the old card instead of drawing an empty one
    print("WakaTime returned no data (status %s) - leaving wakatime-stats.svg unchanged" % resp.status_code)
    sys.exit(0)


def hm(seconds):
    return f"{int(seconds // 3600)}H {int((seconds % 3600) // 60)}M"


total_str = hm(data.get("total_seconds", 0))
avg_str = "~" + hm(data.get("daily_average", 0) or 0)
best = data.get("best_day") or {}
best_str = best.get("date", "N/A")
# RANGE box: show "SINCE" + month/year when we know the start date, else a shortened text that fits the box
MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
range_label, range_str = "RANGE", str(data.get("human_readable_range") or "ALL TIME").upper()
start = str(data.get("start") or "")
try:
    y, m = int(start[0:4]), int(start[5:7])
    range_label, range_str = "TRACKING SINCE", f"{MONTHS[m - 1]} {y}"
except (ValueError, IndexError):
    if range_str.startswith("SINCE "):
        range_label, range_str = "TRACKING SINCE", range_str[6:]
while text_width(range_str, 3) > 170 and len(range_str) > 1:
    range_str = range_str[:-1].rstrip()

langs = (data.get("languages") or [])[:5]
max_secs = langs[0]["total_seconds"] if langs else 1

W = 900
ROW_H = 38
H = 196 + max(1, len(langs)) * ROW_H + 18

body = [panel(W, H), stars(W, H, 40, 11)]

# title
t, ex = pix_text("> WAKATIME_STATS", 62, 22, 4, "url(#g)")
body += [icon(HEART, 24, 24, 4, PINK), f'<g filter="url(#glow)">{t}</g>', cursor(ex + 12, 22, 12, 27)]
body.append(pix_text_right("[ALL TIME]", W - 26, 28, 3, VIOLET))

# stat boxes
stats = [("TOTAL TIME", total_str, CYAN), ("DAILY AVG", avg_str, VIOLET),
         ("BEST DAY", best_str, PINK), (range_label, range_str, CYAN)]
bw, gap, bx0, by, bh = 192, 14, 26, 70, 78
for i, (label, value, col) in enumerate(stats):
    x = bx0 + i * (bw + gap)
    cx = x + bw // 2
    body.append(box(x, by, bw, bh, col))
    body.append(f'<g filter="url(#glow)">{pix_text_center(value, cx, by + 22, 3, col)}</g>')
    body.append(pix_text_center(label, cx, by + 54, 2, "#94a3b8"))

# languages
body.append(icon(STAR, 26, 170, 3, CYAN))
body.append(pix_text("TOP LANGUAGES", 52, 170, 3, "#e2e8f0")[0])

y0 = 204
for i, lang in enumerate(langs):
    y = y0 + i * ROW_H
    col = PALETTE[i % len(PALETTE)]
    secs = lang.get("total_seconds", 0)
    pct = lang.get("percent", 0) or 0
    name = str(lang.get("name", "OTHER")).upper()
    if len(name) > 11:
        name = name[:11]
    body.append(icon(DIAMOND, 26, y + 3, 3, col))
    body.append(pix_text(name, 52, y, 3, "#e2e8f0")[0])
    body.append(segbar(262, y + 3, 330, secs / max_secs if max_secs else 0, col))
    body.append(pix_text(hm(secs), 612, y + 4, 2, "#94a3b8")[0])
    body.append(pix_text_right(f"{pct:.1f}%", W - 26, y, 3, col))

with open("wakatime-stats.svg", "w") as f:
    f.write(svg_doc(W, H, "".join(body)))

print("wakatime-stats.svg generated")
