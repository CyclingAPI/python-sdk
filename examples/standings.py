"""The overall standings of a stage race, with the jerseys. Needs a paid plan.

Run: CYCLING_API_KEY=... python examples/standings.py rc_ed2bkwva 2025
"""

import sys

from cyclingapi import APIError, Client


def clock(seconds: float) -> str:
    seconds = int(seconds)
    return f"{seconds // 3600}:{seconds % 3600 // 60:02}:{seconds % 60:02}"


race, year = (sys.argv[1], int(sys.argv[2])) if len(sys.argv) > 2 else ("rc_ed2bkwva", 2025)
with Client() as cycling:
    try:
        standings = cycling.results.general(race, year)
        jerseys = cycling.results.jerseys(race, year)
    except APIError as e:
        sys.exit(str(e))
    print(f"{standings.meta['race']['name']} {year}\n")
    for row in standings.items(max=20):
        time = "" if row["time_s"] is None else clock(row["time_s"]) if row["rank"] == 1 else "+" + clock(row["gap_s"] or 0)
        print(f"{row['rank'] or '':>3}  {row['rider']['name']:<28} {(row['team'] or '')[:28]:<28} {time:>10}")
    print()
    for row in jerseys:
        if row["after_stage"] is None and row["jersey"] != "leader":
            print(f"{row['jersey'].capitalize()}: {row['rider']['name']}")
