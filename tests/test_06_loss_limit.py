"""STEP 6 · 손실 한도 (KIT 08) — mylab/research.py drawdown_limit"""
import numpy as np
import pandas as pd


def crash():
    # slow climb, then one -15% day: close falls under its 50-day mean on the same day the -10% limit is hit
    idx = pd.bdate_range("2021-01-04", periods=200)
    return pd.Series(np.r_[100 * 1.001 ** np.arange(150), np.full(50, 100 * 1.001 ** 149 * 0.85)], index=idx)


def test_limit_shape(research, prices):
    r = research.drawdown_limit(prices, "sma", {"n": 50}, 0.001, -0.05)
    assert r["limit"] == -0.05 and len(r["net"]) == len(prices)
    assert r["hits"] and all(isinstance(h, str) for h in r["hits"])
    assert 0 <= r["alreadyOut"] <= len(r["hits"])


def test_same_result_when_strategy_already_sells(research, engine):
    close = crash()
    r = research.drawdown_limit(close, "sma", {"n": 50}, 0.001, -0.1)
    assert len(r["hits"]) == 1 and r["alreadyOut"] == 1
    assert r["net"] == engine.run(close, "sma", {"n": 50}, cost=0.001)["net"]
