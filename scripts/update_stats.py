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
ACCENT = "#B69AFF"
PALETTE = ["#B69AFF", "#7DCFFF", "#97E4C7", "#F6C87B", "#F58FB9", "#8673C4"]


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


def label(x, y, value, size=14, color="#C5BDD7", weight="400"):
    return (
        f'<text x="{x}" y="{y}" font-family="Arial, sans-serif" '
        f'font-size="{size}" fill="{color}" font-weight="{weight}">{escape(str(value))}</text>'
    )


def card(title, subtitle, contents):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="464" height="224" viewBox="0 0 464 224" role="img">
<title>{escape(title)}</title>
<rect x="1" y="1" width="462" height="222" rx="15" fill="#151321" stroke="#493962"/>
{label(20, 29, title, 20, ACCENT, "700")}
{label(20, 49, subtitle, 12)}
<path d="M20 61H444" stroke="#392B55"/>
{contents}
</svg>
'''


def make_stats(user, repos):
    stats = [
        ("Public repositories", user["public_repos"]),
        ("Stars on owned public repos", sum(r.get("stargazers_count", 0) for r in repos)),
        ("Followers", user["followers"]),
        ("Original public repositories", sum(not r.get("fork", False) for r in repos)),
    ]
    content = []
    for i, (name, value) in enumerate(stats):
        y = 86 + 34 * i
        content.append(f'<circle cx="25" cy="{y-4}" r="4" fill="{PALETTE[i]}"/>')
        content.append(label(38, y, name, 14))
        content.append(
            f'<text x="442" y="{y}" text-anchor="end" font-family="Arial, sans-serif" '
            f'font-size="17" font-weight="700" fill="#F0EAFF">{value:,}</text>'
        )
    return card("GitHub statistics", "Public account and repository data", "\n".join(content))


def make_languages(repos):
    counts = Counter(r["language"] for r in repos if r.get("language") and not r.get("fork"))
    if not counts:
        return card("Primary languages", "By original public repository count",
                    label(20, 115, "No language data yet."))
    total = sum(counts.values())
    rows = counts.most_common(5)
    others = total - sum(n for _, n in rows)
    if others:
        rows.append(("Other languages", others))
    content = ['<rect x="20" y="73" width="424" height="10" rx="5" fill="#302942"/>']
    offset = 20.0
    for i, (lang, count) in enumerate(rows):
        width = 424 * count / total
        content.append(f'<rect x="{offset:.2f}" y="73" width="{width:.2f}" height="10" fill="{PALETTE[i]}"/>')
        offset += width
        x = 20 + (i % 2) * 216
        y = 111 + (i // 2) * 32
        # Keep text safely inside its column in narrow cards.
        short_lang = lang if len(lang) <= 17 else lang[:16] + "…"
        content.append(f'<circle cx="{x+5}" cy="{y-4}" r="4" fill="{PALETTE[i]}"/>')
        content.append(label(x+16, y, short_lang, 12, "#F0EAFF", "700"))
        content.append(label(x+16, y+13, f"{count} repo(s) · {count/total:.0%}", 10))
    return card("Primary languages", "By original public repository count (not skill level)", "\n".join(content))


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
