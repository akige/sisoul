"""`sisoul ens` — resolve / register agent identity on Ethereum Sepolia.

Name → EIP-137 namehash → SisoulEnsRegistry.resolve → did:key + endpoint.

`register` is dry-run only in this round (no wallet, no broadcast). The
contract has not been deployed to Sepolia yet.
"""
from __future__ import annotations

import json
import os
from typing import Optional

import typer

from sisoul.identity.did import SISOUL_ENS_ROOT
from sisoul.onchain.ens import (
    ETHEREUM_SEPOLIA_CHAIN_ID,
    EnsRegistryError,
    RegistryNotDeployedError,
    WrongChainError,
    namehash as ens_namehash,
    normalize_ens_name,
    register_agent,
    resolve_name,
)

ens_app = typer.Typer(
    help="Resolve / register agent identity via SisoulEnsRegistry on Ethereum Sepolia."
)

DEFAULT_NETWORK = os.environ.get("SISOUL_ENS_NETWORK", "sepolia")


@ens_app.command("resolve")
def cmd_resolve(
    name: str = typer.Argument(..., help="ENS name or handle (alice → alice.sisoul.eth)"),
    network: str = typer.Option(DEFAULT_NETWORK, "--network", help="sepolia (Ethereum Sepolia, 11155111)"),
    rpc_url: Optional[str] = typer.Option(None, "--rpc", help="Sepolia RPC URL (default: SISOUL_SEPOLIA_RPC)"),
    registry: Optional[str] = typer.Option(None, "--registry", help="SisoulEnsRegistry address"),
    json_output: bool = typer.Option(False, "--json", "-j"),
) -> None:
    """Resolve a name to did:key + endpoint via the Sepolia registry."""
    try:
        record = resolve_name(name, network=network, rpc_url=rpc_url, registry=registry)
    except (WrongChainError, RegistryNotDeployedError, EnsRegistryError) as e:
        typer.echo(f"ERROR: {e}", err=True)
        raise typer.Exit(code=2)
    ens_name = normalize_ens_name(name)
    node = ens_namehash(ens_name)
    if record is None:
        if json_output:
            typer.echo(json.dumps({"name": ens_name, "node": node, "match": False}))
        else:
            typer.echo(f"NO MATCH: {ens_name} (node {node}) has no SisoulEnsRegistry record.")
        raise typer.Exit(code=1)
    if json_output:
        typer.echo(
            json.dumps(
                {
                    "name": record.name,
                    "node": record.node,
                    "did": record.did,
                    "endpoint": record.endpoint,
                    "owner": record.owner,
                    "chain_id": record.chain_id,
                    "registry": record.registry,
                },
                indent=2,
            )
        )
        return
    typer.echo(f"{record.name}")
    typer.echo(f"  node:     {record.node}")
    typer.echo(f"  did:      {record.did}")
    typer.echo(f"  endpoint: {record.endpoint}")
    if record.owner:
        typer.echo(f"  owner:    {record.owner}")


@ens_app.command("namehash")
def cmd_namehash(
    name: str = typer.Argument(..., help="ENS name or handle (alice → alice.sisoul.eth)"),
    json_output: bool = typer.Option(False, "--json", "-j"),
) -> None:
    """Print the EIP-137 namehash (keccak256) of a name. Offline, no RPC."""
    try:
        ens_name = normalize_ens_name(name)
    except EnsRegistryError as e:
        typer.echo(f"ERROR: {e}", err=True)
        raise typer.Exit(code=2)
    node = ens_namehash(ens_name)
    if json_output:
        typer.echo(json.dumps({"name": ens_name, "node": node, "root": SISOUL_ENS_ROOT}))
        return
    typer.echo(f"{ens_name}")
    typer.echo(f"  namehash: {node}")


@ens_app.command("register")
def cmd_register(
    name: str = typer.Argument(..., help="ENS name or handle (alice → alice.sisoul.eth)"),
    did: Optional[str] = typer.Option(None, "--did", help="did:key to store (default: local did:key)"),
    endpoint: str = typer.Option("", "--endpoint", help="agent endpoint (multiaddr, URL, ...)"),
    network: str = typer.Option(DEFAULT_NETWORK, "--network", help="sepolia (Ethereum Sepolia, 11155111)"),
    on_chain: bool = typer.Option(False, "--on-chain", help="refused until the registry is deployed"),
) -> None:
    """Preview a registry write. Default is dry-run; this round never broadcasts."""
    if not did:
        try:
            from sisoul.cli_commands.chat import _resolve_local_did

            did = _resolve_local_did()
        except Exception as e:  # noqa: BLE001
            typer.echo(f"ERROR: cannot resolve your did:key (pass --did or run `sisoul init`): {e}", err=True)
            raise typer.Exit(code=1)
    try:
        res = register_agent(name, did, endpoint, network=network, dry_run=not on_chain)
    except (WrongChainError, EnsRegistryError) as e:
        typer.echo(f"ERROR: {e}", err=True)
        raise typer.Exit(code=2)
    typer.echo(f"[dry-run] would register {res['name']} -> {res['did']}")
    typer.echo(f"  node:      {res['node']}")
    typer.echo(f"  endpoint:  {res['endpoint'] or '(empty)'}")
    typer.echo(f"  network:   {res['network']} (chain_id {res['chain_id']}; Ethereum Sepolia is {ETHEREUM_SEPOLIA_CHAIN_ID})")
    typer.echo(f"  pay from:  {res['evm_address']}  ({res['evm_derivation']})")
    if res["registry_deployed"]:
        typer.echo(f"  registry:  {res['registry']}")
    else:
        typer.echo("  registry:  not deployed yet (contracts/DEPLOYMENTS.md placeholder)")
        typer.echo("  No transaction was sent.")
