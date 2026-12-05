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

### 과거 날짜 연습 (STEP 4)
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

## KIT 12 실습 안내 보충 (2026-12-05 레슨 개편)

레슨은 7단계입니다. 절 제목의 STEP 번호는 레슨 STEP 번호와 같습니다. 학습자 요청은 절 이름(준비 확인 · 일지 만들기 · 과거 날짜 연습 · 일지만으로 다시 계산하기 · 내 연구 시작하기 · 화면 열기 · 신호 변경일 기록)으로 이 문서를 가리킵니다.

| 새 레슨 STEP | 이 문서의 절 | QuantLab 단계 |
|---|---|---|
| STEP 1 지금까지 만든 연구실 열기 | 준비 확인 | 7단계까지 |
| STEP 2 백테스트와 모의투자의 차이 | (실행 없음) 아래 "기록 시각 확인" | — |
| STEP 3 AI와 함께 모의투자 일지 만들기 | 일지 만들기 | 8단계 |
| STEP 4 과거 데이터로 모의투자 연습하기 | 과거 날짜 연습 | 8단계 |
| STEP 5 내 전략의 기록과 결과 비교하기 | 일지만으로 다시 계산하기 (아래) | 8단계 |
| STEP 6 관심 있는 종목으로 연구 시작하기 | 내 연구 시작하기 (아래) | 1–8단계 재사용 |
| STEP 7 나만의 QuantLab 완성하기 | 화면 열기 (아래) · 신호 변경일 기록 | 9단계 |

학습자에게 설명할 때는 파일 · 함수 · 표 이름 대신 하는 일로 말합니다. 숫자 이름은 아래처럼 통일합니다.

| 출력에 나오는 이름 | 학습자에게 쓰는 이름 | 계산 |
|---|---|---|
| 연습 출력의 `일지 '이후' 칸`, 화면 일지 표의 `이후 수익률`, API 응답의 `change` | 기록일 이후 가격 변화율 | 보유(1) 기록이면 `최근 종가 / 기록 종가 - 1`, 현금(0)이면 0. 거래 비용 없음 |
| 연습 출력의 `신호를 날마다 따랐다면` | 신호를 날마다 따른 전략 수익률(거래 비용 차감 후) | `engine.run(after, ..., exposure=signal, first_held=기록 신호)`의 `table.after.return`. 신호는 다음 거래일 수익률부터, 매매마다 `cost` 차감, 기록일 신호가 1이면 첫 매수 1회 포함 |

이 일지는 신호 기록 일지입니다. 주문 가격 · 체결 수량 · 슬리피지를 흉내 내는 모의 체결 프로그램이 아니며, 그런 기능을 요청받아도 이 교재 범위 밖이라고 안내합니다.

### 일지 칸과 다시 계산 조건
`entries` 표의 열: `id`(자동 번호), `created_at`(기록 시각, 로컬 시각 `%Y-%m-%d %H:%M`), `ticker`, `rule`, `params`(JSON 문자열), `cost`, `signal_date`(신호를 계산한 종가의 날짜), `close`(그날 종가, 소수 둘째 자리), `exposure`(1 보유 · 0 현금), `note`(200자까지).
일지만으로 전략 수익률을 다시 계산하려면 같은 `ticker` · `rule` · `params` · `cost`에 대해 (1) 첫 기록, (2) 신호가 바뀐 모든 날의 기록, (3) 마지막 날의 종가가 필요합니다. 바뀐 날이 하나라도 빠지면 다시 계산할 수 없습니다. '그대로' 기록은 있어도 되고 없어도 됩니다.
계산: 보유(1) 기록은 다음 기록의 `close`(마지막 기록이면 마지막 종가)까지의 가격 변화를 곱하고, 매매 한 번마다 `(1 - cost)`를 곱합니다. 매매 횟수 = 첫 기록이 1이면 1 + 그 뒤 기록 수. `engine.run`은 매매일 수익률과 비용을 한 번에 `1 + r - cost`로 적용하므로 두 값은 소수 둘째 자리에서 0.01%p 정도 다를 수 있습니다.

### 기록 시각 확인 (STEP 2 설명의 근거)
`created_at`은 `add`가 부르는 순간의 컴퓨터 시계로 남습니다. 미국 주식의 종가는 한국 시각으로 새벽에 확정되므로, `created_at`의 날짜가 `signal_date` 다음 날(한국 시각) 안이면 그다음 거래일 종가가 나오기 전에 쓴 기록입니다. 그보다 늦으면 결과를 알고 나서 쓴 기록일 수 있으니 학습자에게 표시해 줍니다. 과거 날짜 연습 기록은 `created_at`이 `signal_date`보다 한참 뒤라 이 방법으로 구분됩니다. 시계를 바꾸거나 SQLite 파일을 직접 고치면 `created_at`도 바뀌므로 증명 수단은 아니라고 함께 설명합니다.
학습자가 "내 일지에서 늦게 쓴 기록이 있는지 봐 줘"라고 하면 `entries()`를 읽어 줄마다 `signal_date`, `created_at`, 둘의 날짜 차이를 표로 보여 주고, 차이가 하루를 넘는 줄에 표시만 합니다. 일지는 고치지 않습니다.

### 일지 만들기 문제 해결 (STEP 3, 레슨에서 옮김)
- 테스트가 `assert ledger.entries() == []`에서 실패: `DB`를 모듈을 불러올 때 한 번만 열어 두었거나 연결을 전역으로 들고 있는 것입니다. `tests/conftest.py`가 `ledger.DB`를 임시 파일로 바꿔 끼울 수 있게 `_conn()` 안에서 `DB`를 매번 읽게 고칩니다.
- `entries()`의 `params`가 문자열로 나옴: 저장할 때 `json.dumps`, 꺼낼 때 `json.loads`로 되돌립니다.
- SQL에는 값을 이어 붙이지 않고 `?` 자리 표시로 넘깁니다. 종목 코드나 메모에 따옴표가 있어도 기록이 깨지지 않습니다.
- 레퍼런스 `quantlab/ledger.py`는 학습자가 비교를 요청할 때만 엽니다.

### 일지만으로 다시 계산하기 (STEP 5)
아래 코드를 `practice/journal_rebuild.py`로 저장하고 `.venv/bin/python practice/journal_rebuild.py`로 실행해 출력을 그대로 보여 줍니다. 연습 기록은 `data/ledger_practice.sqlite`에만 쓰고(과거 날짜 연습 기록은 이 실행이 지웁니다) `data/ledger.sqlite`는 건드리지 않습니다.
```python
# 일지만으로 다시 계산하기: 과거 기록일부터 2026-12-02까지, 그날까지의 주가만으로 신호를 내고
# 첫날과 신호가 바뀐 날마다 연습 일지에 한 줄씩 적습니다. 그다음 주가 파일 대신 일지에 적힌 종가만으로
# '신호를 날마다 따른 전략 수익률'을 다시 계산해, 주가 파일 전체로 계산한 값과 나란히 보여 줍니다.
# 연습 기록은 data/ledger_practice.sqlite에만 쓰고 내 일지(data/ledger.sqlite)는 건드리지 않습니다.
import pathlib, sys

import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]   # practice/의 한 단계 위 = QuantLab 폴더
sys.path.insert(0, str(ROOT))
from mylab import data, engine, ledger

ledger.DB = ROOT / "data" / "ledger_practice.sqlite"   # 연습용 일지 파일
ledger.DB.unlink(missing_ok=True)                        # 돌릴 때마다 새로 시작

RULE, PARAMS, COST = "sma", {"n": 50}, 0.001
raw = pd.read_csv(ROOT / "data" / "prices" / "SPY.csv", index_col="date", parse_dates=["date"])
close = data.window(data.clean(raw), "2015-01-01", "2026-12-02")["close"]
signal = engine.decide(close, RULE, PARAMS)
last_close = float(close.iloc[-1])

print("출발일 | 일지 줄 수 | 매매 횟수 | 일지만으로 계산 | 주가 파일 전체로 계산")
for start in ("2026-10-01", "2026-11-03"):
    after = close.loc[start:]
    prev = None
    for day in after.index:
        seen = close.loc[:day]                                       # 그날까지의 주가만 봅니다
        d = int(engine.decide(seen, RULE, PARAMS).iloc[-1])
        assert d == int(signal.loc[day]), "그날까지의 주가로 낸 신호가 전체 주가로 낸 신호와 달라요(룩어헤드)"
        if prev is None or d != prev:                                # 첫날과 신호가 바뀐 날만 적습니다
            ledger.add("SPY", RULE, PARAMS, COST, f"{day:%Y-%m-%d}", round(float(seen.iloc[-1]), 2), d,
                       note=f"연습 {start} · " + ("첫 기록" if prev is None else "신호 바뀜"))
        prev = d
    rows = [e for e in reversed(ledger.entries()) if e["note"].startswith(f"연습 {start}")]   # 오래된 줄부터

    # 일지만으로 계산: 보유(1) 줄은 다음 줄의 종가(마지막 줄이면 마지막 종가)까지의 가격 변화를 곱합니다.
    # 매매 횟수 = 첫 줄이 보유면 1(첫 매수) + 그 뒤 줄 수(줄마다 신호가 바뀌었으므로). 매매 한 번마다 비용을 뺍니다.
    equity, trades = 1.0, 0
    for i, e in enumerate(rows):
        nxt = rows[i + 1]["close"] if i + 1 < len(rows) else last_close
        if e["exposure"]:
            equity *= nxt / e["close"]
        if i > 0 or e["exposure"]:
            trades += 1
    equity *= (1 - COST) ** trades

    full = engine.run(after, RULE, PARAMS, cost=COST, exposure=signal.loc[after.index], first_held=int(signal.loc[after.index[0]]))
    assert trades == full["switches"], "일지로 센 매매 횟수가 주가 파일로 센 횟수와 달라요(빠진 줄이 있는지 보세요)"
    print(f"{start} | {len(rows)}줄 | {trades}번 | {equity - 1:.2%} | {full['table']['after']['return']:.2%}")
```
레슨 기록(2026-12-03 받은 SPY 파일, `quantlab/` 레퍼런스 코드로 확인):
```text
출발일 | 일지 줄 수 | 매매 횟수 | 일지만으로 계산 | 주가 파일 전체로 계산
2026-10-01 | 8줄 | 8번 | -7.59% | -7.60%
2026-11-03 | 3줄 | 2번 | -4.60% | -4.61%
```
오른쪽 열은 과거 날짜 연습의 '신호를 날마다 따랐다면'과 같은 값입니다. 왼쪽 열이 0.01%p 다른 것은 비용을 빼는 순서 차이입니다(위 "다시 계산 조건"). 학습자에게는 "거의 같다, 소수점 둘째 자리가 조금 다를 수 있다"로 설명하고 이 차이를 오류로 보고하지 않습니다.
'일지로 센 매매 횟수가 주가 파일로 센 횟수와 달라요'면 신호가 바뀐 날의 기록이 빠진 것이니 스크립트를 다시 실행합니다(연습 일지는 매번 새로 시작합니다). 룩어헤드 오류와 `KeyError: '2026-10-01'`은 과거 날짜 연습과 같은 방법으로 봅니다.

### 내 연구 시작하기 (STEP 6)
1. 학습자가 준 종목 · 규칙 · 설정값 · 거래 비용으로 `notes/R<다음 번호>-<종목>-<규칙>/contract.md`(KIT 11에서 R001만 썼다면 R002)를 KIT 11 계약서 형식(가설 · 규칙 · 같은 조건 · 판정 기준 · 시도)으로 먼저 저장하고, '따라갈 종목' 칸에 종목 목록을 적습니다. 판정 기준과 가설은 학습자에게 묻고 대신 정하지 않습니다. 저장한 뒤 지문 12글자를 `notes/hashes.txt`에 적는 것도 KIT 11과 같습니다.
2. 종목마다 1단계 방식으로 주가를 `data/prices/<종목>.csv`에 받고(이미 있으면 그대로 씀), `data.clean` · `data.window`를 거친 종가로 `engine.run`(수수료 차감 전 · 후), `research.out_of_sample`, `research.checks`를 실행해 종목별로 최종 평가금액 · CAGR · MDD · 매매 횟수 · 검증 구간 순위 · 검사 n/6을 표 하나로 보여 줍니다. 결과는 같은 폴더의 `round.md`에도 저장합니다.
3. 검사 6/6인 종목만 `ledger.add(<종목>, <규칙>, <설정값>, <비용>, <마지막 거래일>, <그날 종가>, <신호>, note="R<번호> 시작")`로 내 일지(`data/ledger.sqlite`)에 기록합니다. 검사가 실패한 종목은 기록하지 않고 실패한 검사 이름을 보여 줍니다. 성과 숫자로 종목을 거르지 않습니다.
4. 학습자가 설정값을 바꾸려 하면 기존 계약을 고치지 말고 다음 번호의 계약을 새로 쓰자고 안내합니다. 종목을 사라거나 팔라는 말, 결과를 앞으로의 수익처럼 말하는 문장은 쓰지 않습니다.

### 화면 열기 (STEP 7)
1. `mylab/api.py`와 `mylab/__main__.py`가 없으면 `steps/09-app.md`대로 먼저 만듭니다(이 단계는 20–30분 걸릴 수 있다고 학습자에게 먼저 알립니다). 있으면 건너뜁니다.
2. `.venv/bin/python -m pytest -q` → `20 passed, 14 skipped`를 보여 줍니다(skipped 14개는 정답 코드에만 있는 KIT 07 검증 기능 테스트). 실패하면 화면을 켜지 말고 실패한 테스트를 보여 줍니다.
3. `.venv/bin/python -m mylab`으로 서버를 켜고 `http://127.0.0.1:8765`를 알려 줍니다. 서버는 `127.0.0.1`에서만 엽니다. 학습자가 끄라고 하면 서버 프로세스를 멈춥니다(실행한 터미널에서 Ctrl+C).
4. 화면의 '지금 신호 기록하기' 버튼은 `POST /api/ledger`로 메모 없이 한 줄을 적습니다. '신호 바뀜' · '그대로' 메모 규칙은 위 "신호 변경일 기록" 절대로 Claude Code가 적습니다.
5. 화면의 일지 표는 `data.load()`로 최근 종가를 붙이는데, `data.load()`는 12시간이 지나면 주가를 새로 받습니다. 그래서 같은 기록이라도 열 때마다 '이후 수익률'(= 기록일 이후 가격 변화율)과 종가가 바뀔 수 있다고 설명합니다. 레슨의 과거 날짜 연습 숫자는 고정한 `data/prices/SPY.csv`와 기간 `2015-01-01 ~ 2026-12-02`로 계산한 값입니다.
6. 예약 실행(스케줄러) · 증권사 연결 · 실제 주문은 만들지 않습니다.
