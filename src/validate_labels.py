#!/usr/bin/env python3
"""
Validate smart-money labels against data quality rules.

Checks:
- No null labels in active-wallets dataset
- PnL range sanity checks
- Win rate consistency with transaction counts
- Required feature columns present
"""

import pandas as pd
import argparse
import sys


def validate_labels(labels_path: str) -> dict:
    """Run data-quality validation on a labels CSV."""
    df = pd.read_csv(labels_path)
    results = {"total": len(df), "passed": 0, "failed": [], "notes": []}

    # Check for null labels
    null_labels = df["label"].isna().sum()
    if null_labels > 0:
        results["failed"].append(f"{null_labels} rows have null labels")
        results["notes"].append("Consider assigning 'unknown' or investigating source data")
    else:
        results["passed"] += 1

    # PnL range sanity: reject absurdly large/small values
    if "pnl" in df.columns:
        extreme_pnl = (df["pnl"] > 1e6) | (df["pnl"] < -1e6).sum()
        if extreme_pnl > 0:
            results["failed"].append(f"{extreme_pnl} rows have |pnl| > 1e6")
        else:
            results["passed"] += 1

    # Win rate consistency
    if "win_rate" in df.columns and "tx_count" in df.columns:
        inconsistent = (df["win_rate"] < 0) | (df["win_rate"] > 100).sum()
        if inconsistent > 0:
            results["failed"].append(f"{inconsistent} rows have win_rate outside [0,100]")
        else:
            results["passed"] += 1

    # Required columns
    required = {"wallet_address", "label"}
    missing = required - set(df.columns)
    if missing:
        results["failed"].append(f"Missing required columns: {missing}")
    else:
        results["passed"] += 1

    return results


def main():
    parser = argparse.ArgumentParser(description="Validate smart-money labels")
    parser.add_argument("--labels", required=True, help="Path to labels CSV")
    args = parser.parse_args()

    results = validate_labels(args.labels)
    print(f"Total wallets: {results['total']}")
    print(f"Passed checks: {results['passed']}")
    if results["failed"]:
        print("Failed checks:")
        for f in results["failed"]:
            print(f"  - {f}")
    else:
        print("All checks passed!")


if __name__ == "__main__":
    main()