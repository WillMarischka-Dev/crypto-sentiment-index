"""Composite 0-100 crypto Fear & Greed style sentiment index from public data."""

from .index import SentimentWeights, compute_sentiment_index, label_sentiment
from .data import fetch_public_inputs, generate_synthetic_inputs

__all__ = [
    "SentimentWeights",
    "compute_sentiment_index",
    "label_sentiment",
    "fetch_public_inputs",
    "generate_synthetic_inputs",
]
