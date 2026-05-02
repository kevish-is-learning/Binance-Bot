"""
Input validation helpers for CLI arguments.

These run *before* any network call so we can fail fast with a clear
message instead of sending invalid data to the API.
"""

from __future__ import annotations

from bot.config import get_logger

log = get_logger("bot.validators")

# ---------------------------------------------------------------------------
# Supported values
# ---------------------------------------------------------------------------
VALID_SIDES = ("BUY", "SELL")
VALID_ORDER_TYPES = ("MARKET", "LIMIT", "STOP")


# ---------------------------------------------------------------------------
# Public helpers
# ---------------------------------------------------------------------------
class ValidationError(Exception):
    """Raised when user-supplied input is invalid."""


def validate_symbol(symbol: str) -> str:
    """Normalise and sanity-check a trading pair symbol."""
    symbol = symbol.strip().upper()
    if len(symbol) < 2 or not symbol.isalnum():
        raise ValidationError(
            f"Invalid symbol '{symbol}' — must be alphanumeric (e.g. BTCUSDT)."
        )
    return symbol


def validate_side(side: str) -> str:
    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise ValidationError(
            f"Invalid side '{side}' — must be one of {VALID_SIDES}."
        )
    return side


def validate_order_type(order_type: str) -> str:
    order_type = order_type.strip().upper()
    if order_type not in VALID_ORDER_TYPES:
        raise ValidationError(
            f"Invalid order type '{order_type}' — must be one of {VALID_ORDER_TYPES}."
        )
    return order_type


def validate_quantity(quantity: float) -> float:
    if quantity <= 0:
        raise ValidationError("Quantity must be a positive number.")
    return quantity


def validate_price(price: float | None, order_type: str) -> float | None:
    """Ensure price is provided for LIMIT/STOP orders."""
    if order_type in ("LIMIT", "STOP") and (price is None or price <= 0):
        raise ValidationError(
            f"A positive price is required for {order_type} orders."
        )
    return price


def validate_stop_price(stop_price: float | None, order_type: str) -> float | None:
    """Ensure stop_price is provided for STOP orders."""
    if order_type == "STOP" and (stop_price is None or stop_price <= 0):
        raise ValidationError("A positive stop-price is required for STOP orders.")
    return stop_price
