"""STEP 3 · 수수료 (KIT 05) — mylab/engine.py run(cost=...) + mylab/research.py cost_grid"""
import numpy as np


def test_fee_only_on_trade_days(engine, prices):
    r0 = engine.run(prices, "sma", {"n": 50}, cost=0.0)
    r1 = engine.run(prices, "sma", {"n": 50}, cost=0.002)
    held = np.array(r1["held"])
    trade = np.abs(np.diff(np.r_[0, held])) > 0
    ratio = np.array(r1["net"]) / np.array(r0["net"])
    moved = np.r_[ratio[0] != 1, np.abs(np.diff(ratio)) > 1e-6]  # rounding of amounts aside
    assert not (moved & ~trade).any()
    assert r1["costPaid"] > 0 and r1["table"]["after"]["end"] < r0["table"]["after"]["end"]


def test_cost_grid(research, prices):
    g = research.cost_grid(prices, "sma", {"n": 50})
    assert [x["cost"] for x in g] == [0.0, 0.0005, 0.001, 0.002, 0.005]
    ends = [x["table"]["after"]["end"] for x in g]
    assert ends == sorted(ends, reverse=True)
    assert len({x["switches"] for x in g}) == 1  # fee changes the money, not the trades
