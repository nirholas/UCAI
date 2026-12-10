---
title: Custom Network Guide
description: Use abi-to-mcp with a chain that is not one of the ten presets, a private chain or a local development node
---

# Custom Network Guide

abi-to-mcp has [ten network presets](../reference/networks.md). For any other EVM chain, a private chain or a local node, you supply the ABI as a file and point the generated server at your own RPC endpoint. There is no network configuration file: the CLI only knows the presets.

## Step 1: Get the ABI as a file

From your build tool's output (Hardhat artifacts, Foundry `out/`, Truffle `build/`) or a block explorer, save the ABI array as JSON. If you use a build artifact that wraps the ABI in an object, extract the `abi` field.

```bash
# Foundry
jq '.abi' out/MyToken.sol/MyToken.json > abi.json
# Hardhat
jq '.abi' artifacts/contracts/MyToken.sol/MyToken.json > abi.json
```

## Step 2: Generate the server

```bash
abi-to-mcp validate ./abi.json
abi-to-mcp generate ./abi.json -a 0xYourContractAddress -o ./my-server
```

`-a/--address` is required when the source is a file. `-n/--network` only sets the defaults written into `config.py` (the chain name and the default RPC). It does not restrict which chain the server can talk to.

## Step 3: Point it at your chain

Set `RPC_URL` in the generated folder's `.env` (copy `.env.example`):

```bash
RPC_URL=http://127.0.0.1:8545   # Anvil, Hardhat node, Ganache
RPC_URL=https://rpc.your-chain.example
```

Then run it:

```bash
pip install -r requirements.txt
python server.py
```

Write tools need `PRIVATE_KEY` in the environment. Use a throwaway key on development chains and keep the default simulation on for anything else.

## Local development chains

| Node | Start command | Typical `RPC_URL` |
|------|---------------|-------------------|
| Anvil (Foundry) | `anvil` | `http://127.0.0.1:8545` |
| Hardhat | `npx hardhat node` | `http://127.0.0.1:8545` |
| Ganache | `ganache` | `http://127.0.0.1:8545` |

## Several chains at once

Generate one server per chain, each in its own folder with its own `.env`, and register each under a different name in Claude Desktop:

```json
{
  "mcpServers": {
    "usdc-mainnet": {
      "command": "python",
      "args": ["/path/to/usdc-mainnet/server.py"]
    },
    "usdc-polygon": {
      "command": "python",
      "args": ["/path/to/usdc-polygon/server.py"],
      "env": { "RPC_URL": "https://polygon-rpc.com" }
    }
  }
}
```

## Troubleshooting

- **Could not connect to RPC:** check `RPC_URL` and that the node is reachable from the machine running the server.
- **Wrong chain:** the contract address must exist on the chain behind `RPC_URL`. A call to an address with no code returns empty data.
- **Gas estimation failed:** the call would revert. Read the revert reason from the simulation output.

## Next steps

- [Claude Desktop](claude-desktop.md): register the server
- [Supported networks](../reference/networks.md): the ten presets
