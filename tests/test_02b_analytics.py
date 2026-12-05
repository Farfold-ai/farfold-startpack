"""STEP 2 · KIT 04 성과 분석 — mylab/analytics.py (analyze · compare · report_md)"""
import numpy as np
import pandas as pd
import pytest


def tiny(engine):
    """손으로 계산할 수 있는 5일. 1일째 매수(비용 1%), 2일째 +20%, 3일째 매도(비용 1%)."""
    close = pd.Series([100, 100, 120, 144, 144], dtype=float, index=pd.bdate_range("2024-01-01", periods=5))
    signal = pd.Series([1, 1, 0, 0, 0], index=close.index)       # 하루 미뤄 held = 0 1 1 0 0
    return engine.run(close, "sma", {"n": 1}, cost=0.01, start=100_000, exposure=signal)


def test_fees_paid_vs_cost_impact_by_hand(engine):
    """실패하면: feesPaid는 매매한 날마다 '그 직전 평가금액 × cost'의 합인지,
    costImpact는 차감 전 - 차감 후 최종 평가금액인지 봅니다."""
    r = tiny(engine)
    # 차감 후: 100,000 × 0.99 = 99,000 → × 1.2 = 118,800 → × 0.99 = 117,612
    # 차감 전: 100,000 × 1.2 = 120,000
    assert r["net"][-1] == 117_612 and r["gross"][-1] == 120_000
    assert r["feesPaid"] == 1_000 + 1_188               # 매수일 100,000 × 1% + 매도일 118,800 × 1%
    assert r["costImpact"] == 120_000 - 117_612 == 2_388
    # 차이 200원 = 1일째 낸 1,000원이 그 뒤 20% 불어났을 몫
    assert r["costImpact"] - r["feesPaid"] == 1_000 * 0.2
    assert r["costImpactPct"] == round(1 - 117_612 / 120_000, 5)
    assert r["costPaid"] == r["costImpact"]             # 예전 이름은 costImpact와 같습니다


def test_fees_not_more_than_impact_when_rising(engine, prices):
    r = engine.run(prices, "sma", {"n": 50}, cost=0.001)
    assert 0 < r["feesPaid"] <= r["costImpact"]
    assert engine.run(prices, "sma", {"n": 50}, cost=0.0)["feesPaid"] == 0


def test_analyze_matches_metrics(engine, analytics, prices):
    """CAGR · 연 변동성 · MDD가 engine.metrics와 같은 식인지 봅니다."""
    r = engine.run(prices, "sma", {"n": 50}, cost=0.001)
    a, t = analytics.analyze(r, 10_000_000), r["table"]["after"]
    assert a["end"] == t["end"] and a["days"] == t["days"]
    for k_a, k_t in (("cagr", "cagr"), ("vol", "vol"), ("mdd", "mdd"), ("totalReturn", "return")):
        assert a[k_a] == pytest.approx(t[k_t], abs=2e-5), k_a
    assert (a["trades"], a["buys"], a["sells"]) == (r["switches"], r["buys"], r["sells"])
    assert a["feesPaid"] <= a["costImpact"]


def test_recovery_and_peak_before_trough(analytics):
    eq = pd.Series([100, 120, 90, 60, 80, 130], dtype=float, index=pd.bdate_range("2024-01-01", periods=6))
    a = analytics.curve(eq, 100)
    assert a["mdd"] == -0.5 and a["recovery"] == 1.0      # 반 토막 나면 두 배(+100%)가 돼야 되찾습니다
    assert (a["peakDate"], a["peakValue"], a["troughDate"], a["troughValue"]) == ("2024-01-02", 120, "2024-01-04", 60)
    assert a["peakDate"] < a["troughDate"]
    assert a["calmar"] == round(a["cagr"] / 0.5, 3)


def test_volatility_by_hand(analytics):
    """일간 수익률 +1%, −1%를 번갈아: 표본 표준편차(ddof=1) × √252."""
    daily = np.array([0.01, -0.01] * 50)
    eq = pd.Series(np.r_[1.0, np.cumprod(1 + daily)] * 100, index=pd.bdate_range("2024-01-01", periods=101))
    want = np.std(daily, ddof=1) * np.sqrt(252)
    assert analytics.curve(eq, 100)["vol"] == round(want, 5)


def test_compare_adds_buy_and_hold_without_cost(analytics, prices):
    rows = analytics.compare(prices, [("sma", {"n": 50}), ("momentum", {"n": 120})], 0.001, 10_000_000)
    assert [x["rule"] for x in rows] == ["sma", "momentum", "buyhold"]
    bh = rows[-1]
    assert bh["feesPaid"] == bh["costImpact"] == 0 and bh["end"] == round(prices.iloc[-1] / prices.iloc[0] * 10_000_000)
    md = analytics.report_md(rows)
    assert "실제 누적 거래 비용" in md and "거래 비용 영향" in md and "단순 보유" in md
