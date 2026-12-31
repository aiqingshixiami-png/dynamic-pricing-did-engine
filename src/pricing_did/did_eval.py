"""Difference-in-Differences (DID) causal profit evaluator for pricing cohorts."""
from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, Tuple


@dataclass(frozen=True)
class WindowStat:
    days: int
    revenue: float
    gross_profit: float

    @property
    def daily_rev(self) -> float:
        return self.revenue / self.days if self.days else 0.0

    @property
    def daily_gp(self) -> float:
        return self.gross_profit / self.days if self.days else 0.0

    @property
    def margin_pct(self) -> float:
        return (self.gross_profit / self.revenue) if self.revenue else 0.0


@dataclass(frozen=True)
class DidReport:
    treat_pre_daily_gp: float
    treat_post_daily_gp: float
    treat_gp_growth_pct: float
    ctrl_gp_growth_pct: float
    outperformance_pp: float
    did_daily_gp_lift: float
    did_total_gp_lift: float
    treat_pre_margin_pct: float
    treat_post_margin_pct: float
    treat_rev_growth_pct: float


def evaluate_did(sales_csv: Path) -> DidReport:
    """Compute relative-ratio DID gross-profit attribution vs untreated control cohort."""
    buckets: Dict[Tuple[str, str], WindowStat] = {}
    with sales_csv.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            key = (row["cohort"].strip(), row["period"].strip())
            buckets[key] = WindowStat(
                days=int(row["days"]),
                revenue=float(row["revenue"]),
                gross_profit=float(row["gross_profit"]),
            )

    t_pre = buckets[("treatment", "pre")]
    t_post = buckets[("treatment", "post")]
    c_pre = buckets[("control", "pre")]
    c_post = buckets[("control", "post")]

    t_gp_growth = (t_post.daily_gp / t_pre.daily_gp) - 1.0
    c_gp_growth = (c_post.daily_gp / c_pre.daily_gp) - 1.0
    t_rev_growth = (t_post.daily_rev / t_pre.daily_rev) - 1.0

    # Counterfactual treatment daily GP had it moved in line with untouched control cohort
    counterfactual_daily_gp = t_pre.daily_gp * (1.0 + c_gp_growth)
    did_daily_lift = t_post.daily_gp - counterfactual_daily_gp
    did_total_lift = did_daily_lift * t_post.days

    return DidReport(
        treat_pre_daily_gp=round(t_pre.daily_gp, 2),
        treat_post_daily_gp=round(t_post.daily_gp, 2),
        treat_gp_growth_pct=round(t_gp_growth * 100, 2),
        ctrl_gp_growth_pct=round(c_gp_growth * 100, 2),
        outperformance_pp=round((t_gp_growth - c_gp_growth) * 100, 2),
        did_daily_gp_lift=round(did_daily_lift, 2),
        did_total_gp_lift=round(did_total_lift, 2),
        treat_pre_margin_pct=round(t_pre.margin_pct * 100, 2),
        treat_post_margin_pct=round(t_post.margin_pct * 100, 2),
        treat_rev_growth_pct=round(t_rev_growth * 100, 2),
    )
