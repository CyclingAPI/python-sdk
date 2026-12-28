"""Yesterday's cycling podiums and today's races. Works on the free key.

Run: CYCLING_API_KEY=... python examples/quickstart.py
"""

from cyclingapi import Client

with Client() as cycling:
    podiums = {}
    for row in cycling.yesterday.results().items():
        if row["rank"] and row["rank"] <= 3 and row["classification"] in ("general", "stage"):
            stage = f", stage {row['stage']}" if row["stage"] else ""
            podiums.setdefault((row["race"]["id"], row["race"]["name"] + stage, row["classification"]), []).append(row)
    print("Yesterday" if podiums else "No results landed yesterday.")
    for (_, name, _), rows in podiums.items():
        print(f"  {name}")
        for row in sorted(rows, key=lambda x: x["rank"]):
            print(f"    {row['rank']}  {row['rider']['name']} ({row['rider'].get('nation') or '?'}), {row['team'] or 'no team'}")
    print("\nToday")
    for race in cycling.today.races().items():
        print(f"  {race['name']}, {race['discipline']}, {race['country']}")
