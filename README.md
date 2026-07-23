# ⚡ Binance Futures Testnet Trading Bot

A production-grade Python application designed to place Market, Limit, and Stop-Limit orders on **Binance Futures Testnet (USDT-M)**. Features structured code architecture, strict input validation, rotating file logging, a rich CLI, interactive Web UI Dashboard, and full unit test coverage.

---

## 🌟 Features

- **Core Order Types**: Market and Limit orders on USDT-M Futures (`https://testnet.binancefuture.com`).
- **Bonus Order Type**: Stop-Limit order execution (`type=STOP`).
- **Dual User Interfaces**:
  - **CLI Interface (`cli.py`)**: Command-line execution with argument flags, interactive prompt mode, and formatted `rich` tables.
  - **Web UI Dashboard (`app.py`)**: Interactive dark-mode dashboard with order entry forms, connection health checks, order response inspector, and live log reader.
- **Robust Exception & Validation Handling**: Pre-flight validation for symbol format, order side, quantity, limit/stop prices, and detailed Binance API error parsing (e.g. status code, error code, error message).
- **Structured Logging**: Automatic rotation logging to `logs/trading_bot.log` capturing request parameters, HMAC signatures, HTTP responses, and tracebacks.
- **Dry-Run Mode**: Built-in mock simulator allowing full end-to-end testing without needing live API keys.

---

## 📁 Project Structure

```
assign-23-07/
├── trading_bot/
│   ├── __init__.py
│   ├── config.py           # Configuration & environment variable loader
│   ├── logging_config.py   # Dual file/console structured logging with rotation
│   ├── validators.py       # Input validation for symbols, sides, quantities & prices
│   ├── client.py           # Binance Futures REST Client & HMAC-SHA256 request signing
│   └── orders.py           # High-level order placement manager & formatter
├── app.py                  # Web UI Dashboard (Streamlit)
├── cli.py                  # Command Line Interface (argparse + rich)
├── tests/
│   ├── test_validators.py  # Unit tests for validation rules
│   ├── test_client.py      # Unit tests for REST client & signature algorithm
│   └── test_orders.py      # Unit tests for order creation logic
├── logs/                   # Log directory (auto-created)
│   └── trading_bot.log
├── .env.example            # Environment variables template
├── requirements.txt        # Dependencies
└── README.md               # Documentation
```

---

## 🚀 Setup Instructions

### 1. Prerequisites
- **Python 3.8+** installed.
- Binance Futures Testnet Account & API Keys (optional for dry-run testing):
  1. Register at [Binance Futures Testnet](https://testnet.binancefuture.com).
  2. Generate API Key and Secret.

### 2. Installation
Clone the repository and install dependencies:

```bash
git clone https://github.com/Aryanuser07/exp2.git
cd exp2

# Create virtual environment (recommended)
python -m venv venv
# On Windows:
venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate

# Install requirements
pip install -r requirements.txt
```

### 3. Environment Setup
Copy `.env.example` to `.env` and fill in your Binance Testnet API credentials:

```bash
cp .env.example .env
```

Edit `.env`:
```ini
BINANCE_API_KEY=your_actual_testnet_api_key
BINANCE_API_SECRET=your_actual_testnet_api_secret
BINANCE_BASE_URL=https://testnet.binancefuture.com
```

---

## 💻 CLI Usage & Examples

### 1. Market Order (BUY)
```bash
python cli.py --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001 --dry-run
```

### 2. Limit Order (SELL)
```bash
python cli.py --symbol BTCUSDT --side SELL --type LIMIT --quantity 0.001 --price 95000 --dry-run
```

### 3. Stop-Limit Order (BUY Bonus Order Type)
```bash
python cli.py --symbol BTCUSDT --side BUY --type STOP_LIMIT --quantity 0.001 --price 94000 --stop-price 94500 --dry-run
```

### 4. Interactive Step-by-Step Mode
```bash
python cli.py --interactive
```

---

## 🌐 Web UI Dashboard Usage

Launch the interactive dark-mode Web UI:

```bash
python -m streamlit run app.py
```
Open your browser at `http://localhost:8501`.

**Features in Web UI:**
- Ping testnet endpoint to check status.
- Place MARKET, LIMIT, or STOP-LIMIT orders via form input.
- Toggle between live testnet execution and Dry-Run simulation mode.
- View real-time JSON response payloads and execution metrics.
- Inspect application logs directly in the browser.

---

## 🧪 Running Unit Tests

To run the complete test suite:

```bash
pytest tests/ -v
```

---

## 📝 Sample Log File Output (`logs/trading_bot.log`)

```log
[2026-07-23 14:50:00] [INFO] [trading_bot:orders.py:45]: Order input validation passed for BTCUSDT BUY MARKET
[2026-07-23 14:50:01] [INFO] [trading_bot:client.py:65]: [DRY-RUN] Simulating order placement with params: {'symbol': 'BTCUSDT', 'side': 'BUY', 'quantity': 0.001, 'type': 'MARKET'}
[2026-07-23 14:50:01] [INFO] [trading_bot:client.py:90]: [DRY-RUN] Order Response generated successfully: OrderID=1784803801000
[2026-07-23 14:50:01] [INFO] [trading_bot:client.py:115]: Order executed successfully on Binance Testnet: OrderID=1784803801000, Status=FILLED
```

---

## 📌 Key Assumptions

1. **Testnet Scope**: All API interactions target `https://testnet.binancefuture.com` (USDT-M Futures).
2. **Precision & Quantity**: Default minimum quantity filter assumes standard BTCUSDT contracts (`0.001` step size).
3. **Time-In-Force**: Limit orders default to `GTC` (Good-Till-Cancel).
4. **Dry-Run Mode**: Allows non-destructive execution and test verification when API credentials are omitted or `--dry-run` flag is passed.
