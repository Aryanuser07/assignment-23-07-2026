import pytest
from unittest.mock import MagicMock, patch
from trading_bot.client import BinanceFuturesClient, BinanceAPIError, BinanceNetworkError

def test_client_signature_generation():
    client = BinanceFuturesClient(api_key="test_key", api_secret="test_secret")
    params = {"symbol": "BTCUSDT", "side": "BUY", "timestamp": 1600000000000}
    signature = client._generate_signature(params)
    assert isinstance(signature, str)
    assert len(signature) == 64  # SHA256 hex digest length

def test_client_dry_run_post_order():
    client = BinanceFuturesClient()
    params = {"symbol": "BTCUSDT", "side": "BUY", "type": "MARKET", "quantity": 0.001}
    res = client.post_order(params, dry_run=True)
    assert res["isDryRun"] is True
    assert res["symbol"] == "BTCUSDT"
    assert res["status"] == "FILLED"
    assert "orderId" in res

def test_client_missing_keys_raises_error():
    client = BinanceFuturesClient(api_key="", api_secret="")
    params = {"symbol": "BTCUSDT", "side": "BUY", "type": "MARKET", "quantity": 0.001}
    with pytest.raises(ValueError):
        client.post_order(params, dry_run=False)

@patch("requests.Session.post")
def test_client_api_error_handling(mock_post):
    mock_response = MagicMock()
    mock_response.status_code = 400
    mock_response.json.return_value = {"code": -2010, "msg": "Account has insufficient balance"}
    mock_post.return_value = mock_response

    client = BinanceFuturesClient(api_key="key", api_secret="secret")
    params = {"symbol": "BTCUSDT", "side": "BUY", "type": "MARKET", "quantity": 100.0}
    
    with pytest.raises(BinanceAPIError) as exc_info:
        client.post_order(params, dry_run=False)
    
    assert exc_info.value.code == -2010
    assert "insufficient balance" in exc_info.value.message
