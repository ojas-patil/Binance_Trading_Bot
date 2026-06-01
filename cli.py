#!/usr/bin/env python3
"""
CLI entry point for the Binance Futures Testnet Trading Bot.

Provides two modes:
  - Direct command:  python cli.py order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
  - Interactive mode: python cli.py interactive
"""

import os
import sys
from typing import Optional

import typer
from dotenv import load_dotenv
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, Confirm

from bot.logging_config import setup_logging
from bot.client import BinanceClient, BinanceAPIError
from bot.orders import place_market_order, place_limit_order, place_stop_limit_order
from bot.validators import VALID_SIDES, VALID_ORDER_TYPES

# Load environment variables from .env
load_dotenv()

app = typer.Typer(
    name="trading-bot",
    help="🤖 Binance Futures Testnet Trading Bot – Place Market, Limit & Stop-Limit orders.",
    add_completion=False,
)
console = Console()


def _get_client() -> BinanceClient:
    """Create a BinanceClient from environment variables."""
    api_key = os.getenv("BINANCE_API_KEY", "")
    api_secret = os.getenv("BINANCE_API_SECRET", "")

    if not api_key or not api_secret or api_key == "your_api_key_here":
        console.print(
            "[bold red]❌ API credentials not configured![/bold red]\n"
            "Copy .env.example to .env and fill in your Binance Futures Testnet credentials.\n"
            "Get yours at: https://testnet.binancefuture.com",
        )
        raise typer.Exit(code=1)

    return BinanceClient(api_key=api_key, api_secret=api_secret)


def _dispatch_order(
    client: BinanceClient,
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float],
    stop_price: Optional[float],
) -> None:
    """Route to the correct order function based on type."""
    order_type = order_type.upper().replace("-", "_")

    if order_type == "MARKET":
        place_market_order(client, symbol, side, quantity)
    elif order_type == "LIMIT":
        if price is None:
            console.print("[bold red]❌ Price is required for LIMIT orders.[/bold red]")
            raise typer.Exit(code=1)
        place_limit_order(client, symbol, side, quantity, price)
    elif order_type == "STOP_LIMIT":
        if price is None or stop_price is None:
            console.print("[bold red]❌ Both --price and --stop-price are required for STOP_LIMIT orders.[/bold red]")
            raise typer.Exit(code=1)
        place_stop_limit_order(client, symbol, side, quantity, price, stop_price)
    else:
        console.print(f"[bold red]❌ Unknown order type: {order_type}[/bold red]")
        raise typer.Exit(code=1)


# ── Direct Command ────────────────────────────────────────────────────

@app.command()
def order(
    symbol: str = typer.Option(..., "--symbol", "-s", help="Trading pair (e.g. BTCUSDT)"),
    side: str = typer.Option(..., "--side", help="Order side: BUY or SELL"),
    order_type: str = typer.Option(..., "--type", "-t", help="Order type: MARKET, LIMIT, or STOP_LIMIT"),
    quantity: float = typer.Option(..., "--quantity", "-q", help="Order quantity"),
    price: Optional[float] = typer.Option(None, "--price", "-p", help="Limit price (required for LIMIT/STOP_LIMIT)"),
    stop_price: Optional[float] = typer.Option(None, "--stop-price", help="Stop price (required for STOP_LIMIT)"),
) -> None:
    """Place a single order on Binance Futures Testnet."""
    setup_logging()

    console.print(Panel(
        "[bold cyan]🤖 Binance Futures Testnet Trading Bot[/bold cyan]",
        subtitle="Placing order...",
        border_style="cyan",
    ))

    try:
        client = _get_client()
        _dispatch_order(client, symbol, side, order_type, quantity, price, stop_price)
    except BinanceAPIError as exc:
        console.print(f"\n[bold red]❌ Binance API Error:[/bold red] {exc.message} (code {exc.code})")
        raise typer.Exit(code=1)
    except ValueError as exc:
        console.print(f"\n[bold red]❌ Validation Error:[/bold red] {exc}")
        raise typer.Exit(code=1)
    except (ConnectionError, TimeoutError) as exc:
        console.print(f"\n[bold red]❌ Network Error:[/bold red] {exc}")
        raise typer.Exit(code=1)
    except (typer.Exit, SystemExit, KeyboardInterrupt):
        raise
    except Exception as exc:
        console.print(f"\n[bold red]❌ Unexpected Error:[/bold red] {exc}")
        raise typer.Exit(code=1)


# ── Interactive Mode ──────────────────────────────────────────────────

@app.command()
def interactive() -> None:
    """Launch interactive order placement mode with guided prompts."""
    setup_logging()

    console.print(Panel(
        "[bold cyan]🤖 Binance Futures Testnet Trading Bot[/bold cyan]\n"
        "[dim]Interactive Mode – follow the prompts to place orders[/dim]",
        border_style="cyan",
    ))

    try:
        client = _get_client()
    except typer.Exit:
        return

    while True:
        console.print("\n[bold]─── New Order ───[/bold]")

        # Symbol
        symbol = Prompt.ask("[cyan]Symbol[/cyan]", default="BTCUSDT")

        # Side
        side = Prompt.ask("[cyan]Side[/cyan]", choices=["BUY", "SELL"])

        # Order type
        order_type = Prompt.ask("[cyan]Order Type[/cyan]", choices=["MARKET", "LIMIT", "STOP_LIMIT"])

        # Quantity
        while True:
            qty_str = Prompt.ask("[cyan]Quantity[/cyan]")
            try:
                quantity = float(qty_str)
                if quantity <= 0:
                    raise ValueError()
                break
            except ValueError:
                console.print("[red]Please enter a positive number.[/red]")

        # Price (for LIMIT / STOP_LIMIT)
        price = None
        if order_type in ("LIMIT", "STOP_LIMIT"):
            while True:
                price_str = Prompt.ask("[cyan]Price[/cyan]")
                try:
                    price = float(price_str)
                    if price <= 0:
                        raise ValueError()
                    break
                except ValueError:
                    console.print("[red]Please enter a positive number.[/red]")

        # Stop price (for STOP_LIMIT)
        stop_price = None
        if order_type == "STOP_LIMIT":
            while True:
                sp_str = Prompt.ask("[cyan]Stop Price[/cyan]")
                try:
                    stop_price = float(sp_str)
                    if stop_price <= 0:
                        raise ValueError()
                    break
                except ValueError:
                    console.print("[red]Please enter a positive number.[/red]")

        # Confirm
        if not Confirm.ask("\n[yellow]Submit this order?[/yellow]", default=True):
            console.print("[dim]Order cancelled.[/dim]")
        else:
            try:
                _dispatch_order(client, symbol, side, order_type, quantity, price, stop_price)
            except BinanceAPIError as exc:
                console.print(f"\n[bold red]❌ Binance API Error:[/bold red] {exc.message} (code {exc.code})")
            except ValueError as exc:
                console.print(f"\n[bold red]❌ Validation Error:[/bold red] {exc}")
            except (ConnectionError, TimeoutError) as exc:
                console.print(f"\n[bold red]❌ Network Error:[/bold red] {exc}")
            except Exception as exc:
                console.print(f"\n[bold red]❌ Unexpected Error:[/bold red] {exc}")

        # Continue?
        if not Confirm.ask("\n[cyan]Place another order?[/cyan]", default=True):
            console.print("[bold cyan]👋 Goodbye![/bold cyan]")
            break


if __name__ == "__main__":
    app()
