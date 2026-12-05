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

## KIT 02 실습 안내 (Claude Code가 따라 하는 세부 지침)

학습자는 웹 레슨의 자연어 지시문만 붙여 넣습니다. 아래는 그 지시문이 가리키는 정확한 절차입니다.
공통: 빈 종가를 채우는 `bfill` · `fillna` · `interpolate`는 쓰지 않습니다. `tests/`와 `quantlab/`은 고치지 않습니다. 주가는 `data/prices/`에만 저장하고 다른 곳에 올리지 않습니다.

### 준비 확인 (STEP 1)
1. 가상환경에서 `import yfinance, pandas`가 되는지 봅니다.
   - macOS · Linux: `.venv/bin/python -c "import yfinance, pandas; print('ok')"`
   - Windows: `.venv\Scripts\python -c "import yfinance, pandas; print('ok')"`
2. `ok`가 나오고 `mylab/__init__.py`가 있으면 준비가 끝난 것입니다.
3. 없으면 `steps/00-setup.md`(0단계)를 학습자와 함께 진행합니다. 정답 코드 테스트가 `52 passed`로 끝나고 `mylab/__init__.py`가 생기면 끝입니다.

### 1단계 만들기 (STEP 3)
위 "Claude Code에 붙여 넣기" 블록과 같습니다. "만들 것" 표대로 `mylab/data.py`를 만들고(함수마다 한 줄 설명), `tests/test_01_data.py`를 돌린 뒤(`4 passed`), `load("SPY")`로 실제 주가를 받아 `check` 결과를 보여 줍니다.
학습자에게 보여 줄 때는 `check`의 키를 우리말로 옮긴 표를 함께 줍니다: `sorted` 날짜순 정렬 · `duplicates` 중복 날짜 · `missingClose` 빈 종가 · `nonPositive` 0 이하 종가 · `longGaps` 5일 넘는 공백 · `ok` 점검 통과.
막히면: "파일이 아직 없습니다"로 멈추면 `mylab/__init__.py`와 `mylab/data.py`가 둘 다 있는지 봅니다. `LookupError`(Yahoo Finance에서 가격을 받지 못함)는 인터넷 연결과 종목 코드를 봅니다(저장된 `data/prices/SPY.csv`가 있으면 `load`는 그 파일로 계속합니다). `test_check_reports_problems`만 실패하면 반환 키가 `rows · first · last · sorted · duplicates · missingClose · nonPositive · longGaps · ok`와 글자 그대로 같은지 봅니다.

### 데이터 실험 1 · 오류를 넣은 사본 (STEP 4)
`mylab/data.py`는 고치지 말고 `practice/try_messy.py`를 새로 만듭니다(QuantLab 폴더에서 실행되게 맨 위에서 상위 폴더를 `sys.path`에 넣습니다).
1. `data/prices/SPY.csv`를 `pd.read_csv(index_col=0, parse_dates=True)`로 읽고, `mylab`의 `clean`과 `window`로 2015-01-01 ~ 2026-12-02를 자릅니다.
2. 사본을 만듭니다: `sample(frac=1, random_state=1)`로 순서 섞기, 맨 앞 두 줄 한 번 더 붙이기, 2022-03-15 줄 지우기, 2020-03-16 종가 비우기.
3. 사본의 `check` 결과와 `clean` 뒤 `check` 결과를 출력합니다.
4. `engine.py`는 2단계에서 만드니 이번 실험만 정답 엔진 `quantlab.engine.run`을 비교용으로 빌려 씁니다(`from quantlab import engine`). sma 50일 · `cost=0.001` 최종 평가금액을 원본 · 섞인 사본 · 날짜순 정렬만 한 사본 · clean한 사본 네 가지로 출력합니다.
5. 인터넷에서 새로 받지 않습니다.

기대 출력:
```
check(사본)  rows 2998 · sorted False · duplicates 2 · missingClose 1 · nonPositive 0 · ok False
check(clean) rows 2995 · sorted True · duplicates 0 · missingClose 0 · nonPositive 0 · ok True
원본 16,547,634 · 섞인 사본 0 · 정렬만 15,760,348 · clean 16,547,634
```
마지막에 `practice/try_messy.py`에 `bfill` · `fillna` · `interpolate`가 없다는 것을 확인해 학습자에게 알려 줍니다.

### 데이터 실험 2 · 수정 종가와 받은 시각 (STEP 6)
1. `mylab/data.py`의 `download`가 `yfinance.download(..., auto_adjust=True)`로 수정 종가를 받는지 확인해 알려 줍니다.
2. `load("SPY")`가 돌려준 출처 정보(`ticker`, `source`, `fetchedAt`)를 보여 주고, `fetchedAt`과 "수정 종가(auto_adjust=True)" 한 줄을 `notes/rule.md` 아래에 덧붙입니다.
3. 데이터 이용 조건을 짧게 적습니다: Yahoo Finance 데이터는 개인 학습용, 받은 파일을 다시 공개하거나 넘기지 않음, `data/`는 내 컴퓨터에만 둠.
4. 학습자가 자기 CSV를 쓰려 하면 날짜 열을 `date`, 종가 열을 `close`로 맞추고, 수정 종가인지 원래 종가인지 확인합니다.

### 데이터 실험 3 · 다른 종목 점검 (STEP 7)
`mylab/data.py`로 학습자가 준 종목 코드(예: `^KS11`)의 주가를 `load`로 받아 `check` 결과를 보여 줍니다. `missingClose`나 `longGaps`가 0보다 크면 그 날짜 목록을 출력하고, `clean` 전후 `rows`를 비교합니다. 빈 종가를 어떤 값으로도 채우지 않고, `mylab/data.py`는 고치지 않습니다.
