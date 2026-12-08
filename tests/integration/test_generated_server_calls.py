"""Import a generated server and check that its tools turn MCP arguments into valid calls.

MCP clients send uint256 values as strings (the schema says so, to keep big numbers exact),
addresses in whatever case the model wrote them, and bools or bytes as text. web3 needs an
int, a checksum address, a bool and bytes, so the generated server has to convert each
argument from its ABI type before the call. Everything here runs offline: web3 encodes the
calldata without a node.
"""

import asyncio
import importlib.util
import json
import sys
from pathlib import Path

import pytest

from abi_to_mcp.core.config import GeneratorConfig
from abi_to_mcp.generator.server_generator import ServerGenerator
from abi_to_mcp.mapper.event_mapper import EventMapper
from abi_to_mcp.mapper.function_mapper import FunctionMapper
from abi_to_mcp.mapper.type_mapper import TypeMapper
from abi_to_mcp.parser.abi_parser import ABIParser

pytest.importorskip("mcp.server.fastmcp", reason="needs the mcp 1.x dev dependency")

FIXTURES = Path(__file__).parent.parent / "fixtures" / "abis"
CONTRACT = "0x0000000000000000000000000000000000000001"
ALICE = "0x5aaeb6053f3e94c9b9a09f33669435e7ef1beaed"
BOB = "0xfb6916095ca1df60bb79ce92ce3ea74c37c5d359"

ORDER_ABI = [
    {
        "type": "function",
        "name": "settle",
        "stateMutability": "nonpayable",
        "inputs": [
            {
                "name": "orders",
                "type": "tuple[]",
                "components": [
                    {"name": "maker", "type": "address"},
                    {"name": "amount", "type": "uint256"},
                    {"name": "salt", "type": "bytes32"},
                ],
            },
            {"name": "ids", "type": "uint256[]"},
            {"name": "deadline", "type": "uint64"},
        ],
        "outputs": [],
    }
]


def _load_server(abi, tmp_path, monkeypatch):
    parsed = ABIParser().parse(abi)
    type_mapper = TypeMapper()
    tools = FunctionMapper(type_mapper).map_functions(parsed.functions)
    resources = [EventMapper(type_mapper).map_event(e) for e in parsed.events]
    generator = ServerGenerator(GeneratorConfig(output_dir=tmp_path))
    server = generator.generate(
        parsed=parsed, tools=tools, resources=resources, contract_address=CONTRACT, network="mainnet"
    )
    generator.write_to_disk(server, tmp_path)

    monkeypatch.syspath_prepend(str(tmp_path))
    monkeypatch.delitem(sys.modules, "config", raising=False)
    spec = importlib.util.spec_from_file_location(f"generated_{tmp_path.name}", tmp_path / "server.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def nft_server(tmp_path, monkeypatch):
    return _load_server(json.loads((FIXTURES / "erc721.json").read_text()), tmp_path, monkeypatch)


@pytest.mark.integration
class TestGeneratedServerCalls:
    def test_every_function_is_a_registered_tool(self, nft_server):
        names = {t.name for t in asyncio.run(nft_server.mcp.list_tools())}
        assert {"owner_of", "safe_transfer_from", "safe_transfer_from_with_data"} <= names

    def test_string_integers_become_ints(self, nft_server):
        assert nft_server._args("ownerOf(uint256)", "1") == [1]
        assert nft_server._args("ownerOf(uint256)", "0x10") == [16]
        assert nft_server._args("ownerOf(uint256)", 7) == [7]

    def test_addresses_are_checksummed_and_bools_parsed(self, nft_server):
        operator, approved = nft_server._args("setApprovalForAll(address,bool)", ALICE, "false")
        assert operator == "0x5aAeb6053F3E94C9b9A09f33669435E7Ef1BeAed"
        assert approved is False
        assert nft_server._args("setApprovalForAll(address,bool)", BOB, "true")[1] is True

    def test_hex_bytes_become_bytes(self, nft_server):
        assert nft_server._args("supportsInterface(bytes4)", "0x80ac58cd") == [bytes.fromhex("80ac58cd")]

    def test_bad_input_names_the_parameter(self, nft_server):
        with pytest.raises(ValueError, match="token_id|tokenId"):
            nft_server._args("ownerOf(uint256)", "one")

    def test_coerced_arguments_encode_the_exact_overload(self, nft_server):
        signature = "safeTransferFrom(address,address,uint256,bytes)"
        args = nft_server._args(signature, ALICE, BOB, "7", "0xdead")
        calldata = nft_server.contract.get_function_by_signature(signature)(*args)._encode_transaction_data()
        assert calldata.startswith("0xb88d4fde")

    def test_tuples_and_arrays_convert_recursively(self, tmp_path, monkeypatch):
        server = _load_server(ORDER_ABI, tmp_path, monkeypatch)
        signature = "settle((address,uint256,bytes32)[],uint256[],uint64)"
        orders = json.dumps([{"maker": ALICE, "amount": "1000000", "salt": "0x" + "ab" * 32}])
        args = server._args(signature, orders, ["1", "2"], "1700000000")
        assert args == [
            [("0x5aAeb6053F3E94C9b9A09f33669435E7Ef1BeAed", 1000000, bytes.fromhex("ab" * 32))],
            [1, 2],
            1700000000,
        ]
        calldata = server.contract.get_function_by_signature(signature)(*args)._encode_transaction_data()
        assert len(calldata) > 10

    def test_gas_estimate_does_not_send_the_zero_gas_placeholder(self, nft_server, monkeypatch):
        """Write tools build the tx with "gas": 0 and a gas price, then estimate it.

        A node answers "gas required exceeds allowance (0)" when the estimate request
        carries that zero, or a price the sender cannot cover (any unfunded key used to
        simulate), so write tools silently reported the 200000 fallback.
        """
        seen = []

        def estimate_gas(tx):
            seen.append(dict(tx))
            return 46663

        monkeypatch.setattr(nft_server.w3.eth, "estimate_gas", estimate_gas)
        tx = {"from": ALICE, "to": CONTRACT, "data": "0x", "gas": 0, "gasPrice": 10**9}
        assert nft_server._estimate_gas(tx) == int(46663 * 1.2)
        assert seen[0] == {"from": ALICE, "to": CONTRACT, "data": "0x"}
        assert tx["gas"] == 0
