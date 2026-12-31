# dynamic-pricing-did-engine

**Gross-Profit-First B2B Dynamic Pricing Engine & Difference-in-Differences (DID) Causal Evaluator**  
**以「总毛利额」为 T0 核心指标的动态调价引擎与 DID 对照实验评估框架**

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-1B6B76.svg)](#quickstart)
[![Zero Dependencies](https://img.shields.io/badge/dependencies-stdlib%20only-0F1E2E.svg)](#quickstart)
[![License: MIT](https://img.shields.io/badge/license-MIT-B68A45.svg)](./LICENSE)

---

## Core Business Philosophy · 核心经营与工程思路

In regulated B2B distribution (such as pharmaceuticals), optimizing **revenue alone** bleeds cash through negative-margin volume, while optimizing **gross margin % alone** kills order volume and shrinks absolute profit.

This FDE blueprint enforces three production principles:

1. **Total Gross Profit (`T0`) as the Sole North-Star Metric**：Revenue and margin % are `T1` diagnostic metrics. Dropping low-margin volume while growing total gross profit is a win; lifting margin % while shrinking total gross profit triggers a rollback warning.
2. **Hard Multi-Batch Cost Floor (`Zero Below-Cost Leakage`)**：Markdown recommendations must respect the **highest-cost active inventory batch**, preventing older high-cost inventory from selling at a loss — unless explicitly authorized in a verified rebate-exemption whitelist.
3. **Difference-in-Differences (DID) Causal Attribution**：Rather than confusing seasonal market swings with pricing effectiveness, every pricing cohort is benchmarked against an untouched **control group** over matched pre/post windows.

```mermaid
flowchart LR
    A[SKU Cost Batches + Market Benchmark] --> B[Multi-Branch Pricing Engine]
    B --> C{Hard Cost-Floor Guard<br/>Max Active Batch Cost}
    C -->|Below Floor & Not Exempt| D[Clamp to Safe Floor]
    C -->|Safe or Rebate-Exempt| E[Approved Price Change]
    D & E --> F[Pre / Post Sales Snapshots<br/>Treatment vs Untreated Control]
    F --> G[DID Causal Evaluator<br/>Net Gross Profit Lift / Day]
```

---

## Quickstart · 本地一键运行

Zero external dependencies (Python 3.10+ stdlib only). All datasets under `data/` are **100% synthetic simulation data**.

```bash
# Run dynamic pricing proposals + zero-below-cost audit + DID causal evaluation
python demo.py

# Run unit tests
python -m unittest discover -s tests -v
```

---

## Project Structure

```text
dynamic-pricing-did-engine/
├── data/
│   ├── sim_skus.csv              # Synthetic SKU pricing inputs & multi-batch costs
│   └── sim_daily_sales.csv       # Synthetic pre/post treatment & control sales logs
├── src/pricing_did/
│   ├── engine.py                 # Multi-branch pricing rules & multi-batch cost-floor guard
│   └── did_eval.py               # Difference-in-Differences (DID) profit & margin evaluator
├── tests/
│   └── test_pricing.py           # Automated unittest suite
├── demo.py                       # Runnable CLI demo
└── LICENSE
```
