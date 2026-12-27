"""Tests for the src.main demo pipeline."""

import pandas as pd

from src.main import run_pipeline


def test_demo_pipeline_produces_valid_labels():
    labelled = run_pipeline()
    assert len(labelled) == 4
    assert set(labelled.columns) >= {"wallet_address", "total_pnl", "win_rate", "label"}
    assert set(labelled["label"]) <= {"high_risk", "medium_risk", "low_risk", "unknown"}
    assert "high_risk" in set(labelled["label"])


def test_demo_pipeline_uses_sample_fixture():
    labelled = run_pipeline()
    wallets = set(labelled["wallet_address"])
    assert any(w.startswith("0xwhale") for w in wallets)
    assert any(w.startswith("0xretail") for w in wallets)
