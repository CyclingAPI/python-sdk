from __future__ import annotations

from datetime import date, datetime, timedelta, timezone

import httpx
import pytest

import cyclingapi
from cyclingapi import (
    APIError,
    AuthenticationError,
    ConnectionError,
    NotFoundError,
    QuotaExceededError,
    RateLimitError,
    ServerError,
    CyclingAPIError,
    UpgradeRequiredError,
    ValidationError,
)


def test_sends_the_key_as_a_bearer_token_and_never_in_the_address(cycling, q):
    q.page({})
    cycling.account.usage()
    r = q.requests[0]
    assert r.headers["Authorization"] == "Bearer key_test"
    assert str(r.url) == "https://api.cyclingapi.com/v1/usage"
    assert "key_test" not in repr(cycling)


def test_a_missing_key_is_refused_before_any_call(monkeypatch):
    monkeypatch.delenv("CYCLING_API_KEY", raising=False)
    for key in (None, "", "  "):
        with pytest.raises(CyclingAPIError, match="free key"):
            cyclingapi.Client(key)


def test_the_key_can_come_from_the_environment(monkeypatch):
    monkeypatch.setenv("CYCLING_API_KEY", " key_env ")
    assert cyclingapi.Client()._headers["Authorization"] == "Bearer key_env"


def test_values_are_sent_as_the_api_reads_them(cycling, q):
    q.page([])
    late = datetime(2026, 12, 21, 1, 0, tzinfo=timezone(timedelta(hours=7)))
    cycling.calendar.list(date(2026, 12, 1), late, per_page=10)
    assert q.query() == {"from": "2026-12-01", "to": "2026-12-20", "per_page": "10"}
    q.page([])
    cycling.results.general("rc_1", 2025, 12)
    assert (q.path(), q.query()) == ("/v1/results/general", {"race": "rc_1", "year": "2025", "stage": "12"})
    q.page([])
    cycling.results.day(date(2026, 12, 23))
    assert (q.path(), q.query()) == ("/v1/results/day", {"date": "2026-12-23"})


def test_ids_are_escaped_and_required(cycling, q):
    q.page({})
    cycling.riders.get("a/b c?")
    assert q.path() == "/v1/riders/a%2Fb%20c%3F"
    with pytest.raises(ValueError, match="id is required"):
        cycling.riders.get("")


def test_an_answer_behaves_like_its_data(cycling, q):
    q.json(200, {"data": {"name": "Tadej Pogačar", "record": None}, "meta": {"plan": "Free"}},
           {"x-ratelimit-limit": "10", "x-ratelimit-remaining": "9", "x-ratelimit-reset": "12", "x-quota-remaining": "49"})
    p = cycling.riders.get("rd_xrfjqggr")
    assert p["name"] == "Tadej Pogačar" and p.get("umpire", "-") == "-" and "name" in p
    assert p.rate_limit == cyclingapi.RateLimit(10, 9, 12, 49) == cycling.last_rate_limit
    assert p.to_dict()["meta"] == {"plan": "Free"}
    assert list(p.items()) == []


def test_an_empty_meta_comes_as_a_list_and_is_read_as_nothing(cycling, q):
    q.json(200, {"data": {"id": "mt_1"}, "meta": []})
    m = cycling.races.get("mt_1")
    assert m.meta == {} and not m.has_more
    assert m.rate_limit == cyclingapi.RateLimit(None, None, None, None)


def test_items_walk_every_page_with_the_same_filters(cycling, q):
    q.page([1, 2], next_cursor="c_2")
    q.page([3], next_cursor=None)
    assert list(cycling.calendar.list(discipline="road").items()) == [1, 2, 3]
    assert q.query() == {"discipline": "road", "cursor": "c_2"}


def test_a_page_number_is_dropped_once_a_cursor_takes_over(cycling, q):
    q.page([1], next_cursor="c_2")
    q.page([2])
    assert list(cycling.riders.list("pogacar", page=3).items()) == [1, 2]
    assert q.query() == {"q": "pogacar", "cursor": "c_2"}


def test_a_path_keeps_its_ids_on_the_next_page(cycling, q):
    q.page([1], next_cursor="c_2")
    q.page([2])
    assert list(cycling.races.history("rc_1").items()) == [1, 2]
    assert (q.path(), q.query()) == ("/v1/races/rc_1/history", {"cursor": "c_2"})


def test_items_stop_at_max_without_fetching_more(cycling, q):
    q.page([1, 2, 3], next_cursor="c_2")
    assert list(cycling.yesterday.results().items(max=3)) == [1, 2, 3]
    assert list(cyclingapi.Response([1], {}, httpx.Response(200)).items(max=0)) == []
    assert len(q.requests) == 1


def test_a_list_that_only_counts_its_pages_is_walked_by_number(cycling, q):
    q.page([1], page=1, total_pages=2, next_page=2)
    q.page([2], page=2, total_pages=2, next_page=None)
    assert list(cycling.coverage.seasons().items()) == [1, 2]
    assert q.query() == {"page": "2"}


def test_the_last_page_ends_the_walk_whatever_the_page_numbers_say(cycling, q):
    q.page([1], next_cursor=None, page=1, next_page=2)
    assert list(cycling.yesterday.results().items()) == [1] and len(q.requests) == 1


def test_rows_beside_other_details_are_found(cycling, q):
    q.page([1, 2], next_cursor=None, a={"ahead": 2}, b={"ahead": 0}, shared=2)
    h = cycling.riders.compare("rd_1", "rd_2")
    assert h.meta["shared"] == 2 and list(h.items()) == [1, 2]
    assert (q.path(), q.query()) == ("/v1/riders/compare", {"a": "rd_1", "b": "rd_2"})


def test_a_count_named_matches_is_not_taken_for_rows(cycling, q):
    q.page({"id": "rd_1", "wins": 186})
    assert list(cycling.riders.get("rd_1").items()) == []


def test_a_cursor_that_never_moves_cannot_loop_for_ever(cycling, q):
    for _ in range(3):
        q.page([], next_cursor="c_same")
    assert list(cycling.calendar.list().items()) == []
    assert len(q.requests) == 2


@pytest.mark.parametrize("status,code,cls", [
    (400, "bad_request", ValidationError),
    (401, "unauthorized", AuthenticationError),
    (403, "upgrade_required", UpgradeRequiredError),
    (404, "not_found", NotFoundError),
    (405, "bad_request", APIError),
    (422, "unknown_parameter", ValidationError),
    (429, "quota_exceeded", QuotaExceededError),
])
def test_errors_become_exceptions_at_once(cycling, q, slept, status, code, cls):
    q.error(status, code, {"retry-after": "5"}, plan_needed="archive")
    with pytest.raises(cls) as e:
        cycling.races.get("mt_1")
    assert (type(e.value), e.value.status, e.value.code) == (cls, status, code)
    assert str(e.value) == "Said plainly." and e.value.docs.endswith("/errors")
    if isinstance(e.value, UpgradeRequiredError):
        assert e.value.plan_needed == "archive"
    assert slept == [] and len(q.requests) == 1


def test_an_error_page_that_is_not_json_is_still_an_error(cycling, q):
    q.answers = [httpx.Response(502, text="<html>") for _ in range(3)]
    with pytest.raises(ServerError):
        cycling.account.usage()
    q.answers = [httpx.Response(200, text="<html>")]
    with pytest.raises(APIError) as e:
        cycling.account.usage()
    assert e.value.code == "bad_response"


def test_the_minutes_limit_waits_as_long_as_the_api_says(cycling, q, slept):
    q.error(429, "rate_limited", {"retry-after": "7"})
    q.page([])
    cycling.yesterday.results()
    assert slept == [7.0]


def test_a_wait_longer_than_allowed_is_raised_not_slept(cycling, q, slept):
    q.error(429, "rate_limited", {"retry-after": "3600"})
    with pytest.raises(RateLimitError) as e:
        cycling.yesterday.results()
    assert e.value.retry_after == 3600 and slept == []


def test_server_errors_and_lost_connections_are_retried_then_raised(cycling, q, slept):
    q.error(503, "server_error")
    q.answers.append(httpx.ConnectError("reset"))
    q.page([5])
    assert cycling.yesterday.results().data == [5] and len(slept) == 2
    q.answers = [httpx.ConnectError("down")] * 3
    with pytest.raises(ConnectionError):
        cycling.yesterday.results()


def test_any_path_can_be_asked_for_directly(cycling, q):
    q.page({})
    cycling.get("v1/riders/{id}/wins", {"id": "rd_1", "year": 2025})
    assert (q.path(), q.query()) == ("/v1/riders/rd_1/wins", {"year": "2025"})
