"""Wallet-level trading metrics used by the smart-money labeling pipeline.

Input is a trade-level table with at least ``wallet_address``,
``timestamp`` and ``pnl_usd`` columns (one row per closed trade).
"""

from __future__ import annotations

import numpy as np
import pandas as pd

REQUIRED_COLUMNS = ("wallet_address", "timestamp", "pnl_usd")


def compute_wallet_metrics(trades: pd.DataFrame) -> pd.DataFrame:
    """Compute per-wallet PnL, win rate, drawdown and Sharpe-like score.

    Returns one row per wallet sorted by ``total_pnl`` descending.
    """
    missing = [c for c in REQUIRED_COLUMNS if c not in trades.columns]
    if missing:
        raise ValueError(f"trades missing required columns: {missing}")
    if trades.empty:
        return pd.DataFrame(
            columns=[
                "wallet_address",
                "tx_count",
                "total_pnl",
                "win_rate",
                "max_drawdown",
                "sharpe",
            ]
        )

    df = trades.copy()
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df = df.sort_values("timestamp")

    rows = []
    for wallet, group in df.groupby("wallet_address", sort=False):
        pnl = group["pnl_usd"].astype(float)
        wins = int((pnl > 0).sum())
        tx_count = len(pnl)
        cumulative = pnl.cumsum()
        running_peak = cumulative.cummax()
        # Drawdown is reported as a non-negative fraction of the running peak
        # (or of peak absolute PnL when the peak is <= 0).
        denom = running_peak.abs().where(running_peak.abs() > 0, 1.0)
        drawdown = ((running_peak - cumulative) / denom).max()
        std = float(pnl.std(ddof=1)) if tx_count > 1 else 0.0
        sharpe = float(pnl.mean() / std * np.sqrt(tx_count)) if std > 0 else 0.0
        rows.append(
            {
                "wallet_address": wallet,
                "tx_count": tx_count,
                "total_pnl": round(float(pnl.sum()), 2),
                "win_rate": round(100.0 * wins / tx_count, 1),
                "max_drawdown": round(float(drawdown), 4),
                "sharpe": round(sharpe, 3),
            }
        )

    return pd.DataFrame(rows).sort_values("total_pnl", ascending=False).reset_index(drop=True)
