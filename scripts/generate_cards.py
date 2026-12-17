#!/usr/bin/env python3
"""Generate Gruvbox Dark Hard stat cards (languages.svg, stats.svg) from the GitHub API.

Usage: GITHUB_TOKEN=... python scripts/generate_cards.py <username> <out_dir>
Standard library only.
"""
import json
import os
import sys
import urllib.request
from html import escape

BG, BORDER = "#1d2021", "#3c3836"
FG, GRAY = "#ebdbb2", "#928374"
YELLOW, ORANGE, AQUA, BLUE, PURPLE, RED = "#fabd2f", "#fe8019", "#8ec07c", "#83a598", "#d3869b", "#fb4934"
PALETTE = [YELLOW, ORANGE, AQUA, BLUE, PURPLE, RED]
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, 'Liberation Mono', monospace"
W, H = 440, 210


def api(path):
    req = urllib.request.Request(
        f"https://api.github.com{path}",
        headers={"Accept": "application/vnd.github+json", "User-Agent": "profile-cards"},
    )
    token = os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def fetch(user):
    profile = api(f"/users/{user}")
    repos, page = [], 1
    while True:
        chunk = api(f"/users/{user}/repos?per_page=100&page={page}&type=owner")
        repos += chunk
        if len(chunk) < 100:
            break
        page += 1
    own = [r for r in repos if not r["fork"]]
    langs = {}
    for r in own:
        try:
            for name, size in api(f"/repos/{user}/{r['name']}/languages").items():
                langs[name] = langs.get(name, 0) + size
        except Exception as e:  # one bad repo should not break the card
            print(f"skip {r['name']}: {e}", file=sys.stderr)
    return {
        "repos": len(own),
        "stars": sum(r["stargazers_count"] for r in own),
        "followers": profile["followers"],
        "since": profile["created_at"][:4],
        "langs": langs,
    }


def frame(title, body):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="{escape(title)}">
  <style>text {{ font-family: {MONO}; }}</style>
  <rect x="1" y="1" width="{W-2}" height="{H-2}" rx="10" fill="{BG}" stroke="{BORDER}" stroke-width="2"/>
  <text x="24" y="38" font-size="16" font-weight="700" fill="{ORANGE}">&gt;</text>
  <text x="44" y="38" font-size="16" font-weight="700" fill="{FG}">{escape(title)}</text>
  <rect x="24" y="48" width="{W-48}" height="2" rx="1" fill="{BORDER}"/>
  <rect x="24" y="48" width="34" height="2" rx="1" fill="{YELLOW}"/>
{body}
</svg>'''


def languages_card(langs):
    total = sum(langs.values()) or 1
    ranked = sorted(langs.items(), key=lambda kv: -kv[1])
    top, rest = ranked[:6], sum(v for _, v in ranked[6:])
    items = [(n, v, PALETTE[i]) for i, (n, v) in enumerate(top)]
    if rest:
        items.append(("Other", rest, GRAY))
    bw, x, parts = W - 48, 24, []
    parts.append(f'<clipPath id="c"><rect x="24" y="66" width="{bw}" height="10" rx="5"/></clipPath><g clip-path="url(#c)">')
    for _, v, col in items:
        w = bw * v / total
        parts.append(f'<rect x="{x:.2f}" y="66" width="{w+0.5:.2f}" height="10" fill="{col}"/>')
        x += w
    parts.append("</g>")
    for i, (n, v, col) in enumerate(items):
        cx, cy = 24 + (i % 2) * 200, 108 + (i // 2) * 24
        parts.append(f'<circle cx="{cx+5}" cy="{cy-4}" r="5" fill="{col}"/>')
        parts.append(f'<text x="{cx+18}" y="{cy}" font-size="13" fill="{FG}">{escape(n)}</text>')
        parts.append(f'<text x="{cx+176}" y="{cy}" font-size="13" fill="{GRAY}" text-anchor="end">{100*v/total:.1f}%</text>')
    return frame("languages", "\n  ".join(parts))


def stats_card(d):
    rows = [
        ("public repos", str(d["repos"]), YELLOW),
        ("stars earned", str(d["stars"]), ORANGE),
        ("followers", str(d["followers"]), AQUA),
        ("on github since", d["since"], BLUE),
    ]
    parts = []
    for i, (label, value, col) in enumerate(rows):
        y = 84 + i * 30
        parts.append(f'<rect x="24" y="{y-14}" width="4" height="18" rx="2" fill="{col}"/>')
        parts.append(f'<text x="40" y="{y}" font-size="14" fill="{GRAY}">{label}</text>')
        parts.append(f'<text x="{W-24}" y="{y}" font-size="16" font-weight="700" fill="{FG}" text-anchor="end">{value}</text>')
    return frame("stats", "\n  ".join(parts))


def write_cards(data, out):
    os.makedirs(out, exist_ok=True)
    open(os.path.join(out, "languages.svg"), "w").write(languages_card(data["langs"]))
    open(os.path.join(out, "stats.svg"), "w").write(stats_card(data))


if __name__ == "__main__":
    user, out = sys.argv[1], sys.argv[2]
    write_cards(fetch(user), out)
    print("wrote cards to", out)
