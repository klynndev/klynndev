"""Generate local SVG profile cards from GitHub's public REST API.

Run inside GitHub Actions with the automatically provided GITHUB_TOKEN.
No external Python dependencies. Counts are public, not private activity.
"""
from collections import Counter
from html import escape
import json
import os
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen

ASSETS = Path(__file__).resolve().parents[1] / "assets"
FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
BG = "#161b22"
BORDER = "#30363d"
DIVIDER = "#21262d"
TEXT = "#f0f6fc"
MUTED = "#8b949e"
ACCENT = "#3fb950"
PALETTE = ["#2ea043", "#58a6ff", "#d29922", "#f0883e", "#39c5cf", "#6e7681"]


def api(path):
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "klynndev-profile-stats",
        "X-GitHub-Api-Version": "2022-11-28",
    }
    token = os.getenv("GITHUB_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    request = Request("https://api.github.com" + path, headers=headers)
    with urlopen(request, timeout=30) as response:
        return json.load(response)


def all_repos(username):
    result = []
    page = 1
    while True:
        batch = api(f"/users/{quote(username, safe='')}/repos?type=owner&per_page=100&page={page}")
        result.extend(repo for repo in batch if not repo.get("private"))
        if len(batch) < 100:
            return result
        page += 1


def label(x, y, value, size=14, color=MUTED, weight="400"):
    return (
        f'<text x="{x}" y="{y}" font-family="{FONT}" '
        f'font-size="{size}" fill="{color}" font-weight="{weight}">{escape(str(value))}</text>'
    )


def card(title, subtitle, contents, defs=""):
    defs_block = f"<defs>{defs}</defs>\n" if defs else ""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="464" height="224" viewBox="0 0 464 224" role="img">
<title>{escape(title)}</title>
{defs_block}<rect x="1" y="1" width="462" height="222" rx="10" fill="{BG}" stroke="{BORDER}"/>
<rect x="20" y="20" width="3" height="16" rx="1.5" fill="{ACCENT}"/>
{label(31, 33, title, 16, TEXT, "600")}
{label(20, 52, subtitle, 12, MUTED, "400")}
<path d="M20 64H444" stroke="{DIVIDER}"/>
{contents}
</svg>
'''


def make_stats(user, repos):
    stats = [
        ("Public repositories", user["public_repos"]),
        ("Stars earned", sum(r.get("stargazers_count", 0) for r in repos)),
        ("Followers", user["followers"]),
        ("Original repos", sum(not r.get("fork", False) for r in repos)),
    ]
    content = []
    for i, (name, value) in enumerate(stats):
        y = 92 + 34 * i
        if i > 0:
            content.append(f'<path d="M20 {y - 22}H444" stroke="{DIVIDER}" stroke-dasharray="2 3"/>')
        content.append(label(20, y, name, 13, MUTED, "500"))
        content.append(
            f'<text x="444" y="{y}" text-anchor="end" font-family="{FONT}" '
            f'font-size="16" font-weight="600" fill="{TEXT}">{value:,}</text>'
        )
    return card("GitHub Stats", "Public account overview", "\n".join(content))


def make_languages(repos):
    counts = Counter(r["language"] for r in repos if r.get("language") and not r.get("fork"))
    if not counts:
        return card("Top Languages", "By original public repositories",
                    label(20, 115, "No language data yet."))
    total = sum(counts.values())
    rows = counts.most_common(5)
    others = total - sum(n for _, n in rows)
    if others:
        rows.append(("Other", others))
    defs = '<clipPath id="lang-bar"><rect x="20" y="78" width="424" height="8" rx="4"/></clipPath>'
    content = [f'<rect x="20" y="78" width="424" height="8" rx="4" fill="{DIVIDER}"/>',
               '<g clip-path="url(#lang-bar)">']
    offset = 20.0
    for i, (lang, count) in enumerate(rows):
        width = 424 * count / total
        content.append(f'<rect x="{offset:.2f}" y="78" width="{width:.2f}" height="8" fill="{PALETTE[i]}"/>')
        offset += width
    content.append("</g>")
    for i, (lang, count) in enumerate(rows):
        x = 20 + (i % 2) * 216
        y = 114 + (i // 2) * 32
        short_lang = lang if len(lang) <= 17 else lang[:16] + "…"
        content.append(f'<rect x="{x}" y="{y - 8}" width="8" height="8" rx="2" fill="{PALETTE[i]}"/>')
        content.append(label(x + 15, y, short_lang, 12, TEXT, "600"))
        content.append(label(x + 15, y + 14, f"{count} repo · {count/total:.0%}", 11, MUTED, "400"))
    return card("Top Languages", "By original public repositories", "\n".join(content), defs=defs)


def main():
    username = os.getenv("PROFILE_USER", "klynndev")
    user = api(f"/users/{quote(username, safe='')}")
    repos = all_repos(username)
    ASSETS.mkdir(exist_ok=True)
    (ASSETS / "stats.svg").write_text(make_stats(user, repos), encoding="utf-8")
    (ASSETS / "languages.svg").write_text(make_languages(repos), encoding="utf-8")
    print("Updated stats and language graphics.")


if __name__ == "__main__":
    main()
