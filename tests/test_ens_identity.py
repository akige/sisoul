"""Identity-layer ENS resolve + display (offline; no Sepolia broadcast)."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from sisoul.identity.did import compute_namehash
from sisoul.identity.ens_identity import (
    RegistryNotDeployedError,
    discover_ens,
    ens_name_for_did,
    ens_node,
    is_explicit_ens_name,
    looks_like_ens_name,
    preferred_display_name,
    resolve_ens_identity,
)
from sisoul.onchain import ens as ensmod

ALICE_NODE = "0xf0937cbdc1b579f9745b5bb01b23c624958abed67bb3e0bd2e3f1b80f40a7560"
BOB_NODE = "0x4115c648c3b8bcd62b2d4ef4d64d600687cd4294cace7d7e4c8805aa90cee03b"
ALICE_DID = "did:key:z6MkAliceFixture00000000000000000000000000"
BOB_DID = "did:key:z6MkBobFixture0000000000000000000000000000"
ALICE_EP = "https://alice.example/agent"
BOB_EP = "/ip4/127.0.0.1/tcp/4001"


@pytest.fixture
def ens_fixture(tmp_path: Path) -> Path:
    p = tmp_path / "ens-fixture.json"
    p.write_text(
        json.dumps(
            {
                "alice.sisoul.eth": {"did": ALICE_DID, "endpoint": ALICE_EP},
                "bob.sisoul.eth": {"did": BOB_DID, "endpoint": BOB_EP},
            }
        ),
        encoding="utf-8",
    )
    return p


def test_looks_like_ens_name():
    assert looks_like_ens_name("alice.sisoul.eth")
    assert looks_like_ens_name("Alice.Sisoul.ETH")
    assert looks_like_ens_name("alice")
    assert looks_like_ens_name("sisoul.eth")
    assert not looks_like_ens_name("did:key:z6Mkabc")
    assert not looks_like_ens_name("@alice")
    assert not looks_like_ens_name("")


def test_is_explicit_ens_name():
    assert is_explicit_ens_name("alice.sisoul.eth")
    assert is_explicit_ens_name("bob.sisoul.eth")
    assert not is_explicit_ens_name("alice")
    assert not is_explicit_ens_name("did:key:z6Mkabc")


def test_ens_node_uses_eip137_keccak_not_sha3_placeholder():
    assert ens_node("alice.sisoul.eth") == ALICE_NODE
    assert ens_node("alice") == ALICE_NODE
    assert ens_node("bob.sisoul.eth") == BOB_NODE
    assert ens_node("alice.sisoul.eth") == ensmod.namehash("alice.sisoul.eth")
    assert ens_node("alice.sisoul.eth") != compute_namehash("alice.sisoul.eth")
    assert ens_node("bob.sisoul.eth") != ens_node("alice.sisoul.eth")


def test_resolve_ens_identity_from_fixture(ens_fixture: Path):
    ident = resolve_ens_identity("alice.sisoul.eth", fixture_path=ens_fixture)
    assert ident is not None
    assert ident.name == "alice.sisoul.eth"
    assert ident.node == ALICE_NODE
    assert ident.did == ALICE_DID
    assert ident.endpoint == ALICE_EP
    assert ident.source == "fixture"

    bare = resolve_ens_identity("bob", fixture_path=ens_fixture)
    assert bare is not None
    assert bare.name == "bob.sisoul.eth"
    assert bare.node == BOB_NODE
    assert bare.did == BOB_DID
    assert bare.endpoint == BOB_EP


def test_resolve_ens_identity_from_hook_uses_keccak_node():
    store = {bytes.fromhex(ALICE_NODE[2:]): (ALICE_DID, ALICE_EP)}

    ident = resolve_ens_identity(
        "alice.sisoul.eth",
        call_resolve=lambda node: store.get(node, ("", "")),
    )
    assert ident is not None
    assert ident.did == ALICE_DID
    assert ident.endpoint == ALICE_EP
    assert ident.node == ALICE_NODE


def test_discover_ens_match_and_miss(ens_fixture: Path):
    hit = discover_ens("alice.sisoul.eth", fixture_path=ens_fixture)
    assert hit["match"] is True
    assert hit["did"] == ALICE_DID
    assert hit["endpoint"] == ALICE_EP
    assert hit["node"] == ALICE_NODE

    miss = discover_ens("carol.sisoul.eth", fixture_path=ens_fixture)
    assert miss["match"] is False
    assert miss["did"] is None
    assert miss["name"] == "carol.sisoul.eth"


def test_missing_registry_fails_safely(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.delenv("SISOUL_ENS_REGISTRY", raising=False)
    monkeypatch.delenv("SISOUL_ENS_FIXTURE", raising=False)
    monkeypatch.setattr(ensmod, "SEPOLIA_REGISTRY_ADDRESS", "")
    with pytest.raises(RegistryNotDeployedError, match="SISOUL_ENS_REGISTRY"):
        resolve_ens_identity("alice.sisoul.eth", use_env_fixture=False)


def test_missing_registry_does_not_use_mainnet(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.delenv("SISOUL_ENS_REGISTRY", raising=False)
    monkeypatch.delenv("SISOUL_ENS_FIXTURE", raising=False)
    monkeypatch.setattr(ensmod, "SEPOLIA_REGISTRY_ADDRESS", "")

    def _boom(*a, **k):
        raise AssertionError("must not open an RPC connection when registry is missing")

    monkeypatch.setattr(ensmod, "_connect", _boom)
    with pytest.raises(RegistryNotDeployedError):
        resolve_ens_identity("alice.sisoul.eth", use_env_fixture=False)


def test_preferred_display_name_prefers_ens():
    did = "did:key:z6MkhaXgBZDvotDkL5257faiztiGiC2QtKLGpbnnEGta2doK"
    assert preferred_display_name(ens_name="alice.sisoul.eth", did=did) == "alice.sisoul.eth"
    assert preferred_display_name(ens_name="alice.sisoul.eth", petname="Ali", did=did) == (
        "alice.sisoul.eth"
    )
    assert preferred_display_name(handle="bob.sisoul.eth", did=did) == "bob.sisoul.eth"
    assert preferred_display_name(petname="Ali", did=did) == "Ali"
    short = preferred_display_name(did=did)
    assert short != did
    assert "…" in short
    assert short.startswith("did:key:")


def test_ens_name_for_did(ens_fixture: Path):
    assert ens_name_for_did(ALICE_DID, fixture_path=ens_fixture) == "alice.sisoul.eth"
    records = [{"did": BOB_DID, "ens_name": "bob.sisoul.eth"}]
    assert ens_name_for_did(BOB_DID, records=records, use_env_fixture=False) == "bob.sisoul.eth"
    assert ens_name_for_did("did:key:zUnknown", records=records, use_env_fixture=False) is None


def test_env_fixture(monkeypatch: pytest.MonkeyPatch, ens_fixture: Path):
    monkeypatch.setenv("SISOUL_ENS_FIXTURE", str(ens_fixture))
    monkeypatch.delenv("SISOUL_ENS_REGISTRY", raising=False)
    ident = resolve_ens_identity("alice")
    assert ident is not None
    assert ident.did == ALICE_DID
