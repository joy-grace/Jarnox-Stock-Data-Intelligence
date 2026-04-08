"""
Enrich all raw CSVs (daily return, MA7, 52w high/low, volatility) -> data/processed/.
Run from project root: python scripts/clean_data.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from app.services import data_service


def main():
    symbols = data_service.list_available_symbols()
    if not symbols:
        print("No files in data/raw/. Run scripts/fetch_data.py first.")
        return
    for s in symbols:
        try:
            p = data_service.write_processed(s)
            print(f"OK {s} -> {p}")
        except Exception as e:
            print(f"FAIL {s}: {e}")


if __name__ == "__main__":
    main()
