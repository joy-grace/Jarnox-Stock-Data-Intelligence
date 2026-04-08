from fastapi import APIRouter, HTTPException, Query

from app.services import data_service
from app.services.stock_service import compare_symbols, summary_stats

router = APIRouter()


@router.get("/companies")
def companies():
    symbols = data_service.list_available_symbols()
    if not symbols:
        raise HTTPException(
            status_code=503,
            detail="No stock CSV files in data/raw. Run: python scripts/fetch_data.py",
        )
    return symbols


@router.get("/data/{symbol}")
def data_symbol(symbol: str, days: int = Query(30, ge=1, le=500)):
    try:
        rows = data_service.last_n_days(symbol, n=days)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e
    if not rows:
        raise HTTPException(status_code=404, detail="No rows for symbol")
    return rows


@router.get("/summary/{symbol}")
def summary(symbol: str):
    try:
        df = data_service.load_processed(symbol)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e
    stats = summary_stats(df)
    if not stats:
        raise HTTPException(status_code=404, detail="Empty dataset")
    return {
        "symbol": symbol.upper(),
        "week_52_high": stats["week_52_high"],
        "week_52_low": stats["week_52_low"],
        "average_price": stats["average_close"],
        "volatility_20d": stats["latest_volatility_20d"],
    }


@router.get("/compare")
def compare(
    symbol1: str = Query(..., description="First symbol, e.g. INFY"),
    symbol2: str = Query(..., description="Second symbol, e.g. TCS"),
):
    s1, s2 = symbol1.upper(), symbol2.upper()
    try:
        raw1 = data_service.load_raw(s1)
        raw2 = data_service.load_raw(s2)
    except FileNotFoundError as e:
        raise HTTPException(status_code=404, detail=str(e)) from e
    result = compare_symbols(raw1, raw2, s1, s2)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return result
