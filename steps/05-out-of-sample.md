# 5단계 · 아웃오브샘플 검증 (KIT 07)

**목표** 기간을 앞 2/3(학습 구간)와 뒤 1/3(검증 구간)으로 나눕니다. 학습 구간에서만 1등 설정을 고르고, 검증 구간에서 처음 실행해 순위가 유지되는지 봅니다.

**시간** 20–30분 · **고칠 파일** `mylab/research.py` · **테스트** `tests/test_05_out_of_sample.py`

## 만들 것

`out_of_sample(close, rule, cost, split=2/3) -> dict`

- `cut = int(len(close) * split)`. 학습 구간 `close[:cut]`, 검증 구간 `close[cut:]`.
- 후보마다 학습 구간을 `run`하고, 검증 구간은 **전체 주가로 계산한 신호**(`decide(close)`)의 뒷부분을 `exposure`로 넘겨 `run`합니다. 검증 구간 첫날 이평선이 비어 있지 않도록 하는 것이고, 신호는 그날까지의 주가만 쓰므로 미래를 보지 않습니다. `first_held`에는 `cut - 1`일의 신호를 넘깁니다.
- 반환: `splitDate`(검증 구간 첫날), `inDays`, `outDays`, `rows`(`{"params", "in", "out"}` — `in`·`out`은 수수료 차감 후 `metrics`), `picked`(학습 구간 최종 평가금액 1등의 번호).

## Claude Code에 붙여 넣기

```
steps/05-out-of-sample.md를 읽고 research.py에 out_of_sample을 추가해 줘.
학습 구간에서 고를 때 검증 구간 주가가 전혀 쓰이지 않는다는 것을 코드로 짚어 줘.
tests/test_05_out_of_sample.py를 돌리고, SPY로 학습 구간 순위와 검증 구간 순위를 나란히 보여 줘.
```

## 확인

- `tests/test_05_out_of_sample.py` → `2 passed`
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
- 2026-12-03 받은 파일이라면 200일 이평선 검증 구간이 16,069,500원(2위)입니다. 15,640,584원이 나오면 검증 구간을 잘라 새로 계산한 것이니 `decide(close)`의 뒷부분을 `exposure`로 넘기게 고칩니다.
- `ModuleNotFoundError: No module named 'mylab'`이면 `practice/run_oos.py`로 저장했는지, 맨 위 `sys.path` 줄이 있는지, QuantLab 폴더(mylab/와 practice/가 보이는 곳)에서 실행했는지 봅니다.

### 점검 B · 검증 구간 정보가 섞이는 네 가지 (STEP 7)
`mylab/`은 고치지 않고 코드를 읽어 항목마다 '문제 없음' 또는 '확인 필요'와 근거(해당 줄)를 보고합니다.
1. 검증 구간만 잘라 이동평균선을 새로 계산하는가 → `exposure`와 `first_held`를 넘기는지 봅니다.
2. 1등을 검증 구간 결과로 고르는가 → `best` 줄이 `"out"`을 읽는지 봅니다. 테스트용 가상 가격 데이터에서는 두 구간 1등이 같은 설정(100일)이라 테스트가 통과합니다. 실험 A의 SPY 출력에서 화살표가 100일 줄에 붙으면 이 실수입니다.
3. 나누기 전에 전체 기간 평균·표준편차로 종가를 정규화하는가 → `close.mean()`·`close.std()`가 나누기 전에 나오는지, out_of_sample 앞부분과 data 쪽 전처리를 봅니다. 테스트는 이것을 겨냥하지 않습니다.
4. 검증 구간 결과를 본 뒤 설정이나 비율을 고친 흔적이 있는가 → `research.py`의 split 기본값이 2/3인지, `notes/trials.md`에 검증 구간을 연 횟수가 적혀 있는지 봅니다. 고치기 전에 지금 결과를 `notes/trials.md`에 적게 안내합니다.

### 실험 C · 분할 비율과 전략 바꾸기 (STEP 8)
1. `practice/run_oos.py`를 고치지 말고 복사해 `practice/run_oos_split.py`를 만듭니다.
2. SPY sma로 split=0.5, 0.6, 2/3, 0.7, 0.8 다섯 번 돌려서 나누는 날짜, 학습 구간에서 고른 설정, 그 설정의 검증 구간 순위를 한 표로 보여 줍니다.
3. 이어서 split=2/3로 cross와 momentum도 같은 표를 만듭니다.
4. `research.py`의 split 기본값은 바꾸지 말고, 돌린 비율과 전략을 `notes/trials.md`에 한 줄씩 적습니다.
