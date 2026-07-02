# Binance Futures Trading Bot

A command-line trading bot that places **MARKET** and **LIMIT** orders on the **Binance Futures Testnet (USDT-M Demo Trading)** environment. Built as an internship assessment project, this bot demonstrates clean Python architecture, input validation, structured logging, and safe integration with the Binance API.

---

## Features

- **Place MARKET and LIMIT orders** on Binance Futures Testnet via CLI
- **Strict input validation** — symbol format, side, order type, quantity, and price are all validated before any API call is made
- **Structured dual-channel logging** — full `DEBUG`-level logs written to `logs/trading_bot.log` and clean `INFO`-level output to the console
- **Automatic timestamp sync** — corrects for local clock drift using Binance server time to prevent `-1021` timestamp errors
- **Singleton Binance client** — the API client is created once and reused across the program to avoid redundant connections
- **Testnet URL override** — targets Binance's current Futures Demo Trading endpoint (`demo-fapi.binance.com`) which superseded the legacy testnet URL as of mid-2026
- **Comprehensive unit tests** — covers all validator functions with both valid and invalid input cases

---

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py          # Makes bot a Python package
│   ├── client.py            # Binance client initialization (singleton + clock sync)
│   ├── logging_config.py    # Dual-channel logging setup (file + console)
│   ├── orders.py            # Order placement logic with error handling
│   └── validators.py        # Input validation functions and ValidationError
├── tests/
│   ├── __init__.py
│   └── test_validators.py   # Unit tests for all validator functions
├── logs/
│   └── trading_bot.log      # Auto-generated log file (created at runtime)
├── .env                     # API credentials (never committed to version control)
├── .gitignore               # Excludes .env, venv/, __pycache__, etc.
├── cli.py                   # CLI entry point — parses arguments and runs the bot
└── requirements.txt         # Python dependencies
```

---

## Prerequisites

- Python **3.8+**
- A [Binance Futures Testnet](https://testnet.binancefuture.com/) account with API credentials

---

## Setup & Installation

### 1. Clone the repository

```bash
git clone <repository-url>
cd trading_bot
```

### 2. Create and activate a virtual environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root (or update the existing one) with your Binance Futures Testnet API credentials:

```env
BINANCE_API_KEY=your_api_key_here
BINANCE_API_SECRET=your_api_secret_here
```

> **Note:** API keys for the testnet are generated at [testnet.binancefuture.com](https://testnet.binancefuture.com/). The `.env` file is listed in `.gitignore` and must **never** be committed to version control.

---

## Usage

Run the bot from the **project root directory** using the `cli.py` entry point.

### Place a MARKET order

```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.01
```

### Place a LIMIT order

```bash
python cli.py --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.01 --price 30000
```

### CLI Arguments

| Argument     | Required | Description                                    | Accepted Values            |
|-------------|----------|------------------------------------------------|----------------------------|
| `--symbol`  | ✅ Yes   | Trading pair symbol                            | e.g. `BTCUSDT`, `ETHUSDT`  |
| `--side`    | ✅ Yes   | Order direction                                | `BUY`, `SELL` (case-insensitive) |
| `--type`    | ✅ Yes   | Order type                                     | `MARKET`, `LIMIT` (case-insensitive) |
| `--quantity`| ✅ Yes   | Order quantity (must be > 0)                   | e.g. `0.01`, `1.5`         |
| `--price`   | ⚠️ Conditional | Limit price — required for LIMIT orders, ignored for MARKET | e.g. `30000` |

### Example Output

```
--- Order Request Summary ---
Symbol:   BTCUSDT
Side:     BUY
Type:     LIMIT
Quantity: 0.01
Price:    30000
------------------------------

--- Order Response ---
Order ID:      18425718991
Status:        NEW
Executed Qty:  0.0000
Avg Price:     0.00
-----------------------

✅ Order placed successfully.
```

---

## Running Tests

Tests are located in the `tests/` directory and can be run from the project root:

```bash
python -m tests.test_validators
```

### What is tested

| Test Function                   | Description                                                       |
|---------------------------------|-------------------------------------------------------------------|
| `test_validate_symbol`          | Valid symbols, empty input, special characters                    |
| `test_validate_side`            | Case-insensitive BUY/SELL, rejects invalid sides (e.g. HOLD)     |
| `test_validate_order_type`      | Case-insensitive MARKET/LIMIT, rejects unsupported types          |
| `test_validate_quantity`        | Valid numbers, rejects zero, negative, and non-numeric values     |
| `test_validate_price`           | Price required for LIMIT, ignored for MARKET, rejects negatives   |
| `test_validate_order_input_full`| End-to-end validation of the full combined validator              |

Expected output on success:

```
✅ test_validate_symbol passed
✅ test_validate_side passed
✅ test_validate_order_type passed
✅ test_validate_quantity passed
✅ test_validate_price passed
✅ test_validate_order_input_full passed

🎉 All validator tests passed!
```

---

## Logging

All bot activity is logged in two streams simultaneously:

| Channel         | Level   | Location                    | Purpose                             |
|-----------------|---------|-----------------------------|-------------------------------------|
| File handler    | `DEBUG` | `logs/trading_bot.log`      | Full detail for review & debugging  |
| Console handler | `INFO`  | Terminal stdout             | Clean, minimal output               |

Log format:
```
2026-07-02 12:01:00 | INFO     | bot.orders | Order request | symbol=BTCUSDT side=BUY type=LIMIT quantity=0.01 price=30000.0
2026-07-02 12:01:01 | INFO     | bot.orders | Order response | {'orderId': 18421077876, 'status': 'NEW', ...}
```

The `logs/` directory is created automatically on first run if it does not exist.

---

## Architecture & Design Decisions

### Singleton Client (`bot/client.py`)
The Binance client is instantiated once and cached at module level (`_client`). Subsequent calls to `get_binance_client()` return the cached instance, avoiding repeated TCP handshakes and authentication overhead.

### Timestamp Synchronization
Binance rejects signed requests where the client timestamp differs from server time by more than ~5 seconds (error `-1021`). On client creation, the bot fetches the Binance server time and computes the offset (`server_time - local_time`), which `python-binance` automatically applies to all subsequent requests.

### Testnet URL Override
As of mid-2026, Binance migrated Futures Demo Trading to `demo-fapi.binance.com`. The `python-binance` library's built-in `testnet=True` flag still points to the legacy URL. The bot explicitly overrides `client.FUTURES_URL` to ensure API calls reach the correct endpoint.

### Input Validation Layer (`bot/validators.py`)
All user input is validated and normalized (uppercased, stripped) before reaching the API layer. Each validator raises a `ValidationError` with a descriptive message. The `orders.py` module catches `ValidationError` and wraps it into an `OrderError`, ensuring consistent error propagation to the CLI.

### Error Handling in `bot/orders.py`
Three distinct exception types are handled:
- `BinanceAPIException` / `BinanceOrderException` — API-level rejections from Binance
- `RequestException` — network-level failures (timeouts, connectivity issues)
- `Exception` — unexpected catch-all for unknown errors

All are logged and re-raised as `OrderError` for the CLI to handle cleanly.

---

## Dependencies

| Package          | Version  | Purpose                                           |
|-----------------|----------|---------------------------------------------------|
| `python-binance` | 1.0.37  | Binance REST API client for Python                |
| `python-dotenv`  | 1.2.2   | Loads environment variables from a `.env` file    |
| `requests`       | 2.34.2  | HTTP library (used internally by python-binance)  |

---

## Important Notes

- This bot operates exclusively on the **Binance Futures Testnet** — no real funds are involved.
- The `.env` file containing API credentials is excluded from version control via `.gitignore`.
- The bot does **not** implement automated trading strategies; it is a manual order-placement tool triggered via CLI arguments.
- LIMIT orders use `timeInForce=GTC` (Good-Till-Cancelled) by default.
