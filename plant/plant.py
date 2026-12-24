"""Keeps the README's tulip alive.

water  - someone opened a "water the plant" issue
check  - runs a few times a day; the tulip gets thirsty if nobody came

Timing matches DeskPlant: fine for 12 hours, then it droops over the next 36.
"""
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
START, END = "<!-- plant:start -->", "<!-- plant:end -->"
WATER_URL = ("https://github.com/NathanielNoodles/NathanielNoodles/issues/new"
             "?title=water+the+plant&body=Just+press+the+green+button.+The+tulip+does+the+rest.")


def look(watered_at, now):
    """Which picture to show, from how long ago the plant was watered."""
    hours = (now - watered_at).total_seconds() / 3600
    if hours < 1:
        return "water"
    if hours < 12:
        return "happy"
    if hours < 48:
        return "thirsty"
    return "wilted"


def caption(state, picture):
    who, count = state["by"], state["count"]
    if not who:
        return "Nobody has watered it yet. You could be first."
    person = f'<a href="https://github.com/{who}">{who}</a>'
    times = "once" if count == 1 else f"{count} times"
    mood = {
        "water": f"{person} just watered it.",
        "happy": f"{person} watered it last. It's doing fine.",
        "thirsty": f"{person} watered it last, but that was a while ago. It's getting thirsty.",
        "wilted": f"Nobody has come by since {person}. It really needs water.",
    }[picture]
    return f"{mood} Watered {times} so far."


def block(state, now):
    picture = look(datetime.fromisoformat(state["watered_at"]), now)
    return f"""{START}
<p align="center">
<a href="{WATER_URL}"><picture><source media="(prefers-reduced-motion: reduce)" srcset="assets/plant/{picture}.png"><img src="assets/plant/{picture}.webp" width="216" alt="A potted tulip. Click to water it."></picture></a><br>
<a href="{WATER_URL}"><b>Water it</b></a><br>
{caption(state, picture)}<br>
<sub>Opens a GitHub issue. Submit it and the plant updates in about a minute.</sub>
</p>
{END}"""


def update_readme(readme, state, now):
    before, rest = readme.split(START, 1)
    after = rest.split(END, 1)[1]
    return before + block(state, now) + after


def main():
    state_file, readme_file = ROOT / "plant" / "state.json", ROOT / "README.md"
    state = json.loads(state_file.read_text(encoding="utf-8"))
    now = datetime.now(timezone.utc)
    if sys.argv[1] == "water":
        who = os.environ["WATERED_BY"]
        # GitHub usernames are only letters, digits and hyphens. Refuse anything else.
        if not re.fullmatch(r"[A-Za-z0-9-]{1,39}", who):
            sys.exit("That is not a GitHub username.")
        state = {"watered_at": now.isoformat(timespec="seconds"), "by": who, "count": state["count"] + 1}
        state_file.write_text(json.dumps(state, indent=2) + "\n", encoding="utf-8")
    readme = readme_file.read_text(encoding="utf-8")
    readme_file.write_text(update_readme(readme, state, now), encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
