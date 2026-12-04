"""sisoul ENS agent registry (Ethereum Sepolia).

ETHGlobal Agentic Markets Day-1: resolve an ENS name through EIP-137 namehash
to `(did, endpoint)` stored in `SisoulEnsRegistry`.

Target chain is Ethereum Sepolia (chain id 11155111). This is NOT
optimism-sepolia (11155420), which the existing EAS / username modules use.

RPC / chain-id checks follow the same pattern as `username_eas.py`
(`_verify_chain_id`: helios trustless if available, otherwise the public RPC,
mismatch raises). Register is dry-run by default and refuses to broadcast
while the Sepolia deployment address is still a placeholder.

`sisoul.eth` is registered on ENSv2 on Ethereum Sepolia. The legacy ENS v1
registry (`0x00000000000C2E074eC69A0dFb2997BA6C7d2e1e`) reports
`recordExists = false` for that name; that is expected and is never treated
as "unregistered". This module does not use the v1 registry for ownership or
existence checks.

Root name is `sisoul.identity.did.SISOUL_ENS_ROOT` (`sisoul.eth`). Namehash
here is the real EIP-137 keccak256 (not the sha3_256 placeholder in
`did.compute_namehash`).
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Optional

from sisoul.identity.did import DEFAULT_SEPOLIA_RPC, SISOUL_ENS_ROOT

# Ethereum Sepolia — distinct from OPTIMISM_SEPOLIA_CHAIN_ID = 11155420
ETHEREUM_SEPOLIA_CHAIN_ID = 11155111
ETHEREUM_SEPOLIA_RPC = os.environ.get("SISOUL_SEPOLIA_RPC") or DEFAULT_SEPOLIA_RPC
OPTIMISM_SEPOLIA_CHAIN_ID = 11155420

# Confirmed 2026-12-04 on Sepolia ENSv2 / https://sepolia.api.bigname.sh/v1/names/sisoul.eth
SISOUL_ETH_NAMEHASH = "0x00123d0aec15039a115b5d5350b2adfd3ca0aa043b7887387101c8a6c6834412"

# Deployed on Ethereum Sepolia 2026-12-04 (see contracts/DEPLOYMENTS.md).
# Override with env SISOUL_ENS_REGISTRY if you point at another deployment.
_DEFAULT_SEPOLIA_REGISTRY = "0xAFe31cc6D4158e690b9D0ad4F0E7416079fD397c"
SEPOLIA_REGISTRY_ADDRESS = (
    os.environ.get("SISOUL_ENS_REGISTRY", "").strip() or _DEFAULT_SEPOLIA_REGISTRY
)

REGISTRY_ENV = "SISOUL_ENS_REGISTRY"
RPC_ENV = "SISOUL_SEPOLIA_RPC"

# Helios native chain key for Ethereum Sepolia (#12 pattern from username_eas).
_ENS_NETWORK_TO_HELIOS_CHAIN: dict[str, str] = {
    "sepolia": "sepolia",
    "ethereum-sepolia": "sepolia",
    "eth-sepolia": "sepolia",
}


@dataclass(frozen=True)
class Chain:
    network: str
    chain_id: int
    rpc_url: str
    is_mainnet: bool


CHAINS: dict[str, Chain] = {
    "sepolia": Chain("sepolia", ETHEREUM_SEPOLIA_CHAIN_ID, ETHEREUM_SEPOLIA_RPC, False),
    "ethereum-sepolia": Chain(
        "ethereum-sepolia", ETHEREUM_SEPOLIA_CHAIN_ID, ETHEREUM_SEPOLIA_RPC, False
    ),
    "eth-sepolia": Chain("eth-sepolia", ETHEREUM_SEPOLIA_CHAIN_ID, ETHEREUM_SEPOLIA_RPC, False),
}


@dataclass(frozen=True)
class AgentRecord:
    name: str
    node: str
    did: str
    endpoint: str
    owner: Optional[str] = None
    chain_id: int = ETHEREUM_SEPOLIA_CHAIN_ID
    registry: Optional[str] = None


class EnsRegistryError(Exception):
    """ENS registry module error."""


class WrongChainError(EnsRegistryError):
    """RPC chain id is not Ethereum Sepolia."""


class RegistryNotDeployedError(EnsRegistryError):
    """SisoulEnsRegistry has no Sepolia address yet (DEPLOYMENTS.md placeholder)."""


_REGISTRY_ABI: list[dict[str, Any]] = [
    {
        "inputs": [
            {"internalType": "bytes32", "name": "node", "type": "bytes32"},
            {"internalType": "string", "name": "did", "type": "string"},
            {"internalType": "string", "name": "endpoint", "type": "string"},
        ],
        "name": "register",
        "outputs": [],
        "stateMutability": "nonpayable",
        "type": "function",
    },
    {
        "inputs": [{"internalType": "bytes32", "name": "node", "type": "bytes32"}],
        "name": "resolve",
        "outputs": [
            {"internalType": "string", "name": "did", "type": "string"},
            {"internalType": "string", "name": "endpoint", "type": "string"},
        ],
        "stateMutability": "view",
        "type": "function",
    },
    {
        "inputs": [{"internalType": "bytes32", "name": "node", "type": "bytes32"}],
        "name": "ownerOf",
        "outputs": [{"internalType": "address", "name": "", "type": "address"}],
        "stateMutability": "view",
        "type": "function",
    },
    {
        "inputs": [{"internalType": "string", "name": "name", "type": "string"}],
        "name": "namehash",
        "outputs": [{"internalType": "bytes32", "name": "", "type": "bytes32"}],
        "stateMutability": "pure",
        "type": "function",
    },
]


def namehash(name: str) -> str:
    """EIP-137 namehash (keccak256). Returns 0x-prefixed 32-byte hex.

    This is the on-chain ENS / ENSv2 algorithm. Do not use
    `sisoul.identity.did.compute_namehash`, which is a sha3_256 placeholder.
    """
    from eth_utils import keccak

    node = b"\x00" * 32
    normalised = (name or "").strip().lower()
    if normalised:
        for label in reversed(normalised.split(".")):
            node = keccak(node + keccak(label.encode("utf-8")))
    return "0x" + node.hex()


def normalize_ens_name(name: str) -> str:
    """Lowercase / strip a name. A bare handle becomes `<handle>.sisoul.eth`."""
    if not isinstance(name, str) or not name.strip():
        raise EnsRegistryError("ENS name is empty")
    n = name.strip().lower().rstrip(".")
    if "." not in n:
        n = f"{n}.{SISOUL_ENS_ROOT}"
    return n


def resolve_chain(network: str) -> Chain:
    key = (network or "").strip().lower()
    if key in {"optimism-sepolia", "op-sepolia", "optimism"}:
        raise WrongChainError(
            f"refusing {network!r}: SisoulEnsRegistry targets Ethereum Sepolia "
            f"(chain id {ETHEREUM_SEPOLIA_CHAIN_ID}), not optimism-sepolia "
            f"({OPTIMISM_SEPOLIA_CHAIN_ID})"
        )
    if key in {"mainnet", "ethereum", "ethereum-mainnet"}:
        raise WrongChainError("refusing Ethereum mainnet; use Ethereum Sepolia only")
    if key in CHAINS:
        return CHAINS[key]
    raise EnsRegistryError(
        f"unknown network {network!r}; supported: {sorted(set(CHAINS))}"
    )


def registry_address(explicit: Optional[str] = None) -> str:
    addr = (explicit or os.environ.get(REGISTRY_ENV) or SEPOLIA_REGISTRY_ADDRESS or "").strip()
    if not addr or addr.lower() in {"", "0x", "0x0", "0x" + "0" * 40}:
        raise RegistryNotDeployedError(
            "SisoulEnsRegistry is not deployed on Ethereum Sepolia yet "
            "(see contracts/DEPLOYMENTS.md). Set SISOUL_ENS_REGISTRY after deploy."
        )
    return addr


def _helios_chain_id(network: str) -> Optional[int]:
    """Best-effort trustless chain id, same idea as username_eas._helios_chain_id."""
    if os.environ.get("SISOUL_HELIOS_DISABLE") == "1":
        return None
    helios_chain = _ENS_NETWORK_TO_HELIOS_CHAIN.get(network, "")
    if not helios_chain:
        return None
    try:
        from sisoul.rpc.helios_client import get_default_client
    except ImportError:
        return None
    client = get_default_client()
    if client is None:
        return None
    try:
        s = client.status(helios_chain)
        if isinstance(s, dict):
            s = s.get(helios_chain)
        if not (s and s.in_sync and s.mode == "helios"):
            return None
        hex_id = client.call_sync(helios_chain, "eth_chainId", [])
        return int(hex_id, 16)
    except Exception:  # noqa: BLE001
        return None


def _verify_chain_id(w3: Any, chain: Chain) -> tuple[int, str]:
    """Verify the RPC is Ethereum Sepolia (helios first, else public RPC)."""
    onchain_id = _helios_chain_id(chain.network)
    mode = "trustless"
    if onchain_id is None:
        onchain_id = w3.eth.chain_id
        mode = "trusted"
    if onchain_id != chain.chain_id:
        raise WrongChainError(
            f"RPC chain_id={onchain_id} does not match {chain.network} "
            f"(expected {chain.chain_id}, mode={mode})"
        )
    return onchain_id, mode


def _connect(chain: Chain, rpc_url: Optional[str] = None, w3: Any = None) -> Any:
    if w3 is not None:
        _verify_chain_id(w3, chain)
        return w3
    from web3 import Web3

    url = rpc_url or os.environ.get(RPC_ENV) or chain.rpc_url
    client = Web3(Web3.HTTPProvider(url))
    if not client.is_connected():
        raise EnsRegistryError(f"RPC unreachable: {url}")
    _verify_chain_id(client, chain)
    return client


def _node_bytes(node_hex: str) -> bytes:
    h = node_hex[2:] if node_hex.startswith("0x") else node_hex
    return bytes.fromhex(h)


def resolve_name(
    name: str,
    *,
    network: str = "sepolia",
    rpc_url: Optional[str] = None,
    registry: Optional[str] = None,
    w3: Any = None,
    call_resolve: Optional[Callable[[bytes], tuple[str, str]]] = None,
    call_owner: Optional[Callable[[bytes], str]] = None,
) -> Optional[AgentRecord]:
    """Name → namehash → SisoulEnsRegistry.resolve.

    `call_resolve` / `call_owner` let tests run without a live chain or deploy.
    Returns None when the contract has no record (empty did). Raises if the
    registry address is missing and no test hook is provided.
    """
    ens_name = normalize_ens_name(name)
    node = namehash(ens_name)
    chain = resolve_chain(network)

    if call_resolve is not None:
        did, endpoint = call_resolve(_node_bytes(node))
        owner = call_owner(_node_bytes(node)) if call_owner is not None else None
        if not did:
            return None
        return AgentRecord(
            name=ens_name,
            node=node,
            did=did,
            endpoint=endpoint or "",
            owner=owner,
            chain_id=chain.chain_id,
            registry=registry,
        )

    addr = registry_address(registry)
    client = _connect(chain, rpc_url=rpc_url, w3=w3)
    from web3 import Web3

    contract = client.eth.contract(address=Web3.to_checksum_address(addr), abi=_REGISTRY_ABI)
    did, endpoint = contract.functions.resolve(_node_bytes(node)).call()
    owner = None
    try:
        owner = contract.functions.ownerOf(_node_bytes(node)).call()
    except Exception:  # noqa: BLE001
        owner = None
    if not did:
        return None
    return AgentRecord(
        name=ens_name,
        node=node,
        did=did,
        endpoint=endpoint or "",
        owner=owner,
        chain_id=chain.chain_id,
        registry=addr,
    )


def build_register_plan(
    name: str,
    did: str,
    endpoint: str,
    *,
    network: str = "sepolia",
    registry: Optional[str] = None,
    seed_path: Optional[Path] = None,
) -> dict[str, Any]:
    """Build a register plan without connecting to a chain or sending a tx."""
    from sisoul.onchain.username_eas import EVM_DERIVATION_PATH, load_evm_account

    ens_name = normalize_ens_name(name)
    if not (did or "").strip():
        raise EnsRegistryError("did is empty")
    chain = resolve_chain(network)
    acct = load_evm_account(seed_path)
    node = namehash(ens_name)
    try:
        addr = registry_address(registry)
        deployed = True
    except RegistryNotDeployedError:
        addr = ""
        deployed = False
    return {
        "method": "dry-run",
        "name": ens_name,
        "node": node,
        "did": did.strip(),
        "endpoint": (endpoint or "").strip(),
        "evm_address": acct.address,
        "evm_derivation": EVM_DERIVATION_PATH,
        "network": chain.network,
        "chain_id": chain.chain_id,
        "registry": addr,
        "registry_deployed": deployed,
        "is_mainnet": chain.is_mainnet,
    }


def register_agent(
    name: str,
    did: str,
    endpoint: str,
    *,
    network: str = "sepolia",
    registry: Optional[str] = None,
    seed_path: Optional[Path] = None,
    dry_run: bool = True,
) -> dict[str, Any]:
    """Register an agent record. Default is dry-run (no RPC, no wallet, no tx).

    Live broadcast remains refused from this helper: alice/bob were registered
    by an explicit human-approved cast send. This function never signs or sends.
    """
    plan = build_register_plan(
        name, did, endpoint, network=network, registry=registry, seed_path=seed_path
    )
    if dry_run:
        return plan
    raise EnsRegistryError(
        "on-chain register refused by policy from this helper "
        "(use an explicit human-approved cast send; see contracts/DEPLOYMENTS.md). "
        "No transaction was sent."
    )


__all__ = [
    "ETHEREUM_SEPOLIA_CHAIN_ID",
    "ETHEREUM_SEPOLIA_RPC",
    "SISOUL_ETH_NAMEHASH",
    "SISOUL_ENS_ROOT",
    "CHAINS",
    "Chain",
    "AgentRecord",
    "EnsRegistryError",
    "WrongChainError",
    "RegistryNotDeployedError",
    "namehash",
    "normalize_ens_name",
    "resolve_chain",
    "registry_address",
    "resolve_name",
    "build_register_plan",
    "register_agent",
    "_verify_chain_id",
]
