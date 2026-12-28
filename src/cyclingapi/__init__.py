"""The official Python client for the Cycling API (https://cyclingapi.com).

Cycling race and stage results since 1869, jerseys, start lists, riders, teams, race history and weather, for road,
track, mountain bike, cyclocross, BMX and gravel.

>>> from cyclingapi import Client
>>> cycling = Client("...")
>>> for row in cycling.yesterday.results().items():
...     print(row["race"]["name"], row["rank"], row["rider"]["name"], row["gap_s"])
"""

from ._client import BASE_URL, AsyncClient, Client
from ._errors import (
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
from ._response import AsyncResponse, RateLimit, Response
from ._version import __version__

__all__ = [
    "Client",
    "AsyncClient",
    "Response",
    "AsyncResponse",
    "RateLimit",
    "BASE_URL",
    "CyclingAPIError",
    "ConnectionError",
    "APIError",
    "AuthenticationError",
    "UpgradeRequiredError",
    "NotFoundError",
    "ValidationError",
    "RateLimitError",
    "QuotaExceededError",
    "ServerError",
    "__version__",
]
