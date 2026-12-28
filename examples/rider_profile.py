"""A rider's seasons and the kind of stage they win. Needs a paid plan.

Run: CYCLING_API_KEY=... python examples/rider_profile.py "tadej pogacar"
"""

import sys

from cyclingapi import APIError, Client

name = sys.argv[1] if len(sys.argv) > 1 else "tadej pogacar"
with Client() as cycling:
    try:
        found = cycling.riders.list(name)
        if not len(found):
            sys.exit(f"No rider found for {name}")
        rider = cycling.riders.get(found[0]["id"])
        seasons, terrain = cycling.riders.seasons(rider["id"]), cycling.riders.terrain(rider["id"])
    except APIError as e:
        sys.exit(str(e))
    print(f"{rider['name']} ({rider['nation']}), {rider['first_year']} to {rider['last_year']}\n\nSeason  Days  Wins  Podiums  Top 10")
    for s in seasons:
        print(f"{s['year']:>6} {s['race_days']:>5} {s['wins']:>5} {s['podiums']:>8} {s['top_10']:>7}")
    print()
    for x in terrain:
        print(f"{(x['stage_type'] or 'not known'):<28} {x['wins']} wins in {x['race_days']} days")
