"""Draws the last year of contributions as a wall of pins.

    python scripts/mural.py OUTPUT_DIR              (needs GITHUB_TOKEN)
    python scripts/mural.py OUTPUT_DIR --data FILE  (uses a saved GraphQL response)
"""
import datetime as dt
import json
import os
import sys
import urllib.request
from pathlib import Path

from pins import ACCENT, THEMES, Doc, hex_path, n, pin, wall

USER = os.environ.get("GITHUB_USER", "Dirt2939")
MONTHS = "jan fev mar abr mai jun jul ago set out nov dez".split()
LEVELS = {"NONE": 0, "FIRST_QUARTILE": 1, "SECOND_QUARTILE": 2, "THIRD_QUARTILE": 3, "FOURTH_QUARTILE": 4}
QUERY = """query($login:String!){user(login:$login){contributionsCollection{contributionCalendar{
totalContributions weeks{contributionDays{date contributionCount contributionLevel}}}}}}"""


def fetch():
    request = urllib.request.Request(
        "https://api.github.com/graphql",
        data=json.dumps({"query": QUERY, "variables": {"login": USER}}).encode(),
        headers={"Authorization": f"bearer {os.environ['GITHUB_TOKEN']}", "User-Agent": "profile-mural"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def mural(calendar, theme_name, mobile):
    t = THEMES[theme_name]
    all_days = [d for w in calendar["weeks"] for d in w["contributionDays"]]
    weeks = calendar["weeks"][-26:] if mobile else calendar["weeks"]
    width, pitch, radius = (420, 14.6, 5.4) if mobile else (850, 15, 6)
    height, top = 196 if not mobile else 192, 50
    left = (width - (len(weeks) - 1) * pitch) / 2 - 3

    total = calendar["totalContributions"]
    active = sum(d["contributionCount"] > 0 for d in all_days)
    title = f"{total} contribuições nos últimos 12 meses, em {active} dias diferentes"
    doc = Doc(width, height, title)
    wall(doc, t, 8, 2.5, width, height)

    for level, color in enumerate(t["levels"]):
        depth = (0, 1.6, 2.5, 3.4, 4.6)[level]
        pin(doc, f"l{level}", radius, depth * .75, depth, color, "#a92408" if level == 4 else ACCENT)

    doc.css.append(".w{animation:w 10s ease-in-out infinite}"
                   "@keyframes w{0%,12%,100%{transform:none}6%{transform:translate(-2px,-5px)}}")
    last_month, last_x = None, -99
    for column, week in enumerate(weeks):
        x = left + column * pitch
        uses = ""
        for day in week["contributionDays"]:
            date = dt.date.fromisoformat(day["date"])
            row = (date.weekday() + 1) % 7  # Sunday first, like GitHub
            uses += f'<use href="#l{LEVELS[day["contributionLevel"]]}" x="{n(x)}" y="{n(top + row * pitch)}"/>'
        doc.add(f'<g class="w" style="animation-delay:{1 + column * .055:.2f}s">{uses}</g>')
        month = dt.date.fromisoformat(week["contributionDays"][0]["date"]).month
        if month != last_month and x - last_x > 34 and x < width - 40:
            if last_month is not None:
                doc.add(doc.text(MONTHS[month - 1], x - radius, 30, "bold", 11.5, t["soft"]))
                last_x = x
            last_month = month

    y = height - 20
    edge = max(18, left - radius)
    doc.add(doc.text(f"{total} contribuições em 12 meses", edge, y, "bold", 13.5, t["ink"]))
    summary = f"{active} dias com pino em pé" if not mobile else "grade: últimos 6 meses"
    doc.add(doc.text(summary, width - edge, y, "text", 13, t["soft"], "end"))
    return doc


def main():
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    if "--data" in sys.argv:
        payload = json.loads(Path(sys.argv[sys.argv.index("--data") + 1]).read_text(encoding="utf-8"))
    else:
        payload = fetch()
    calendar = payload["data"]["user"]["contributionsCollection"]["contributionCalendar"]
    for theme in THEMES:
        for mobile in (False, True):
            name = f"mural-{theme}{'-mobile' if mobile else ''}.svg"
            (out / name).write_text(mural(calendar, theme, mobile).render(), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
