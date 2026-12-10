"""SourcifyFetcher against the Sourcify v2 API (the /files/ routes are browser-only now)."""

import httpx
import pytest

from abi_to_mcp.core.exceptions import ABINotFoundError
from abi_to_mcp.fetchers.sourcify import SourcifyFetcher

ADDRESS = "0x7a250d5630B4cF539739dF2C5dAcb4c659F2488D"

V2_BODY = {
    "matchId": "1350126",
    "match": "match",
    "chainId": "1",
    "address": ADDRESS,
    "abi": [{"type": "function", "name": "WETH", "inputs": [], "outputs": []}],
    "metadata": {
        "compiler": {"version": "0.6.6+commit.6c089d02"},
        "settings": {"compilationTarget": {"UniswapV2Router02.sol": "UniswapV2Router02"}},
    },
    "sources": {"UniswapV2Router02.sol": {"content": "contract UniswapV2Router02 {}"}},
}

V2_NOT_FOUND = {
    "match": None,
    "creationMatch": None,
    "runtimeMatch": None,
    "chainId": "1",
    "address": ADDRESS,
}


def _fetcher(handler):
    client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    return SourcifyFetcher(client=client)


@pytest.mark.asyncio
async def test_fetch_reads_abi_name_and_compiler_from_v2_contract_endpoint():
    seen = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request)
        return httpx.Response(200, json=V2_BODY)

    result = await _fetcher(handler).fetch(ADDRESS, chain_id=1)

    assert len(seen) == 1
    assert seen[0].url.path == f"/server/v2/contract/1/{ADDRESS.lower()}"
    assert seen[0].url.params["fields"] == "abi,metadata,sources"
    assert result.source == "sourcify"
    assert result.abi == V2_BODY["abi"]
    assert result.contract_name == "UniswapV2Router02"
    assert result.compiler_version == "0.6.6+commit.6c089d02"
    assert "contract UniswapV2Router02 {}" in result.source_code


@pytest.mark.asyncio
async def test_fetch_uses_chain_id_of_named_network():
    seen = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(request.url.path)
        return httpx.Response(200, json=V2_BODY)

    await _fetcher(handler).fetch(ADDRESS, network="polygon")

    assert seen == [f"/server/v2/contract/137/{ADDRESS.lower()}"]


@pytest.mark.asyncio
async def test_unverified_contract_raises_abi_not_found():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(404, json=V2_NOT_FOUND)

    with pytest.raises(ABINotFoundError):
        await _fetcher(handler).fetch(ADDRESS, chain_id=1)
