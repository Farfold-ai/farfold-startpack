# 1단계 · 주가 받기와 점검 (KIT 02)

**목표** Yahoo Finance에서 일봉 주가를 받아 로컬에 저장하고, 계산 전에 데이터를 점검·정리합니다.
날짜가 뒤섞이거나, 같은 날짜가 두 번 있거나, 종가가 비어 있으면 백테스트 숫자가 조용히 틀어집니다.

**시간** 20–30분 · **만들 파일** `mylab/data.py` · **테스트** `tests/test_01_data.py`

## 만들 것

| 함수 | 하는 일 |
|---|---|
| `valid_ticker(t) -> str` | 앞뒤 공백을 지우고 대문자로 바꿉니다. 영문·숫자와 `. - ^ =`만, 1–15자. 아니면 `ValueError` (예: `AAPL`, `005930.KS`, `^KS11`) |
| `download(ticker) -> DataFrame` | `yfinance.download(ticker, period="max", auto_adjust=True)`로 수정 주가를 받습니다. 열 이름은 소문자 `open high low close volume`, 인덱스는 날짜 `date` |
| `load(ticker, refresh=False) -> (DataFrame, dict)` | `data/prices/<종목>.csv`에 저장해 두고 12시간 안이면 다시 받지 않습니다. 출처 정보 dict(`ticker`, `source`, `fetchedAt`)를 함께 돌려줍니다 |
| `check(df) -> dict` | `rows`, `first`, `last`, `sorted`, `duplicates`, `missingClose`, `nonPositive`, `longGaps`(5일 넘게 빈 구간 수), `ok`(정렬됐고 중복·빈 종가·0 이하가 없으면 True) |
| `clean(df) -> DataFrame` | 같은 날짜는 마지막 값만 남기고, 날짜순으로 정렬하고, 빈 종가·0 이하 종가를 뺍니다 |
| `window(df, start, end) -> DataFrame` | 기간을 자릅니다. 거래일이 60일보다 적으면 `ValueError` |

## Claude Code에 붙여 넣기

```
steps/01-data.md를 읽고 "만들 것" 표대로 mylab/data.py를 만들어 줘.
함수마다 무엇을 하는지 한 줄씩 설명해 주고, 다 만들면 tests/test_01_data.py를 돌려 줘.
마지막으로 load("SPY")로 실제 주가를 받아서 check 결과를 보여 줘.
```

## 확인

- `tests/test_01_data.py` → `4 passed`
- `data/prices/SPY.csv` 파일이 생겼고, SPY의 `check` 결과에서 `ok`가 `True`입니다.

## 생각해 볼 것

- `^KS11`(코스피)로도 `check`를 돌려 보세요. 빈 종가가 있으면 `clean`이 어떻게 처리하나요?
- `longGaps`가 1 이상이면 오류일까요? 9·11 휴장처럼 시장이 쉰 날일 수도 있습니다.
