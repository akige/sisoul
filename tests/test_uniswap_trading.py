"""Tests for quote-only Uniswap Trading API client (no real key, no network)."""
from __future__ import annotations

import io
import json
from typing import Any

import pytest
from typer.testing import CliRunner

from sisoul.cli import app
from sisoul.onchain import uniswap_trading as ut


runner = CliRunner()


class _FakeResp:
    def __init__(self, status: int, payload: dict[str, Any]):
        self.status = status
        self._payload = payload

    def read(self) -> bytes:
        return json.dumps(self._payload).encode("utf-8")

    def getcode(self) -> int:
        return self.status

    def __enter__(self):
        return self

    def __exit__(self, *a):
        return False


def test_load_api_key_missing():
    with pytest.raises(ut.MissingApiKeyError):
        ut.load_api_key(env={})


def test_load_api_key_ok():
    assert ut.load_api_key(env={ut.API_ENV: "test-key-not-real"}) == "test-key-not-real"


def test_build_quote_request_required_fields():
    body = ut.build_quote_request(
        token_in=ut.MAINNET_WETH,
        token_out=ut.MAINNET_USDC,
        amount="10000000000000000",
        swapper="0xD1770c9900A70486ff3F49e113fCFB381fae83B7",
    )
    for k in ("type", "amount", "tokenInChainId", "tokenOutChainId", "tokenIn", "tokenOut", "swapper"):
        assert k in body


def test_request_quote_success(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv(ut.API_ENV, "test-key-not-real")
    captured: dict[str, Any] = {}

    def fake_open(req, timeout=60.0):
        captured["url"] = req.full_url
        captured["method"] = req.get_method()
        captured["has_api_key_header"] = bool(req.headers.get("X-api-key") or req.headers.get("x-api-key"))
        # Header names may be title-cased by urllib
        headers = {k.lower(): v for k, v in req.headers.items()}
        captured["headers"] = headers
        body = json.loads(req.data.decode("utf-8"))
        captured["body"] = body
        payload = {
            "routing": "CLASSIC",
            "requestId": "req-test",
            "quote": {
                "chainId": 1,
                "tradeType": "EXACT_INPUT",
                "input": {"token": body["tokenIn"], "amount": body["amount"]},
                "output": {
                    "token": body["tokenOut"],
                    "amount": "15723053",
                    "minimumAmount": "15644437",
                    "recipient": body["swapper"],
                },
                "gasFeeUSD": "0.03",
                "gasUseEstimate": "190053",
                "priceImpact": 0.01,
                "routeString": "[v3] test",
            },
        }
        return _FakeResp(200, payload)

    body = ut.build_quote_request(
        token_in=ut.MAINNET_WETH,
        token_out=ut.MAINNET_USDC,
        amount="10000000000000000",
        swapper="0xD1770c9900A70486ff3F49e113fCFB381fae83B7",
    )
    result = ut.request_quote(body, opener=fake_open)
    assert result.http_status == 200
    assert result.routing == "CLASSIC"
    assert result.output_amount == "15723053"
    assert captured["url"] == ut.QUOTE_URL
    assert captured["method"] == "POST"
    assert captured["headers"].get("x-api-key") == "test-key-not-real"
    assert "x-agent-info" in captured["headers"]


def test_request_quote_http_error(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setenv(ut.API_ENV, "test-key-not-real")

    import urllib.error

    def fake_open(req, timeout=60.0):
        raise urllib.error.HTTPError(
            ut.QUOTE_URL, 401, "Unauthorized", hdrs=None, fp=io.BytesIO(b'{"detail":"unauthorized"}')
        )

    with pytest.raises(ut.QuoteRequestError) as ei:
        ut.request_quote(
            ut.build_quote_request(
                token_in=ut.MAINNET_WETH,
                token_out=ut.MAINNET_USDC,
                amount="1",
                swapper="0xD1770c9900A70486ff3F49e113fCFB381fae83B7",
            ),
            opener=fake_open,
        )
    assert ei.value.status == 401


def test_refuse_order():
    with pytest.raises(ut.UniswapTradingError, match="quote-only"):
        ut.refuse_order()


def test_cli_order_refused():
    r = runner.invoke(app, ["uniswap", "order"])
    assert r.exit_code == 2
    assert "quote-only" in r.output.lower() or "quote-only" in (r.stderr or "").lower() or "refused" in (r.output + (r.stderr or "")).lower()


def test_cli_quote_missing_key(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.delenv(ut.API_ENV, raising=False)
    r = runner.invoke(app, ["uniswap", "quote", "--json"])
    assert r.exit_code == 2
