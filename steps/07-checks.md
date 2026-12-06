# 7단계 · 결과를 믿기 전 검사 6개 (KIT 09–10)

**목표** AI(Claude Code 포함)가 쓴 백테스트 코드는 그럴듯해 보여도 미래 데이터를 몰래 쓰거나 수수료를 엉뚱한 날 빼는 실수를 합니다.
숫자를 읽기 전에 매번 돌리는 검사 6개를 코드로 만듭니다.

**시간** 30분 · **고칠 파일** `mylab/research.py` · **테스트** `tests/test_07_checks.py`

## 만들 것

`checks(close, rule, params, cost) -> list[dict]` — 각 항목은 `{"name", "passed", "detail"}`이고 `passed`는 파이썬 `bool`입니다.

| 검사 | 방법 |
|---|---|
| 미래 데이터 참조 없음 (룩어헤드) | 앞 2/3 지점 이후 주가를 크게 바꿔 다시 돌려도, 그 지점까지의 포지션이 같아야 합니다 |
| 지표 계산 전에는 매수 없음 | 이동평균선(또는 n일 전 종가)을 계산할 만큼 날이 쌓이기 전 포지션은 0 |
| 포지션은 0 또는 1 | 분할 매수·공매도(음수) 없음 |
| 재실행 결과 일치 | 같은 입력으로 두 번 돌려 평가금액 곡선이 같아야 합니다 |
| 일별 재계산 결과 일치 | 판다스 벡터 계산 대신 단순 반복문으로 하루씩 평가금액을 계산해, `run`의 최종 평가금액과 2원 안으로 같아야 합니다 |
| 수수료는 매매한 날에만 | 수수료 0일 때와 비교해 평가금액 비율이 바뀐 날이 모두 매매일이어야 합니다 |

## Claude Code에 붙여 넣기

```
steps/07-checks.md를 읽고 research.py에 checks를 추가해 줘.
검사마다 "이 검사가 없으면 어떤 실수를 놓치는지" 예를 하나씩 들어 줘.
tests/test_07_checks.py를 돌리고, 세 전략 모두 6/6 통과하는지 보여 줘.
```

## 확인

- `tests/test_07_checks.py` → `1 passed`

## 해 볼 것

- `engine.py`에서 `shift(1)`을 잠깐 지우고 검사를 돌려 보세요. 어떤 검사가 실패하나요? 확인한 뒤 되돌립니다.

## KIT 09 실습 안내 (Claude Code가 따라 하는 세부 지침)

학습자는 웹 레슨의 자연어 요청만 붙여 넣습니다. 아래는 그 요청이 가리키는 정확한 절차입니다.
학습자에게 결과를 설명할 때는 함수 · 파일 이름 대신 하는 일로 말합니다(전략 목록 = `engine.RULES`, 신호 계산 = `engine.decide`,
공통 계산 = `engine.run`, 비교 후보 = `research.candidates`, 검사 6개 = `research.checks`).
공통: 실험은 `practice/` 아래 사본에서만 하고 `mylab/`·`tests/`·`quantlab/`은 고치지 않습니다(요청에서 `mylab/` 수정을 명시한 경우만 예외).
사본을 검사할 때는 환경 변수 `QL_PKG`에 사본 이름을 줍니다(macOS·Linux `QL_PKG=practice.<사본>`, Windows PowerShell `$env:QL_PKG="practice.<사본>"`, 끝나면 `Remove-Item Env:QL_PKG`).
명령은 macOS·Linux 기준이고, Windows는 `.venv/bin/python` 자리에 `.venv\Scripts\python`을 씁니다.
SPY는 1단계에서 받아 둔 `data/prices/SPY.csv`를 그대로 읽습니다(`data.load()`는 12시간이 지나면 새로 받으므로 쓰지 않습니다).
KIT 09는 6단계까지 만든 `mylab/`에 예시 전략 `sma_mom`을 추가합니다. 9단계 안내 끝의 "새 전략 추가"와 같은 세 곳(`engine.RULES` · `engine.decide` · `research.candidates`)입니다.

### 준비 확인 (STEP 1 · STEP 5)
`.venv/bin/python -m pytest tests/test_02_strategy.py tests/test_03_fees.py tests/test_04_compare.py tests/test_05_out_of_sample.py tests/test_06_loss_limit.py -q`를 돌려 `12 passed`인지 봅니다.
실패하면 실패한 파일로 돌아갈 레슨을 알려 줍니다(test_02 → KIT 03–04, test_03 → KIT 05, test_04 → KIT 06, test_05 → KIT 07, test_06 → KIT 08).
STEP 5에서는 `sma_mom`을 넣은 뒤 같은 명령을 다시 돌려 처음 개수와 나란히 보여 줍니다(레슨 기록: 추가 전후 모두 `12 passed`).

### 규칙 카드 저장 (STEP 2)
학습자가 다른 카드를 주지 않으면 아래 내용을 `notes/rule_sma_mom.md`로 저장하고 저장한 내용을 그대로 보여 줍니다.
```markdown
# 규칙 카드: sma_mom (결과를 보기 전에 적음)
- 대상: SPY 수정 종가, 2015-01-02부터
- 조건: 당일 종가 > n일 이평선, 그리고 당일 종가 > m거래일 전 종가 → 보유(1), 아니면 현금(0)
- 시점: 당일 종가로 신호, 다음 거래일부터 보유(engine.run의 shift(1))
- 기본값: n = 50, m = 120 (기존 sma·momentum 기본값을 그대로 가져옴)
- 비교 후보: n = 10, 20, 50, 100, 200, m은 120 고정
- 수수료: 매수·매도마다 0.1%, 초기 투자금 10,000,000원
- 처음 구간: m = 120일 전 종가가 생기기 전에는 현금
```

### 새 전략 추가 (STEP 4)
1. `steps/02-strategy.md`, `mylab/engine.py`, `mylab/research.py`, `notes/rule_sma_mom.md`를 읽습니다.
2. 전략 이름 `sma_mom`, 화면 이름 "종가가 이동평균선 위이고 m일 전보다도 높으면 보유 (이동평균선+모멘텀)", 기본값 `{"n": 50, "m": 120}`.
3. 규칙: 당일 종가가 n일 이동평균선보다 높고, 그리고 m거래일 전 종가보다도 높으면 1(보유), 아니면 0(현금).
4. 다음 거래일부터 보유하는 것은 `run`의 `shift(1)`이 맡으니 `decide` 안에서는 신호를 하루 미루지 않습니다.
5. 고칠 곳은 세 군데입니다: `engine.RULES`에 한 줄, `decide`에 분기 하나, `research.candidates`에 비교 후보(n = 10, 20, 50, 100, 200, m은 120 고정). 정답 코드 모양은 아래와 같습니다.
6. 기존 전략 세 개와 `run`·`metrics`·테스트 파일은 고치지 않습니다. 바꾼 줄은 diff로 확인하되, 학습자에게는 항목별 쉬운 말로 설명합니다(바뀐 곳 세 곳, 두 조건을 '그리고'로 묶었는지, n·m 기본값).
7. `tests/test_02_strategy.py tests/test_03_fees.py tests/test_04_compare.py tests/test_05_out_of_sample.py tests/test_06_loss_limit.py`를 돌려 결과를 보여 줍니다. 백테스트 숫자는 아직 돌리지 않습니다(STEP 6에서 돌립니다).
```python
# ① mylab/engine.py: RULES에 한 줄 (기존 세 줄 아래)
RULES = {
    # sma · cross · momentum 세 줄은 그대로 둡니다
    "sma_mom": {"label": "종가가 이평선 위이고 m일 전보다도 높으면 보유 (이평선+모멘텀)", "params": {"n": 50, "m": 120}},
}

# ② mylab/engine.py: decide에 분기 하나 (else 바로 위)
    elif rule == "sma_mom":
        # 두 조건이 모두 맞는 날만 보유: 종가 > n일 이평선, 그리고 종가 > m거래일 전 종가
        sig = (close > close.rolling(int(params["n"])).mean()) & (close > close.shift(int(params["m"])))

# ③ mylab/research.py: candidates에 분기 하나 (cross 분기 아래)
    if rule == "sma_mom":
        return [{"n": n, "m": 120} for n in (10, 20, 50, 100, 200)]   # 모멘텀 기간 m은 120일로 두고 이평선 기간만 바꿈
```

### 세 전략 비교 (STEP 6)
아래 코드를 `practice/run_rules.py`로 저장하고 `.venv/bin/python -X utf8 practice/run_rules.py`로 실행해 출력을 그대로 보여 줍니다.
```python
# 새 전략 확인: 기존 두 전략과 새 전략 sma_mom을 같은 조건으로 나란히 봅니다
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))   # practice/의 한 단계 위(QuantLab 폴더)에서 mylab을 찾습니다
import pandas as pd
from mylab import data, engine

raw = pd.read_csv("data/prices/SPY.csv", index_col=0, parse_dates=True)   # 1단계에서 받아 둔 파일(다시 받지 않음)
close = data.window(data.clean(raw), "2015-01-01", "2026-12-02")["close"]
for rule in ("sma", "momentum", "sma_mom"):
    p = engine.RULES[rule]["params"]
    r = engine.run(close, rule, p, cost=0.001)
    t = r["table"]["after"]
    days = sum(r["held"]) / len(r["held"])                     # 전체 거래일 중 보유한 날의 비율
    print(f"{rule:<9}{str(p):<22}최종 {t['end']:>11,}원  MDD {t['mdd']:.2%}  매매 {r['switches']}번  보유일 {days:.0%}")
print(f"{'단순 보유':<29}최종 {r['buyHold']['end']:>11,}원  MDD {r['buyHold']['mdd']:.2%}")
```
레슨 기록(2026-12-03 받은 SPY 파일):
```text
sma      {'n': 50}             최종  16,547,634원  MDD -22.37%  매매 214번  보유일 71%
momentum {'n': 120}            최종  19,701,737원  MDD -26.62%  매매 101번  보유일 76%
sma_mom  {'n': 50, 'm': 120}   최종  11,306,033원  MDD -21.31%  매매 218번  보유일 61%
단순 보유                        최종  43,650,445원  MDD -33.72%
```

### 결과 기록 (STEP 7)
`run_rules.py`와 같은 `close`로 아래를 실행해 보여 줍니다. 기본값은 바꾸지 않습니다.
- `research.compare(close, "sma_mom", 0.001)` — 레슨 기록: n = 200이 19,212,402원으로 가장 큼(매매 99번)
- `research.out_of_sample(close, "sma_mom", 0.001)` — 레슨 기록: 학습 구간에서 n = 200을 골랐고 검증 구간에서 다섯 개 중 1등
- `research.drawdown_limit(close, "sma_mom", {"n": 50, "m": 120}, 0.001, -0.10)` — 레슨 기록: 한도에 일곱 번 닿음, 그중 다섯 번은 전략도 같은 날 매도(`alreadyOut` 5), 최종 평가금액 11,483,721원
- `engine.run(close, "sma_mom", {"n": 50, "m": 120}, cost=0.001)["costImpact"]` — 레슨 기록: 거래 비용 영향 2,755,483원(예전 이름 `costPaid`, 누적 수수료로 적혀 있던 값)
끝으로 `notes/trials.md`에 한 줄을 덧붙입니다: 날짜 · 전략 `sma_mom` · 카드 `notes/rule_sma_mom.md` · 최종 평가금액 · MDD · 매매 횟수 · compare에서 가장 컸던 n(기본값은 바꾸지 않음).

### 실험 A–E · AI가 자주 하는 실수 (STEP 8)
1. 지금 `mylab` 폴더를 `practice/lab_mut09/`로 새로 복사합니다. `mylab/`은 고치지 않습니다.
2. 실수마다 사본의 `engine.py`에서 한 곳만 바꾸고, `QL_PKG=practice.lab_mut09`로 `tests/test_02_strategy.py tests/test_03_fees.py tests/test_04_compare.py tests/test_05_out_of_sample.py tests/test_06_loss_limit.py`를 돌린 뒤, 사본 엔진으로 SPY(2015-01-01~2026-12-02) `sma_mom` 기본값 · `cost=0.001`의 수수료 차감 후 최종 평가금액을 구합니다. 다음 실수 전에 사본을 `mylab`에서 다시 복사합니다.
3. 결과를 표 하나(실험 · 바꾼 내용을 쉬운 말로 · 2–6단계 테스트 결과 · 최종 평가금액)로 보여 주고, 테스트가 왜 잡았는지 · 놓쳤는지 설명합니다.

| 실험 | 바꿀 곳(사본의 `engine.py`) | 레슨 기록 최종 평가금액 | 2–6단계 테스트 | KIT 10 검사 6개 |
|---|---|---|---|---|
| A · m일 뒤 종가와 비교 | `close.shift(int(params["m"]))` → `close.shift(-int(params["m"]))` | 8,097,740원 | 통과 | 1, 2 실패 |
| B · 빈 앞부분을 뒤 값으로 채움 | 이동평균선과 m일 전 종가 뒤에 각각 `.bfill()` | 10,299,203원 | 통과 | 2 실패 |
| C · 전체 기간 평균과 비교 | `(close > close.shift(int(params["m"])))` → `(close > close.mean())` | 13,213,733원 | `test_no_lookahead` 실패 | 1 실패 |
| D · '그리고' 대신 '또는' | `&` → `\|`(표 밖에서는 파이프 한 글자) | 29,125,765원 | 통과 | 2 실패 |
| E · 기본값 m을 100으로 | `RULES`의 `"m": 120` → `"m": 100` | 13,397,517원 | 통과 | 모두 통과 |

정상 `sma_mom`은 11,306,033원 · 매매 218번입니다. KIT 10 검사 열은 KIT 10을 마친 뒤 `research.checks`로 돌렸을 때의 기록이며, 지금 단계에서는 보여 주지 않아도 됩니다.

### 조건 설명 (STEP 8 두 번째 요청)
`mylab/engine.py`를 읽기만 하고 고치지 않습니다. `sma_mom`에 대해 아래를 코딩을 모르는 사람도 알 수 있게 항목별로 적고, `notes/rule_sma_mom.md`와 다른 점을 표시합니다.
- 두 조건을 묶는 방법(`&` = 그리고, `|` = 또는)
- 이동평균선 기간 n과 모멘텀 기간 m의 기본값(`RULES`)
- 이동평균선 · m일 전 종가가 아직 없는 앞부분을 어떻게 처리하는지(빈 값 비교가 False → 0인지, `bfill`·`shift(-…)`·`close.mean()`·`center=True`처럼 뒤쪽 값을 쓰는 곳이 없는지)
- `decide` 안에서 신호를 한 번 더 미루는 `shift(1)`이 없는지

## KIT 10 실습 안내 (Claude Code가 따라 하는 세부 지침)

학습자는 웹 레슨의 자연어 요청만 붙여 넣습니다. 아래는 그 요청이 가리키는 정확한 절차입니다.
학습자에게 결과를 설명할 때는 함수 · 파일 이름 대신 하는 일로 말합니다(전략 목록 = `engine.RULES`, 신호 계산 = `engine.decide`,
공통 계산 = `engine.run`, 비교 후보 = `research.candidates`, 검사 6개 = `research.checks`).
공통: 실험은 `practice/` 아래 사본에서만 하고 `mylab/`·`tests/`·`quantlab/`은 고치지 않습니다(요청에서 `mylab/` 수정을 명시한 경우만 예외).
사본을 검사할 때는 환경 변수 `QL_PKG`에 사본 이름을 줍니다(macOS·Linux `QL_PKG=practice.<사본>`, Windows PowerShell `$env:QL_PKG="practice.<사본>"`, 끝나면 `Remove-Item Env:QL_PKG`).
명령은 macOS·Linux 기준이고, Windows는 `.venv/bin/python` 자리에 `.venv\Scripts\python`을 씁니다.
SPY는 1단계에서 받아 둔 `data/prices/SPY.csv`를 그대로 읽습니다(`data.load()`는 12시간이 지나면 새로 받으므로 쓰지 않습니다).

### 준비 확인 (STEP 1)
1. `.venv/bin/python -m pytest tests/test_06_loss_limit.py -q` → `2 passed`인지 봅니다.
2. `.venv/bin/python -c "import pandas as pd; d = pd.read_csv('data/prices/SPY.csv'); print(d['date'].iloc[0], d['date'].iloc[-1], len(d))"`로 첫 날짜 · 마지막 날짜 · 줄 수를 보여 줍니다. 파일이 없으면 1단계 방식으로 SPY를 한 번 받습니다. 마지막 날짜가 2026-12-02 이후면 레슨과 같은 기간으로 시험할 수 있습니다.

### 검사 만들기 (STEP 3)
위 "만들 것"대로 `mylab/research.py`에 `checks`를 추가합니다. 검사마다 "이 검사가 없으면 어떤 실수를 놓치는지" 예를 하나씩 듭니다.
`tests/test_07_checks.py`를 돌린 뒤, SPY(2015-01-01~2026-12-02) sma 50일 · `cost=0.001`로 `checks`를 실행해 여섯 줄(이름 · 통과 · detail)을 표로 보여 주고,
`engine.RULES`의 전략 모두(KIT 09의 `sma_mom` 포함)가 6/6인지 보여 줍니다.
레슨 기록: 검사 5 detail `일별 계산 16,547,634 · 백테스트 16,547,634`, 검사 6 detail `수수료 반영일 214일 · 매매일 214일`.
`research.py`는 엔진을 `from . import engine`으로 불러오고 `engine.run`처럼 씁니다(실험 B가 이 방식에 기대어 엔진을 바꿔 끼웁니다).

### 실험 A · 신호 적용 시점 처리 삭제 (STEP 4)
1. `mylab` 폴더를 `practice/lab_noshift10/`으로 복사합니다.
2. `practice/lab_noshift10/engine.py`의 `run`에서 `shift(1)`만 지웁니다(`held = decided.shift(1).fillna(first_held)` → `held = decided.fillna(first_held)`).
3. `QL_PKG=practice.lab_noshift10`로 사본의 `checks`를 SPY 2015-01-01~2026-12-02 sma 50일 · 수수료 0.1%로 돌려, 실패한 검사 이름과 최종 평가금액을 `mylab`(shift(1) 있음)의 결과와 나란히 보여 줍니다.
   레슨 기록: 검사 1 · 2 실패, 16,547,634원 → 232,383,509원.
4. `QL_PKG` 없이 `tests/test_02_strategy.py`와 `tests/test_07_checks.py`를 돌려 `mylab`이 그대로 통과하는지 보여 줍니다.

### 실험 B · 실수 12개로 검사 시험 (STEP 5 · STEP 8)
아래 코드를 `practice/try_mutations.py`로 저장하고 `.venv/bin/python practice/try_mutations.py`로 실행해 출력을 그대로 보여 줍니다.
정답 검사와 견주려면 `.venv/bin/python practice/try_mutations.py quantlab`으로 돌립니다.
```python
# 검사 시험: 정답 엔진(quantlab/engine.py)에 한 줄짜리 실수를 하나씩 넣고 내 검사(mylab/research.py의 checks)가 잡는지 표로 봅니다.
# mylab/ 파일은 고치지 않습니다. 실수를 넣은 엔진은 메모리에서만 만들고 끝나면 사라집니다.
import importlib, pathlib, sys, types

import pandas as pd

PKG = sys.argv[1] if len(sys.argv) > 1 else "mylab"        # 검사할 폴더. 정답과 견주려면 python practice/try_mutations.py quantlab
ROOT = pathlib.Path(__file__).resolve().parents[1]   # practice/의 한 단계 위 = QuantLab 폴더
sys.path.insert(0, str(ROOT))
data = importlib.import_module(f"{PKG}.data")
research = importlib.import_module(f"{PKG}.research")
SRC = (ROOT / "quantlab" / "engine.py").read_text(encoding="utf-8")

# 1단계에서 받아 둔 SPY 파일을 그대로 읽습니다(새로 받지 않음). 기간은 레슨과 같게 고정합니다.
raw = pd.read_csv(ROOT / "data" / "prices" / "SPY.csv", index_col="date", parse_dates=["date"])
close = data.window(data.clean(raw), "2015-01-01", "2026-12-02")["close"]

MA = 'close > close.rolling(int(params["n"])).mean()'
HELD = "held = decided.shift(1).fillna(first_held)"
NET = "net = (1 + held * ret - switch * cost)"
# (이름, 찾을 글자, 바꿀 글자): 정답 엔진 안에서 찾을 글자는 정확히 한 번 나와야 합니다
MUTATIONS = [
    ("shift(1) 지움", HELD, "held = decided.fillna(first_held)"),
    ("shift(-1)로 거꾸로 밈", HELD, "held = decided.shift(-1).fillna(first_held)"),
    ("이평선 빈칸을 뒤 값으로 채움", MA, MA.replace(".mean()", ".mean().bfill()")),
    ("이평선 대신 전체 기간 평균", MA, "close > close.mean()"),
    ("가운데 맞춘 이평선", MA, MA.replace(".rolling(int(params[\"n\"]))", ".rolling(int(params[\"n\"]), center=True)")),
    ("덜 쌓인 날도 평균을 냄", MA, MA.replace(".rolling(int(params[\"n\"]))", ".rolling(int(params[\"n\"]), min_periods=1)")),
    ("절반만 보유(0.5)", "    return sig.astype(int)", "    return sig.astype(int) * 0.5"),
    ("수수료를 매일 뺌", NET, "net = (1 + held * ret - cost)"),
    ("수수료를 매매 다음 날 뺌", NET, "net = (1 + held * ret - switch.shift(1).fillna(0) * cost)"),
    ("기본 이평선 50일을 60일로", '"params": {"n": 50}}', '"params": {"n": 60}}'),
    ("'>'를 '>='로", "sig = close > close.rolling", "sig = close >= close.rolling"),
    ("실행마다 달라지는 무작위 값", "    return sig.astype(int)",
     "    import random\n    return (sig & (pd.Series([random.random() for _ in sig], index=sig.index) > 0.01)).astype(int)"),
]


def engine_with(old="", new=""):
    """정답 엔진 글자에서 old를 new로 한 번 바꾼 엔진 모듈을 메모리에 만듭니다."""
    assert old == "" or SRC.count(old) == 1, f"정답 엔진에서 '{old}'를 한 번만 찾지 못했습니다"
    m = types.ModuleType("engine_mutant")
    exec(compile(SRC.replace(old, new) if old else SRC, "engine_mutant", "exec"), m.__dict__)
    return m


def failed_checks(engine):
    """내 checks가 쓰는 engine을 잠깐 바꿔 끼우고 돌린 뒤, 실패한 검사 번호(1–6)를 돌려줍니다."""
    assert hasattr(research, "engine"), "research.py가 'from . import engine'으로 엔진을 불러야 이 시험이 됩니다"
    original, research.engine = research.engine, engine
    try:
        res = research.checks(close, "sma", engine.RULES["sma"]["params"], 0.001)
    finally:
        research.engine = original
    assert len(res) == 6, "checks는 검사 6개를 돌려줘야 합니다"
    return [i + 1 for i, c in enumerate(res) if not c["passed"]]


assert failed_checks(engine_with()) == [], "실수를 넣기 전 정답 엔진에서 검사 6개가 모두 통과해야 합니다"
print(f"SPY 수정 종가 {close.index[0]:%Y-%m-%d}~{close.index[-1]:%Y-%m-%d} · sma · 수수료 0.1% · 검사 대상 {PKG}")
print("번호 | 넣은 실수 | 최종 평가금액(원) | 실패한 검사")
for no, (name, old, new) in enumerate(MUTATIONS, 1):
    eng = engine_with(old, new)
    ends = {eng.run(close, "sma", eng.RULES["sma"]["params"], cost=0.001)["table"]["after"]["end"] for _ in range(2)}
    end = f"{ends.pop():,}" if len(ends) == 1 else "실행마다 다름"
    failed = failed_checks(eng)
    print(f"{no:>2} | {name} | {end} | {', '.join(map(str, failed)) if failed else '모두 통과'}")
```
레슨 기록(2026-12-03 받은 SPY 파일):
```text
SPY 수정 종가 2015-01-02~2026-12-02 · sma · 수수료 0.1% · 검사 대상 mylab
번호 | 넣은 실수 | 최종 평가금액(원) | 실패한 검사
 1 | shift(1) 지움 | 232,383,509 | 1, 2
 2 | shift(-1)로 거꾸로 밈 | 226,158,421 | 1, 2
 3 | 이평선 빈칸을 뒤 값으로 채움 | 16,037,326 | 2
 4 | 이평선 대신 전체 기간 평균 | 16,152,996 | 1
 5 | 가운데 맞춘 이평선 | 1,131,387 | 1, 2
 6 | 덜 쌓인 날도 평균을 냄 | 16,041,541 | 2
 7 | 절반만 보유(0.5) | 13,075,843 | 5, 6
 8 | 수수료를 매일 뺌 | 1,022,659 | 5, 6
 9 | 수수료를 매매 다음 날 뺌 | 16,544,629 | 5, 6
10 | 기본 이평선 50일을 60일로 | 16,793,354 | 모두 통과
11 | '>'를 '>='로 | 16,547,634 | 모두 통과
12 | 실행마다 달라지는 무작위 값 | 실행마다 다름 | 1, 4
```
막히면:
- "실수를 넣기 전 정답 코드에서 검사 6개가 모두 통과해야 합니다" → 내 `checks`가 정답 코드에서도 실패합니다. `quantlab` 인자로 먼저 돌려 보고, 통과하면 허용 오차(2원, 1e-5)와 검사 1의 비교 범위를 정답과 견줍니다.
- `AttributeError`/`KeyError`로 `engine`을 찾지 못함 → `research.py`가 `from .engine import run`처럼 함수만 가져온 경우입니다. `from . import engine`으로 바꾸고 `engine.run`처럼 쓰게 고친 뒤 4–7단계 테스트를 다시 돌립니다.
- "정답 코드에서 '…'를 한 번만 찾지 못했습니다" → `quantlab/engine.py`가 바뀐 것입니다. Starter Pack zip에서 `quantlab/` 폴더만 다시 풀어 바꿔 넣습니다.

### 점검 목록 (STEP 7)
아래 다섯 줄을 `notes/checklist.md`로 저장하고, 지금 `mylab`이 항목마다 어떤 상태인지 쉬운 말로 알려 줍니다. 코드는 고치지 않습니다.
- 기본 설정값: `engine.RULES`의 params가 규칙 카드의 숫자와 같은가(시험표 10번)
- 비교 기호: `decide`의 `>`와 `>=`가 카드 문장('위면', '같거나 위면')과 같은가(시험표 11번)
- 0과 1: `decide`가 돌려주는 값에 곱셈이나 비율이 끼어 있지 않은가. `run`은 held를 정수로 바꿔 돌려주므로 검사 3만으로는 보이지 않음(시험표 7번)
- 시도 횟수: compare로 설정 다섯 개를 본 뒤 하나를 골랐다면 다섯 번 시도한 결과. 고른 이유와 시도 횟수를 `notes/`에 적음(KIT 06–07)
- 데이터: 종목과 기간을 결과를 보기 전에 정했는지, 수정 종가인지, Yahoo Finance 데이터를 개인 학습에만 쓰는지

### 두 번째 점검 (STEP 8)
새 대화에서 `mylab/engine.py`와 `mylab/research.py`를 읽기만 하고 어떤 파일도 고치지 않습니다. 아래 다섯 가지를 확인해 항목마다 근거(파일:줄 번호와 그 줄 원문, 그리고 그 줄이 하는 일을 쉬운 말로)를 대고, 확인하지 못했으면 '확인 못 함'과 이유를 적습니다.
1. `RULES`의 기본 설정값이 학습자가 알려 준 규칙 카드 숫자와 같은가
2. `decide`의 비교 기호가 규칙 카드 문장과 같은가('위면'은 `>`, '같거나 위면'은 `>=`)
3. `decide`가 0과 1만 돌려주는가(0.5를 곱하거나 비율로 바꾸는 줄이 있는가)
4. 신호를 하루 미루는 `shift(1)`이 `run` 안에 한 번만 있고, 다른 곳에서 신호를 다시 미는 줄은 없는가
5. 수수료를 빼는 줄이 포지션이 바뀐 날(`switch`)에만 붙는가
마지막에 `practice/try_mutations.py`를 실행해 출력 전체를 붙입니다. 믿을지 말지 판정은 쓰지 않습니다.
답은 `notes/review-<오늘 날짜>.md`로 저장하고 맨 아래에 비어 있는 `판정: ` 한 줄을 둡니다. 판정은 학습자가 적습니다.

### 실수 추가 (STEP 8)
학습자가 말로 설명한 실수를 `practice/try_mutations.py`의 `MUTATIONS`에 `(이름, 찾을 글자, 바꿀 글자)` 한 줄로 더합니다. 찾을 글자는 `quantlab/engine.py`에 정확히 한 번 나와야 합니다(두 번 이상이면 앞뒤 글자를 붙여 한 번만 나오게 합니다).
다시 실행해 새 줄의 '실패한 검사'를 보여 주고, '모두 통과'면 그 실수를 `notes/checklist.md`에 한 줄로 옮깁니다. `quantlab/engine.py` 파일 자체는 고치지 않습니다.

## KIT 11 연구 파이프라인 안내 (Claude Code가 따라 하는 세부 지침)

투자 아이디어 하나를 설정 파일(JSON)로 적으면, 프로그램 하나가 연구 한 바퀴를 돌리고 보고서를 남깁니다.
정답 코드는 `quantlab/pipeline.py`이고, 안의 평범한 함수들이 아래 순서로 돕니다(여러 AI가 따로 일하는 구조가 아닙니다).

| 단계 | 하는 일 | 코드 |
|---|---|---|
| 1 연구 설계 | 설정 파일을 읽고 빈칸·오타를 막음. 판정 기준이 실행 전에 고정됨 | `read_config` · `validate` |
| 2 전략 준비 | 기준·후보 전략이 등록돼 있는지 확인. `ema`는 파이프라인 등록표에만 있음(정답 코드 `RULES`는 화면에도 쓰여 그대로 둠) | `Registry` |
| 3 백테스트 | 같은 종목·기간·수수료·투자금으로 두 전략 실행 | `engine.run` |
| 4 검증 | 설정 비교 · 표본 외 검증(두 전략) · 검사 6개(후보) | `research.compare` · `out_of_sample` · `checks` |
| 5 보고서 | `reports/<연구 번호>/`에 파일 네 개 | `write_report` |
| 6 판정 | 설정 파일 규칙 그대로 예/아니요, 검사 실패가 있으면 보류. 믿을지와 다음 행동은 사람이 정함 | `judge` |

### 실행
```
.venv/bin/python -m quantlab.pipeline --config experiments/R001.json
```
주가는 1단계에서 받아 둔 `data/prices/<symbol>.csv`를 읽고 새로 받지 않습니다. 다른 파일로 고정하려면 `--data-csv <경로>`를 붙입니다.
Windows는 `.venv\Scripts\python`을 씁니다. 터미널 한글이 깨지면 보고서 파일(`report.md`)을 열어 봅니다.

`experiments/R001.json`(학습자가 쓰는 파일):
```json
{"research_id": "R001", "question": "EMA 50일은 SMA 50일보다 하락 위험(MDD)을 줄일까?",
 "hypothesis": "EMA 50일의 MDD 절댓값이 SMA 50일보다 작다", "symbol": "SPY",
 "start": "2015-01-02", "end": "2026-12-02", "initial_capital": 10000000, "cost": 0.001,
 "baseline": {"rule": "sma", "params": {"n": 50}}, "candidate": {"rule": "ema", "params": {"n": 50}},
 "judge": {"metric": "mdd_abs", "condition": "candidate < baseline"}, "validation": {"split": 0.6666667},
 "next_question": "MDD 차이가 어느 하락 구간에서 생겼는지 날짜별로 찾아 R002 가설로 씁니다."}
```
- `judge.metric`: `mdd_abs`(MDD 절댓값, 작을수록 덜 빠짐) · `cagr` · `end`(최종 평가금액). MDD는 음수라서 절댓값으로 비교해 부호 헷갈림을 막습니다.
- `judge.condition`: `candidate < baseline` 또는 `candidate > baseline`.
- `validation.split`: 앞쪽 학습 구간 비율. 2,997거래일 × 0.6666667 → 앞 1,998거래일이 학습, 1,999번째 거래일(2022-12-08)부터 999거래일이 검증입니다.
- 설정 비교·표본 외 검증·검사는 `research`의 후보 설정(n = 10·20·50·100·200)을 그대로 씁니다.

레슨 기록(2026-12-03 받은 SPY 파일, sha256 `a8845bb5…`): sma 50 MDD -22.37% · ema 50 MDD -25.57% · 검사 6/6 · 판정 **아니요**.
최종 평가금액 sma 16,547,634 · ema 17,304,078 · 단순 보유 43,650,445(MDD -33.72%).

### 새 연구 쓰기 (R002 예)
1. `experiments/R001.json`을 `experiments/R002.json`으로 복사하고 `research_id`를 `R002`로 바꿉니다.
2. 결과를 보기 전에 `question` · `hypothesis` · `judge`를 먼저 적습니다. 예: "EMA 100일은 SMA 100일보다 MDD 절댓값이 작다" → `candidate.params.n = 100`, `baseline.params.n = 100`.
3. 실행합니다. 같은 연구 번호로 설정을 바꿔 다시 돌리면 프로그램이 멈춥니다("새 research_id로 실행하세요"). 결과를 본 뒤 기준을 고치는 일을 막기 위해서입니다.
4. 새 전략 규칙이 필요하면 `quantlab/pipeline.py`의 `EXTRA_RULES`와 `Registry.decide`에 분기 하나를 더합니다(`ema` 분기와 같은 모양).

### 결과 파일 (`reports/<연구 번호>/`, 프로그램이 만듦)
| 파일 | 내용 |
|---|---|
| `config.json` | 실행한 설정 사본. 같은 번호로 설정이 바뀌면 덮어쓰지 않고 멈춤 |
| `results.json` | 숫자 전부: 결과표, 실제 낸 수수료, 설정 비교, 표본 외 검증 순위, 검사 6개, 판정, 단계 상태 |
| `report.md` | 사람이 읽는 한국어 보고서: 질문 · 조건 · 단계 상태 · 결과표 · 표본 외 검증 · 검사 n/6 · 판정 · 다음 질문 |
| `run_log.jsonl` | 실행할 때마다 한 줄씩 덧붙임: 시각, 설정 sha256, 데이터 파일 sha256, 코드 버전(engine.py + research.py + pipeline.py sha256), 이 연구의 몇 번째 실행인지(`researchRun`), 안에서 돌린 백테스트 수(`backtests`, R001은 30번), 판정 |

`experiments/`는 학습자가 쓰는 파일이라 저장소에 남기고, `reports/`는 다시 만들 수 있어 `.gitignore`에 넣었습니다.

### 거래 비용 두 가지
- `costImpact`(거래 비용 영향, 예전 이름 `costPaid`) = 비용 차감 전 최종 평가금액 − 차감 후. 낸 비용이 그 뒤에 불어났을 몫까지 들어갑니다. sma 50: 3,948,844원.
- `feesPaid`(실제 누적 거래 비용) = 매매한 날마다 (그 직전 평가금액 × 0.1%)의 합. `engine.run`이 계산하고 파이프라인은 그 값을 그대로 씁니다. sma 50: 2,532,291원 · ema 50: 2,670,955원.

### 주의: 같은 검증 구간을 여러 번 보면 그것도 과최적화
표본 외 검증 구간은 처음 한 번 볼 때만 '보지 않은 기간'입니다. R002, R003…으로 설정을 바꿔 가며 같은 검증 구간 결과를 계속 보고 가장 좋은 연구를 고르면,
학습 구간에서 고른 것과 같은 일이 검증 구간에서 일어납니다. `run_log.jsonl`의 실행 횟수와 연구 번호 개수가 곧 시도 횟수이니, 판정 기록에 함께 적습니다.
