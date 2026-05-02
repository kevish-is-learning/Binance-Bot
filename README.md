# DGN.trade — Binance Futures Testnet Bot 🚀

A lightweight Python trading bot for the [Binance Futures Testnet (USDT-M)](https://testnet.binancefuture.com) coupled with a modern **Next.js web frontend** featuring a sleek, GenZ interface.

---

## 🌟 Features

| Component | Features |
|---|---|
| **Python Core (Backend)** | Market / Limit / Stop orders · Dual-sink logging (`trading_bot.log` + console) · Automated input validation & Error handling |
| **Next.js Web UI** | Modern "DGN.trade" UI with Tailwind CSS · Real-time price fetching · Click-to-trade executions · Built-in glowing terminal logger |
| **Integrations** | Seamless integration: The Next.js API routes trigger the Python CLI backend in the background. |

---

## 📂 Project Structure

```text
assignment/
├── cli.py               # CLI entry-point (Click + Rich)
├── bot/                 # Python backend structure
│   ├── client.py        # Low-level API client (HMAC signing, HTTP)
│   ├── config.py        # .env loading & logger factory
│   ├── orders.py        # Order service layer (market/limit/stop)
│   └── validators.py    # Input validation helpers
├── logs/                # Auto-generated log files
├── frontend/            # Next.js Web UI
│   ├── src/app/         # Next.js App Router (page.js, API routes)
│   ├── package.json     # Node dependencies
│   └── tailwind.config  # Custom styling definitions
├── .env                 # API credentials (not committed)
├── requirements.txt     # Python dependencies
└── README.md
```

---

## 🛠 Setup & Installation

### 1. Prerequisites

- **Python 3.10+**
- **Node.js (v18+)** and `npm`
- A [Binance Futures Testnet](https://testnet.binancefuture.com) account with API credentials

### 2. Configure API Credentials

Create a `.env` file in the project root:

```env
API_KEY=your_testnet_api_key_here
SECRET_KEY=your_testnet_secret_key_here
```

### 3. Setup Python Backend

```bash
# Create and activate a virtual environment
python3 -m venv venv
source venv/bin/activate   # macOS/Linux
# .\venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt
```

### 4. Setup & Run Next.js Frontend

Open a new terminal window:

```bash
cd frontend
npm install
npm run dev
```
👉 **Open [http://localhost:3000](http://localhost:3000) in your browser!**

---

## 🖥 Command Line Interface (CLI) Usage

If you prefer the terminal, you can run the bot directly via the CLI (ensure your `venv` is active).

**Check the current price**
```bash
python3 cli.py price BTCUSDT
```

**Place a Market order**
```bash
python3 cli.py order --symbol BTCUSDT --side BUY --type MARKET --quantity 0.001
```

**Place a Limit order**
```bash
python3 cli.py order --symbol ETHUSDT --side SELL --type LIMIT --quantity 0.01 --price 4200
```

**Place a Stop order**
```bash
python3 cli.py order --symbol BTCUSDT --side SELL --type STOP \
    --quantity 0.001 --price 92000 --stop-price 92500
```

**View help**
```bash
python3 cli.py --help
python3 cli.py order --help
```

---

## 🎨 Example CLI Output

```text
   Order Request
┌─────────┬────────┐
│ Symbol  │ BTCUSDT│
│ Side    │ BUY    │
│ Type    │ MARKET │
│ Quantity│ 0.001  │
└─────────┴────────┘

         Order Response
┌──────────────┬───────────────┐
│ Order ID     │ 13096915791   │
│ Symbol       │ BTCUSDT       │
│ Side         │ BUY           │
│ Type         │ MARKET        │
│ Status       │ NEW           │
│ Time In Force│ GTC           │
│ Original Qty │ 0.0010        │
│ Executed Qty │ 0.0000        │
│ Working Type │ CONTRACT_PRICE│
└──────────────┴───────────────┘
✓ Order placed successfully.
```

---

## 📝 Logging & Diagnostics

- **Web UI:** Shows live terminal outputs directly inside the browser's console output window.
- **Python CLI:** All API activity is logged to `logs/trading_bot.log` with full request parameters and response bodies (`DEBUG`). The console shows `INFO`-level summaries only.

---

## ⚙️ Assumptions & Notes

1. **Testnet only** — all API calls target `https://testnet.binancefuture.com`. No production endpoints are used.
2. **USDT-M Futures** — the bot uses the `/fapi/v1/` endpoints.
3. **Direct REST calls** — uses `httpx` for HTTP with manual HMAC-SHA256 signing (no heavy `python-binance` dependency).
4. **Security** — The Next.js backend API executes the python CLI process safely locally. Never expose this demo directly to the internet without auth.