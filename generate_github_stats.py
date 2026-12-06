import os
import sys
from collections import defaultdict

import requests

from pixel import (CYAN, VIOLET, PINK, PALETTE, HEART, STAR, DIAMOND, icon, panel, stars, segbar,
                   pix_text, pix_text_right, svg_doc, cursor)

USER = os.environ.get("GITHUB_USER") or os.environ.get("GITHUB_REPOSITORY_OWNER") or "asiiyaah"
TOKEN = os.environ.get("GITHUB_TOKEN")

QUERY = """
query($login: String!) {
  user(login: $login) {
    followers { totalCount }
    pullRequests { totalCount }
    issues { totalCount }
    contributionsCollection { totalCommitContributions }
    repositories(first: 100, ownerAffiliations: OWNER, isFork: false,
                 orderBy: {field: STARGAZERS, direction: DESC}) {
      totalCount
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
                      json={"query": QUERY, "variables": {"login": USER}},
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
        "repos": u["repositories"]["totalCount"],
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
    print("github-stats.svg and top-langs.svg generated for", USER)
    return 0


if __name__ == "__main__":
    sys.exit(main())
