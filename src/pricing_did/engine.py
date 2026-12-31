"""Multi-branch B2B dynamic pricing engine with hard multi-batch cost-floor guards."""
from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path
from typing import List


@dataclass(frozen=True)
class SkuInput:
    sku_id: str
    category: str
    latest_cost: float
    max_batch_cost: float
    current_price: float
    market_price: float
    rebate_exempt: bool
    min_margin_pct: float


@dataclass(frozen=True)
class PriceDecision:
    sku_id: str
    action: str  # RAISE | LOWER | HOLD | EXEMPT_KEEP
    old_price: float
    new_price: float
    floor_price: float
    below_batch_cost: bool
    reason: str


def compute_safe_floor(sku: SkuInput) -> float:
    """Compute hard price floor using the highest active inventory batch cost."""
    anchor_cost = max(sku.latest_cost, sku.max_batch_cost)
    return round(anchor_cost * (1.0 + max(sku.min_margin_pct, 0.0)), 2)


def recommend_price(sku: SkuInput, max_raise_ratio: float = 0.15) -> PriceDecision:
    """Generate a single-SKU pricing recommendation enforcing zero unintended below-cost loss."""
    anchor_cost = max(sku.latest_cost, sku.max_batch_cost)
    floor_price = compute_safe_floor(sku)

    if sku.rebate_exempt:
        return PriceDecision(
            sku_id=sku.sku_id,
            action="EXEMPT_KEEP",
            old_price=sku.current_price,
            new_price=sku.current_price,
            floor_price=floor_price,
            below_batch_cost=False,
            reason="Explicit rebate-exemption whitelist; excluded from automated floor clamp",
        )

    # Branch 1: Below cost or below minimum margin -> raise toward market / floor
    if sku.current_price < floor_price:
        cap = round(sku.current_price * (1.0 + max_raise_ratio), 2)
        target = max(floor_price, min(round(sku.market_price * 0.98, 2), cap))
        return PriceDecision(
            sku_id=sku.sku_id,
            action="RAISE",
            old_price=sku.current_price,
            new_price=target,
            floor_price=floor_price,
            below_batch_cost=(target < anchor_cost),
            reason="Below cost/margin floor; raised with cost-floor protection",
        )

    # Branch 2: Significantly below market benchmark -> capture profit headroom
    if sku.market_price > sku.current_price * 1.08:
        cap = round(sku.current_price * (1.0 + max_raise_ratio), 2)
        target = max(floor_price, min(round(sku.market_price * 0.97, 2), cap))
        if target > sku.current_price:
            return PriceDecision(
                sku_id=sku.sku_id,
                action="RAISE",
                old_price=sku.current_price,
                new_price=target,
                floor_price=floor_price,
                below_batch_cost=(target < anchor_cost),
                reason="Market benchmark headroom; aligned upward for gross-profit lift",
            )

    # Branch 3: Overpriced vs market -> markdown ONLY down to safe multi-batch floor
    if sku.current_price > sku.market_price * 1.08:
        desired = round(sku.market_price * 1.01, 2)
        safe_target = max(desired, floor_price)
        if safe_target < sku.current_price:
            clamped = safe_target > desired
            reason = (
                "Markdown clamped at max-batch cost floor (zero old-batch loss)"
                if clamped
                else "Competitive markdown within safe margin corridor"
            )
            return PriceDecision(
                sku_id=sku.sku_id,
                action="LOWER",
                old_price=sku.current_price,
                new_price=safe_target,
                floor_price=floor_price,
                below_batch_cost=(safe_target < anchor_cost),
                reason=reason,
            )

    return PriceDecision(
        sku_id=sku.sku_id,
        action="HOLD",
        old_price=sku.current_price,
        new_price=sku.current_price,
        floor_price=floor_price,
        below_batch_cost=(sku.current_price < anchor_cost),
        reason="Within competitive & profit-safe band",
    )


def load_skus(csv_path: Path) -> List[SkuInput]:
    items: List[SkuInput] = []
    with csv_path.open("r", encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            items.append(
                SkuInput(
                    sku_id=row["sku_id"].strip(),
                    category=row["category"].strip(),
                    latest_cost=float(row["latest_cost"]),
                    max_batch_cost=float(row["max_batch_cost"]),
                    current_price=float(row["current_price"]),
                    market_price=float(row["market_price"]),
                    rebate_exempt=(row["rebate_exempt"].strip() == "1"),
                    min_margin_pct=float(row["min_margin_pct"]),
                )
            )
    return items
