"""QuantLab 로컬 서버 — 지금까지 만든 계산을 웹 화면(web/)에 연결합니다.

실행: python -m quantlab → 브라우저에서 http://127.0.0.1:8765
127.0.0.1(내 컴퓨터)에서만 열리고, 주문은 어디로도 나가지 않습니다.
"""
from __future__ import annotations

from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from . import data, engine, ledger, research

WEB = Path(__file__).resolve().parent.parent / "web"                 # 화면 파일(index.html, app.js, app.css) 폴더
app = FastAPI(title="QuantLab", docs_url=None, redoc_url=None)
app.mount("/static", StaticFiles(directory=WEB), name="static")      # /static/app.js 같은 요청에 web/ 파일을 그대로 보냅니다


# 화면에서 보내는 입력. Field(ge=…, le=…)로 허용 범위를 정해 두면 범위 밖 값은 FastAPI가 알아서 거절합니다.
class RunReq(BaseModel):
    ticker: str = "AAPL"
    start: str | None = "2015-01-01"
    end: str | None = None                                  # 비우면 최근까지
    rule: str = "sma"
    params: dict = Field(default_factory=dict)              # 비우면 전략 기본값
    cost: float = Field(0.001, ge=0, le=0.05)               # 수수료 0%–5%
    limit: float = Field(-0.10, ge=-0.9, le=-0.01)          # 손실 한도 -1%–-90%
    refresh: bool = False                                   # True면 저장된 주가 대신 새로 받기


class LedgerReq(BaseModel):
    ticker: str
    rule: str = "sma"
    params: dict = Field(default_factory=dict)
    cost: float = Field(0.001, ge=0, le=0.05)
    note: str = ""


def _prices(ticker: str, start, end, refresh=False):
    """주가를 불러와 점검·정리·기간 자르기까지. 문제가 있으면 화면에 보여 줄 한국어 메시지로 바꿉니다."""
    try:
        raw, src = data.load(ticker, refresh=refresh)
    except (ValueError, LookupError) as e:          # 종목 코드 형식이 틀렸거나 Yahoo에 없는 종목 → 400(입력 오류)
        raise HTTPException(400, str(e))
    except Exception as e:                          # 인터넷 끊김·Yahoo 장애 → 502(바깥 서비스 오류)
        raise HTTPException(502, f"가격을 받지 못했어요: {e}")
    report = data.check(raw)                        # 정리하기 전 원본 상태를 기록해 둡니다
    try:
        df = data.window(data.clean(raw), start, end)
    except ValueError as e:                         # 기간이 60거래일보다 짧음
        raise HTTPException(400, str(e))
    return df, src, report


def _params(rule: str, params: dict) -> dict:
    """전략 이름과 설정값을 확인하고, 빠진 값은 기본값으로 채웁니다."""
    if rule not in engine.RULES:
        raise HTTPException(400, f"전략은 {', '.join(engine.RULES)} 중 하나예요")
    # 기본값 위에 사용자가 보낸 값을 덮어씁니다. 모르는 키는 버리고, 숫자는 정수로 바꿉니다
    p = {**engine.RULES[rule]["params"], **{k: int(v) for k, v in params.items() if k in engine.RULES[rule]["params"]}}
    if any(v < 1 or v > 400 for v in p.values()):
        raise HTTPException(400, "기간은 1–400일 사이로 정해 주세요")
    return p


@app.get("/")
def index():
    return FileResponse(WEB / "index.html")


@app.get("/api/meta")
def meta():
    """화면이 처음 열릴 때 전략 목록과 수수료 선택지를 받아 갑니다."""
    return {"rules": engine.RULES, "costs": research.COSTS}


@app.post("/api/run")
def run(req: RunReq):
    """백테스트 실행 버튼 한 번에 화면의 모든 섹션 결과를 한꺼번에 계산해 돌려줍니다."""
    p = _params(req.rule, req.params)
    df, src, report = _prices(req.ticker, req.start, req.end, req.refresh)
    close = df["close"]
    main = engine.run(close, req.rule, p, cost=req.cost)
    return {
        "source": src, "check": report, "rule": req.rule, "params": p, "cost": req.cost,
        "period": {"first": df.index[0].strftime("%Y-%m-%d"), "last": df.index[-1].strftime("%Y-%m-%d")},
        "result": main,                                                        # 주가·보유 구간, 백테스트 결과
        "costs": research.cost_grid(close, req.rule, p),                       # 수수료
        "compare": research.compare(close, req.rule, req.cost),                # 전략 비교
        "oos": research.out_of_sample(close, req.rule, req.cost),              # 아웃오브샘플 검증
        "limit": research.drawdown_limit(close, req.rule, p, req.cost, req.limit),   # 손실 한도
        "checks": research.checks(close, req.rule, p, req.cost),               # 백테스트 검증
        "today": {"date": df.index[-1].strftime("%Y-%m-%d"), "close": float(close.iloc[-1]),
                  "decided": int(engine.decide(close, req.rule, p).iloc[-1])},  # 최근 종가 기준 신호
    }


@app.get("/api/ledger")
def ledger_list():
    """모의투자 일지 목록. 줄마다 최근 종가와 기록 이후 수익률을 붙입니다."""
    rows = ledger.entries()
    for r in rows:
        try:
            df, _ = data.load(r["ticker"])
            last = float(df["close"].iloc[-1])
            r["lastClose"], r["lastDate"] = last, df.index[-1].strftime("%Y-%m-%d")
            # 보유 신호였으면 기록일 종가 대비 수익률, 현금 신호였으면 0%
            r["change"] = round(last / r["close"] - 1, 5) if r["exposure"] else 0.0
        except Exception:
            r["lastClose"] = None     # 주가를 못 받아도 목록은 보여 줍니다
    return rows


@app.post("/api/ledger")
def ledger_add(req: LedgerReq):
    """지금 신호 기록하기: 최근 종가 기준 전략 신호를 계산해 일지에 한 줄 적습니다."""
    p = _params(req.rule, req.params)
    df, _, _ = _prices(req.ticker, None, None)
    close = df["close"]
    dec = int(engine.decide(close, req.rule, p).iloc[-1])
    return ledger.add(data.valid_ticker(req.ticker), req.rule, p, req.cost, df.index[-1].strftime("%Y-%m-%d"),
                      float(close.iloc[-1]), dec, req.note)


@app.delete("/api/ledger/{entry_id}")
def ledger_remove(entry_id: int):
    ledger.remove(entry_id)
    return {"ok": True}
