"""거래 비용 분석 — 같은 신호에 비용 가정만 바꿔 결과가 얼마나 달라지는지 봅니다 (KIT 05).

    python -m quantlab.costs --rule sma --n 50
    python -m quantlab.costs --rule sma --n 50 --data-csv data/prices/SPY.csv

비용 모델: 매수 한 번, 매도 한 번마다 그 직전 평가금액의 cost 비율이 빠집니다.
cost 하나에 수수료와 슬리피지를 묶어 넣습니다. 세금은 따로 넣지 않습니다.
고정 비율이라 다음 날 시가 체결이나 밤사이 가격 변동(갭)은 재현하지 않습니다.
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from . import data, engine

COSTS = (0.0, 0.0005, 0.001, 0.002, 0.005)   # 0%, 0.05%, 0.1%, 0.2%, 0.5% (매수·매도 각각)
PERIODS = (10, 20, 50, 100, 200)             # 기간별 표에서 비교할 이동평균 기간
DEFAULT_START = 10_000_000
COST_TOLERANCE = 1e-7                        # 손익분기 비용을 찾을 때 멈추는 간격(비율 기준)
COST_SEARCH_MAX = 0.5                        # 손익분기 비용을 찾는 범위의 위쪽 끝(50%)
FILL_NOTE = "고정 비율 비용은 다음 날 시가 체결이나 밤사이 가격 변동을 재현하지 않습니다."


def ledger(result: dict) -> pd.DataFrame:
    """engine.run 결과에서 매매한 날만 뽑아 거래별 비용 내역표를 만듭니다.

    비용 금액 = 그 거래 직전 평가금액 × 비용 비율. 엔진이 feesPaid를 계산하는 방식과 같습니다.
    직전 평가금액은 결과에 남은 원 단위 값을 쓰므로, 합계는 반올림하면 feesPaid와 같습니다.
    """
    held = np.array(result["held"])
    net = np.array(result["net"], dtype=float)
    start = float(result["gross"][0])                    # 첫날은 수익률이 0이라 gross[0] = 초기 투자금
    before = np.r_[start, net[:-1]]                      # 그날 아침(전날 종가 기준) 평가금액
    switch = np.abs(np.diff(np.r_[0, held])) > 0         # 포지션이 바뀐 날 = 매매한 날
    rows = pd.DataFrame({
        "date": np.array(result["dates"])[switch],
        "side": np.where(held[switch] == 1, "매수", "매도"),   # 0→1이면 매수, 1→0이면 매도
        "equityBefore": before[switch],
        "costRate": result["cost"],
    })
    rows["costAmount"] = rows["equityBefore"] * rows["costRate"]
    return rows


def sensitivity(close: pd.Series, rule: str, params: dict, costs=COSTS, start: float = DEFAULT_START) -> list[dict]:
    """같은 전략을 비용만 바꿔 여러 번 돌립니다. 신호는 비용과 상관없으므로 매매 횟수는 모든 줄에서 같습니다."""
    rows = []
    for c in costs:
        r = engine.run(close, rule, params, cost=c, start=start)
        after = r["table"]["after"]
        rows.append({"cost": c, "end": after["end"], "totalReturn": after["return"], "cagr": after["cagr"],
                     "mdd": after["mdd"], "trades": r["switches"],
                     "feesPaid": r["feesPaid"], "costImpact": r["costImpact"], "costImpactPct": r["costImpactPct"]})
    return rows


def break_even(close: pd.Series, rule: str, params: dict, start: float = DEFAULT_START) -> dict | None:
    """최종 평가금액이 초기 투자금과 같아지는 거래 비용(손익분기 비용)을 두 방법으로 구합니다.

    approx  닫힌 식 1 − (start ÷ 비용 0 최종)^(1 ÷ 매매 횟수).
            매매할 때마다 평가금액에 (1 − c)를 곱한다고 가정한 값입니다.
    exact   engine.run의 cost를 이분법으로 바꿔 가며, 최종 평가금액이 start가 되는 cost를 찾은 값입니다.

    두 값이 조금 다른 이유: 엔진은 날마다 (1 + 보유 × 수익률 − 매매 × cost)를 곱합니다.
    매도일은 보유가 0이라 정확히 (1 − c)지만, 매수일은 (1 + 수익률 − c)로 비용을 '더해서' 뺍니다.
    이것은 (1 + 수익률)(1 − c)와 c × 수익률만큼 다르므로, 매수일 수익률의 부호에 따라 approx가 조금 크거나 작아집니다.

    둘 다 지난 데이터에서 계산한 값이며 앞으로의 비용 한계를 예측하지 않습니다.
    비용 0에서도 최종 평가금액이 start 이하이면(손익분기 비용이 없으면) None을 돌려줍니다.
    """
    zero = engine.run(close, rule, params, cost=0.0, start=start)
    gross_final, trades = float(zero["net"][-1]), zero["switches"]
    if gross_final <= start or trades == 0:
        return None
    approx = 1 - (start / gross_final) ** (1 / trades)

    def final(c: float) -> float:
        return float(engine.run(close, rule, params, cost=c, start=start)["net"][-1])

    lo, hi = 0.0, COST_SEARCH_MAX   # lo에서는 최종 > start, hi에서는 최종 < start (비용이 클수록 최종이 줄어듭니다)
    if final(hi) >= start:
        return None
    while hi - lo > COST_TOLERANCE:
        mid = (lo + hi) / 2
        if final(mid) > start:
            lo = mid
        else:
            hi = mid
    return {"approx": approx, "exact": (lo + hi) / 2, "grossFinal": gross_final, "trades": trades}


def frequency_table(close: pd.Series, periods=PERIODS, costs=(0.0, 0.002), start: float = DEFAULT_START) -> list[dict]:
    """이동평균 기간 × 비용 표. 비용마다 최종 평가금액 순위(1 = 가장 큼)를 붙여,
    비용 가정에 따라 순서가 바뀔 수 있는지 봅니다. 순위는 이 기간의 숫자 순서일 뿐 평가가 아닙니다."""
    rows = []
    for c in costs:
        part = [{"n": n, "cost": c, **_short(engine.run(close, "sma", {"n": n}, cost=c, start=start))} for n in periods]
        order = sorted(part, key=lambda x: -x["end"])
        for x in part:
            x["rank"] = order.index(x) + 1
        rows += part
    return rows


def _short(r: dict) -> dict:
    return {"end": r["table"]["after"]["end"], "trades": r["switches"], "costImpactPct": r["costImpactPct"]}


def report(close: pd.Series, rule: str, params: dict, start: float = DEFAULT_START) -> str:
    """CLI 출력 한 장: 비용별 결과, 손익분기 비용, 기간별 표, 체결 가정 한 줄."""
    L = ["## 비용별 결과 (같은 신호, 비용 가정만 바꿈)", "",
         "| 비용 | 최종 평가금액 | 총수익률 | CAGR | MDD | 매매 | 실제 누적 거래 비용 | 거래 비용 영향 | 영향률 |",
         "|---|" + "---|" * 8]
    for x in sensitivity(close, rule, params, start=start):
        L.append(f"| {x['cost']:.2%} | {x['end']:,} | {x['totalReturn']:.2%} | {x['cagr']:.2%} | {x['mdd']:.2%} "
                 f"| {x['trades']} | {x['feesPaid']:,.0f} | {x['costImpact']:,.0f} | {x['costImpactPct']:.2%} |")
    L += ["", "## 손익분기 비용 (최종 평가금액 = 초기 투자금이 되는 비용, 지난 데이터 기준)", "",
          "| 설정 | 매매 | 비용 0 최종 | approx | exact |", "|---|---|---|---|---|"]
    cases = [(rule, params)] + [("sma", {"n": n}) for n in PERIODS if not (rule == "sma" and params == {"n": n})]
    for rl, p in cases:
        b = break_even(close, rl, p, start)
        name = f"{rl} " + "/".join(str(v) for v in p.values())
        L.append(f"| {name} | 없음 | - | - | - |" if b is None else
                 f"| {name} | {b['trades']} | {b['grossFinal']:,.0f} | {b['approx']:.4%} | {b['exact']:.4%} |")
    L += ["", "## 이동평균 기간 × 비용 (기간 순서 그대로, 순위 = 그 비용에서 최종 평가금액 순서)", "",
          "| 기간 | 비용 | 최종 평가금액 | 매매 | 영향률 | 순위 |", "|---|---|---|---|---|---|"]
    for x in frequency_table(close, start=start):
        L.append(f"| {x['n']} | {x['cost']:.2%} | {x['end']:,} | {x['trades']} | {x['costImpactPct']:.2%} | {x['rank']} |")
    L += ["", f"- {FILL_NOTE}", "- 과거 기간의 백테스트이며 실제 성과가 아닙니다."]
    return "\n".join(L)


def main(argv=None):
    p = argparse.ArgumentParser(description="거래 비용 가정에 따라 백테스트 결과가 어떻게 바뀌는지 출력합니다.")
    p.add_argument("--rule", choices=list(engine.RULES), default="sma")
    p.add_argument("--n", type=int); p.add_argument("--fast", type=int); p.add_argument("--slow", type=int)
    p.add_argument("--ticker", default="SPY")
    p.add_argument("--data-csv", help="받아 둔 주가 CSV(기본: data/prices/<ticker>.csv, 새로 받지 않음)")
    p.add_argument("--start", default="2015-01-01"); p.add_argument("--end", default="2026-12-02")
    p.add_argument("--capital", type=float, default=DEFAULT_START)
    a = p.parse_args(argv)
    f = Path(a.data_csv) if a.data_csv else data.CACHE / f"{data.valid_ticker(a.ticker)}.csv"
    close = data.window(data.clean(pd.read_csv(f, index_col="date", parse_dates=["date"])), a.start, a.end)["close"]
    given = {"n": a.n, "fast": a.fast, "slow": a.slow}
    params = {k: given[k] if given[k] is not None else v for k, v in engine.RULES[a.rule]["params"].items()}
    print(f"{f.name} · {close.index[0].date()} ~ {close.index[-1].date()} · {len(close):,}거래일 · "
          f"초기 투자금 {a.capital:,.0f}원 · 비용은 매수·매도 각각\n")
    print(report(close, a.rule, params, a.capital))


if __name__ == "__main__":
    main()
