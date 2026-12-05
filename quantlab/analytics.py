"""성과 분석 — engine.run 결과 하나를 받아 결과표 숫자를 한곳에서 다시 계산합니다 (KIT 04).

    python -m quantlab.analytics --rule sma --n 50
    python -m quantlab.analytics --data-csv data/prices/SPY.csv          # 규칙을 빼면 세 전략 모두

계산 기준(엔진의 metrics와 같습니다)
  CAGR      (최종 ÷ 초기)^(252 ÷ (거래일 수 − 1)) − 1
  연 변동성  일간 수익률의 표본 표준편차(ddof=1) × √252. 현금인 날(수익률 0)도 빼지 않고 셉니다.
  MDD       평가금액이 그때까지의 고점에서 가장 많이 내려간 비율(0 이하)
  거래 비용  feesPaid = 실제로 빠진 비용의 합, costImpact = 비용 차감 전 − 차감 후 최종 평가금액
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from . import data, engine

DAYS = engine.DAYS_PER_YEAR
DEFAULT_START = 10_000_000


def curve(equity: pd.Series, start: float) -> dict:
    """평가금액 곡선 하나에서 수익·위험 숫자를 계산합니다."""
    end = float(equity.iloc[-1])
    years = max(len(equity) - 1, 1) / DAYS
    daily = equity.pct_change().dropna()          # 현금인 날은 0으로 들어갑니다
    std = float(daily.std(ddof=1)) if len(daily) > 1 else 0.0
    dd = equity / equity.cummax() - 1             # 그날까지의 고점 대비 낙폭
    trough = dd.idxmin()
    peak = equity[:trough].idxmax()               # 저점 이전 구간의 최고점 = 낙폭이 시작된 고점
    mdd = float(dd.min())
    cagr = (end / start) ** (1 / years) - 1 if end > 0 else -1.0
    return {
        "end": round(end),
        "totalReturn": round(end / start - 1, 5),
        "cagr": round(cagr, 5),
        "vol": round(std * np.sqrt(DAYS), 5),
        "drawdown": dd.round(5).tolist(),
        "mdd": round(mdd, 5),
        "peakDate": str(peak)[:10], "peakValue": round(float(equity[peak])),
        "troughDate": str(trough)[:10], "troughValue": round(float(equity[trough])),
        # 저점에서 고점을 되찾는 데 필요한 상승률. 22% 내려가면 22%보다 더 올라야 합니다
        "recovery": round(1 / (1 + mdd) - 1, 5) if mdd > -1 else float("inf"),
        # 교육용 지표: 무위험 수익률 0으로 둔 샤프 비율, CAGR ÷ |MDD|인 칼마 비율
        "sharpe": round(float(daily.mean()) / std * np.sqrt(DAYS), 3) if std > 0 else 0.0,
        "calmar": round(cagr / abs(mdd), 3) if mdd < 0 else 0.0,
        "days": len(equity),
    }


def analyze(result: dict, start: float) -> dict:
    """engine.run 결과(거래 비용 차감 후 net)를 분석합니다."""
    equity = pd.Series(result["net"], index=pd.to_datetime(result["dates"]), dtype=float)
    return {**curve(equity, start),
            "beforeCost": round(result["gross"][-1]),
            "buys": result["buys"], "sells": result["sells"], "trades": result["switches"],
            "heldDays": int(sum(result["held"])),
            "feesPaid": result["feesPaid"], "costImpact": result["costImpact"], "costImpactPct": result["costImpactPct"]}


def compare(close: pd.Series, rules: list, cost: float = 0.001, start: float = DEFAULT_START) -> list[dict]:
    """전략 여러 개와 단순 보유를 같은 기간·초기 투자금으로 분석해 표의 줄 목록으로 돌려줍니다.
    rules 예: [("sma", {"n": 50}), ("cross", {"fast": 20, "slow": 100})]"""
    rows = []
    for rule, params in rules:
        r = engine.run(close, rule, params, cost=cost, start=start)
        rows.append({"name": engine.RULES[rule]["label"], "rule": rule, "params": params, "cost": cost,
                     **analyze(r, start)})
    # 단순 보유: engine.run의 buyHold와 같은 곡선(첫날 종가에 사서 끝까지). 거래 비용은 빼지 않습니다.
    bh = close.astype(float) / float(close.iloc[0]) * start
    rows.append({"name": "단순 보유 (거래 비용 미반영)", "rule": "buyhold", "params": {}, "cost": 0.0,
                 **curve(bh, start), "beforeCost": round(float(bh.iloc[-1])),
                 "buys": 1, "sells": 0, "trades": 1, "heldDays": len(bh),
                 "feesPaid": 0.0, "costImpact": 0.0, "costImpactPct": 0.0})
    return rows


def won(x: float) -> str:
    return f"{x:,.0f}"


def report_md(rows: list[dict]) -> str:
    """비교 표 한 장(한국어 마크다운). 숫자와 가정만 적습니다."""
    L = ["| 전략 | 최종 평가금액 | 비용 차감 전 | 총수익률 | CAGR | 연 변동성 | MDD | 고점 → 저점 | 회복 필요 상승률 "
         "| 매매 | 실제 누적 거래 비용 | 거래 비용 영향 | 영향률 | Calmar | Sharpe(rf=0, 교육용) |",
         "|---|" + "---|" * 14]
    for x in rows:
        p = "/".join(str(v) for v in x["params"].values())
        L.append(f"| {x['name']}{' ' + p if p else ''} | {won(x['end'])} | {won(x['beforeCost'])} | {x['totalReturn']:.2%} "
                 f"| {x['cagr']:.2%} | {x['vol']:.2%} | {x['mdd']:.2%} "
                 f"| {x['peakDate']} {won(x['peakValue'])} → {x['troughDate']} {won(x['troughValue'])} "
                 f"| {x['recovery']:.2%} | {x['trades']} | {won(x['feesPaid'])} | {won(x['costImpact'])} "
                 f"| {x['costImpactPct']:.2%} | {x['calmar']:.2f} | {x['sharpe']:.2f} |")
    L += ["",
          "- 실제 누적 거래 비용: 매매한 날마다 그 직전 평가금액 × 거래 비용을 더한 값(계좌에서 실제로 빠진 돈).",
          "- 거래 비용 영향: 비용 차감 전 − 차감 후 최종 평가금액. 낸 비용이 그 뒤에 불어났을 몫까지 들어갑니다.",
          "- 연 변동성은 현금인 날(수익률 0)도 포함한 일간 수익률의 표본 표준편차 × √252입니다.",
          "- 단순 보유는 거래 비용을 빼지 않았으므로 전략과 비용 조건이 같지 않습니다.",
          "- 과거 기간의 백테스트이며 실제 성과가 아닙니다."]
    return "\n".join(L)


def main(argv=None):
    p = argparse.ArgumentParser(description="전략 성과를 분석해 비교 표를 출력합니다.")
    p.add_argument("--rule", choices=list(engine.RULES), help="빼면 세 전략 모두(기본 설정)")
    p.add_argument("--n", type=int); p.add_argument("--fast", type=int); p.add_argument("--slow", type=int)
    p.add_argument("--ticker", default="SPY")
    p.add_argument("--data-csv", help="받아 둔 주가 CSV(기본: data/prices/<ticker>.csv, 새로 받지 않음)")
    p.add_argument("--start", default="2015-01-01"); p.add_argument("--end", default="2026-12-02")
    p.add_argument("--cost", type=float, default=0.001); p.add_argument("--capital", type=float, default=DEFAULT_START)
    a = p.parse_args(argv)
    f = Path(a.data_csv) if a.data_csv else data.CACHE / f"{data.valid_ticker(a.ticker)}.csv"
    close = data.window(data.clean(pd.read_csv(f, index_col="date", parse_dates=["date"])), a.start, a.end)["close"]
    if a.rule:
        given = {"n": a.n, "fast": a.fast, "slow": a.slow}
        params = {k: given[k] if given[k] is not None else v for k, v in engine.RULES[a.rule]["params"].items()}
        rules = [(a.rule, params)]
    else:
        rules = [(k, v["params"]) for k, v in engine.RULES.items()]
    print(f"{f.name} · {close.index[0].date()} ~ {close.index[-1].date()} · {len(close):,}거래일 · "
          f"초기 투자금 {a.capital:,.0f}원 · 거래 비용 {a.cost:.2%} (매수·매도 각각)\n")
    print(report_md(compare(close, rules, a.cost, a.capital)))


if __name__ == "__main__":
    main()
