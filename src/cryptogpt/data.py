from __future__ import annotations
import time
from typing import Optional
import pandas as pd
import ccxt

def fetch_ohlcv(
    symbol: str = "BTC/USDT",
    timeframe: str = "1h",
    limit: int = 500,
    exchange_id: str = "binance",
    since: Optional[int] = None,
    pause: float = 0.8,
) -> pd.DataFrame:
    """
    Fetch OHLCV data using ccxt and return a pandas DataFrame with datetime index.
    Will loop in batches (up to 1000 per call) until 'limit' candles are fetched or
    exchange stops returning new rows.
    """
    ex_class = getattr(ccxt, exchange_id)
    ex = ex_class({"enableRateLimit": True})
    all_rows = []
    remaining = limit

    while remaining > 0:
        batch_limit = min(1000, remaining)
        rows = ex.fetch_ohlcv(symbol, timeframe=timeframe, since=since, limit=batch_limit)
        if not rows:
            break
        all_rows.extend(rows)
        remaining -= len(rows)
        if since is None and len(rows) > 1:
            since = rows[-1][0] + 1
        time.sleep(pause)
        if len(rows) < batch_limit:
            break

    if not all_rows:
        raise RuntimeError("No OHLCV data returned. Check symbol/timeframe/exchange.")

    df = pd.DataFrame(all_rows, columns=["timestamp","open","high","low","close","volume"])
    df["timestamp"] = pd.to_datetime(df["timestamp"], unit="ms", utc=True)
    df = df.set_index("timestamp").sort_index()
    return df
