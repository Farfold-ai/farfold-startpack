# 3단계 · 수수료 (KIT 05)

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
3. 수수료가 매매한 날(`switch`가 1인 날)에만 빠지는지 설명합니다. `net`은 날마다 (1 + held × 수익률 − switch × cost)를 곱하고, `gross`와 `net`의 차이가 `costPaid`(누적 수수료)입니다.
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
    print(g['cost'], a['end'], g['costPaid'], a['cagr'], a['mdd'], g['switches'])
"
```
- 줄마다 수수료, 최종 평가금액, 누적 수수료, CAGR, MDD, 매매 횟수입니다. 이 표를 최종 평가금액·누적 수수료·CAGR·MDD·매매 횟수 열의 표로 보여 줍니다.
- 0.001 줄이 KIT 04 결과표의 '수수료 차감 후'와 같은지 대조합니다(2026-12-03 받은 파일이면 16,547,634원).
- 다섯 줄 모두 매매 횟수가 214로 같고, 수수료가 커질수록 최종 평가금액이 줄어야 합니다.
- cost 단위(매수·매도 각각, 슬리피지 포함)와 체결 가정(신호를 낸 날 종가)을 표 위에 한 줄로 적습니다.
- 결과를 보고 수수료 가정을 낮추거나 행을 빼지 말고, 평가 문구 없이 숫자와 가정만 적습니다.

### 기록 안내 · 체결 가정과 빠진 비용 (STEP 5)
1. 3단계 테스트 두 개를 설명합니다. `test_fee_only_on_trade_days`는 cost를 0과 0.2%로 두 번 돌린 평가금액의 비율이 매매한 날에만 바뀌는지 봅니다(cost를 매일 빼거나 held를 곱한 실수가 여기서 멈춥니다). `test_cost_grid`는 COSTS 다섯 개가 순서대로 있는지, 수수료가 커질수록 최종 평가금액이 줄어드는지, 매매 횟수가 모든 행에서 같은지 봅니다.
2. `notes/trials.md`에 적습니다: 체결 가정(신호를 낸 날 종가에 체결한 셈, 차이는 cost에 슬리피지로 포함), 다루지 않는 비용 다섯 가지(한국 주식 매도 때 증권거래세, 건당 고정 수수료, 주문 지연, 부분 체결, 시장 충격).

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
        print(cost, n, r['table']['after']['end'], r['switches'], r['costPaid'])
"
```
- 줄마다 수수료, 이동평균선 기간, 최종 평가금액, 매매 횟수, 누적 수수료입니다.
- 출력을 sma 기간별로 수수료 0%와 0.2%의 최종 평가금액, 매매 횟수, 누적 수수료를 한 표로 정리합니다. 표는 기간 순서 그대로 두고 정렬하거나 평가 문구를 붙이지 않습니다.
- 같은 기간끼리 매매 횟수가 같아야 하고, `0.002 50` 줄이 실험 A의 0.2% 행(13,356,711원)과 같아야 합니다.
- 실행한 기간과 수수료를 `notes/trials.md`에 한 줄씩 적습니다.
