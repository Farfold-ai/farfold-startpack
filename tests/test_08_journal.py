"""STEP 8 · 모의투자 일지 (KIT 12) — mylab/ledger.py (stored locally in SQLite)"""


def test_add_list_remove(ledger):
    assert ledger.entries() == []
    a = ledger.add("SPY", "sma", {"n": 50}, 0.001, "2026-12-02", 738.86, 0)
    b = ledger.add("AAPL", "cross", {"fast": 20, "slow": 100}, 0.001, "2026-12-02", 200.0, 1, note="첫 기록")
    rows = ledger.entries()
    assert [r["id"] for r in rows] == [b["id"], a["id"]]  # newest first
    assert rows[0]["params"] == {"fast": 20, "slow": 100} and rows[0]["exposure"] == 1 and rows[0]["note"] == "첫 기록"
    ledger.remove(a["id"])
    assert [r["ticker"] for r in ledger.entries()] == ["AAPL"]
