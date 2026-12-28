"""The winners and speeds of a race, year by year. Needs a paid plan.

Run: CYCLING_API_KEY=... python examples/race_history.py rc_ed2bkwva
"""

import sys

from cyclingapi import APIError, Client

race = sys.argv[1] if len(sys.argv) > 1 else "rc_ed2bkwva"
with Client() as cycling:
    try:
        speeds = cycling.races.speeds(race)
        rows = list(speeds.items())
    except APIError as e:
        sys.exit(str(e))
    print(speeds.meta["race"]["name"])
    for row in rows:
        speed = f"{row['avg_kmh']:.1f} km/h" if row["avg_kmh"] else ""
        distance = f"{row['distance_km']:.0f} km" if row["distance_km"] else ""
        winner = row["winner"]["name"] if row["winner"] else "no winner"
        print(f"{row['year']}  {winner:<28} {distance:>8} {speed:>10}")
