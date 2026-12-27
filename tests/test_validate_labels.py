"""Tests for src.validate_labels."""

import pandas as pd
import pytest

from src.validate_labels import validate_labels_frame


def make_df(**kwargs):
    return pd.DataFrame(kwargs)


def test_valid_labels_pass_all_checks():
    df = make_df(
        wallet_address=["0xA", "0xB"],
        label=["high_risk", "low_risk"],
        pnl=[1000.0, -50.0],
        win_rate=[60.0, 20.0],
    )
    results = validate_labels_frame(df)
    assert results["total"] == 2
    assert results["failed"] == []
    assert results["passed"] == 4


def test_extreme_pnl_fails():
    df = make_df(wallet_address=["0xA"], label=["high_risk"], pnl=[2_000_000.0])
    results = validate_labels_frame(df)
    assert any("|pnl| > 1e6" in f for f in results["failed"])


def test_moderately_large_pnl_within_bound_passes():
    # 900k is under the 1e6 sanity threshold and should not be flagged.
    df = make_df(wallet_address=["0xA"], label=["high_risk"], pnl=[900_000.0])
    results = validate_labels_frame(df)
    assert not any("|pnl| > 1e6" in f for f in results["failed"])


def test_win_rate_out_of_range_fails():
    df = make_df(wallet_address=["0xA"], label=["low_risk"], win_rate=[120.0])
    results = validate_labels_frame(df)
    assert any("win_rate outside [0,100]" in f for f in results["failed"])


def test_null_label_fails():
    df = make_df(wallet_address=["0xA"], label=[None])
    results = validate_labels_frame(df)
    assert any("null labels" in f for f in results["failed"])


def test_missing_required_columns_reported_without_keyerror():
    df = make_df(wallet_address=["0xA"])
    results = validate_labels_frame(df)
    assert any("Missing required columns" in f for f in results["failed"])


def test_committed_labels_fixture_is_valid():
    """The committed sample labels used by the notebook must pass validation."""
    from pathlib import Path

    from src.validate_labels import validate_labels

    path = Path(__file__).resolve().parents[1] / "data" / "labels.csv"
    results = validate_labels(str(path))
    assert results["failed"] == []
    assert results["total"] == 4
