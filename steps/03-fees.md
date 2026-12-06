# 3단계 · 거래 비용 (KIT 05)

**목표** 매수·매도할 때마다 수수료를 빼고, 수수료를 0%–0.5% 다섯 가지로 바꿔 최종 평가금액이 얼마나 줄어드는지 봅니다.
매매가 잦은 전략일수록 수수료가 결과를 크게 바꿉니다.

**시간** 20분 · **고칠 파일** `mylab/engine.py` · **만들 파일** `mylab/research.py` · **테스트** `tests/test_03_fees.py`

## 만들 것

| 이름 | 하는 일 |
|---|---|
| `engine.run(..., cost=...)` | 포지션이 바뀐 날(매수일·매도일)에만 그날 수익률에서 `cost`를 뺍니다. `cost`는 매수·매도 각각에 붙는 비율(0.001 = 0.1%). 슬리피지까지 포함한 값으로 생각합니다 |
| `research.COSTS` | `[0.0, 0.0005, 0.001, 0.002, 0.005]` |
| `research.cost_grid(close, rule, params) -> list[dict]` | 수수료마다 `{"cost": c, **engine.summary(engine.run(...))}` |

## Claude Code에 붙여 넣기

```
steps/03-fees.md를 읽고 수수료를 engine.run에 반영하고 mylab/research.py에 cost_grid를 만들어 줘.
수수료가 매매한 날에만 빠지는지 설명해 주고, tests/test_03_fees.py를 돌려 줘.
그리고 SPY sma 50일로 cost_grid 결과를 수수료별 최종 평가금액 표로 보여 줘.
```

## 확인

- `tests/test_03_fees.py` → `2 passed`
- 수수료가 커질수록 최종 평가금액이 줄고, 매매 횟수는 그대로입니다.

## 생각해 볼 것

- sma 10일과 sma 200일은 매매 횟수가 얼마나 다를까요? 수수료 0.2%에서는 어느 쪽이 더 많이 깎일까요?

## KIT 05 실습 안내 (Claude Code가 따라 하는 세부 지침)

학습자는 웹 레슨의 자연어 지시문만 붙여 넣습니다. 아래는 그 지시문이 가리키는 절차입니다.
공통: 이미 만든 `mylab/` 파일은 새로 만들지 말고 이어서 고칩니다. 실험은 `practice/` 아래에서만 하고 `tests/`와 `quantlab/`은 고치지 않습니다.
명령은 가상환경 python으로 실행합니다(macOS·Linux `.venv/bin/python`, Windows `.venv\Scripts\python`). 여러 줄 명령은 맨 앞 python 경로만 바꿉니다.
'연구 노트'는 `notes/trials.md`입니다. 표는 설정 순서 그대로 두고 정렬하거나 '최고'·'추천' 같은 평가 문구를 붙이지 않습니다. 결과를 학습자에게 보여 줄 때는 코드 이름 대신 하는 일을 쉬운 말로 설명합니다.

### 준비 확인 (STEP 1)
```
# macOS · Linux
.venv/bin/python -m pytest tests/test_01_data.py tests/test_02_strategy.py -q
# Windows
.venv\Scripts\python -m pytest tests\test_01_data.py tests\test_02_strategy.py -q
```
마지막 줄 `9 passed`면 준비 완료입니다. 실패하면 실패한 단계의 steps 문서로 돌아가 그 단계부터 다시 하도록 안내합니다.

### 3단계 만들기 (STEP 3)
1. `mylab/data.py`와 `mylab/engine.py`는 새로 만들지 말고 지금 파일에 이어서 고칩니다. `engine.run`에 수수료가 이미 들어 있으면(KIT 03) 그 줄은 그대로 두고 확인만 합니다.
2. 이 문서의 "만들 것" 표대로 수수료를 `engine.run`에 반영하고 `mylab/research.py`에 `COSTS`와 `cost_grid`를 만듭니다.
3. 수수료가 매매한 날(`switch`가 1인 날)에만 빠지는지 설명합니다. `net`은 날마다 (1 + held × 수익률 − switch × cost)를 곱하고, `gross`와 `net`의 차이가 `costImpact`(거래 비용 영향)이고, 매매한 날마다 그 직전 평가금액 × cost를 더한 값이 `feesPaid`(실제 누적 거래 비용)입니다. `costPaid`는 `costImpact`의 예전 이름입니다.
4. `tests/test_03_fees.py`를 돌립니다 → `2 passed`(cost_grid까지 만든 뒤).
   ```
   # macOS · Linux
   .venv/bin/python -m pytest tests/test_03_fees.py -q
   # Windows
   .venv\Scripts\python -m pytest tests\test_03_fees.py -q
   ```
5. SPY sma 50일로 cost_grid 결과를 수수료별 최종 평가금액 표로 보여 줍니다.
- `test_fee_only_on_trade_days`가 실패하면: net 줄에서 `switch` 대신 `held`를 곱했는지 봅니다. held를 곱하면 보유한 날마다 cost가 빠집니다.
- 0.1% 결과가 KIT 04 표보다 조금 크면: 0.1%를 왕복으로 읽어 매수·매도에 0.05%씩 나눠 넣었는지 확인합니다. QuantLab은 매수할 때 0.1%, 매도할 때 0.1%입니다.

### 실험 A · 거래 비용 다섯 단계 (STEP 4)
기간 끝은 2026-12-02로 고정합니다.
```
# Windows는 맨 앞 .venv/bin/python을 .venv\Scripts\python으로 바꿉니다
.venv/bin/python -X utf8 -c "
from mylab import data, engine, research
df, src = data.load('SPY')
c = data.window(data.clean(df), '2015-01-01', '2026-12-02')['close']
for g in research.cost_grid(c, 'sma', {'n': 50}):
    a = g['table']['after']
    print(g['cost'], a['end'], g['feesPaid'], g['costImpact'], a['cagr'], a['mdd'], g['switches'])
"
```
- 줄마다 수수료, 최종 평가금액, 실제 누적 거래 비용, 거래 비용 영향, CAGR, MDD, 매매 횟수입니다. 이 표를 최종 평가금액·실제 누적 거래 비용·거래 비용 영향·CAGR·MDD·매매 횟수 열의 표로 보여 줍니다.
- 0.001 줄이 KIT 04 결과표의 '수수료 차감 후'와 같은지 대조합니다(2026-12-03 받은 파일이면 16,547,634원).
- 다섯 줄 모두 매매 횟수가 214로 같고, 수수료가 커질수록 최종 평가금액이 줄어야 합니다.
- cost 단위(매수·매도 각각, 슬리피지 포함)와 체결 가정(신호를 낸 날 종가)을 표 위에 한 줄로 적습니다.
- 결과를 보고 수수료 가정을 낮추거나 행을 빼지 말고, 평가 문구 없이 숫자와 가정만 적습니다.

### 기록 안내 · 체결 가정과 빠진 비용 (STEP 5)
1. 3단계 테스트 두 개를 설명합니다. `test_fee_only_on_trade_days`는 cost를 0과 0.2%로 두 번 돌린 평가금액의 비율이 매매한 날에만 바뀌는지 봅니다(cost를 매일 빼거나 held를 곱한 실수가 여기서 멈춥니다). `test_cost_grid`는 COSTS 다섯 개가 순서대로 있는지, 수수료가 커질수록 최종 평가금액이 줄어드는지, 매매 횟수가 모든 행에서 같은지 봅니다.
2. `notes/trials.md`에 적습니다: 체결 가정(장 마감 후 확정한 신호를 다음 거래일 종가 대비 종가 수익률부터 반영. cost는 수수료와 슬리피지를 묶은 고정 비율이며, 다음 날 시가 체결이나 밤사이 가격 변동은 재현하지 않음), 다루지 않는 비용 다섯 가지(한국 주식 매도 때 증권거래세, 건당 고정 수수료, 주문 지연, 부분 체결, 시장 충격).

### 실험 B · 이동평균 기간별 거래 비용 영향 (STEP 6)
기간을 한꺼번에 돌리는 `research.compare`는 4단계에서 만들므로 여기서는 `engine.run`을 반복문으로 부릅니다.
```
# Windows는 맨 앞 .venv/bin/python을 .venv\Scripts\python으로 바꿉니다
.venv/bin/python -X utf8 -c "
from mylab import data, engine
df, src = data.load('SPY')
c = data.window(data.clean(df), '2015-01-01', '2026-12-02')['close']
for cost in (0.0, 0.002):
    for n in (10, 20, 50, 100, 200):
        r = engine.run(c, 'sma', {'n': n}, cost=cost)
        print(cost, n, r['table']['after']['end'], r['switches'], r['feesPaid'], r['costImpact'])
"
```
- 줄마다 수수료, 이동평균선 기간, 최종 평가금액, 매매 횟수, 실제 누적 거래 비용, 거래 비용 영향입니다.
- 출력을 sma 기간별로 수수료 0%와 0.2%의 최종 평가금액, 매매 횟수, 실제 누적 거래 비용, 거래 비용 영향을 한 표로 정리합니다. 표는 기간 순서 그대로 두고 정렬하거나 평가 문구를 붙이지 않습니다.
- 같은 기간끼리 매매 횟수가 같아야 하고, `0.002 50` 줄이 실험 A의 0.2% 행(13,356,711원)과 같아야 합니다.
- 실행한 기간과 수수료를 `notes/trials.md`에 한 줄씩 적습니다.

## KIT 05 거래 비용 분석 모듈 (2026-12-05)

같은 신호에 비용 가정만 바꿔 결과가 얼마나 달라지는지 한곳에서 계산하는 `mylab/costs.py`를 만듭니다. `mylab/engine.py`는 `run` 결과에 `"cost": cost` 한 줄만 더합니다(비용 내역표가 비용 비율을 읽습니다). 정답 코드는 `quantlab/costs.py`, 테스트는 `tests/test_03b_costs.py`입니다.

### Claude Code에 붙여 넣기

```
steps/03-fees.md의 "KIT 05 거래 비용 분석 모듈"을 읽고 mylab/costs.py를 만들어 줘.
mylab/engine.py의 run 결과에 cost 키가 없으면 그 한 줄만 더해 줘.
다 만들면 tests/test_03b_costs.py를 돌리고, SPY 2015-01-01~2026-12-02 · 초기 투자금 1,000만 원으로
python -m mylab.costs --rule sma --n 50 결과를 보여 줘. 숫자와 가정만 적고 어느 설정이 낫다는 말은 쓰지 마.
```

### 만들 것

| 이름 | 하는 일 |
|---|---|
| `ledger(result) -> DataFrame` | 매매한 날만 한 줄씩: `date` · `side`(매수/매도) · `equityBefore`(거래 직전 평가금액) · `costRate` · `costAmount`. `costAmount` 합계를 반올림하면 `feesPaid`와 같습니다 |
| `sensitivity(close, rule, params, costs, start) -> list` | 비용마다 `end` · `totalReturn` · `cagr` · `mdd` · `trades` · `feesPaid` · `costImpact` · `costImpactPct`. 신호는 비용과 상관없으므로 `trades`는 모든 줄에서 같습니다 |
| `break_even(close, rule, params, start) -> dict` | 최종 평가금액이 초기 투자금과 같아지는 비용. `approx`(닫힌 식)와 `exact`(이분법). 비용 0에서도 원금 이하이면 `None` |
| `frequency_table(close, periods, costs) -> list` | 이동평균 10·20·50·100·200일 × 비용 0%·0.2%의 `end` · `trades` · `costImpactPct` · `rank`(그 비용에서 최종 평가금액 순서) |
| 명령줄 | `python -m mylab.costs --rule sma --n 50 [--data-csv 경로]` |

### 비용 모델

- **수수료**: 증권사에 내는 매매 수수료. 거래 금액의 일정 비율입니다.
- **스프레드**: 지금 살 수 있는 가격(매도 호가)과 팔 수 있는 가격(매수 호가)의 차이. 사자마자 팔면 이만큼 손해 봅니다.
- **슬리피지**: 주문한 순간의 가격과 실제 체결 가격의 차이. 스프레드를 건너는 비용과 그사이 가격이 움직인 몫이 들어갑니다.
- **세금**: 한국 주식 매도 때 증권거래세 등. 이 키트는 따로 넣지 않습니다.

이 키트는 매수 한 번, 매도 한 번마다 **비율 하나(cost)** 만 뺍니다. 이 비율에 수수료와 슬리피지를 묶어 넣습니다. 스프레드를 건너는 비용은 슬리피지 안에 들어 있으므로, 스프레드를 따로 더하면 같은 비용을 두 번 세게 됩니다. 고정 비율이라 다음 날 시가 체결이나 밤사이 가격 변동(갭)은 재현하지 않습니다. 이 부분은 이후 Quant Lab 주제로 다룹니다.

### 손익분기 비용

- `approx` = 1 − (초기 투자금 ÷ 비용 0 최종)^(1 ÷ 매매 횟수). 매매할 때마다 평가금액에 (1 − c)를 곱한다고 가정합니다.
- `exact` = `engine.run`의 cost를 이분법으로 바꿔 가며(간격 1e-7까지) 최종 평가금액이 초기 투자금이 되는 값.
- 엔진은 날마다 (1 + 보유 × 수익률 − 매매 × cost)를 곱합니다. 매도일은 정확히 (1 − c)지만 매수일은 (1 + 수익률 − c)라서 (1 + 수익률)(1 − c)와 c × 수익률만큼 다릅니다. 그래서 두 값이 소수점 넷째 자리 근처에서 조금 다릅니다.
- 손익분기 비용은 **지난 데이터에서 계산한 값**입니다. 앞으로 비용이 얼마까지 괜찮은지 알려 주는 예측이 아닙니다.

### 기대 출력 (2026-12-03 받은 SPY 파일, 2015-01-02 ~ 2026-12-02, 2,997거래일, sma 50)

| 비용 | 최종 평가금액 | CAGR | MDD | 매매 | 실제 누적 거래 비용 | 거래 비용 영향 | 영향률 |
|---|---|---|---|---|---|---|---|
| 0% | 20,496,478 | 6.22% | −20.26% | 214 | 0 | 0 | 0.00% |
| 0.05% | 18,417,013 | 5.27% | −21.09% | 214 | 1,345,538 | 2,079,465 | 10.14% |
| 0.1% | 16,547,634 | 4.33% | −22.37% | 214 | 2,532,291 | 3,948,844 | 19.27% |
| 0.2% | 13,356,711 | 2.46% | −25.20% | 214 | 4,497,290 | 7,139,767 | 34.83% |
| 0.5% | 7,015,041 | −2.94% | −40.12% | 214 | 8,057,963 | 13,481,437 | 65.77% |

| sma | 매매 | approx | exact |
|---|---|---|---|
| 10 | 509 | 0.1606% | 0.1606% |
| 20 | 329 | 0.2344% | 0.2345% |
| 50 | 214 | 0.3348% | 0.3350% |
| 100 | 114 | 0.8503% | 0.8500% |
| 200 | 63 | 1.7046% | 1.7055% |

기간별 표에서 10일은 비용 0%에서 50일보다 최종 평가금액이 컸고(순위 3 vs 5), 0.2%에서는 순서가 뒤집힙니다(5 vs 3). 순위는 이 기간의 숫자 순서일 뿐이고 표에 평가 문구를 붙이지 않습니다.

- `tests/test_03b_costs.py` → `6 passed`
