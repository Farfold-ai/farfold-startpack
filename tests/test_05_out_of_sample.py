"""STEP 5 · 아웃오브샘플 검증 (KIT 07) — mylab/research.py out_of_sample"""


def test_split_and_pick(research, prices):
    o = research.out_of_sample(prices, "sma", 0.001)
    cut = len(prices) * 2 // 3
    assert o["inDays"] == cut and o["outDays"] == len(prices) - cut
    assert o["splitDate"] == prices.index[cut].strftime("%Y-%m-%d")
    ins = [r["in"]["end"] for r in o["rows"]]
    assert o["picked"] == ins.index(max(ins))  # picked on the training part only


def test_test_part_does_not_change_the_pick(research, prices):
    later = prices.copy()
    later.iloc[len(prices) * 2 // 3:] *= 0.5
    a, b = research.out_of_sample(prices, "sma", 0.001), research.out_of_sample(later, "sma", 0.001)
    assert a["picked"] == b["picked"]
