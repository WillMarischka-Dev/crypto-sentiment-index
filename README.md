# Crypto Sentiment Index

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![License: MIT](https://img.shields.io/badge/License-MIT-10B981.svg)

Builds a composite 0-100 Fear & Greed style sentiment index from price momentum, volatility, volume, and funding using public data.

## Features

- Four transparent public-data pillars: Momentum (35%, RSI + EMA distance), Volatility Stress (25%, inverted realized vol rank), Signed Volume Impulse (15%), and Perp Funding Heat (25%).
- Maps composite scores into `EXTREME_FEAR`, `FEAR`, `NEUTRAL`, `GREED`, and `EXTREME_GREED`.
- Custom pillar weights via `SentimentWeights`.
- Fetches public Binance spot candles and futures funding history with an offline synthetic generator.

## Install

```bash
git clone https://github.com/WillMarischka-Dev/crypto-sentiment-index.git
cd crypto-sentiment-index
pip install -r requirements.txt
```

## Quickstart

Run with live public market data (no API keys required):

```bash
python3 -m sentiment_index --symbol BTCUSDT --days 180
```

Run offline with deterministic synthetic data:

```bash
python3 -m sentiment_index --symbol BTCUSDT --days 180 --offline
```

Run the test suite:

```bash
python3 -m unittest discover -s tests -v
```

## Example Output

```text
=== Crypto Sentiment Index | BTCUSDT (synthetic) ===
Date            : 2025-06-29   Close: $74,703.78
Composite Index : 68.9 / 100  [GREED]
7d Avg / 30d Avg: 71.8 / 66.9

Component Breakdown (0-100):
  Momentum   (35%):  81.1
  Volatility (25%):  10.0
  Volume     (15%):  86.7
  Funding    (25%): 100.0
```

## Project Structure

```text
crypto-sentiment-index/
├── sentiment_index/
│   ├── __init__.py
│   ├── __main__.py
│   ├── cli.py          # Composite score + pillar breakdown CLI
│   ├── data.py         # Public Binance spot + funding loader & synthetic data
│   └── index.py        # 4-pillar composite index & sentiment labels
├── tests/
│   └── test_sentiment.py
├── requirements.txt
└── LICENSE
```

## How It Works

Each pillar is normalized to a 0–100 rolling percentile scale over a 90-day lookback window (with realized volatility inverted so stress lowers the score). The weighted composite produces an auditable, reproducible alternative to opaque sentiment widgets.

## Disclaimer

Educational/research software. Not financial advice.
