"""STEP 1 · 주가 데이터 불러오기와 점검 (KIT 02) — mylab/data.py"""
import numpy as np
import pandas as pd
import pytest


def test_valid_ticker(data):
    assert data.valid_ticker(" aapl ") == "AAPL"
    for t in ("005930.KS", "^KS11", "BRK-B"):
        assert data.valid_ticker(t) == t
    for bad in ("삼성전자", "", "A B", "x" * 16):
        with pytest.raises(ValueError):
            data.valid_ticker(bad)


def messy():
    idx = pd.to_datetime(["2024-01-03", "2024-01-02", "2024-01-03", "2024-01-04", "2024-01-15"])
    return pd.DataFrame({"close": [11.0, 10.0, 11.5, np.nan, -1.0]}, index=idx)


def test_check_reports_problems(data):
    r = data.check(messy())
    assert r["rows"] == 5 and r["first"] == "2024-01-02" and r["last"] == "2024-01-15"
    assert r["sorted"] is False and r["duplicates"] == 1 and r["missingClose"] == 1 and r["nonPositive"] == 1
    assert r["longGaps"] == 1 and r["ok"] is False


def test_clean_fixes_them(data):
    out = data.clean(messy())
    assert out.index.is_monotonic_increasing and not out.index.duplicated().any()
    assert out["close"].tolist() == [10.0, 11.5]  # last value of a duplicated date wins
    assert data.check(out)["ok"] is True


def test_window_needs_60_trading_days(data, prices):
    df = prices.to_frame("close")
    assert len(data.window(df, "2021-01-04", "2021-12-31")) > 60
    with pytest.raises(ValueError):
        data.window(df, "2021-01-04", "2021-02-15")
