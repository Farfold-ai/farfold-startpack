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


# ── KIT 07 아웃오브샘플 검증 ──────────────────────────────────
# 순서가 곧 규칙입니다.
#   1 시간순으로 나눈다(섞지 않음)        split_by_time
#   2 후보를 학습 구간에서만 돌린다       train_rows
#   3 미리 정한 기준으로 고른다           select_setting (학습 구간 결과 행만 받음)
#   4 고른 설정과 기준을 적는다           out_of_sample의 "selected"
#   5 고정한다                            frozen: 이후 바꾸지 않음
#   6 고정한 설정 하나만 검증 구간에서 돌린다   validation_run
#   7 결과를 남긴다                        out_of_sample 반환값
# 나머지 후보의 검증 구간 성과(posthoc_validation)는 고른 뒤에 교육용으로만 계산합니다. 선택에는 쓰이지 않습니다.
#
# 검증 구간 계산 방식: "구간마다 초기 투자금을 다시 정하는 독립 비교"입니다(이어지는 연속 백테스트가 아님).
#   - 검증 구간 이전 주가는 지표(이평선) 계산에만 씁니다. 학습 구간 수익률은 검증 평가금액에 섞이지 않습니다.
#   - 검증 구간 첫날 포지션 = 전날(검증 시작 - 1일) 종가로 낸 신호(first_held).
#   - 첫날 보유로 시작하면, 새 계좌(초기 투자금 현금)가 첫날 종가에 매수하는 것으로 보고 매수 비용을 한 번 뺍니다.
#   - 첫 수익률은 둘째 날부터: 기준가는 검증 구간 첫날 종가입니다(전날→첫날 수익률은 어느 구간에도 들어가지 않음).
#   - 마지막 날 보유분은 그날 종가로 평가하고, 청산(매도) 비용은 빼지 않습니다.
#   - 단순 보유도 검증 구간 첫날 종가에서 시작하고 거래 비용이 없습니다.

CRITERIA = {   # 고르는 기준(실행 전에 정합니다). 모두 "클수록 좋다"로 맞춰 둡니다
    "final": lambda m: m["end"],    # 수수료 차감 후 최종 평가금액 (기본)
    "cagr": lambda m: m["cagr"],    # 연평균 수익률
    "mdd": lambda m: m["mdd"],      # MDD는 0 이하라, 가장 큰 값 = |MDD|가 가장 작은 값
}
SPLITS = (0.5, 0.6, 2 / 3, 0.7, 0.8)   # 분할 비율 민감도에서 돌려 볼 비율(탐색용)


def lookback(rule: str, params: dict) -> int:
    """신호를 처음 낼 수 있을 때까지 필요한 거래일 수. 이평선 n일은 n일째, 모멘텀 n일은 n+1일째부터 값이 있습니다."""
    if rule == "cross":
        return int(params["slow"])
    if rule == "momentum":
        return int(params["n"]) + 1
    return int(params["n"])


def split_by_time(close: pd.Series, split: float) -> tuple[pd.Series, pd.Series, int]:
    """시간순으로 앞(학습)·뒤(검증)를 나눕니다. 섞지 않으므로 학습 구간의 모든 날이 검증 구간보다 앞입니다."""
    if not close.index.is_monotonic_increasing:
        raise ValueError("날짜가 오름차순이어야 합니다(섞인 데이터는 나누지 않습니다)")
    cut = int(len(close) * split)                    # 나누는 지점(학습 구간 거래일 수)
    if not 0 < cut < len(close):
        raise ValueError("split이 너무 작거나 커서 한쪽 구간이 비었습니다")
    return close.iloc[:cut], close.iloc[cut:], cut


def _table(r: dict) -> dict:
    """run 결과에서 결과표 숫자 + 매매 횟수 · 실제 누적 거래 비용 · 거래 비용 영향만 남깁니다."""
    return {**r["table"]["after"], "trades": r["switches"], "feesPaid": r["feesPaid"], "costImpact": r["costImpact"]}


def train_rows(train: pd.Series, rule: str, cost: float) -> list[dict]:
    """2단계: 후보마다 학습 구간 주가만으로 백테스트합니다. 검증 구간 주가는 인자로 받지도 않습니다."""
    return [{"params": p, "in": _table(engine.run(train, rule, p, cost=cost))} for p in candidates(rule)]


def select_setting(rows: list[dict], criterion: str = "final") -> int:
    """3단계: 학습 구간 결과 행({"params", "in"})만 보고 미리 정한 기준으로 1등 번호를 고릅니다.
    행에 다른 칸(예: 검증 결과 "out")이 붙어 있어도 읽지 않습니다. 같은 값이면 앞 번호를 고릅니다."""
    key = CRITERIA[criterion]
    return max(range(len(rows)), key=lambda i: key(rows[i]["in"]))


def validation_run(close: pd.Series, rule: str, params: dict, cost: float, cut: int, warmup: str = "full") -> dict:
    """6단계: 설정 하나를 검증 구간(close[cut:])에서 돌립니다.

    warmup="full"       전체 주가로 그날까지의 신호를 계산한 뒤 검증 구간 부분만 씁니다(기본, 레슨 방식).
                        200일 이평선이면 검증 시작 전 200거래일은 지표 계산에만 쓰입니다.
    warmup="recompute"  검증 구간만 잘라 처음부터 다시 계산합니다. 첫 n일은 이평선이 비어 현금입니다(비교용).
    """
    test = close.iloc[cut:]
    if warmup == "recompute":
        return engine.run(test, rule, params, cost=cost)
    if warmup != "full":
        raise ValueError("warmup은 'full' 또는 'recompute'")
    # 신호는 그날 종가까지만 보므로, 전체 주가로 계산해도 검증 구간 주가가 그 이전 신호에 들어가지 않습니다.
    dec = engine.decide(close.astype(float), rule, params)
    return engine.run(test, rule, params, cost=cost, exposure=dec.iloc[cut:], first_held=int(dec.iloc[cut - 1]))


def posthoc_validation(close: pd.Series, rule: str, cost: float, cut: int) -> list[dict]:
    """사후 비교(교육용): 고르지 않은 후보까지 검증 구간에서 돌린 결과. 선택이 끝난 뒤에만 부릅니다."""
    return [_table(validation_run(close, rule, p, cost, cut)) for p in candidates(rule)]


def posthoc_ranks(values: list[float]) -> list[int]:
    """큰 값이 1등인 순위(같은 값이면 앞 번호가 앞 순위)."""
    order = sorted(range(len(values)), key=lambda i: -values[i])
    return [order.index(i) + 1 for i in range(len(values))]


def _span(s: pd.Series) -> dict:
    return {"start": s.index[0].strftime("%Y-%m-%d"), "end": s.index[-1].strftime("%Y-%m-%d"), "days": len(s)}


def out_of_sample(close: pd.Series, rule: str, cost: float, split: float = 2 / 3, criterion: str = "final") -> dict:
    """앞 2/3(학습 구간)에서만 1등 설정을 고르고, 고정한 그 설정을 뒤 1/3(검증 구간)에서 처음 돌려 봅니다 (KIT 07).

    좋은 설정을 고른 기간에서 성과를 재면 실제보다 좋아 보입니다(과최적화).
    고를 때 보지 않은 기간에서도 성과가 유지되는지 확인하는 것이 아웃오브샘플 검증입니다.
    """
    train, test, cut = split_by_time(close, split)                     # 1 시간순 분할
    rows = train_rows(train, rule, cost)                               # 2 학습 구간에서만 백테스트
    picked = select_setting(rows, criterion)                           # 3 미리 정한 기준으로 선택
    frozen = dict(rows[picked]["params"])                              # 4·5 기록하고 고정(이후 바꾸지 않음)
    v = validation_run(close, rule, frozen, cost, cut)                 # 6 고정한 설정 하나만 검증
    validation = _table(v)
    # 여기부터는 사후 비교(교육용). 선택은 위에서 끝났고, 아래 값은 picked를 바꾸지 않습니다.
    post = posthoc_validation(close, rule, cost, cut)
    for r, out in zip(rows, post):
        r["out"] = out
    tr_bh = engine.run(train, rule, frozen, cost=cost)["buyHold"]
    return {   # 7 결과
        "splitDate": close.index[cut].strftime("%Y-%m-%d"), "inDays": cut, "outDays": len(test),
        "train": _span(train), "validation": _span(test), "split": split,
        "candidates": candidates(rule), "criterion": criterion,
        "picked": picked, "selected": {"params": frozen, "criterion": criterion, "train": rows[picked]["in"]},
        "validationResult": validation,                                # 고정한 설정의 검증 구간 성과
        "benchmark": {"train": tr_bh, "validation": v["buyHold"]},     # 단순 보유(첫날 종가 시작, 거래 비용 없음)
        "rows": rows,                                                  # in: 학습 구간 · out: 사후 비교용
        "posthocRanks": posthoc_ranks([r["end"] for r in post]),       # 사후 비교: 후보별 검증 구간 순위
    }


def warmup_timeline(close: pd.Series, rule: str, params: dict, cost: float, split: float = 2 / 3) -> dict:
    """검증 구간 지표 준비 기간을 두 방식으로 비교합니다(전체 주가로 계산 vs 검증 구간만 잘라 다시 계산)."""
    _, test, cut = split_by_time(close, split)
    need = lookback(rule, params)
    day = lambda i: close.index[i].strftime("%Y-%m-%d") if i < len(close) else None
    out = {"validationStartIndex": cut, "validationStart": day(cut), "lookback": need,
           # 검증 시작 전 마지막 need거래일: 첫날 포지션(전날 신호)을 정하는 지표에만 쓰입니다
           "warmup": {"start": day(max(cut - need, 0)), "end": day(cut - 1), "days": min(need, cut)}}
    for mode in ("full", "recompute"):
        r = validation_run(close, rule, params, cost, cut, warmup=mode)
        first = next((i for i, h in enumerate(r["held"]) if h == 1), None)
        first_ind = need - 1 if mode == "full" else cut + need - 1    # 지표 값이 처음 생기는 날(전체 기준 번호)
        out[mode] = {"firstIndicatorIndex": first_ind, "firstIndicatorDay": day(first_ind),
                     "firstHeldIndex": None if first is None else cut + first,
                     "firstHeldDay": None if first is None else r["dates"][first],
                     "end": r["table"]["after"]["end"]}
    return out


def split_sensitivity(close: pd.Series, rule: str, cost: float, splits=SPLITS, criterion: str = "final") -> list[dict]:
    """분할 비율 민감도(탐색용). 비율마다 학습·검증 구간이 겹쳐 서로 독립된 검증이 아니고,
    결과를 보고 '가장 좋은 비율'을 고르면 그것도 과최적화입니다."""
    res = []
    for s in splits:
        o = out_of_sample(close, rule, cost, s, criterion)
        res.append({"split": round(s, 4), "train": o["train"], "validation": o["validation"],
                    "selected": o["selected"]["params"], "validationRank": o["posthocRanks"][o["picked"]],
                    "validationEnd": o["validationResult"]["end"], "buyHoldEnd": o["benchmark"]["validation"]["end"]})
    return res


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
