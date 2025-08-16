from __future__ import annotations
import pandas as pd

def generate_signals(df: pd.DataFrame,
                     rsi_enter: float = 50.0,
                     rsi_exit: float = 45.0,
                     trend_ema_len: int = 200,
                     use_macd_hist: bool = True) -> pd.DataFrame:
    """
    Baseline long/flat signal generator.
    Enter long when:
      - close > EMA(trend_ema_len)
      - RSI crosses above rsi_enter
      - MACD hist > 0 (optional filter)
    Exit when RSI < rsi_exit or MACD hist < 0
    """
    out = df.copy()
    ema_col = f"ema{trend_ema_len}"
    if ema_col not in out.columns:
        raise ValueError(f"Missing column {ema_col}. Add indicators first.")

    cond_trend = out["close"] > out[ema_col]
    rsi_cross_up = (out["rsi"] > rsi_enter) & (out["rsi"].shift(1) <= rsi_enter)

    macd_ok = out["macd_hist"] > 0 if use_macd_hist else pd.Series(True, index=out.index)

    enter = cond_trend & rsi_cross_up & macd_ok

    # Exit rules
    exit_rsi = out["rsi"] < rsi_exit
    exit_macd = out["macd_hist"] < 0 if use_macd_hist else pd.Series(False, index=out.index)
    exit_any = exit_rsi | exit_macd

    position = pd.Series(0, index=out.index, dtype=int)

    in_pos = False
    for i, (idx, row) in enumerate(out.iterrows()):
        if not in_pos and enter.iloc[i]:
            in_pos = True
            position.iloc[i] = 1
        elif in_pos and exit_any.iloc[i]:
            in_pos = False
            position.iloc[i] = 0
        else:
            position.iloc[i] = int(in_pos)

    out["signal"] = position  # 1 long, 0 flat
    out["signal_change"] = out["signal"].diff().fillna(0)
    return out
