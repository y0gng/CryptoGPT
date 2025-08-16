from __future__ import annotations
from pathlib import Path
import typer
from rich.console import Console
from rich.table import Table

from .data import fetch_ohlcv
from .indicators import add_indicators
from .signals import generate_signals
from .backtest import backtest_long_only

app = typer.Typer(add_completion=False, no_args_is_help=True)
console = Console()

def _export(df, name: str):
    out_dir = Path("outputs")
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{name}.csv"
    df.to_csv(path, index=True)
    console.print(f"[bold green]Saved[/] {path}")

@app.command()
def signal(
    symbol: str = typer.Option("BTC/USDT", help="Trading pair (e.g., BTC/USDT)."),
    timeframe: str = typer.Option("1h", help="Candle timeframe (e.g., 15m, 1h, 4h, 1d)."),
    limit: int = typer.Option(500, help="Number of candles to fetch."),
    exchange: str = typer.Option("binance", help="Exchange id (ccxt)"),
    export: bool = typer.Option(False, help="Export annotated dataframe to CSV."),
    rsi_enter: float = typer.Option(50.0, help="RSI threshold to enter long."),
    rsi_exit: float = typer.Option(45.0, help="RSI threshold to exit."),
    use_macd_hist: bool = typer.Option(True, help="Use MACD histogram filter."),
):
    \"\"\"Generate prediction signals (long/flat) from OHLCV data.\"\"\"
    df = fetch_ohlcv(symbol=symbol, timeframe=timeframe, limit=limit, exchange_id=exchange)
    df = add_indicators(df)
    df = generate_signals(df, rsi_enter=rsi_enter, rsi_exit=rsi_exit, use_macd_hist=use_macd_hist)

    # Show last 10 rows
    table = Table(title="Signals (last 10 rows)")
    for col in ["open","high","low","close","rsi","macd_hist","ema200","signal","signal_change"]:
        table.add_column(col)
    for _, row in df.tail(10).iterrows():
        vals = []
        for c in ["open","high","low","close","rsi","macd_hist","ema200","signal","signal_change"]:
            v = row.get(c, "")
            if isinstance(v, (int, float)):
                vals.append(f\"{v:.6g}\")
            else:
                vals.append(str(v))
        table.add_row(*vals)
    console.print(table)

    if export:
        _export(df, f\"signals_{symbol.replace('/','-')}_{timeframe}\")

@app.command()
def backtest(
    symbol: str = typer.Option("BTC/USDT", help="Trading pair."),
    timeframe: str = typer.Option("1h", help="Candle timeframe."),
    limit: int = typer.Option(1000, help="Number of candles to fetch."),
    exchange: str = typer.Option("binance", help="Exchange id (ccxt)."),
    fee: float = typer.Option(0.0004, help="Proportional fee per side."),
    export: bool = typer.Option(False, help="Export annotated dataframe + equity curve CSVs."),
):
    \"\"\"Backtest the baseline long/flat strategy using generated signals.\"\"\"
    df = fetch_ohlcv(symbol=symbol, timeframe=timeframe, limit=limit, exchange_id=exchange)
    df = add_indicators(df)
    df = generate_signals(df)
    res = backtest_long_only(df, fee=fee)

    # Stats table
    table = Table(title="Backtest stats")
    table.add_column("Metric")
    table.add_column("Value")

    table.add_row("Total Return", f\"{res['total_return']:.2%}\")
    table.add_row("Sharpe-like", f\"{res['sharpe_like']:.3f}\")
    table.add_row("Win rate", f\"{res['winrate']:.2%}\")
    table.add_row("Trades", f\"{res['trades']}\")

    console.print(table)

    if export:
        _export(res["equity_curve"], f\"equity_{symbol.replace('/','-')}_{timeframe}\")
        _export(res["annotated"], f\"annotated_{symbol.replace('/','-')}_{timeframe}\")

if __name__ == "__main__":
    app()
