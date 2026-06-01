"""
Binance Futures Testnet API client.

Handles HMAC-SHA256 request signing, HTTP communication, and error handling.
All requests and responses are logged for debugging.
"""

import hashlib
import hmac
import logging
import time
from typing import Any, Optional
from urllib.parse import urlencode

import requests

logger = logging.getLogger(__name__)


class BinanceAPIError(Exception):
    """Raised when the Binance API returns a non-2xx response."""

    def __init__(self, status_code: int, code: int, message: str):
        self.status_code = status_code
        self.code = code
        self.message = message
        super().__init__(f"Binance API Error [{status_code}] (code {code}): {message}")


class BinanceClient:
    """
    Low-level client for the Binance Futures Testnet REST API.

    Usage:
        client = BinanceClient(api_key="...", api_secret="...")
        response = client.place_order(
            symbol="BTCUSDT",
            side="BUY",
            order_type="MARKET",
            quantity=0.001,
        )
    """

    BASE_URL = "https://testnet.binancefuture.com"

    def __init__(self, api_key: str, api_secret: str, timeout: int = 10):
        if not api_key or not api_secret:
            raise ValueError(
                "API key and secret are required. "
                "Set BINANCE_API_KEY and BINANCE_API_SECRET in your .env file."
            )
        self._api_key = api_key
        self._api_secret = api_secret
        self._timeout = timeout
        self._session = requests.Session()
        self._session.headers.update({
            "X-MBX-APIKEY": self._api_key,
            "Content-Type": "application/x-www-form-urlencoded",
        })
        logger.info("BinanceClient initialized (testnet)")

    # ── Public helpers ────────────────────────────────────────────────

    def get_server_time(self) -> int:
        """Fetch server timestamp (ms) – useful for clock-sync checks."""
        data = self._request("GET", "/fapi/v1/time")
        return data["serverTime"]

    def get_exchange_info(self) -> dict:
        """Return exchange info (symbols, filters, etc.)."""
        return self._request("GET", "/fapi/v1/exchangeInfo")

    # ── Order placement ───────────────────────────────────────────────

    def place_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        stop_price: Optional[float] = None,
        time_in_force: Optional[str] = None,
    ) -> dict:
        """
        Place an order on Binance Futures Testnet.

        Args:
            symbol:       Trading pair (e.g. BTCUSDT)
            side:         BUY or SELL
            order_type:   MARKET, LIMIT, or STOP (mapped from STOP_LIMIT)
            quantity:     Order quantity
            price:        Limit price (required for LIMIT / STOP)
            stop_price:   Stop trigger price (required for STOP)
            time_in_force: GTC, IOC, FOK (default GTC for limit orders)

        Returns:
            Order response dict from Binance.

        Raises:
            BinanceAPIError: on API-level errors.
        """
        # Binance API uses "STOP" for stop-limit orders on futures
        api_type = "STOP" if order_type == "STOP_LIMIT" else order_type

        params: dict[str, Any] = {
            "symbol": symbol,
            "side": side,
            "type": api_type,
            "quantity": quantity,
        }

        if api_type in ("LIMIT", "STOP"):
            params["price"] = price
            params["timeInForce"] = time_in_force or "GTC"

        if api_type == "STOP" and stop_price is not None:
            params["stopPrice"] = stop_price

        logger.info("Placing %s %s order: %s %s @ %s", side, api_type, quantity, symbol, price or "MARKET")
        logger.debug("Order params: %s", params)

        response = self._signed_request("POST", "/fapi/v1/order", params)
        logger.info("Order placed successfully: orderId=%s", response.get("orderId"))
        logger.debug("Full order response: %s", response)
        return response

    # ── Internal helpers ──────────────────────────────────────────────

    def _generate_signature(self, query_string: str) -> str:
        """Generate HMAC-SHA256 signature for the given query string."""
        return hmac.new(
            self._api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256,
        ).hexdigest()

    def _request(self, method: str, path: str, params: Optional[dict] = None) -> dict:
        """Send an unsigned request."""
        url = f"{self.BASE_URL}{path}"
        logger.debug("Request: %s %s params=%s", method, url, params)

        try:
            resp = self._session.request(method, url, params=params, timeout=self._timeout)
        except requests.exceptions.ConnectionError as exc:
            logger.error("Network error: %s", exc)
            raise ConnectionError(f"Failed to connect to Binance API: {exc}") from exc
        except requests.exceptions.Timeout as exc:
            logger.error("Request timed out: %s", exc)
            raise TimeoutError(f"Binance API request timed out: {exc}") from exc
        except requests.exceptions.RequestException as exc:
            logger.error("Request failed: %s", exc)
            raise RuntimeError(f"Unexpected request error: {exc}") from exc

        return self._handle_response(resp)

    def _signed_request(self, method: str, path: str, params: Optional[dict] = None) -> dict:
        """Send a signed (authenticated) request."""
        params = params or {}
        params["timestamp"] = int(time.time() * 1000)
        params["recvWindow"] = 5000

        query_string = urlencode(params)
        params["signature"] = self._generate_signature(query_string)

        url = f"{self.BASE_URL}{path}"
        logger.debug("Signed request: %s %s params=%s", method, url, params)

        try:
            if method == "POST":
                resp = self._session.post(url, data=params, timeout=self._timeout)
            else:
                resp = self._session.request(method, url, params=params, timeout=self._timeout)
        except requests.exceptions.ConnectionError as exc:
            logger.error("Network error: %s", exc)
            raise ConnectionError(f"Failed to connect to Binance API: {exc}") from exc
        except requests.exceptions.Timeout as exc:
            logger.error("Request timed out: %s", exc)
            raise TimeoutError(f"Binance API request timed out: {exc}") from exc
        except requests.exceptions.RequestException as exc:
            logger.error("Request failed: %s", exc)
            raise RuntimeError(f"Unexpected request error: {exc}") from exc

        return self._handle_response(resp)

    def _handle_response(self, response: requests.Response) -> dict:
        """Parse JSON response and raise on API errors."""
        logger.debug("Response [%d]: %s", response.status_code, response.text[:500])

        try:
            data = response.json()
        except ValueError:
            logger.error("Failed to parse JSON response: %s", response.text[:200])
            raise RuntimeError(f"Invalid JSON from Binance API: {response.text[:200]}")

        if response.status_code >= 400:
            code = data.get("code", -1)
            msg = data.get("msg", "Unknown error")
            logger.error("API error [%d] code=%d: %s", response.status_code, code, msg)
            raise BinanceAPIError(response.status_code, code, msg)

        return data
