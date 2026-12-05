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
