# 2단계 · 전략을 코드로, 백테스트 결과 읽기 (KIT 03–04)

**목표** "종가가 50일 이평선 위면 보유" 같은 전략을 매매 신호(보유 1, 현금 0)로 바꾸고, 초기 투자금 1,000만 원으로 백테스트 결과표를 만듭니다.

**시간** 30분 · **만들 파일** `mylab/engine.py` · **테스트** `tests/test_02_strategy.py`

## 핵심 규칙 하나

**당일 종가로 신호를 내고, 다음 거래일부터 보유합니다.** 종가를 보고 같은 날 종가에 산 것처럼 계산하면 미래를 본 셈이 됩니다(룩어헤드). 코드로는 신호를 하루 미루는 `shift(1)` 한 줄입니다.

## 만들 것

| 이름 | 하는 일 |
|---|---|
| `RULES` | 전략 3개와 기본값: `sma`(종가 > n일 이평선, `{"n": 50}`), `cross`(단기 이평선 > 장기 이평선 · 골든크로스, `{"fast": 20, "slow": 100}`), `momentum`(종가 > n일 전 종가, `{"n": 120}`). 각각 `label`(한국어 이름)과 `params` |
| `decide(close, rule, params) -> Series` | 날마다 0 또는 1. 이평선을 계산할 데이터가 모자란 앞부분은 0 |
| `run(close, rule, params, cost=0.001, start=10_000_000, exposure=None, first_held=0) -> dict` | 신호를 하루 미뤄 `held`를 만들고, 수수료 차감 전 평가금액 `gross`와 차감 후 `net`을 계산합니다. `exposure`가 주어지면 `decide` 대신 그 신호를 씁니다(6단계에서 사용). 반환 키는 아래 |
| `metrics(equity, start) -> dict` | `end`(최종 평가금액), `return`(총수익률), `cagr`(연평균, 1년 = 252거래일), `vol`(연 변동성), `mdd`(최대 낙폭), `days` |
| `summary(r) -> dict` | `run` 결과에서 긴 배열(`dates close held gross net drawdown`)을 뺀 것 |

`run`의 반환 키: `dates`, `close`, `held`, `gross`, `net`, `drawdown`, `table`(`before`·`after` = 수수료 차감 전·후 `metrics`), `buys`, `sells`, `switches`(매수+매도 횟수), `costPaid`(누적 수수료), `buyHold`(첫날 사서 끝까지 보유한 `metrics`).

이번 단계에서는 수수료를 `cost=0`으로 두고 확인합니다. 수수료 계산은 3단계에서 채웁니다(지금 같이 만들어도 됩니다).

## Claude Code에 붙여 넣기

```
steps/02-strategy.md를 읽고 mylab/engine.py를 만들어 줘.
특히 "당일 종가로 신호, 다음 거래일부터 보유"가 코드 어디에서 지켜지는지 짚어 줘.
다 만들면 tests/test_02_strategy.py를 돌리고, SPY 2015년부터 sma 50일로 run(cost=0)을 돌려
수수료 차감 전 최종 평가금액·CAGR·MDD·매매 횟수를 단순 보유와 나란히 표로 보여 줘.
```

## 확인

- `tests/test_02_strategy.py` → `5 passed`
- 미래 주가를 바꿔도 과거 신호가 그대로인지 검사하는 `test_no_lookahead`가 통과합니다.

## 생각해 볼 것

- 단순 보유보다 최종 평가금액은 낮은데 MDD가 작다면, 이 전략은 무엇을 얻고 무엇을 포기한 걸까요?

## 결과가 다를 때

- 자동 테스트가 실패하면 실패한 테스트 함수의 설명(docstring)에 볼 곳이 적혀 있습니다.
- SPY 금액이 레슨의 표와 끝자리부터 다르면: 주가를 받은 날이 다르면 수정 종가가 다시 계산되고 마지막 날도 늘어납니다. `window`의 시작일이 2015-01-01인지, 기간 끝이 언제인지 결과와 함께 적어 둡니다.

## KIT 03 실험 안내 (Claude Code가 따라 하는 세부 지침)

학습자는 웹 레슨의 자연어 지시문만 붙여 넣습니다. 아래는 그 지시문이 가리키는 실험의 정확한 절차입니다.
공통: `mylab/`은 고치지 않습니다. 실험은 `practice/` 아래 사본에서만 하고, 테스트 파일은 고치지 않습니다.
사본을 검사할 때는 환경 변수 `QL_PKG`에 사본 이름을 줍니다(macOS·Linux `QL_PKG=practice.lab_noshift`,
Windows PowerShell `$env:QL_PKG="practice.lab_noshift"`, 끝나면 `Remove-Item Env:QL_PKG`).

### 준비 확인
`tests/test_01_data.py`를 돌려 4 passed인지 보고, 실패하면 1단계(KIT 02)에서 무엇을 다시 할지 알려 줍니다.

### 실험 A · 신호 적용 시점 비교 (미래 정보 편향)
1. `mylab` 폴더를 `practice/lab_noshift/`로 복사합니다.
2. `practice/lab_noshift/engine.py`의 `run`에서 `held = decided.shift(1).fillna(first_held)` 한 줄만 `held = decided.astype(float)`로 바꿉니다.
3. `QL_PKG=practice.lab_noshift`로 `tests/test_02_strategy.py`를 돌려 실패한 테스트 이름과 메시지를 보여 줍니다(`test_signal_today_is_held_from_tomorrow` 하나가 실패해야 합니다).
4. SPY 2015년부터 sma 50일 · cost=0.001로 `mylab`과 `practice/lab_noshift`의 `run`을 각각 돌려 수수료 차감 전 · 후 최종 평가금액과 매수 · 매도 횟수를 나란히 보여 줍니다.

### 실험 B · 자동 테스트가 놓치는 실수
1. `mylab` 폴더를 `practice/lab_retshift/`로 복사합니다.
2. `practice/lab_retshift/engine.py`의 `run`에서 `ret = close.pct_change().fillna(0)` 한 줄만 `ret = close.pct_change().shift(-1).fillna(0)`으로 바꿉니다.
3. `QL_PKG=practice.lab_retshift`로 `tests/test_02_strategy.py`를 돌려 결과를 보여 줍니다(다섯 테스트가 모두 통과합니다).
4. SPY 2015년부터 sma 50일 · cost=0.001로 수수료 차감 후 최종 평가금액을 `mylab`과 나란히 보여 주고, 테스트가 왜 이 실수를 못 잡는지 설명합니다.

### 실험 C · 세 전략 비교
`mylab/engine.py`는 고치지 않고, SPY 2015년부터 `RULES`의 세 전략을 기본값으로 `decide`와 `run(cost=0.001)`에 돌려 전략마다 신호가 1인 날 수와 비율, 매수 · 매도 횟수를 표 하나로 보여 줍니다. 결과를 보고 기간을 바꾸지 않습니다.

### 실험 D · 새 조건 실험
학습자가 종목 · 규칙 · 기간 · 투자금 · 거래 비용을 정해 주면, 기존 `RULES`와 코드를 바꾸지 않고 그 조건으로 `run`을 따로 실행합니다.
최종 평가금액 · 연복리 수익률(CAGR) · 최대 낙폭(MDD) · 매매 횟수를 단순 보유와 나란히 표로, 평가금액 곡선을 그래프로 보여 주고,
종가 기준 계산이라 실제 다음 거래일 시가 체결과 다를 수 있다는 점을 함께 적습니다. 새 종목은 1단계 `data.load`로 받습니다.

