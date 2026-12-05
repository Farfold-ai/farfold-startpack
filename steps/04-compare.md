# 4단계 · 전략 비교 (KIT 06)

**목표** 종목·기간·수수료는 그대로 두고 이평선 기간만 바꿔 여러 설정을 나란히 비교합니다.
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
