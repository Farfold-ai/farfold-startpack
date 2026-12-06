# 5단계 · 표본 외 검증 (KIT 07)

**목표** 기간을 앞 2/3(학습 구간)와 뒤 1/3(검증 구간)으로 나눕니다. 학습 구간에서만 1등 설정을 고르고, 검증 구간에서 처음 실행해 순위가 유지되는지 봅니다.

**시간** 20–30분 · **고칠 파일** `mylab/research.py` · **테스트** `tests/test_05_out_of_sample.py`

## 만들 것

`out_of_sample(close, rule, cost, split=2/3) -> dict`

- `cut = int(len(close) * split)`. 학습 구간 `close[:cut]`, 검증 구간 `close[cut:]`.
- 후보마다 학습 구간을 `run`하고, 검증 구간은 **전체 주가로 계산한 신호**(`decide(close)`)의 뒷부분을 `exposure`로 넘겨 `run`합니다. 검증 구간 첫날 이동평균선이 비어 있지 않도록 하는 것이고, 신호는 그날까지의 주가만 쓰므로 미래를 보지 않습니다. `first_held`에는 `cut - 1`일의 신호를 넘깁니다.
- 반환: `splitDate`(검증 구간 첫날), `inDays`, `outDays`, `rows`(`{"params", "in", "out"}` — `in`·`out`은 수수료 차감 후 `metrics`), `picked`(학습 구간 최종 평가금액 1등의 번호).
- `out`(고르지 않은 후보의 검증 구간 성과)은 고른 뒤에 비교용으로만 봅니다. 정답 코드는 이 순서를 함수로 나눠 강제합니다(아래 "KIT 07 전략 설정값 검증 기능").

## Claude Code에 붙여 넣기

```
steps/05-out-of-sample.md를 읽고 research.py에 out_of_sample을 추가해 줘.
학습 구간에서 고를 때 검증 구간 주가가 전혀 쓰이지 않는다는 것을 코드로 짚어 줘.
tests/test_05_out_of_sample.py를 돌리고, SPY로 학습 구간 순위와 검증 구간 순위를 나란히 보여 줘.
```

## 확인

- `tests/test_05_out_of_sample.py` → `2 passed`
- 정답 코드 확장 테스트 `QL_PKG=quantlab`로 `tests/test_05b_validation.py` → `14 passed` (mylab에서는 `14 skipped`)
- 검증 구간 주가를 절반으로 바꿔도 고른 설정이 그대로인지 보는 테스트가 통과합니다.

## 생각해 볼 것

- 학습 구간 1등이 검증 구간에서 몇 등이었나요? 순위가 바뀌었다면, 앞 기간의 1등은 그 시기 시장에만 맞았던 결과일 수 있습니다.

## KIT 07 실습 안내 (Claude Code가 따라 하는 세부 지침)

학습자는 웹 레슨의 자연어 지시문만 붙여 넣습니다. 아래는 그 지시문이 가리키는 절차입니다.
공통: 이미 만든 `mylab/` 파일은 새로 만들지 말고 이어서 고칩니다. 실험은 `practice/` 아래에서만 하고 `tests/`와 `quantlab/`은 고치지 않습니다.
명령은 가상환경 python으로 실행합니다(macOS·Linux `.venv/bin/python`, Windows `.venv\Scripts\python`). 여러 줄 명령은 맨 앞 python 경로만 바꿉니다.
'연구 노트'는 `notes/trials.md`입니다. 표는 설정 순서 그대로 두고 정렬하거나 '최고'·'추천' 같은 평가 문구를 붙이지 않습니다. 결과를 학습자에게 보여 줄 때는 코드 이름 대신 하는 일을 쉬운 말로 설명합니다.

### 준비 확인 (STEP 1)
```
# macOS · Linux
.venv/bin/python -m pytest tests/test_04_compare.py -q
# Windows
.venv\Scripts\python -m pytest tests\test_04_compare.py -q
```
마지막 줄 `1 passed`면 됩니다. `data/prices/SPY.csv`가 있는지 확인하고, 없으면 1단계처럼 `load("SPY")`로 주가를 받습니다.

### 5단계 만들기 (STEP 3 · 4)
1. 이 문서의 "만들 것"대로 `research.py`에 `out_of_sample`을 추가합니다.
2. 학습 구간에서 고를 때 검증 구간 주가가 전혀 쓰이지 않는다는 것을 코드로 짚어 줍니다(학습 구간 `run`은 `close.iloc[:cut]`만, `best`는 `rows[i]["in"]["end"]`만 읽음).
3. 검증 구간은 전체 주가로 만든 신호 `dec = engine.decide(close, ...)`의 뒷부분 `dec.iloc[cut:]`을 `exposure`로, `first_held`에는 `cut - 1`일의 신호를 넘깁니다. 검증 구간만 잘라 새로 계산하지 않습니다.
4. `tests/test_05_out_of_sample.py`를 돌립니다 → `2 passed`.
   ```
   # macOS · Linux
   .venv/bin/python -m pytest tests/test_05_out_of_sample.py -q
   # Windows
   .venv\Scripts\python -m pytest tests\test_05_out_of_sample.py -q
   ```
5. SPY로 학습 구간 순위와 검증 구간 순위를 나란히 보여 줍니다.
- `test_split_and_pick`이 splitDate가 다르다고 멈추면: splitDate는 검증 구간 첫날(`close.index[cut]`)입니다. 학습 구간 마지막 날(`cut - 1`)을 넣었는지 봅니다.
- `test_test_part_does_not_change_the_pick`이 멈추면: 고르는 줄이 `rows[i]["in"]["end"]`만 읽는지, 학습 구간 run에 close 전체를 넘기지 않았는지 봅니다.

### 실험 A · 두 구간 순위 확인 (STEP 5)
QuantLab 폴더 안 `practice/run_oos.py`로 아래 코드를 저장하고 QuantLab 폴더에서 실행합니다. 1단계에서 받아 둔 SPY 파일을 읽습니다(다시 받지 않음).
```python
# 5단계 확인: SPY로 학습 구간 순위와 검증 구간 순위를 나란히 봅니다
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))   # practice/의 한 단계 위(QuantLab 폴더)에서 mylab을 찾습니다
import pandas as pd
from mylab import data, research

raw = pd.read_csv("data/prices/SPY.csv", index_col=0, parse_dates=True)   # 1단계에서 받아 둔 파일(다시 받지 않음)
close = data.window(data.clean(raw), "2015-01-01", "2026-12-02")["close"]
o = research.out_of_sample(close, "sma", 0.001)
print(f"검증 구간 시작 {o['splitDate']} · 학습 {o['inDays']:,}거래일 · 검증 {o['outDays']:,}거래일")
ins = sorted((r["in"]["end"] for r in o["rows"]), reverse=True)     # 구간 안 순위를 매기려고 큰 순서로 정렬
outs = sorted((r["out"]["end"] for r in o["rows"]), reverse=True)
for i, r in enumerate(o["rows"]):
    mark = "  <- 학습 구간에서 고름" if i == o["picked"] else ""
    print(f"{r['params']['n']:>3}일 이평선  학습 {r['in']['end']:>11,}원 ({ins.index(r['in']['end']) + 1}위)"
          f"  검증 {r['out']['end']:>11,}원 ({outs.index(r['out']['end']) + 1}위){mark}")
```
```
# macOS · Linux
.venv/bin/python -X utf8 practice/run_oos.py
# Windows
.venv\Scripts\python -X utf8 practice/run_oos.py
```
- 첫 줄의 학습 거래일과 검증 거래일 합이 SPY 파일의 2015년 이후 거래일 수와 같아야 합니다. 화살표는 학습 구간 1위 줄에 붙어야 합니다.
- 2026-12-03 받은 파일이라면 200일 이동평균선 검증 구간이 16,069,500원(2위)입니다. 15,640,584원이 나오면 검증 구간을 잘라 새로 계산한 것이니 `decide(close)`의 뒷부분을 `exposure`로 넘기게 고칩니다.
- `ModuleNotFoundError: No module named 'mylab'`이면 `practice/run_oos.py`로 저장했는지, 맨 위 `sys.path` 줄이 있는지, QuantLab 폴더(mylab/와 practice/가 보이는 곳)에서 실행했는지 봅니다.

### 점검 B · 검증 구간 정보가 섞이는 네 가지 (STEP 7)
`mylab/`은 고치지 않고 코드를 읽어 항목마다 '문제 없음' 또는 '확인 필요'와 근거(해당 줄)를 보고합니다.
1. (설계 확인 · 누출 아님) 검증 구간만 잘라 이동평균선을 새로 계산하는가 → 레슨과 같은 방식(전체 주가로 신호를 만든 뒤 검증 구간만 씀)인지 `exposure`와 `first_held`를 넘기는지 봅니다. 잘라서 다시 계산하는 방식은 정보가 섞이는 문제가 아니라 첫 보유가 늦어지는 설계 차이이므로, 다르면 '방식 다름'으로 보고합니다.
2. 1등을 검증 구간 결과로 고르는가 → `best` 줄이 `"out"`을 읽는지 봅니다. `test_05_out_of_sample.py`의 가상 가격 데이터에서는 두 구간 1등이 같은 설정(100일)이라 이 실수가 있어도 통과합니다. 실험 A의 SPY 출력에서 화살표가 100일 줄에 붙으면 이 실수입니다. (정답 코드용 `test_05b_validation.py`는 두 구간 1등이 다른 가상 데이터로 이 실수를 잡습니다.)
3. 나누기 전에 전체 기간 평균·표준편차로 종가를 정규화하는가 → `close.mean()`·`close.std()`가 나누기 전에 나오는지, out_of_sample 앞부분과 data 쪽 전처리를 봅니다. 테스트는 이것을 겨냥하지 않습니다.
4. 검증 구간 결과를 본 뒤 설정이나 비율을 고친 흔적이 있는가 → `research.py`의 split 기본값이 2/3인지, `notes/trials.md`에 검증 구간을 연 횟수가 적혀 있는지 봅니다. 고치기 전에 지금 결과를 `notes/trials.md`에 적게 안내합니다.

### 실험 C · 분할 비율과 전략 바꾸기 (STEP 8)
1. `practice/run_oos.py`를 고치지 말고 복사해 `practice/run_oos_split.py`를 만듭니다.
2. SPY sma로 split=0.5, 0.6, 2/3, 0.7, 0.8 다섯 번 돌려서 나누는 날짜, 학습 구간에서 고른 설정, 그 설정의 검증 구간 순위를 한 표로 보여 줍니다.
3. 이어서 split=2/3로 cross와 momentum도 같은 표를 만듭니다.
4. `research.py`의 split 기본값은 바꾸지 말고, 돌린 비율과 전략을 `notes/trials.md`에 한 줄씩 적습니다.

## KIT 07 전략 설정값 검증 기능 (2026-12-05)

정답 코드 `quantlab/research.py`의 표본 외 검증은 아래 순서를 함수로 나눠 지킵니다. 학습자 `mylab/`은 위 "만들 것"만으로 충분합니다.

### 흐름

| 순서 | 하는 일 | 함수 |
|---|---|---|
| 1 | 시간순으로 나눔(섞인 날짜는 거부) | `split_by_time(close, split)` |
| 2 | 후보 5개를 학습 구간 주가만으로 백테스트 | `train_rows(train, rule, cost)` |
| 3 | 미리 정한 기준으로 선택: `final`(수수료 차감 후 최종 평가금액, 기본) · `cagr` · `mdd`(\|MDD\|가 가장 작은 것) | `select_setting(rows, criterion)` |
| 4–5 | 고른 설정과 기준을 적고 고정 | 반환값 `selected` |
| 6 | 고정한 설정 하나만 검증 구간에서 실행 | `validation_run(close, rule, params, cost, cut)` |
| 7 | 결과 저장 | 반환값 `validationResult` · `benchmark` |

`select_setting`은 학습 구간 결과 행(`params`, `in`)만 받습니다. 주가도 검증 결과도 인자로 받지 않고, 행에 `out`이 붙어 있어도 읽지 않습니다.
나머지 네 후보의 검증 구간 성과는 선택이 끝난 뒤 `posthoc_validation`으로 계산해 `rows[i]["out"]`과 `posthocRanks`(사후 비교 순위)에 둡니다. 레슨의 순위표(4→5, 3→4, 5→3, 2→1, 1→2)는 여기서 나옵니다. 교육용 비교이며 선택에는 쓰이지 않습니다.

### 프로그램 안의 검증 구간과 '한 번도 보지 않은' 최종 구간은 다릅니다

이 함수는 고르는 단계에서 검증 구간 주가를 읽지 않습니다. 그러나 학습자는 KIT 06에서 2015–2026 전체 기간 결과를 이미 봤습니다. 사람 쪽에서는 뒤 1/3도 '처음 보는 기간'이 아닙니다.
진짜 손대지 않은 최종 구간이 필요하면, 연구를 시작하기 전에 마지막 구간을 떼어 두고 모든 설정을 정한 뒤 한 번만 엽니다. 연 횟수는 `notes/trials.md`에 적습니다.

### 지표 준비 기간(워밍업)

- 기본(`warmup="full"`): 전체 주가로 그날까지의 신호를 계산한 뒤 검증 구간 부분만 씁니다. 200일 이동평균선이면 검증 시작 전 마지막 200거래일(SPY 기준 2022-02-23~2022-12-07)은 첫날 포지션을 정하는 지표 계산에만 쓰이고, 그 기간 수익률은 검증 평가금액에 들어가지 않습니다.
- 비교(`warmup="recompute"`): 검증 구간만 잘라 다시 계산합니다. 첫 200일은 이동평균선이 비어 현금입니다.
- `warmup_timeline(close, rule, params, cost)`가 두 방식의 첫 지표일 · 첫 보유일 · 검증 시작 번호와 날짜를 돌려줍니다. SPY 200일: 전체 방식 첫 지표일 2015-10-16, 첫 보유일 2022-12-14(16,069,500원) · 잘라 계산 첫 지표일 2023-09-26, 첫 보유일 2023-09-27(15,640,584원).

### 첫날 포지션과 거래 비용 (구간마다 초기 투자금을 다시 정하는 독립 비교)

학습 구간과 검증 구간은 이어지는 하나의 계좌가 아닙니다. 두 구간 모두 10,000,000원에서 따로 시작합니다.

- 검증 첫날 포지션 = 검증 시작 전날 종가로 낸 신호(`first_held`).
- 첫날 보유로 시작하면 새 계좌가 첫날 종가에 사는 것으로 보고 매수 비용을 한 번 뺍니다(0.1%면 9,990,000원으로 시작). 매수 횟수에도 1번 들어갑니다. SPY에서 50일·100일이 이 경우이고, 200일은 첫날 현금이라 비용이 없습니다.
- 첫 수익률은 둘째 날부터입니다. 기준가는 검증 첫날 종가이고, 전날→첫날 수익률은 어느 구간에도 들어가지 않습니다.
- 마지막 날 보유분은 그날 종가로 평가합니다. 청산(매도) 비용은 빼지 않습니다.
- 단순 보유도 검증 첫날 종가에서 시작하고 거래 비용이 없습니다.

### 분할 비율 민감도 (탐색용)

`split_sensitivity(close, rule, cost)`는 0.5 · 0.6 · 2/3 · 0.7 · 0.8마다 학습·검증 구간 날짜와 거래일 수, 고른 설정, 그 설정의 검증 구간 순위와 최종 평가금액, 단순 보유를 돌려줍니다.
비율마다 구간이 겹치므로 다섯 번의 독립된 검증이 아닙니다. 결과를 보고 '가장 좋은 비율'을 고르면 그것도 과최적화입니다. 기본값 2/3은 결과를 보기 전에 정한 값입니다.

### 테스트

`tests/test_05b_validation.py` 14개(정답 코드 `QL_PKG=quantlab` 기준, 전체 52개): 시간순 분할과 경계 · 두 구간 1등이 다른 가상 데이터에서 학습 구간 1등을 고르는지 · 검증 구간 주가를 절반 · 불규칙 잡음 · 뒤집기 · 시드 고정 랜덤워크로 바꿔도 선택이 같은지 · 뒤에 날을 붙여도 앞 신호가 같은지 · 선택 함수가 학습 구간 행만 읽는지 · 워밍업 · 첫날 포지션과 비용 · 학습 구간 수익률이 검증 평가금액에 섞이지 않는지 · 고정한 설정이 그대로 검증되는지 · 분할 민감도 표.
테스트를 모두 통과해도 누수가 없다는 증명은 아닙니다. 적어 둔 실수만 잡습니다.

### KIT 11 연결

`pipeline.run_experiment`의 `results.json`에 `validationRecord`(기준 전략 · 후보 전략 각각)가 남습니다: 데이터 sha256 · 기간 · 학습/검증 구간 · 후보 · 선택 기준 · 고른 설정 · 검증 구간 최종 평가금액 · 총수익률 · CAGR · MDD · 매매 횟수 · 실제 누적 거래 비용 · 거래 비용 영향 · 단순 보유 · 검사 결과(후보 설정 기준) · 실행 시각.
