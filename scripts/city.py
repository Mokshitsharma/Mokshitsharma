"""Draws assets/city.svg: the last year of contributions as a city, one block for each day.

Runs once a day in .github/workflows/city.yml. Needs only Python and a GitHub token in GITHUB_TOKEN. The letters are
outlines from letters.json, because GitHub shows an SVG without loading fonts.
"""
import json
import math
import os
import urllib.request
from pathlib import Path

USER = "Mokshitsharma"
ROOT = Path(__file__).resolve().parent.parent
LETTERS = json.loads((ROOT / "scripts" / "letters.json").read_text())
COLOURS = ["#1c232c", "#0e6b33", "#1a9142", "#2fbf4b", "#4be369"]


def fetch():
    query = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{
      totalContributions weeks{contributionDays{contributionCount weekday}}}}}}"""
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"u": USER}}).encode(),
        headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "profile-readme"},
    )
    with urllib.request.urlopen(req, timeout=30) as res:
        return json.load(res)["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def shade(colour, by):
    return "#" + "".join(f"{round(int(colour[i:i + 2], 16) * (1 - by)):02x}" for i in (1, 3, 5))


def number(text, x, y, size):
    k, out = size / LETTERS["unit"], ""
    for ch in text:
        advance, path = LETTERS["digits"][ch]
        out += f'<path transform="translate({x:.1f} {y}) scale({k:.4f} {-k:.4f})" d="{path}"/>'
        x += advance * k - 0.03 * size
    return f'<g fill="#4be369">{out}</g>'


def draw(calendar):
    days = [(w, d["weekday"], d["contributionCount"]) for w, week in enumerate(calendar["weeks"]) for d in week["contributionDays"]]
    busiest = max(1, max(n for _, _, n in days))
    u, v, ox, oy = 18.3, 7.27, 172, 60
    out = ""
    for w, d, n in sorted(days, key=lambda q: (q[0] + q[1], q[0])):
        part = math.sqrt(n / busiest)
        height = 12 + 140 * part if n else 4
        colour = COLOURS[1 + min(3, int(part * 4)) if n else 0]
        x, y = ox + (w - d) * u, oy + (w * 0.72 + d) * v
        a, b, c, e = (x, y), (x + u * 0.92, y + 5.2), (x, y + 12.5), (x - u * 0.92, y + 7.3)
        p = lambda q, up=0: f"{q[0]:.1f} {q[1] - up:.1f}"
        block = (
            f'<path fill="{colour}" d="M{p(a, height)}L{p(b, height)}L{p(c, height)}L{p(e, height)}z"/>'
            f'<path fill="{shade(colour, 0.5)}" d="M{p(e, height)}L{p(c, height)}L{p(c)}L{p(e)}z"/>'
            f'<path fill="{shade(colour, 0.3)}" d="M{p(c, height)}L{p(b, height)}L{p(b)}L{p(c)}z"/>'
        )
        out += f'<g class="r" style="animation-delay:{w * 0.035:.2f}s">{block}</g>' if n else block
    total = f"{calendar['totalContributions']:,}"
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="430" viewBox="0 0 1200 430" role="img" '
        f'aria-label="{total} contributions in the last year, drawn as a city"><style>.r{{animation:r .8s both cubic-bezier(.3,1.4,.5,1)}}'
        "@keyframes r{from{opacity:0;transform:translateY(26px)}}@media (prefers-reduced-motion:reduce){.r{animation:none}}</style>"
        f'<rect width="1200" height="430" rx="14"/>{out}{number(total, 46, 296, 96)}{LETTERS["caption"]}</svg>'
    )


if __name__ == "__main__":
    (ROOT / "assets" / "city.svg").write_text(draw(fetch()), encoding="utf-8", newline="\n")
