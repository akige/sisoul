"""CLI tests for `sisoul ens` (offline; no Sepolia RPC or broadcast)."""
from __future__ import annotations

from pathlib import Path

import pytest
from typer.testing import CliRunner

from sisoul.cli import app
from sisoul.cli_commands.ens import ens_app
from sisoul.onchain.ens import AgentRecord

runner = CliRunner()

SISOUL_ETH = "0x00123d0aec15039a115b5d5350b2adfd3ca0aa043b7887387101c8a6c6834412"
ALICE = "0xf0937cbdc1b579f9745b5bb01b23c624958abed67bb3e0bd2e3f1b80f40a7560"
ANVIL_MNEMONIC = "test test test test test test test test test test test junk"


@pytest.fixture
def seed_file(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    from sisoul.identity.seed import save_mnemonic_to_file

    vault = tmp_path / "vault"
    vault.mkdir()
    p = vault / "seed.txt"
    save_mnemonic_to_file(ANVIL_MNEMONIC, p)
    monkeypatch.setenv("SISOUL_VAULT", str(vault))
    return p


def test_help_on_root_and_subcommand():
    r = runner.invoke(app, ["ens", "--help"])
    assert r.exit_code == 0, r.output
    assert "resolve" in r.output
    r2 = runner.invoke(ens_app, ["resolve", "--help"])
    assert r2.exit_code == 0, r2.output


def test_namehash_sisoul_eth():
    r = runner.invoke(ens_app, ["namehash", "sisoul.eth"])
    assert r.exit_code == 0, r.output
    assert SISOUL_ETH in r.output
    r2 = runner.invoke(ens_app, ["namehash", "alice", "--json"])
    assert r2.exit_code == 0, r2.output
    assert ALICE in r2.output
    assert "alice.sisoul.eth" in r2.output


def test_resolve_uses_hook_via_monkeypatch(monkeypatch: pytest.MonkeyPatch):
    rec = AgentRecord(
        name="alice.sisoul.eth",
        node=ALICE,
        did="did:key:zAlice",
        endpoint="https://alice.example",
        owner="0xD1770c9900A70486ff3F49e113fCFB381fae83B7",
        chain_id=11155111,
        registry=None,
    )
    monkeypatch.setattr("sisoul.cli_commands.ens.resolve_name", lambda *a, **k: rec)
    r = runner.invoke(ens_app, ["resolve", "alice"])
    assert r.exit_code == 0, r.output
    assert "did:key:zAlice" in r.output
    assert "https://alice.example" in r.output
    assert ALICE in r.output


def test_resolve_no_match(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr("sisoul.cli_commands.ens.resolve_name", lambda *a, **k: None)
    r = runner.invoke(ens_app, ["resolve", "bob.sisoul.eth"])
    assert r.exit_code == 1
    assert "NO MATCH" in r.output


def test_resolve_not_deployed(monkeypatch: pytest.MonkeyPatch):
    from sisoul.onchain.ens import RegistryNotDeployedError

    def _boom(*a, **k):
        raise RegistryNotDeployedError("not deployed")

    monkeypatch.setattr("sisoul.cli_commands.ens.resolve_name", _boom)
    r = runner.invoke(ens_app, ["resolve", "sisoul.eth"])
    assert r.exit_code == 2
    assert "not deployed" in r.output


def test_register_dry_run(seed_file: Path, monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(
        "sisoul.cli_commands.ens.register_agent",
        lambda *a, **k: {
            "method": "dry-run",
            "name": "alice.sisoul.eth",
            "node": ALICE,
            "did": "did:key:zAlice",
            "endpoint": "https://alice.example",
            "evm_address": "0xf39Fd6e51aad88F6F4ce6aB8827279cffFb92266",
            "evm_derivation": "m/44'/60'/0'/0/0",
            "network": "sepolia",
            "chain_id": 11155111,
            "registry": "",
            "registry_deployed": False,
            "is_mainnet": False,
        },
    )
    r = runner.invoke(
        ens_app,
        ["register", "alice", "--did", "did:key:zAlice", "--endpoint", "https://alice.example"],
    )
    assert r.exit_code == 0, r.output
    assert "[dry-run]" in r.output
    assert "No transaction was sent" in r.output
    assert "11155111" in r.output
