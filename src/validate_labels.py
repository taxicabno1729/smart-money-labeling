#!/usr/bin/env python3
"""
Validate smart-money labels against data quality rules.

Checks:
- Required columns present (wallet_address, label)
- No null labels in active-wallets dataset
- PnL range sanity checks
- Win rate consistency (within [0, 100])
"""

from __future__ import annotations

import argparse
import sys

import pandas as pd

REQUIRED_COLUMNS = ("wallet_address", "label")


def validate_labels_frame(df: pd.DataFrame) -> dict:
    """Run data-quality validation on an in-memory labels DataFrame."""
    results = {"total": len(df), "passed": 0, "failed": [], "notes": []}

    # Required columns must be checked first; otherwise the column access
    # below raises KeyError instead of reporting a readable failure.
    missing = [col for col in REQUIRED_COLUMNS if col not in df.columns]
    if missing:
        results["failed"].append(f"Missing required columns: {sorted(missing)}")
        return results
    results["passed"] += 1

    # Check for null labels
    null_labels = int(df["label"].isna().sum())
    if null_labels > 0:
        results["failed"].append(f"{null_labels} rows have null labels")
        results["notes"].append("Consider assigning 'unknown' or investigating source data")
    else:
        results["passed"] += 1

    # PnL range sanity: reject absurdly large/small values.
    # The outer parentheses matter: without them `.sum()` would bind to the
    # second comparison only and the boolean Series | int combination would
    # count rows incorrectly.
    if "pnl" in df.columns:
        extreme_pnl = int(((df["pnl"] > 1e6) | (df["pnl"] < -1e6)).sum())
        if extreme_pnl > 0:
            results["failed"].append(f"{extreme_pnl} rows have |pnl| > 1e6")
        else:
            results["passed"] += 1

    # Win rate must be a percentage in [0, 100].
    if "win_rate" in df.columns:
        inconsistent = int(((df["win_rate"] < 0) | (df["win_rate"] > 100)).sum())
        if inconsistent > 0:
            results["failed"].append(f"{inconsistent} rows have win_rate outside [0,100]")
        else:
            results["passed"] += 1

    return results


def validate_labels(labels_path: str) -> dict:
    """Run data-quality validation on a labels CSV."""
    df = pd.read_csv(labels_path)
    return validate_labels_frame(df)


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate smart-money labels")
    parser.add_argument("--labels", required=True, help="Path to labels CSV")
    args = parser.parse_args()

    results = validate_labels(args.labels)
    print(f"Total wallets: {results['total']}")
    print(f"Passed checks: {results['passed']}")
    if results["failed"]:
        print("Failed checks:")
        for failure in results["failed"]:
            print(f"  - {failure}")
        return 1
    print("All checks passed!")
    return 0


if __name__ == "__main__":
    sys.exit(main())
