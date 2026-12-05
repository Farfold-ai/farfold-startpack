"""STEP 5b · KIT 07 검증 기능 — research.split_by_time · select_setting · validation_run · warmup_timeline · split_sensitivity

정답 코드(QL_PKG=quantlab) 기준입니다. mylab에 아직 이 함수들이 없으면 건너뜁니다.
테스트를 모두 통과해도 '누수가 없다'는 증명은 아닙니다. 여기 적은 실수만 잡습니다.
"""
import inspect

import numpy as np
import pandas as pd
import pytest

SPLIT = 2 / 3


@pytest.fixture
def rs(research):
    if not hasattr(research, "select_setting"):
        pytest.skip("KIT 07 검증 기능(select_setting 등)은 정답 코드 quantlab/research.py에 있습니다")
    return research


def trend_then_zigzag(n_train=600, n_test=300):
    """학습 구간은 날마다 오르내리며 천천히 올라 긴 이평선이 유리하고,
    검증 구간은 한 달 남짓 주기로 크게 출렁여 짧은 이평선이 유리한 가짜 주가(실제 주가 아님)."""
    t = np.arange(n_train)
    a = 100 * np.cumprod(1 + 0.001 + 0.015 * (-1) ** t)
    u = np.arange(n_test)
    b = a[-1] * (1 + 0.0004 * u) * (1 + 0.08 * np.sin(u / 6))
    idx = pd.bdate_range("2020-01-01", periods=n_train + n_test)
    return pd.Series(np.concatenate([a, b]), index=idx)


def test_split_is_time_ordered_without_gap_or_overlap(rs, prices):
    """잡는 실수: 무작위로 섞어 나누기, 경계 하루를 두 구간에 넣거나 빠뜨리기."""
    train, test, cut = rs.split_by_time(prices, SPLIT)
    assert train.index.max() < test.index.min()
    assert train.index.append(test.index).equals(prices.index)
    with pytest.raises(ValueError):
        rs.split_by_time(prices.sample(frac=1, random_state=0), SPLIT)


def test_pick_follows_training_not_validation(rs):
    """잡는 실수: 1등을 검증 구간 결과로 고르기. 이 가짜 주가에서는 두 구간 1등이 다릅니다."""
    close = trend_then_zigzag()
    o = rs.out_of_sample(close, "sma", 0.001)
    ins = [r["in"]["end"] for r in o["rows"]]
    outs = [r["out"]["end"] for r in o["rows"]]
    assert int(np.argmax(ins)) != int(np.argmax(outs))   # 전제: 두 구간 1등이 다름
    assert o["picked"] == int(np.argmax(ins))
    assert o["posthocRanks"][o["picked"]] != 1


@pytest.mark.parametrize("how", ["half", "noise", "reverse", "random_walk"])
def test_changing_validation_prices_keeps_the_pick(rs, prices, how):
    """잡는 실수: 고르는 단계가 검증 구간 주가를 어딘가에서 읽기(전체 기간 run, 전체 기간 정규화 등)."""
    cut = int(len(prices) * SPLIT)
    rng = np.random.default_rng(11)
    later = prices.copy()
    tail = later.iloc[cut:].to_numpy()
    if how == "half":
        tail = tail * 0.5
    elif how == "noise":
        tail = tail * (1 + rng.normal(0, 0.05, len(tail)))            # 날마다 다른 크기로 흔듦
    elif how == "reverse":
        tail = tail[::-1]
    else:
        tail = tail[0] * np.cumprod(1 + rng.normal(0, 0.02, len(tail)))
    later.iloc[cut:] = tail
    for criterion in rs.CRITERIA:
        a = rs.out_of_sample(prices, "sma", 0.001, criterion=criterion)
        b = rs.out_of_sample(later, "sma", 0.001, criterion=criterion)
        assert a["picked"] == b["picked"] and a["selected"] == b["selected"]
        assert [r["in"] for r in a["rows"]] == [r["in"] for r in b["rows"]]


def test_future_rows_do_not_change_earlier_signals(rs, engine, prices):
    """잡는 실수: 전체 기간 평균, bfill, shift(-1)처럼 뒤쪽 날짜가 앞쪽 신호에 스며드는 계산."""
    k = 700
    full = engine.decide(prices, "sma", {"n": 200})
    short = engine.decide(prices.iloc[:k], "sma", {"n": 200})
    longer = engine.decide(pd.concat([prices, prices.iloc[-50:] * 3]).reset_index(drop=True), "sma", {"n": 200})
    assert short.equals(full.iloc[:k])
    assert (longer.iloc[:len(prices)].to_numpy() == full.to_numpy()).all()


def test_select_setting_reads_only_training_rows(rs):
    """잡는 실수: 선택 함수가 검증 결과("out")나 주가 전체를 받아서 쓰기."""
    assert list(inspect.signature(rs.select_setting).parameters) == ["rows", "criterion"]
    base = [{"params": {"n": n}, "in": {"end": e, "cagr": c, "mdd": m}}
            for n, e, c, m in [(10, 100, 0.03, -0.30), (20, 140, 0.05, -0.20), (50, 120, 0.04, -0.10)]]
    with_out_a = [{**r, "out": {"end": 999 - i, "cagr": 9, "mdd": 0}} for i, r in enumerate(base)]
    with_out_b = [{**r, "out": {"end": i, "cagr": -9, "mdd": -1}} for i, r in enumerate(base)]
    for crit, want in (("final", 1), ("cagr", 1), ("mdd", 2)):   # mdd는 |MDD|가 가장 작은 행
        assert rs.select_setting(base, crit) == rs.select_setting(with_out_a, crit) \
            == rs.select_setting(with_out_b, crit) == want


def test_warmup_uses_only_prices_before_validation(rs, engine, prices):
    """잡는 실수: 검증 시작 전날 신호(첫날 포지션)가 검증 구간 주가를 보기 · 검증 구간만 잘라 이평선을 새로 계산하기."""
    _, _, cut = rs.split_by_time(prices, SPLIT)
    later = prices.copy()
    later.iloc[cut:] *= np.linspace(0.3, 3.0, len(prices) - cut)
    ma = prices.rolling(200).mean()
    ma2 = later.rolling(200).mean()
    assert ma.iloc[cut - 1] == ma2.iloc[cut - 1] == prices.iloc[cut - 200:cut].mean()
    assert engine.decide(prices, "sma", {"n": 200}).iloc[cut - 1] == engine.decide(later, "sma", {"n": 200}).iloc[cut - 1]
    tl = rs.warmup_timeline(prices, "sma", {"n": 200}, 0.001)
    assert tl["warmup"] == {"start": prices.index[cut - 200].strftime("%Y-%m-%d"),
                            "end": prices.index[cut - 1].strftime("%Y-%m-%d"), "days": 200}
    assert tl["full"]["firstIndicatorIndex"] == 199 and tl["recompute"]["firstIndicatorIndex"] == cut + 199
    assert tl["recompute"]["firstHeldIndex"] >= cut + 200        # 잘라 계산하면 첫 200일은 현금


@pytest.mark.parametrize("held_before", [0, 1])
def test_validation_day_one_position_and_cost(rs, engine, prices, held_before):
    """잡는 실수: 검증 첫날 포지션·비용 규칙을 모르고 숫자를 해석하기.
    규칙(engine.run): 첫날 포지션 = 전날 신호. 보유로 시작하면 새 계좌가 첫날 종가에 사므로 매수 비용 1회, 첫날 수익률 0.
    마지막 날 청산 비용 없음. 단순 보유는 첫날 종가 시작, 비용 없음."""
    _, test, cut = rs.split_by_time(prices, SPLIT)
    dec = engine.decide(prices, "sma", {"n": 50})
    dec.iloc[cut - 1] = held_before                                # 경계 상태를 고정해 두 경우를 모두 봅니다
    cost, start = 0.002, 10_000_000
    r = engine.run(test, "sma", {"n": 50}, cost=cost, exposure=dec.iloc[cut:], first_held=held_before)
    assert r["held"][0] == held_before
    assert r["net"][0] == round(start * (1 - cost * held_before))  # 첫날: 수익률 0, 보유면 매수 비용만
    assert r["buys"] >= held_before
    assert r["buyHold"]["end"] == round(test.iloc[-1] / test.iloc[0] * start)   # 단순 보유: 비용 없음
    g, n = r["gross"][-1], r["net"][-1]
    assert r["costImpact"] == round(g - n) and r["held"][-1] in (0, 1)
    # 마지막 날 보유분을 판다고 가정해 비용을 한 번 더 빼지 않습니다
    held = np.array(r["held"]); ret = test.pct_change().fillna(0).to_numpy()
    sw = np.abs(np.diff(np.concatenate([[0], held])))
    assert abs(n - start * np.prod(1 + held * ret - sw * cost)) < 2


def test_training_returns_do_not_enter_validation_equity(rs, prices):
    """잡는 실수: 학습 구간 평가금액을 이어 붙여 검증 성과를 부풀리기(독립 비교가 아니게 됨)."""
    _, _, cut = rs.split_by_time(prices, SPLIT)
    moved = prices.copy()
    moved.iloc[:cut - 300] *= 5                                    # 지표 준비 기간(200일)보다 앞 주가만 크게 바꿈
    a = rs.validation_run(prices, "sma", {"n": 200}, 0.001, cut)
    b = rs.validation_run(moved, "sma", {"n": 200}, 0.001, cut)
    assert a["net"] == b["net"] and a["net"][0] <= 10_000_000      # 검증 구간은 초기 투자금에서 새로 시작


def test_frozen_setting_is_the_one_validated(rs, prices):
    """잡는 실수: 검증 중에 설정을 바꾸거나, 검증 결과를 다른 후보로 바꿔 적기."""
    o = rs.out_of_sample(prices, "sma", 0.001)
    assert o["selected"]["params"] == o["candidates"][o["picked"]] == o["rows"][o["picked"]]["params"]
    assert o["validationResult"] == o["rows"][o["picked"]]["out"]
    assert o["selected"]["criterion"] == o["criterion"] == "final"


def test_split_sensitivity_reports_each_ratio(rs, prices):
    """잡는 실수: 비율별 구간을 잘못 세거나, 표에 고른 설정이 아닌 것을 적기."""
    t = rs.split_sensitivity(prices, "sma", 0.001)
    assert [x["split"] for x in t] == [0.5, 0.6, 0.6667, 0.7, 0.8]
    for x in t:
        assert x["train"]["days"] + x["validation"]["days"] == len(prices)
        assert x["train"]["end"] < x["validation"]["start"]
        assert 1 <= x["validationRank"] <= 5
