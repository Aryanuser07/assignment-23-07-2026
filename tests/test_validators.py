import pytest
from trading_bot.validators import (
    validate_symbol,
    validate_side,
    validate_order_type,
    validate_quantity,
    validate_price,
    validate_stop_price,
    validate_order_inputs,
    ValidationError
)

def test_validate_symbol_valid():
    assert validate_symbol("btcusdt") == "BTCUSDT"
    assert validate_symbol("ETHUSDT") == "ETHUSDT"

def test_validate_symbol_invalid():
    with pytest.raises(ValidationError):
        validate_symbol("")
    with pytest.raises(ValidationError):
        validate_symbol("INVALID_SYMBOL@#")

def test_validate_side_valid():
    assert validate_side("buy") == "BUY"
    assert validate_side("SELL") == "SELL"

def test_validate_side_invalid():
    with pytest.raises(ValidationError):
        validate_side("HOLD")
    with pytest.raises(ValidationError):
        validate_side("")

def test_validate_order_type_valid():
    assert validate_order_type("market") == "MARKET"
    assert validate_order_type("LIMIT") == "LIMIT"
    assert validate_order_type("stop_limit") == "STOP_LIMIT"

def test_validate_order_type_invalid():
    with pytest.raises(ValidationError):
        validate_order_type("OCO")

def test_validate_quantity_valid():
    assert validate_quantity("0.001") == 0.001
    assert validate_quantity(1.5) == 1.5

def test_validate_quantity_invalid():
    with pytest.raises(ValidationError):
        validate_quantity("-0.01")
    with pytest.raises(ValidationError):
        validate_quantity("zero")

def test_validate_price_valid():
    assert validate_price("95000", "LIMIT") == 95000.0
    assert validate_price(None, "MARKET") is None

def test_validate_price_missing_for_limit():
    with pytest.raises(ValidationError):
        validate_price(None, "LIMIT")

def test_validate_stop_price():
    assert validate_stop_price("94500", "STOP_LIMIT") == 94500.0
    with pytest.raises(ValidationError):
        validate_stop_price(None, "STOP_LIMIT")

def test_validate_order_inputs_success():
    res = validate_order_inputs("btcusdt", "buy", "limit", "0.01", "95000")
    assert res["symbol"] == "BTCUSDT"
    assert res["side"] == "BUY"
    assert res["type"] == "LIMIT"
    assert res["quantity"] == 0.01
    assert res["price"] == 95000.0
