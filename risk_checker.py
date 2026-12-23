#!/usr/bin/env python3
"""Ads Credit Risk Checker — defensive prototype.

Scores ad-account credit risk from payment history, identity verification,
spend spikes, and billing/geography changes, then recommends a gradual
credit limit and review flags. Synthetic/self-made sample data only.
No exploit instructions; this models protective controls only.
"""
import argparse, json, sys

def score_account(a):
    score = 0; flags = []
    # Payment history (0-35 risk points)
    on_time = a.get("on_time_payments", 0); late = a.get("late_payments", 0)
    failed = a.get("failed_payments", 0)
    if on_time < 3: score += 15; flags.append("short_payment_history")
    if late: score += min(10, late * 5); flags.append("late_payments")
    if failed: score += min(20, failed * 10); flags.append("failed_payments")
    # Identity verification (0-25)
    if not a.get("identity_verified"): score += 25; flags.append("identity_not_verified")
    if not a.get("business_verified"): score += 8; flags.append("business_not_verified")
    # Spend spike (0-25)
    avg = a.get("avg_daily_spend", 0) or 0; today = a.get("today_spend", 0) or 0
    ratio = (today / avg) if avg > 0 else (10 if today > 0 else 0)
    if ratio >= 5: score += 25; flags.append("extreme_spend_spike")
    elif ratio >= 3: score += 15; flags.append("spend_spike")
    elif ratio >= 2: score += 7; flags.append("elevated_spend")
    # Billing / geography changes (0-20)
    if a.get("billing_country_changed"): score += 10; flags.append("billing_country_changed")
    if a.get("payment_method_changed_recently"): score += 7; flags.append("payment_method_changed")
    if a.get("login_country_mismatch"): score += 8; flags.append("login_country_mismatch")
    score = min(100, score)
    current = a.get("current_limit", 0) or 0
    if score >= 60:
        level, action, rec = "high", "pause_and_review", current
    elif score >= 35:
        level, action, rec = "medium", "hold_limit_review", current
    elif score >= 15:
        level, action, rec = "low", "gradual_increase", round(current * 1.25, 2)
    else:
        level, action, rec = "minimal", "gradual_increase", round(current * 1.5, 2)
    return {"account_id": a.get("account_id"), "risk_score": score, "risk_level": level,
            "spend_ratio": round(ratio, 2), "flags": flags, "action": action,
            "current_limit": current, "recommended_limit": rec,
            "note": "Review flag is not an accusation; human review recommended."}

def main(argv=None):
    p = argparse.ArgumentParser(description="Score ad account credit risk (synthetic data).")
    p.add_argument("input"); p.add_argument("--output")
    args = p.parse_args(argv)
    with open(args.input, encoding="utf-8") as f: data = json.load(f)
    accounts = data if isinstance(data, list) else data.get("accounts", [])
    results = [score_account(a) for a in accounts]
    summary = {"accounts": len(results),
               "high": sum(r["risk_level"] == "high" for r in results),
               "medium": sum(r["risk_level"] == "medium" for r in results),
               "low_or_minimal": sum(r["risk_level"] in ("low", "minimal") for r in results)}
    out = {"summary": summary, "results": results}
    text = json.dumps(out, indent=2, ensure_ascii=False)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f: f.write(text + "\n")
    print(f"{summary['accounts']} accounts | high {summary['high']} | medium {summary['medium']} | low/minimal {summary['low_or_minimal']}")
    for r in results: print(r["account_id"], r["risk_score"], r["risk_level"], r["action"], "limit", r["current_limit"], "->", r["recommended_limit"], r["flags"])
    return 0

if __name__ == "__main__": sys.exit(main())
