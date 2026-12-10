"""Fetcher registry module: picks the fetcher for a source and falls back between them."""

from typing import List, Optional, Dict, Any
from abi_to_mcp.fetchers.base import ABIFetcher
from abi_to_mcp.core.models import FetchResult
from abi_to_mcp.core.exceptions import ABINotFoundError, ContractNotVerifiedError


class FetcherRegistry:
    """Registry that selects appropriate fetcher for a source."""

    def __init__(self):
        self.fetchers: List[ABIFetcher] = []

    def register(self, fetcher: ABIFetcher) -> None:
        """Register a fetcher."""
        self.fetchers.append(fetcher)

    def get_fetcher(self, source: str) -> Optional[ABIFetcher]:
        """Get first fetcher that can handle the source."""
        for fetcher in self.fetchers:
            if fetcher.can_handle(source):
                return fetcher
        return None

    async def fetch(self, source: str, **kwargs) -> FetchResult:
        """
        Fetch from the first fetcher that can serve the source.

        For contract addresses every matching fetcher is tried in registration
        order, so an explorer that cannot serve a contract (no API key, not
        verified, rate limited) falls through to the next source such as Sourcify.

        Args:
            source: Source identifier
            **kwargs: Additional fetch options

        Returns:
            FetchResult from successful fetcher

        Raises:
            ABINotFoundError: If no fetcher can retrieve the ABI
        """
        is_address = source.startswith("0x") and len(source) == 42
        candidates = [f for f in self.fetchers if f.can_handle(source)]

        if not candidates:
            raise ABINotFoundError(source, "No fetcher can handle this source")

        if not is_address:
            return await candidates[0].fetch(source, **kwargs)

        errors = []
        for fetcher in candidates:
            try:
                return await fetcher.fetch(source, **kwargs)
            except ABINotFoundError as e:
                errors.append(f"{fetcher.__class__.__name__}: {e.reason}")
            except ContractNotVerifiedError as e:
                errors.append(f"{fetcher.__class__.__name__}: {e}")
            except Exception as e:
                errors.append(f"{fetcher.__class__.__name__}: {str(e)}")

        raise ABINotFoundError(source, f"All fetchers failed. Errors: {'; '.join(errors)}")


def create_default_registry(api_keys: Optional[Dict[str, str]] = None) -> FetcherRegistry:
    """Create registry with all default fetchers."""
    from abi_to_mcp.fetchers.file import FileFetcher
    from abi_to_mcp.fetchers.etherscan import EtherscanFetcher
    from abi_to_mcp.fetchers.sourcify import SourcifyFetcher

    registry = FetcherRegistry()

    # Order matters - file first, then etherscan, then sourcify
    registry.register(FileFetcher())

    etherscan_key = (api_keys or {}).get("etherscan")
    registry.register(EtherscanFetcher(api_key=etherscan_key))

    registry.register(SourcifyFetcher())

    return registry
