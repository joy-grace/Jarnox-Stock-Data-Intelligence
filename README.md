# Stock Data Intelligence Dashboard

Mini stock analysis stack: collect NSE daily prices, process with **Pandas** (returns, moving averages, 52-week range, **20-day volatility**), expose **FastAPI** endpoints, and an optional **Chart.js** UI.

## Setup

```bash
cd "path/to/jarnox"
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## 1. Fetch data

Downloads `SYMBOL.NS` from Yahoo Finance into `data/raw/`:

```bash
python scripts/fetch_data.py
```

Optional: pass symbols explicitly:

```bash
python scripts/fetch_data.py RELIANCE TCS INFY
```

## 2. Clean / enrich (optional cache)

Writes processed CSVs with derived columns to `data/processed/`:

```bash
python scripts/clean_data.py
```

The API also enriches on the fly if a processed file is missing.

## 3. Run the server

```bash
python run.py
```

- API docs: [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs)
- Dashboard: [http://127.0.0.1:8000/ui/](http://127.0.0.1:8000/ui/)

## API

| Method | Path | Description |
|--------|------|-------------|
| GET | `/companies` | List symbols (from `data/raw/*.csv`) |
| GET | `/data/{symbol}?days=30` | Last N rows with OHLCV + derived fields |
| GET | `/summary/{symbol}` | 52w high/low, average close, volatility |
| GET | `/compare?symbol1=&symbol2=` | Overlap stats + return correlation |

### Derived fields (Pandas)

- **daily_return**: `(Close - Open) / Open`
- **ma_7**: 7-day rolling mean of close
- **week_52_high** / **week_52_low**: rolling max/min over 252 trading sessions
- **volatility_20d** (custom): rolling std of daily close-to-close returns

## Project layout

```
jarnox/
├── app/
│   ├── main.py
│   ├── config.py
│   ├── api/routes.py
│   └── services/
│       ├── data_service.py
│       └── stock_service.py
├── scripts/
│   ├── fetch_data.py
│   └── clean_data.py
├── data/raw/          # gitignored CSVs after fetch
├── data/processed/
├── frontend/          # static dashboard
├── requirements.txt
└── run.py
```

## Note on `.gitignore`

`*.csv` is ignored so you do not commit market data; keep `data/raw/.gitkeep` for folder structure.
