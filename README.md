# Ads Credit Risk Checker

Self-made defensive prototype with synthetic sample data. It models protective
controls only and contains no exploit instructions.

## Problem
Postpaid ad billing is convenient, but a credit limit that grows faster than
identity and payment verification creates risk for platforms and honest
advertisers. Credit should grow gradually, tied to verified behaviour.

## What it does
Python 3 standard library only, offline. Scores each ad account (0–100 risk)
from:
- Payment history: on-time, late, and failed payments
- Identity and business verification
- Spend spikes: today's spend vs average daily spend
- Billing/geography changes: billing country, recent payment-method change,
  login-country mismatch

Outputs a risk level, review flags, an action (`pause_and_review`,
`hold_limit_review`, or `gradual_increase`), and a recommended limit
(held for medium/high risk; +25%/+50% gradual growth for low/minimal risk).
A review flag is not an accusation — it routes to human review.

## How to run
```bash
python3 risk_checker.py sample_accounts.json --output sample_report.json
python3 -m unittest -v
```

## Sample output
```
4 accounts | high 1 | medium 1 | low/minimal 2
synthetic-trusted 0 minimal gradual_increase limit 500 -> 750 []
synthetic-new 55 medium hold_limit_review limit 50 -> 50 [...]
synthetic-spike 73 high pause_and_review limit 900 -> 900 [...]
synthetic-growing 7 minimal gradual_increase limit 300 -> 450 [...]
```
(Exact flags are in `sample_report.json`.)

## Limitations
Heuristic rule-based scoring, not a trained model or measured accuracy.
Thresholds are illustrative. Real systems need verified identity providers,
payment-network signals, appeals processes, and fairness/privacy review.
All accounts in the sample are invented.
