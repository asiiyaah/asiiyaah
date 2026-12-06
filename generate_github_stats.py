import math
import os
import sys
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone

import requests

from pixel import (CYAN, VIOLET, PINK, PALETTE, HEART, STAR, DIAMOND, icon, panel, box, stars, segbar,
                   pix_text, pix_text_right, pix_text_center, svg_doc, cursor)

USER = os.environ.get("GITHUB_USER") or os.environ.get("GITHUB_REPOSITORY_OWNER") or "asiiyaah"
# PROFILE_TOKEN (optional personal token) lets private contributions count; otherwise the Action token is used
TOKEN = os.environ.get("PROFILE_TOKEN") or os.environ.get("GITHUB_TOKEN")

# Set INCLUDE_FORKS=1 (env var / workflow) to also count stars and languages from forked repos.
# The REPOSITORIES number always includes forks so it matches the count on your profile.
INCLUDE_FORKS = os.environ.get("INCLUDE_FORKS", "").lower() in ("1", "true", "yes")

# $isFork: false -> only non-forks, null -> no filter (forks included)
QUERY = """
query($login: String!, $isFork: Boolean) {
  user(login: $login) {
    followers { totalCount }
    pullRequests { totalCount }
    issues { totalCount }
    contributionsCollection { totalCommitContributions }
    allRepos: repositories(ownerAffiliations: OWNER) { totalCount }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: $isFork,
                 orderBy: {field: STARGAZERS, direction: DESC}) {
      nodes {
        stargazerCount
        languages(first: 10, orderBy: {field: SIZE, direction: DESC}) {
          edges { size node { name } }
        }
      }
    }
  }
}
"""


def fetch():
    r = requests.post("https://api.github.com/graphql",
                      json={"query": QUERY,
                            "variables": {"login": USER, "isFork": None if INCLUDE_FORKS else False}},
                      headers={"Authorization": f"Bearer {TOKEN}"}, timeout=60)
    payload = r.json()
    if "errors" in payload or not (payload.get("data") or {}).get("user"):
        raise RuntimeError(f"GitHub API error (status {r.status_code}): {payload.get('errors') or payload}")
    u = payload["data"]["user"]
    repos = u["repositories"]["nodes"]
    langs = defaultdict(int)
    for repo in repos:
        for e in repo["languages"]["edges"]:
            langs[e["node"]["name"]] += e["size"]
    return {
        "stars": sum(x["stargazerCount"] for x in repos),
        "commits": u["contributionsCollection"]["totalCommitContributions"],
        "prs": u["pullRequests"]["totalCount"],
        "issues": u["issues"]["totalCount"],
        "repos": u["allRepos"]["totalCount"],  # all owned repos, forks included (matches the profile)
        "followers": u["followers"]["totalCount"],
        "langs": sorted(langs.items(), key=lambda kv: kv[1], reverse=True),
    }


W, H = 440, 300


def render_stats(d):
    body = [panel(W, H), stars(W, H, 16, 21)]
    t, ex = pix_text("> STATS", 50, 20, 3, "url(#g)")
    body += [icon(HEART, 22, 20, 3, PINK), f'<g filter="url(#glow)">{t}</g>', cursor(ex + 10, 20, 9, 21)]
    rows = [("STARS EARNED", d["stars"], STAR), ("COMMITS 1Y", d["commits"], DIAMOND),
            ("PULL REQUESTS", d["prs"], STAR), ("ISSUES", d["issues"], DIAMOND),
            ("REPOSITORIES", d["repos"], STAR), ("FOLLOWERS", d["followers"], DIAMOND)]
    for i, (label, val, ic) in enumerate(rows):
        y = 70 + i * 36
        col = PALETTE[i % 3]
        body.append(icon(ic, 24, y, 3, col))
        body.append(pix_text(label, 52, y, 3, "#e2e8f0")[0])
        body.append(f'<g filter="url(#glow)">{pix_text_right(f"{val:,}", W - 24, y, 3, col)}</g>')
        if i < len(rows) - 1:
            body.append(f'<rect x="24" y="{y + 27}" width="{W - 48}" height="1" fill="#232a52"/>')
    return svg_doc(W, H, "".join(body))


def render_langs(d):
    langs = d["langs"][:5]
    total = sum(s for _, s in langs) or 1
    body = [panel(W, H), stars(W, H, 16, 22)]
    t, ex = pix_text("> TOP LANGUAGES", 50, 20, 3, "url(#g)")
    body += [icon(HEART, 22, 20, 3, PINK), f'<g filter="url(#glow)">{t}</g>', cursor(ex + 10, 20, 9, 21)]
    for i, (name, size) in enumerate(langs):
        y = 66 + i * 46
        col = PALETTE[i % 3]
        pct = size / total * 100
        label = name.upper()[:14]
        body.append(pix_text(label, 24, y, 3, "#e2e8f0")[0])
        body.append(pix_text_right(f"{pct:.1f}%", W - 24, y, 3, col))
        body.append(segbar(24, y + 26, W - 48, size / langs[0][1], col, seg_w=10, gap=2, seg_h=9))
    if not langs:
        body.append(pix_text("NO DATA YET", 24, 100, 3, "#94a3b8")[0])
    return svg_doc(W, H, "".join(body))


CAL_QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!) {
  user(login: $login) {
    createdAt
    contributionsCollection(from: $from, to: $to) {
      contributionCalendar { weeks { contributionDays { date contributionCount } } }
    }
  }
}
"""
FLAME = "00100,01100,01110,11111,11111,01110"
MONTHS = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]


def _gql(query, variables):
    r = requests.post("https://api.github.com/graphql", json={"query": query, "variables": variables},
                      headers={"Authorization": f"Bearer {TOKEN}"}, timeout=60)
    payload = r.json()
    if "errors" in payload or not (payload.get("data") or {}).get("user"):
        raise RuntimeError(f"GitHub API error (status {r.status_code}): {payload.get('errors') or payload}")
    return payload["data"]["user"]


def fetch_streak():
    """Walk the contribution calendar year by year since the account was created."""
    now = datetime.now(timezone.utc).replace(tzinfo=None)
    today = now.date()
    created = None
    days = {}
    y = today.year
    while True:
        frm = datetime(y, 1, 1)
        to = min(datetime(y, 12, 31, 23, 59, 59), now)
        u = _gql(CAL_QUERY, {"login": USER, "from": frm.strftime("%Y-%m-%dT%H:%M:%SZ"),
                             "to": to.strftime("%Y-%m-%dT%H:%M:%SZ")})
        if created is None:
            created = datetime.strptime(u["createdAt"][:10], "%Y-%m-%d").date()
        for w in u["contributionsCollection"]["contributionCalendar"]["weeks"]:
            for d in w["contributionDays"]:
                days[d["date"]] = d["contributionCount"]
        if y <= created.year:
            break
        y -= 1
    ordered = sorted((datetime.strptime(k, "%Y-%m-%d").date(), v) for k, v in days.items() if v is not None)
    ordered = [(d, c) for d, c in ordered if d <= today]
    total = sum(c for _, c in ordered)
    first_day = next((d for d, c in ordered if c > 0), created)

    # longest streak
    best_len, best_start, best_end = 0, None, None
    run, run_start, prev = 0, None, None
    for d, c in ordered:
        if c > 0:
            if prev is not None and (d - prev).days == 1 and run > 0:
                run += 1
            else:
                run, run_start = 1, d
            prev = d
            if run > best_len:
                best_len, best_start, best_end = run, run_start, d
        else:
            run, prev = 0, None
    # current streak (today may still be empty - then it counts from yesterday)
    by_date = dict(ordered)
    cur_end = today if by_date.get(today, 0) > 0 else today - timedelta(days=1)
    cur_len, d = 0, cur_end
    while by_date.get(d, 0) > 0:
        cur_len += 1
        d -= timedelta(days=1)
    cur_start = cur_end - timedelta(days=cur_len - 1) if cur_len else None
    return {"total": total, "since": first_day, "cur": cur_len, "cur_range": (cur_start, cur_end if cur_len else None),
            "best": best_len, "best_range": (best_start, best_end)}


def _fmt(d, year=False):
    return f"{MONTHS[d.month - 1]} {d.day}" + (f", {d.year}" if year else "")


def render_streak(s):
    W, H = 900, 190
    body = [panel(W, H), stars(W, H, 30, 31)]
    colw = W // 3
    # --- left: total contributions
    cx = colw // 2
    total_txt = "{:,}".format(s["total"])
    body.append('<g filter="url(#glow)">' + pix_text_center(total_txt, cx, 58, 5, CYAN) + "</g>")
    body.append(pix_text_center("TOTAL CONTRIBUTIONS", cx, 110, 2, "#e2e8f0"))
    since_txt = _fmt(s["since"], True) + " - PRESENT"
    body.append(pix_text_center(since_txt, cx, 134, 2, "#94a3b8"))
    # --- middle: current streak with a pixel ring
    cx = W // 2
    cy = 84
    ring = []
    n = 30
    for i in range(n):
        a = 2 * math.pi * i / n - math.pi / 2
        if abs(a + math.pi / 2) < 0.2 or abs(a - 3 * math.pi / 2) < 0.2:
            continue  # gap at the top for the flame
        x = cx + 50 * math.cos(a) - 3
        y = cy + 50 * math.sin(a) - 3
        ring.append(f'<rect x="{x:.0f}" y="{y:.0f}" width="6" height="6" fill="{PINK}"/>')
    body.append("".join(ring))
    body.append(icon(FLAME, cx - 9, cy - 59, 3, CYAN))
    body.append('<g filter="url(#glow)">' + pix_text_center(str(s["cur"]), cx, cy - 17, 5, "#e2e8f0") + "</g>")
    body.append(pix_text_center("CURRENT STREAK", cx, 146, 2, PINK))
    if s["cur"]:
        a, b = s["cur_range"]
        body.append(pix_text_center(f"{_fmt(a)} - {_fmt(b)}", cx, 164, 2, "#94a3b8"))
    # --- right: longest streak
    cx = W - colw // 2
    body.append('<g filter="url(#glow)">' + pix_text_center(str(s["best"]), cx, 58, 5, VIOLET) + "</g>")
    body.append(pix_text_center("LONGEST STREAK", cx, 110, 2, "#e2e8f0"))
    if s["best"]:
        a, b = s["best_range"]
        body.append(pix_text_center(f"{_fmt(a)} - {_fmt(b)}", cx, 134, 2, "#94a3b8"))
    # dividers
    for x in (colw, 2 * colw):
        body.append(f'<rect x="{x}" y="30" width="2" height="{H - 60}" fill="#232a52"/>')
    return svg_doc(W, H, "".join(body))


def main():
    if not TOKEN:
        print("GITHUB_TOKEN is not set - leaving github-stats.svg / top-langs.svg unchanged")
        return 0
    try:
        d = fetch()
    except Exception as e:  # keep the old cards rather than crash the whole workflow
        print("Could not fetch GitHub stats:", e)
        return 1
    with open("github-stats.svg", "w") as f:
        f.write(render_stats(d))
    with open("top-langs.svg", "w") as f:
        f.write(render_langs(d))
    print("github-stats.svg and top-langs.svg generated for", USER, "-", d)
    try:
        with open("streak.svg", "w") as f:
            f.write(render_streak(fetch_streak()))
        print("streak.svg generated")
    except Exception as e:
        print("Could not build streak card:", e)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
