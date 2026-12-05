# 9단계 · 화면 연결

**목표** 지금까지 만든 `mylab/`을 FastAPI 서버로 감싸 `web/` 화면에 연결합니다. 끝나면 완성본과 같은 화면이 내 코드로 돌아갑니다.

**시간** 20–30분 · **만들 파일** `mylab/api.py`, `mylab/__main__.py` · **테스트** `tests/test_09_app.py`

## 만들 것

`web/app.js`가 부르는 주소를 그대로 만듭니다.

| 주소 | 하는 일 |
|---|---|
| `GET /` | `web/index.html` |
| `/static/*` | `web/` 폴더 파일 |
| `GET /api/meta` | `{"rules": engine.RULES, "costs": research.COSTS}` |
| `POST /api/run` | 입력 `ticker, start, end, rule, params, cost, limit, refresh` → `source, check, rule, params, cost, period, result, costs, compare, oos, limit, checks, today` |
| `GET·POST /api/ledger`, `DELETE /api/ledger/{id}` | 모의투자 일지 목록·기록·삭제. 목록에는 최근 종가와 이후 수익률을 붙입니다 |

잘못된 입력(종목 코드 형식, 없는 전략, 기간 1–400일 밖, 거래일 60일 미만)은 **400과 한국어 메시지**로 돌려줍니다. 서버는 `127.0.0.1`(내 컴퓨터)에서만 엽니다.

## Claude Code에 붙여 넣기

```
steps/09-app.md를 읽고 mylab/api.py와 mylab/__main__.py를 만들어 줘.
web/app.js를 읽어서 각 화면 섹션이 /api/run 응답의 어떤 키를 쓰는지 먼저 표로 정리해 주고, 그 키에 맞춰 만들어 줘.
이번 단계는 quantlab/api.py를 참고해도 돼. 다만 복사하지 말고, 내 mylab 함수 이름에 맞게 다시 써 줘.
tests/test_09_app.py를 돌린 다음, python -m mylab으로 서버를 켜고 접속 주소를 알려 줘.
```

## 확인

- `tests/test_09_app.py` → `2 passed`
- 전체 테스트 `pytest -q` → `20 passed, 14 skipped` (skipped는 정답 코드 전용 KIT 07 검증 기능 테스트)
- 브라우저 http://127.0.0.1:8765 에서 `SPY`로 백테스트를 실행하면 모든 섹션이 채워집니다.

## 다 만들었다면

- 다른 종목(`005930.KS`, `QQQ`)과 다른 전략(골든크로스, 모멘텀)으로 결과를 비교해 보세요.
- 새 전략을 하나 추가해 보세요. `engine.RULES`·`engine.decide`·`research.candidates` 세 곳에 한 줄씩 넣고 7단계 검사 6개를 통과하는지 확인하면 됩니다.
