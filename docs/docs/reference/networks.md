---
title: Supported Networks
description: The ten EVM network presets built into abi-to-mcp, with chain IDs, default RPC endpoints and explorer coverage
---

# Supported Networks

abi-to-mcp has presets for ten EVM networks. Run `abi-to-mcp networks` to list them. Pass one with `-n/--network` (default `mainnet`).

| Network | Chain ID | CLI flag | Currency | Default RPC | Explorer | Etherscan API V2 |
|---------|----------|----------|----------|-------------|----------|------------------|
| Ethereum Mainnet | 1 | `mainnet` | ETH | `https://eth.llamarpc.com` | https://etherscan.io | Yes |
| Sepolia Testnet | 11155111 | `sepolia` | ETH | `https://rpc.sepolia.org` | https://sepolia.etherscan.io | Yes |
| Goerli Testnet | 5 | `goerli` | ETH | `https://rpc.ankr.com/eth_goerli` | https://goerli.etherscan.io | No (Sourcify only) |
| Polygon Mainnet | 137 | `polygon` | MATIC | `https://polygon-rpc.com` | https://polygonscan.com | Yes |
| Arbitrum One | 42161 | `arbitrum` | ETH | `https://arb1.arbitrum.io/rpc` | https://arbiscan.io | Yes |
| Optimism Mainnet | 10 | `optimism` | ETH | `https://mainnet.optimism.io` | https://optimistic.etherscan.io | Yes |
| Base Mainnet | 8453 | `base` | ETH | `https://mainnet.base.org` | https://basescan.org | Yes |
| BNB Smart Chain | 56 | `bsc` | BNB | `https://bsc-dataseed.binance.org` | https://bscscan.com | Yes |
| Avalanche C-Chain | 43114 | `avalanche` | AVAX | `https://api.avax.network/ext/bc/C/rpc` | https://snowtrace.io | Yes |
| Fantom Opera | 250 | `fantom` | FTM | `https://rpc.ftm.tools` | https://ftmscan.com | No (Sourcify only) |

Goerli is deprecated. Etherscan API V2 does not list Goerli or Fantom, so for those the ABI comes from [Sourcify](https://sourcify.dev) instead. Other chains: see the [Custom Network Guide](../guides/custom-network.md).

!!! warning "Rate limits"
    The default public RPC endpoints are rate limited. For anything beyond trying it out, set `RPC_URL` to a dedicated provider such as Alchemy, Infura or QuickNode.

## How the ABI is fetched

When you generate from an address, abi-to-mcp asks Etherscan API V2 first, then Sourcify:

- **Etherscan API V2** (`https://api.etherscan.io/v2/api?chainid=...`) needs a free API key. One `ETHERSCAN_API_KEY` works for every chain V2 lists. The legacy per-chain names `POLYGONSCAN_API_KEY`, `ARBISCAN_API_KEY`, `OPTIMISM_API_KEY`, `BASESCAN_API_KEY` and `BSCSCAN_API_KEY` are still read.
- **Sourcify** needs no key. It is used automatically when there is no Etherscan key or Etherscan does not have the contract verified.

A local ABI file needs neither: `abi-to-mcp generate ./abi.json -a 0x... -n polygon`.

## Usage examples

```bash
abi-to-mcp generate 0x... -n mainnet     # Ethereum (default)
abi-to-mcp generate 0x... -n polygon
abi-to-mcp generate 0x... -n arbitrum
abi-to-mcp generate 0x... -n base
```

### Custom RPC URL

The generated server reads `RPC_URL` from the environment or a local `.env` file, so any provider works:

```bash
RPC_URL=https://eth-mainnet.g.alchemy.com/v2/YOUR-KEY
RPC_URL=https://mainnet.infura.io/v3/YOUR-KEY
```
