"""Runnable CLI demonstration for dynamic-pricing-did-engine."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from pricing_did import evaluate_did, load_skus, recommend_price  # noqa: E402


def main() -> None:
    skus = load_skus(ROOT / "data" / "sim_skus.csv")
    decisions = [recommend_price(s) for s in skus]
    below_cost_count = sum(1 for d in decisions if d.below_batch_cost)

    print("=== 1. Multi-Branch Dynamic Pricing Recommendations ===")
    for d in decisions:
        print(
            f"{d.sku_id} | {d.action:<11} | {d.old_price:6.2f} -> {d.new_price:6.2f} "
            f"(floor={d.floor_price:6.2f}) | {d.reason}"
        )
    print(f"Zero-Below-Batch-Cost Violations: {below_cost_count}")
    print()

    rep = evaluate_did(ROOT / "data" / "sim_daily_sales.csv")
    print("=== 2. Difference-in-Differences (DID) Causal Profit Evaluation ===")
    print(
        f"Treatment Daily GP: {rep.treat_pre_daily_gp:.2f} -> {rep.treat_post_daily_gp:.2f} "
        f"({rep.treat_gp_growth_pct:+.2f}%) | Control Cohort: {rep.ctrl_gp_growth_pct:+.2f}%"
    )
    print(
        f"Outperformance vs Control: {rep.outperformance_pp:+.2f} pp | "
        f"Net DID Daily GP Lift: {rep.did_daily_gp_lift:+.2f}/day "
        f"(Window Total: {rep.did_total_gp_lift:+.2f})"
    )
    print(
        f"Diagnostic T1 | Gross Margin: {rep.treat_pre_margin_pct:.2f}% -> {rep.treat_post_margin_pct:.2f}% "
        f"| Treatment Revenue Change: {rep.treat_rev_growth_pct:+.2f}%"
    )


if __name__ == "__main__":
    main()
