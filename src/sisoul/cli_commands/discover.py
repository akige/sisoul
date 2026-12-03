"""`sisoul discover` / `sisoul friend discover` — find peers by ENS name or directory."""
from __future__ import annotations
import json
import time
from typing import Optional

import typer

from sisoul.prekey_directory import discover_peers, PrekeyDirectoryError


discover_app = typer.Typer(help="Find sisoul peers by ENS name, username, or bio.")


@discover_app.command("discover")
def cmd_discover(
    filter_text: str = typer.Argument(
        "",
        help="ENS name (alice.sisoul.eth) or substring match against username / bio",
    ),
    limit: int = typer.Option(50, "--limit", "-n"),
    max_age_hours: float = typer.Option(
        168.0,
        "--max-age-hours",
        help="only show directory peers active within this window (default 7 days)",
    ),
    json_output: bool = typer.Option(False, "--json", "-j"),
) -> None:
    """Discover a peer by ENS name, or list peers from the prekey directory.

    ``sisoul discover alice.sisoul.eth`` resolves the name (EIP-137 namehash
    → SisoulEnsRegistry or a local ``SISOUL_ENS_FIXTURE``) to did:key + endpoint.
    Other queries still search the prekey directory (Telegram-style).
    """
    from sisoul.identity.ens_identity import (
        EnsRegistryError,
        RegistryNotDeployedError,
        discover_ens,
        ens_lookup_available,
        format_ens_discover_text,
        is_explicit_ens_name,
        looks_like_ens_name,
    )

    ens_result = None
    ens_error = None
    want_ens = bool(filter_text) and (
        is_explicit_ens_name(filter_text)
        or (looks_like_ens_name(filter_text) and ens_lookup_available())
    )
    if want_ens:
        try:
            ens_result = discover_ens(filter_text)
        except (RegistryNotDeployedError, EnsRegistryError) as e:
            ens_error = str(e)

    peers = []
    dir_error = None
    try:
        peers = discover_peers(filter_text, limit=limit, max_age_hours=max_age_hours)
    except PrekeyDirectoryError as e:
        dir_error = str(e)
        if ens_result is None and ens_error is None:
            typer.echo(f"ERROR: directory unreachable: {e}", err=True)
            raise typer.Exit(code=2)

    if json_output:
        payload = {
            "count": len(peers),
            "peers": peers,
        }
        if ens_result is not None:
            payload["ens"] = ens_result
        if ens_error:
            payload["ens_error"] = ens_error
        if dir_error:
            payload["directory_error"] = dir_error
        typer.echo(json.dumps(payload, indent=2))
        if ens_error and is_explicit_ens_name(filter_text) and ens_result is None:
            raise typer.Exit(code=2)
        return

    if ens_error:
        typer.echo(f"ERROR: {ens_error}", err=True)
        if is_explicit_ens_name(filter_text) and ens_result is None and not peers:
            raise typer.Exit(code=2)

    if ens_result is not None:
        typer.echo("Discovered via ENS:")
        typer.echo(format_ens_discover_text(ens_result))
        if ens_result.get("match") and ens_result.get("name"):
            typer.echo(f"Add: sisoul friend add {ens_result['name']}")
        typer.echo()

    if dir_error and ens_result is not None:
        typer.echo(f"(directory unreachable: {dir_error})")
        return

    if not peers:
        if ens_result is not None:
            return
        scope = f"matching {filter_text!r}" if filter_text else "online"
        typer.echo(f"(no peers {scope} in the last {max_age_hours:.0f}h)")
        return
    typer.echo(f"Discovered {len(peers)} peer(s):")
    typer.echo(f"{'name':<28}{'last-seen':<14}did")
    typer.echo("-" * 90)
    now = time.time()
    from sisoul.identity.ens_identity import preferred_display_name

    for p in peers:
        uname = ("@" + p["username"]) if p.get("username") else "(no name)"
        label = preferred_display_name(
            ens_name=p.get("ens_name") or p.get("ens"),
            handle=uname if uname != "(no name)" else None,
            did=p.get("did"),
        ) or uname
        age = p.get("age_seconds", now - p.get("last_seen", now))
        when = (
            f"{age/60:.0f}m ago"
            if age < 3600
            else (f"{age/3600:.0f}h ago" if age < 86400 else f"{age/86400:.1f}d ago")
        )
        did_short = p["did"][:50] + "..." if len(p.get("did") or "") > 50 else p.get("did", "")
        typer.echo(f"{label:<28}{when:<14}{did_short}")
        if p.get("bio"):
            typer.echo(f"  bio: {p['bio'][:80]}")
    typer.echo()
    typer.echo("Add any of them: sisoul friend add @<username>  (or sisoul friend add <name>.sisoul.eth)")
    typer.echo("Send a message:  sisoul chat send @<username> 'hi'")
