"""Draws assets/graph.svg: the last year of contributions as GitHub's graph, in blue.

Runs once a day in .github/workflows/graph.yml. Needs only Python and a GitHub token in GITHUB_TOKEN. The letters are
outlines from letters.json, because GitHub shows an SVG without loading fonts.
"""
import json
import os
import urllib.request
from pathlib import Path

USER = "Mokshitsharma"
ROOT = Path(__file__).resolve().parent.parent
LETTERS = json.loads((ROOT / "scripts" / "letters.json").read_text())
LEVELS = {"NONE": "#161b22", "FIRST_QUARTILE": "#0c3a7a", "SECOND_QUARTILE": "#1666d6", "THIRD_QUARTILE": "#4c9bff", "FOURTH_QUARTILE": "#a9d4ff"}
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
STEP, BOX, LEFT, TOP = 21, 17, 66, 122


def fetch():
    query = """query($u:String!){user(login:$u){contributionsCollection{contributionCalendar{
      totalContributions weeks{contributionDays{date weekday contributionLevel}}}}}}"""
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": query, "variables": {"u": USER}}).encode(),
        headers={"Authorization": f"Bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "profile-readme"},
    )
    with urllib.request.urlopen(req, timeout=30) as res:
        return json.load(res)["data"]["user"]["contributionsCollection"]["contributionCalendar"]


def text(words, x, y, size, colour):
    """Returns the outlined words and the x where they end."""
    k, out = size / LETTERS["unit"], ""
    for ch in words:
        advance, path = LETTERS["glyphs"][ch]
        if path:
            out += f'<path transform="translate({x:.1f} {y}) scale({k:.4f} {-k:.4f})" d="{path}"/>'
        x += advance * k
    return f'<g fill="{colour}">{out}</g>', x


def box(x, y, level):
    return f'<rect x="{x}" y="{y}" width="{BOX}" height="{BOX}" rx="3.5" fill="{LEVELS[level]}"/>'


def draw(calendar):
    weeks, total = calendar["weeks"], f"{calendar['totalContributions']:,}"
    number, end = text(total, 24, 58, 40, "#a9d4ff")
    out = number + text(" contributions in the last year", end, 58, 30, "#ffffff")[0]
    for row, name in ((1, "Mon"), (3, "Wed"), (5, "Fri")):
        out += text(name, 24, TOP + row * STEP + 14, 17, "#a9aeb4")[0]
    shown = -3
    for w, week in enumerate(weeks):
        month = week["contributionDays"][0]["date"][5:7]
        starts = w == 0 or month != weeks[w - 1]["contributionDays"][0]["date"][5:7]
        # Like GitHub: no label when the next month starts too soon to leave room for it.
        ahead = weeks[min(w + 2, len(weeks) - 1)]["contributionDays"][0]["date"][5:7]
        if starts and ahead == month and w - shown > 2 and w < len(weeks) - 1:
            out += text(MONTHS[int(month) - 1], LEFT + w * STEP, TOP - 12, 17, "#a9aeb4")[0]
            shown = w
        boxes = "".join(box(LEFT + w * STEP, TOP + d["weekday"] * STEP, d["contributionLevel"]) for d in week["contributionDays"])
        out += f'<g class="w" style="animation-delay:{w * 0.025:.2f}s">{boxes}</g>'
    y = TOP + 7 * STEP + 18
    out += text("Less", 984, y + 14, 17, "#a9aeb4")[0] + text("More", 1134, y + 14, 17, "#a9aeb4")[0]
    out += "".join(box(1025 + i * STEP, y, level) for i, level in enumerate(LEVELS))
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="326" viewBox="0 0 1200 326" role="img" '
        f'aria-label="{total} contributions in the last year"><style>.w{{animation:w .6s both ease-out}}'
        "@keyframes w{from{opacity:0}}@media (prefers-reduced-motion:reduce){.w{animation:none}}</style>"
        f'<rect width="1200" height="326" rx="14"/>{out}</svg>'
    )


if __name__ == "__main__":
    (ROOT / "assets" / "graph.svg").write_text(draw(fetch()), encoding="utf-8", newline="\n")
