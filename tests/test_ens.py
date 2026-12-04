"""Offline tests for sisoul.onchain.ens — EIP-137 namehash + resolve/register logic.

No live RPC and no Sepolia broadcast. call_resolve hooks stand in for the contract.
"""
from __future__ import annotations

import pytest

from sisoul.identity.did import SISOUL_ENS_ROOT, compute_namehash
from sisoul.onchain import ens as ensmod

ANVIL_MNEMONIC = "test test test test test test test test test test test junk"
ANVIL_ADDR0 = "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266"

SISOUL_ETH = "0x00123d0aec15039a115b5d5350b2adfd3ca0aa043b7887387101c8a6c6834412"
ETH = "0x93cdeb708b7545dc668eb9280176169d1c33cfd8ed6f04690a0bcc88a93fc4ae"
ALICE = "0xf0937cbdc1b579f9745b5bb01b23c624958abed67bb3e0bd2e3f1b80f40a7560"
BOB = "0x4115c648c3b8bcd62b2d4ef4d64d600687cd4294cace7d7e4c8805aa90cee03b"


@pytest.fixture
def seed_file(tmp_path):
    from sisoul.identity.seed import save_mnemonic_to_file

    p = tmp_path / "seed.txt"
    save_mnemonic_to_file(ANVIL_MNEMONIC, p)
    return p


def test_root_name_reused():
    assert SISOUL_ENS_ROOT == "sisoul.eth"
    assert ensmod.SISOUL_ENS_ROOT == "sisoul.eth"


def test_namehash_official_vectors():
    assert ensmod.namehash("") == "0x" + "0" * 64
    assert ensmod.namehash("eth") == ETH
    assert ensmod.namehash("sisoul.eth") == SISOUL_ETH
    assert ensmod.namehash("SISoul.ETH") == SISOUL_ETH
    assert ensmod.namehash("alice.sisoul.eth") == ALICE
    assert ensmod.namehash("bob.sisoul.eth") == BOB
    assert ensmod.SISOUL_ETH_NAMEHASH == SISOUL_ETH
    assert ALICE != BOB


def test_namehash_is_keccak_not_did_placeholder():
    # did.compute_namehash is a sha3_256 stub and must not be used on chain.
    assert ensmod.namehash("sisoul.eth") != compute_namehash("sisoul.eth")


def test_normalize_bare_handle_uses_sisoul_root():
    assert ensmod.normalize_ens_name("alice") == "alice.sisoul.eth"
    assert ensmod.normalize_ens_name("Alice") == "alice.sisoul.eth"
    assert ensmod.normalize_ens_name("alice.sisoul.eth") == "alice.sisoul.eth"
    assert ensmod.normalize_ens_name("sisoul.eth") == "sisoul.eth"


def test_normalize_empty_raises():
    with pytest.raises(ensmod.EnsRegistryError):
        ensmod.normalize_ens_name("  ")


def test_resolve_chain_sepolia_only():
    chain = ensmod.resolve_chain("sepolia")
    assert chain.chain_id == 11155111
    assert chain.is_mainnet is False
    assert ensmod.resolve_chain("ethereum-sepolia").chain_id == 11155111
    with pytest.raises(ensmod.WrongChainError, match="optimism-sepolia"):
        ensmod.resolve_chain("optimism-sepolia")
    with pytest.raises(ensmod.WrongChainError, match="mainnet"):
        ensmod.resolve_chain("mainnet")


def test_verify_chain_id_ok_and_mismatch():
    class _Eth:
        chain_id = 11155111

    class _W3:
        eth = _Eth()

    chain = ensmod.resolve_chain("sepolia")
    onchain_id, mode = ensmod._verify_chain_id(_W3(), chain)
    assert onchain_id == 11155111
    assert mode == "trusted"

    _Eth.chain_id = 11155420
    with pytest.raises(ensmod.WrongChainError, match="11155420"):
        ensmod._verify_chain_id(_W3(), chain)


def test_registry_address_placeholder(monkeypatch):
    monkeypatch.delenv(ensmod.REGISTRY_ENV, raising=False)
    monkeypatch.setattr(ensmod, "SEPOLIA_REGISTRY_ADDRESS", "")
    with pytest.raises(ensmod.RegistryNotDeployedError):
        ensmod.registry_address()
    assert ensmod.registry_address("0x1111111111111111111111111111111111111111").startswith("0x")


def test_resolve_name_with_hook_no_rpc():
    store = {bytes.fromhex(ALICE[2:]): ("did:key:zAlice", "https://alice.example")}

    rec = ensmod.resolve_name(
        "alice",
        call_resolve=lambda node: store.get(node, ("", "")),
        call_owner=lambda node: "0xD1770c9900A70486ff3F49e113fCFB381fae83B7",
    )
    assert rec is not None
    assert rec.name == "alice.sisoul.eth"
    assert rec.node == ALICE
    assert rec.did == "did:key:zAlice"
    assert rec.endpoint == "https://alice.example"
    assert rec.chain_id == 11155111


def test_resolve_name_missing_is_none():
    rec = ensmod.resolve_name("bob.sisoul.eth", call_resolve=lambda node: ("", ""))
    assert rec is None


def test_resolve_name_requires_deploy_without_hook(monkeypatch):
    monkeypatch.delenv(ensmod.REGISTRY_ENV, raising=False)
    monkeypatch.setattr(ensmod, "SEPOLIA_REGISTRY_ADDRESS", "")
    with pytest.raises(ensmod.RegistryNotDeployedError):
        ensmod.resolve_name("sisoul.eth")


def test_register_dry_run_sends_nothing(seed_file, monkeypatch):
    # Isolate from a developer shell that already exports SISOUL_ENS_REGISTRY.
    monkeypatch.delenv(ensmod.REGISTRY_ENV, raising=False)
    monkeypatch.setattr(ensmod, "SEPOLIA_REGISTRY_ADDRESS", "")
    res = ensmod.register_agent(
        "alice",
        "did:key:zAlice",
        "https://alice.example",
        seed_path=seed_file,
        dry_run=True,
    )
    assert res["method"] == "dry-run"
    assert res["name"] == "alice.sisoul.eth"
    assert res["node"] == ALICE
    assert res["did"] == "did:key:zAlice"
    assert res["evm_address"] == ANVIL_ADDR0
    assert res["chain_id"] == 11155111
    assert res["registry_deployed"] is False


def test_register_dry_run_reports_deployed_when_env_set(seed_file, monkeypatch):
    monkeypatch.setenv(ensmod.REGISTRY_ENV, "0xAFe31cc6D4158e690b9D0ad4F0E7416079fD397c")
    monkeypatch.setattr(
        ensmod, "SEPOLIA_REGISTRY_ADDRESS", "0xAFe31cc6D4158e690b9D0ad4F0E7416079fD397c"
    )
    res = ensmod.register_agent(
        "alice",
        "did:key:zAlice",
        "https://alice.example",
        seed_path=seed_file,
        dry_run=True,
    )
    assert res["method"] == "dry-run"
    assert res["registry_deployed"] is True
    assert res["registry"] == "0xAFe31cc6D4158e690b9D0ad4F0E7416079fD397c"


def test_register_on_chain_refused(seed_file):
    with pytest.raises(ensmod.EnsRegistryError, match="No transaction was sent"):
        ensmod.register_agent(
            "alice",
            "did:key:zAlice",
            "https://alice.example",
            seed_path=seed_file,
            dry_run=False,
        )
