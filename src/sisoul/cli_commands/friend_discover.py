"""sisoul friend-discover · ENS name lookup + optional mDNS scan."""
from __future__ import annotations
import json
import os
from pathlib import Path
from typing import Optional

import typer


def cli_friend_discover(
    name: Optional[str] = typer.Argument(
        None,
        help="ENS name (alice.sisoul.eth) to resolve; omit to only scan LAN",
    ),
    timeout: float = typer.Option(5.0, "--timeout", "-t", help="mDNS scan timeout (sec)"),
    json_output: bool = typer.Option(False, "--json", "-j"),
    save_petname: bool = typer.Option(
        False, "--save-petname",
        help="prompt to save petname for each discovered LAN friend"
    ),
    scan_lan: bool = typer.Option(
        False, "--lan",
        help="also scan LAN via mDNS (default when no ENS name is given)",
    ),
) -> None:
    """Resolve a friend by ENS name, or scan LAN for sisoul peers via mDNS."""
    ens_result = None
    ens_error = None
    if name:
        from sisoul.identity.ens_identity import (
            EnsRegistryError,
            RegistryNotDeployedError,
            discover_ens,
            format_ens_discover_text,
        )

        try:
            ens_result = discover_ens(name)
        except (RegistryNotDeployedError, EnsRegistryError) as e:
            ens_error = str(e)
            if not scan_lan:
                typer.echo(f"ERROR: {e}", err=True)
                raise typer.Exit(code=2)
        else:
            if not scan_lan:
                if json_output:
                    typer.echo(json.dumps({"ens": ens_result}, ensure_ascii=False, indent=2))
                    return
                typer.echo("Discovered via ENS:")
                typer.echo(format_ens_discover_text(ens_result))
                if ens_result.get("match") and ens_result.get("name"):
                    typer.echo(f"Add: sisoul friend add {ens_result['name']}")
                if not ens_result.get("match"):
                    raise typer.Exit(code=1)
                return

    want_lan = scan_lan or not name
    if not want_lan:
        return

    try:
        from sisoul.friend.mdns import ZEROCONF_AVAILABLE, scan
    except ImportError:
        typer.echo("ERROR: mDNS module not available", err=True)
        raise typer.Exit(code=1)

    if not ZEROCONF_AVAILABLE:
        typer.echo("ERROR: zeroconf package not installed (pip install zeroconf)", err=True)
        raise typer.Exit(code=1)

    # Load own did to filter self
    vault = Path(os.environ.get("SISOUL_VAULT", "~/.sisoul")).expanduser()
    own_did = None
    did_file = vault / "did_key.json"
    if did_file.exists():
        try:
            own_did = json.loads(did_file.read_text()).get("did")
        except Exception:
            pass

    # Load petnames
    petnames: dict[str, str] = {}
    pet_file = vault / "petnames.json"
    if pet_file.exists():
        try:
            petnames = json.loads(pet_file.read_text())
        except Exception:
            pass

    typer.echo(f"\n  Scanning LAN for sisoul peers... ({timeout}s)\n")
    peers = scan(timeout=timeout, own_did_key=own_did)

    if ens_error:
        typer.echo(f"ERROR: {ens_error}", err=True)
    if ens_result is not None:
        from sisoul.identity.ens_identity import format_ens_discover_text

        typer.echo("Discovered via ENS:")
        typer.echo(format_ens_discover_text(ens_result))
        typer.echo("")

    if not peers:
        typer.echo("  (no sisoul peers found on LAN)\n")
        if json_output:
            payload: dict = {"peers": []}
            if ens_result is not None:
                payload["ens"] = ens_result
            if ens_error:
                payload["ens_error"] = ens_error
            typer.echo(json.dumps(payload, ensure_ascii=False, indent=2))
        return

    from sisoul.identity.ens_identity import ens_name_for_did, preferred_display_name

    # Enrich with petname / ENS status
    enriched = []
    for p in peers:
        did = p.get("did_key", "")
        ens = p.get("ens_name") or ens_name_for_did(did)
        enriched.append({
            **p,
            "ens_name": ens,
            "petname_saved": petnames.get(did),
            "is_friend": did in petnames,
            "display_name": preferred_display_name(
                ens_name=ens,
                petname=petnames.get(did) or p.get("petname_hint"),
                did=did,
            ),
        })

    if json_output:
        payload = {"peers": enriched}
        if ens_result is not None:
            payload["ens"] = ens_result
        if ens_error:
            payload["ens_error"] = ens_error
        typer.echo(json.dumps(payload, ensure_ascii=False, indent=2))
        return

    typer.echo(f"  Found {len(enriched)} peer(s):\n")
    for p in enriched:
        marker = "★" if p["is_friend"] else " "
        nick = p.get("display_name") or p["petname_saved"] or p.get("petname_hint", "?")
        did_short = (p["did_key"][:16] + "…" + p["did_key"][-4:]) if p["did_key"] else "?"
        typer.echo(f"  {marker} {nick:28} {did_short}  @ {p.get('hostname', '?')}")
    typer.echo("")
    typer.echo("  ★ = already in your petnames (added friend)")
    typer.echo("    no star = LAN peer, not yet added")
    typer.echo("")

    if save_petname:
        from sisoul.friend.petname import PetnameStore
        store = PetnameStore().load()
        for p in enriched:
            if p["is_friend"]:
                continue
            did = p["did_key"]
            hint = p.get("display_name") or p.get("petname_hint", "")
            answer = typer.prompt(f"  Save petname for {did[:16]}… (hint: '{hint}') [empty to skip]", default="")
            if answer:
                store.set(did, answer)
                typer.echo(f"    → saved: {did[:16]}… = {answer}")
