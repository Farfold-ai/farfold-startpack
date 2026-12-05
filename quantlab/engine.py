"""백테스트 엔진 — 전략 신호를 만들고, 그 신호대로 사고팔았다면 평가금액이 어떻게 변했을지 계산합니다.

KIT 03  전략을 매매 신호(보유 1, 현금 0)로 바꿉니다. 신호는 당일 종가로 내고 다음 거래일부터 보유합니다.
KIT 04  결과표: 최종 평가금액, 총수익률, CAGR, 연 변동성, MDD, 매매 횟수, 실제 누적 거래 비용, 거래 비용 영향.
KIT 05  수수료: 포지션이 바뀐 날(매수일·매도일)마다 빠집니다.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

DAYS_PER_YEAR = 252  # 1년을 거래일 252일로 봅니다(주말·휴장일 제외). CAGR·변동성을 연 단위로 바꿀 때 씁니다.

# 이 프로그램이 다루는 전략 3개. label은 화면에 보이는 이름, params는 기본 설정값입니다.
RULES = {
    "sma": {"label": "종가가 이평선 위면 보유 (이평선 돌파)", "params": {"n": 50}},
    "cross": {"label": "단기 이평선이 장기 이평선 위면 보유 (골든크로스)", "params": {"fast": 20, "slow": 100}},
    "momentum": {"label": "종가가 n일 전보다 높으면 보유 (모멘텀)", "params": {"n": 120}},
}


def decide(close: pd.Series, rule: str, params: dict) -> pd.Series:
    """날마다 그날 종가까지만 보고 보유(1)할지 현금(0)일지 정합니다."""
    if rule == "sma":
        # rolling(n).mean() = 오늘을 포함한 최근 n거래일 종가 평균, 즉 n일 이평선
        sig = close > close.rolling(int(params["n"])).mean()
    elif rule == "cross":
        # 단기 이평선이 장기 이평선보다 위에 있는 동안 보유 (골든크로스 이후 ~ 데드크로스 전)
        sig = close.rolling(int(params["fast"])).mean() > close.rolling(int(params["slow"])).mean()
    elif rule == "momentum":
        # shift(n) = n거래일 전 종가. 오늘 종가가 그보다 높으면 오르는 흐름으로 봅니다
        sig = close > close.shift(int(params["n"]))
    else:
        raise ValueError(f"unknown rule {rule}")
    # 비교 결과 True/False를 1/0으로 바꿉니다.
    # 이평선을 계산할 날이 모자란 앞부분은 평균이 비어 있어(NaN) 비교가 False → 0(현금)이 됩니다.
    return sig.astype(int)


def run(close: pd.Series, rule: str, params: dict, cost: float = 0.001, start: float = 10_000_000,
        exposure: pd.Series | None = None, first_held: int = 0) -> dict:
    """전략 하나를 백테스트합니다.

    cost       매수·매도 한 번마다 빠지는 비율(0.001 = 0.1%). 슬리피지까지 포함한 값으로 생각합니다.
    start      초기 투자금
    exposure   이미 만든 신호가 있으면 decide 대신 이것을 씁니다(손실 한도·아웃오브샘플 단계에서 사용).
    first_held 첫날 이전에 이미 보유 중이었는지(아웃오브샘플 검증 구간 첫날용)
    """
    close = close.astype(float)
    decided = decide(close, rule, params) if exposure is None else exposure

    # ★ 이 프로그램에서 가장 중요한 한 줄 ★
    # 신호는 당일 종가를 보고 정하므로, 실제로 보유할 수 있는 건 다음 거래일부터입니다.
    # shift(1)이 없으면 당일 종가로 만든 신호를 이미 지나간 당일 수익률에 적용하게 됩니다(미래 정보 편향, Look-ahead Bias).
    held = decided.shift(1).fillna(first_held)

    ret = close.pct_change().fillna(0)                  # 일간 수익률: 오늘 종가 / 어제 종가 - 1
    switch = held.diff().abs().fillna(held.iloc[0])     # 포지션이 바뀐 날 1(매수일·매도일), 아니면 0

    # 평가금액 = 초기 투자금 × (1 + 그날 수익률)을 날마다 곱한 값.
    # 보유한 날(held=1)만 주가 수익률을 받고, 현금인 날(held=0)은 그대로입니다.
    gross = (1 + held * ret).cumprod() * start                    # 수수료 차감 전
    net = (1 + held * ret - switch * cost).cumprod() * start      # 수수료 차감 후: 매매한 날만 cost를 뺍니다

    buys = int((held.diff() > 0).sum() + (held.iloc[0] > 0))      # 0→1로 바뀐 날 = 매수
    sells = int((held.diff() < 0).sum())                          # 1→0으로 바뀐 날 = 매도
    return {
        "dates": [d.strftime("%Y-%m-%d") for d in close.index],
        "close": close.round(4).tolist(),
        "held": held.astype(int).tolist(),
        "gross": gross.round(0).tolist(),
        "net": net.round(0).tolist(),
        "drawdown": (net / net.cummax() - 1).round(5).tolist(),  # 그날까지 고점 대비 얼마나 내려와 있는지
        "table": {"before": metrics(gross, start), "after": metrics(net, start)},
        "buys": buys, "sells": sells, "switches": buys + sells,
        "cost": cost,                                            # 이번 실행의 거래 비용 비율(KIT 05 비용 내역표가 읽습니다)
        # 실제 누적 거래 비용: 매매한 날마다 (그 직전 평가금액 × cost)를 더한 값. 실제로 계좌에서 빠진 돈입니다.
        "feesPaid": float(round((switch * cost * net.shift(1).fillna(start)).sum())),
        # 거래 비용 영향: 차감 전 - 차감 후 최종 평가금액. 낸 비용이 그 뒤에 불어났을 몫까지 들어가 feesPaid보다 큽니다.
        "costImpact": float(round(gross.iloc[-1] - net.iloc[-1])),
        "costImpactPct": round(float(1 - net.iloc[-1] / gross.iloc[-1]), 5),   # 거래 비용 영향률
        # costPaid: 예전 이름(= costImpact). 이전 레슨 코드·테스트가 이 키를 읽어서 남겨 둡니다. 새 코드는 costImpact를 씁니다.
        "costPaid": float(round(gross.iloc[-1] - net.iloc[-1])),
        # 단순 보유는 거래 비용을 빼지 않은 값입니다(첫날 매수 비용도 없음). 전략과 비용 조건이 같지 않습니다.
        "buyHold": metrics(close / close.iloc[0] * start, start),  # 단순 보유: 첫날 사서 끝까지(비교 기준)
    }


def metrics(equity: pd.Series, start: float) -> dict:
    """평가금액 곡선 하나로 결과표 숫자를 계산합니다."""
    n = len(equity)
    end = float(equity.iloc[-1])
    daily = equity.pct_change().dropna()
    years = max(n - 1, 1) / DAYS_PER_YEAR
    return {
        "end": round(end),                                            # 최종 평가금액
        "return": round(end / start - 1, 5),                          # 총수익률
        # CAGR(연평균 수익률): 매년 같은 비율로 불었다면 1년에 몇 %씩이었는지
        "cagr": round((end / start) ** (1 / years) - 1, 5) if end > 0 else -1.0,
        # 연 변동성: 일간 수익률의 표준편차 × √252. 클수록 평가금액이 크게 출렁였다는 뜻
        "vol": round(float(daily.std() * np.sqrt(DAYS_PER_YEAR)), 5) if len(daily) > 1 else 0.0,
        # MDD(최대 낙폭): 고점(cummax) 대비 가장 많이 내려갔던 비율. 항상 0 이하
        "mdd": round(float((equity / equity.cummax() - 1).min()), 5),
        "days": n,                                                    # 거래일 수
    }


def summary(r: dict) -> dict:
    """run 결과에서 날짜별 긴 목록을 빼고 숫자만 남깁니다(여러 결과를 표로 비교할 때)."""
    return {k: v for k, v in r.items() if k not in ("dates", "close", "held", "gross", "net", "drawdown")}
