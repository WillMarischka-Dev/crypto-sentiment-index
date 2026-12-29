import unittest
from sentiment_index import (
    compute_sentiment_index,
    generate_synthetic_inputs,
    label_sentiment,
)
from sentiment_index.cli import run_cli


class TestSentimentIndex(unittest.TestCase):
    def test_labels(self):
        self.assertEqual(label_sentiment(12.0), "EXTREME_FEAR")
        self.assertEqual(label_sentiment(35.0), "FEAR")
        self.assertEqual(label_sentiment(50.0), "NEUTRAL")
        self.assertEqual(label_sentiment(65.0), "GREED")
        self.assertEqual(label_sentiment(85.0), "EXTREME_GREED")

    def test_index_bounds(self):
        raw = generate_synthetic_inputs(days=200, seed=71)
        res = compute_sentiment_index(raw).dropna()
        self.assertGreater(len(res), 100)
        s = res["sentiment_index"]
        self.assertTrue((s >= 0.0).all() and (s <= 100.0).all())
        self.assertGreater(res["label"].nunique(), 2)

    def test_cli_offline(self):
        out = run_cli(["--symbol", "BTCUSDT", "--days", "180", "--offline"])
        self.assertIn("Crypto Sentiment Index", out)
        self.assertIn("Component Breakdown", out)


if __name__ == "__main__":
    unittest.main()
