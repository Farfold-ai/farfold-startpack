"""모의투자 일지 (KIT 12) — 최근 종가 기준 전략 신호를 적어 두고, 이후 주가로 따라가 봅니다.

로컬 파일 data/ledger.sqlite 하나에만 저장합니다. 증권사 연결·실제 주문·API 키는 없습니다.
"""
from __future__ import annotations

import json
import sqlite3
import time
from pathlib import Path

DB = Path(__file__).resolve().parent.parent / "data" / "ledger.sqlite"   # 일지 파일 위치


def _conn() -> sqlite3.Connection:
    """일지 파일을 열고, 표가 없으면 만듭니다. (DB는 함수 안에서 읽어서 테스트가 임시 파일로 바꿀 수 있습니다)"""
    DB.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(DB)
    c.execute("""create table if not exists entries (
        id integer primary key, created_at text, ticker text, rule text, params text, cost real,
        signal_date text, close real, exposure integer, note text)""")
    return c


def add(ticker: str, rule: str, params: dict, cost: float, signal_date: str, close: float, exposure: int,
        note: str = "") -> dict:
    """한 줄 기록: 어떤 종목에 어떤 전략이, 어느 날 종가 기준으로 보유(1)/현금(0) 신호를 냈는지."""
    with _conn() as c:   # with 블록이 끝나면 자동으로 저장(commit)합니다
        # ? 자리에 값을 따로 넘기면 입력값이 SQL 문으로 해석되지 않아 안전합니다
        cur = c.execute("insert into entries(created_at,ticker,rule,params,cost,signal_date,close,exposure,note) "
                        "values(?,?,?,?,?,?,?,?,?)",
                        (time.strftime("%Y-%m-%d %H:%M"), ticker, rule, json.dumps(params), cost, signal_date, close,
                         int(exposure), note[:200]))
        return {"id": cur.lastrowid}


def entries(limit: int = 200) -> list[dict]:
    """최근 기록부터 돌려줍니다. params는 JSON 문자열로 저장했으니 다시 dict로 바꿉니다."""
    with _conn() as c:
        c.row_factory = sqlite3.Row   # 열 이름으로 값을 꺼낼 수 있게
        rows = c.execute("select * from entries order by id desc limit ?", (limit,)).fetchall()
    return [dict(r, params=json.loads(r["params"])) for r in rows]


def remove(entry_id: int) -> None:
    """기록 한 줄을 지웁니다."""
    with _conn() as c:
        c.execute("delete from entries where id = ?", (entry_id,))
