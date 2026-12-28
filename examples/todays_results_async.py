"""Today's race winners, printed as they land. Works on the free key, at one round every hour.

Run: CYCLING_API_KEY=... python examples/todays_results_async.py
"""

import asyncio

from cyclingapi import AsyncClient


async def main() -> None:
    seen = set()
    async with AsyncClient() as cycling:
        while True:
            page = await cycling.today.results()
            for row in page:  # the first page only, to stay inside a free key's calls
                key = (row["race"]["id"], row["stage"], row["classification"], row["scope"])
                if row["rank"] == 1 and key not in seen:
                    seen.add(key)
                    print(f"{row['race']['name']}, {row['classification']} {row['scope'] or ''}: {row['rider']['name']}")
            await asyncio.sleep(3600)


try:
    asyncio.run(main())
except KeyboardInterrupt:
    pass
