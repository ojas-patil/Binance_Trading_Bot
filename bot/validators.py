"""
Input validators for trading bot parameters.

Each validator raises ValueError with a human-readable message on failure.
"""

from typing import Optional


VALID_SIDES = ("BUY", "SELL")
VALID_ORDER_TYPES = ("MARKET", "LIMIT", "STOP_LIMIT")


def validate_symbol(symbol: str) -> str:
    """Validate and normalize a trading symbol (e.g., BTCUSDT)."""
    if not symbol or not symbol.strip():
        raise ValueError("Symbol cannot be empty.")
    symbol = symbol.strip().upper()
    if not symbol.isalnum():
        raise ValueError(f"Symbol must be alphanumeric, got: '{symbol}'")
    if len(symbol) < 5:
        raise ValueError(f"Symbol '{symbol}' seems too short. Expected something like BTCUSDT.")
    return symbol


def validate_side(side: str) -> str:
    """Validate order side (BUY or SELL)."""
    if not side or not side.strip():
        raise ValueError("Side cannot be empty.")
    side = side.strip().upper()
    if side not in VALID_SIDES:
        raise ValueError(f"Side must be one of {VALID_SIDES}, got: '{side}'")
    return side


def validate_order_type(order_type: str) -> str:
    """Validate order type (MARKET, LIMIT, or STOP_LIMIT)."""
    if not order_type or not order_type.strip():
        raise ValueError("Order type cannot be empty.")
    order_type = order_type.strip().upper().replace("-", "_")
    if order_type not in VALID_ORDER_TYPES:
        raise ValueError(f"Order type must be one of {VALID_ORDER_TYPES}, got: '{order_type}'")
    return order_type


def validate_quantity(quantity: float) -> float:
    """Validate that quantity is a positive number."""
    try:
        quantity = float(quantity)
    except (TypeError, ValueError):
        raise ValueError(f"Quantity must be a valid number, got: '{quantity}'")
    if quantity <= 0:
        raise ValueError(f"Quantity must be positive, got: {quantity}")
    return quantity


def validate_price(price: Optional[float], order_type: str) -> Optional[float]:
    """
    Validate price parameter.
    Required and must be positive for LIMIT and STOP_LIMIT orders.
    Ignored for MARKET orders.
    """
    if order_type == "MARKET":
        return None

    if price is None:
        raise ValueError(f"Price is required for {order_type} orders.")
    try:
        price = float(price)
    except (TypeError, ValueError):
        raise ValueError(f"Price must be a valid number, got: '{price}'")
    if price <= 0:
        raise ValueError(f"Price must be positive, got: {price}")
    return price


def validate_stop_price(stop_price: Optional[float], order_type: str) -> Optional[float]:
    """
    Validate stop price parameter.
    Required and must be positive for STOP_LIMIT orders only.
    """
    if order_type != "STOP_LIMIT":
        return None

    if stop_price is None:
        raise ValueError("Stop price is required for STOP_LIMIT orders.")
    try:
        stop_price = float(stop_price)
    except (TypeError, ValueError):
        raise ValueError(f"Stop price must be a valid number, got: '{stop_price}'")
    if stop_price <= 0:
        raise ValueError(f"Stop price must be positive, got: {stop_price}")
    return stop_price


def validate_all(
    symbol: str,
    side: str,
    order_type: str,
    quantity: float,
    price: Optional[float] = None,
    stop_price: Optional[float] = None,
) -> dict:
    """
    Run all validators and return a dict of validated parameters.
    Raises ValueError on the first validation failure.
    """
    validated_type = validate_order_type(order_type)
    return {
        "symbol": validate_symbol(symbol),
        "side": validate_side(side),
        "order_type": validated_type,
        "quantity": validate_quantity(quantity),
        "price": validate_price(price, validated_type),
        "stop_price": validate_stop_price(stop_price, validated_type),
    }
