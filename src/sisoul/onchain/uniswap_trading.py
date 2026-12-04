"""Uniswap Trading API — quote-only client (ETHGlobal Agentic Markets).

Reads ``UNISWAP_API_KEY`` from the environment and calls
``POST https://trade-api.gateway.uniswap.org/v1/quote``.

This module intentionally has **no** ``/order``, signing, broadcast, or
wallet helpers. Callers that need a spend path must get an explicit human
confirmation first and live outside this file.
"""
from __future__ import annotations

import json
import os
import urllib.error
import urllib.request
from dataclasses import asdict, dataclass
from typing import Any, Mapping, MutableMapping, Optional

API_ENV = "UNISWAP_API_KEY"
QUOTE_URL = "https://trade-api.gateway.uniswap.org/v1/quote"
DEFAULT_AGENT_INFO = {
    "decision_origin": "human_mediated",
    "integration_name": "sisoul",
    "version": "0.1.0",
}

# Well-known Ethereum mainnet addresses for docs / demos (not secrets).
MAINNET_WETH = "0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2"
MAINNET_USDC = "0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48"
NATIVE_ETH = "0x0000000000000000000000000000000000000000"


class UniswapTradingError(Exception):
    """Base error for the Trading API client."""


class MissingApiKeyError(UniswapTradingError):
    """``UNISWAP_API_KEY`` is unset or empty."""


class QuoteRequestError(UniswapTradingError):
    """Non-2xx or transport failure on ``/quote``."""

    def __init__(self, message: str, *, status: Optional[int] = None, body: Any = None):
        super().__init__(message)
        self.status = status
        self.body = body


@dataclass(frozen=True)
class QuoteResult:
    """Public fields from a successful ``/quote`` response."""

    http_status: int
    routing: str
    request_id: Optional[str]
    chain_id: Optional[int]
    trade_type: Optional[str]
    input_token: Optional[str]
    input_amount: Optional[str]
    output_token: Optional[str]
    output_amount: Optional[str]
    output_minimum_amount: Optional[str]
    gas_fee_usd: Optional[str]
    gas_use_estimate: Optional[str]
    price_impact: Any
    route_string: Optional[str]
    raw: Mapping[str, Any]

    def to_public_dict(self) -> dict[str, Any]:
        d = asdict(self)
        # Drop the full raw payload from the default public view; callers that
        # need it can use ``.raw`` directly.
        d.pop("raw", None)
        d["has_raw"] = True
        return d


def load_api_key(*, env: Optional[Mapping[str, str]] = None) -> str:
    """Return ``UNISWAP_API_KEY`` or raise ``MissingApiKeyError``.

    Never logs or echoes the value.
    """
    src = env if env is not None else os.environ
    key = (src.get(API_ENV) or "").strip()
    if not key:
        raise MissingApiKeyError(
            f"{API_ENV} is unset or empty. Export it in the process environment "
            f"(do not put the value in the repository)."
        )
    return key


def build_quote_request(
    *,
    token_in: str,
    token_out: str,
    amount: str,
    swapper: str,
    token_in_chain_id: int = 1,
    token_out_chain_id: int = 1,
    trade_type: str = "EXACT_INPUT",
    slippage_tolerance: float = 0.5,
) -> dict[str, Any]:
    """Build a ``QuoteRequest`` body matching the live OAS required fields."""
    return {
        "tokenIn": token_in,
        "tokenOut": token_out,
        "tokenInChainId": int(token_in_chain_id),
        "tokenOutChainId": int(token_out_chain_id),
        "type": trade_type,
        "amount": str(amount),
        "swapper": swapper,
        "slippageTolerance": float(slippage_tolerance),
    }


def _public_from_payload(status: int, payload: Mapping[str, Any]) -> QuoteResult:
    quote = payload.get("quote") if isinstance(payload.get("quote"), Mapping) else payload
    if not isinstance(quote, Mapping):
        quote = {}
    inp = quote.get("input") if isinstance(quote.get("input"), Mapping) else {}
    out = quote.get("output") if isinstance(quote.get("output"), Mapping) else {}
    return QuoteResult(
        http_status=status,
        routing=str(payload.get("routing") or ""),
        request_id=(payload.get("requestId") or quote.get("quoteId")),
        chain_id=quote.get("chainId"),
        trade_type=quote.get("tradeType"),
        input_token=inp.get("token"),
        input_amount=inp.get("amount"),
        output_token=out.get("token"),
        output_amount=out.get("amount"),
        output_minimum_amount=out.get("minimumAmount"),
        gas_fee_usd=quote.get("gasFeeUSD"),
        gas_use_estimate=str(quote.get("gasUseEstimate")) if quote.get("gasUseEstimate") is not None else None,
        price_impact=quote.get("priceImpact"),
        route_string=quote.get("routeString"),
        raw=dict(payload),
    )


def request_quote(
    body: Mapping[str, Any],
    *,
    api_key: Optional[str] = None,
    url: str = QUOTE_URL,
    timeout: float = 60.0,
    agent_info: Optional[Mapping[str, Any]] = None,
    opener: Any = None,
) -> QuoteResult:
    """POST ``/v1/quote``. Read-only. Does not call ``/order``.

    ``opener`` is an optional callable ``(Request, timeout=...) -> http response``
    used by tests to avoid the network.
    """
    key = api_key if api_key is not None else load_api_key()
    info = dict(agent_info) if agent_info is not None else dict(DEFAULT_AGENT_INFO)
    headers = {
        "Content-Type": "application/json",
        "Accept": "application/json",
        "x-api-key": key,
        "X-Agent-Info": json.dumps(info, separators=(",", ":")),
    }
    data = json.dumps(dict(body)).encode("utf-8")
    req = urllib.request.Request(url, data=data, method="POST", headers=headers)

    def _default_open(request: urllib.request.Request, timeout: float = 60.0):
        return urllib.request.urlopen(request, timeout=timeout)

    open_fn = opener or _default_open
    try:
        with open_fn(req, timeout=timeout) as resp:
            status = getattr(resp, "status", None) or resp.getcode()
            raw = resp.read().decode("utf-8")
            payload = json.loads(raw) if raw else {}
    except urllib.error.HTTPError as e:
        try:
            err_body = e.read().decode("utf-8", errors="replace")
            parsed: Any
            try:
                parsed = json.loads(err_body)
            except json.JSONDecodeError:
                parsed = {"detail": err_body[:400]}
        except Exception:
            parsed = None
        raise QuoteRequestError(
            f"Uniswap /quote HTTP {e.code}",
            status=e.code,
            body=parsed,
        ) from e
    except urllib.error.URLError as e:
        raise QuoteRequestError(f"Uniswap /quote transport error: {e}") from e

    if int(status) < 200 or int(status) >= 300:
        raise QuoteRequestError(
            f"Uniswap /quote HTTP {status}",
            status=int(status),
            body=payload,
        )
    if not isinstance(payload, MutableMapping):
        raise QuoteRequestError("Uniswap /quote returned a non-object JSON body", status=int(status), body=payload)
    return _public_from_payload(int(status), payload)


def refuse_order() -> None:
    """Hard refuse ``/order`` and any spend path from this module."""
    raise UniswapTradingError(
        "sisoul onchain.uniswap_trading is quote-only. /order, signing, and "
        "broadcast are refused until a human explicitly confirms a spend path."
    )


__all__ = [
    "API_ENV",
    "QUOTE_URL",
    "MAINNET_WETH",
    "MAINNET_USDC",
    "NATIVE_ETH",
    "UniswapTradingError",
    "MissingApiKeyError",
    "QuoteRequestError",
    "QuoteResult",
    "load_api_key",
    "build_quote_request",
    "request_quote",
    "refuse_order",
]
