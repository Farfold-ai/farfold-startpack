"""STEP 3b · 거래 비용 분석 (KIT 05) — mylab/costs.py ledger · sensitivity · break_even · frequency_table"""
import math

import numpy as np


def test_ledger_sums_to_fees_paid(engine, costs, prices):
    r = engine.run(prices, "sma", {"n": 50}, cost=0.002)
    book = costs.ledger(r)
    assert list(book.columns) == ["date", "side", "equityBefore", "costRate", "costAmount"]
    assert len(book) == r["switches"] and set(book["side"]) <= {"매수", "매도"}
    assert round(book["costAmount"].sum()) == r["feesPaid"]


def test_zero_cost_net_equals_gross(engine, prices):
    r = engine.run(prices, "sma", {"n": 50}, cost=0.0)
    assert r["net"] == r["gross"] and r["feesPaid"] == 0 and r["costImpact"] == 0


def test_sensitivity_same_trades_and_falling_final(costs, prices):
    rows = costs.sensitivity(prices, "sma", {"n": 20}, costs=(0, .0005, .001, .002, .005, .01))
    assert len({x["trades"] for x in rows}) == 1            # 비용은 신호를 바꾸지 않습니다
    ends = [x["end"] for x in rows]
    assert all(a > b for a, b in zip(ends, ends[1:]))       # 비용이 클수록 최종 평가금액이 엄격하게 줄어듭니다


def test_break_even_exact_hits_start(engine, costs, prices):
    start = 10_000_000
    b = costs.break_even(prices, "sma", {"n": 20}, start)
    assert b is not None
    for v in (b["approx"], b["exact"]):
        assert math.isfinite(v) and v > 0
    end = engine.run(prices, "sma", {"n": 20}, cost=b["exact"], start=start)["net"][-1]
    assert abs(end / start - 1) < 0.001


def test_break_even_none_without_gain(engine, costs, prices):
    falling = prices * np.exp(-0.002 * np.arange(len(prices)))   # 가짜 종가에 하루 -0.2%씩 하락 흐름을 얹습니다
    zero = engine.run(falling, "sma", {"n": 20}, cost=0.0)
    assert zero["switches"] > 0 and zero["net"][-1] <= 10_000_000   # 비용 0에서도 원금 아래
    assert costs.break_even(falling, "sma", {"n": 20}, start=10_000_000) is None


def test_frequency_table_ranks(costs, prices):
    rows = costs.frequency_table(prices, periods=(10, 50, 200), costs=(0.0, 0.002))
    assert len(rows) == 6
    for c in (0.0, 0.002):
        part = [x for x in rows if x["cost"] == c]
        assert sorted(x["rank"] for x in part) == [1, 2, 3]
        best = min(part, key=lambda x: x["rank"])
        assert best["end"] == max(x["end"] for x in part)
