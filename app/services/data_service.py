"""Load raw CSV, optional fetch, return processed frames."""

from pathlib import Path

import pandas as pd
import yfinance as yf

from app.config import DATA_PROCESSED, DATA_RAW, DEFAULT_SYMBOLS
from app.services.stock_service import enrich_ohlcv


def _symbol_path(symbol: str) -> Path:
    base = symbol.upper().replace(".NS", "").replace(".BO", "")
    return DATA_RAW / f"{base}.csv"


def list_available_symbols() -> list[str]:
    if not DATA_RAW.exists():
        return []
    names = []
    for p in sorted(DATA_RAW.glob("*.csv")):
        names.append(p.stem.upper())
    return names


def load_raw(symbol: str) -> pd.DataFrame:
    path = _symbol_path(symbol)
    if not path.exists():
        raise FileNotFoundError(f"No data file for {symbol}: {path}")
    df = pd.read_csv(path)
    if "Date" not in df.columns and df.index.name != "Date":
        # yfinance export uses first column as date sometimes
        if df.columns[0].lower() in ("date", "datetime"):
            df = df.rename(columns={df.columns[0]: "Date"})
    return df


def load_processed(symbol: str) -> pd.DataFrame:
    base = symbol.upper().replace(".NS", "").replace(".BO", "")
    proc = DATA_PROCESSED / f"{base}.csv"
    if proc.exists():
        return pd.read_csv(proc)
    raw = load_raw(symbol)
    return enrich_ohlcv(raw)


def last_n_days(symbol: str, n: int = 30) -> list[dict]:
    df = load_processed(symbol)
    if "Date" in df.columns:
        df["_sort"] = pd.to_datetime(df["Date"])
        df = df.sort_values("_sort").drop(columns=["_sort"])
    tail = df.tail(n)
    return tail.to_dict(orient="records")


def fetch_and_save_symbol(ticker_suffix: str, period: str = "2y") -> Path:
    """
    ticker_suffix: e.g. RELIANCE -> downloads RELIANCE.NS
    """
    sym = ticker_suffix.upper().replace(".NS", "").replace(".BO", "")
    ticker = f"{sym}.NS"
    DATA_RAW.mkdir(parents=True, exist_ok=True)
    t = yf.Ticker(ticker)
    df = t.history(period=period, interval="1d", auto_adjust=False)
    if df.empty:
        raise RuntimeError(f"No data from yfinance for {ticker}")
    df = df.reset_index()
    df = df.rename(columns={"Datetime": "Date", "index": "Date"})
    if "Date" not in df.columns and len(df.columns) > 0:
        df = df.rename(columns={df.columns[0]: "Date"})
    df["Date"] = pd.to_datetime(df["Date"], utc=True).dt.strftime("%Y-%m-%d")
    keep = [c for c in ("Date", "Open", "High", "Low", "Close", "Volume") if c in df.columns]
    df = df[keep]
    path = DATA_RAW / f"{sym}.csv"
    df.to_csv(path, index=False)
    return path


def write_processed(symbol: str) -> Path:
    raw = load_raw(symbol)
    enriched = enrich_ohlcv(raw)
    DATA_PROCESSED.mkdir(parents=True, exist_ok=True)
    base = symbol.upper().replace(".NS", "").replace(".BO", "")
    out = DATA_PROCESSED / f"{base}.csv"
    enriched.to_csv(out, index=False)
    return out


def default_seed_symbols() -> None:
    """Fetch DEFAULT_SYMBOLS if raw folder empty (optional helper)."""
    if list_available_symbols():
        return
    for s in DEFAULT_SYMBOLS:
        try:
            fetch_and_save_symbol(s)
        except Exception:
            continue
