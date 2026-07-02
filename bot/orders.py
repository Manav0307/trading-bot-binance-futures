#Order placement logic for Binance Futures Demo.

import logging
from binance.exceptions import BinanceAPIException, BinanceOrderException
from requests.exceptions import RequestException

from bot.client import get_binance_client
from bot.validators import validate_order_input, ValidationError

logger = logging.getLogger(__name__)


class OrderError(Exception):
    """Raised when order placement fails for any reason."""
    pass


def place_order(symbol: str, side: str, order_type: str, quantity, price=None) -> dict:
    """
    Validates input and places a MARKET or LIMIT order on Binance Futures Testnet.
    Returns the raw order response dict from Binance on success.
    Raises OrderError on any failure.
    """
    # 1. Validate input
    try:
        validated = validate_order_input(symbol, side, order_type, quantity, price)
    except ValidationError as e:
        logger.error(f"Validation failed: {e}")
        raise OrderError(f"Invalid input: {e}")

    logger.info(
        f"Order request | symbol={validated['symbol']} side={validated['side']} "
        f"type={validated['order_type']} quantity={validated['quantity']} "
        f"price={validated['price']}"
    )

    # 2. Build order params
    order_params = {
        "symbol": validated["symbol"],
        "side": validated["side"],
        "type": validated["order_type"],
        "quantity": validated["quantity"],
    }
    if validated["order_type"] == "LIMIT":
        order_params["price"] = validated["price"]
        order_params["timeInForce"] = "GTC"  # Good-Till-Cancelled, required for LIMIT

    # 3. Send order to Binance
    try:
        client = get_binance_client()
        response = client.futures_create_order(**order_params)
        logger.info(f"Order response | {response}")
        return response

    except (BinanceAPIException, BinanceOrderException) as e:
        logger.error(f"Binance API error: {e}")
        raise OrderError(f"Binance rejected the order: {e}")

    except RequestException as e:
        logger.error(f"Network error while placing order: {e}")
        raise OrderError(f"Network error, could not reach Binance: {e}")

    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise OrderError(f"Unexpected error: {e}")