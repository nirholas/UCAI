"""Unit tests for ServerGenerator."""

import json
import re
import tempfile
from pathlib import Path

import pytest
from packaging.requirements import Requirement

from abi_to_mcp.core.config import GeneratorConfig
from abi_to_mcp.core.models import (
    ABIEvent,
    ABIFunction,
    ABIParameter,
    MappedResource,
    MappedTool,
    ParsedABI,
    ResourceField,
    StateMutability,
    ToolParameter,
)
from abi_to_mcp.generator.server_generator import ServerGenerator

SYNTHETIC_ADDRESS = "0x0000000000000000000000000000000000000001"


@pytest.fixture
def generator_config():
    """Create a test generator configuration."""
    return GeneratorConfig(
        output_dir=Path(tempfile.mkdtemp()),
        simulation_default=True,
        read_only=False,
        include_events=True,
        include_utilities=True,
    )


@pytest.fixture
def server_generator(generator_config):
    """Create a ServerGenerator instance."""
    return ServerGenerator(generator_config)


@pytest.fixture
def sample_parsed_abi():
    """Create a sample ParsedABI for testing."""
    return ParsedABI(
        functions=[
            ABIFunction(
                name="name",
                inputs=[],
                outputs=[ABIParameter(name="", type="string")],
                state_mutability=StateMutability.VIEW,
            ),
            ABIFunction(
                name="symbol",
                inputs=[],
                outputs=[ABIParameter(name="", type="string")],
                state_mutability=StateMutability.VIEW,
            ),
            ABIFunction(
                name="balanceOf",
                inputs=[ABIParameter(name="account", type="address")],
                outputs=[ABIParameter(name="", type="uint256")],
                state_mutability=StateMutability.VIEW,
            ),
            ABIFunction(
                name="transfer",
                inputs=[
                    ABIParameter(name="to", type="address"),
                    ABIParameter(name="amount", type="uint256"),
                ],
                outputs=[ABIParameter(name="", type="bool")],
                state_mutability=StateMutability.NONPAYABLE,
            ),
        ],
        events=[
            ABIEvent(
                name="Transfer",
                inputs=[
                    ABIParameter(name="from", type="address", indexed=True),
                    ABIParameter(name="to", type="address", indexed=True),
                    ABIParameter(name="value", type="uint256", indexed=False),
                ],
            ),
        ],
        errors=[],
        raw_abi=[
            {"type": "function", "name": "name", "inputs": [], "outputs": [{"type": "string"}], "stateMutability": "view"},
            {"type": "function", "name": "symbol", "inputs": [], "outputs": [{"type": "string"}], "stateMutability": "view"},
            {"type": "function", "name": "balanceOf", "inputs": [{"name": "account", "type": "address"}], "outputs": [{"type": "uint256"}], "stateMutability": "view"},
            {"type": "function", "name": "transfer", "inputs": [{"name": "to", "type": "address"}, {"name": "amount", "type": "uint256"}], "outputs": [{"type": "bool"}], "stateMutability": "nonpayable"},
            {"type": "event", "name": "Transfer", "inputs": [{"name": "from", "type": "address", "indexed": True}, {"name": "to", "type": "address", "indexed": True}, {"name": "value", "type": "uint256"}]},
        ],
        detected_standard="ERC20",
    )


@pytest.fixture
def sample_tools():
    """Create sample mapped tools."""
    return [
        MappedTool(
            name="name",
            original_name="name",
            description="Get the token name.",
            tool_type="read",
            parameters=[],
            return_schema={"type": "string", "python_type": "str"},
            return_description="Token name",
            python_signature="def name() -> str:",
        ),
        MappedTool(
            name="balance_of",
            original_name="balanceOf",
            description="Get token balance for an address.",
            tool_type="read",
            parameters=[
                ToolParameter(
                    name="account",
                    original_name="account",
                    solidity_type="address",
                    json_schema={"type": "string", "pattern": "^0x[a-fA-F0-9]{40}$"},
                    python_type="str",
                    description="Account address",
                ),
            ],
            return_schema={"type": "string", "python_type": "str"},
            return_description="Token balance",
            python_signature="def balance_of(account: str) -> str:",
        ),
        MappedTool(
            name="transfer",
            original_name="transfer",
            description="Transfer tokens to another address.",
            tool_type="write",
            parameters=[
                ToolParameter(
                    name="to",
                    original_name="to",
                    solidity_type="address",
                    json_schema={"type": "string"},
                    python_type="str",
                    description="Recipient",
                ),
                ToolParameter(
                    name="amount",
                    original_name="amount",
                    solidity_type="uint256",
                    json_schema={"type": "string"},
                    python_type="str",
                    description="Amount",
                ),
            ],
            return_schema={"type": "object"},
            return_description="Transaction result",
            python_signature="def transfer(to: str, amount: str) -> Dict:",
        ),
    ]


@pytest.fixture
def sample_resources():
    """Create sample mapped resources."""
    return [
        MappedResource(
            name="transfer",
            original_name="Transfer",
            description="Query Transfer events from the contract.",
            uri_template="events://transfer",
            fields=[
                ResourceField(
                    name="from_address",
                    original_name="from",
                    solidity_type="address",
                    json_schema={"type": "string"},
                    description="Sender address",
                    indexed=True,
                ),
                ResourceField(
                    name="to",
                    original_name="to",
                    solidity_type="address",
                    json_schema={"type": "string"},
                    description="Recipient address",
                    indexed=True,
                ),
                ResourceField(
                    name="value",
                    original_name="value",
                    solidity_type="uint256",
                    json_schema={"type": "string"},
                    description="Transfer amount",
                    indexed=False,
                ),
            ],
            function_name="get_transfer_events",
        ),
    ]


class TestServerGenerator:
    """Tests for ServerGenerator class."""

    def test_generate_complete_server(
        self,
        server_generator,
        sample_parsed_abi,
        sample_tools,
        sample_resources,
    ):
        """Generate a complete MCP server package."""
        result = server_generator.generate(
            parsed=sample_parsed_abi,
            tools=sample_tools,
            resources=sample_resources,
            contract_address="0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",
            network="mainnet",
            contract_name="USDC Token",
        )
        
        # Verify file count
        assert len(result.files) >= 5
        
        # Verify required files exist
        assert any(f.path == "server.py" for f in result.files)
        assert any(f.path == "config.py" for f in result.files)
        assert any(f.path == "README.md" for f in result.files)
        assert any(f.path == "pyproject.toml" for f in result.files)
        assert any(f.path == "requirements.txt" for f in result.files)
        assert any(f.path == ".env.example" for f in result.files)

    def test_server_py_is_valid_python(
        self,
        server_generator,
        sample_parsed_abi,
        sample_tools,
        sample_resources,
    ):
        """Verify generated server.py is syntactically valid Python."""
        result = server_generator.generate(
            parsed=sample_parsed_abi,
            tools=sample_tools,
            resources=sample_resources,
            contract_address="0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",
            network="mainnet",
        )
        
        server_file = next(f for f in result.files if f.path == "server.py")
        
        # Should not raise SyntaxError
        compile(server_file.content, "server.py", "exec")

    def test_read_only_mode(
        self,
        sample_parsed_abi,
        sample_tools,
        sample_resources,
    ):
        """Test read-only mode excludes write operations."""
        config = GeneratorConfig(read_only=True)
        generator = ServerGenerator(config)
        
        result = generator.generate(
            parsed=sample_parsed_abi,
            tools=sample_tools,
            resources=sample_resources,
            contract_address="0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",
            network="mainnet",
        )
        
        assert "transfer" not in result.write_tools
        assert len(result.write_tools) == 0

    def test_server_name_from_contract_name(
        self,
        server_generator,
        sample_parsed_abi,
        sample_tools,
        sample_resources,
    ):
        """Test server name is derived from contract name."""
        result = server_generator.generate(
            parsed=sample_parsed_abi,
            tools=sample_tools,
            resources=sample_resources,
            contract_address="0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",
            network="mainnet",
            contract_name="My Token",
        )
        
        assert result.server_name == "My Token MCP Server"

    def test_server_name_from_standard(
        self,
        server_generator,
        sample_parsed_abi,
        sample_tools,
        sample_resources,
    ):
        """Test server name is derived from detected standard."""
        result = server_generator.generate(
            parsed=sample_parsed_abi,
            tools=sample_tools,
            resources=sample_resources,
            contract_address="0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",
            network="mainnet",
        )
        
        assert "ERC20" in result.server_name

    def test_tool_counts(
        self,
        server_generator,
        sample_parsed_abi,
        sample_tools,
        sample_resources,
    ):
        """Test tool counting is correct."""
        result = server_generator.generate(
            parsed=sample_parsed_abi,
            tools=sample_tools,
            resources=sample_resources,
            contract_address="0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",
            network="mainnet",
        )
        
        assert result.tool_count == 3
        assert len(result.read_tools) == 2
        assert len(result.write_tools) == 1
        assert result.resource_count == 1

    def test_network_configuration(self, server_generator, sample_parsed_abi, sample_tools, sample_resources):
        """Test network configuration is applied correctly."""
        result = server_generator.generate(
            parsed=sample_parsed_abi,
            tools=sample_tools,
            resources=sample_resources,
            contract_address="0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",
            network="polygon",
        )
        
        config_file = next(f for f in result.files if f.path == "config.py")
        
        assert "polygon" in config_file.content.lower()
        assert "137" in config_file.content  # Polygon chain ID


class TestServerGeneratorHelpers:
    """Tests for ServerGenerator helper methods."""

    def test_to_snake_case(self):
        """Test snake_case conversion."""
        assert ServerGenerator._to_snake_case("balanceOf") == "balance_of"
        assert ServerGenerator._to_snake_case("transferFrom") == "transfer_from"
        assert ServerGenerator._to_snake_case("ERC20Token") == "erc20_token"
        assert ServerGenerator._to_snake_case("simpleWord") == "simple_word"

    def test_to_package_name(self):
        """Test package name generation."""
        assert ServerGenerator._to_package_name("USDC Token MCP Server") == "usdc_token"
        assert ServerGenerator._to_package_name("My Contract") == "my_contract"
        assert ServerGenerator._to_package_name("123 Token") == "contract_123_token"
        assert ServerGenerator._to_package_name("") == "mcp_server"

    def test_write_to_disk(self, server_generator, sample_parsed_abi, sample_tools, sample_resources):
        """Test writing generated server to disk."""
        result = server_generator.generate(
            parsed=sample_parsed_abi,
            tools=sample_tools,
            resources=sample_resources,
            contract_address="0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",
            network="mainnet",
        )
        
        with tempfile.TemporaryDirectory() as tmpdir:
            output_path = server_generator.write_to_disk(result, Path(tmpdir))
            
            assert (output_path / "server.py").exists()
            assert (output_path / "README.md").exists()
            assert (output_path / "config.py").exists()


class TestGeneratedFiles:
    """Tests for specific generated file contents."""

    def test_readme_contains_tools(
        self,
        server_generator,
        sample_parsed_abi,
        sample_tools,
        sample_resources,
    ):
        """Test README contains tool documentation."""
        result = server_generator.generate(
            parsed=sample_parsed_abi,
            tools=sample_tools,
            resources=sample_resources,
            contract_address="0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",
            network="mainnet",
        )
        
        readme = next(f for f in result.files if f.path == "README.md")
        
        assert "balance_of" in readme.content
        assert "transfer" in readme.content
        assert "Read Operations" in readme.content

    def test_requirements_txt(self, server_generator, sample_parsed_abi, sample_tools, sample_resources):
        """Test requirements.txt content."""
        result = server_generator.generate(
            parsed=sample_parsed_abi,
            tools=sample_tools,
            resources=sample_resources,
            contract_address="0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",
            network="mainnet",
        )
        
        requirements = next(f for f in result.files if f.path == "requirements.txt")
        
        assert "mcp" in requirements.content
        assert "web3" in requirements.content
        assert "python-dotenv" in requirements.content

    def test_mcp_dependency_excludes_v2(self, server_generator, sample_parsed_abi, sample_tools, sample_resources):
        """The generated server imports mcp.server.fastmcp, which mcp 2.x removed.

        An unbounded "mcp>=1.0.0" resolves to 2.x on a fresh install and the server
        crashes on import, so both dependency files must keep mcp below 2.
        """
        result = server_generator.generate(
            parsed=sample_parsed_abi,
            tools=sample_tools,
            resources=sample_resources,
            contract_address=SYNTHETIC_ADDRESS,
            network="mainnet",
        )
        server = next(f for f in result.files if f.path == "server.py")
        assert "from mcp.server.fastmcp import FastMCP" in server.content

        requirements = next(f for f in result.files if f.path == "requirements.txt").content
        pyproject = next(f for f in result.files if f.path == "pyproject.toml").content
        specs = [line for line in requirements.splitlines() if Requirement(line).name == "mcp"]
        specs += [dep for dep in re.findall(r'"([^"]+)"', pyproject) if re.match(r"mcp\b", dep)]
        assert len(specs) == 2
        for spec in specs:
            allowed = Requirement(spec).specifier
            assert "1.27.0" in allowed, spec
            assert "2.0.0" not in allowed, spec

    def test_generated_code_uses_current_web3_api(
        self, server_generator, sample_parsed_abi, sample_tools, sample_resources
    ):
        """web3 7 renamed get_logs(fromBlock=, toBlock=) and SignedTransaction.rawTransaction,
        and HexBytes.hex() stopped prefixing 0x, so returned hashes lost their prefix.

        A fresh install resolves web3 7 or later, where the old names raise, so every
        event tool and every write tool in a generated server failed at call time.
        """
        result = server_generator.generate(
            parsed=sample_parsed_abi,
            tools=sample_tools,
            resources=sample_resources,
            contract_address=SYNTHETIC_ADDRESS,
            network="mainnet",
        )
        write_tool = next(t for t in sample_tools if t.tool_type == "write")
        emitted = {
            "server.py": next(f for f in result.files if f.path == "server.py").content,
            "tool template": server_generator.tool_gen.generate_tool(write_tool),
            "inline tool": server_generator.tool_gen.generate_inline_tool(write_tool),
            "resource template": server_generator.resource_gen.generate_resource(sample_resources[0]),
            "inline resource": server_generator.resource_gen.generate_inline_resource(sample_resources[0]),
        }
        for where, code in emitted.items():
            assert not re.search(r"\b(fromBlock|toBlock)=|\.rawTransaction\b|\.hex\(\)", code), where
        assert "from_block=from_block" in emitted["server.py"]
        assert "signed.raw_transaction" in emitted["server.py"]
        assert "Web3.to_hex(receipt.transactionHash)" in emitted["server.py"]
        assert "Web3.to_hex(event.transactionHash)" in emitted["server.py"]

        requirements = next(f for f in result.files if f.path == "requirements.txt").content
        pyproject = next(f for f in result.files if f.path == "pyproject.toml").content
        specs = [line for line in requirements.splitlines() if Requirement(line).name == "web3"]
        specs += [dep for dep in re.findall(r'"([^"]+)"', pyproject) if re.match(r"web3\b", dep)]
        assert len(specs) == 2
        for spec in specs:
            allowed = Requirement(spec).specifier
            assert "6.20.0" not in allowed, spec
            assert "7.0.0" in allowed, spec

    def test_embedded_abi_builds_event_filters(
        self, server_generator, sample_parsed_abi, sample_tools, sample_resources
    ):
        """Hand-written ABIs often omit "anonymous" and "indexed", which default to false.

        web3 7 reads event_abi["anonymous"] directly, so an event tool built from such an
        ABI raised KeyError: 'anonymous' on every call.
        """
        from web3 import Web3

        assert any(
            e["type"] == "event" and "anonymous" not in e for e in sample_parsed_abi.raw_abi
        )
        result = server_generator.generate(
            parsed=sample_parsed_abi,
            tools=sample_tools,
            resources=sample_resources,
            contract_address=SYNTHETIC_ADDRESS,
            network="mainnet",
        )
        server = next(f for f in result.files if f.path == "server.py").content
        embedded = re.search(r"ABI = json\.loads\('''(.*?)'''\)", server, re.S)
        abi = json.loads(embedded.group(1))
        contract = Web3().eth.contract(address=SYNTHETIC_ADDRESS, abi=abi)
        events = [e for e in abi if e["type"] == "event"]
        assert events
        for event in events:
            signature = f"{event['name']}({','.join(i['type'] for i in event['inputs'])})"
            topic = contract.events[event["name"]].build_filter().filter_params["topics"][0]
            assert topic.removeprefix("0x") == Web3.keccak(text=signature).hex().removeprefix("0x")

    def test_overloaded_functions_become_separate_tools(self, server_generator):
        """Both safeTransferFrom overloads must be reachable from the generated server."""
        from abi_to_mcp.mapper.function_mapper import FunctionMapper
        from abi_to_mcp.mapper.type_mapper import TypeMapper
        from abi_to_mcp.parser.abi_parser import ABIParser

        transfer_inputs = [
            {"name": "from", "type": "address"},
            {"name": "to", "type": "address"},
            {"name": "tokenId", "type": "uint256"},
        ]
        parsed = ABIParser().parse([
            {"type": "function", "name": "safeTransferFrom", "stateMutability": "nonpayable",
             "inputs": transfer_inputs, "outputs": []},
            {"type": "function", "name": "safeTransferFrom", "stateMutability": "nonpayable",
             "inputs": [*transfer_inputs, {"name": "data", "type": "bytes"}], "outputs": []},
        ])
        tools = FunctionMapper(TypeMapper()).map_functions(parsed.functions)
        result = server_generator.generate(
            parsed=parsed, tools=tools, resources=[],
            contract_address=SYNTHETIC_ADDRESS, network="mainnet",
        )
        server = next(f for f in result.files if f.path == "server.py").content
        compile(server, "server.py", "exec")
        assert "\ndef safe_transfer_from(" in server
        assert "\ndef safe_transfer_from_with_data(" in server
        assert 'contract.get_function_by_signature("safeTransferFrom(address,address,uint256,bytes)")(' in server

    def test_env_example(self, server_generator, sample_parsed_abi, sample_tools, sample_resources):
        """Test .env.example content."""
        result = server_generator.generate(
            parsed=sample_parsed_abi,
            tools=sample_tools,
            resources=sample_resources,
            contract_address="0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",
            network="mainnet",
        )
        
        env_example = next(f for f in result.files if f.path == ".env.example")
        
        assert "RPC_URL" in env_example.content
        assert "PRIVATE_KEY" in env_example.content
        assert "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48" in env_example.content

    def test_pyproject_toml(self, server_generator, sample_parsed_abi, sample_tools, sample_resources):
        """Test pyproject.toml content."""
        result = server_generator.generate(
            parsed=sample_parsed_abi,
            tools=sample_tools,
            resources=sample_resources,
            contract_address="0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",
            network="mainnet",
            contract_name="USDC Token",
        )
        
        pyproject = next(f for f in result.files if f.path == "pyproject.toml")
        
        assert "[project]" in pyproject.content
        assert "mcp" in pyproject.content
        assert "requires-python" in pyproject.content
