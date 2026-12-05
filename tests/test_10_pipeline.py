"""KIT 11 · 연구 파이프라인 — quantlab/pipeline.py (정답 코드만: QL_PKG=quantlab)"""
import json
import re

import numpy as np
import pandas as pd
import pytest

CFG = {"research_id": "T001", "question": "q", "hypothesis": "h", "symbol": "SPY",
       "start": "2021-01-04", "end": "2024-12-31", "initial_capital": 10_000_000, "cost": 0.001,
       "baseline": {"rule": "sma", "params": {"n": 50}}, "candidate": {"rule": "ema", "params": {"n": 50}},
       "judge": {"metric": "mdd_abs", "condition": "candidate < baseline"}, "validation": {"split": 2 / 3}}


def write(tmp_path, cfg=CFG):
    f = tmp_path / "cfg.json"
    f.write_text(json.dumps(cfg), encoding="utf-8")
    return f


def test_config_is_validated(pipeline, tmp_path):
    pipeline.read_config(write(tmp_path))
    for bad in ({k: v for k, v in CFG.items() if k != "judge"},
                {**CFG, "candidate": {"rule": "nope", "params": {}}},
                {**CFG, "judge": {"metric": "mdd", "condition": "candidate < baseline"}},
                {**CFG, "research_id": "../x"}):
        with pytest.raises(ValueError):
            pipeline.read_config(write(tmp_path, bad))


def test_ema_matches_spec(pipeline):
    close = pd.Series([10, 11, 12, 11, 10, 9, 10, 12, 13, 12.5], dtype=float)
    n = 3
    sig = pipeline.Registry(1).decide(close, "ema", {"n": n}).tolist()
    # 손으로 계산한 EMA: e_t = a*x_t + (1-a)*e_{t-1}, a = 2/(n+1), 첫 값은 첫 종가
    a, e, want = 2 / (n + 1), close.iloc[0], []
    for t, x in enumerate(close):
        e = x if t == 0 else a * x + (1 - a) * e
        want.append(int(t >= n - 1 and x > e))
    assert sig == want and sig[:n - 1] == [0] * (n - 1)


def test_judgment_uses_absolute_mdd(pipeline):
    base, cand = {"mdd": -0.22}, {"mdd": -0.25}       # 후보가 더 깊게 빠짐
    assert pipeline.judge(CFG, base, cand, 6)["verdict"] == "아니요"
    assert pipeline.judge(CFG, cand, base, 6)["verdict"] == "예"
    assert pipeline.judge(CFG, cand, base, 5)["verdict"] == "보류"


def test_run_writes_four_files_and_appends_log(pipeline, prices, tmp_path):
    cfg = write(tmp_path)
    r1 = pipeline.run_experiment(cfg, close=prices, reports_dir=tmp_path / "reports")
    out = tmp_path / "reports" / "T001"
    assert {p.name for p in out.iterdir()} == {"config.json", "results.json", "report.md", "run_log.jsonl"}
    assert r1["checksPassed"] == 6 and r1["run"]["backtests"] > 2
    pipeline.run_experiment(cfg, close=prices, reports_dir=tmp_path / "reports")
    lines = [json.loads(x) for x in (out / "run_log.jsonl").read_text(encoding="utf-8").splitlines()]
    assert [x["researchRun"] for x in lines] == [1, 2]
    for key in ("configSha256", "dataSha256", "codeVersion"):
        assert re.fullmatch(r"[0-9a-f]{64}", lines[1][key]), key
    # 같은 연구 번호로 설정을 바꾸면 덮어쓰지 않고 멈춥니다
    with pytest.raises(FileExistsError):
        pipeline.run_experiment(write(tmp_path, {**CFG, "cost": 0.002}), close=prices, reports_dir=tmp_path / "reports")


def test_fees_paid_is_not_more_than_cost_paid(pipeline, engine, prices):
    r = engine.run(prices, "sma", {"n": 50}, cost=0.001)
    fees = pipeline.fees_paid(r, prices, 0.001, 10_000_000)
    assert 0 < fees <= r["costPaid"] + 1
    assert pipeline.fees_paid(engine.run(prices, "sma", {"n": 50}, cost=0.0), prices, 0.0, 10_000_000) == 0


def test_engine_fees_paid_matches_pipeline(pipeline, engine, prices):
    """두 모듈의 실제 누적 거래 비용 정의가 같아야 합니다."""
    r = engine.run(prices, "sma", {"n": 50}, cost=0.001)
    assert r["feesPaid"] == round(pipeline.fees_paid(r, prices, 0.001, 10_000_000))
