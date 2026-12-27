"""Rule-based smart-money / risk labels derived from wallet metrics."""

from __future__ import annotations

import pandas as pd

# Thresholds are intentionally simple, documented business rules. The point of
# this module is to make them explicit and testable, not to model AML risk.
HIGH_RISK_PNL = 1_000_000
HIGH_RISK_DRAWDOWN = 0.5
HIGH_RISK_MIN_TX = 20
LOW_RISK_MAX_PNL = 1_000
LOW_RISK_MIN_WIN_RATE = 40.0


def assign_label(row: pd.Series) -> str:
    """Assign a single risk label to a wallet metrics row."""
    if pd.isna(row.get("total_pnl")) or pd.isna(row.get("win_rate")):
        return "unknown"
    if row.get("total_pnl", 0) >= HIGH_RISK_PNL or row.get("max_drawdown", 0) >= HIGH_RISK_DRAWDOWN:
        return "high_risk"
    if row.get("tx_count", 0) >= HIGH_RISK_MIN_TX and row.get("win_rate", 0) >= 70:
        return "high_risk"
    if row.get("total_pnl", 0) <= LOW_RISK_MAX_PNL and row.get("win_rate", 0) < LOW_RISK_MIN_WIN_RATE:
        return "low_risk"
    return "medium_risk"


def label_wallets(metrics: pd.DataFrame) -> pd.DataFrame:
    """Attach a ``label`` column to a wallet metrics table."""
    if "wallet_address" not in metrics.columns:
        raise ValueError("metrics missing required column: wallet_address")
    out = metrics.copy()
    out["label"] = out.apply(assign_label, axis=1)
    return out
