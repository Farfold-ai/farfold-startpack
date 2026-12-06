# 2단계 · 전략을 코드로, 백테스트 결과 읽기 (KIT 03–04)

**목표** "종가가 50일 이동평균선 위면 보유" 같은 전략을 매매 신호(보유 1, 현금 0)로 바꾸고, 초기 투자금 1,000만 원으로 백테스트 결과표를 만듭니다.

**시간** 30분 · **만들 파일** `mylab/engine.py` · **테스트** `tests/test_02_strategy.py`

## 핵심 규칙 하나

**당일 종가로 신호를 내고, 다음 거래일부터 보유합니다.** 종가를 보고 같은 날 종가에 산 것처럼 계산하면 미래를 본 셈이 됩니다(룩어헤드). 코드로는 신호를 하루 미루는 `shift(1)` 한 줄입니다.

## 만들 것

| 이름 | 하는 일 |
|---|---|
| `RULES` | 전략 3개와 기본값: `sma`(종가 > n일 이동평균선, `{"n": 50}`), `cross`(단기 이동평균선 > 장기 이동평균선 · 골든크로스, `{"fast": 20, "slow": 100}`), `momentum`(종가 > n일 전 종가, `{"n": 120}`). 각각 `label`(한국어 이름)과 `params` |
| `decide(close, rule, params) -> Series` | 날마다 0 또는 1. 이동평균선을 계산할 데이터가 모자란 앞부분은 0 |
| `run(close, rule, params, cost=0.001, start=10_000_000, exposure=None, first_held=0) -> dict` | 신호를 하루 미뤄 `held`를 만들고, 수수료 차감 전 평가금액 `gross`와 차감 후 `net`을 계산합니다. `exposure`가 주어지면 `decide` 대신 그 신호를 씁니다(6단계에서 사용). 반환 키는 아래 |
| `metrics(equity, start) -> dict` | `end`(최종 평가금액), `return`(총수익률), `cagr`(연평균, 1년 = 252거래일), `vol`(연 변동성), `mdd`(최대 낙폭), `days` |
| `summary(r) -> dict` | `run` 결과에서 긴 배열(`dates close held gross net drawdown`)을 뺀 것 |

`run`의 반환 키: `dates`, `close`, `held`, `gross`, `net`, `drawdown`, `table`(`before`·`after` = 수수료 차감 전·후 `metrics`), `buys`, `sells`, `switches`(매수+매도 횟수), `feesPaid`(실제 누적 거래 비용), `costImpact`(거래 비용 영향 = 차감 전 − 차감 후 최종 평가금액), `costImpactPct`(거래 비용 영향률 = 1 − 차감 후 ÷ 차감 전), `costPaid`(예전 이름, `costImpact`와 같은 값), `buyHold`(첫날 사서 끝까지 보유한 `metrics`, 거래 비용 미반영).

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

## KIT 04 실습 안내 (Claude Code가 따라 하는 세부 지침)

학습자는 웹 레슨의 자연어 지시문만 붙여 넣습니다. 아래는 그 지시문이 가리키는 정확한 절차입니다.
공통: `mylab/engine.py`와 `mylab/data.py`는 고치지 않습니다(KIT 03에서 만든 파일을 그대로 씁니다). 숫자와 가정만 적고, 어느 쪽이 낫다는 평가나 매수 · 매도 권유 문구는 쓰지 않습니다.
명령은 가상환경 python으로 실행합니다. macOS · Linux는 `.venv/bin/python`, Windows는 `.venv\Scripts\python`입니다. 한글이 깨지면 `-X utf8`을 붙입니다.
`data.load`는 받은 지 12시간이 지나면 주가를 새로 받습니다(인터넷 필요). 기간 끝을 2026-12-02로 고정해 숫자는 거의 같습니다.

### KIT 04 준비 확인 (STEP 1)
- macOS · Linux: `.venv/bin/python -m pytest tests/test_01_data.py tests/test_02_strategy.py -q`
- Windows: `.venv\Scripts\python -m pytest tests\test_01_data.py tests\test_02_strategy.py -q`

마지막 줄이 `9 passed`(1단계 4개 + 2단계 5개)이면 준비 완료입니다. `mylab` 파일이 없다는 메시지가 나오면 그 단계(1단계 = KIT 02, 2단계 = KIT 03)부터 다시 하라고 알려 줍니다.

### 실험 E · 결과표 출력 (STEP 2)
```
.venv/bin/python -X utf8 -c "
from mylab import data, engine
df, src = data.load('SPY')
c = data.window(data.clean(df), '2015-01-01', '2026-12-02')['close']
r = engine.run(c, 'sma', engine.RULES['sma']['params'], cost=0.001)
print(c.index[0].date(), c.index[-1].date(), len(c), '거래일')
print('차감 전', r['table']['before'])
print('차감 후', r['table']['after'])
print('단순 보유', r['buyHold'])
print('매수', r['buys'], '매도', r['sells'], '합계', r['switches'], '실제 누적 거래 비용', r['feesPaid'], '거래 비용 영향', r['costImpact'])
"
```
출력을 보여 준 뒤, 실험 조건(SPY · 2015-01-02 ~ 2026-12-02 · 10,000,000원 · sma 50일 · 매수 · 매도 각각 0.1%)을 먼저 적고 `table['before']` · `table['after']` · `buyHold`를 한 표로, `buys · sells · switches · feesPaid · costImpact`를 함께 정리합니다. 단순 보유는 거래 비용을 빼지 않은 값이라 전략과 비용 조건이 같지 않다고 표 아래에 적습니다. 키 이름은 우리말로 옮깁니다(`end` 최종 평가금액 · `return` 총수익률 · `cagr` 연복리 수익률 · `vol` 연 변동성 · `mdd` 최대 낙폭 · `days` 거래일 수).
숫자가 다를 때: 첫 날짜 · 거래일 수가 다르면 `data.window`에 '2015-01-01'과 '2026-12-02'를 넣었는지 봅니다. 최종 평가금액이 2억 원대면 `engine.run`의 `held = decided.shift(1)...` 줄이 빠졌는지 봅니다(`test_signal_today_is_held_from_tomorrow`가 같은 실수를 잡습니다). 매매 횟수가 214가 아니면 params가 `{'n': 50}`인지, 기간을 맞게 넣었는지 봅니다.

### 실험 F · 총수익률과 CAGR 검산 (STEP 3)
```
.venv/bin/python -c "s, e, y = 10_000_000, 16_547_634, 2996 / 252; print(round(e / s - 1, 4), round((e / s) ** (1 / y) - 1, 4), round((e / s - 1) / y, 4), round(y, 2))"
```
기대 출력 `0.6548 0.0433 0.0551 11.89`(총수익률, CAGR, 연수로 나눈 값, 연수). CAGR = (최종 ÷ 초기)^(1 ÷ ((거래일 수 − 1) ÷ 252)) − 1을 식으로 함께 보여 줍니다.

### 실험 G · 연 변동성과 MDD 검산 (STEP 4)
```
.venv/bin/python -X utf8 -c "
from mylab import data, engine
df, src = data.load('SPY')
c = data.window(data.clean(df), '2015-01-01', '2026-12-02')['close']
import pandas as pd
r = engine.run(c, 'sma', {'n': 50}, cost=0.001)
net = pd.Series(r['net'], index=r['dates'])
dd = pd.Series(r['drawdown'], index=r['dates'])
low = dd.idxmin(); high = net[:low].idxmax()
print('고점', high, net[high], '저점', low, net[low], 'MDD', dd[low])
print('일간 표준편차', round(net.pct_change().std(), 6), '보유한 날', sum(r['held']), '/', len(c))
"
.venv/bin/python -c "import statistics as st; print(round(st.stdev([1, -1, 2, -2, 0]), 2), round(0.006587 * 252 ** 0.5, 4), round(11_286_964 / 14_540_042 - 1, 4), round(14_540_042 / 11_286_964 - 1, 4))"
```
기대 출력: 첫 명령 `고점 2021-09-02 14540042.0 저점 2023-03-10 11286964.0 MDD -0.22373` / `일간 표준편차 0.006587 보유한 날 2129 / 2997`, 둘째 명령 `1.58 0.1046 -0.2237 0.2882`(닷새 예의 표본 표준편차 %, 0.6587% × √252, MDD, 저점에서 고점을 되찾는 데 필요한 상승률).

### 실험 H · 거래 비용 영향 검산 (STEP 5)
```
.venv/bin/python -c "g, n = 20_496_478, 16_547_634; print(g - n, round(n / g, 4), round(g * 0.999 ** 214), round(g * (1 - 0.214)))"
```
기대 출력 `3948844 0.8073 16546027 16110232`(거래 비용 영향, 차감 후 ÷ 차감 전, 0.999^214를 곱한 값, 21.4%를 한 번에 뺀 어림). 16,546,027원과 결과표의 1,607원 차이는 `run`이 매수 · 매도한 날 `1 + held × ret − switch × cost` 덧셈식을 쓰기 때문이라고 설명합니다. 횟수에 107(매수만)을 넣으면 수수료가 약 200만 원으로 나오니 214(매수 + 매도)를 씁니다.
3,948,844원은 거래 비용 영향(`costImpact`)이고, 실제로 계좌에서 빠진 비용의 합(`feesPaid`)은 2,532,291원입니다. 차이는 낸 비용이 그 뒤에 불어났을 몫입니다(아래 KIT 04 성과 분석 모듈 참고).

### 실험 I · 세 전략과 단순 보유 비교 (STEP 6)
```
.venv/bin/python -X utf8 -c "
from mylab import data, engine
df, src = data.load('SPY')
c = data.window(data.clean(df), '2015-01-01', '2026-12-02')['close']
for rule, spec in engine.RULES.items():
    s = engine.summary(engine.run(c, rule, spec['params'], cost=0.001))
    a = s['table']['after']
    print(rule, spec['params'], a['end'], a['cagr'], a['mdd'], s['switches'])
print('단순 보유', s['buyHold']['end'], s['buyHold']['cagr'], s['buyHold']['mdd'])
"
```
출력한 전략 세 개와 단순 보유를 최종 평가금액 · CAGR · MDD · 매매 횟수 표로 정리합니다(전략 이름은 sma = 이동평균 돌파, cross = 골든크로스, momentum = 모멘텀). 숫자만 적고 어느 쪽이 낫다는 평가 문구는 쓰지 않습니다. 돌려 본 전략과 설정, 기간, 수수료를 `notes/trials.md`에 한 줄씩 적습니다. 결과를 보고 기간이나 설정을 바꾸지 않습니다.

## KIT 04 성과 분석 모듈 (2026-12-05)

결과표 숫자를 한곳에서 다시 계산하는 `mylab/analytics.py`를 만듭니다. `mylab/engine.py`는 고치지 않고 `run` 결과만 받아 씁니다. 정답 코드는 `quantlab/analytics.py`, 테스트는 `tests/test_02b_analytics.py`입니다.

### Claude Code에 붙여 넣기

```
steps/02-strategy.md의 "KIT 04 성과 분석 모듈"을 읽고 mylab/analytics.py를 만들어 줘.
mylab/engine.py는 고치지 말고, run 결과에 feesPaid · costImpact · costImpactPct가 없으면 먼저 알려 줘.
다 만들면 tests/test_02b_analytics.py를 돌리고, SPY 2015-01-01~2026-12-02 · 초기 투자금 1,000만 원 · 거래 비용 0.1%로
세 전략과 단순 보유의 비교 표를 출력해 줘. 숫자와 가정만 적고 어느 쪽이 낫다는 말은 쓰지 마.
```

### 만들 것

| 이름 | 하는 일 |
|---|---|
| `curve(equity, start) -> dict` | 평가금액 곡선 하나로 `end` · `totalReturn` · `cagr` · `vol` · `drawdown`(날짜별 낙폭) · `mdd` · `peakDate` · `peakValue` · `troughDate` · `troughValue` · `recovery` · `sharpe` · `calmar` · `days` |
| `analyze(result, start) -> dict` | `run` 결과의 `net`으로 `curve`를 계산하고 `beforeCost`(차감 전 최종) · `buys` · `sells` · `trades` · `heldDays` · `feesPaid` · `costImpact` · `costImpactPct`를 붙입니다 |
| `compare(close, rules, cost, start) -> list` | `rules = [("sma", {"n": 50}), ...]`마다 `run` + `analyze`, 마지막 줄에 단순 보유(거래 비용 미반영, `feesPaid` 0) |
| `report_md(rows) -> str` | 한국어 비교 표(마크다운) 한 장 |
| 명령줄 | `python -m mylab.analytics --rule sma --n 50 [--data-csv 경로]`, `--rule`을 빼면 세 전략 모두 |

계산 기준(엔진의 `metrics`와 같습니다):
- CAGR = (최종 ÷ 초기)^(252 ÷ (거래일 수 − 1)) − 1
- 연 변동성 = 일간 수익률의 표본 표준편차(`ddof=1`) × √252. 현금인 날(수익률 0)도 빼지 않고 셉니다.
- MDD 고점은 저점 이전 구간의 최고점입니다. 고점 날짜가 저점 날짜보다 앞섭니다.
- 회복 필요 상승률 = 1 ÷ (1 + MDD) − 1. MDD −50%면 +100%가 필요합니다.
- `sharpe`는 무위험 수익률을 0으로 둔 교육용 값(일간 평균 ÷ 일간 표준편차 × √252), `calmar` = CAGR ÷ |MDD|.

### 거래 비용 두 가지

| 이름 | 키 | 계산 | sma 50 |
|---|---|---|---|
| 실제 누적 거래 비용 | `feesPaid` | 매매한 날마다 (그 직전 평가금액 × 거래 비용)을 더한 값. 계좌에서 실제로 빠진 돈 | 2,532,291원 |
| 거래 비용 영향 | `costImpact` | 비용 차감 전 최종 평가금액 − 차감 후 최종 평가금액 | 3,948,844원 |
| 거래 비용 영향률 | `costImpactPct` | 1 − 차감 후 ÷ 차감 전 | 19.27% |

예: 1만 원을 냈고 그 돈이 이후 두 배가 됐다면 낸 비용은 1만 원, 최종 평가금액에 준 영향은 2만 원입니다. 그래서 평가금액이 불어난 기간에는 `costImpact`가 `feesPaid`보다 큽니다. `costPaid`는 `costImpact`의 예전 이름이라 같은 값이 나옵니다.

### 기대 출력 (2026-12-03 받은 SPY 파일, 2015-01-02 ~ 2026-12-02, 2,997거래일)

| 전략 | 최종 평가금액 | 차감 전 | CAGR | 연 변동성 | MDD | 회복 필요 | 매매 | 실제 누적 거래 비용 | 거래 비용 영향 | 영향률 |
|---|---|---|---|---|---|---|---|---|---|---|
| 이동평균 돌파 50 | 16,547,634 | 20,496,478 | 4.33% | 10.46% | −22.37% | 28.82% | 214 | 2,532,291 | 3,948,844 | 19.27% |
| 골든크로스 20/100 | 23,105,407 | 23,808,284 | 7.30% | 12.20% | −22.07% | 28.32% | 30 | 401,533 | 702,877 | 2.95% |
| 모멘텀 120 | 19,701,737 | 21,797,089 | 5.87% | 11.65% | −26.62% | 36.27% | 101 | 1,305,493 | 2,095,352 | 9.61% |
| 단순 보유 (거래 비용 미반영) | 43,650,445 | 43,650,445 | 13.20% | 17.62% | −33.72% | 50.87% | 1 | 0 | 0 | 0.00% |

- 이동평균 돌파 50의 MDD는 2021-09-02 고점 14,540,042원 → 2023-03-10 저점 11,286,964원입니다.
- 단순 보유는 거래 비용을 빼지 않았으므로 전략과 비용 조건이 같지 않습니다. 표 아래에 그렇게 적습니다.
- `tests/test_02b_analytics.py` → `6 passed`
