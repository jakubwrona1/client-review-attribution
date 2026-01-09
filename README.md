# Brinson–Fachler Performance Attribution (Wealth Management Review Tool)

A lightweight Python tool that decomposes **portfolio outperformance vs. a benchmark** into three intuitive drivers used in professional reporting:

- **Allocation** (asset class / sector positioning)
- **Selection** (security selection within each group)
- **Interaction** (combined effect of allocation + selection)

This project is designed as a **quarterly review building block** for Private Banking / Wealth Management reporting workflows.

---

## What this project does (in plain English)

Given portfolio and benchmark **weights** and **returns** per group (e.g., Equity / Bonds / Cash), the tool:

1. computes portfolio return and benchmark return  
2. calculates **active return** (portfolio − benchmark)  
3. attributes active return to:
   - Allocation
   - Selection
   - Interaction  
4. validates results with a reconciliation check (**sum of effects ≈ active return**)  
5. outputs a clean contribution table + chart for client-ready review packs

---


## Project structure

```text
brinson-attribution/
  data/         # sample input CSV
  notebooks/    notebooks/    # run demo (CSV → outputs)
  outputs/      # generated tables and charts
  src/          # attribution engine

```

## Input format

CSV with one row per group and these columns:

| column    | meaning |
|----------|---------|
| group    | group name (e.g., Equity, Bonds, Cash) |
| w_port   | portfolio weight in group |
| r_port   | portfolio return in group (decimal, e.g. 0.06 = 6%) |
| w_bench  | benchmark weight in group |
| r_bench  | benchmark return in group |

Weights must sum to ~1 for both portfolio and benchmark.

Example file: `data/sample_input.csv`

---

## Outputs

Running the demo creates:

- `outputs/attribution_table.csv` — attribution table including a TOTAL row  
- `outputs/attribution_total_effect.png` — bar chart of total effects by group

### Example chart
![Attribution chart](outputs/attribution_total_effect.png)

---

## How to run

### 1) Install dependencies
```bash
pip install -r requirements.txt
```
---

### 2) Quick run (no notebook)
python run.py --input data/sample_input.csv

