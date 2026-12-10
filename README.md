# UCAI: the ABI-to-MCP server generator

**UCAI (Universal Contract AI Interface) is a Python command-line tool that turns a smart contract ABI, or a contract address, into a ready-to-run MCP server, so Claude and other AI agents can read and call EVM contracts.** The PyPI package is `abi-to-mcp`.

```bash
pip install abi-to-mcp
abi-to-mcp generate 0x7a250d5630B4cF539739dF2C5dAcb4c659F2488D -o ./uniswap-server   # Uniswap V2 router, no API key needed
```

```
    ██╗   ██╗ ██████╗ █████╗ ██╗
    ██║   ██║██╔════╝██╔══██╗██║
    ██║   ██║██║     ███████║██║
    ██║   ██║██║     ██╔══██║██║
    ╚██████╔╝╚██████╗██║  ██║██║
     ╚═════╝  ╚═════╝╚═╝  ╚═╝╚═╝
                                
    Any contract. One command. Claude speaks it.
```

<!-- mcp-name: io.github.nirholas/abi-to-mcp -->

[![PyPI version](https://badge.fury.io/py/abi-to-mcp.svg)](https://badge.fury.io/py/abi-to-mcp)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![MCP Compatible](https://img.shields.io/badge/MCP-Compatible-purple.svg)](https://modelcontextprotocol.io)
[![UCAI Standard](https://img.shields.io/badge/UCAI-Standard-blue.svg)](#-the-ucai-standard)
<p align="center">
  <a href="https://ucai.tech"><strong>Universal Contract AI Interface</strong></a>
  <a href="https://registry.modelcontextprotocol.io/?q=nirholas"><strong>☑️ UCAI in Anthropic MCP Registry</strong></a>
  &nbsp;&nbsp;|&nbsp;&nbsp;
  <a href="https://mcp.ucai.tech"><strong>🌐 Try the Web Builder →</strong></a>
  &nbsp;&nbsp;|&nbsp;&nbsp;
  <a href="https://ucai.tech"><strong>📖 Documentation</strong></a>
  &nbsp;&nbsp;|&nbsp;&nbsp;
  <a href="#-security-scanner"><strong>🛡️ Security Scanner</strong></a>
</p>

---

## 🌐 Try It Live, No Install Required

**[mcp.ucai.tech](https://mcp.ucai.tech)**: generate MCP servers directly in your browser.

```
+--------------------------------------------------------------------------+
|                                                                          |
|   MCP BUILDER                                         [Connect Wallet]   |
|                                                                          |
|   +---------------------------+--------------------------------------+   |
|   |  Pro Templates            |    Custom Contract                   |   |
|   +---------------------------+--------------------------------------+   |
|                                                                          |
|   Security Scanner: Score 87/100 - Low Risk                              |
|   |-- Contract verified on Etherscan                                     |
|   |-- Uses OpenZeppelin (audited)                                        |
|   |-- Owner can pause transfers (warning)                                |
|   +-- Mint function detected (warning)                                   |
|                                                                          |
|   What This Contract Does:                                               |
|   "ERC-20 token with standard transfer, approve, and allowance           |
|    functions."                                                           |
|                                                                          |
|   [Download Server]  [Share Link]  [Copy Config]                         |
|                                                                          |
+--------------------------------------------------------------------------+
```

**Features:**
- 🛡️ **Security Scanner**: Flags rug-pull and honeypot patterns (29 risk checks) before you connect
- 📖 **Contract Whisperer**: Explains contracts in plain English
- ⚡ **Pro Templates**: Six pre-built multi-contract bundles (flash loans, arbitrage, yield, liquidations, Base, Arbitrum)
- 🌙 **Dark/Light Mode**: Easy on the eyes
- 📥 **ZIP Download**: Complete server with `server.py`, `requirements.txt`, `README.md`
- 🔗 **Share Links**: Send `?address=0x...&network=ethereum` to anyone

---

## Overview

```
┌────────────────────────────────────────────────────────────────────────────┐
│                                                                            │
│   1. FIND                      2. GENERATE                   3. DONE       │
│                                                                            │
│   ┌─────────────────┐         ┌─────────────────┐       ┌───────────────┐  │
│   │   Etherscan     │         │                 │       │               │  │
│   │   ┌─────────┐   │         │  $ abi-to-mcp   │       │    Claude     │  │
│   │   │ Contract│   │  ────▶  │    generate     │  ──▶  │   Tools       │  │
│   │   │   ABI   │   │         │    0x7a25...    │       │               │  │
│   │   └─────────┘   │         │                 │       │  "Swap 1 ETH" │  │
│   └─────────────────┘         └─────────────────┘       └───────────────┘  │
│                                                                            │
│        Any contract              One command               AI speaks it    │
│                                                                            │
└────────────────────────────────────────────────────────────────────────────┘
```

Found a contract on Etherscan? One command. Claude can now use it.

ABIs are fetched from Etherscan (API V2, needs a free `ETHERSCAN_API_KEY`) and then Sourcify (no key). Contracts verified on Sourcify, such as the two below, work with no key at all.

```bash
pip install abi-to-mcp

# Uniswap, Claude can swap tokens
abi-to-mcp generate 0x7a250d5630B4cF539739dF2C5dAcb4c659F2488D -o ~/uniswap-server

# ETH 2.0 Beacon Deposit, Claude can explore staking
abi-to-mcp generate 0x00000000219ab540356cBB839Cbe05303d7705Fa -o ~/eth-staking-server

# Any verified contract works
abi-to-mcp generate <ANY_CONTRACT_ADDRESS>
```

**That's it.** Every ABI function becomes a Claude tool, and events become resources.

---

## Quick Start

### 1. Generate a server

```bash
pip install abi-to-mcp
abi-to-mcp generate 0x7a250d5630B4cF539739dF2C5dAcb4c659F2488D -o ~/uniswap-server
cd ~/uniswap-server && pip install -r requirements.txt
```

### 2. Connect to Claude Desktop

Add to your config (`~/Library/Application Support/Claude/claude_desktop_config.json` on Mac):

```json
{
  "mcpServers": {
    "uniswap": {
      "command": "python",
      "args": ["/Users/YOU/uniswap-server/server.py"],
      "env": {
        "RPC_URL": "https://eth.llamarpc.com"
      }
    }
  }
}
```

### 3. Ask Claude anything

- *"What's the best route to swap 1 ETH for USDC?"* (calls `get_amounts_out`)
- *"What is the WETH address this router uses?"* (calls `weth`)

Generated tool names are the snake_case version of the ABI function names. Run `python server.py` once to check the server starts; Claude Desktop launches it for you from the config above.

---

## Example

An illustrative conversation. Figures are examples, not live quotes.

```
┌────────────────────────────────────────────────────────────────────────────┐
│  YOU                                                                       │
├────────────────────────────────────────────────────────────────────────────┤
│  "What's the best route to swap 1 ETH for USDC on Uniswap?"                │
└────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌────────────────────────────────────────────────────────────────────────────┐
│  CLAUDE                                                                    │
├────────────────────────────────────────────────────────────────────────────┤
│  I'll check the Uniswap router for the best path...                        │
│                                                                            │
│  Called: get_amounts_out(1 ETH, [WETH, USDC])                              │
│                                                                            │
│  Best route: ETH -> WETH -> USDC                                           │
│  You would receive: 3,847.23 USDC                                          │
│  Price impact: 0.02%                                                       │
└────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌────────────────────────────────────────────────────────────────────────────┐
│  YOU                                                                       │
├────────────────────────────────────────────────────────────────────────────┤
│  "Do it. Swap 1 ETH for USDC."                                             │
└────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌────────────────────────────────────────────────────────────────────────────┐
│  CLAUDE                                                                    │
├────────────────────────────────────────────────────────────────────────────┤
│  Simulating transaction first...                                           │
│                                                                            │
│  Simulation successful                                                     │
│  Gas estimate: 152,847 (~$3.42)                                            │
│  Expected output: 3,847.23 USDC                                            │
│                                                                            │
│  Ready to execute. Confirm? [Yes/No]                                       │
└────────────────────────────────────────────────────────────────────────────┘
```

---

## The UCAI Standard

**UCAI** (Universal Contract AI Interface) is a standard for how AI agents interact with smart contracts.

```
╔═══════════════════════════════════════════════════════════════════════════════╗
║                                                                               ║
║   ┌─────────┐      ┌──────────────┐      ┌──────────────┐      ┌──────────┐   ║
║   │         │      │              │      │              │      │          │   ║
║   │  Claude │─────>│  abi-to-mcp  │─────>│  MCP Server  │─────>│  Chain   │   ║
║   │         │      │   generate   │      │ (your tools) │      │          │   ║
║   └─────────┘      └──────────────┘      └──────────────┘      └──────────┘   ║
║        │                                        │                     │       ║
║        │              "swap 1 ETH"              │    call swap()      │       ║
║        └────────────────────────────────────────┴─────────────────────┘       ║
║                                                                               ║
╚═══════════════════════════════════════════════════════════════════════════════╝
```

**UCAI defines**
- 📋 **Tool schemas**: How contract functions become AI-callable tools
- 🔄 **Type mappings**: Solidity → JSON Schema → Python
- 🔒 **Safety patterns**: Simulation-first for all state changes
- 📡 **Event queries**: Historical data access patterns

**Why UCAI**
- 🔁 **Repeatable**: Same pattern works for ERC20, ERC721, DeFi and DAO contracts: any EVM contract with an ABI
- 🔒 **Safe by default**: All write operations simulate first
- 🌐 **Universal**: Works on EVM chains, with any MCP-capable AI agent
- 🤖 **AI-native**: Designed specifically for LLM tool-calling

Every contract becomes AI-accessible through the same interface. No custom code per contract.

*This package (`abi-to-mcp`) is the reference implementation of UCAI for MCP.*

---

## Why UCAI?

**The Problem:** You want AI to interact with smart contracts. But:
- Writing MCP server boilerplate is tedious
- Mapping Solidity types to JSON Schema is error-prone  
- Every contract needs the same patterns repeated
- Safety (simulation, gas limits) is easy to forget

**The Solution:** One command generates a production-ready MCP server from any ABI.

| Manual Approach | With abi-to-mcp |
|-----------------|-----------------|
| Read contract ABI | `abi-to-mcp generate 0x...` |
| Write one tool function per ABI function | ✅ Auto-generated |
| Map types (address → string, uint256 → string) | ✅ Handled |
| Add transaction simulation | ✅ Built-in |
| Handle events as resources | ✅ Included |

---

## Use Cases

- **AI Agent Builders**: Give your agent DeFi superpowers (swap, lend, vote)
- **Wallet Developers**: Let Claude explain and execute transactions
- **DAO Tooling**: AI-powered proposal creation, voting, treasury management
- **DeFi Dashboards**: Natural language queries for on-chain data
- **Vibecoders**: Ship faster with AI-generated blockchain tools

---

## Real Examples

### 🦄 Uniswap: Swap tokens with natural language

```bash
abi-to-mcp generate 0x7a250d5630B4cF539739dF2C5dAcb4c659F2488D -o ~/uniswap-server
```

Now ask Claude:
> *"What's the current rate for swapping 10 ETH to USDC?"*

Claude calls `getAmountsOut()` and responds:
> *"10 ETH → 38,472.31 USDC via the WETH/USDC pool. Want me to simulate the swap?"*

---

### 🏦 Aave: Check your health factor

```bash
abi-to-mcp generate 0x87870Bca3F3fD6335C3F4ce8392D69350B4fA4E2 -o ~/aave-server
```

> *"What's my health factor on Aave? Am I at risk of liquidation?"*

Claude reads your position and warns you before it's too late.

---

### 🎨 Any NFT: Explore collections

```bash
abi-to-mcp generate 0xBC4CA0EdA7647A8aB7C2061c2E118A18a936f13D -o ~/bayc-server
```

> *"Who owns BAYC #8817? How many apes does that wallet have?"*

Claude calls `ownerOf()` and `balanceOf()` to answer.

---

### 🔮 Your own contract

```bash
abi-to-mcp generate ./my-contract-abi.json --address 0x... -o ~/my-server
```

Any verified contract. Any local ABI. One command.

---

## 🛡️ Security Scanner

Before you connect Claude to a contract, know what you're dealing with. The security scanner in the web builder runs **29 risk checks** (17 source-code patterns, 3 structural checks such as "not verified" and "no source", and 9 ABI function-name checks):

```
+------------------------------------------------------------------------------+
|  SECURITY REPORT                                            Score: 42/100    |
+------------------------------------------------------------------------------+
|                                                                              |
|  CRITICAL                                                                    |
|  |-- Self-Destruct Function -- Contract can be destroyed                     |
|  +-- tx.origin Authentication -- Vulnerable to phishing                      |
|                                                                              |
|  HIGH                                                                        |
|  |-- Hidden Mint -- Owner can create unlimited tokens                        |
|  |-- Pausable -- Owner can freeze all transfers                              |
|  +-- Blacklist -- Owner can block specific addresses                         |
|                                                                              |
|  POSITIVES                                                                   |
|  |-- Contract verified on Etherscan                                          |
|  |-- Uses OpenZeppelin (audited library)                                     |
|  +-- Has reentrancy protection                                               |
|                                                                              |
|  [Proceed Anyway]                                     [Cancel -- Too Risky]  |
|                                                                              |
+------------------------------------------------------------------------------+
```

**Risk Detection Categories:**

| Severity | Examples |
|----------|----------|
| 🚨 Critical | `selfdestruct`, arbitrary `delegatecall`, `tx.origin` auth |
| ⚠️ High | Hidden mint, pause, blacklist, adjustable fees, tx limits |
| ⚡ Medium | Transfer restrictions, external calls, proxy patterns |
| ℹ️ Low | Timestamp dependence, unchecked math |

**Positive Indicators:**
- ✅ Contract verified on block explorer
- ✅ Uses OpenZeppelin
- ✅ Reentrancy guards
- ✅ Ownership renounced
- ✅ NatSpec documentation

**Try it:** [mcp.ucai.tech](https://mcp.ucai.tech): enter any contract address and click "🛡️ Scan". The scanner is part of the web builder, not the CLI.

---

## 📖 Contract Whisperer

Don't understand what a contract does? The Contract Whisperer explains it in plain English:

```
+------------------------------------------------------------------------------+
|  WHAT THIS CONTRACT DOES                                                     |
+------------------------------------------------------------------------------+
|                                                                              |
|  Summary: Uniswap V2 Router -- Decentralized token exchange                  |
|                                                                              |
|  Main Functions:                                                             |
|  |-- [R] getAmountsOut -- Calculate expected output for a swap               |
|  |-- [W] swapExactTokensForTokens -- Exchange tokens at market rate          |
|  |-- [W] addLiquidity -- Provide liquidity to earn fees                      |
|  +-- [R] getReserves -- Check pool balances                                  |
|                                                                              |
|  Permissions:                                                                |
|  |-- Anyone -- Can swap, add/remove liquidity                                |
|  +-- Factory -- Can create new pairs                                         |
|                                                                              |
|  Risk Summary:                                                               |
|  "Standard DEX router. No owner privileges. Interacts with external pools    |
|   which may have their own risks."                                           |
|                                                                              |
+------------------------------------------------------------------------------+
```

**Explains:**
- What the contract does (in one sentence)
- Main functions and their purpose
- Who can do what (permissions/roles)
- Tokenomics (mintable, burnable, fees)
- Risk summary

---

## ⚡ Pro Templates

Pre-built multi-contract bundles for advanced use cases:

| Template | Contracts | Description |
|----------|-----------|-------------|
| **Flash Loan Playground** | Aave V3 Pool, Uniswap Router | Explore flash loans for arbitrage |
| **Multi-DEX Arbitrage** | Uniswap, Sushiswap, Curve | Compare prices across exchanges |
| **Yield Aggregator Intel** | Yearn, Convex, Aura | Track yield farming opportunities |
| **Liquidation Bot Intel** | Aave, Compound | Monitor positions for liquidation |
| **Base DeFi Starter** | Aerodrome, BaseSwap | L2-native DeFi on Base |
| **Arbitrum Perps Suite** | GMX, Camelot | Perpetual futures on Arbitrum |

Each bundle downloads as a ZIP with:
- Multiple `server.py` files (one per contract)
- Pre-configured `claude_config.json`
- Sample prompts to get started

**Try it:** [mcp.ucai.tech](https://mcp.ucai.tech) → "⚡ Pro Templates" tab

---

## What Gets Generated?

When you point abi-to-mcp at a contract, it introspects every function and event, then generates tools Claude can call:

| Contract has... | You get... | Claude can... |
|-----------------|------------|---------------|
| `balanceOf(address)` | Read tool | *"Check vitalik.eth's USDC balance"* |
| `swap(path, amount)` | Write tool (simulated) | *"Swap 1 ETH for DAI"*, simulates first, shows you gas |
| `Transfer` event | Query tool | *"Show me the last 10 transfers over $1M"* |
| Complex structs | Typed schemas | Handles tuples, arrays, nested data |

One tool per ABI function plus a few helpers, fully typed, with simulation on by default for writes. The Uniswap V2 router (24 functions) yields 28 tools; the ETH2 deposit contract yields 9.

## CLI Reference

### `abi-to-mcp generate`

Generate an MCP server from an ABI.

```bash
abi-to-mcp generate <source> [options]
```

**Arguments:**
- `source`: ABI file path or contract address

**Options:**
- `-o, --output PATH`: Output directory (default: `./mcp-server`)
- `-n, --network TEXT`: Network for address lookups (default: `mainnet`)
- `-a, --address TEXT`: Contract address (if not in source)
- `--name TEXT`: Server name (auto-detected if not provided)
- `--read-only`: Only generate read operations
- `--no-events`: Exclude events as resources
- `--no-simulate`: Disable simulation by default for writes
- `-f, --force`: Overwrite the output directory if it exists

### `abi-to-mcp inspect`

Preview what would be generated without creating files.

```bash
abi-to-mcp inspect ./token-abi.json
```

### `abi-to-mcp validate`

Validate an ABI without generating.

```bash
abi-to-mcp validate ./token-abi.json
```

### `abi-to-mcp serve` and `abi-to-mcp networks`

`abi-to-mcp serve [DIR] [-t stdio|http] [-p PORT]` runs a generated server (default directory `.`). `abi-to-mcp networks` lists the built-in network presets.

## Generated Server Structure

```
my-mcp-server/
├── server.py           # Main MCP server
├── config.py           # Configuration
├── requirements.txt    # Dependencies
├── README.md           # Documentation
├── pyproject.toml      # Package config
└── .env.example        # Environment template
```

## Type Mapping

| Solidity Type | JSON Schema | Python Type |
|---------------|-------------|-------------|
| `address` | `string` with pattern | `str` |
| `uint256` | `string` (for precision) | `str` |
| `uint8-uint32` | `integer` with bounds | `int` |
| `bool` | `boolean` | `bool` |
| `string` | `string` | `str` |
| `bytes` | `string` with pattern | `str` |
| `bytes32` | `string` with pattern | `str` |
| `tuple` | `object` | `Dict` |
| `T[]` | `array` | `List` |
| `T[N]` | `array` with bounds | `List` |

## Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `RPC_URL` | Web3 RPC endpoint for the generated server (defaults to the network's public RPC) | No |
| `CONTRACT_ADDRESS` | Override contract address | No |
| `PRIVATE_KEY` | For write operations | For writes |
| `ETHERSCAN_API_KEY` | Etherscan API V2 key, one key for every chain (free). Used when generating from an address | No (Sourcify is the keyless fallback) |

## Supported Networks

| Network | ID | Chain ID |
|---------|------|----------|
| `mainnet` | Ethereum | 1 |
| `sepolia` | Sepolia Testnet | 11155111 |
| `polygon` | Polygon | 137 |
| `arbitrum` | Arbitrum One | 42161 |
| `optimism` | Optimism | 10 |
| `base` | Base | 8453 |
| `bsc` | BNB Chain | 56 |
| `avalanche` | Avalanche C-Chain | 43114 |
| `fantom` | Fantom Opera | 250 |
| `goerli` | Goerli Testnet (deprecated) | 5 |

Etherscan API V2 does not cover every preset (it does not list `goerli` or `fantom`); for those the ABI comes from Sourcify.

---

## Security

1. **Private keys**: Read from the `PRIVATE_KEY` environment variable (or a local `.env` file), never accepted as a CLI argument and never written into generated files
2. **Simulation by default**: Write operations simulate first; set `simulate=False` to execute
3. **Read-only mode**: Use `--read-only` to completely disable writes
4. **Gas protection**: Configurable maximum gas price limits

---

## Development

```bash
git clone https://github.com/nirholas/UCAI.git
cd UCAI

make setup    # Install dependencies
make test     # Run the test suite
make lint     # Check code quality
make docs     # Build documentation
```

---

## Real-World Applications

### 1. DeFi Portfolio Agent
```
"Show me my positions across Uniswap, Aave, and Compound"
"Swap 1 ETH for USDC if the price is above $3,500"
```
Generate servers for each protocol, Claude handles the rest.

### 2. DAO Governance Assistant
```
"What proposals are active on Nouns DAO?"
"Draft a proposal to fund the marketing budget"
"Cast my vote on proposal #47"
```

### 3. NFT Collection Manager
```
"List all my NFTs on Opensea"
"Transfer Bored Ape #1234 to vitalik.eth"
"What's the floor price history for CryptoPunks?"
```

### 4. Wallet Assistant
```
"What tokens do I hold?"
"Send 100 USDC to alice.eth"
"What did I spend on gas this month?"
```

---

## FAQ

**What is UCAI?**
A Python CLI (`abi-to-mcp`) that reads a contract ABI, from a local file or fetched by contract address, and writes a standalone Python MCP server project: one tool per ABI function, events as resources, write calls simulated by default. UCAI stands for Universal Contract AI Interface.

**How do I install it?**
`pip install abi-to-mcp` (Python 3.10 or newer). The package is on PyPI (version 0.1.0 at the time of writing). It is not published on npm.

**Is it free? Does it need an API key?**
The tool has no price and no account. Fetching an ABI by address uses Etherscan API V2 when `ETHERSCAN_API_KEY` is set (a free Etherscan key works for every supported chain) and otherwise falls back to Sourcify, which needs no key. A local ABI file needs neither. See [LICENSE](LICENSE): the code is all rights reserved, not open source.

**Which chains are supported?**
EVM chains. The CLI has presets for ten networks (`abi-to-mcp networks`): Ethereum, Sepolia, Goerli, Polygon, Arbitrum, Optimism, Base, BNB Chain, Avalanche and Fantom. It does not support Solana.

**How do I use the generated server in Claude Desktop or Claude Code?**
Run `pip install -r requirements.txt` in the generated folder, then add `python /path/to/server.py` (with `RPC_URL` in `env`) to `claude_desktop_config.json` as shown in the Quick Start, or run `claude mcp add my-contract -- python /path/to/server.py`.

**Can the AI move my funds?**
Only if you give the server a `PRIVATE_KEY`. Without one, write tools cannot sign. With one, write tools simulate first unless you generate with `--no-simulate`, and `--read-only` leaves the write tools out entirely. Use a dedicated low-balance wallet.

**How is this different from writing an MCP server by hand?**
UCAI does the repeated work: Solidity-to-JSON-Schema type mapping, tool and resource definitions, simulation wrapper, gas limits and config. You still choose which contracts to expose and whether to allow writes.

**Does it support proxy contracts?**
Yes for Etherscan lookups: it checks the EIP-1967 slot, `implementation()` and EIP-1167 minimal proxies and uses the implementation ABI.

**What is the web builder?**
[mcp.ucai.tech](https://mcp.ucai.tech) is a Next.js app in `web-v2/` that does the same job in the browser, plus a security scanner and plain-English contract explainer. It is separate from the CLI.

---

## Roadmap

We welcome contributions! See [CONTRIBUTING.md](CONTRIBUTING.md).

### 🔴 High Priority
- **Integration tests for generated servers**: Validate MCP servers import correctly

### 🟡 Good First Issues
- **More EVM chains**: zkSync, Cronos, etc.
- **More ABI sources**: Blockscout, 4byte.directory
- **Example contracts**: Uniswap, Aave, Compound, OpenSea

### 🚀 Future
- **UCAI for Solana**: Generate from Anchor IDL
- **UCAI for REST APIs**: Generate from OpenAPI specs
- **TypeScript output**: Generate servers in JS/TS
- **Batch generation**: Multiple contracts at once
- **Event subscriptions**: Real-time WebSocket streaming

---

## License

All rights reserved. See [LICENSE](LICENSE).

## Acknowledgments

Built with:
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk), Official Model Context Protocol implementation
- [web3.py](https://github.com/ethereum/web3.py), Ethereum interaction
- [Typer](https://typer.tiangolo.com/), CLI framework

---

<p align="center">
  <strong>UCAI, The Universal Contract AI Interface</strong><br>
  <em>Let AI talk to any contract, on any chain.</em><br><br>
  <a href="https://github.com/nirholas/UCAI">⭐ Star on GitHub</a> •
  <a href="https://pypi.org/project/abi-to-mcp/">📦 Install from PyPI</a> •
  <a href="https://modelcontextprotocol.io">🔌 Learn about MCP</a>
</p>

---

## Hosted lookup endpoint (not the generator)

The [modelcontextprotocol.name](https://modelcontextprotocol.name) gateway hosts a small HTTP MCP endpoint listed under the UCAI name. It does **not** generate or serve contract-specific servers. It exposes five CoinGecko-backed lookup tools (`lookup_contract`, `get_token_by_contract`, `get_price`, `search_coins`, `get_coin_detail`) over [MCP Streamable HTTP](https://modelcontextprotocol.io/specification/2025-03-26/basic/transports#streamable-http):

```json
{
  "mcpServers": {
    "ucai": {
      "type": "http",
      "url": "https://modelcontextprotocol.name/mcp/ucai"
    }
  }
}
```

```bash
curl -X POST https://modelcontextprotocol.name/mcp/ucai \
  -H "Content-Type: application/json" -H "Accept: application/json, text/event-stream" \
  -d '{"jsonrpc":"2.0","id":1,"method":"tools/list"}'
```

To get tools for a specific contract, generate a server with `abi-to-mcp generate` or the [web builder](https://mcp.ucai.tech). The endpoint is also listed in the [SperaxOS MCP marketplace](https://chat.sperax.io/community/mcp).

## Documentation

Documentation site: **https://ucai.tech**

- [Getting started](docs/getting-started.md) covers install and first run.
- [Examples](docs/examples.md) has copy-paste snippets.
- [Deploying to Cloudflare Pages](docs/deploy-cloudflare.md) covers how https://ucai.tech (docs) and https://mcp.ucai.tech (web builder, Cloud Run) are hosted.

## Star History

[![Star History Chart](https://api.star-history.com/svg?repos=nirholas/UCAI&type=Date)](https://www.star-history.com/#nirholas/UCAI&Date)

<!-- nirholas:watermark -->

---

<p align="center">
  Built by <a href="https://github.com/nirholas"><b>nirholas</b></a> · <a href="https://x.com/nichxbt">@nichxbt</a> · <a href="https://github.com/nirholas">github.com/nirholas</a>
</p>

<!-- /nirholas:watermark -->
