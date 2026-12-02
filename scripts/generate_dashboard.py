#!/usr/bin/env python3
"""Render a public-only GitHub dashboard using the Python standard library."""

import json
import os
import sys
from collections import Counter
from datetime import datetime, timezone
from html import escape
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

USER = "sawa2d2"
ROOT = Path(__file__).resolve().parent.parent
COLORS = ["#67e8f9", "#b4f56a", "#a5b4fc", "#f9c97c", "#f0a8cf", "#839bb5"]


def get_json(path):
    headers = {
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
        "User-Agent": "sawa2d2-public-profile",
    }
    if os.environ.get("GITHUB_TOKEN"):
        headers["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    with urlopen(Request("https://api.github.com" + path, headers=headers), timeout=30) as response:
        return json.load(response)


def collect():
    repositories = []
    page = 1
    while True:
        batch = get_json(f"/users/{USER}/repos?type=owner&per_page=100&page={page}&sort=full_name")
        for repo in batch:
            # Keep the boundary public even when authenticated with a broader token.
            if repo["private"] or repo["owner"]["login"].lower() != USER.lower():
                continue
            languages = get_json(f"/repos/{USER}/{repo['name']}/languages")
            repositories.append({
                "name": repo["name"],
                "fork": repo["fork"],
                "archived": repo["archived"],
                "pushed_at": repo["pushed_at"],
                "languages": languages,
            })
        if len(batch) < 100:
            break
        page += 1
    return {
        "user": USER,
        "collected_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "scope": "Public owned repositories, including forks and archives",
        "repositories": sorted(repositories, key=lambda repo: repo["name"]),
    }


def render(data):
    repositories = data["repositories"]
    totals = Counter()
    for repo in repositories:
        totals.update(repo["languages"])
    languages = sorted(totals.items(), key=lambda item: (-item[1], item[0]))
    display = languages[:5]
    if len(languages) > 5:
        display.append(("Other", sum(size for _, size in languages[5:])))
    total_bytes = sum(totals.values())
    recent = sorted((r for r in repositories if r["pushed_at"]),
                    key=lambda repo: (repo["pushed_at"], repo["name"]), reverse=True)[:5]
    parts = ['''<svg xmlns="http://www.w3.org/2000/svg" width="960" height="616" viewBox="0 0 960 616" role="img" aria-labelledby="title desc">
<title id="title">sawa2d2 / public repository telemetry</title>
<desc id="desc">Public owned repository count, detected language bytes across default branches, and five repositories sorted by latest push timestamp. Forks and archives included. Push timestamps are not commit counts or personal activity.</desc>
<rect x=".5" y=".5" width="959" height="615" rx="14" fill="#080f1c" stroke="#263b53"/>
<g font-family="ui-monospace, SFMono-Regular, Consolas, Liberation Mono, monospace">
''']

    def text(x, y, content, size=12, color="#a8bcd0", extra=""):
        parts.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" {extra}>{escape(str(content))}</text>')

    def rect(x, y, w, h, fill, radius=0, stroke="none"):
        parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}" stroke="{stroke}"/>')

    text(28, 32, "PUBLIC REPOSITORY TELEMETRY", 12, "#67e8f9", 'letter-spacing="1.5"')
    text(932, 32, "SOURCE / GITHUB REST", 11, extra='text-anchor="end"')
    rect(24, 52, 244, 248, "#0e1929", 8, "#263b53")
    text(44, 80, "01 / INVENTORY", 11, "#b4f56a")
    text(44, 154, len(repositories), 64, "#edf5ff", 'font-weight="700"')
    text(44, 196, "public repositories", 14, "#d0ddeb")
    text(44, 222, "Owned by sawa2d2", 12)
    text(44, 246, f"{sum(r['fork'] for r in repositories)} forks / {sum(r['archived'] for r in repositories)} archived", 12)
    text(44, 278, "PUBLIC SCOPE ONLY", 10, "#67e8f9", 'letter-spacing="1"')
    rect(284, 52, 652, 248, "#0e1929", 8, "#263b53")
    text(304, 80, "02 / LANGUAGE BYTES", 11, "#b4f56a")
    text(916, 80, f"{total_bytes:,} B", 11, extra='text-anchor="end"')
    offset = 304.0
    for index, (language, size) in enumerate(display):
        width = 612 * size / total_bytes if total_bytes else 0
        rect(f"{offset:.3f}", 99, f"{width:.3f}", 12, COLORS[index])
        offset += width
    for index, (language, size) in enumerate(display):
        y = 139 + index * 25
        rect(304, y - 8, 7, 7, COLORS[index], 1)
        text(322, y, language, 12, "#d0ddeb")
        text(796, y, f"{size:,} B", 11, extra='text-anchor="end"')
        text(916, y, f"{size / total_bytes * 100:.1f}%", 12, COLORS[index], 'text-anchor="end"')
    if not display:
        text(304, 150, "No detected language bytes.")
    rect(24, 316, 912, 226, "#0e1929", 8, "#263b53")
    text(44, 344, "03 / RECENT PUSH LOG", 11, "#b4f56a")
    text(916, 344, "LATEST PER REPOSITORY / UTC", 11, extra='text-anchor="end"')
    text(44, 373, "REPOSITORY", 10)
    text(916, 373, "PUSHED_AT", 10, extra='text-anchor="end"')
    for index, repo in enumerate(recent):
        y = 402 + index * 29
        rect(44, y - 17, 872, 1, "#213249")
        text(44, y, f"0{index + 1}", 11, "#67e8f9")
        text(80, y, repo["name"], 13, "#e0ebf7")
        stamp = datetime.fromisoformat(repo["pushed_at"].replace("Z", "+00:00"))
        text(916, y, stamp.strftime("%Y-%m-%d %H:%M"), 12, extra='text-anchor="end"')
    text(28, 569, "SCOPE / public owned repos; forks + archives included; default-branch language bytes.", 11)
    text(28, 590, "Push times are repository metadata, not commit counts or personal activity.", 11)
    text(932, 608, "COLLECTED / " + data["collected_at"], 10, "#67e8f9", 'text-anchor="end"')
    parts.append("</g></svg>\n")
    return "\n".join(parts)


def main():
    # Fetch and render everything before replacing either published artifact.
    data = collect()
    svg = render(data)
    snapshot = json.dumps(data, ensure_ascii=False, indent=2) + "\n"
    for relative, content in [("assets/dashboard.svg", svg), ("data/public-github.json", snapshot)]:
        path = ROOT / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")
    print(f"Generated dashboard from {len(data['repositories'])} public repositories at {data['collected_at']}")


if __name__ == "__main__":
    try:
        main()
    except HTTPError as error:
        print(f"GitHub API HTTP {error.code}; artifacts were not refreshed. Check token permissions or API rate limits.", file=sys.stderr)
        sys.exit(1)
    except (URLError, TimeoutError) as error:
        print(f"GitHub API connection failed ({type(error).__name__}); artifacts were not refreshed.", file=sys.stderr)
        sys.exit(1)
