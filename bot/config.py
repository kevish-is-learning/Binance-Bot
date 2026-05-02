"""
Centralised configuration — loads API credentials from environment
variables (or a .env file) and exposes testnet constants.
"""

import os
import logging
from pathlib import Path
from dotenv import load_dotenv

# ---------------------------------------------------------------------------
# .env loading
# ---------------------------------------------------------------------------
_ENV_PATH = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(_ENV_PATH)

# ---------------------------------------------------------------------------
# API credentials
# ---------------------------------------------------------------------------
API_KEY: str = os.getenv("API_KEY", "")
SECRET_KEY: str = os.getenv("SECRET_KEY", "")

# ---------------------------------------------------------------------------
# Testnet base URL (USDT-M Futures)
# ---------------------------------------------------------------------------
BASE_URL: str = "https://testnet.binancefuture.com"

# ---------------------------------------------------------------------------
# Logging setup
# ---------------------------------------------------------------------------
LOG_DIR = Path(__file__).resolve().parent.parent / "logs"
LOG_DIR.mkdir(exist_ok=True)
LOG_FILE = LOG_DIR / "trading_bot.log"

def get_logger(name: str) -> logging.Logger:
    """Return a logger that writes to both the console and the log file."""
    logger = logging.getLogger(name)
    if logger.handlers:          # avoid duplicate handlers on re-import
        return logger
    logger.setLevel(logging.DEBUG)

    # ---- file handler (everything) ----
    fh = logging.FileHandler(LOG_FILE, encoding="utf-8")
    fh.setLevel(logging.DEBUG)
    fh.setFormatter(logging.Formatter(
        "%(asctime)s | %(name)-18s | %(levelname)-7s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    ))

    # ---- console handler (INFO+) ----
    ch = logging.StreamHandler()
    ch.setLevel(logging.INFO)
    ch.setFormatter(logging.Formatter("%(levelname)-7s | %(message)s"))

    logger.addHandler(fh)
    logger.addHandler(ch)
    return logger
