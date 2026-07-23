from trading_bot.orders import OrderManager

def test_order_manager_market_order_dry_run():
    mgr = OrderManager()
    result = mgr.create_order(
        symbol="BTCUSDT",
        side="BUY",
        order_type="MARKET",
        quantity=0.001,
        dry_run=True
    )
    assert result["success"] is True
    assert result["request_summary"]["symbol"] == "BTCUSDT"
    assert result["response_details"]["status"] == "FILLED"

def test_order_manager_limit_order_dry_run():
    mgr = OrderManager()
    result = mgr.create_order(
        symbol="BTCUSDT",
        side="SELL",
        order_type="LIMIT",
        quantity=0.005,
        price=95000.0,
        dry_run=True
    )
    assert result["success"] is True
    assert result["request_summary"]["price"] == 95000.0
    assert result["response_details"]["status"] == "NEW"

def test_order_manager_validation_failure():
    mgr = OrderManager()
    result = mgr.create_order(
        symbol="INVALID",
        side="BUY",
        order_type="MARKET",
        quantity=-1.0,
        dry_run=True
    )
    assert result["success"] is False
    assert result["error_type"] == "ValidationError"
