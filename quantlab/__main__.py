# `python -m quantlab` 으로 실행하면 이 파일이 돕니다. 로컬 서버를 켜고, Ctrl+C로 끕니다.
import uvicorn

if __name__ == "__main__":
    # host="127.0.0.1": 내 컴퓨터에서만 접속할 수 있게 엽니다(같은 와이파이의 다른 기기에서도 열리지 않음)
    uvicorn.run("quantlab.api:app", host="127.0.0.1", port=8765)
