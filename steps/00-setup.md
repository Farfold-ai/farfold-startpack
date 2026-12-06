# 0단계 · 환경 준비와 완성본 미리 보기

**목표** 파이썬 가상환경을 만들고 패키지를 설치한 뒤, 완성된 QuantLab을 먼저 실행해 봅니다. 앞으로 9단계에 걸쳐 똑같은 프로그램을 `mylab/` 폴더에 직접 만듭니다.

**시간** 15분

## Claude Code에 붙여 넣기

```
CLAUDE.md의 "환경 준비" 순서대로 이 폴더에 파이썬 가상환경을 만들고 requirements.txt를 설치해 줘.
설치가 끝나면 정답 코드 테스트를 돌려서 52개가 모두 통과하는지 보여 주고,
mylab/__init__.py 빈 파일을 만들어 줘.
```

## 확인

- 테스트 결과 마지막 줄이 `52 passed`입니다.
- 폴더에 `.venv/`와 `mylab/__init__.py`가 생겼습니다.

## 완성본 미리 실행 (선택)

```
# macOS · Linux
.venv/bin/python -m quantlab
# Windows
.venv\Scripts\python -m quantlab
```

브라우저에서 http://127.0.0.1:8765 를 열고 `SPY`로 백테스트를 실행해 봅니다. 터미널에서 `Ctrl+C`로 끕니다.
이 화면의 숫자 하나하나를 앞으로 직접 계산하게 됩니다.

## 막히면

- `python`을 찾을 수 없다고 나오면 python.org에서 3.10 이상을 설치합니다. Windows는 설치 화면에서 **Add python.exe to PATH**를 켭니다.
- 설치가 느리거나 실패하면 Claude Code에 오류 메시지를 그대로 붙여 넣고 "이 오류 해결해 줘"라고 합니다.

## KIT 01 실습 안내 (Claude Code가 따라 하는 세부 지침)

학습자는 웹 레슨의 자연어 지시문만 붙여 넣습니다. 아래는 그 지시문이 가리키는 정확한 절차입니다.
KIT 01은 코드를 쓰지 않습니다. `mylab/`에 `.py` 파일을 만들지 않고, 인터넷에서 주가를 받지 않습니다.

### 폴더 구성 (학습자에게 필요할 때만 설명)
- `mylab/`: QuantLab 테스트가 검사하는 코드만 둡니다(`data.py` · `engine.py` · `research.py` · `ledger.py`).
- `notes/`: 기록을 둡니다. 규칙 카드 `notes/rule.md`, 시도 기록 `notes/trials.md`, 연구 폴더 `notes/R001-…/`.
- `practice/`: 킷마다 실습용으로 만드는 스크립트와 `mylab` 사본(예: `practice/run_oos.py`, `practice/lab_noshift/`)을 둡니다.
- `notes/`와 `practice/`는 처음 쓰는 STEP에서 만듭니다. `mylab/`에 글 파일이나 실험용 사본을 섞지 않습니다.

### 폴더 확인 (STEP 1)
1. 현재 폴더에 `CLAUDE.md`와 `steps/00-setup.md`가 있는지 확인합니다. 폴더 이름은 받은 방법에 따라 `farfold-startpack` 또는 `farfold-startpack-main`이고, 이름은 맞지 않아도 됩니다.
2. `ls steps`로 `00-setup.md`부터 `09-app.md`까지 열 개 파일이 있는지 봅니다(Windows PowerShell에서도 `ls`가 됩니다).
3. 아무것도 설치하거나 만들지 않고, 맞으면 "QuantLab 실습 폴더가 맞고 가이드 10개가 있다"고만 알려 줍니다. 아니면 GitHub에서 받은 Starter Pack 폴더(ZIP으로 받았다면 압축을 푼 `farfold-startpack-main`)를 열도록 안내합니다.

### 규칙 카드 안내 (STEP 6)
학습자가 준 아이디어 문장으로 다음을 합니다.
1. 이 문장을 규칙 카드로 바꿔 `notes/rule.md`로 저장합니다. 코드는 쓰지 않습니다.
2. 네 칸을 채웁니다. 대상: 종목 코드 / 조건: 기간과 숫자 / 주기: 언제 확인하나 / 보유: 1 = 보유, 0 = 현금, 언제부터 적용하나.
3. 신호를 정하는 시점과 보유를 시작하는 시점은 서로 다른 줄에 적습니다. 당일 종가로 정하는 신호라면 보유는 다음 거래일부터입니다.
4. 수수료 가정은 "매수 · 매도 한 번마다 0.1%"로 적습니다.
5. 이 규칙이 `quantlab/engine.py`의 `RULES`(`sma` · `cross` · `momentum`) 가운데 어느 것과 같은지, 다르면 무엇이 다른지 한 줄로 적습니다. `quantlab/` 파일은 고치지 않습니다. 학습자에게는 이동평균 돌파 · 골든크로스 · 모멘텀이라는 이름으로 말합니다.
6. 숫자가 없는 말(많이, 적당히, 분위기 등)은 목록으로 보여 주고, 조건에 쓸 숫자가 비어 있으면 고르지 말고 학습자에게 묻습니다.
7. 주문 · 증권사 연결 코드나 특정 종목을 사고팔라는 말은 쓰지 않습니다.

완료 조건: `notes/rule.md`에 네 칸이 모두 있고 조건에 기간과 숫자가 함께 있다. 신호 시점과 보유 시점이 서로 다른 줄에 있다. QuantLab 세 규칙과의 비교 한 줄이 있다. `mylab/`에 `.py` 파일을 만들지 않았다.
