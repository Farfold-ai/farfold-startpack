"""STEP 4 · 전략 비교 (KIT 06) — mylab/research.py compare"""


def test_compare_windows(research, prices):
    rows = research.compare(prices, "sma", 0.001)
    assert [r["params"] for r in rows] == [{"n": n} for n in (10, 20, 50, 100, 200)]
    assert all(len(r["net"]) == len(prices) and "table" in r for r in rows)
    cross = research.compare(prices, "cross", 0.001)
    assert [r["params"] for r in cross] == [{"fast": 10, "slow": 50}, {"fast": 20, "slow": 100}, {"fast": 50, "slow": 200}]
