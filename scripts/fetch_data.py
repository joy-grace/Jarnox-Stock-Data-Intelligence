"""
Download daily OHLCV from Yahoo Finance (NSE: SYMBOL.NS) into data/raw/.
Run from project root: python scripts/fetch_data.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.config import DEFAULT_SYMBOLS
from app.services.data_service import fetch_and_save_symbol


def main():
    symbols = sys.argv[1:] if len(sys.argv) > 1 else list(DEFAULT_SYMBOLS)
    for s in symbols:
        try:
            p = fetch_and_save_symbol(s, period="2y")
            print(f"OK {s} -> {p}")
        except Exception as e:
            print(f"FAIL {s}: {e}")


if __name__ == "__main__":
    main()
