# UCAI: agent guide

UCAI (Universal Contract AI Interface) is a Python CLI, `abi-to-mcp`, that turns a smart contract ABI or contract address into a standalone Python MCP server. PyPI package: `abi-to-mcp`. Python 3.10 or newer. See README.md for usage.

## Layout

- `src/abi_to_mcp/cli/`: Typer CLI (`main.py`, `commands/`)
- `src/abi_to_mcp/fetchers/`: ABI sources (`etherscan.py` API V2, `sourcify.py` v2, `file.py`, `registry.py` tries them in order and falls back)
- `src/abi_to_mcp/parser/`, `mapper/`: ABI parsing and Solidity-to-JSON-Schema type mapping
- `src/abi_to_mcp/generator/`: templates and tool/resource/server generators
- `src/abi_to_mcp/runtime/`: simulation and signing helpers used by generated servers
- `src/abi_to_mcp/core/constants.py`: network presets (10)
- `tests/`: pytest suite (`tests/unit`, `tests/integration`)
- `web-v2/`: Next.js web builder at https://mcp.ucai.tech (separate from the CLI; `ucai/` and `web/` are older Next.js apps)
- `docs/`: GitHub Pages / Cloudflare Pages site for https://ucai.tech (Jekyll plus a mkdocs source in `docs/docs/`)
- `plugins/ucai/`: Claude Code plugin (manifest in `.claude-plugin/`, skill in `skills/abi-to-mcp/`)

## Commands

```bash
pip install -e ".[dev]"            # in a virtualenv (make setup creates .venv and installs dev and docs extras)
python -m pytest tests             # same as make test
python -m ruff check src tests     # same as make lint
```

Fetcher tests use `httpx.MockTransport` with the real response shapes. Etherscan lookups need `ETHERSCAN_API_KEY`; Sourcify does not.

## Rules

- Follow the existing code style (ruff, line length from `pyproject.toml`).
- Fix bugs test-first: add a failing test beside the module's existing tests, then fix.
- Never put a private key in code, tests, docs or logs. `PRIVATE_KEY` is read from the environment only.
- Keep numbers in docs true: network presets are in `core/constants.py`, and the scanner's check list is in `web-v2/src/lib/security-scanner.ts`.
- The LICENSE is all rights reserved. Do not change license wording or fields.
- See [CONTRIBUTING.md](CONTRIBUTING.md) for full guidelines.
