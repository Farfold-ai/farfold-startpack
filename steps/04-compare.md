# 4단계 · 전략 비교 (KIT 06)

**목표** 종목·기간·수수료는 그대로 두고 이동평균선 기간만 바꿔 여러 설정을 나란히 비교합니다.
가장 좋아 보이는 설정 하나는 우연일 수 있다는 것을 숫자로 확인하는 단계입니다.

**시간** 15분 · **고칠 파일** `mylab/research.py` · **테스트** `tests/test_04_compare.py`

## 만들 것

| 이름 | 하는 일 |
|---|---|
| `candidates(rule) -> list[dict]` | `cross`는 `(10,50) (20,100) (50,200)`, 나머지는 `n = 10, 20, 50, 100, 200` |
| `compare(close, rule, cost) -> list[dict]` | 후보마다 `{"params": p, "net": r["net"], **engine.summary(r)}` |

## Claude Code에 붙여 넣기

```
steps/04-compare.md를 읽고 research.py에 candidates와 compare를 추가해 줘.
tests/test_04_compare.py를 돌리고, SPY로 sma 기간 5개의 최종 평가금액·CAGR·MDD·매매 횟수를 표로 보여 줘.
```

## 확인

- `tests/test_04_compare.py` → `1 passed`

## 생각해 볼 것

- 표에서 1등 설정을 고르는 순간, 그 숫자는 왜 실제보다 좋아 보이기 쉬울까요? (과최적화) 다음 단계에서 확인합니다.

## KIT 06 실습 안내 (Claude Code가 따라 하는 세부 지침)

학습자는 웹 레슨의 자연어 지시문만 붙여 넣습니다. 아래는 그 지시문이 가리키는 절차입니다.
공통: 이미 만든 `mylab/` 파일은 새로 만들지 말고 이어서 고칩니다. 실험은 `practice/` 아래에서만 하고 `tests/`와 `quantlab/`은 고치지 않습니다.
명령은 가상환경 python으로 실행합니다(macOS·Linux `.venv/bin/python`, Windows `.venv\Scripts\python`). 여러 줄 명령은 맨 앞 python 경로만 바꿉니다.
'연구 노트'는 `notes/trials.md`입니다. 표는 설정 순서 그대로 두고 정렬하거나 '최고'·'추천' 같은 평가 문구를 붙이지 않습니다. 결과를 학습자에게 보여 줄 때는 코드 이름 대신 하는 일을 쉬운 말로 설명합니다.

### 준비 확인 (STEP 1)
```
# macOS · Linux
.venv/bin/python -m pytest tests/test_01_data.py tests/test_02_strategy.py tests/test_03_fees.py -q
# Windows
.venv\Scripts\python -m pytest tests\test_01_data.py tests\test_02_strategy.py tests\test_03_fees.py -q
```
마지막 줄 `11 passed`(1단계 4 + 2단계 5 + 3단계 2)면 준비 완료입니다. 실패하면 실패한 단계의 steps 문서로 돌아가 그 단계부터 다시 하도록 안내합니다.

### 4단계 만들기 (STEP 3)
1. 이 문서의 "만들 것" 표대로 `research.py`에 `candidates`와 `compare`를 추가합니다. 종목·기간은 `close` 하나로, 수수료는 `cost` 하나로 함수 밖에서 정해 모든 후보에 똑같이 넘깁니다. `close`를 후보마다 자르지 않습니다.
2. `tests/test_04_compare.py`를 돌립니다 → `1 passed`.
   ```
   # macOS · Linux
   .venv/bin/python -m pytest tests/test_04_compare.py -q
   # Windows
   .venv\Scripts\python -m pytest tests\test_04_compare.py -q
   ```
3. SPY로 sma 기간 5개의 최종 평가금액·CAGR·MDD·매매 횟수를 기간 순서 그대로 표로 보여 줍니다.
- `test_compare_windows`가 순서에서 멈추면: `candidates`가 10, 20, 50, 100, 200 순서인지, 결과를 보고 정렬하는 줄이 끼어 있는지 봅니다.
- net 길이가 다르다며 멈추면: `compare` 안에서 긴 이동평균선 설정만 앞부분을 잘라 냈는지 봅니다. 모든 설정에 같은 `close`를 그대로 넘깁니다.

### 실험 A · 다섯 설정 비교와 검산 (STEP 4)
```
# Windows는 맨 앞 .venv/bin/python을 .venv\Scripts\python으로 바꿉니다
.venv/bin/python -X utf8 -c "
from mylab import data, engine, research
df, src = data.load('SPY')
c = data.window(data.clean(df), '2015-01-01', '2026-12-02')['close']
for row in research.compare(c, 'sma', 0.001):
    a = row['table']['after']
    print(row['params'], a['end'], a['cagr'], a['mdd'], row['switches'], row['feesPaid'], row['costImpact'])
"
```
- 줄마다 설정, 최종 평가금액, CAGR, MDD, 매매 횟수, 실제 누적 거래 비용, 거래 비용 영향입니다. 다섯 줄이 기간 순서(10, 20, 50, 100, 200)로 나와야 합니다.
- 기간 끝은 2026-12-02, 수수료는 0.001로 고정하고 표 위에 종목·기간·수수료·시험한 설정 수를 한 줄로 적습니다.
- sma 50일 행이 KIT 05 수수료 표의 0.1% 행과 같은지 대조합니다(16,547,634원, 매매 214). 다르면 cost가 0.001인지, `data.window` 종료일이 '2026-12-02'인지 봅니다. 데이터를 받은 날이 다르면 수정 종가가 조금 달라질 수 있습니다.
- 이번에 시험한 설정과 날짜를 `notes/trials.md`에 한 줄씩 적습니다.

### 실험 B · 후보 13개와 다중 비교 (STEP 5)
```
# Windows는 맨 앞 .venv/bin/python을 .venv\Scripts\python으로 바꿉니다
.venv/bin/python -X utf8 -c "
from mylab import data, engine, research
df, src = data.load('SPY')
c = data.window(data.clean(df), '2015-01-01', '2026-12-02')['close']
ends = []
for rule in engine.RULES:
    for row in research.compare(c, rule, 0.001):
        ends.append(row['table']['after']['end'])
        print(rule, row['params'], row['table']['after']['end'], row['table']['after']['mdd'], row['switches'])
print('시험한 설정', len(ends), '가장 큰 값', max(ends), '평균', round(sum(ends) / len(ends)))
"
```
- 전략 세 개의 후보 13개가 한 줄씩 나오고, 마지막 줄이 '시험한 설정 13'으로 시작해야 합니다.
- 시험한 설정 수(13)와 1등·평균의 차이를 `notes/trials.md`에 적습니다.

### 실험 C · 종목이나 후보 하나 바꾸기 (STEP 6)
- `research.compare`를 고치지 말고, 학습자가 고른 종목이나 후보 목록 중 하나만 바꿔 비교 표를 다시 만듭니다(예: 종목 QQQ). 새 종목은 1단계 `data.load`로 받습니다.
- 기간 끝은 2026-12-02, 수수료는 0.001로 둡니다.
- 표는 설정 순서 그대로 두고 정렬하거나 '최고' 같은 평가 문구를 붙이지 않습니다.
- `rolling`의 `min_periods` 변경이나 `bfill`은 쓰지 않습니다. 이동평균선이 없는 앞부분은 현금(0)으로 둡니다.
- 바꾼 것과 시험한 설정 수를 `notes/trials.md`에 한 줄씩 적습니다.
