# Cycling API: Python client

The official Python client for the [Cycling API](https://cyclingapi.com): cycling race and stage results since 1869, overall standings after every stage, jerseys, start lists, rider careers, teams, race history and the weather on the day, for road, track, mountain bike, cyclocross, BMX and gravel, men and women.

[Website](https://cyclingapi.com) · [Documentation](https://cyclingapi.com/documentation) · [Get a free key](https://cyclingapi.com/signup) · [Plans](https://cyclingapi.com/pricing) · [Support](https://cyclingapi.com/support)

```python
from cyclingapi import Client

cycling = Client("your key")

for row in cycling.yesterday.results().items():
    if row["rank"] and row["rank"] <= 3:
        print(row["race"]["name"], row["rank"], row["rider"]["name"], row["rider"]["nation"])
```

That runs on the free key.

## Contents

- [What the data covers](#what-the-data-covers)
- [Install](#install)
- [Quick start](#quick-start)
- [What the free key opens](#what-the-free-key-opens)
- [Recipes](#recipes): [find a race](#find-a-race) · [overall standings](#overall-standings) · [stage results](#stage-results) · [points and mountains](#points-mountains-and-youth) · [jerseys](#jerseys) · [stages](#the-stages-of-a-race) · [race history](#race-history) · [a rider's career](#a-riders-career) · [head to head](#head-to-head) · [start lists](#the-calendar-and-start-lists) · [season leaders](#season-leaders) · [weather](#weather) · [pandas](#results-into-pandas)
- [Every endpoint](#every-endpoint)
- [Paging](#paging)
- [Async](#async)
- [Errors](#errors)
- [Limits and retries](#limits-and-retries)
- [Settings](#settings)
- [Questions](#questions)

## What the data covers

| | |
|---|---|
| **Results** | More than 12.7 million, with time, gap, points and team where the race publishes them |
| **Races** | More than 76,000 in 151 countries, the oldest from 1869 |
| **Disciplines** | Road, track, mountain bike, cyclocross, BMX and gravel |
| **Standings** | Overall, points, mountains, youth and team, final or after a stage |
| **Riders** | More than 330,000, with every result, win, season and team |
| **Start lists** | Who is entered for the races ahead, and who started and left each past one |
| **History** | Winners, margins, speeds, ages and finish rates for every edition of a race |
| **Weather** | Heat, rain and wind at the start and finish of each stage, and how riders do in them |

Old editions are not all complete. `cycling.coverage.editions("rc_...")` says what is held for each one, and is free.

## Install

```bash
pip install git+https://github.com/CyclingAPI/python-sdk
```

Python 3.9 or newer. The only dependency is [httpx](https://www.python-httpx.org).

## Quick start

1. Get a [free key](https://cyclingapi.com/signup). No card is needed.
2. Set it as `CYCLING_API_KEY`, or pass it to `Client("your key")`.
3. Ask for something:

```python
from cyclingapi import Client

with Client() as cycling:
    for race in cycling.today.races().items():
        print(race["name"], race["discipline"], race["country"], "day", race["day"])
```

An answer behaves like the data inside it, and also tells you about the call:

```python
totals = cycling.coverage.totals()
totals["first_season"]                      # 1869
totals.data                                 # the plain dict
totals.meta                                 # paging, and notes on the answer
totals.rate_limit.quota_remaining           # calls left, when the API says
```

There are more ready-to-run scripts in [`examples/`](examples).

## What the free key opens

The calls marked **Free** in [the table below](#every-endpoint), at 50 calls a day and 10 a minute: races, results and jerseys of today and yesterday, and what is held for every race.

A call your plan does not reach raises `UpgradeRequiredError`, and `plan_needed` names the plan that opens it.

## Recipes

### Find a race

```python
for race in cycling.races.list("tour de france", year=2025).items():
    print(race["id"], race["name"], race["gender"], race["category"], race["start_date"])

for race in cycling.coverage.races("paris-roubaix"):            # works on the free key
    print(race["id"], race["name"], race["first_year"], race["last_year"], race["editions"])
```

An id names the race in all its years, so `"rc_ed2bkwva"` with 2025 is the 2025 Tour de France. Some races were once held under a second id. That one still works, and the answer then carries the id the race goes by now.

### Overall standings

```python
tour = "rc_ed2bkwva"
for row in cycling.results.general(tour, 2025).items(max=10):
    print(row["rank"], row["rider"]["name"], row["team"], row["gap_s"])

cycling.results.general(tour, 2025, 12)                         # after stage 12
```

### Stage results

```python
for row in cycling.results.stage("rc_ed2bkwva", 2025, 1).items(max=10):
    print(row["rank"], row["rider"]["name"], row["time_s"], row["gap_s"])

for row in cycling.results.non_finishers("rc_ed2bkwva", 2025):
    print("stage", row["stage"], row["rider"]["name"], row["status"])
```

### Points, mountains and youth

```python
for row in cycling.results.points("rc_ed2bkwva", 2025, 5).items(max=10):
    print(row["scope"], row["rank"], row["rider"]["name"])      # overall: the standings, stage: that stage alone
```

### Jerseys

```python
for row in cycling.results.jerseys("rc_ed2bkwva", 2025, "leader"):
    print(row["after_stage"] or "final", row["rider"]["name"], row["value"])
```

Rows with no `after_stage` are the final holders.

### The stages of a race

```python
for stage in cycling.races.stages("rc_ed2bkwva", 2025):
    print(stage["number"], stage["date"], stage["start"], "to", stage["finish"], stage["distance_km"], "km")
```

### Race history

```python
for row in cycling.races.winners("rc_ed2bkwva").items(max=10):
    print(row["rider"]["name"], row["wins"], row["years"])

for row in cycling.races.speeds("rc_ed2bkwva").items():
    print(row["year"], row["distance_km"], "km at", row["avg_kmh"], "km/h")

for row in cycling.races.attrition("rc_ed2bkwva").items(max=10):
    print(row["year"], row["starters"], "started,", row["finishers"], "finished")
```

### A rider's career

```python
rider = cycling.riders.list("pogačar")[0]
for season in cycling.riders.seasons(rider["id"]):
    print(season["year"], season["race_days"], "days", season["wins"], "wins", season["teams"])

for win in cycling.riders.wins(rider["id"], 2025).items():
    print(win["date"], win["race"]["name"], win["stage"] or win["classification"])

for x in cycling.riders.terrain(rider["id"]):
    print(x["stage_type"], x["win_rate"], x["avg_rank"])
```

### Head to head

```python
duel = cycling.riders.compare("rd_7jwg0m39", "rd_rhcz59kx")
a, b = duel.meta["a"], duel.meta["b"]
print(a["name"], a["ahead"], "to", b["ahead"], b["name"], "in", duel.meta["shared"], "shared results")
```

### The calendar and start lists

```python
for race in cycling.calendar.upcoming(14, discipline="road").items():
    print(race["start_date"], race["name"], race["country"], race["venue"])

for entry in cycling.calendar.start_lists(7):
    riders = cycling.calendar.start_list(entry["id"])
    print(entry["date"], entry["name"], entry["riders"], "riders, number 1:", riders[0]["rider"]["name"])
```

### Season leaders

```python
for row in cycling.stats.leaders(2025, "wins", discipline="road", gender="men", category="elite").items(max=10):
    print(row["position"], row["rider"]["name"], row["wins"], "wins")
```

### Weather

```python
for stage in cycling.races.weather("rc_ed2bkwva", 2025):
    w = stage["finish_weather"]
    print(stage["stage"], w["conditions"], w["temp_max_c"], "C", w["precip_mm"], "mm", w["wind_max_kmh"], "km/h")

for row in cycling.weather.specialists("rain").items(max=10):
    print(row["rider"]["name"], row["stage_wins"], "stage wins in the rain")
```

### Results into pandas

```python
import pandas as pd

df = pd.json_normalize(list(cycling.results.general("rc_ed2bkwva", 2025).items()))
df.groupby("team")["gap_s"].min().sort_values()
```

## Every endpoint

The 71 endpoints here link to the documentation, with every parameter. The last column is the smallest plan that opens a call. The plan also sets the seasons it reads: Live this season, Archive every season up to yesterday, and Complete everything.

### Today

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `today.races()` | [`GET /v1/today/races`](https://cyclingapi.com/documentation/races_today) | Every competition running today | Free |
| `today.results()` | [`GET /v1/today/results`](https://cyclingapi.com/documentation/results_today) | The results of every race run today, as they land | Free |
| `today.jerseys()` | [`GET /v1/today/jerseys`](https://cyclingapi.com/documentation/jerseys_today) | Who leads each jersey in the stage races running today | Free |

### Yesterday

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `yesterday.races()` | [`GET /v1/yesterday/races`](https://cyclingapi.com/documentation/races_yesterday) | Every competition that ran yesterday | Free |
| `yesterday.results()` | [`GET /v1/results/yesterday`](https://cyclingapi.com/documentation/results_yesterday) | The results of every race run yesterday | Free |

### Calendar and start lists

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `calendar.list()` | [`GET /v1/calendar`](https://cyclingapi.com/documentation/calendar) | Competitions between two dates | Live |
| `calendar.upcoming()` | [`GET /v1/calendar/upcoming`](https://cyclingapi.com/documentation/calendar_upcoming) | Competitions starting in the next days, up to 120 | Live |
| `calendar.countries()` | [`GET /v1/calendar/countries`](https://cyclingapi.com/documentation/calendar_countries) | How many competitions each country hosts in a season | Live |
| `calendar.start_lists()` | [`GET /v1/calendar/startlists`](https://cyclingapi.com/documentation/startlists) | The entry lists published for the coming days | Live |
| `calendar.start_list()` | [`GET /v1/calendar/startlists/{id}`](https://cyclingapi.com/documentation/startlist) | Every rider entered, with number and team | Live |

### Races

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `races.list()` | [`GET /v1/races`](https://cyclingapi.com/documentation/races) | Races of a season by name, discipline, gender and category | Live |
| `races.get()` | [`GET /v1/races/{id}`](https://cyclingapi.com/documentation/race) | One edition: dates, stages and podium | Live |
| `races.stages()` | [`GET /v1/races/{id}/stages`](https://cyclingapi.com/documentation/race_stages) | Each stage: date, start and finish, distance and height gained | Live |
| `races.start_list()` | [`GET /v1/races/{id}/startlist`](https://cyclingapi.com/documentation/race_startlist) | Every rider who started, by team, and how each one ended | Live |
| `races.podium()` | [`GET /v1/races/{id}/podium`](https://cyclingapi.com/documentation/race_podium) | The top three of an edition | Live |
| `races.history()` | [`GET /v1/races/{id}/history`](https://cyclingapi.com/documentation/race_history) | Every edition of a race, with its podium | Live |
| `races.winners()` | [`GET /v1/races/{id}/winners`](https://cyclingapi.com/documentation/race_winners) | Every winner of a race, most wins first | Live |
| `races.records()` | [`GET /v1/races/{id}/records`](https://cyclingapi.com/documentation/race_records) | Most wins, top nations, youngest and oldest winner, and fastest edition | Live |
| `races.margins()` | [`GET /v1/races/{id}/margins`](https://cyclingapi.com/documentation/race_margins) | The gap from winner to second in every edition | Live |
| `races.speeds()` | [`GET /v1/races/{id}/speeds`](https://cyclingapi.com/documentation/race_speeds) | The distance, winning time and average speed of every edition | Live |
| `races.winner_ages()` | [`GET /v1/races/{id}/winner-ages`](https://cyclingapi.com/documentation/race_winner_ages) | How old every winner was on the day | Live |
| `races.attrition()` | [`GET /v1/races/{id}/attrition`](https://cyclingapi.com/documentation/race_attrition) | Starters, finishers and the finish rate of every edition | Live |
| `races.weather()` | [`GET /v1/races/{id}/weather`](https://cyclingapi.com/documentation/race_weather) | The weather at the start and finish of every stage | Live |
| `races.weather_history()` | [`GET /v1/races/{id}/weather-history`](https://cyclingapi.com/documentation/weather_history) | The heat, rain and wind of each edition, side by side | Live |

### Results and jerseys

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `results.list()` | [`GET /v1/results`](https://cyclingapi.com/documentation/results) | Every result of an edition, by `stage` and `classification` | Live |
| `results.general()` | [`GET /v1/results/general`](https://cyclingapi.com/documentation/results_general) | The overall standings, final or after a stage | Live |
| `results.stage()` | [`GET /v1/results/stage`](https://cyclingapi.com/documentation/results_stage) | The finish order of one stage, or of the `prologue` | Live |
| `results.points()` | [`GET /v1/results/points`](https://cyclingapi.com/documentation/results_points) | The points standings, final or after a stage | Live |
| `results.mountains()` | [`GET /v1/results/mountains`](https://cyclingapi.com/documentation/results_mountains) | The climbers' standings, final or after a stage | Live |
| `results.youth()` | [`GET /v1/results/youth`](https://cyclingapi.com/documentation/results_youth) | The best young rider standings, final or after a stage | Live |
| `results.teams()` | [`GET /v1/results/teams`](https://cyclingapi.com/documentation/results_teams) | The team standings, final or after a stage | Live |
| `results.non_finishers()` | [`GET /v1/results/non-finishers`](https://cyclingapi.com/documentation/non_finishers) | Who left the race, on which stage and how | Live |
| `results.jerseys()` | [`GET /v1/classifications`](https://cyclingapi.com/documentation/classifications) | Who led each jersey after each stage | Live |
| `results.jersey_winners()` | [`GET /v1/jerseys/winners`](https://cyclingapi.com/documentation/jersey_winners) | Who took each jersey home in every stage race of a season | Live |
| `results.day()` | [`GET /v1/results/day`](https://cyclingapi.com/documentation/results_day) | Every race that ended on a day, or over up to 8 days, each with its whole result | Live |

### Riders

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `riders.list()` | [`GET /v1/riders`](https://cyclingapi.com/documentation/riders) | Riders by name or nation | Live |
| `riders.get()` | [`GET /v1/riders/{id}`](https://cyclingapi.com/documentation/rider) | One rider: nation, birth date and place, height, weight and career span | Live |
| `riders.aliases()` | [`GET /v1/riders/{id}/aliases`](https://cyclingapi.com/documentation/rider) | Whether a stored rider id is still current, and what replaces it if not | Live |
| `riders.results()` | [`GET /v1/riders/{id}/results`](https://cyclingapi.com/documentation/rider_results) | Every result of a rider, newest first | Live |
| `riders.wins()` | [`GET /v1/riders/{id}/wins`](https://cyclingapi.com/documentation/rider_wins) | Every stage, classification and race a rider won | Live |
| `riders.seasons()` | [`GET /v1/riders/{id}/seasons`](https://cyclingapi.com/documentation/rider_seasons) | A line per season: race days, wins, podiums, top tens and teams | Live |
| `riders.teams()` | [`GET /v1/riders/{id}/teams`](https://cyclingapi.com/documentation/rider_teams) | The teams a rider raced for, season by season | Live |
| `riders.compare()` | [`GET /v1/riders/compare`](https://cyclingapi.com/documentation/riders_compare) | Two riders in the same results, with how often each finished ahead in `meta` | Live |
| `riders.stats()` | [`GET /v1/riders/{id}/stats`](https://cyclingapi.com/documentation/rider_stats) | Win, podium and top ten rates, and a split by kind of result | Live |
| `riders.terrain()` | [`GET /v1/riders/{id}/terrain`](https://cyclingapi.com/documentation/rider_terrain) | A rider's results by type of stage | Live |
| `riders.weather()` | [`GET /v1/riders/{id}/weather`](https://cyclingapi.com/documentation/rider_weather) | A rider's results in rain, heat, cold and wind | Live |

### Teams

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `teams.list()` | [`GET /v1/teams`](https://cyclingapi.com/documentation/teams) | The registered teams of a season, by name, discipline or country | Live |
| `teams.get()` | [`GET /v1/teams/{id}`](https://cyclingapi.com/documentation/team) | One team and its season of racing | Live |
| `teams.results()` | [`GET /v1/teams/{id}/results`](https://cyclingapi.com/documentation/team) | Every result its riders earned for it in the season, newest first | Live |
| `teams.riders()` | [`GET /v1/teams/{id}/riders`](https://cyclingapi.com/documentation/team) | Who rode for a team, with race days and wins | Live |
| `teams.history()` | [`GET /v1/teams/{id}/history`](https://cyclingapi.com/documentation/team_history) | One team through all its seasons and sponsor names | Live |

### Nations

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `nations.list()` | [`GET /v1/nations`](https://cyclingapi.com/documentation/nations) | Nations ranked by `wins`, `podiums`, `top_10` or `ranking_points` in a season | Live |
| `nations.history()` | [`GET /v1/nations/{id}/history`](https://cyclingapi.com/documentation/nation_history) | A nation's wins and podiums, season by season | Live |

### Season statistics

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `stats.season()` | [`GET /v1/stats/season`](https://cyclingapi.com/documentation/stats_season) | A season at a glance: races, kilometres, winners, speed and abandons | Live |
| `stats.leaders()` | [`GET /v1/stats/leaders`](https://cyclingapi.com/documentation/stats_leaders) | Riders ranked by `wins`, `podiums`, `top_10` or `ranking_points`, with the move since last week | Live |
| `stats.teams()` | [`GET /v1/stats/teams`](https://cyclingapi.com/documentation/stats_teams) | Teams ranked the same way | Live |
| `stats.closest_finishes()` | [`GET /v1/stats/closest-finishes`](https://cyclingapi.com/documentation/stats_closest) | The stage races won by the smallest margins | Live |
| `stats.fastest_stages()` | [`GET /v1/stats/fastest-stages`](https://cyclingapi.com/documentation/stats_fastest) | Stages ranked by the winner's average speed | Live |
| `stats.stage_types()` | [`GET /v1/stats/stage-types`](https://cyclingapi.com/documentation/stats_stage_types) | Flat, hilly, mountain and time trial stages: how many, how long and how fast | Live |
| `stats.winner_ages()` | [`GET /v1/stats/winner-ages`](https://cyclingapi.com/documentation/stats_youngest) | Every win of a season by the winner's age | Live |
| `stats.summit_finishes()` | [`GET /v1/stages/summit-finishes`](https://cyclingapi.com/documentation/summit_finishes) | The stages that finished highest, with the height gained | Live |

### Weather

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `weather.stage()` | [`GET /v1/weather/stage`](https://cyclingapi.com/documentation/weather_stage) | One stage: the weather at both ends, and the top ten who raced in it | Live |
| `weather.extremes()` | [`GET /v1/weather/extremes`](https://cyclingapi.com/documentation/weather_extremes) | The `hottest`, `coldest`, `wettest`, `windiest` or `snowiest` stages | Live |
| `weather.specialists()` | [`GET /v1/weather/specialists`](https://cyclingapi.com/documentation/weather_specialists) | The riders with most stage wins in `rain`, `heat`, `cold`, `wind` or `snow` | Live |

### Places

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `places.find()` | [`GET /v1/places`](https://cyclingapi.com/documentation/places) | Towns by name, with position and altitude | Live |

### Coverage

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `coverage.totals()` | [`GET /v1/coverage`](https://cyclingapi.com/documentation/coverage) | How much is held, by discipline | Free |
| `coverage.decades()` | [`GET /v1/coverage/decades`](https://cyclingapi.com/documentation/coverage_decades) | Races and results held for each decade | Free |
| `coverage.seasons()` | [`GET /v1/coverage/seasons`](https://cyclingapi.com/documentation/coverage_seasons) | Races and results held for each season | Free |
| `coverage.races()` | [`GET /v1/coverage/races`](https://cyclingapi.com/documentation/coverage_races) | Which years of a race are held | Free |
| `coverage.editions()` | [`GET /v1/coverage/editions`](https://cyclingapi.com/documentation/coverage_races) | How complete each edition of a race is | Free |

### Your key

| Call | Endpoint | What it gives | Plan |
|---|---|---|---|
| `account.usage()` | [`GET /v1/usage`](https://cyclingapi.com/documentation/usage) | The plan, calls used and the limits | Free |

## Paging

Long lists come up to 50 rows a page. `items()` walks all of them, fetching as it goes:

```python
for row in cycling.riders.results("rd_xrfjqggr").items():         # every result
    ...
for row in cycling.riders.results("rd_xrfjqggr").items(max=20):  # the last 20
    ...
for page in cycling.races.history("rc_ed2bkwva").pages():
    print(page.meta["count"])
```

Each page is one call.

## Async

`AsyncClient` has the same resources and calls:

```python
import asyncio
from cyclingapi import AsyncClient

async def main():
    async with AsyncClient() as cycling:
        a, b = await asyncio.gather(cycling.riders.get("rd_xrfjqggr"), cycling.riders.get("rd_7jwg0m39"))
        print(a["name"], b["name"])
        page = await cycling.yesterday.results()
        async for row in page.items():
            print(row["race"]["name"], row["rank"], row["rider"]["name"])

asyncio.run(main())
```

## Errors

Every error extends `CyclingAPIError`. Those the API sends also carry `status`, `code` and `docs`, a link that explains it.

| Exception | When |
|---|---|
| `AuthenticationError` | No key, or one the API does not know |
| `UpgradeRequiredError` | The endpoint or the seasons are on a bigger plan, which `plan_needed` names |
| `NotFoundError` | Nothing has that id |
| `ValidationError` | A parameter is missing, malformed or unknown; the message names it |
| `RateLimitError` | Too many calls this minute, and the retries ran out |
| `QuotaExceededError` | The day's calls (free key) or month's calls are spent |
| `ServerError` | Something went wrong on the API's side |
| `ConnectionError` | No answer came back |

```python
from cyclingapi import NotFoundError, UpgradeRequiredError

try:
    race = cycling.races.get("rc_ed2bkwva", 2025)
except NotFoundError:
    print("No such race")
except UpgradeRequiredError as e:
    print(e, e.plan_needed)
```

The API's own list is on the [errors page](https://cyclingapi.com/documentation/errors).

## Limits and retries

- Over the minute's limit, the client waits as long as the API asks, then tries again.
- Server errors and lost connections are tried twice more, with a growing wait.
- A spent quota, a bad request or a missing plan is raised at once.
- `cycling.last_rate_limit` holds the limits from the last answer, and `cycling.account.usage()` reads them in full without counting as a call.

The limits for each plan are on the [plans page](https://cyclingapi.com/pricing).

## Settings

```python
Client(
    api_key=None,          # or CYCLING_API_KEY
    timeout=90.0,          # seconds for one call
    max_retries=2,
    max_retry_delay=60.0,  # a longer wait is raised instead
    http_client=None,      # your own httpx.Client, for a proxy
)
```

Any path can also be asked for directly: `cycling.get("/v1/riders/{id}/wins", {"id": "rd_xrfjqggr"})`.

## Questions

**Is there a free cycling API?** Yes. A [free key](https://cyclingapi.com/signup) reads the races, results and jerseys of today and yesterday, and what is held for every race, with no card.

**Does it have Tour de France results?** Yes, every edition since 1903, with stage results, jerseys, start lists and non-finishers. The Giro, the Vuelta and the one-day classics are there too.

**Does it cover women's cycling?** Yes. Pass `gender="women"`.

**Does it cover cyclocross and mountain bike?** Yes, and track, BMX and gravel. Pass `discipline="cyclocross"`. A cyclocross season is named after the year it ends in.

**Does it have live cycling results?** Results land after each race or stage ends, through `cycling.today.results()`. It does not follow a race kilometre by kilometre.

**Can an AI assistant use it?** Yes. The API has its own [MCP server](https://cyclingapi.com/mcp) for Claude and other assistants.

**Something is wrong or missing.** For the data or your account, use the [support page](https://cyclingapi.com/support). For this client, open an [issue](https://github.com/CyclingAPI/python-sdk/issues).

## Licence

The code is MIT licensed, see [LICENSE](LICENSE). The data is under the [API's terms](https://cyclingapi.com/terms).
