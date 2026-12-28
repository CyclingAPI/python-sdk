"""Every endpoint, grouped as resources. Each is written once and serves both clients: on
:class:`~cyclingapi.Client` a call returns a :class:`~cyclingapi.Response`, on :class:`~cyclingapi.AsyncClient` an
awaitable :class:`~cyclingapi.AsyncResponse`.

Each description ends with the smallest plan that opens it: https://cyclingapi.com/pricing

Ids start with what they name: ``rc_`` a race in all its years, ``rd_`` a rider and ``tm_`` a team in one season. A race and
a ``year`` make one edition. ``discipline`` is ``road``, ``track``, ``mtb``, ``cyclocross``, ``bmx`` or ``gravel``,
``gender`` is ``men`` or ``women``, and ``category`` is ``elite``, ``u23``, ``junior`` or ``amateur``. ``nation`` and
``country`` are three letters, such as ``SLO``. Times and gaps are in seconds. A page holds up to 50 rows.
"""

from __future__ import annotations

from datetime import date
from typing import Any, Generic, Mapping, Optional, Sequence, TypeVar, Union

R = TypeVar("R")

Day = Union[str, date]
"""``YYYY-MM-DD``, or a date."""


class _Resource(Generic[R]):
    def __init__(self, client: Any) -> None:
        self._c = client

    def _get(self, path: str, /, **params: Any) -> R:
        # "from" and "class" are words Python keeps for itself, so the methods use other names.
        named = {{"date_from": "from", "date_to": "to", "class_": "class"}.get(k, k): v for k, v in params.items()}
        return self._c.get(path, named)  # type: ignore[no-any-return]


class Today(_Resource[R]):
    """What is raced today, in UTC."""

    def races(self, discipline: Optional[str] = None, *, per_page: Optional[int] = None, page: Optional[int] = None,
              cursor: Optional[str] = None) -> R:
        """``GET /v1/today/races``: every competition running today. Plan: Free."""
        return self._get("/v1/today/races", discipline=discipline, per_page=per_page, page=page, cursor=cursor)

    def results(self, *, per_page: Optional[int] = None, page: Optional[int] = None,
                cursor: Optional[str] = None) -> R:
        """``GET /v1/today/results``: the results of every race run today, as they land. Plan: Free."""
        return self._get("/v1/today/results", per_page=per_page, page=page, cursor=cursor)

    def jerseys(self) -> R:
        """``GET /v1/today/jerseys``: who leads each jersey in the stage races running today. Plan: Free."""
        return self._get("/v1/today/jerseys")


class Yesterday(_Resource[R]):
    """What was raced yesterday, in UTC."""

    def races(self, discipline: Optional[str] = None, *, per_page: Optional[int] = None, page: Optional[int] = None,
              cursor: Optional[str] = None) -> R:
        """``GET /v1/yesterday/races``: every competition that ran yesterday. Plan: Free."""
        return self._get("/v1/yesterday/races", discipline=discipline, per_page=per_page, page=page, cursor=cursor)

    def results(self, *, per_page: Optional[int] = None, page: Optional[int] = None,
                cursor: Optional[str] = None) -> R:
        """``GET /v1/results/yesterday``: the results of every race run yesterday. Plan: Free."""
        return self._get("/v1/results/yesterday", per_page=per_page, page=page, cursor=cursor)


class Calendar(_Resource[R]):
    """Races ahead and the riders entered."""

    def list(self, date_from: Optional[Day] = None, date_to: Optional[Day] = None, *,
             discipline: Optional[str] = None, country: Optional[str] = None, gender: Optional[str] = None,
             category: Optional[str] = None, class_: Optional[str] = None, status: Optional[str] = None,
             per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/calendar``: competitions between two dates. The next 30 days when left out. Plan:
        Live."""
        return self._get("/v1/calendar", date_from=date_from, date_to=date_to, discipline=discipline, country=country,
                         gender=gender, category=category, class_=class_, status=status, per_page=per_page, page=page,
                         cursor=cursor)

    def upcoming(self, days: Optional[int] = None, *, discipline: Optional[str] = None, country: Optional[str] = None,
                 gender: Optional[str] = None, category: Optional[str] = None, class_: Optional[str] = None,
                 status: Optional[str] = None, per_page: Optional[int] = None, page: Optional[int] = None,
                 cursor: Optional[str] = None) -> R:
        """``GET /v1/calendar/upcoming``: competitions starting in the next days, up to 120. Plan: Live."""
        return self._get("/v1/calendar/upcoming", days=days, discipline=discipline, country=country, gender=gender,
                         category=category, class_=class_, status=status, per_page=per_page, page=page, cursor=cursor)

    def countries(self, year: Optional[int] = None) -> R:
        """``GET /v1/calendar/countries``: how many competitions each country hosts in a season. Plan:
        Live."""
        return self._get("/v1/calendar/countries", year=year)

    def start_lists(self, days: Optional[int] = None, *, per_page: Optional[int] = None, page: Optional[int] = None,
                    cursor: Optional[str] = None) -> R:
        """``GET /v1/calendar/startlists``: the entry lists published for the coming days. Plan: Live."""
        return self._get("/v1/calendar/startlists", days=days, per_page=per_page, page=page, cursor=cursor)

    def start_list(self, start_list_id: str, *, per_page: Optional[int] = None, page: Optional[int] = None,
                   cursor: Optional[str] = None) -> R:
        """``GET /v1/calendar/startlists/{id}``: every rider entered, with number and team. Plan: Live."""
        return self._get("/v1/calendar/startlists/{id}", id=start_list_id, per_page=per_page, page=page,
                         cursor=cursor)


class Races(_Resource[R]):
    """Races: editions, stages, start lists, winners and history."""

    def list(self, q: Optional[str] = None, *, year: Optional[int] = None, discipline: Optional[str] = None,
             gender: Optional[str] = None, category: Optional[str] = None, per_page: Optional[int] = None,
             page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/races``: races of a season by name, discipline, gender and category. This season when
        ``year`` is left out. Plan: Live."""
        return self._get("/v1/races", q=q, year=year, discipline=discipline, gender=gender, category=category,
                         per_page=per_page, page=page, cursor=cursor)

    def get(self, race_id: str, year: Optional[int] = None) -> R:  # noqa: A002
        """``GET /v1/races/{id}``: one edition: dates, stages and podium. The latest when ``year`` is left
        out. Plan: Live."""
        return self._get("/v1/races/{id}", id=race_id, year=year)

    def stages(self, race_id: str, year: int) -> R:  # noqa: A002
        """``GET /v1/races/{id}/stages``: each stage: date, start and finish, distance and height gained.
        Plan: Live."""
        return self._get("/v1/races/{id}/stages", id=race_id, year=year)

    def start_list(self, race_id: str, year: int, *, per_page: Optional[int] = None, page: Optional[int] = None,
                   cursor: Optional[str] = None) -> R:
        """``GET /v1/races/{id}/startlist``: every rider who started, by team, and how each one ended. Plan:
        Live."""
        return self._get("/v1/races/{id}/startlist", id=race_id, year=year, per_page=per_page, page=page,
                         cursor=cursor)

    def podium(self, race_id: str, year: int) -> R:  # noqa: A002
        """``GET /v1/races/{id}/podium``: the top three of an edition. Plan: Live."""
        return self._get("/v1/races/{id}/podium", id=race_id, year=year)

    def history(self, race_id: str, *, per_page: Optional[int] = None, page: Optional[int] = None,  # noqa: A002
                cursor: Optional[str] = None) -> R:
        """``GET /v1/races/{id}/history``: every edition of a race, with its podium. Plan: Live."""
        return self._get("/v1/races/{id}/history", id=race_id, per_page=per_page, page=page, cursor=cursor)

    def winners(self, race_id: str, *, per_page: Optional[int] = None, page: Optional[int] = None,  # noqa: A002
                cursor: Optional[str] = None) -> R:
        """``GET /v1/races/{id}/winners``: every winner of a race, most wins first. Plan: Live."""
        return self._get("/v1/races/{id}/winners", id=race_id, per_page=per_page, page=page, cursor=cursor)

    def records(self, race_id: str) -> R:  # noqa: A002
        """``GET /v1/races/{id}/records``: most wins, top nations, youngest and oldest winner, and fastest
        edition. Plan: Live."""
        return self._get("/v1/races/{id}/records", id=race_id)

    def margins(self, race_id: str, *, per_page: Optional[int] = None, page: Optional[int] = None,  # noqa: A002
                cursor: Optional[str] = None) -> R:
        """``GET /v1/races/{id}/margins``: the gap from winner to second in every edition. Plan: Live."""
        return self._get("/v1/races/{id}/margins", id=race_id, per_page=per_page, page=page, cursor=cursor)

    def speeds(self, race_id: str, *, per_page: Optional[int] = None, page: Optional[int] = None,  # noqa: A002
               cursor: Optional[str] = None) -> R:
        """``GET /v1/races/{id}/speeds``: the distance, winning time and average speed of every edition. Plan:
        Live."""
        return self._get("/v1/races/{id}/speeds", id=race_id, per_page=per_page, page=page, cursor=cursor)

    def winner_ages(self, race_id: str, *, per_page: Optional[int] = None, page: Optional[int] = None,  # noqa: A002
                    cursor: Optional[str] = None) -> R:
        """``GET /v1/races/{id}/winner-ages``: how old every winner was on the day. Plan: Live."""
        return self._get("/v1/races/{id}/winner-ages", id=race_id, per_page=per_page, page=page, cursor=cursor)

    def attrition(self, race_id: str, *, per_page: Optional[int] = None, page: Optional[int] = None,  # noqa: A002
                  cursor: Optional[str] = None) -> R:
        """``GET /v1/races/{id}/attrition``: starters, finishers and the finish rate of every edition. Plan:
        Live."""
        return self._get("/v1/races/{id}/attrition", id=race_id, per_page=per_page, page=page, cursor=cursor)

    def weather(self, race_id: str, year: int) -> R:  # noqa: A002
        """``GET /v1/races/{id}/weather``: the weather at the start and finish of every stage. Plan: Live."""
        return self._get("/v1/races/{id}/weather", id=race_id, year=year)

    def weather_history(self, race_id: str, *, per_page: Optional[int] = None, page: Optional[int] = None,
                        cursor: Optional[str] = None) -> R:
        """``GET /v1/races/{id}/weather-history``: the heat, rain and wind of each edition, side by side.
        Plan: Live."""
        return self._get("/v1/races/{id}/weather-history", id=race_id, per_page=per_page, page=page, cursor=cursor)


class Results(_Resource[R]):
    """Results by race, stage, jersey and day."""

    def list(self, race: str, year: int, *, stage: Optional[str] = None, classification: Optional[str] = None,
             per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/results``: every result of an edition, by ``stage`` and ``classification``. Plan:
        Live."""
        return self._get("/v1/results", race=race, year=year, stage=stage, classification=classification,
                         per_page=per_page, page=page, cursor=cursor)

    def general(self, race: str, year: int, stage: Optional[int] = None, *, per_page: Optional[int] = None,
                page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/results/general``: the overall standings, final or after a stage. Plan: Live."""
        return self._get("/v1/results/general", race=race, year=year, stage=stage, per_page=per_page, page=page,
                         cursor=cursor)

    def stage(self, race: str, year: int, stage: str, *, per_page: Optional[int] = None, page: Optional[int] = None,
              cursor: Optional[str] = None) -> R:
        """``GET /v1/results/stage``: the finish order of one stage, or of the ``prologue``. Plan: Live."""
        return self._get("/v1/results/stage", race=race, year=year, stage=stage, per_page=per_page, page=page,
                         cursor=cursor)

    def points(self, race: str, year: int, stage: Optional[int] = None, *, per_page: Optional[int] = None,
               page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/results/points``: the points standings, final or after a stage. Plan: Live."""
        return self._get("/v1/results/points", race=race, year=year, stage=stage, per_page=per_page, page=page,
                         cursor=cursor)

    def mountains(self, race: str, year: int, stage: Optional[int] = None, *, per_page: Optional[int] = None,
                  page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/results/mountains``: the climbers' standings, final or after a stage. Plan: Live."""
        return self._get("/v1/results/mountains", race=race, year=year, stage=stage, per_page=per_page, page=page,
                         cursor=cursor)

    def youth(self, race: str, year: int, stage: Optional[int] = None, *, per_page: Optional[int] = None,
              page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/results/youth``: the best young rider standings, final or after a stage. Plan: Live."""
        return self._get("/v1/results/youth", race=race, year=year, stage=stage, per_page=per_page, page=page,
                         cursor=cursor)

    def teams(self, race: str, year: int, stage: Optional[int] = None, *, per_page: Optional[int] = None,
              page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/results/teams``: the team standings, final or after a stage. Plan: Live."""
        return self._get("/v1/results/teams", race=race, year=year, stage=stage, per_page=per_page, page=page,
                         cursor=cursor)

    def non_finishers(self, race: str, year: int) -> R:
        """``GET /v1/results/non-finishers``: who left the race, on which stage and how. Plan: Live."""
        return self._get("/v1/results/non-finishers", race=race, year=year)

    def jerseys(self, race: str, year: int, jersey: Optional[str] = None) -> R:
        """``GET /v1/classifications``: who led each jersey after each stage. Plan: Live."""
        return self._get("/v1/classifications", race=race, year=year, jersey=jersey)

    def jersey_winners(self, year: int) -> R:
        """``GET /v1/jerseys/winners``: who took each jersey home in every stage race of a season. Plan:
        Live."""
        return self._get("/v1/jerseys/winners", year=year)

    def day(self, date: Optional[Day] = None, *, date_from: Optional[Day] = None, date_to: Optional[Day] = None,
            discipline: Optional[str] = None, gender: Optional[str] = None, category: Optional[str] = None,
            per_page: Optional[int] = None, page: Optional[int] = None) -> R:
        """``GET /v1/results/day``: every race that ended on a day, or over up to 8 days, each with its whole
        result. A page holds up to 20 races. Plan: Live."""
        return self._get("/v1/results/day", date=date, date_from=date_from, date_to=date_to, discipline=discipline,
                         gender=gender, category=category, per_page=per_page, page=page)


class Riders(_Resource[R]):
    """Riders: careers, wins and head to head."""

    def list(self, q: Optional[str] = None, *, nation: Optional[str] = None, per_page: Optional[int] = None,
             page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/riders``: riders by name or nation. Plan: Live."""
        return self._get("/v1/riders", q=q, nation=nation, per_page=per_page, page=page, cursor=cursor)

    def get(self, rider_id: str) -> R:  # noqa: A002
        """``GET /v1/riders/{id}``: one rider: nation, birth date and place, height, weight and career span.
        Plan: Live."""
        return self._get("/v1/riders/{id}", id=rider_id)

    def aliases(self, rider_id: str) -> R:  # noqa: A002
        """``GET /v1/riders/{id}/aliases``: whether a stored rider id is still current, and what replaces it
        if not. Plan: Live."""
        return self._get("/v1/riders/{id}/aliases", id=rider_id)

    def results(self, rider_id: str, *, year: Optional[int] = None, date_from: Optional[Day] = None,  # noqa: A002
                date_to: Optional[Day] = None, race: Optional[str] = None, discipline: Optional[str] = None,
                category: Optional[str] = None, classification: Optional[str] = None, max_rank: Optional[int] = None,
                per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/riders/{id}/results``: every result of a rider, newest first. ``max_rank=10`` gives only
        top tens. Plan: Live."""
        return self._get("/v1/riders/{id}/results", id=rider_id, year=year, date_from=date_from, date_to=date_to,
                         race=race, discipline=discipline, category=category, classification=classification,
                         max_rank=max_rank, per_page=per_page, page=page, cursor=cursor)

    def wins(self, rider_id: str, year: Optional[int] = None, *, per_page: Optional[int] = None,  # noqa: A002
             page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/riders/{id}/wins``: every stage, classification and race a rider won. Plan: Live."""
        return self._get("/v1/riders/{id}/wins", id=rider_id, year=year, per_page=per_page, page=page, cursor=cursor)

    def seasons(self, rider_id: str) -> R:  # noqa: A002
        """``GET /v1/riders/{id}/seasons``: a line per season: race days, wins, podiums, top tens and teams.
        Plan: Live."""
        return self._get("/v1/riders/{id}/seasons", id=rider_id)

    def teams(self, rider_id: str) -> R:  # noqa: A002
        """``GET /v1/riders/{id}/teams``: the teams a rider raced for, season by season. Plan: Live."""
        return self._get("/v1/riders/{id}/teams", id=rider_id)

    def compare(self, a: str, b: str, *, per_page: Optional[int] = None, page: Optional[int] = None,
                cursor: Optional[str] = None) -> R:
        """``GET /v1/riders/compare``: two riders in the same results, with how often each finished ahead in
        ``meta``. Plan: Live."""
        return self._get("/v1/riders/compare", a=a, b=b, per_page=per_page, page=page, cursor=cursor)

    def stats(self, rider_id: str) -> R:  # noqa: A002
        """``GET /v1/riders/{id}/stats``: win, podium and top ten rates, and a split by kind of result. Plan:
        Live."""
        return self._get("/v1/riders/{id}/stats", id=rider_id)

    def terrain(self, rider_id: str) -> R:  # noqa: A002
        """``GET /v1/riders/{id}/terrain``: a rider's results by type of stage. Plan: Live."""
        return self._get("/v1/riders/{id}/terrain", id=rider_id)

    def weather(self, rider_id: str) -> R:  # noqa: A002
        """``GET /v1/riders/{id}/weather``: a rider's results in rain, heat, cold and wind. Plan: Live."""
        return self._get("/v1/riders/{id}/weather", id=rider_id)


class Teams(_Resource[R]):
    """Teams."""

    def list(self, q: Optional[str] = None, *, year: Optional[int] = None, discipline: Optional[str] = None,
             country: Optional[str] = None, per_page: Optional[int] = None, page: Optional[int] = None,
             cursor: Optional[str] = None) -> R:
        """``GET /v1/teams``: the registered teams of a season, by name, discipline or country. Plan: Live."""
        return self._get("/v1/teams", q=q, year=year, discipline=discipline, country=country, per_page=per_page,
                         page=page, cursor=cursor)

    def get(self, team_id: str, year: Optional[int] = None) -> R:  # noqa: A002
        """``GET /v1/teams/{id}``: one team and its season of racing. Plan: Live."""
        return self._get("/v1/teams/{id}", id=team_id, year=year)

    def results(self, team_id: str, *, year: Optional[int] = None, date_from: Optional[Day] = None,  # noqa: A002
                date_to: Optional[Day] = None, discipline: Optional[str] = None, classification: Optional[str] = None,
                max_rank: Optional[int] = None, only: Optional[str] = None, per_page: Optional[int] = None,
                page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/teams/{id}/results``: every result its riders earned for it in the season, newest first.
        Plan: Live."""
        return self._get("/v1/teams/{id}/results", id=team_id, year=year, date_from=date_from, date_to=date_to,
                         discipline=discipline, classification=classification, max_rank=max_rank, only=only,
                         per_page=per_page, page=page, cursor=cursor)

    def riders(self, team_id: str, year: Optional[int] = None, *, per_page: Optional[int] = None,  # noqa: A002
               page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/teams/{id}/riders``: who rode for a team, with race days and wins. Plan: Live."""
        return self._get("/v1/teams/{id}/riders", id=team_id, year=year, per_page=per_page, page=page, cursor=cursor)

    def history(self, team_id: str) -> R:  # noqa: A002
        """``GET /v1/teams/{id}/history``: one team through all its seasons and sponsor names. Plan: Live."""
        return self._get("/v1/teams/{id}/history", id=team_id)


class Nations(_Resource[R]):
    """Nations."""

    def list(self, year: Optional[int] = None, *, metric: Optional[str] = None, as_of: Optional[Day] = None,
             discipline: Optional[str] = None, gender: Optional[str] = None, category: Optional[str] = None) -> R:
        """``GET /v1/nations``: nations ranked by ``wins``, ``podiums``, ``top_10`` or ``ranking_points`` in a
        season. Plan: Live."""
        return self._get("/v1/nations", year=year, metric=metric, as_of=as_of, discipline=discipline, gender=gender,
                         category=category)

    def history(self, nation: str, *, per_page: Optional[int] = None, page: Optional[int] = None,  # noqa: A002
                cursor: Optional[str] = None) -> R:
        """``GET /v1/nations/{id}/history``: a nation's wins and podiums, season by season. Plan: Live."""
        return self._get("/v1/nations/{id}/history", id=nation, per_page=per_page, page=page, cursor=cursor)


class Stats(_Resource[R]):
    """A season in figures."""

    def season(self, year: Optional[int] = None) -> R:
        """``GET /v1/stats/season``: a season at a glance: races, kilometres, winners, speed and abandons.
        Plan: Live."""
        return self._get("/v1/stats/season", year=year)

    def leaders(self, year: Optional[int] = None, metric: Optional[str] = None, *, as_of: Optional[Day] = None,
                discipline: Optional[str] = None, gender: Optional[str] = None, category: Optional[str] = None,
                nation: Optional[str] = None, per_page: Optional[int] = None, page: Optional[int] = None,
                cursor: Optional[str] = None) -> R:
        """``GET /v1/stats/leaders``: riders ranked by ``wins``, ``podiums``, ``top_10`` or
        ``ranking_points``, with the move since last week. Plan: Live."""
        return self._get("/v1/stats/leaders", year=year, metric=metric, as_of=as_of, discipline=discipline,
                         gender=gender, category=category, nation=nation, per_page=per_page, page=page, cursor=cursor)

    def teams(self, year: Optional[int] = None, metric: Optional[str] = None, *, as_of: Optional[Day] = None,
              discipline: Optional[str] = None, gender: Optional[str] = None, category: Optional[str] = None,
              per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/stats/teams``: teams ranked the same way. Plan: Live."""
        return self._get("/v1/stats/teams", year=year, metric=metric, as_of=as_of, discipline=discipline,
                         gender=gender, category=category, per_page=per_page, page=page, cursor=cursor)

    def closest_finishes(self, year: Optional[int] = None, *, per_page: Optional[int] = None,
                         page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/stats/closest-finishes``: the stage races won by the smallest margins. Plan: Live."""
        return self._get("/v1/stats/closest-finishes", year=year, per_page=per_page, page=page, cursor=cursor)

    def fastest_stages(self, year: Optional[int] = None, *, per_page: Optional[int] = None,
                       page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/stats/fastest-stages``: stages ranked by the winner's average speed. Plan: Live."""
        return self._get("/v1/stats/fastest-stages", year=year, per_page=per_page, page=page, cursor=cursor)

    def stage_types(self, year: Optional[int] = None) -> R:
        """``GET /v1/stats/stage-types``: flat, hilly, mountain and time trial stages: how many, how long and
        how fast. Plan: Live."""
        return self._get("/v1/stats/stage-types", year=year)

    def winner_ages(self, year: Optional[int] = None, *, order: Optional[str] = None, per_page: Optional[int] = None,
                    page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/stats/winner-ages``: every win of a season by the winner's age. Plan: Live."""
        return self._get("/v1/stats/winner-ages", year=year, order=order, per_page=per_page, page=page, cursor=cursor)

    def summit_finishes(self, year: Optional[int] = None, *, min_altitude: Optional[int] = None,
                        per_page: Optional[int] = None, page: Optional[int] = None,
                        cursor: Optional[str] = None) -> R:
        """``GET /v1/stages/summit-finishes``: the stages that finished highest, with the height gained. Plan:
        Live."""
        return self._get("/v1/stages/summit-finishes", year=year, min_altitude=min_altitude, per_page=per_page,
                         page=page, cursor=cursor)


class Weather(_Resource[R]):
    """The weather races were ridden in."""

    def stage(self, race: str, year: int, stage: str) -> R:
        """``GET /v1/weather/stage``: one stage: the weather at both ends, and the top ten who raced in it.
        Plan: Live."""
        return self._get("/v1/weather/stage", race=race, year=year, stage=stage)

    def extremes(self, metric: Optional[str] = None, *, year: Optional[int] = None, per_page: Optional[int] = None,
                 page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/weather/extremes``: the ``hottest``, ``coldest``, ``wettest``, ``windiest`` or
        ``snowiest`` stages. Plan: Live."""
        return self._get("/v1/weather/extremes", metric=metric, year=year, per_page=per_page, page=page,
                         cursor=cursor)

    def specialists(self, condition: Optional[str] = None, *, year: Optional[int] = None,
                    per_page: Optional[int] = None, page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/weather/specialists``: the riders with most stage wins in ``rain``, ``heat``, ``cold``,
        ``wind`` or ``snow``. Plan: Live."""
        return self._get("/v1/weather/specialists", condition=condition, year=year, per_page=per_page, page=page,
                         cursor=cursor)


class Places(_Resource[R]):
    """Start and finish towns."""

    def find(self, q: str) -> R:
        """``GET /v1/places``: towns by name, with position and altitude. Plan: Live."""
        return self._get("/v1/places", q=q)


class Coverage(_Resource[R]):
    """What is held."""

    def totals(self) -> R:
        """``GET /v1/coverage``: how much is held, by discipline. Plan: Free."""
        return self._get("/v1/coverage")

    def decades(self, discipline: Optional[str] = None) -> R:
        """``GET /v1/coverage/decades``: races and results held for each decade. Plan: Free."""
        return self._get("/v1/coverage/decades", discipline=discipline)

    def seasons(self, *, discipline: Optional[str] = None, year: Optional[int] = None, gender: Optional[str] = None,
                category: Optional[str] = None, region: Optional[str] = None, per_page: Optional[int] = None,
                page: Optional[int] = None, cursor: Optional[str] = None) -> R:
        """``GET /v1/coverage/seasons``: races and results held for each season. Plan: Free."""
        return self._get("/v1/coverage/seasons", discipline=discipline, year=year, gender=gender, category=category,
                         region=region, per_page=per_page, page=page, cursor=cursor)

    def races(self, q: str) -> R:
        """``GET /v1/coverage/races``: which years of a race are held. It also finds a race's id, by at least
        3 letters of its name. Plan: Free."""
        return self._get("/v1/coverage/races", q=q)

    def editions(self, race: Optional[str] = None, year: Optional[int] = None, *, from_year: Optional[int] = None,
                 to_year: Optional[int] = None, discipline: Optional[str] = None, gender: Optional[str] = None,
                 category: Optional[str] = None, per_page: Optional[int] = None, page: Optional[int] = None,
                 cursor: Optional[str] = None) -> R:
        """``GET /v1/coverage/editions``: how complete each edition of a race is. Give a race, a year or both.
        Plan: Free."""
        return self._get("/v1/coverage/editions", race=race, year=year, from_year=from_year, to_year=to_year,
                         discipline=discipline, gender=gender, category=category, per_page=per_page, page=page,
                         cursor=cursor)


class Account(_Resource[R]):
    """Your key."""

    def usage(self) -> R:
        """``GET /v1/usage``: the plan, calls used and the limits. Not counted as a call. Plan: Free."""
        return self._get("/v1/usage")
