from __future__ import annotations
import pandas as pd

def backtest_long_only(df: pd.DataFrame, fee: float = 0.0004) -> dict:
    """
    Simple long/flat backtest on close prices using 'signal' column.
    fee: proportional fee per trade side (e.g., 0.0004 = 4 bps).
    """
    if "signal" not in df.columns:
        raise ValueError("Expected 'signal' column. Generate signals first.")

    out = df.copy()

    # Trade when signal changes
    change = out["signal"].diff().fillna(0)
    buy = change > 0
    sell = change < 0

    price = out["close"]
    ret = price.pct_change().fillna(0.0)

    # Position returns
    strat_ret = ret * out["signal"].shift(1).fillna(0.0)

    # Apply fees on entries/exits
    fees = (buy.astype(float) + sell.astype(float)) * fee
    strat_ret = strat_ret - fees

    equity = (1 + strat_ret).cumprod()
    out["equity"] = equity

    # Stats
    total_return = equity.iloc[-1] - 1
    # daily resample if possible (index is tz-aware from fetch_ohlcv)
    try:
        daily_ret = strat_ret.resample("1D").sum()
        sharpe_like = daily_ret.mean() / (daily_ret.std() + 1e-9) * (252 ** 0.5)
    except Exception:
        sharpe_like = strat_ret.mean() / (strat_ret.std() + 1e-9) * (252 ** 0.5)

    # naive winrate approximation: next-bar up while in position
    wins = ((price.pct_change().shift(-1) > 0) & (out["signal"] == 1)).sum()
    losses = ((price.pct_change().shift(-1) <= 0) & (out["signal"] == 1)).sum()
    winrate = wins / max(1, (wins + losses))

    return {
        "total_return": float(total_return),
        "sharpe_like": float(sharpe_like),
        "winrate": float(winrate),
        "trades": int((buy | sell).sum()),
        "equity_curve": out[["equity"]],
        "annotated": out,
    }
