"""
Low-level HTTP client for the Binance Futures Testnet API.

Handles:
  - HMAC-SHA256 request signing
  - Timestamp injection and server-time sync
  - Standardised error extraction from Binance error responses
"""

from __future__ import annotations

import hashlib
import hmac
import time
from typing import Any
from urllib.parse import urlencode

import httpx

from bot.config import API_KEY, SECRET_KEY, BASE_URL, get_logger

log = get_logger("bot.client")


# ---------------------------------------------------------------------------
# Exceptions
# ---------------------------------------------------------------------------
class BinanceAPIError(Exception):
    """Raised when the Binance API returns a non-2xx response."""

    def __init__(self, status_code: int, code: int, msg: str) -> None:
        self.status_code = status_code
        self.code = code
        self.msg = msg
        super().__init__(f"HTTP {status_code} — Binance error {code}: {msg}")


class ConfigurationError(Exception):
    """Raised when API credentials are missing or empty."""


# ---------------------------------------------------------------------------
# Client
# ---------------------------------------------------------------------------
class BinanceClient:
    """Thin wrapper around the Binance Futures Testnet REST API."""

    def __init__(self) -> None:
        if not API_KEY or not SECRET_KEY:
            raise ConfigurationError(
                "API_KEY and SECRET_KEY must be set in .env (or as env vars)."
            )
        self._api_key = API_KEY
        self._secret = SECRET_KEY
        self._base = BASE_URL.rstrip("/")
        self._http = httpx.Client(
            base_url=self._base,
            headers={"X-MBX-APIKEY": self._api_key},
            timeout=10.0,
        )
        self._time_offset: int = 0   # ms offset between local and server
        self._sync_server_time()

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------
    def _sync_server_time(self) -> None:
        """Fetch server time and compute clock offset to avoid timestamp
        rejection (Binance enforces a ±1 s window by default)."""
        try:
            resp = self._http.get("/fapi/v1/time")
            resp.raise_for_status()
            server_ts = resp.json()["serverTime"]
            local_ts = int(time.time() * 1000)
            self._time_offset = server_ts - local_ts
            log.debug("Server-time offset: %d ms", self._time_offset)
        except Exception as exc:
            log.warning("Could not sync server time (%s); using local clock", exc)
            self._time_offset = 0

    def _sign(self, params: dict[str, Any]) -> dict[str, Any]:
        """Inject timestamp and compute HMAC-SHA256 signature."""
        params["timestamp"] = int(time.time() * 1000) + self._time_offset
        params["recvWindow"] = 5000
        query = urlencode(params)
        signature = hmac.new(
            self._secret.encode(), query.encode(), hashlib.sha256
        ).hexdigest()
        params["signature"] = signature
        return params

    @staticmethod
    def _raise_on_error(resp: httpx.Response) -> None:
        """Parse Binance-style JSON error body and raise."""
        if resp.is_success:
            return
        try:
            body = resp.json()
            code = body.get("code", -1)
            msg = body.get("msg", resp.text)
        except Exception:
            code, msg = -1, resp.text
        raise BinanceAPIError(resp.status_code, code, msg)

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------
    def get_exchange_info(self, symbol: str | None = None) -> dict:
        """Return exchange information (filters, tick sizes, etc.)."""
        params: dict[str, Any] = {}
        if symbol:
            params["symbol"] = symbol
        resp = self._http.get("/fapi/v1/exchangeInfo", params=params)
        self._raise_on_error(resp)
        return resp.json()

    def get_ticker_price(self, symbol: str) -> dict:
        """Return the latest mark price for *symbol*."""
        resp = self._http.get("/fapi/v2/ticker/price", params={"symbol": symbol})
        self._raise_on_error(resp)
        return resp.json()

    def place_order(self, **params: Any) -> dict:
        """
        Place a new order on the Futures Testnet.

        Required keys in *params* depend on the order type:
          - MARKET : symbol, side, type, quantity
          - LIMIT  : symbol, side, type, quantity, price, timeInForce
          - STOP   : symbol, side, type, quantity, price, stopPrice, timeInForce
        """
        signed = self._sign(dict(params))
        log.debug("POST /fapi/v1/order — params: %s", {
            k: v for k, v in signed.items() if k != "signature"
        })
        resp = self._http.post("/fapi/v1/order", params=signed)
        log.debug("Response %d: %s", resp.status_code, resp.text)
        self._raise_on_error(resp)
        return resp.json()

    def close(self) -> None:
        """Shut down the underlying HTTP client."""
        self._http.close()
