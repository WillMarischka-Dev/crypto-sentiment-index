"""Four-pillar composite crypto sentiment index (0 = Extreme Fear, 100 = Extreme Greed)."""

from __future__ import annotations

from dataclasses import dataclass
import numpy as np
import pandas as pd


@dataclass(frozen=True)
class SentimentWeights:
    momentum: float = 0.35
    volatility: float = 0.25
    volume: float = 0.15
    funding: float = 0.25


def label_sentiment(score: float) -> str:
    if score < 25.0:
        return "EXTREME_FEAR"
    if score < 45.0:
        return "FEAR"
    if score < 55.0:
        return "NEUTRAL"
    if score < 75.0:
        return "GREED"
    return "EXTREME_GREED"


def _rolling_pct_rank(series: pd.Series, window: int = 90) -> pd.Series:
    return (
        series.rolling(window, min_periods=20)
        .apply(lambda x: float(np.mean(x <= x[-1])) * 100.0, raw=True)
        .clip(0.0, 100.0)
    )


def compute_sentiment_index(
    df: pd.DataFrame,
    weights: SentimentWeights | None = None,
    rank_window: int = 90,
) -> pd.DataFrame:
    """Compute sub-scores and composite 0-100 sentiment index."""
    w = weights or SentimentWeights()
    total_w = w.momentum + w.volatility + w.volume + w.funding
    out = pd.DataFrame(index=df.index)
    out["close"] = df["close"]

    # 1. Momentum: 14d RSI blended with distance to 50d EMA
    delta = df["close"].diff()
    gain = delta.clip(lower=0.0).ewm(alpha=1 / 14, adjust=False, min_periods=14).mean()
    loss = (-delta.clip(upper=0.0)).ewm(alpha=1 / 14, adjust=False, min_periods=14).mean()
    rsi = 100.0 - 100.0 / (1.0 + gain / loss.replace(0.0, np.nan))
    ema50 = df["close"].ewm(span=50, adjust=False, min_periods=20).mean()
    ema_dist = (df["close"] / ema50 - 1.0)
    ema_score = _rolling_pct_rank(ema_dist, rank_window)
    out["momentum_score"] = (0.5 * rsi + 0.5 * ema_score).clip(0.0, 100.0)

    # 2. Volatility stress (inverted: high vol = fear = lower score)
    log_ret = np.log(df["close"] / df["close"].shift(1))
    vol20 = log_ret.rolling(20, min_periods=20).std() * np.sqrt(365.0)
    out["volatility_score"] = (100.0 - _rolling_pct_rank(vol20, rank_window)).clip(0.0, 100.0)

    # 3. Signed volume impulse
    vol_ratio = df["volume"] / df["volume"].rolling(20, min_periods=10).mean().replace(0.0, np.nan)
    signed_vol = np.sign(log_ret.rolling(5).mean().fillna(0.0)) * (vol_ratio - 1.0)
    out["volume_score"] = _rolling_pct_rank(signed_vol, rank_window)

    # 4. Funding rate heat
    out["funding_score"] = _rolling_pct_rank(df["funding_rate"], rank_window)

    out["sentiment_index"] = (
        w.momentum * out["momentum_score"]
        + w.volatility * out["volatility_score"]
        + w.volume * out["volume_score"]
        + w.funding * out["funding_score"]
    ) / total_w
    out["sentiment_index"] = out["sentiment_index"].clip(0.0, 100.0)
    out["label"] = out["sentiment_index"].apply(lambda x: label_sentiment(float(x)) if pd.notna(x) else "WARMUP")
    return out
