"""Derived metrics: returns, moving averages, 52w range, volatility."""

import pandas as pd

from app.config import TRADING_DAYS_52W


def _ensure_datetime_index(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    if "Date" in out.columns:
        out["Date"] = pd.to_datetime(out["Date"])
        out = out.set_index("Date").sort_index()
    elif not isinstance(out.index, pd.DatetimeIndex):
        out.index = pd.to_datetime(out.index)
        out = out.sort_index()
    return out


def enrich_ohlcv(df: pd.DataFrame) -> pd.DataFrame:
    """Add daily_return, ma_7, rolling 52w high/low, volatility_20d."""
    d = _ensure_datetime_index(df)
    for col in ("Open", "High", "Low", "Close"):
        if col not in d.columns:
            raise ValueError(f"Missing column: {col}")
    d = d[["Open", "High", "Low", "Close"] + [c for c in ("Volume",) if c in d.columns]]

    d["daily_return"] = (d["Close"] - d["Open"]) / d["Open"]
    d["ma_7"] = d["Close"].rolling(window=7, min_periods=1).mean()
    d["week_52_high"] = d["High"].rolling(window=TRADING_DAYS_52W, min_periods=1).max()
    d["week_52_low"] = d["Low"].rolling(window=TRADING_DAYS_52W, min_periods=1).min()

    # Custom: 20-day rolling volatility of daily close-to-close returns
    close_ret = d["Close"].pct_change()
    d["volatility_20d"] = close_ret.rolling(window=20, min_periods=20).std()

    d = d.reset_index()
    if d.columns[0] != "Date":
        d = d.rename(columns={d.columns[0]: "Date"})
    d["Date"] = d["Date"].dt.strftime("%Y-%m-%d")
    return d


def summary_stats(enriched: pd.DataFrame) -> dict:
    """Latest row 52w metrics and average close over full series."""
    if enriched.empty:
        return {}
    last = enriched.iloc[-1]
    avg_close = float(enriched["Close"].mean())
    return {
        "week_52_high": float(last["week_52_high"]) if pd.notna(last["week_52_high"]) else None,
        "week_52_low": float(last["week_52_low"]) if pd.notna(last["week_52_low"]) else None,
        "average_close": avg_close,
        "latest_volatility_20d": float(last["volatility_20d"])
        if pd.notna(last.get("volatility_20d"))
        else None,
    }


def compare_symbols(df1: pd.DataFrame, df2: pd.DataFrame, name1: str, name2: str) -> dict:
    """Align on date and report correlation of daily returns + recent closes."""
    a = _ensure_datetime_index(df1)[["Close"]].rename(columns={"Close": name1})
    b = _ensure_datetime_index(df2)[["Close"]].rename(columns={"Close": name2})
    merged = a.join(b, how="inner").dropna()
    if merged.empty:
        return {"error": "No overlapping dates between symbols."}

    r1 = merged[name1].pct_change()
    r2 = merged[name2].pct_change()
    valid = r1.notna() & r2.notna()
    corr = float(r1[valid].corr(r2[valid])) if valid.sum() > 2 else None

    return {
        "symbol1": name1,
        "symbol2": name2,
        "overlapping_days": int(len(merged)),
        "return_correlation": corr,
        "latest": {
            name1: float(merged[name1].iloc[-1]),
            name2: float(merged[name2].iloc[-1]),
        },
    }
