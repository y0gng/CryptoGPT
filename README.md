# CryptoGPT
https://x.com/CryptoGPTAISol
**CryptoGPT** is a small, hackable utility that fetches crypto price data, computes indicators (RSI, MACD, EMAs), emits **prediction signals**, and lets you do quick **backtests** — all from a simple CLI.

> ⚠️ **Not financial advice.** For research and educational use only.

---

## Features

- Pull historical OHLCV from supported exchanges via `ccxt` (default: Binance).
- Compute popular indicators with `ta`:
  - RSI, MACD, EMA(12/26), EMA(200), ATR.
- Rule-based **long/flat** signals combining momentum + trend filters.
- Lightweight **backtest** with win-rate, Sharpe-like stat, and equity curve CSV.
- CSV outputs you can feed to your own dashboards.
- Easily extensible Python package (`src/cryptogpt/*`).

---

## Quickstart

### 1) Install

```bash
# Python 3.10+ recommended
pip install -e .
```

If you don't have a virtualenv yet:

```bash
python -m venv .venv
source .venv/bin/activate  # Windows: .venv\Scripts\activate
pip install -e .
```

### 2) Examples

Fetch and signal on 1h candles for BTC/USDT:

```bash
cryptogpt signal --symbol BTC/USDT --timeframe 1h --limit 500
```

Backtest a simple strategy using those signals:

```bash
cryptogpt backtest --symbol BTC/USDT --timeframe 1h --limit 1000 --fee 0.0004
```

Export to CSVs in `outputs/` (created automatically):

```bash
cryptogpt signal --symbol ETH/USDT --export
cryptogpt backtest --symbol ETH/USDT --export
```

### 3) Configure

Most options have sensible defaults. Run:

```bash
cryptogpt --help
cryptogpt signal --help
cryptogpt backtest --help
```

You can switch exchanges, tweak strategy thresholds, and more.

---

## Strategy (baseline)

- **Trend filter**: price > EMA(200).
- **Momentum**: RSI crosses above 50 and MACD histogram turns positive.
- **Exit**: RSI falls below 45 or MACD histogram turns negative.
- **Positioning**: long/flat (no shorts) to keep it simple.

Edit `src/cryptogpt/signals.py` to change rules.

---

## Development

Run tests:

```bash
pytest -q
```

Code style:

```bash
pip install ruff
ruff check src tests
```

---

## Disclaimer

This is **not** investment advice. Use at your own risk.
