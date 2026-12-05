"""백테스트 한 번 위에 쌓는 연구 단계들.

KIT 05 수수료별 비교 · KIT 06 전략 비교 · KIT 07 아웃오브샘플 검증 · KIT 08 손실 한도 · KIT 09–10 백테스트 검증
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from . import engine

COSTS = [0.0, 0.0005, 0.001, 0.002, 0.005]   # 비교할 수수료: 0%, 0.05%, 0.1%, 0.2%, 0.5% (매수·매도 각각)


def cost_grid(close: pd.Series, rule: str, params: dict) -> list[dict]:
    """같은 전략을 수수료만 바꿔 다섯 번 돌립니다. 매매 횟수는 그대로이고 평가금액만 달라집니다."""
    return [{"cost": c, **engine.summary(engine.run(close, rule, params, cost=c))} for c in COSTS]


def candidates(rule: str) -> list[dict]:
    """비교할 설정 후보. 골든크로스는 (단기, 장기) 이평선 쌍, 나머지는 기간 n."""
    if rule == "cross":
        return [{"fast": f, "slow": s} for f, s in [(10, 50), (20, 100), (50, 200)]]
    return [{"n": n} for n in (10, 20, 50, 100, 200)]


def compare(close: pd.Series, rule: str, cost: float) -> list[dict]:
    """종목·기간·수수료는 그대로 두고 설정만 바꿔 나란히 봅니다 (KIT 06)."""
    out = []
    for p in candidates(rule):
        r = engine.run(close, rule, p, cost=cost)
        out.append({"params": p, "net": r["net"], **engine.summary(r)})
    return out


def out_of_sample(close: pd.Series, rule: str, cost: float, split: float = 2 / 3) -> dict:
    """앞 2/3(학습 구간)에서만 1등 설정을 고르고, 뒤 1/3(검증 구간)에서 처음 돌려 봅니다 (KIT 07).

    좋은 설정을 고른 기간에서 성과를 재면 실제보다 좋아 보입니다(과최적화).
    고를 때 보지 않은 기간에서도 순위가 유지되는지 확인하는 것이 아웃오브샘플 검증입니다.
    """
    cut = int(len(close) * split)                      # 나누는 지점(학습 구간 거래일 수)
    train, test = close.iloc[:cut], close.iloc[cut:]
    rows = []
    for p in candidates(rule):
        a = engine.run(train, rule, p, cost=cost)      # 학습 구간 성과: 검증 구간 주가는 전혀 쓰지 않습니다
        # 검증 구간을 따로 잘라 처음부터 계산하면 첫 n일 동안 이평선이 비어 매수하지 못합니다.
        # 그래서 전체 주가로 신호를 계산한 뒤 뒷부분만 씁니다. 신호는 그날까지의 주가만 보므로 미래를 보지 않습니다.
        dec = engine.decide(close.astype(float), rule, p)
        b = engine.run(test, rule, p, cost=cost, exposure=dec.iloc[cut:], first_held=int(dec.iloc[cut - 1]))
        rows.append({"params": p, "in": a["table"]["after"], "out": b["table"]["after"]})
    best = max(range(len(rows)), key=lambda i: rows[i]["in"]["end"])   # 학습 구간 최종 평가금액 1등
    return {"splitDate": close.index[cut].strftime("%Y-%m-%d"), "inDays": cut, "outDays": len(test),
            "picked": best, "rows": rows}


def drawdown_limit(close: pd.Series, rule: str, params: dict, cost: float, limit: float) -> dict:
    """평가금액이 고점 대비 limit(예: -0.1 = -10%)만큼 빠지면 전량 매도하고 관망합니다.
    전략에서 새 매수 신호(0→1)가 나오면 다시 매수합니다 (KIT 08)."""
    decided = engine.decide(close.astype(float), rule, params).to_numpy()   # 전략 신호(그날 종가 기준)
    ret = close.astype(float).pct_change().fillna(0).to_numpy()            # 일간 수익률
    eq, peak = 1.0, 1.0          # 평가금액과 그때까지의 고점(1.0 = 초기 투자금 기준 비율)
    held_prev = 0                # 어제 포지션
    blocked = False              # True면 손실 한도에 걸려 관망 중
    out = np.zeros(len(close), dtype=int)   # 날마다 실제로 들고 있던 포지션을 적어 둡니다
    hits, already_out = [], 0
    for t in range(1, len(close)):
        want = decided[t - 1]    # 어제 종가로 낸 신호 → 오늘 보유할지(하루 미루기, engine.run과 같은 규칙)
        # 관망 중인데 전략이 '현금 → 보유'로 새로 바뀌었으면 관망을 풀고 다시 매수합니다
        if blocked and want == 1 and decided[t - 2 if t >= 2 else 0] == 0:
            blocked, peak = False, eq        # 고점을 지금 평가금액으로 새로 잡습니다(한도를 여기서부터 다시 셈)
        held = 0 if blocked else want
        eq *= 1 + held * ret[t] - abs(held - held_prev) * cost   # 오늘 평가금액(매매한 날은 수수료 차감)
        peak = max(peak, eq)
        if not blocked and eq / peak - 1 <= limit:               # 고점 대비 손실이 한도에 닿았다
            blocked = True                                       # 내일부터 현금으로 관망
            hits.append(close.index[t].strftime("%Y-%m-%d"))
            # 같은 날 전략도 이미 매도 신호(0)를 냈다면, 한도가 없어도 내일 현금이었습니다 → 결과가 같아집니다
            already_out += int(decided[t] == 0)
        out[t], held_prev = held, held
    # engine.run은 받은 신호를 하루 미뤄 쓰므로, 하루 앞당겨 넘겨야 위에서 정한 포지션 그대로 계산됩니다
    exposure = pd.Series(np.roll(out, -1), index=close.index)
    exposure.iloc[-1] = out[-1]
    r = engine.run(close, rule, params, cost=cost, exposure=exposure)
    return {"limit": limit, "hits": hits, "alreadyOut": already_out, "net": r["net"], **engine.summary(r)}


def checks(close: pd.Series, rule: str, params: dict, cost: float) -> list[dict]:
    """결과 숫자를 믿기 전에 통과해야 하는 검사 6개 (KIT 09–10).
    AI가 쓴 백테스트 코드에서 자주 나오는 실수를 하나씩 잡습니다."""
    close = close.astype(float)
    base = engine.run(close, rule, params, cost=cost)
    held = np.array(base["held"])
    res = []

    # 1) 미래 데이터 참조(룩어헤드): k일 이후 주가를 크게 바꿔도 k일까지의 포지션은 같아야 합니다.
    #    달라진다면 과거 신호가 미래 주가를 보고 있다는 뜻입니다(shift(1) 누락, 전체 기간 평균 사용 등).
    k = len(close) * 2 // 3
    bent = close.copy()
    bent.iloc[k + 1:] = bent.iloc[k + 1:] * np.linspace(0.5, 2.0, len(bent) - k - 1)
    held2 = np.array(engine.run(bent, rule, params, cost=cost)["held"])
    res.append({"name": "미래 데이터 참조 없음 (룩어헤드 방지)", "passed": bool((held[:k + 2] == held2[:k + 2]).all()),
                "detail": f"{k + 1}일째 이후 주가를 바꿔도 그날까지 포지션이 같은지 비교"})

    # 2) 이평선을 계산할 만큼 날이 쌓이기 전에는 매수하면 안 됩니다(빈 값을 0이나 다른 값으로 채운 실수).
    warm = max(int(v) for v in params.values())
    res.append({"name": f"지표 계산 전 {warm}일은 매수 없음", "passed": bool((held[:warm] == 0).all()),
                "detail": "이평선·모멘텀을 계산할 데이터가 쌓이기 전에는 보유하지 않음"})

    # 3) 포지션은 0(현금) 또는 1(전량 보유)만. 0.5나 -1이 나오면 분할 매수·공매도가 섞인 것입니다.
    res.append({"name": "포지션은 전량 보유 또는 현금", "passed": bool(set(np.unique(held)) <= {0, 1}), "detail": "분할 매수·공매도 없음"})

    # 4) 같은 입력이면 같은 결과: 무작위 값이나 실행 순서에 따라 숫자가 바뀌면 결과를 믿을 수 없습니다.
    again = engine.run(close, rule, params, cost=cost)
    res.append({"name": "재실행 결과 일치", "passed": again["net"] == base["net"], "detail": "두 번 실행해 평가금액 곡선 비교"})

    # 5) 판다스로 한 번에 계산한 결과를, 하루씩 반복문으로 다시 계산해 같은지 봅니다(서로 다른 방법으로 교차 확인).
    eq, prev = 10_000_000.0, 0
    ret = close.pct_change().fillna(0).to_numpy()
    for t in range(len(close)):
        eq *= 1 + held[t] * ret[t] - abs(held[t] - prev) * cost
        prev = held[t]
    res.append({"name": "일별 재계산 결과 일치", "passed": bool(abs(eq - base["net"][-1]) < 2),   # 2원 미만 차이는 반올림
                "detail": f"일별 계산 {eq:,.0f} · 백테스트 {base['net'][-1]:,.0f}"})

    # 6) 수수료는 매매한 날에만: 차감 후/차감 전 비율이 바뀐 날이 모두 포지션이 바뀐 날이어야 합니다.
    g, n = np.array(base["gross"]), np.array(base["net"])
    gap_moves = np.flatnonzero(np.abs(np.diff(n / g)) > 1e-5) + 1   # 금액을 원 단위로 반올림해서 아주 작은 차이는 무시
    switch_days = np.flatnonzero(np.abs(np.diff(held)) > 0) + 1
    res.append({"name": "수수료는 매매한 날에만 반영", "passed": bool(set(gap_moves) <= set(switch_days)),
                "detail": f"수수료 반영일 {len(gap_moves)}일 · 매매일 {len(switch_days)}일"})
    return res
