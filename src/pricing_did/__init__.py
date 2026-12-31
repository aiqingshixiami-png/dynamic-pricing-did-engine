"""Gross-profit-first B2B dynamic pricing and DID evaluation package."""
from .did_eval import DidReport, evaluate_did
from .engine import PriceDecision, SkuInput, compute_safe_floor, load_skus, recommend_price

__all__ = [
    "DidReport",
    "PriceDecision",
    "SkuInput",
    "compute_safe_floor",
    "evaluate_did",
    "load_skus",
    "recommend_price",
]
