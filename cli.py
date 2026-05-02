#!/usr/bin/env python3
"""
CLI entry-point for the Binance Futures Testnet trading bot.

Usage examples
--------------
  # Market buy
  python cli.py order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001

  # Limit sell
  python cli.py order --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 4200

  # Stop order (bonus)
  python cli.py order --symbol BTCUSDT --side SELL --type STOP --quantity 0.001 \\
                      --price 92000 --stop-price 92500

  # Check current price
  python cli.py price BTCUSDT
"""

from __future__ import annotations

import sys

import click
import httpx
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from bot.client import BinanceClient, BinanceAPIError, ConfigurationError
from bot.config import get_logger
from bot.orders import place_market_order, place_limit_order, place_stop_order
from bot.validators import (
    ValidationError,
    validate_symbol,
    validate_side,
    validate_order_type,
    validate_quantity,
    validate_price,
    validate_stop_price,
)

log = get_logger("cli")
console = Console()


# ── helpers ──────────────────────────────────────────────────────────
def _print_request_summary(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: float | None,
    stop_price: float | None,
) -> None:
    """Pretty-print the order request before sending it."""
    table = Table(
        title="Order Request",
        title_style="bold cyan",
        show_header=False,
        border_style="dim",
        pad_edge=False,
    )
    table.add_column("Field", style="bold")
    table.add_column("Value")
    table.add_row("Symbol", symbol)
    table.add_row("Side", f"[green]{side}[/green]" if side == "BUY" else f"[red]{side}[/red]")
    table.add_row("Type", order_type)
    table.add_row("Quantity", str(quantity))
    if price is not None:
        table.add_row("Price", str(price))
    if stop_price is not None:
        table.add_row("Stop Price", str(stop_price))
    console.print(table)


def _print_response(data: dict) -> None:
    """Pretty-print the API response."""
    table = Table(
        title="Order Response",
        title_style="bold green",
        show_header=False,
        border_style="dim",
        pad_edge=False,
    )
    table.add_column("Field", style="bold")
    table.add_column("Value")

    fields = [
        ("Order ID", "orderId"),
        ("Symbol", "symbol"),
        ("Side", "side"),
        ("Type", "type"),
        ("Status", "status"),
        ("Time In Force", "timeInForce"),
        ("Original Qty", "origQty"),
        ("Executed Qty", "executedQty"),
        ("Price", "price"),
        ("Avg Price", "avgPrice"),
        ("Stop Price", "stopPrice"),
        ("Working Type", "workingType"),
        ("Update Time", "updateTime"),
    ]
    for label, key in fields:
        value = data.get(key)
        if value is None:
            continue
        # Skip zero-value monetary fields (e.g. price "0.00" on MARKET orders)
        str_val = str(value)
        if key in ("price", "avgPrice", "stopPrice"):
            try:
                if float(str_val) == 0.0:
                    continue
            except ValueError:
                pass
        if str_val != "0":
            table.add_row(label, str_val)

    console.print(table)


# ── CLI group ────────────────────────────────────────────────────────
@click.group()
def cli() -> None:
    """Binance Futures Testnet — Trading Bot CLI."""


# ── price command ────────────────────────────────────────────────────
@cli.command()
@click.argument("symbol")
def price(symbol: str) -> None:
    """Fetch the latest price for SYMBOL (e.g. BTCUSDT)."""
    try:
        symbol = validate_symbol(symbol)
        client = BinanceClient()
        data = client.get_ticker_price(symbol)
        console.print(Panel(
            f"[bold]{data['symbol']}[/bold]  →  [cyan]{data['price']}[/cyan] USDT",
            title="Current Price",
            border_style="green",
        ))
        client.close()
    except (ValidationError, ConfigurationError) as exc:
        console.print(f"[red]✗ {exc}[/red]")
        log.error(str(exc))
        sys.exit(1)
    except BinanceAPIError as exc:
        console.print(f"[red]✗ API error: {exc}[/red]")
        log.error("API error: %s", exc)
        sys.exit(1)
    except Exception as exc:
        console.print(f"[red]✗ Unexpected error: {exc}[/red]")
        log.exception("Unexpected error")
        sys.exit(1)


# ── order command ────────────────────────────────────────────────────
@cli.command()
@click.option("--symbol", "-s", required=True, help="Trading pair (e.g. BTCUSDT)")
@click.option("--side", "-S", required=True, type=click.Choice(["BUY", "SELL"], case_sensitive=False), help="Order side")
@click.option("--type", "-t", "order_type", required=True, type=click.Choice(["MARKET", "LIMIT", "STOP"], case_sensitive=False), help="Order type")
@click.option("--quantity", "-q", required=True, type=float, help="Order quantity")
@click.option("--price", "-p", default=None, type=float, help="Limit price (required for LIMIT & STOP)")
@click.option("--stop-price", default=None, type=float, help="Trigger price (required for STOP)")
def order(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: float | None,
    stop_price: float | None,
) -> None:
    """Place an order on Binance Futures Testnet."""
    try:
        # ── validate ─────────────────────────────────────────────
        symbol = validate_symbol(symbol)
        side = validate_side(side)
        order_type = validate_order_type(order_type)
        quantity = validate_quantity(quantity)
        price = validate_price(price, order_type)
        stop_price = validate_stop_price(stop_price, order_type)

        # ── request summary ──────────────────────────────────────
        _print_request_summary(symbol, side, order_type, quantity, price, stop_price)

        # ── execute ──────────────────────────────────────────────
        client = BinanceClient()

        if order_type == "MARKET":
            data = place_market_order(client, symbol, side, quantity)
        elif order_type == "LIMIT":
            assert price is not None
            data = place_limit_order(client, symbol, side, quantity, price)
        elif order_type == "STOP":
            assert price is not None and stop_price is not None
            data = place_stop_order(client, symbol, side, quantity, price, stop_price)
        else:
            raise ValidationError(f"Unsupported order type: {order_type}")

        # ── response ─────────────────────────────────────────────
        _print_response(data)
        console.print("[bold green]✓ Order placed successfully.[/bold green]")
        log.info("Order %s placed — status %s", data.get("orderId"), data.get("status"))
        client.close()

    except ValidationError as exc:
        console.print(f"[red]✗ Validation error: {exc}[/red]")
        log.error("Validation: %s", exc)
        sys.exit(1)

    except ConfigurationError as exc:
        console.print(f"[red]✗ Configuration error: {exc}[/red]")
        log.error("Config: %s", exc)
        sys.exit(1)

    except BinanceAPIError as exc:
        console.print(f"[red]✗ API error: {exc}[/red]")
        log.error("API error: %s", exc)
        sys.exit(1)

    except httpx.ConnectError:
        console.print("[red]✗ Network error — could not reach the Binance testnet.[/red]")
        log.error("Network failure: connection refused / DNS error")
        sys.exit(1)

    except httpx.TimeoutException:
        console.print("[red]✗ Request timed out. Please try again.[/red]")
        log.error("Network failure: timeout")
        sys.exit(1)

    except Exception as exc:
        console.print(f"[red]✗ Unexpected error: {exc}[/red]")
        log.exception("Unexpected error")
        sys.exit(1)


if __name__ == "__main__":
    cli()
