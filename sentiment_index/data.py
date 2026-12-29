"""Public Binance spot candles + futures funding loader with synthetic fallback."""

from __future__ import annotations

import numpy as np
import pandas as pd
import requests

BINANCE_KLINES_URL = "https://data-api.binance.vision/api/v3/klines"
FAPI_FUNDING_URL = "https://fapi.binance.com/fapi/v1/fundingRate"


def fetch_public_inputs(symbol: str = "BTCUSDT", days: int = 180, timeout: int = 15) -> pd.DataFrame:
    """Fetch daily OHLCV and align daily mean 8h funding rate from public Binance endpoints."""
    k_resp = requests.get(
        BINANCE_KLINES_URL,
        params={"symbol": symbol.upper(), "interval": "1d", "limit": min(days, 1000)},
        timeout=timeout,
    )
    k_resp.raise_for_status()
    candles = pd.DataFrame(
        [
            {
                "date": pd.to_datetime(int(r[0]), unit="ms", utc=True).normalize(),
                "close": float(r[4]),
                "volume": float(r[5]),
            }
            for r in k_resp.json()
        ]
    ).set_index("date")

    f_resp = requests.get(
        FAPI_FUNDING_URL,
        params={"symbol": symbol.upper(), "limit": min(days * 3, 1000)},
        timeout=timeout,
    )
    f_resp.raise_for_status()
    f_rows = [
        {
            "date": pd.to_datetime(int(x["fundingTime"]), unit="ms", utc=True).normalize(),
            "funding_rate": float(x["fundingRate"]),
        }
        for x in f_resp.json()
    ]
    if f_rows:
        f_daily = pd.DataFrame(f_rows).groupby("date")["funding_rate"].mean()
        candles["funding_rate"] = f_daily.reindex(candles.index).ffill().fillna(0.0001)
    else:
        candles["funding_rate"] = 0.0001
    return candles


def generate_synthetic_inputs(days: int = 200, seed: int = 71) -> pd.DataFrame:
    """Generate deterministic price, volume, and funding series spanning fear and greed phases."""
    rng = np.random.default_rng(seed)
    idx = pd.date_range("2025-01-01", periods=days, freq="1D", tz="UTC")
    phase = np.sin(np.linspace(0.0, 2.5 * np.pi, days))
    rets = 0.004 * phase + rng.normal(0.0, 0.024, size=days)
    close = 90_000.0 * np.exp(np.cumsum(rets))
    volume = rng.lognormal(10.5, 0.35, size=days) * (1.0 + 0.35 * np.abs(phase))
    funding = 0.0001 + 0.00035 * phase + rng.normal(0.0, 0.00005, size=days)
    return pd.DataFrame({"close": close, "volume": volume, "funding_rate": funding}, index=idx)
