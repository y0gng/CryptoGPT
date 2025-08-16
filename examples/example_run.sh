#!/usr/bin/env bash
set -e
cryptogpt signal --symbol BTC/USDT --timeframe 1h --limit 500 --export
cryptogpt backtest --symbol BTC/USDT --timeframe 1h --limit 1000 --export
