# 0단계 · 환경 준비와 완성본 미리 보기

**목표** 파이썬 가상환경을 만들고 패키지를 설치한 뒤, 완성된 QuantLab을 먼저 실행해 봅니다. 앞으로 9단계에 걸쳐 똑같은 프로그램을 `mylab/` 폴더에 직접 만듭니다.

**시간** 15분

## Claude Code에 붙여 넣기

```
CLAUDE.md의 "환경 준비" 순서대로 이 폴더에 파이썬 가상환경을 만들고 requirements.txt를 설치해 줘.
설치가 끝나면 정답 코드 테스트를 돌려서 20개가 모두 통과하는지 보여 주고,
mylab/__init__.py 빈 파일을 만들어 줘.
```

## 확인

- 테스트 결과 마지막 줄이 `20 passed`입니다.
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
