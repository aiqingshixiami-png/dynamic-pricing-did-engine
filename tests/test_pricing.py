"""Unit tests for gross-profit-first dynamic pricing and DID evaluation."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from pricing_did import SkuInput, evaluate_did, load_skus, recommend_price  # noqa: E402


class TestPricingAndDid(unittest.TestCase):
    def test_markdown_clamped_at_max_batch_cost(self) -> None:
        # Latest cost is 20.0, but older active batch costs 22.5; market is 21.8 -> must clamp >= 23.40
        sku = SkuInput("TEST-MD", "Markdown", 20.0, 22.5, 26.0, 21.8, False, 0.04)
        dec = recommend_price(sku)
        self.assertEqual(dec.action, "LOWER")
        self.assertGreaterEqual(dec.new_price, 23.40)
        self.assertFalse(dec.below_batch_cost)

    def test_rebate_exemption_respected(self) -> None:
        sku = SkuInput("TEST-EX", "Exempt", 30.0, 30.0, 29.2, 29.4, True, 0.0)
        dec = recommend_price(sku)
        self.assertEqual(dec.action, "EXEMPT_KEEP")
        self.assertEqual(dec.new_price, 29.2)

    def test_zero_below_cost_across_all_sim_skus(self) -> None:
        decisions = [recommend_price(s) for s in load_skus(ROOT / "data" / "sim_skus.csv")]
        self.assertEqual(sum(1 for d in decisions if d.below_batch_cost), 0)

    def test_did_causal_lift_exact(self) -> None:
        rep = evaluate_did(ROOT / "data" / "sim_daily_sales.csv")
        # Treatment daily GP: 1152 -> 1228.8 (+6.67%), Control: 6840 -> 5376 (-21.40%)
        self.assertGreater(rep.did_daily_gp_lift, 300.0)
        self.assertGreater(rep.outperformance_pp, 25.0)
        self.assertAlmostEqual(rep.treat_post_margin_pct, 6.40, places=2)


if __name__ == "__main__":
    unittest.main()
