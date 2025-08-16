from __future__ import annotations
import pandas as pd
import ta

def add_indicators(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()

    # EMAs
    out["ema12"] = out["close"].ewm(span=12, adjust=False).mean()
    out["ema26"] = out["close"].ewm(span=26, adjust=False).mean()
    out["ema200"] = out["close"].ewm(span=200, adjust=False).mean()

    # RSI
    out["rsi"] = ta.momentum.RSIIndicator(close=out["close"], window=14).rsi()

    # MACD
    macd = ta.trend.MACD(close=out["close"])
    out["macd"] = macd.macd()
    out["macd_signal"] = macd.macd_signal()
    out["macd_hist"] = macd.macd_diff()

    # ATR
    atr = ta.volatility.AverageTrueRange(high=out["high"], low=out["low"], close=out["close"], window=14)
    out["atr"] = atr.average_true_range()

    return out
