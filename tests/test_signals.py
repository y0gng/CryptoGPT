import pandas as pd
from cryptogpt.signals import generate_signals

def test_signal_shape():
    idx = pd.date_range("2024-01-01", periods=100, freq="H", tz="UTC")
    df = pd.DataFrame({
        "open": [100 + i for i in range(100)],
        "high": [101 + i for i in range(100)],
        "low": [99 + i for i in range(100)],
        "close": [100 + i for i in range(100)],
        "volume": [1]*100,
        "ema200": [100]*100,
        "rsi": [50]*100,
        "macd_hist": [0.1]*100,
    }, index=idx)
    out = generate_signals(df)
    assert "signal" in out.columns
    assert len(out) == 100
