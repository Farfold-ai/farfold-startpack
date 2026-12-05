"""STEP 7 · 백테스트 검증 (KIT 09–10) — mylab/research.py checks"""


def test_six_checks_pass_for_every_strategy(research, engine, prices):
    for rule, spec in engine.RULES.items():
        checks = research.checks(prices, rule, spec["params"], 0.001)
        assert len(checks) == 6
        for c in checks:
            assert set(c) >= {"name", "passed", "detail"}
            assert c["passed"] is True, (rule, c["name"], c["detail"])
