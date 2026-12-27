#!/usr/bin/env python3
"""CLI entry point for the smart-money labeling pipeline.

Usage:
    python -m src.main --demo
    python -m src.main --transactions data/sample_transactions.csv
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import pandas as pd

from src.labels import label_wallets
from src.metrics import compute_wallet_metrics
from src.validate_labels import validate_labels_frame

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_TRANSACTIONS = ROOT / "data" / "sample_transactions.csv"


def run_pipeline(transactions_path: str | Path = DEFAULT_TRANSACTIONS) -> pd.DataFrame:
    """Compute wallet metrics, assign labels and validate the result."""
    trades = pd.read_csv(transactions_path)
    metrics = compute_wallet_metrics(trades)
    labelled = label_wallets(metrics)
    # Validate using the same schema as the labels CSV: wallet_address, label,
    # plus optional metric columns.
    results = validate_labels_frame(labelled)
    if results["failed"]:
        raise SystemExit("Validation failed: " + "; ".join(results["failed"]))
    return labelled


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Smart-money wallet labeling")
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Run the pipeline on the bundled sample transactions",
    )
    parser.add_argument(
        "--transactions",
        default=str(DEFAULT_TRANSACTIONS),
        help="Path to a trades CSV (wallet_address, timestamp, pnl_usd)",
    )
    args = parser.parse_args(argv)

    labelled = run_pipeline(args.transactions)
    print(f"Wallets scored: {len(labelled)}")
    print(labelled.to_string(index=False))
    if args.demo:
        print("\nDemo complete: sample wallet labels generated.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
