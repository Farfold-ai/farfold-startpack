# 6단계 · 고점 대비 손실 한도 (KIT 08)

**목표** 평가금액이 고점 대비 일정 비율(예: −10%) 빠지면 전량 매도하고 관망하다가, 전략에서 **새 매수 신호**가 나오면 다시 매수하는 규칙을 더합니다. 한도가 MDD와 최종 평가금액을 어떻게 바꾸는지 비교합니다.

**시간** 30분 · **고칠 파일** `mylab/research.py` · **테스트** `tests/test_06_loss_limit.py`

## 만들 것

`drawdown_limit(close, rule, params, cost, limit) -> dict`

- 하루씩 반복문으로 평가금액과 고점을 따라갑니다. `평가금액 / 고점 − 1 ≤ limit`이 되면 그날 날짜를 `hits`에 적고, 다음 날부터 현금으로 관망합니다.
- 관망 중에 전략 신호가 0에서 1로 바뀌면(새 매수 신호) 다시 매수하고, 고점을 그 시점 평가금액으로 새로 잡습니다.
- 한도에 닿은 날 전략도 이미 매도 신호(0)를 냈다면 `alreadyOut`을 1 늘립니다. 이 경우 한도가 결과를 바꾸지 않습니다.
- 마지막에 만든 포지션을 `engine.run(..., exposure=...)`에 넘겨 결과표를 만듭니다(`run`이 하루 미루므로 하루 앞당겨 넘깁니다).
- 반환: `limit`, `hits`(날짜 문자열 목록), `alreadyOut`, `net`, 그리고 `engine.summary`의 키들.

## Claude Code에 붙여 넣기

```
steps/06-loss-limit.md를 읽고 research.py에 drawdown_limit을 추가해 줘.
반복문 한 줄씩 무엇을 하는지 한국어 주석으로 달아 주고, tests/test_06_loss_limit.py를 돌려 줘.
SPY sma 50일로 한도 -5%, -10%, -20%일 때 한도 도달 횟수·MDD·최종 평가금액을 한도 없을 때와 비교해 줘.
```

## 확인

- `tests/test_06_loss_limit.py` → `2 passed`

## 생각해 볼 것

- 한도에 여러 번 닿았는데 결과가 한도 없을 때와 똑같다면 버그일까요? `alreadyOut`을 보세요.
- 한도를 너무 좁게 잡으면(−5%) 매도 후 반등을 자주 놓칩니다. 결과에서 확인해 보세요.

## KIT 08 실습 안내 (Claude Code가 따라 하는 세부 지침)

학습자는 웹 레슨의 자연어 지시문만 붙여 넣습니다. 아래는 그 지시문이 가리키는 절차입니다.
공통: 이미 만든 `mylab/` 파일은 새로 만들지 말고 이어서 고칩니다. 실험은 `practice/` 아래에서만 하고 `tests/`와 `quantlab/`은 고치지 않습니다.
명령은 가상환경 python으로 실행합니다(macOS·Linux `.venv/bin/python`, Windows `.venv\Scripts\python`). 여러 줄 명령은 맨 앞 python 경로만 바꿉니다.
'연구 노트'는 `notes/trials.md`입니다. 표는 설정 순서 그대로 두고 정렬하거나 '최고'·'추천' 같은 평가 문구를 붙이지 않습니다. 결과를 학습자에게 보여 줄 때는 코드 이름 대신 하는 일을 쉬운 말로 설명합니다.

한도 숫자(−5%, −10%, −20%)는 예시 값이며 권장값이 아닙니다. 결과를 보고 한도를 고르지 않습니다.

### 준비 확인 (STEP 1)
```
# macOS · Linux
.venv/bin/python -m pytest tests/test_05_out_of_sample.py -q
# Windows
.venv\Scripts\python -m pytest tests\test_05_out_of_sample.py -q
```
마지막 줄 `2 passed`면 됩니다. SPY 파일은 KIT 07에서 쓴 `data/prices/SPY.csv`를 그대로 씁니다.

### 6단계 만들기 (STEP 3)
1. 이 문서의 "만들 것"대로 `research.py`에 `drawdown_limit`을 추가합니다.
2. 반복문 한 줄씩 무엇을 하는지 한국어 주석으로 답니다.
3. `tests/test_06_loss_limit.py`를 돌립니다 → `2 passed`.
   ```
   # macOS · Linux
   .venv/bin/python -m pytest tests/test_06_loss_limit.py -q
   # Windows
   .venv\Scripts\python -m pytest tests\test_06_loss_limit.py -q
   ```
4. SPY sma 50일로 한도 -5%, -10%, -20%일 때 한도 도달 횟수·MDD·최종 평가금액을 한도 없을 때와 비교합니다.
- `test_limit_shape`는 테스트용 가상 종가에서 한도 -5%로 돌려 반환 모양(limit, hits, alreadyOut, net 길이)을 봅니다. hits가 비었다고 멈추면 `eq / peak - 1 <= limit`으로 비교하는지 봅니다(limit은 -0.05처럼 음수).
- `test_same_result_when_strategy_already_sells`는 하루 -15% 떨어지는 종가에서 한도 -10%에 한 번 닿아도 결과가 한도 없을 때와 같은지 봅니다. 멈추면 `want`가 `decided[t - 1]`인지, exposure를 `np.roll(out, -1)`로 하루 앞당겨 넘기는지 봅니다.

### 적용 시점 설명 (STEP 4)
코드는 고치지 않고 두 곳을 찾아 설명합니다.
1. `want = decided[t - 1]` — 이 함수의 shift(1)입니다. 어제 종가로 낸 신호로 오늘 보유를 정합니다. 한도 판정도 오늘 종가 기준 평가금액으로 하고 blocked를 켜며, 실제 매도는 다음 날 held가 0이 되면서 일어납니다.
2. `exposure = pd.Series(np.roll(out, -1), ...)`와 `exposure.iloc[-1] = out[-1]` — engine.run이 받은 신호를 하루 미뤄 쓰므로 하루 앞당겨 넘겨야 out과 같은 포지션으로 계산됩니다. 마지막 날은 앞당길 다음 날이 없어 out[-1]을 그대로 둡니다.

### 실험 A · 한도 세 가지 비교 (STEP 5)
QuantLab 폴더 안 `practice/run_limit.py`로 아래 코드를 저장하고 QuantLab 폴더에서 실행합니다. 1단계에서 받아 둔 SPY 파일을 읽습니다(다시 받지 않음).
```python
# 6단계 확인: SPY 50일 이평선 전략에 손실 한도 세 개를 걸어 한도 없을 때와 나란히 봅니다
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))   # practice/의 한 단계 위(QuantLab 폴더)에서 mylab을 찾습니다
import pandas as pd
from mylab import data, engine, research

raw = pd.read_csv("data/prices/SPY.csv", index_col=0, parse_dates=True)   # 1단계에서 받아 둔 파일(다시 받지 않음)
close = data.window(data.clean(raw), "2015-01-01", "2026-12-02")["close"]
p = {"n": 50}
base = engine.summary(engine.run(close, "sma", p, cost=0.001))
t = base["table"]["after"]
print(f"한도 없음  도달  -  같은 날 매도  -  최종 {t['end']:>11,}원  MDD {t['mdd']:.2%}  매매 {base['switches']}번")
for limit in (-0.05, -0.10, -0.20):
    r = research.drawdown_limit(close, "sma", p, 0.001, limit)
    t = r["table"]["after"]
    print(f"한도 {limit:>4.0%}  도달 {len(r['hits']):>2}  같은 날 매도 {r['alreadyOut']:>2}  최종 {t['end']:>11,}원  MDD {t['mdd']:.2%}  매매 {r['switches']}번")
```
```
# macOS · Linux
.venv/bin/python -X utf8 practice/run_limit.py
# Windows
.venv\Scripts\python -X utf8 practice/run_limit.py
```
- 네 줄이 모두 나와야 하고, '같은 날 매도'는 '도달'보다 클 수 없습니다.
- 2026-12-03 받은 파일이라면 한도 -10% 줄이 한도 없음 줄과 금액·MDD·매매 횟수까지 같습니다.

### 실험 B · 반복문 오류 네 가지 (STEP 8)
아래 줄 이름은 정답 코드 기준이니, 학습자 코드에서 같은 일을 하는 줄을 찾아 바꿉니다.
1. `mylab/`는 고치지 말고 mylab 폴더를 복사해 `practice/lab_mut/`를 만듭니다. `practice/run_limit.py`도 복사해 `practice/run_limit_mut.py`를 만들고, data·engine·research를 `practice.lab_mut`에서 불러오게 import 줄만 바꿉니다.
2. `practice/lab_mut/research.py`의 `drawdown_limit`에서 아래 네 가지를 한 번에 하나씩만 바꿉니다. 바꿀 때마다 `QL_PKG=practice.lab_mut`로 `tests/test_06_loss_limit.py`를 돌리고(Windows PowerShell은 `$env:QL_PKG="practice.lab_mut"`, 끝나면 `Remove-Item Env:QL_PKG`), `practice/run_limit_mut.py`를 실행해 결과를 그대로 보여 줍니다. 다음 것으로 넘어가기 전에 그 줄을 원래대로 되돌립니다.
   1. `want = decided[t - 1]` → `want = decided[t]` (테스트 `test_same_result_when_strategy_already_sells` 실패, SPY 한도 -10% 최종 232,383,509원)
   2. exposure를 `np.roll(out, -1)`로 앞당기지 않고 `pd.Series(out, index=close.index)` 그대로 넘기기 (같은 테스트 실패, 한도 -10% 최종 16,734,749원)
   3. 관망을 푸는 조건에서 `decided[t - 2 if t >= 2 else 0] == 0` 빼기 (테스트 통과, 한도 -5%가 28번 닿고도 결과가 한도 없을 때와 같음)
   4. 관망을 풀 때 `peak = eq`로 고점을 새로 잡는 부분 빼기, `blocked = False`만 남기기 (테스트 통과, 한도 -10%가 96번 닿고 최종 8,345,008원)
3. `mylab/`와 `practice/run_limit.py`는 고치지 않습니다.
4. 마지막으로 학습자의 `mylab/research.py`에 네 가지 실수가 없는지(어제 신호 사용, 하루 앞당겨 넘김, 새 매수 신호 조건, 다시 살 때 고점 새로 잡기) 줄을 짚어 확인합니다.

### 실험 C · 다른 전략에 한도 적용 (STEP 9)
1. `practice/run_limit.py`를 고치지 말고 복사해 `practice/run_limit_rules.py`를 만듭니다.
2. SPY로 cross(20, 100)와 momentum(120)에 한도 -5%, -10%, -20%를 걸어 한도 도달 횟수·alreadyOut·최종 평가금액·MDD를 한도 없을 때와 나란히 표로 보여 줍니다.
3. MDD가 한도 없을 때보다 깊어진 줄이 있으면 한도에 닿은 날짜와 다시 산 날짜를 같이 알려 줍니다.
4. `research.py`는 고치지 않습니다. 돌린 전략과 한도를 `notes/trials.md`에 한 줄씩 적습니다.
