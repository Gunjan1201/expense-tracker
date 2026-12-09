import asyncio
from decimal import Decimal

import httpx
import pytest

from expense_tracker.rates import RatesError, fetch_rates


def test_fetch_rates_concurrent_success():
    def handler(request: httpx.Request) -> httpx.Response:
        target = request.url.params["symbols"]
        return httpx.Response(200, json={"rates": {target: 2}})

    result = asyncio.run(
        fetch_rates("USD", ["EUR", "GBP"], transport=httpx.MockTransport(handler))
    )
    assert result == {"EUR": Decimal("2"), "GBP": Decimal("2")}


def test_fetch_rates_server_error():
    transport = httpx.MockTransport(lambda r: httpx.Response(500))
    with pytest.raises(RatesError):
        asyncio.run(fetch_rates("USD", ["EUR"], transport=transport))