from typing import Dict, Any, Optional
from trading_bot.client import BinanceFuturesClient, BinanceAPIError, BinanceNetworkError
from trading_bot.validators import validate_order_inputs, ValidationError
from trading_bot.logging_config import logger

class OrderManager:
    """
    High-level order management controller.
    Validates input parameters, builds Binance order payloads, and formats results.
    """

    def __init__(self, client: Optional[BinanceFuturesClient] = None):
        self.client = client or BinanceFuturesClient()

    def create_order(
        self,
        symbol: str,
        side: str,
        order_type: str,
        quantity: float,
        price: Optional[float] = None,
        stop_price: Optional[float] = None,
        time_in_force: str = "GTC",
        dry_run: bool = False
    ) -> Dict[str, Any]:
        """
        Validates, formats, and posts an order to Binance Futures Testnet.

        :return: Standardized result dict with request summary, response details, and success status.
        """
        # Step 1: Input Validation
        try:
            validated = validate_order_inputs(
                symbol=symbol,
                side=side,
                order_type=order_type,
                quantity=quantity,
                price=price,
                stop_price=stop_price
            )
        except ValidationError as ve:
            logger.error(f"Order input validation failed: {ve}")
            return {
                "success": False,
                "error_type": "ValidationError",
                "error": str(ve),
                "request_summary": {
                    "symbol": symbol,
                    "side": side,
                    "type": order_type,
                    "quantity": quantity,
                    "price": price,
                    "stop_price": stop_price
                },
                "response_details": None
            }

        # Step 2: Build API Payload
        params: Dict[str, Any] = {
            "symbol": validated["symbol"],
            "side": validated["side"],
            "quantity": validated["quantity"]
        }

        # Binance Futures order type mapping
        if validated["type"] == "MARKET":
            params["type"] = "MARKET"
        elif validated["type"] == "LIMIT":
            params["type"] = "LIMIT"
            params["price"] = validated["price"]
            params["timeInForce"] = time_in_force
        elif validated["type"] == "STOP_LIMIT":
            params["type"] = "STOP"
            params["price"] = validated["price"]
            params["stopPrice"] = validated["stop_price"]
            params["timeInForce"] = time_in_force

        request_summary = {
            "symbol": validated["symbol"],
            "side": validated["side"],
            "type": validated["type"],
            "quantity": validated["quantity"],
            "price": validated["price"],
            "stop_price": validated["stop_price"],
            "dry_run": dry_run
        }

        # Step 3: Execute via Client
        try:
            raw_response = self.client.post_order(params=params, dry_run=dry_run)
            
            # Format clean order response summary
            response_details = {
                "orderId": raw_response.get("orderId"),
                "status": raw_response.get("status"),
                "symbol": raw_response.get("symbol"),
                "side": raw_response.get("side"),
                "type": raw_response.get("type"),
                "origQty": raw_response.get("origQty"),
                "executedQty": raw_response.get("executedQty", "0.00"),
                "avgPrice": raw_response.get("avgPrice", "N/A"),
                "price": raw_response.get("price"),
                "clientOrderId": raw_response.get("clientOrderId"),
                "isDryRun": raw_response.get("isDryRun", False)
            }

            return {
                "success": True,
                "error": None,
                "request_summary": request_summary,
                "response_details": response_details,
                "raw_response": raw_response
            }

        except (BinanceAPIError, BinanceNetworkError, ValueError) as err:
            logger.error(f"Order placement failed: {err}")
            return {
                "success": False,
                "error_type": err.__class__.__name__,
                "error": str(err),
                "request_summary": request_summary,
                "response_details": None
            }
