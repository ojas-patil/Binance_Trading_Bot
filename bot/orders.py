"""
Order placement logic.

Provides high-level functions for placing Market, Limit, and Stop-Limit orders.
Each function validates inputs, calls the API, and formats output.
"""

import logging
from typing import Optional

from rich.console import Console
from rich.table import Table

from bot.client import BinanceClient
from bot.validators import validate_all

logger = logging.getLogger(__name__)
console = Console()


def _print_order_summary(params: dict) -> None:
    """Print a formatted order request summary table."""
    table = Table(
        title="📋 Order Request Summary",
        title_style="bold cyan",
        show_header=True,
        header_style="bold magenta",
    )
    table.add_column("Parameter", style="dim", width=15)
    table.add_column("Value", style="bold")

    table.add_row("Symbol", params["symbol"])
    table.add_row("Side", f"[green]{params['side']}[/green]" if params["side"] == "BUY" else f"[red]{params['side']}[/red]")
    table.add_row("Type", params["order_type"])
    table.add_row("Quantity", str(params["quantity"]))
    if params.get("price") is not None:
        table.add_row("Price", str(params["price"]))
    if params.get("stop_price") is not None:
        table.add_row("Stop Price", str(params["stop_price"]))

    console.print()
    console.print(table)


def _print_order_response(response: dict) -> None:
    """Print a formatted order response table."""
    table = Table(
        title="✅ Order Response",
        title_style="bold green",
        show_header=True,
        header_style="bold magenta",
    )
    table.add_column("Field", style="dim", width=18)
    table.add_column("Value", style="bold")

    fields = [
        ("Order ID", "orderId"),
        ("Symbol", "symbol"),
        ("Side", "side"),
        ("Type", "type"),
        ("Status", "status"),
        ("Quantity", "origQty"),
        ("Executed Qty", "executedQty"),
        ("Price", "price"),
        ("Avg Price", "avgPrice"),
        ("Stop Price", "stopPrice"),
        ("Time in Force", "timeInForce"),
        ("Order Time", "updateTime"),
    ]

    for label, key in fields:
        value = response.get(key)
        if value is None:
            continue
        str_val = str(value).rstrip("0").rstrip(".")
        # Skip zero-value numeric fields (but always show key identifiers)
        if str_val in ("0", "") and key not in ("orderId", "symbol", "side", "type", "status", "origQty"):
            continue
        # Color-code the status and side
        display = str(value)
        if key == "status":
            if value in ("FILLED", "NEW"):
                display = f"[green]{value}[/green]"
            elif value in ("CANCELED", "REJECTED", "EXPIRED"):
                display = f"[red]{value}[/red]"
            else:
                display = f"[yellow]{value}[/yellow]"
        elif key == "side":
            display = f"[green]{value}[/green]" if value == "BUY" else f"[red]{value}[/red]"
        table.add_row(label, display)

    console.print()
    console.print(table)
    console.print()


def place_market_order(
    client: BinanceClient, symbol: str, side: str, quantity: float
) -> dict:
    """
    Place a MARKET order.

    Args:
        client:   Initialized BinanceClient instance
        symbol:   Trading pair (e.g. BTCUSDT)
        side:     BUY or SELL
        quantity: Order quantity

    Returns:
        Order response dict from Binance
    """
    params = validate_all(symbol=symbol, side=side, order_type="MARKET", quantity=quantity)
    _print_order_summary(params)

    logger.info("Submitting MARKET order: %s %s %s", params["side"], params["quantity"], params["symbol"])
    response = client.place_order(
        symbol=params["symbol"],
        side=params["side"],
        order_type=params["order_type"],
        quantity=params["quantity"],
    )

    _print_order_response(response)
    console.print("[bold green]✅ Market order placed successfully![/bold green]")
    logger.info("MARKET order completed: orderId=%s status=%s", response.get("orderId"), response.get("status"))
    return response


def place_limit_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
) -> dict:
    """
    Place a LIMIT order.

    Args:
        client:   Initialized BinanceClient instance
        symbol:   Trading pair (e.g. BTCUSDT)
        side:     BUY or SELL
        quantity: Order quantity
        price:    Limit price

    Returns:
        Order response dict from Binance
    """
    params = validate_all(
        symbol=symbol, side=side, order_type="LIMIT", quantity=quantity, price=price
    )
    _print_order_summary(params)

    logger.info(
        "Submitting LIMIT order: %s %s %s @ %s",
        params["side"], params["quantity"], params["symbol"], params["price"],
    )
    response = client.place_order(
        symbol=params["symbol"],
        side=params["side"],
        order_type=params["order_type"],
        quantity=params["quantity"],
        price=params["price"],
    )

    _print_order_response(response)
    console.print("[bold green]✅ Limit order placed successfully![/bold green]")
    logger.info("LIMIT order completed: orderId=%s status=%s", response.get("orderId"), response.get("status"))
    return response


def place_stop_limit_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    quantity: float,
    price: float,
    stop_price: float,
) -> dict:
    """
    Place a STOP-LIMIT order.

    Args:
        client:     Initialized BinanceClient instance
        symbol:     Trading pair (e.g. BTCUSDT)
        side:       BUY or SELL
        quantity:   Order quantity
        price:      Limit price (executed after stop triggers)
        stop_price: Stop trigger price

    Returns:
        Order response dict from Binance
    """
    params = validate_all(
        symbol=symbol,
        side=side,
        order_type="STOP_LIMIT",
        quantity=quantity,
        price=price,
        stop_price=stop_price,
    )
    _print_order_summary(params)

    logger.info(
        "Submitting STOP-LIMIT order: %s %s %s @ %s (stop: %s)",
        params["side"], params["quantity"], params["symbol"], params["price"], params["stop_price"],
    )
    response = client.place_order(
        symbol=params["symbol"],
        side=params["side"],
        order_type=params["order_type"],
        quantity=params["quantity"],
        price=params["price"],
        stop_price=params["stop_price"],
    )

    _print_order_response(response)
    console.print("[bold green]✅ Stop-Limit order placed successfully![/bold green]")
    logger.info(
        "STOP-LIMIT order completed: orderId=%s status=%s",
        response.get("orderId"), response.get("status"),
    )
    return response
