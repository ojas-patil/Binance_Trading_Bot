# 🤖 Binance Futures Testnet Trading Bot

A Python CLI trading bot for placing **Market**, **Limit**, and **Stop-Limit** orders on the Binance Futures Testnet (USDT-M).

## Features

- **Market Orders** – execute immediately at current market price
- **Limit Orders** – set a specific price for execution
- **Stop-Limit Orders** *(bonus)* – trigger a limit order when price hits a threshold
- **Two CLI Modes**: direct command or interactive guided prompts
- **Structured Logging** – dual output to file (DEBUG) and colored console (INFO)
- **Input Validation** – comprehensive validation with clear error messages
- **Error Handling** – graceful handling of API errors, network failures, and invalid input

## Prerequisites

- Python 3.9+
- Binance Futures Testnet account ([Register here](https://testnet.binancefuture.com))
- Testnet API Key and Secret

## Setup

### 1. Clone the repository

```bash
git clone https://github.com/yourusername/trading_bot.git
cd trading_bot
```

### 2. Create a virtual environment (recommended)

```bash
python3 -m venv venv
source venv/bin/activate  # macOS/Linux
# or: venv\Scripts\activate  # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure API credentials

```bash
cp .env.example .env
```

Edit `.env` and add your Binance Futures Testnet API credentials:

```env
BINANCE_API_KEY=your_actual_api_key
BINANCE_API_SECRET=your_actual_api_secret
```

> ⚠️ **Never commit your `.env` file.** It's already in `.gitignore`.

## Usage

### Direct Command Mode

Place orders directly from the command line:

**Market Order (BUY)**
```bash
python cli.py order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

**Market Order (SELL)**
```bash
python cli.py order --symbol BTCUSDT --side SELL --type MARKET --quantity 0.001
```

**Limit Order**
```bash
python cli.py order --symbol BTCUSDT --side BUY --type LIMIT --quantity 0.001 --price 50000
```

**Stop-Limit Order** *(bonus)*
```bash
python cli.py order --symbol BTCUSDT --side SELL --type STOP_LIMIT --quantity 0.001 --price 48000 --stop-price 49000
```

### Interactive Mode

Guided prompts for order placement:

```bash
python cli.py interactive
```

### Help

```bash
python cli.py --help
python cli.py order --help
```

## Example Output

```
╭──── 🤖 Binance Futures Testnet Trading Bot ────╮
│                Placing order...                  │
╰──────────────────────────────────────────────────╯

        📋 Order Request Summary
┌─────────────┬──────────┐
│ Parameter   │ Value    │
├─────────────┼──────────┤
│ Symbol      │ BTCUSDT  │
│ Side        │ BUY      │
│ Type        │ MARKET   │
│ Quantity    │ 0.001    │
└─────────────┴──────────┘

           ✅ Order Response
┌──────────────────┬──────────────┐
│ Field            │ Value        │
├──────────────────┼──────────────┤
│ Order ID         │ 123456789    │
│ Symbol           │ BTCUSDT      │
│ Side             │ BUY          │
│ Type             │ MARKET       │
│ Status           │ FILLED       │
│ Executed Qty     │ 0.001        │
│ Avg Price        │ 97500.00     │
└──────────────────┴──────────────┘

✅ Market order placed successfully!
```

## Project Structure

```
trading_bot/
├── bot/
│   ├── __init__.py          # Package init
│   ├── client.py            # Binance REST API client (HMAC-SHA256 signing)
│   ├── orders.py            # Order placement logic (market, limit, stop-limit)
│   ├── validators.py        # Input validation
│   └── logging_config.py    # Dual logging setup (file + console)
├── cli.py                   # CLI entry point (Typer-based)
├── logs/                    # Log files (auto-created)
│   └── trading_bot.log
├── .env.example             # API credential template
├── .gitignore
├── requirements.txt
└── README.md
```

## Logging

All API requests, responses, and errors are logged to `logs/trading_bot.log` at DEBUG level. Console output shows INFO-level messages with color formatting.

Sample log entries are included in the `logs/` directory after running any order command.

## Assumptions

1. **Testnet only** – This bot is designed exclusively for the Binance Futures Testnet. Do NOT use with real credentials on mainnet.
2. **USDT-M Futures** – All orders are placed on USDT-margined futures contracts.
3. **Single symbol per command** – Each invocation handles one order at a time.
4. **Default `timeInForce`** – Limit and Stop-Limit orders default to `GTC` (Good Till Cancelled).
5. **No position management** – The bot places orders but does not track or manage open positions.
6. **Python 3.9+** – Uses type hints and features available in Python 3.9 and above.

## Dependencies

| Package        | Purpose                                |
|----------------|----------------------------------------|
| `requests`     | HTTP client for Binance REST API       |
| `typer[all]`   | CLI framework with rich integration    |
| `rich`         | Colored console output and tables      |
| `python-dotenv`| Load API keys from `.env` file         |

## License

MIT
