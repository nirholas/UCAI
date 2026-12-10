"""Sourcify fetcher module.

This module handles fetching ABIs from Sourcify.
"""

import re
from typing import Optional, Dict, Any

try:
    import httpx
except ImportError:
    httpx = None

from abi_to_mcp.fetchers.base import ABIFetcher
from abi_to_mcp.core.models import FetchResult
from abi_to_mcp.core.constants import NETWORKS
from abi_to_mcp.core.exceptions import ABINotFoundError, NetworkError, InvalidAddressError


class SourcifyFetcher(ABIFetcher):
    """
    Fetch ABI from Sourcify.

    Sourcify is a decentralized source code verification service.
    """

    SOURCIFY_API = "https://sourcify.dev/server"
    ADDRESS_PATTERN = re.compile(r"^0x[a-fA-F0-9]{40}$")

    def __init__(self, client: Optional["httpx.AsyncClient"] = None):
        """Initialize Sourcify fetcher, optionally with a preconfigured HTTP client."""
        if httpx is None:
            raise ImportError(
                "httpx is required for Sourcify fetcher. Install with: pip install httpx"
            )

        self.client = client or httpx.AsyncClient(timeout=30.0)

    async def fetch(
        self, source: str, chain_id: int = 1, network: Optional[str] = None, **kwargs
    ) -> FetchResult:
        """
        Fetch ABI from Sourcify.

        Args:
            source: Contract address
            chain_id: Chain ID (default: 1)
            network: Network name (optional)

        Returns:
            FetchResult with ABI and metadata
        """
        if not self.ADDRESS_PATTERN.match(source):
            raise InvalidAddressError(source)

        address = source.lower()

        # Convert network name to chain_id
        if network and network in NETWORKS:
            chain_id = NETWORKS[network]["chain_id"]

        url = f"{self.SOURCIFY_API}/v2/contract/{chain_id}/{address}"

        try:
            response = await self.client.get(url, params={"fields": "abi,metadata,sources"})
            if response.status_code == 404:
                raise ABINotFoundError(
                    source=address,
                    reason=f"Contract not found on Sourcify (chain_id: {chain_id})",
                    network=network,
                )
            response.raise_for_status()
            body = response.json()
        except httpx.HTTPStatusError as e:
            raise NetworkError(
                f"HTTP error: {e}", url=url, status_code=e.response.status_code
            ) from e
        except httpx.RequestError as e:
            raise NetworkError(f"Request failed: {e}", url=url) from e

        return self._parse_contract(body, address, chain_id, network)

    def _parse_contract(
        self, body: Dict[str, Any], address: str, chain_id: int, network: Optional[str]
    ) -> FetchResult:
        """Build a FetchResult from a Sourcify v2 contract response."""
        abi = body.get("abi")
        if not abi:
            raise ABINotFoundError(
                source=address,
                reason=f"No ABI on Sourcify (chain_id: {chain_id})",
                network=network,
            )

        metadata = body.get("metadata") or {}
        compiler_version = (metadata.get("compiler") or {}).get("version")

        contract_name = None
        targets = (metadata.get("settings") or {}).get("compilationTarget") or {}
        if targets:
            contract_name = list(targets.values())[0]

        sources = body.get("sources") or {}
        full_source = None
        if sources:
            full_source = "\n\n".join(
                f"// {name}\n{(file or {}).get('content', '')}" for name, file in sources.items()
            )

        return FetchResult(
            abi=abi,
            source="sourcify",
            source_location=address,
            contract_name=contract_name,
            compiler_version=compiler_version,
            source_code=full_source,
        )

    def can_handle(self, source: str) -> bool:
        """Check if source is an Ethereum address."""
        return bool(self.ADDRESS_PATTERN.match(source))

    async def __aenter__(self):
        """Async context manager entry."""
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit."""
        await self.client.aclose()
