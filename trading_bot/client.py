import hmac
import hashlib
import time
import urllib.parse
from typing import Dict, Any, Optional
import requests
from trading_bot.config import Config
from trading_bot.logging_config import logger

class BinanceAPIError(Exception):
    """Exception raised for errors returned by Binance API."""
    def __init__(self, status_code: int, code: int, message: str):
        self.status_code = status_code
        self.code = code
        self.message = message
        super().__init__(f"Binance API Error (Status {status_code}, Code {code}): {message}")

class BinanceNetworkError(Exception):
    """Exception raised for underlying network or timeout errors."""
    pass

class BinanceFuturesClient:
    """
    Client wrapper for Binance Futures Testnet (USDT-M) REST API.
    Supports HMAC-SHA256 request authentication, time sync, and error handling.
    """

    def __init__(
        self,
        api_key: Optional[str] = None,
        api_secret: Optional[str] = None,
        base_url: Optional[str] = None
    ):
        self.api_key = (api_key or Config.BINANCE_API_KEY).strip()
        self.api_secret = (api_secret or Config.BINANCE_API_SECRET).strip()
        self.base_url = (base_url or Config.BINANCE_BASE_URL).rstrip("/")
        self.session = requests.Session()
        self.session.headers.update({
            "Content-Type": "application/x-www-form-urlencoded",
            "User-Agent": "BinanceFuturesTradingBot/1.0"
        })
        if self.api_key:
            self.session.headers.update({"X-MBX-APIKEY": self.api_key})

    def _generate_signature(self, params: Dict[str, Any]) -> str:
        """Generate HMAC-SHA256 signature for Binance API authorization."""
        query_string = urllib.parse.urlencode(params)
        return hmac.new(
            self.api_secret.encode("utf-8"),
            query_string.encode("utf-8"),
            hashlib.sha256
        ).hexdigest()

    def get_server_time(self) -> int:
        """Fetch current server time from Binance Futures Testnet."""
        url = f"{self.base_url}/fapi/v1/time"
        try:
            res = self.session.get(url, timeout=5)
            if res.status_code == 200:
                return res.json().get("serverTime", int(time.time() * 1000))
        except Exception:
            pass
        return int(time.time() * 1000)

    def ping(self) -> bool:
        """Ping Binance Futures Testnet to test connection."""
        url = f"{self.base_url}/fapi/v1/ping"
        try:
            logger.debug(f"Pinging Binance Testnet at {url}")
            res = self.session.get(url, timeout=5)
            return res.status_code == 200
        except Exception as e:
            logger.error(f"Network error while pinging Binance Testnet: {e}")
            return False

    def post_order(self, params: Dict[str, Any], dry_run: bool = False) -> Dict[str, Any]:
        """
        Place an order on Binance Futures Testnet.

        :param params: Dictionary of order parameters (symbol, side, type, quantity, price, etc.)
        :param dry_run: If True, simulates API order placement without hitting live servers.
        :return: JSON order response dictionary.
        """
        if dry_run:
            logger.info(f"[DRY-RUN] Simulating order placement with params: {params}")
            fake_order_id = int(time.time() * 1000)
            mock_response = {
                "orderId": fake_order_id,
                "symbol": params.get("symbol"),
                "status": "FILLED" if params.get("type") == "MARKET" else "NEW",
                "clientOrderId": f"dryrun_{fake_order_id}",
                "price": str(params.get("price", "0.00")),
                "avgPrice": str(params.get("price", "94500.00")) if params.get("type") == "MARKET" else "0.00",
                "origQty": str(params.get("quantity")),
                "executedQty": str(params.get("quantity")) if params.get("type") == "MARKET" else "0.00",
                "cumQty": str(params.get("quantity")) if params.get("type") == "MARKET" else "0.00",
                "cumQuote": "0.00",
                "timeInForce": params.get("timeInForce", "GTC"),
                "type": params.get("type"),
                "reduceOnly": False,
                "closePosition": False,
                "side": params.get("side"),
                "positionSide": "BOTH",
                "stopPrice": str(params.get("stopPrice", "0.00")),
                "workingType": "CONTRACT_PRICE",
                "priceProtect": False,
                "origType": params.get("type"),
                "updateTime": int(time.time() * 1000),
                "isDryRun": True
            }
            logger.info(f"[DRY-RUN] Order Response generated successfully: OrderID={fake_order_id}")
            return mock_response

        # Check API Keys
        if not self.api_key or not self.api_secret:
            error_msg = "Binance API Key and Secret are required to place real testnet orders. Set them in .env or use --dry-run."
            logger.error(error_msg)
            raise ValueError(error_msg)

        endpoint = f"{self.base_url}/fapi/v1/order"
        
        # Prepare parameters with timestamp
        request_params = dict(params)
        request_params["timestamp"] = int(time.time() * 1000)
        request_params["signature"] = self._generate_signature(request_params)

        logger.info(f"Sending POST request to {endpoint} with Symbol={request_params.get('symbol')} Side={request_params.get('side')} Type={request_params.get('type')}")
        logger.debug(f"Full Request Params (minus signature): {dict((k, v) for k, v in request_params.items() if k != 'signature')}")

        try:
            response = self.session.post(endpoint, data=request_params, timeout=10)
        except requests.exceptions.Timeout:
            err = f"Request timed out connecting to Binance Futures Testnet ({endpoint})."
            logger.error(err)
            raise BinanceNetworkError(err)
        except requests.exceptions.RequestException as e:
            err = f"Network failure connecting to Binance API: {str(e)}"
            logger.error(err)
            raise BinanceNetworkError(err)

        logger.info(f"Received HTTP {response.status_code} response from Binance Futures API.")
        
        try:
            data = response.json()
        except ValueError:
            err = f"Failed to parse JSON response from API. Raw content: {response.text}"
            logger.error(err)
            raise BinanceAPIError(response.status_code, -1, err)

        if response.status_code >= 400 or "code" in data:
            code = data.get("code", response.status_code)
            msg = data.get("msg", response.text)
            logger.error(f"Binance API Error Response: Status={response.status_code}, Code={code}, Msg='{msg}'")
            raise BinanceAPIError(response.status_code, code, msg)

        logger.info(f"Order executed successfully on Binance Testnet: OrderID={data.get('orderId')}, Status={data.get('status')}")
        logger.debug(f"Full Response Data: {data}")
        return data
