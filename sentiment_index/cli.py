"""CLI entrypoint for crypto-sentiment-index."""

from __future__ import annotations

import argparse
from .data import fetch_public_inputs, generate_synthetic_inputs
from .index import compute_sentiment_index


def run_cli(argv: list[str] | None = None) -> str:
    parser = argparse.ArgumentParser(description="Composite crypto Fear & Greed sentiment index.")
    parser.add_argument("--symbol", default="BTCUSDT")
    parser.add_argument("--days", type=int, default=180)
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args(argv)

    if args.offline:
        raw = generate_synthetic_inputs(days=args.days)
        src = "synthetic"
    else:
        try:
            raw = fetch_public_inputs(args.symbol, days=args.days)
            src = "binance-public"
        except Exception:
            raw = generate_synthetic_inputs(days=args.days)
            src = "synthetic-fallback"

    res = compute_sentiment_index(raw).dropna()
    last = res.iloc[-1]
    avg7 = float(res["sentiment_index"].tail(7).mean())
    avg30 = float(res["sentiment_index"].tail(30).mean())

    lines = [
        f"=== Crypto Sentiment Index | {args.symbol} ({src}) ===",
        f"Date            : {res.index[-1].strftime('%Y-%m-%d')}   Close: ${last['close']:,.2f}",
        f"Composite Index : {last['sentiment_index']:.1f} / 100  [{last['label']}]",
        f"7d Avg / 30d Avg: {avg7:.1f} / {avg30:.1f}",
        "",
        "Component Breakdown (0-100):",
        f"  Momentum   (35%): {last['momentum_score']:5.1f}",
        f"  Volatility (25%): {last['volatility_score']:5.1f}",
        f"  Volume     (15%): {last['volume_score']:5.1f}",
        f"  Funding    (25%): {last['funding_score']:5.1f}",
    ]
    out = "\n".join(lines)
    print(out)
    return out
