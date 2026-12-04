"""`sisoul uniswap` — Uniswap Trading API helpers (quote-only)."""
from __future__ import annotations

import json
from typing import Optional

import typer

from sisoul.onchain.uniswap_trading import (
    MAINNET_USDC,
    MAINNET_WETH,
    MissingApiKeyError,
    QuoteRequestError,
    UniswapTradingError,
    build_quote_request,
    refuse_order,
    request_quote,
)

uniswap_app = typer.Typer(
    help="Uniswap Trading API (quote-only; no /order, no broadcast)."
)


@uniswap_app.command("quote")
def cmd_quote(
    token_in: str = typer.Option(MAINNET_WETH, "--token-in", help="Input token address"),
    token_out: str = typer.Option(MAINNET_USDC, "--token-out", help="Output token address"),
    amount: str = typer.Option(
        "10000000000000000",
        "--amount",
        help="Exact input amount in base units (default 0.01 WETH wei)",
    ),
    swapper: str = typer.Option(
        "0xD1770c9900A70486ff3F49e113fCFB381fae83B7",
        "--swapper",
        help="Swapper wallet address (quote field only; no spend)",
    ),
    token_in_chain_id: int = typer.Option(1, "--token-in-chain-id"),
    token_out_chain_id: int = typer.Option(1, "--token-out-chain-id"),
    slippage: float = typer.Option(0.5, "--slippage", help="Slippage tolerance percent"),
    json_output: bool = typer.Option(False, "--json", "-j"),
) -> None:
    """Read-only ``POST /v1/quote``. Requires ``UNISWAP_API_KEY`` in the environment."""
    body = build_quote_request(
        token_in=token_in,
        token_out=token_out,
        amount=amount,
        swapper=swapper,
        token_in_chain_id=token_in_chain_id,
        token_out_chain_id=token_out_chain_id,
        slippage_tolerance=slippage,
    )
    try:
        result = request_quote(body)
    except MissingApiKeyError as e:
        typer.echo(f"ERROR: {e}", err=True)
        raise typer.Exit(code=2)
    except QuoteRequestError as e:
        typer.echo(f"ERROR: {e}", err=True)
        if e.status is not None:
            typer.echo(f"  http_status: {e.status}", err=True)
        if isinstance(e.body, dict):
            for k in ("detail", "title", "message", "errorCode", "errorCodeString"):
                if k in e.body:
                    typer.echo(f"  {k}: {e.body[k]}", err=True)
        raise typer.Exit(code=2)
    except UniswapTradingError as e:
        typer.echo(f"ERROR: {e}", err=True)
        raise typer.Exit(code=2)

    public = result.to_public_dict()
    if json_output:
        typer.echo(json.dumps(public, indent=2))
        return
    typer.echo("Uniswap Trading API quote (read-only; no /order)")
    typer.echo(f"  http:     {result.http_status}")
    typer.echo(f"  routing:  {result.routing}")
    typer.echo(f"  chain:    {result.chain_id}")
    typer.echo(f"  in:       {result.input_amount} {result.input_token}")
    typer.echo(f"  out:      {result.output_amount} {result.output_token}")
    if result.output_minimum_amount:
        typer.echo(f"  out_min:  {result.output_minimum_amount}")
    if result.gas_fee_usd:
        typer.echo(f"  gas_usd:  {result.gas_fee_usd}")
    if result.route_string:
        typer.echo(f"  route:    {result.route_string}")
    if result.request_id:
        typer.echo(f"  request:  {result.request_id}")
    typer.echo("  note:     quote only — no order, no signature, no broadcast")


@uniswap_app.command("order")
def cmd_order() -> None:
    """Hard-refused. Spending paths are not enabled."""
    try:
        refuse_order()
    except UniswapTradingError as e:
        typer.echo(f"ERROR: {e}", err=True)
        raise typer.Exit(code=2)
