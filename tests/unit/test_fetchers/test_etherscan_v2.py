"""EtherscanFetcher against Etherscan API V2 (the V1 endpoints were shut down)."""

import json

import httpx
import pytest

from abi_to_mcp.core.exceptions import ABINotFoundError, ContractNotVerifiedError
from abi_to_mcp.fetchers.etherscan import EtherscanFetcher

ADDRESS = "0x7a250d5630B4cF539739dF2C5dAcb4c659F2488D"
ABI = [{"type": "function", "name": "WETH", "inputs": [], "outputs": []}]


def _fetcher(handler, api_key="k"):
    client = httpx.AsyncClient(transport=httpx.MockTransport(handler))
    return EtherscanFetcher(api_key=api_key, client=client)


@pytest.mark.asyncio
async def test_getabi_goes_to_v2_endpoint_with_chainid_and_key():
    getabi = []

    def handler(request: httpx.Request) -> httpx.Response:
        params = request.url.params
        if params["action"] == "getabi":
            getabi.append(request)
            return httpx.Response(200, json={"status": "1", "message": "OK", "result": json.dumps(ABI)})
        return httpx.Response(200, json={"jsonrpc": "2.0", "id": 1, "result": "0x"})

    result = await _fetcher(handler).fetch(ADDRESS, network="base")

    assert result.abi == ABI
    assert len(getabi) == 1
    request = getabi[0]
    assert request.url.host == "api.etherscan.io"
    assert request.url.path == "/v2/api"
    assert request.url.params["chainid"] == "8453"
    assert request.url.params["apikey"] == "k"


@pytest.mark.asyncio
async def test_proxy_probes_also_carry_chainid():
    probes = []

    def handler(request: httpx.Request) -> httpx.Response:
        params = request.url.params
        if params["action"] == "getabi":
            return httpx.Response(200, json={"status": "1", "message": "OK", "result": json.dumps(ABI)})
        probes.append(request)
        return httpx.Response(200, json={"jsonrpc": "2.0", "id": 1, "result": "0x"})

    await _fetcher(handler).fetch(ADDRESS, network="polygon")

    assert probes, "proxy detection should issue its probes"
    for request in probes:
        assert request.url.path == "/v2/api"
        assert request.url.params["chainid"] == "137"


@pytest.mark.asyncio
async def test_missing_key_does_not_call_etherscan_and_says_why():
    def handler(request: httpx.Request) -> httpx.Response:
        raise AssertionError("no request may be sent without an API key")

    fetcher = _fetcher(handler, api_key=None)
    fetcher._api_key = None

    with pytest.raises(ABINotFoundError) as exc_info:
        await fetcher.fetch(ADDRESS, network="mainnet")

    assert "ETHERSCAN_API_KEY" in str(exc_info.value)


@pytest.mark.asyncio
async def test_unverified_contract_still_reported_as_unverified():
    def handler(request: httpx.Request) -> httpx.Response:
        return httpx.Response(
            200,
            json={"status": "0", "message": "NOTOK", "result": "Contract source code not verified"},
        )

    with pytest.raises(ContractNotVerifiedError):
        await _fetcher(handler).fetch(ADDRESS, network="mainnet")
