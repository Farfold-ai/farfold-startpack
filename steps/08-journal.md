# 8단계 · 모의투자 일지 (KIT 12)

**목표** 최근 종가 기준 전략 신호(보유·현금)를 기록해 두고, 다음에 열었을 때 그 뒤 주가로 결과를 따라가 봅니다. 실제 돈과 주문 없이, 로컬 SQLite 파일 하나에만 저장합니다.

**시간** 15분 · **만들 파일** `mylab/ledger.py` · **테스트** `tests/test_08_journal.py`

## 만들 것

| 이름 | 하는 일 |
|---|---|
| `DB` | `data/ledger.sqlite` 경로 (테스트는 임시 파일로 바꿔 씁니다. 함수 안에서 `DB`를 읽게 만드세요) |
| `add(ticker, rule, params, cost, signal_date, close, exposure, note="") -> {"id": ...}` | 한 줄 기록. `created_at`은 지금 시각, `params`는 JSON 문자열로 저장 |
| `entries(limit=200) -> list[dict]` | 최근 기록부터. `params`는 dict로 되돌려 줍니다 |
| `remove(entry_id)` | 한 줄 지우기 |

표 이름은 `entries`, 열은 `id, created_at, ticker, rule, params, cost, signal_date, close, exposure, note`입니다.

## Claude Code에 붙여 넣기

```
steps/08-journal.md를 읽고 mylab/ledger.py를 파이썬 기본 sqlite3로 만들어 줘.
tests/test_08_journal.py를 돌리고, SPY sma 50일의 오늘 신호를 실제로 한 줄 기록한 뒤 entries()로 보여 줘.
```

## 확인

- `tests/test_08_journal.py` → `1 passed`
- `data/ledger.sqlite`가 생겼습니다. 이 파일은 내 컴퓨터에만 있습니다.

## KIT 12 실습 안내 (Claude Code가 따라 하는 세부 지침)

학습자는 웹 레슨의 자연어 요청만 붙여 넣습니다. 아래는 그 요청이 가리키는 정확한 절차입니다.
학습자에게 결과를 설명할 때는 함수 · 파일 이름 대신 하는 일로 말합니다(전략 목록 = `engine.RULES`, 신호 계산 = `engine.decide`,
공통 계산 = `engine.run`, 비교 후보 = `research.candidates`, 검사 6개 = `research.checks`).
공통: 실험은 `practice/` 아래 사본에서만 하고 `mylab/`·`tests/`·`quantlab/`은 고치지 않습니다(요청에서 `mylab/` 수정을 명시한 경우만 예외).
사본을 검사할 때는 환경 변수 `QL_PKG`에 사본 이름을 줍니다(macOS·Linux `QL_PKG=practice.<사본>`, Windows PowerShell `$env:QL_PKG="practice.<사본>"`, 끝나면 `Remove-Item Env:QL_PKG`).
명령은 macOS·Linux 기준이고, Windows는 `.venv/bin/python` 자리에 `.venv\Scripts\python`을 씁니다.
SPY는 1단계에서 받아 둔 `data/prices/SPY.csv`를 그대로 읽습니다(`data.load()`는 12시간이 지나면 새로 받으므로 쓰지 않습니다).
이 킷의 일지는 학습용 기록입니다. 증권사 · 거래소 API, 실제 주문, API 키, 자동매매, 정해진 시각에 저절로 도는 예약 실행(스케줄러)은 만들지 않습니다. 학습자가 요청해도 이 교재 범위 밖이라고 안내합니다.

### 준비 확인 (STEP 1)
`.venv/bin/python -m pytest tests/test_07_checks.py -q` → `1 passed`인지 보고, `data/prices/SPY.csv`가 있는지 봅니다. 없으면 1단계 방식으로 SPY를 한 번 받습니다. `data/ledger.sqlite`는 아직 없어도 됩니다.

### 일지 만들기 (STEP 3)
위 "만들 것"대로 `mylab/ledger.py`를 파이썬 기본 `sqlite3`로 만듭니다. `DB`는 함수 안에서 읽습니다(`tests/conftest.py`가 임시 파일로 바꿔 끼웁니다). `params`는 `json.dumps`로 저장하고 `entries`에서 `json.loads`로 되돌립니다. SQL에는 `?` 자리 표시로 값을 넘깁니다.
`tests/test_08_journal.py` → `1 passed`를 보여 준 다음, SPY(`data/prices/SPY.csv`) sma 50일의 마지막 거래일 신호를 `ledger.add("SPY", "sma", {"n": 50}, 0.001, <마지막 거래일>, <그날 종가>, <신호>)`로 한 줄 기록하고 `entries()`를 표로 보여 줍니다.
막히면 레퍼런스 `quantlab/ledger.py`와 견줍니다(학습자가 비교를 요청할 때만 엽니다).

### 과거 날짜 연습 (STEP 5)
아래 코드를 `practice/journal_practice.py`로 저장하고 `.venv/bin/python practice/journal_practice.py`로 실행해 출력을 그대로 보여 줍니다. 연습 기록은 `data/ledger_practice.sqlite`에만 쓰고 `data/ledger.sqlite`는 건드리지 않습니다.
```python
# 모의투자 일지 연습: 과거 날짜에 서서 그날까지의 주가만으로 신호를 내고 일지에 적은 뒤,
# 그 뒤 주가로 따라가 봅니다. 연습 기록은 data/ledger_practice.sqlite에만 쓰고 내 일지(data/ledger.sqlite)는 건드리지 않습니다.
import pathlib, sys

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]   # practice/의 한 단계 위 = QuantLab 폴더
sys.path.insert(0, str(ROOT))
from mylab import data, engine, ledger

ledger.DB = ROOT / "data" / "ledger_practice.sqlite"   # 연습용 파일로 바꿔 씁니다(ledger.py가 함수 안에서 DB를 읽기 때문에 됩니다)
ledger.DB.unlink(missing_ok=True)                        # 연습 파일은 돌릴 때마다 새로 시작

RULE, PARAMS, COST = "sma", {"n": 50}, 0.001
raw = pd.read_csv(ROOT / "data" / "prices" / "SPY.csv", index_col="date", parse_dates=["date"])
close = data.window(data.clean(raw), "2015-01-01", "2026-12-02")["close"]
last_day, last_close = close.index[-1], float(close.iloc[-1])
signal = engine.decide(close, RULE, PARAMS)               # 날마다의 신호(그날 종가까지만 봄)

for day in ("2026-10-01", "2026-11-03"):
    seen = close.loc[:day]                                # 그날까지의 주가만 봅니다
    d = int(engine.decide(seen, RULE, PARAMS).iloc[-1])
    assert d == int(signal.loc[seen.index[-1]]), "그날까지의 주가로 낸 신호가 전체 주가로 낸 신호와 달라요(룩어헤드)"
    ledger.add("SPY", RULE, PARAMS, COST, f"{seen.index[-1]:%Y-%m-%d}", round(float(seen.iloc[-1]), 2), d, note="과거 날짜 연습")

print(f"마지막 종가 {last_day:%Y-%m-%d} {last_close:.2f} · SPY 수정 종가 · sma 50일 · 수수료 0.1%")
print("기록일 | 기록일 종가 | 그날 신호 | 일지 '이후' 칸 | 그 뒤 신호가 바뀐 횟수 | 신호를 날마다 따랐다면")
for e in reversed(ledger.entries()):
    # 일지 화면(9단계)과 같은 계산: 보유 신호였으면 기록일 종가 대비 마지막 종가, 현금 신호였으면 0%
    change = last_close / e["close"] - 1 if e["exposure"] else 0.0
    after = close.loc[e["signal_date"]:]
    followed = engine.run(after, RULE, PARAMS, cost=COST, exposure=signal.loc[after.index], first_held=e["exposure"])
    flips = int(signal.loc[after.index].diff().abs().sum())
    print(f"{e['signal_date']} | {e['close']:.2f} | {'보유' if e['exposure'] else '현금'} | {change:.2%} | {flips}번 | "
          f"{followed['table']['after']['return']:.2%} (매매 {followed['switches']}번)")
```
레슨 기록(2026-12-03 받은 SPY 파일):
```text
마지막 종가 2026-12-02 738.86 · SPY 수정 종가 · sma 50일 · 수수료 0.1%
기록일 | 기록일 종가 | 그날 신호 | 일지 '이후' 칸 | 그 뒤 신호가 바뀐 횟수 | 신호를 날마다 따랐다면
2026-10-01 | 763.99 | 보유 | -3.29% | 7번 | -7.60% (매매 8번)
2026-11-03 | 754.35 | 현금 | 0.00% | 2번 | -4.61% (매매 2번)
```
"룩어헤드" AssertionError가 나면 `decide`에 전체 기간 평균 · `bfill` · `center=True`처럼 뒤쪽 주가를 쓰는 줄이 있는지 보고 `tests/test_07_checks.py`를 먼저 돌립니다. `KeyError: '2026-10-01'`이면 SPY 파일의 마지막 날짜가 2026-12-02보다 앞선 것이니 SPY를 다시 받습니다.

### 신호 변경일 기록 (STEP 7)
`mylab/ledger.py`는 고치지 않습니다. SPY sma 50일의 최근 종가 기준 신호를 계산해 `ledger.add`로 한 줄 적습니다.
적기 전에 `entries()`에서 같은 종목 · 전략의 바로 앞 줄을 찾아, 신호가 다르면 note에 '신호 바뀜', 같으면 '그대로'라고 적습니다.
같은 `signal_date`의 줄이 이미 있으면 새로 적지 말고 그 줄을 보여 줍니다. 마지막에 `entries()`를 최근 다섯 줄만 표로 보여 줍니다.
