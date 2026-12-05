"""STEP 2 · 전략을 코드로, 결과 읽기 (KIT 03–04) — mylab/engine.py"""
import numpy as np


def test_three_strategies_with_default_params(engine):
    """실패하면: RULES의 params가 sma {"n": 50}, cross {"fast": 20, "slow": 100}, momentum {"n": 120}과 글자 그대로 같은지 봅니다."""
    assert engine.RULES["sma"]["params"] == {"n": 50}
    assert engine.RULES["cross"]["params"] == {"fast": 20, "slow": 100}
    assert engine.RULES["momentum"]["params"] == {"n": 120}


def test_signal_is_long_only(engine, prices):
    for rule, spec in engine.RULES.items():
        sig = engine.decide(prices, rule, spec["params"])
        assert set(sig.unique()) <= {0, 1}, rule


def test_no_lookahead(engine, prices):
    # changing prices after day k must not change any signal up to day k
    k = 600
    later = prices.copy()
    later.iloc[k + 1:] *= 3
    for rule, spec in engine.RULES.items():
        a, b = engine.decide(prices, rule, spec["params"]), engine.decide(later, rule, spec["params"])
        assert (a.iloc[:k + 1] == b.iloc[:k + 1]).all(), rule


def test_signal_today_is_held_from_tomorrow(engine, prices):
    """실패하면: run의 held 줄이 held = decided.shift(1).fillna(first_held)인지 봅니다. KIT 03 STEP 4는 일부러 이 실패를 만듭니다."""
    sig = engine.decide(prices, "sma", {"n": 50}).tolist()
    r = engine.run(prices, "sma", {"n": 50}, cost=0.0)
    assert r["held"][0] == 0 and r["held"][1:] == sig[:-1]


def test_result_table(engine, prices):
    r = engine.run(prices, "sma", {"n": 50}, cost=0.0)
    assert r["gross"] == r["net"]  # no fee: before == after
    held = np.array(r["held"])
    assert r["switches"] == r["buys"] + r["sells"] == int(np.abs(np.diff(np.r_[0, held])).sum())
    t = r["table"]["after"]
    assert set(t) >= {"end", "return", "cagr", "vol", "mdd", "days"}
    assert t["days"] == len(prices) and t["mdd"] <= 0
    assert r["buyHold"]["end"] == round(prices.iloc[-1] / prices.iloc[0] * 10_000_000)
