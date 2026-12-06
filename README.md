# FARFOLD QuantLab Starter Pack

종목 코드를 넣으면 Yahoo Finance에서 주가를 받아 백테스트를 실행하고,
거래 비용·전략 비교·표본 외 검증·손실 한도·모의투자 일지까지 한 화면에서 보는 프로그램 **QuantLab**을
Claude Code와 함께 **아홉 단계로 직접 만듭니다.**

- 대상: 파이썬을 처음 써 보는 주식 투자자도 따라올 수 있게 썼습니다.
- 시간: KIT마다 실습 35분–1시간, 12개 KIT 전체 9–14시간
- 필요한 것: Python 3.10 이상, [Claude Code](https://docs.claude.com/en/docs/claude-code/overview) 또는 Codex, 인터넷(주가를 받을 때만)
- API 키·증권 계좌는 필요 없습니다. 실제 주문은 나가지 않고, 모든 데이터는 로컬에만 저장됩니다.

## 시작하기

1. 이 저장소를 내려받습니다. GitHub 화면의 초록색 **Code** 버튼 → **Download ZIP**으로 받아 풀거나, git을 쓴다면 `git clone`으로 받습니다.
2. 터미널에서 이 폴더로 이동한 뒤 Claude Code를 엽니다. ZIP으로 받았다면 폴더 이름이 `farfold-startpack-main`입니다.

   ```
   cd farfold-startpack
   claude
   ```

3. Claude Code에 이렇게 입력합니다.

   ```
   steps/00-setup.md를 읽고 환경 준비를 같이 해 줘.
   ```

4. 이후에는 단계마다 `steps/` 문서의 **"Claude Code에 붙여 넣기"** 블록을 그대로 붙여 넣습니다.

## 단계

| 단계 | 문서 | 만드는 것 | FARFOLD 킷 |
|---|---|---|---|
| 0 | `steps/00-setup.md` | 가상환경·패키지, 완성본 미리 실행 | — |
| 1 | `steps/01-data.md` | 주가 받기·점검·정리 `mylab/data.py` | KIT 02 |
| 2 | `steps/02-strategy.md` | 매매 신호와 백테스트 결과 `mylab/engine.py` | KIT 03–04 |
| 3 | `steps/03-fees.md` | 수수료 반영과 수수료별 비교 | KIT 05 |
| 4 | `steps/04-compare.md` | 기간만 바꾼 전략 비교 `mylab/research.py` | KIT 06 |
| 5 | `steps/05-out-of-sample.md` | 학습 구간·검증 구간 나눠 확인 | KIT 07 |
| 6 | `steps/06-loss-limit.md` | 고점 대비 손실 한도 | KIT 08 |
| 7 | `steps/07-checks.md` | 결과를 믿기 전 검사 6개 | KIT 09–10 |
| 8 | `steps/08-journal.md` | 모의투자 일지 `mylab/ledger.py` | KIT 12 |
| 9 | `steps/09-app.md` | 화면 연결 `mylab/api.py` + `web/` | — |
| — | `steps/07-checks.md` 맨 아래 | 설정 파일 하나로 도는 연구 파이프라인 `quantlab/pipeline.py` | KIT 11 |

단계마다 테스트가 있습니다. 통과하면 다음 단계로 넘어갑니다.

```
# macOS · Linux
.venv/bin/python -m pytest tests/test_01_data.py -q

# Windows
.venv\Scripts\python -m pytest tests\test_01_data.py -q
```

## 폴더

```
steps/      단계별 안내
mylab/      내가 만드는 코드 (0단계에서 생깁니다)
quantlab/   완성 정답 코드 (한국어 주석으로 줄마다 설명) — 막혔을 때 열어 보세요
web/        완성 화면 (9단계에서 연결)
tests/      단계별 테스트 (기본으로 mylab/을 검사)
experiments/ 연구 설정 파일 (내가 씀, 예: R001.json)
reports/    연구 파이프라인이 만드는 보고서 (다시 만들 수 있어 .gitignore)
CLAUDE.md   Claude Code가 읽는 진행 규칙
AGENTS.md   Codex가 읽는 같은 규칙 (CLAUDE.md와 내용이 같습니다)
```

완성본을 먼저 보고 싶으면 0단계에서 `python -m quantlab`으로 실행하고 브라우저에서 http://127.0.0.1:8765 를 엽니다.

## 알아 둘 것

- 교육용 백테스트 도구입니다. 실제 성과가 아니며 투자 권유가 아닙니다. 과거 백테스트 결과는 미래 수익을 보장하지 않습니다.
- 다루는 전략은 롱 온리(매수 후 보유 또는 현금)입니다. 공매도·레버리지·실제 주문·자동매매는 다루지 않습니다.
- 주가는 [yfinance](https://github.com/ranaroussi/yfinance)(Apache-2.0)로 Yahoo Finance에서 받습니다. Yahoo Finance 데이터는 개인 학습용으로만 쓰고 다시 배포하지 마세요.

## 라이선스

이 교재의 코드와 문서는 [MIT 라이선스](LICENSE)입니다. 자유롭게 고쳐 쓰고 나눌 수 있습니다. 주가 데이터는 이 라이선스에 포함되지 않습니다.
