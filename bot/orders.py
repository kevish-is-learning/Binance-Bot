"""
Order service — the bridge between validated user input and the API client.

Each public function here:
  1. Builds the parameter dict for a specific order type
  2. Delegates to BinanceClient.place_order()
  3. Returns the raw API response dict
"""

from __future__ import annotations

from typing import Any

from bot.client import BinanceClient
from bot.config import get_logger

log = get_logger("bot.orders")


def place_market_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float,
) -> dict[str, Any]:
    """Place a MARKET order (executes immediately at the current price)."""
    log.info(
        "Placing MARKET %s order: %s × %.4f",
        side, symbol, quantity,
    )
    return client.place_order(
        symbol=symbol,
        side=side,
        type="MARKET",
        quantity=quantity,
    )


def place_limit_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
) -> dict[str, Any]:
    """Place a GTC LIMIT order at the specified price."""
    log.info(
        "Placing LIMIT %s order: %s × %.4f @ %.2f",
        side, symbol, quantity, price,
    )
    return client.place_order(
        symbol=symbol,
        side=side,
        type="LIMIT",
        quantity=quantity,
        price=price,
        timeInForce="GTC",
    )


def place_stop_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
    stop_price: float,
) -> dict[str, Any]:
    """Place a STOP order (triggers at *stop_price*, then fills at *price*)."""
    log.info(
        "Placing STOP %s order: %s × %.4f @ %.2f (trigger %.2f)",
        side, symbol, quantity, price, stop_price,
    )
    return client.place_order(
        symbol=symbol,
        side=side,
        type="STOP",
        quantity=quantity,
        price=price,
        stopPrice=stop_price,
        timeInForce="GTC",
    )
