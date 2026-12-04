"""CLI tests: discover / friend discover / friend add by ENS name (offline)."""
from __future__ import annotations

import json
from pathlib import Path

import pytest
from typer.testing import CliRunner

from sisoul.cli import app

runner = CliRunner()

ALICE_NODE = "0xf0937cbdc1b579f9745b5bb01b23c624958abed67bb3e0bd2e3f1b80f40a7560"
# A syntactically valid X25519 did:key (multicodec 0xec01 + 32 zero bytes, base58btc).
ALICE_DID = "did:key:z5LcEN5tHCqeTXbKJCCdYmFhHj8qVYJ6qK3zYkX1kYkX1kYk"
BOB_DID = "did:key:z5LcEN5tHCqeTXbKJCCdYmFhHj8qVYJ6qK3zYkX1kYkX1kYk"
ALICE_EP = "https://alice.example/agent"


def _valid_did() -> str:
    from nacl.public import PrivateKey

    from sisoul.identity.did_key import encode_did_key

    pub = PrivateKey.generate().public_key.encode()
    return encode_did_key(pub)


@pytest.fixture
def alice_did() -> str:
    return _valid_did()


@pytest.fixture
def ens_fixture(tmp_path: Path, alice_did: str, monkeypatch: pytest.MonkeyPatch) -> Path:
    p = tmp_path / "ens-fixture.json"
    p.write_text(
        json.dumps({"alice.sisoul.eth": {"did": alice_did, "endpoint": ALICE_EP}}),
        encoding="utf-8",
    )
    monkeypatch.setenv("SISOUL_ENS_FIXTURE", str(p))
    monkeypatch.delenv("SISOUL_ENS_REGISTRY", raising=False)
    return p


@pytest.fixture
def no_registry(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.delenv("SISOUL_ENS_REGISTRY", raising=False)
    monkeypatch.delenv("SISOUL_ENS_FIXTURE", raising=False)
    import sisoul.onchain.ens as ensmod

    monkeypatch.setattr(ensmod, "SEPOLIA_REGISTRY_ADDRESS", "")
    return monkeypatch


@pytest.fixture
def quiet_directory(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(
        "sisoul.cli_commands.discover.discover_peers",
        lambda *a, **k: [],
    )
    return monkeypatch


def test_discover_by_ens_name(ens_fixture: Path, quiet_directory, alice_did: str):
    r = runner.invoke(app, ["discover", "alice.sisoul.eth"])
    assert r.exit_code == 0, r.output
    assert "Discovered via ENS" in r.output
    assert "alice.sisoul.eth" in r.output
    assert alice_did in r.output
    assert ALICE_EP in r.output
    assert ALICE_NODE in r.output
    assert "sisoul friend add alice.sisoul.eth" in r.output


def test_discover_by_ens_name_json(ens_fixture: Path, quiet_directory, alice_did: str):
    r = runner.invoke(app, ["discover", "alice.sisoul.eth", "--json"])
    assert r.exit_code == 0, r.output
    payload = json.loads(r.output)
    assert payload["ens"]["match"] is True
    assert payload["ens"]["name"] == "alice.sisoul.eth"
    assert payload["ens"]["did"] == alice_did
    assert payload["ens"]["endpoint"] == ALICE_EP
    assert payload["ens"]["node"] == ALICE_NODE


def test_discover_by_ens_when_prekey_directory_unset(
    ens_fixture: Path, alice_did: str, monkeypatch: pytest.MonkeyPatch
):
    """ENS discover must succeed even if the retired prekey directory env is unset.

    discover_peers used to raise RuntimeError (not PrekeyDirectoryError) when
    SISOUL_PREKEY_DIRECTORY was missing, which crashed the CLI after a
    successful ENS resolve.
    """
    monkeypatch.delenv("SISOUL_PREKEY_DIRECTORY", raising=False)
    r = runner.invoke(app, ["discover", "alice.sisoul.eth", "--json"])
    assert r.exit_code == 0, r.output
    payload = json.loads(r.output)
    assert payload["ens"]["match"] is True
    assert payload["ens"]["did"] == alice_did
    assert payload["ens"]["source"] == "fixture"
    assert "ens_error" not in payload or "PREKEY" not in str(payload.get("ens_error", ""))
    # Directory absence may be reported, but must not hide the ENS hit.
    assert payload["ens"]["name"] == "alice.sisoul.eth"


def test_friend_discover_subcommand_accepts_ens(ens_fixture: Path, quiet_directory, alice_did: str):
    r = runner.invoke(app, ["friend", "discover", "alice.sisoul.eth", "--json"])
    assert r.exit_code == 0, r.output
    payload = json.loads(r.output)
    assert payload["ens"]["did"] == alice_did
    assert payload["ens"]["name"] == "alice.sisoul.eth"


def test_friend_discover_top_level_accepts_ens(ens_fixture: Path, alice_did: str):
    r = runner.invoke(app, ["friend-discover", "alice.sisoul.eth"])
    assert r.exit_code == 0, r.output
    assert "alice.sisoul.eth" in r.output
    assert alice_did in r.output
    assert ALICE_EP in r.output
    # Must not require a LAN / zeroconf scan when an ENS name is given.
    assert "zeroconf" not in r.output.lower()
    assert "Scanning LAN" not in r.output


def test_discover_missing_registry_fails_safely(no_registry, quiet_directory):
    r = runner.invoke(app, ["discover", "alice.sisoul.eth"])
    assert r.exit_code == 2, r.output
    assert "SISOUL_ENS_REGISTRY" in r.output or "not deployed" in r.output.lower() or "ERROR" in r.output
    assert "Traceback" not in r.output


def test_friend_discover_missing_registry_fails_safely(no_registry):
    r = runner.invoke(app, ["friend-discover", "bob.sisoul.eth"])
    assert r.exit_code == 2, r.output
    assert "SISOUL_ENS_REGISTRY" in r.output or "not deployed" in r.output.lower() or "ERROR" in r.output
    assert "Traceback" not in r.output


def test_friend_add_by_ens_name(ens_fixture: Path, tmp_path: Path, alice_did: str):
    vault = tmp_path / "vault"
    vault.mkdir()
    r = runner.invoke(
        app,
        ["friend", "add", "alice.sisoul.eth", "--vault-dir", str(vault)],
    )
    assert r.exit_code == 0, r.output
    assert "alice.sisoul.eth" in r.output
    assert alice_did in r.output
    saved = json.loads((vault / "identity" / "didkey_friends.json").read_text(encoding="utf-8"))
    assert saved[0]["did"] == alice_did
    assert saved[0]["ens_name"] == "alice.sisoul.eth"
    assert saved[0]["endpoint"] == ALICE_EP

    listed = runner.invoke(app, ["friend", "list-didkey", "--vault-dir", str(vault)])
    assert listed.exit_code == 0, listed.output
    # Display prefers the ENS name over only showing the long did:key.
    assert "alice.sisoul.eth" in listed.output
    first_data_line = [ln for ln in listed.output.splitlines() if ln.strip().startswith("alice") or "alice.sisoul.eth" in ln][0]
    assert first_data_line.strip().startswith("alice.sisoul.eth") or "alice.sisoul.eth" in first_data_line


def test_friend_add_missing_registry_fails_safely(no_registry, tmp_path: Path):
    vault = tmp_path / "vault"
    vault.mkdir()
    r = runner.invoke(
        app,
        ["friend", "add", "alice.sisoul.eth", "--vault-dir", str(vault)],
    )
    assert r.exit_code == 2, r.output
    assert "Traceback" not in r.output
    assert not (vault / "identity" / "didkey_friends.json").exists()
