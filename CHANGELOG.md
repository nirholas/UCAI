# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Fixed

- Generating from a contract address works again. The Etherscan fetcher now calls API V2 (`/v2/api?chainid=`), which needs a free `ETHERSCAN_API_KEY`; the retired V1 endpoint rejected every request.
- The Sourcify fetcher now uses `/v2/contract/{chainId}/{address}` and needs no key; the old file-list route no longer answers.
- A contract that Etherscan reports as unverified, or an Etherscan lookup without a key, now falls back to Sourcify instead of failing.

## [0.1.0] - 2026-01-05

### Added

- Initial release on PyPI as `abi-to-mcp`.
