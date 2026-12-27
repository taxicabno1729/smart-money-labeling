"""Tests for src.metrics and src.labels."""

import pandas as pd
import pytest

from src.labels import assign_label, label_wallets
from src.metrics import compute_wallet_metrics


def make_trades():
    return pd.DataFrame(
        {
            "wallet_address": ["0xA", "0xA", "0xB", "0xB", "0xB"],
            "timestamp": [
                "2026-01-01T00:00:00Z",
                "2026-01-02T00:00:00Z",
                "2026-01-01T00:00:00Z",
                "2026-01-02T00:00:00Z",
                "2026-01-03T00:00:00Z",
            ],
            "pnl_usd": [100.0, 300.0, -50.0, -50.0, -100.0],
        }
    )


def test_compute_wallet_metrics_pnl_and_win_rate():
    metrics = compute_wallet_metrics(make_trades())
    rows = {r["wallet_address"]: r for r in metrics.to_dict("records")}
    assert rows["0xA"]["tx_count"] == 2
    assert rows["0xA"]["total_pnl"] == 400.0
    assert rows["0xA"]["win_rate"] == 100.0
    assert rows["0xB"]["total_pnl"] == -200.0
    assert rows["0xB"]["win_rate"] == 0.0


def test_compute_wallet_metrics_requires_columns():
    with pytest.raises(ValueError, match="missing required columns"):
        compute_wallet_metrics(pd.DataFrame({"wallet_address": ["0xA"]}))


def test_compute_wallet_metrics_empty_input():
    trades = pd.DataFrame(columns=["wallet_address", "timestamp", "pnl_usd"])
    metrics = compute_wallet_metrics(trades)
    assert metrics.empty
    assert "wallet_address" in metrics.columns


def test_high_risk_label_for_large_pnl():
    row = pd.Series({"wallet_address": "0xA", "total_pnl": 2_000_000, "win_rate": 10, "tx_count": 1, "max_drawdown": 0.0})
    assert assign_label(row) == "high_risk"


def test_low_risk_label_for_small_losing_wallet():
    row = pd.Series({"wallet_address": "0xA", "total_pnl": -100, "win_rate": 10, "tx_count": 3, "max_drawdown": 0.1})
    assert assign_label(row) == "low_risk"


def test_unknown_label_when_pnl_missing():
    row = pd.Series({"wallet_address": "0xA", "total_pnl": float("nan"), "win_rate": 50, "tx_count": 1, "max_drawdown": 0.0})
    assert assign_label(row) == "unknown"


def test_label_wallets_adds_column():
    metrics = compute_wallet_metrics(make_trades())
    labelled = label_wallets(metrics)
    assert "label" in labelled.columns
    assert set(labelled["label"]) <= {"high_risk", "medium_risk", "low_risk", "unknown"}
