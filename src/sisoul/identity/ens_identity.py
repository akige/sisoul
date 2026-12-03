"""Identity-layer ENS resolution for sisoul agents.

ETHGlobal Agentic Markets Day-2: resolve an ENS name such as
``alice.sisoul.eth`` to ``{did, endpoint}`` so identity, friend, and
discover flows can use ENS as the identity itself, not decoration.

Namehash is always the Day-1 EIP-137 keccak256 implementation in
``sisoul.onchain.ens.namehash``. Do not use
``sisoul.identity.did.compute_namehash`` (sha3_256 placeholder).

The SisoulEnsRegistry address is never hardcoded. It is read from
``SISOUL_ENS_REGISTRY``, an explicit argument, or (for local tests /
offline demos) a fixture file / hook. When the address is missing and
no fixture or hook is provided, this module raises
``RegistryNotDeployedError`` with a clear message and does not connect
to Ethereum mainnet.
"""

from __future__ import annotations

import json
import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Callable, Iterable, Mapping, Optional, Union

from sisoul.identity.did import SISOUL_ENS_ROOT
from sisoul.onchain.ens import (
    AgentRecord,
    EnsRegistryError,
    RegistryNotDeployedError,
    namehash,
    normalize_ens_name,
    registry_address,
    resolve_name,
)

FIXTURE_ENV = "SISOUL_ENS_FIXTURE"
REGISTRY_ENV = "SISOUL_ENS_REGISTRY"

# Explicit ENS names: one or more labels ending in .eth
_EXPLICIT_ENS_RE = re.compile(
    r"^[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?(\.[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?)*\.eth$"
)


@dataclass(frozen=True)
class EnsIdentity:
    """Resolved agent identity: ENS name → did:key + endpoint."""

    name: str
    node: str
    did: str
    endpoint: str
    owner: Optional[str] = None
    registry: Optional[str] = None
    source: str = "registry"

    def to_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "node": self.node,
            "did": self.did,
            "endpoint": self.endpoint,
            "owner": self.owner,
            "registry": self.registry,
            "source": self.source,
            "match": True,
        }


def looks_like_ens_name(value: str) -> bool:
    """True for ``*.eth`` names, or a bare sisoul handle (``alice`` → ``alice.sisoul.eth``)."""
    if not isinstance(value, str):
        return False
    n = value.strip().lower().rstrip(".")
    if not n or n.startswith("did:") or n.startswith("@"):
        return False
    if n.endswith(".eth"):
        return bool(_EXPLICIT_ENS_RE.match(n)) or n == SISOUL_ENS_ROOT
    try:
        from sisoul.identity.did import validate_handle

        validate_handle(n)
        return True
    except Exception:  # noqa: BLE001
        return False


def is_explicit_ens_name(value: str) -> bool:
    """True only when the user wrote a dotted ``*.eth`` name (not a casual filter word)."""
    if not isinstance(value, str):
        return False
    n = value.strip().lower().rstrip(".")
    if not n or n.startswith("did:") or n.startswith("@"):
        return False
    return n.endswith(".eth") and "." in n


def preferred_display_name(
    *,
    ens_name: Optional[str] = None,
    petname: Optional[str] = None,
    did: Optional[str] = None,
    handle: Optional[str] = None,
) -> str:
    """Display label: ENS name first, then petname / handle, then a short did:key.

    An ``*.eth`` handle is treated as an ENS name so callers that only have
    ``handle`` still prefer it over a raw did:key.
    """
    ens = (ens_name or "").strip()
    if ens:
        return ens
    h = (handle or "").strip()
    if h and is_explicit_ens_name(h):
        return h
    pn = (petname or "").strip()
    if pn:
        return pn
    if h:
        return h
    if did:
        return _short_did(did)
    return ""


def _short_did(did: str, head: int = 8, tail: int = 4) -> str:
    if not isinstance(did, str) or len(did) <= head + tail + 1:
        return did
    return f"{did[:head]}…{did[-tail:]}"


def ens_node(name: str) -> str:
    """EIP-137 keccak256 namehash of a (possibly bare) sisoul name."""
    return namehash(normalize_ens_name(name))


def _index_fixture(raw: Union[Mapping[str, Any], Iterable[Any]]) -> dict[str, dict[str, Any]]:
    """Index a fixture by normalized name and by EIP-137 node."""
    items: list[tuple[str, dict[str, Any]]] = []
    if isinstance(raw, Mapping):
        # Either a single record with a name/did, or a name → record map.
        if "did" in raw and ("name" in raw or "ens_name" in raw):
            nm = str(raw.get("name") or raw.get("ens_name") or "")
            items.append((nm, dict(raw)))
        else:
            for key, val in raw.items():
                rec = dict(val) if isinstance(val, Mapping) else {"did": val}
                items.append((str(rec.get("name") or rec.get("ens_name") or key), rec))
    else:
        for val in raw:
            if not isinstance(val, Mapping):
                continue
            rec = dict(val)
            items.append((str(rec.get("name") or rec.get("ens_name") or ""), rec))

    index: dict[str, dict[str, Any]] = {}
    for label, rec in items:
        if not label:
            continue
        try:
            ens_name = normalize_ens_name(label)
        except EnsRegistryError:
            continue
        node = namehash(ens_name)
        rec = {**rec, "name": ens_name, "node": rec.get("node") or node}
        index[ens_name] = rec
        index[node] = rec
        index[node.lower()] = rec
    return index


def load_ens_fixture(path: Union[str, Path]) -> dict[str, dict[str, Any]]:
    """Load a local ENS fixture (JSON object or list of records).

    Lookup keys are the normalized ENS name and the EIP-137 namehash.
    Alice/bob identities belong in test fixtures, not production code.
    """
    fp = Path(path).expanduser()
    if not fp.is_file():
        raise EnsRegistryError(
            f"ENS fixture not found: {fp}. Set {FIXTURE_ENV} to a JSON file, "
            f"or set {REGISTRY_ENV} after deploying SisoulEnsRegistry."
        )
    try:
        raw = json.loads(fp.read_text(encoding="utf-8"))
    except json.JSONDecodeError as e:
        raise EnsRegistryError(f"ENS fixture JSON is invalid ({fp}): {e}") from e
    if not isinstance(raw, (Mapping, list)):
        raise EnsRegistryError(
            f"ENS fixture must be a JSON object or list, got {type(raw).__name__}"
        )
    return _index_fixture(raw)


def fixture_available(
    *,
    fixture: Optional[Mapping[str, Any] | Iterable[Any]] = None,
    fixture_path: Optional[Union[str, Path]] = None,
    use_env_fixture: bool = True,
) -> bool:
    if fixture is not None:
        return True
    if fixture_path:
        return True
    if use_env_fixture and os.environ.get(FIXTURE_ENV, "").strip():
        return True
    return False


def registry_configured(registry: Optional[str] = None) -> bool:
    """True when a SisoulEnsRegistry address is available (env or argument)."""
    try:
        registry_address(registry)
        return True
    except RegistryNotDeployedError:
        return False


def ens_lookup_available(
    *,
    call_resolve: Optional[Callable[..., Any]] = None,
    fixture: Optional[Mapping[str, Any] | Iterable[Any]] = None,
    fixture_path: Optional[Union[str, Path]] = None,
    registry: Optional[str] = None,
    use_env_fixture: bool = True,
) -> bool:
    """True when resolve can run without missing the registry address."""
    if call_resolve is not None:
        return True
    if fixture_available(
        fixture=fixture, fixture_path=fixture_path, use_env_fixture=use_env_fixture
    ):
        return True
    return registry_configured(registry)


def _from_record(rec: AgentRecord, *, source: str) -> EnsIdentity:
    return EnsIdentity(
        name=rec.name,
        node=rec.node,
        did=rec.did,
        endpoint=rec.endpoint or "",
        owner=rec.owner,
        registry=rec.registry,
        source=source,
    )


def resolve_ens_identity(
    name: str,
    *,
    network: str = "sepolia",
    rpc_url: Optional[str] = None,
    registry: Optional[str] = None,
    w3: Any = None,
    call_resolve: Optional[Callable[[bytes], tuple[str, str]]] = None,
    call_owner: Optional[Callable[[bytes], str]] = None,
    fixture: Optional[Mapping[str, Any] | Iterable[Any]] = None,
    fixture_path: Optional[Union[str, Path]] = None,
    use_env_fixture: bool = True,
) -> Optional[EnsIdentity]:
    """Resolve ``alice.sisoul.eth`` (or a bare handle) to ``{did, endpoint}``.

    Resolution order:
    1. ``call_resolve`` hook (tests; still uses EIP-137 namehash).
    2. In-memory ``fixture`` or JSON file (``fixture_path`` / ``SISOUL_ENS_FIXTURE``).
    3. On-chain ``SisoulEnsRegistry`` via ``sisoul.onchain.ens.resolve_name``.

    Raises ``RegistryNotDeployedError`` when no hook, no fixture, and no
    ``SISOUL_ENS_REGISTRY`` address is configured. Never contacts mainnet.
    """
    ens_name = normalize_ens_name(name)
    node = namehash(ens_name)

    if call_resolve is not None:
        rec = resolve_name(
            ens_name,
            network=network,
            rpc_url=rpc_url,
            registry=registry,
            w3=w3,
            call_resolve=call_resolve,
            call_owner=call_owner,
        )
        return _from_record(rec, source="hook") if rec is not None else None

    fixture_index: Optional[dict[str, dict[str, Any]]] = None
    if fixture is not None:
        fixture_index = _index_fixture(fixture)
    else:
        path = fixture_path
        if path is None and use_env_fixture:
            envp = os.environ.get(FIXTURE_ENV, "").strip()
            if envp:
                path = envp
        if path:
            fixture_index = load_ens_fixture(path)

    if fixture_index is not None:
        item = fixture_index.get(ens_name) or fixture_index.get(node) or fixture_index.get(node.lower())
        if not item:
            return None
        did = str(item.get("did") or "").strip()
        if not did:
            return None
        return EnsIdentity(
            name=ens_name,
            node=str(item.get("node") or node),
            did=did,
            endpoint=str(item.get("endpoint") or "").strip(),
            owner=item.get("owner"),
            registry=None,
            source="fixture",
        )

    rec = resolve_name(
        ens_name,
        network=network,
        rpc_url=rpc_url,
        registry=registry,
        w3=w3,
    )
    return _from_record(rec, source="registry") if rec is not None else None


def discover_ens(
    name: str,
    **kwargs: Any,
) -> dict[str, Any]:
    """Discover an agent by ENS name. Returns a JSON-serialisable result dict."""
    ident = resolve_ens_identity(name, **kwargs)
    if ident is None:
        ens_name = normalize_ens_name(name)
        return {
            "match": False,
            "name": ens_name,
            "node": namehash(ens_name),
            "did": None,
            "endpoint": None,
        }
    return ident.to_dict()


def ens_name_for_did(
    did: str,
    *,
    fixture: Optional[Mapping[str, Any] | Iterable[Any]] = None,
    fixture_path: Optional[Union[str, Path]] = None,
    records: Optional[Iterable[Mapping[str, Any]]] = None,
    use_env_fixture: bool = True,
) -> Optional[str]:
    """Best-effort reverse lookup: did:key → ENS name from records / fixture."""
    if not isinstance(did, str) or not did.strip():
        return None
    target = did.strip()
    if records is not None:
        for rec in records:
            if not isinstance(rec, Mapping):
                continue
            if rec.get("did") == target:
                ens = (rec.get("ens_name") or rec.get("name") or "").strip()
                if ens:
                    return ens
                handle = (rec.get("handle") or "").strip()
                if handle and is_explicit_ens_name(handle):
                    return handle
    index: Optional[dict[str, dict[str, Any]]] = None
    if fixture is not None:
        index = _index_fixture(fixture)
    else:
        path = fixture_path
        if path is None and use_env_fixture:
            envp = os.environ.get(FIXTURE_ENV, "").strip()
            if envp:
                path = envp
        if path:
            try:
                index = load_ens_fixture(path)
            except EnsRegistryError:
                index = None
    if index:
        seen: set[int] = set()
        for rec in index.values():
            mid = id(rec)
            if mid in seen:
                continue
            seen.add(mid)
            if rec.get("did") == target:
                ens = (rec.get("name") or rec.get("ens_name") or "").strip()
                if ens:
                    return ens
    return None


def format_ens_discover_text(result: Mapping[str, Any]) -> str:
    """Human-readable ENS discover / resolve block for CLI output."""
    name = result.get("name") or ""
    if not result.get("match"):
        return f"NO MATCH: {name} has no SisoulEnsRegistry record."
    lines = [
        f"{name}",
        f"  node:     {result.get('node')}",
        f"  did:      {result.get('did')}",
        f"  endpoint: {result.get('endpoint') or '(none)'}",
    ]
    if result.get("owner"):
        lines.append(f"  owner:    {result.get('owner')}")
    return "\n".join(lines)


__all__ = [
    "FIXTURE_ENV",
    "REGISTRY_ENV",
    "SISOUL_ENS_ROOT",
    "EnsIdentity",
    "EnsRegistryError",
    "RegistryNotDeployedError",
    "looks_like_ens_name",
    "is_explicit_ens_name",
    "preferred_display_name",
    "ens_node",
    "load_ens_fixture",
    "fixture_available",
    "registry_configured",
    "ens_lookup_available",
    "resolve_ens_identity",
    "discover_ens",
    "ens_name_for_did",
    "format_ens_discover_text",
    "namehash",
    "normalize_ens_name",
]
