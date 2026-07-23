import re
from typing import Optional, Dict, Any

class ValidationError(Exception):
    """Custom exception raised for invalid order parameters."""
    pass

VALID_SIDES = {"BUY", "SELL"}
VALID_ORDER_TYPES = {"MARKET", "LIMIT", "STOP_LIMIT"}

SYMBOL_REGEX = re.compile(r"^[A-Z0-9]{5,20}$")

def validate_symbol(symbol: str) -> str:
    """Validate trading pair symbol (e.g. BTCUSDT)."""
    if not symbol or not isinstance(symbol, str):
        raise ValidationError("Symbol must be a non-empty string.")
    
    clean_symbol = symbol.strip().upper()
    if not SYMBOL_REGEX.match(clean_symbol):
        raise ValidationError(f"Invalid symbol format: '{symbol}'. Expected format like BTCUSDT, ETHUSDT.")
    
    return clean_symbol

def validate_side(side: str) -> str:
    """Validate order side (BUY or SELL)."""
    if not side or not isinstance(side, str):
        raise ValidationError("Side must be a non-empty string.")
    
    clean_side = side.strip().upper()
    if clean_side not in VALID_SIDES:
        raise ValidationError(f"Invalid order side: '{side}'. Must be one of {sorted(list(VALID_SIDES))}.")
    
    return clean_side

def validate_order_type(order_type: str) -> str:
    """Validate order type (MARKET, LIMIT, STOP_LIMIT)."""
    if not order_type or not isinstance(order_type, str):
        raise ValidationError("Order type must be a non-empty string.")
    
    clean_type = order_type.strip().upper()
    if clean_type not in VALID_ORDER_TYPES:
        raise ValidationError(f"Invalid order type: '{order_type}'. Supported types: {sorted(list(VALID_ORDER_TYPES))}.")
    
    return clean_type

def validate_quantity(quantity: Any) -> float:
    """Validate order quantity (must be a positive number)."""
    try:
        qty = float(quantity)
    except (TypeError, ValueError):
        raise ValidationError(f"Invalid quantity: '{quantity}'. Must be a valid positive number.")
    
    if qty <= 0:
        raise ValidationError(f"Quantity must be greater than zero. Got: {qty}")
    
    return qty

def validate_price(price: Any, order_type: str) -> Optional[float]:
    """Validate order price (required for LIMIT and STOP_LIMIT orders)."""
    clean_type = order_type.upper()
    
    if clean_type in {"LIMIT", "STOP_LIMIT"}:
        if price is None:
            raise ValidationError(f"Price is required for {clean_type} orders.")
        try:
            p = float(price)
        except (TypeError, ValueError):
            raise ValidationError(f"Invalid price: '{price}'. Must be a valid positive number.")
        
        if p <= 0:
            raise ValidationError(f"Price must be greater than zero. Got: {p}")
        return p
    
    return None

def validate_stop_price(stop_price: Any, order_type: str) -> Optional[float]:
    """Validate stop price (required for STOP_LIMIT orders)."""
    clean_type = order_type.upper()
    
    if clean_type == "STOP_LIMIT":
        if stop_price is None:
            raise ValidationError("Stop price (--stop-price) is required for STOP_LIMIT orders.")
        try:
            sp = float(stop_price)
        except (TypeError, ValueError):
            raise ValidationError(f"Invalid stop price: '{stop_price}'. Must be a valid positive number.")
        
        if sp <= 0:
            raise ValidationError(f"Stop price must be greater than zero. Got: {sp}")
        return sp
    
    return None

def validate_order_inputs(
    symbol: str,
    side: str,
    order_type: str,
    quantity: Any,
    price: Optional[Any] = None,
    stop_price: Optional[Any] = None
) -> Dict[str, Any]:
    """
    Validates all order inputs and returns a clean normalized parameter dictionary.
    """
    clean_symbol = validate_symbol(symbol)
    clean_side = validate_side(side)
    clean_type = validate_order_type(order_type)
    clean_qty = validate_quantity(quantity)
    clean_price = validate_price(price, clean_type)
    clean_stop_price = validate_stop_price(stop_price, clean_type)

    return {
        "symbol": clean_symbol,
        "side": clean_side,
        "type": clean_type,
        "quantity": clean_qty,
        "price": clean_price,
        "stop_price": clean_stop_price
    }
