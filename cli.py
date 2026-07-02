"""CLI entry point for the trading bot."""

import argparse
import sys
import logging

from bot.logging_config import setup_logging
from bot.orders import place_order, OrderError

logger = logging.getLogger(__name__)


def parse_args():
    parser = argparse.ArgumentParser(
        description="Simplified trading bot for Binance Futures Testnet (USDT-M)."
    )
    parser.add_argument("--symbol", required=True, help="Trading pair, e.g. BTCUSDT")
    parser.add_argument("--side", required=True, choices=["BUY", "SELL", "buy", "sell"],
                         help="Order side")
    parser.add_argument("--type", required=True, dest="order_type",
                         choices=["MARKET", "LIMIT", "market", "limit"],
                         help="Order type")
    parser.add_argument("--quantity", required=True, help="Order quantity")
    parser.add_argument("--price", required=False, default=None,
                         help="Price (required for LIMIT orders)")
    return parser.parse_args()


def print_summary(symbol, side, order_type, quantity, price):
    print("\n--- Order Request Summary ---")
    print(f"Symbol:   {symbol}")
    print(f"Side:     {side}")
    print(f"Type:     {order_type}")
    print(f"Quantity: {quantity}")
    if order_type.upper() == "LIMIT":
        print(f"Price:    {price}")
    print("------------------------------\n")


def print_response(response: dict):
    print("--- Order Response ---")
    print(f"Order ID:      {response.get('orderId')}")
    print(f"Status:        {response.get('status')}")
    print(f"Executed Qty:  {response.get('executedQty')}")
    avg_price = response.get('avgPrice')

    # avgPrice is only meaningful once an order has actually filled —
    # for a freshly placed LIMIT order sitting as NEW, this may be "0" or absent.
    if avg_price is not None:
        print(f"Avg Price:     {avg_price}")
    print("-----------------------\n")


def main():
    setup_logging()
    args = parse_args()

    print_summary(args.symbol, args.side, args.order_type, args.quantity, args.price)

    try:
        response = place_order(
            symbol=args.symbol,
            side=args.side,
            order_type=args.order_type,
            quantity=args.quantity,
            price=args.price,
        )
        print_response(response)
        print("✅ Order placed successfully.")

    except OrderError as e:
        logger.error(f"Order failed: {e}")
        print(f"❌ Order failed: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()