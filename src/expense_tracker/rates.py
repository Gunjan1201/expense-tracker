import asyncio
from decimal import Decimal

import httpx

BASE_URL = "https://api.frankfurter.dev/v1"


class RatesError(Exception):
    pass


async def _fetch_rate(client: httpx.AsyncClient, base: str, target: str) -> tuple[str, Decimal]:
    try:
        resp = await client.get(f"{BASE_URL}/latest", params={"base": base, "symbols": target})
        resp.raise_for_status()
        return target, Decimal(str(resp.json()["rates"][target]))
    except (httpx.HTTPError, KeyError, ValueError) as exc:
        raise RatesError(f"Could not fetch {base}->{target}: {exc}") from exc


async def fetch_rates(
    base: str,
    targets: list[str],
    *,
    timeout: float = 5.0,
    transport: httpx.AsyncBaseTransport | None = None,
) -> dict[str, Decimal]:
    async with httpx.AsyncClient(timeout=timeout, transport=transport) as client:
        pairs = await asyncio.gather(*(_fetch_rate(client, base, t) for t in targets))
    return dict(pairs)