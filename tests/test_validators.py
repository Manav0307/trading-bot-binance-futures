"""
This is to validate the correctness of my project.
Run with: python -m tests.test_validators (from root of the project)
"""

from bot.validators import (
    validate_symbol,
    validate_side,
    validate_order_type,
    validate_quantity,
    validate_price,
    validate_order_input,
    ValidationError,
)


def test_validate_symbol():
    assert validate_symbol("btcusdt") == "BTCUSDT"
    assert validate_symbol("BTCUSDT") == "BTCUSDT"
    assert validate_symbol("  ethusdt  ") == "ETHUSDT"

    try:
        validate_symbol("")
        assert False, "Expected ValidationError for empty symbol"
    except ValidationError:
        pass

    try:
        validate_symbol("BTC-USDT")  # contains invalid character
        assert False, "Expected ValidationError for symbol with special characters"
    except ValidationError:
        pass

    print("✅ test_validate_symbol passed")


def test_validate_side():
    assert validate_side("buy") == "BUY"
    assert validate_side("SELL") == "SELL"

    try:
        validate_side("HOLD")
        assert False, "Expected ValidationError for invalid side"
    except ValidationError:
        pass

    print("✅ test_validate_side passed")


def test_validate_order_type():
    assert validate_order_type("market") == "MARKET"
    assert validate_order_type("LIMIT") == "LIMIT"

    try:
        validate_order_type("STOP")
        assert False, "Expected ValidationError for unsupported order type"
    except ValidationError:
        pass

    print("✅ test_validate_order_type passed")


def test_validate_quantity():
    assert validate_quantity("0.01") == 0.01
    assert validate_quantity(1) == 1.0

    try:
        validate_quantity(0)
        assert False, "Expected ValidationError for zero quantity"
    except ValidationError:
        pass

    try:
        validate_quantity(-5)
        assert False, "Expected ValidationError for negative quantity"
    except ValidationError:
        pass

    try:
        validate_quantity("not_a_number")
        assert False, "Expected ValidationError for non-numeric quantity"
    except ValidationError:
        pass

    print("✅ test_validate_quantity passed")


def test_validate_price():
    # LIMIT requires a valid price
    assert validate_price("30000", "LIMIT") == 30000.0

    try:
        validate_price(None, "LIMIT")
        assert False, "Expected ValidationError for missing price on LIMIT order"
    except ValidationError:
        pass

    try:
        validate_price(-100, "LIMIT")
        assert False, "Expected ValidationError for negative price"
    except ValidationError:
        pass

    # MARKET orders don't need a price — should return None, no error
    assert validate_price(None, "MARKET") is None
    assert validate_price("30000", "MARKET") is None  # ignored even if provided

    print("✅ test_validate_price passed")


def test_validate_order_input_full():
    # Valid MARKET order
    result = validate_order_input("btcusdt", "buy", "market", "0.01", None)
    assert result == {
        "symbol": "BTCUSDT",
        "side": "BUY",
        "order_type": "MARKET",
        "quantity": 0.01,
        "price": None,
    }

    # Valid LIMIT order
    result = validate_order_input("ethusdt", "sell", "limit", "1.5", "2000")
    assert result == {
        "symbol": "ETHUSDT",
        "side": "SELL",
        "order_type": "LIMIT",
        "quantity": 1.5,
        "price": 2000.0,
    }

    # Invalid: LIMIT order missing price
    try:
        validate_order_input("btcusdt", "buy", "limit", "0.01", None)
        assert False, "Expected ValidationError for LIMIT order missing price"
    except ValidationError:
        pass

    print("✅ test_validate_order_input_full passed")


if __name__ == "__main__":
    test_validate_symbol()
    test_validate_side()
    test_validate_order_type()
    test_validate_quantity()
    test_validate_price()
    test_validate_order_input_full()
    print("\n🎉 All validator tests passed!")