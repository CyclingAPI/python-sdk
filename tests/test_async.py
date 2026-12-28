from __future__ import annotations

import pytest

from cyclingapi import QuotaExceededError


@pytest.mark.asyncio
async def test_pages_and_filters(acycling, q):
    q.page([1], next_cursor="c_2")
    q.page([2], next_cursor=None)
    page = await acycling.calendar.list(discipline="road")
    assert [m async for m in page.items()] == [1, 2]
    assert q.query() == {"discipline": "road", "cursor": "c_2"}


@pytest.mark.asyncio
async def test_items_stop_at_max_without_fetching_more(acycling, q):
    q.page([1, 2, 3], next_cursor="c_2")
    page = await acycling.yesterday.results()
    assert [m async for m in page.items(max=2)] == [1, 2] and len(q.requests) == 1
    assert page.has_more


@pytest.mark.asyncio
async def test_waits_out_the_minute_but_not_the_quota(acycling, q, slept):
    q.error(429, "rate_limited", {"retry-after": "2"})
    q.page({"name": "Tadej Pogačar"})
    assert (await acycling.riders.get("rd_xrfjqggr"))["name"] == "Tadej Pogačar"
    q.error(429, "quota_exceeded", {"retry-after": "2"})
    with pytest.raises(QuotaExceededError):
        await acycling.riders.get("rd_xrfjqggr")
    assert slept == [2.0]
