"""The registry must reach Sourcify when Etherscan cannot serve a contract."""

import pytest

from abi_to_mcp.core.exceptions import ContractNotVerifiedError
from abi_to_mcp.core.models import FetchResult
from abi_to_mcp.fetchers.base import ABIFetcher
from abi_to_mcp.fetchers.registry import FetcherRegistry

ADDRESS = "0x7a250d5630B4cF539739dF2C5dAcb4c659F2488D"


class _Unverified(ABIFetcher):
    def __init__(self):
        self.calls = 0

    def can_handle(self, source: str) -> bool:
        return True

    async def fetch(self, source: str, **kwargs) -> FetchResult:
        self.calls += 1
        raise ContractNotVerifiedError(source.lower(), kwargs.get("network", "mainnet"))


class _Serves(ABIFetcher):
    def can_handle(self, source: str) -> bool:
        return True

    async def fetch(self, source: str, **kwargs) -> FetchResult:
        return FetchResult(
            abi=[{"type": "function", "name": "WETH"}], source="sourcify", source_location=source
        )


@pytest.mark.asyncio
async def test_unverified_on_first_fetcher_falls_through_to_next():
    first = _Unverified()
    registry = FetcherRegistry()
    registry.register(first)
    registry.register(_Serves())

    result = await registry.fetch(ADDRESS, network="mainnet")

    assert result.source == "sourcify"
    assert first.calls == 1, "the failing fetcher must not be retried"
