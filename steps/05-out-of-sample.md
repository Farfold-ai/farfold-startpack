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
