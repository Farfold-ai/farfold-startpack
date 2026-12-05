# 3단계 · 수수료 (KIT 05)

**목표** 매수·매도할 때마다 수수료를 빼고, 수수료를 0%–0.5% 다섯 가지로 바꿔 최종 평가금액이 얼마나 줄어드는지 봅니다.
매매가 잦은 전략일수록 수수료가 결과를 크게 바꿉니다.

**시간** 20분 · **고칠 파일** `mylab/engine.py` · **만들 파일** `mylab/research.py` · **테스트** `tests/test_03_fees.py`

## 만들 것

| 이름 | 하는 일 |
|---|---|
| `engine.run(..., cost=...)` | 포지션이 바뀐 날(매수일·매도일)에만 그날 수익률에서 `cost`를 뺍니다. `cost`는 매수·매도 각각에 붙는 비율(0.001 = 0.1%). 슬리피지까지 포함한 값으로 생각합니다 |
| `research.COSTS` | `[0.0, 0.0005, 0.001, 0.002, 0.005]` |
| `research.cost_grid(close, rule, params) -> list[dict]` | 수수료마다 `{"cost": c, **engine.summary(engine.run(...))}` |

## Claude Code에 붙여 넣기

```
steps/03-fees.md를 읽고 수수료를 engine.run에 반영하고 mylab/research.py에 cost_grid를 만들어 줘.
수수료가 매매한 날에만 빠지는지 설명해 주고, tests/test_03_fees.py를 돌려 줘.
그리고 SPY sma 50일로 cost_grid 결과를 수수료별 최종 평가금액 표로 보여 줘.
```

## 확인

- `tests/test_03_fees.py` → `2 passed`
- 수수료가 커질수록 최종 평가금액이 줄고, 매매 횟수는 그대로입니다.

## 생각해 볼 것

- sma 10일과 sma 200일은 매매 횟수가 얼마나 다를까요? 수수료 0.2%에서는 어느 쪽이 더 많이 깎일까요?
