"""연구 파이프라인 — 투자 아이디어 하나(설정 파일)를 넣으면 연구 한 바퀴를 실행하고 보고서를 남깁니다 (KIT 11).

    python -m quantlab.pipeline --config experiments/R001.json
    python -m quantlab.pipeline --config experiments/R001.json --data-csv data/prices/SPY.csv   # 받아 둔 파일로 고정

한 프로그램 안의 평범한 함수 여섯 개가 차례로 돕니다(여러 AI가 따로 일하는 구조가 아닙니다).
  1 연구 설계(read_config)   설정 파일을 읽고 빈칸·오타를 막습니다. 판정 기준도 여기서 미리 고정됩니다.
  2 전략 준비(Registry)      기준 전략·후보 전략이 등록돼 있는지 봅니다. ema는 이 파일에만 등록합니다.
  3 백테스트(engine.run)     같은 기간·수수료·투자금으로 두 전략을 돌립니다.
  4 검증(research)           설정 비교 · 아웃오브샘플 · 검사 6개.
  5 보고서(write_report)     reports/<연구 번호>/ 에 파일 네 개를 씁니다.
  6 판정                     설정 파일의 규칙대로 예/아니요/보류만 기계적으로 적습니다. 믿을지는 사람이 정합니다.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import time
from contextlib import contextmanager
from pathlib import Path

import pandas as pd

from . import data, engine, research

ROOT = Path(__file__).resolve().parent.parent
REPORTS = ROOT / "reports"
CODE_FILES = [Path(engine.__file__), Path(research.__file__), Path(__file__)]   # 코드 버전 지문에 넣는 파일
DEFAULT_START = 10_000_000

REQUIRED = ["research_id", "question", "hypothesis", "symbol", "start", "end",
            "initial_capital", "cost", "baseline", "candidate", "judge", "validation"]
# 판정에 쓸 수 있는 숫자. MDD는 음수(-0.22 = -22%)라 부호 헷갈림을 막으려고 절댓값으로 비교합니다.
METRICS = {
    "mdd_abs": lambda t: abs(t["mdd"]),
    "cagr": lambda t: t["cagr"],
    "end": lambda t: t["end"],
}
CONDITIONS = {"candidate < baseline": lambda c, b: c < b, "candidate > baseline": lambda c, b: c > b}


# ── 1 연구 설계 ────────────────────────────────────────────────

def read_config(path: str | Path) -> dict:
    """설정 파일(JSON)을 읽고 검사합니다. 문제가 있으면 무엇이 틀렸는지 한국어로 알려 주고 멈춥니다."""
    cfg = json.loads(Path(path).read_text(encoding="utf-8"))
    validate(cfg)
    return cfg


def validate(cfg: dict) -> None:
    missing = [k for k in REQUIRED if k not in cfg]
    if missing:
        raise ValueError(f"설정 파일에 빠진 칸이 있어요: {', '.join(missing)}")
    if not str(cfg["research_id"]).replace("-", "").replace("_", "").isalnum():
        raise ValueError("research_id는 영문·숫자·-·_ 만 쓸 수 있어요 (예: R001)")   # 폴더 이름으로 쓰기 때문
    data.valid_ticker(cfg["symbol"])
    if not 0 <= cfg["cost"] < 0.05:
        raise ValueError("cost는 0 이상 0.05 미만이어야 해요 (0.001 = 0.1%)")
    if cfg["initial_capital"] <= 0:
        raise ValueError("initial_capital은 0보다 커야 해요")
    for side in ("baseline", "candidate"):
        s = cfg[side]
        if s.get("rule") not in REGISTRY_RULES:
            raise ValueError(f"{side}.rule은 {', '.join(REGISTRY_RULES)} 중 하나여야 해요")
        if set(s.get("params", {})) != set(REGISTRY_RULES[s["rule"]]["params"]):
            raise ValueError(f"{side}.params 칸 이름은 {list(REGISTRY_RULES[s['rule']]['params'])} 이어야 해요")
    j = cfg["judge"]
    if j.get("metric") not in METRICS or j.get("condition") not in CONDITIONS:
        raise ValueError(f"judge.metric은 {list(METRICS)}, judge.condition은 {list(CONDITIONS)} 중 하나여야 해요")
    if not 0.5 <= cfg["validation"].get("split", 0) < 0.95:
        raise ValueError("validation.split은 0.5 이상 0.95 미만이어야 해요 (앞쪽 학습 구간 비율)")


# ── 2 전략 준비 ────────────────────────────────────────────────

# 정답 엔진(engine.RULES)은 화면에도 쓰이므로 그대로 두고, 연구용 전략은 여기에만 더합니다.
EXTRA_RULES = {"ema": {"label": "종가가 지수 이평선 위면 보유 (EMA 돌파)", "params": {"n": 50}}}
REGISTRY_RULES = {**engine.RULES, **EXTRA_RULES}


class Registry:
    """engine 모듈과 같은 이름(RULES·decide·run)을 가진 대역입니다.
    research 함수들이 이것을 엔진으로 쓰면 ema도 돌고, 백테스트를 몇 번 돌렸는지도 셀 수 있습니다."""

    RULES = REGISTRY_RULES
    summary = staticmethod(engine.summary)

    def __init__(self, start: float):
        self.start = start
        self.backtests = 0

    def decide(self, close: pd.Series, rule: str, params: dict) -> pd.Series:
        if rule == "ema":
            n = int(params["n"])
            # ewm(span=n, adjust=False) = 최근 종가에 무게를 더 두는 n일 지수 이평선.
            # min_periods=n: n일이 쌓이기 전에는 비워 둬(NaN) 비교가 False → 처음 n-1일은 현금입니다.
            sig = close > close.ewm(span=n, adjust=False, min_periods=n).mean()
            return sig.astype(int)
        return engine.decide(close, rule, params)

    def run(self, close, rule, params, cost=0.001, start=None, exposure=None, first_held=0):
        """engine.run을 그대로 부릅니다. 신호만 여기서 만들어 넘기므로 계산식은 정답 엔진과 같습니다."""
        self.backtests += 1
        if exposure is None:
            exposure = self.decide(close.astype(float), rule, params)
        return engine.run(close, rule, params, cost=cost, start=start or self.start,
                          exposure=exposure, first_held=first_held)


@contextmanager
def research_uses(reg: Registry):
    """research 함수들이 잠시 reg를 엔진으로 쓰게 합니다. 끝나면 원래 엔진으로 되돌립니다."""
    original, research.engine = research.engine, reg
    try:
        yield
    finally:
        research.engine = original


# ── 3·4 백테스트와 검증 ────────────────────────────────────────

def fees_paid(r: dict, close: pd.Series, cost: float, start: float) -> float:
    """실제 누적 거래 비용 = 매매한 날마다 (그 직전 평가금액 × cost)를 더한 값.
    engine.run의 feesPaid와 같은 식을 run 결과에서 따로 다시 계산하는 검산용 함수입니다.
    costImpact(차감 전 - 차감 후)와 달리, 낸 비용이 그 뒤에 불어났을 몫은 넣지 않습니다."""
    held = pd.Series(r["held"], index=close.index, dtype=float)
    switch = held.diff().abs().fillna(held.iloc[0])
    ret = close.astype(float).pct_change().fillna(0)
    net = (1 + held * ret - switch * cost).cumprod() * start      # engine.run과 같은 식(반올림 전 값)
    before = net.shift(1).fillna(start)                          # 그날 매매 직전 평가금액
    return float((switch * cost * before).sum())


def backtest(reg: Registry, close: pd.Series, side: dict, cost: float) -> dict:
    """전략 하나를 돌려 결과표 숫자만 남깁니다."""
    r = reg.run(close, side["rule"], side["params"], cost=cost)
    return {"rule": side["rule"], "params": side["params"], **r["table"]["after"],
            "trades": r["switches"], "costImpact": r["costImpact"],
            "feesPaid": round(r["feesPaid"]), "buyHold": r["buyHold"]}   # 실제 누적 거래 비용은 engine.run 값 그대로


def oos_summary(o: dict) -> dict:
    """아웃오브샘플 결과를 설정별 최종 평가금액과 순위로 줄입니다.
    고른 설정(selected)·기준·검증 구간 성과·단순 보유는 그대로 남깁니다(KIT 07 기록 형식)."""
    rin = research.posthoc_ranks([r["in"]["end"] for r in o["rows"]])
    rout = o["posthocRanks"]                       # 사후 비교 순위: 선택에는 쓰이지 않은 값
    rows = [{"params": r["params"], "inEnd": r["in"]["end"], "inRank": rin[i],
             "outEnd": r["out"]["end"], "outRank": rout[i], "outMdd": r["out"]["mdd"]}
            for i, r in enumerate(o["rows"])]
    keep = ("train", "validation", "candidates", "criterion", "selected", "validationResult", "benchmark")
    return {"splitDate": o["splitDate"], "inDays": o["inDays"], "outDays": o["outDays"],
            "picked": o["rows"][o["picked"]]["params"], "pickedOutRank": rout[o["picked"]], "rows": rows,
            **{k: o[k] for k in keep}}


def validation_record(res: dict, side: str, log_line: dict) -> dict:
    """KIT 11이 남기는 검증 기록 한 장: 데이터 지문 · 구간 · 후보 · 기준 · 고른 설정 · 검증 성과 · 단순 보유 · 검사 결과 · 실행 시각.
    검사 결과(checks)는 설정 파일의 후보(candidate) 설정으로 돌린 것입니다."""
    o = res["outOfSample"][side]
    v = o["validationResult"]
    return {"dataSha256": log_line["dataSha256"], "window": res["window"],
            "train": o["train"], "validation": o["validation"], "candidates": o["candidates"],
            "criterion": o["criterion"], "selected": o["selected"]["params"],
            "validationMetrics": {"final": v["end"], "totalReturn": v["return"], "cagr": v["cagr"], "mdd": v["mdd"],
                                  "trades": v["trades"], "feesPaid": v["feesPaid"], "costImpact": v["costImpact"]},
            "benchmark": o["benchmark"]["validation"],
            "checks": [{"name": c["name"], "passed": c["passed"]} for c in res["checks"]],
            "timestamp": log_line["timestamp"]}


def judge(cfg: dict, base: dict, cand: dict, checks_passed: int) -> dict:
    """설정 파일에 미리 적은 규칙으로만 판정합니다. 결과를 본 뒤 기준을 고르지 않습니다."""
    metric, cond = cfg["judge"]["metric"], cfg["judge"]["condition"]
    b, c = METRICS[metric](base), METRICS[metric](cand)
    if checks_passed < 6:
        verdict = "보류"   # 검사가 하나라도 실패하면 숫자를 믿을 수 없어 판정하지 않습니다
    else:
        verdict = "예" if CONDITIONS[cond](c, b) else "아니요"
    return {"metric": metric, "condition": cond, "baseline": b, "candidate": c, "verdict": verdict}


def run_research(cfg: dict, close: pd.Series) -> tuple[dict, int]:
    """연구 한 바퀴. (결과, 안에서 돌린 백테스트 횟수)를 돌려줍니다."""
    reg = Registry(cfg["initial_capital"])
    cost, split = cfg["cost"], cfg["validation"]["split"]
    steps = [{"step": 1, "role": "연구 설계", "status": "완료", "detail": "설정 파일 검사 통과 · 판정 기준 고정"},
             {"step": 2, "role": "전략 준비", "status": "완료",
              "detail": f"기준 {cfg['baseline']['rule']} · 후보 {cfg['candidate']['rule']} 등록 확인"}]
    base = backtest(reg, close, cfg["baseline"], cost)
    cand = backtest(reg, close, cfg["candidate"], cost)
    steps.append({"step": 3, "role": "백테스트", "status": "완료", "detail": f"{len(close):,}거래일 × 전략 2개"})
    with research_uses(reg):
        rule = cfg["candidate"]["rule"]
        compare = [{"params": x["params"], **x["table"]["after"], "trades": x["switches"]}
                   for x in research.compare(close, rule, cost)]
        oos = {side: oos_summary(research.out_of_sample(close, cfg[side]["rule"], cost, split))
               for side in ("baseline", "candidate")}
        checks = research.checks(close, rule, cfg["candidate"]["params"], cost)
    passed = sum(c["passed"] for c in checks)
    steps.append({"step": 4, "role": "검증", "status": "완료" if passed == 6 else "실패",
                  "detail": f"설정 비교 {len(compare)}개 · 아웃오브샘플 · 검사 {passed}/6"})
    verdict = judge(cfg, base, cand, passed)
    result = {"window": {"first": close.index[0].strftime("%Y-%m-%d"), "last": close.index[-1].strftime("%Y-%m-%d"),
                         "days": len(close)},
              "baseline": base, "candidate": cand, "buyHold": cand.pop("buyHold"),
              "compare": compare, "outOfSample": oos,
              "checks": checks, "checksPassed": passed, "judgment": verdict, "steps": steps}
    base.pop("buyHold")
    return result, reg.backtests


# ── 5 보고서 ──────────────────────────────────────────────────

def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def code_version() -> str:
    return sha256_bytes(b"".join(p.read_bytes() for p in CODE_FILES))


def pct(x: float) -> str:
    return f"{x:.2%}"


def report_md(cfg: dict, res: dict, run_no: int) -> str:
    """사람이 읽는 보고서 한 장(한국어 마크다운)."""
    b, c, bh, j = res["baseline"], res["candidate"], res["buyHold"], res["judgment"]
    w = res["window"]
    L = [f"# {cfg['research_id']} 연구 보고서 (실행 {run_no}번째)", "",
         "교육용 백테스트 기록입니다. 과거 결과는 미래 수익을 보장하지 않으며 투자 권유가 아닙니다.", "",
         "## 질문", cfg["question"], "", "## 가설 (실행 전에 적음)", cfg["hypothesis"], "",
         "## 조건",
         f"- {cfg['symbol']} 수정 종가 {w['first']}~{w['last']} ({w['days']:,}거래일)",
         f"- 초기 투자금 {cfg['initial_capital']:,}원 · 수수료 {cfg['cost']:.2%} (매수·매도 각각)",
         f"- 기준 {b['rule']} {b['params']} · 후보 {c['rule']} {c['params']}",
         f"- 판정 규칙: {j['metric']} 에서 {j['condition']} 이면 예, 아니면 아니요, 검사 실패가 있으면 보류", "",
         "## 파이프라인 단계", "| 단계 | 하는 일 | 상태 | 내용 |", "|---|---|---|---|"]
    L += [f"| {s['step']} | {s['role']} | {s['status']} | {s['detail']} |" for s in res["steps"]]
    L += ["", "## 결과표", "| 전략 | 최종 평가금액 | CAGR | MDD | 매매 횟수 | 실제 누적 거래 비용 | 거래 비용 영향 |",
          "|---|---|---|---|---|---|---|"]
    for name, t in (("기준 " + b["rule"], b), ("후보 " + c["rule"], c)):
        L.append(f"| {name} {t['params']} | {t['end']:,} | {pct(t['cagr'])} | {pct(t['mdd'])} | {t['trades']} | "
                 f"{t['feesPaid']:,} | {t['costImpact']:,.0f} |")
    L += [f"| 단순 보유 (거래 비용 미반영) | {bh['end']:,} | {pct(bh['cagr'])} | {pct(bh['mdd'])} | 1 | 0 | 0 |", "",
          "실제 누적 거래 비용은 매매한 날마다 계좌에서 빠진 금액의 합입니다. 거래 비용 영향은 비용이 없었을 때와 있을 때의 "
          "최종 평가금액 차이라서, 낸 비용이 그 뒤에 불어났을 몫까지 들어가 실제 누적 거래 비용보다 큽니다.", "",
          f"## 설정 비교 · 후보 {c['rule']} (전체 기간)", "| 설정 | 최종 평가금액 | MDD | 매매 |", "|---|---|---|---|"]
    L += [f"| {x['params']} | {x['end']:,} | {pct(x['mdd'])} | {x['trades']} |" for x in res["compare"]]
    for side in ("baseline", "candidate"):
        o = res["outOfSample"][side]
        L += ["", f"## 아웃오브샘플 · {cfg[side]['rule']} (학습 {o['inDays']:,}거래일 · 검증 {o['splitDate']}부터 {o['outDays']:,}거래일)",
              "| 설정 | 학습 구간 최종(순위) | 검증 구간 최종(순위) |", "|---|---|---|"]
        L += [f"| {r['params']} | {r['inEnd']:,} ({r['inRank']}) | {r['outEnd']:,} ({r['outRank']}) |" for r in o["rows"]]
        L.append(f"\n학습 구간 1등({o['criterion']} 기준) {o['picked']} → 검증 구간 최종 {o['validationResult']['end']:,} · "
                 f"단순 보유 {o['benchmark']['validation']['end']:,} · 사후 비교 순위 {o['pickedOutRank']}등")
    L += ["", f"## 검사 {res['checksPassed']}/6 · 후보 {c['rule']}"]
    L += [f"- {'통과' if x['passed'] else '실패'} · {x['name']} · {x['detail']}" for x in res["checks"]]
    L += ["", "## 판정 (설정 파일 규칙 그대로)",
          f"- {j['metric']}: 기준 {j['baseline']:.5g} · 후보 {j['candidate']:.5g}",
          f"- 규칙 '{j['condition']}' → **{j['verdict']}**",
          "- 이 판정은 규칙을 기계적으로 적용한 것입니다. 이 결과를 믿고 다음에 무엇을 할지는 사람이 정합니다.", "",
          "## 다음 질문", cfg.get("next_question", "판정이 나온 뒤 기준을 바꾸지 말고, 새 질문은 새 연구 번호(R002…)의 설정 파일로 씁니다."), ""]
    return "\n".join(L)


def write_report(cfg: dict, res: dict, out_dir: Path, log_line: dict) -> None:
    """파일 네 개를 씁니다. 같은 연구 번호로 설정이 바뀌었으면 덮어쓰지 않고 멈춥니다."""
    out_dir.mkdir(parents=True, exist_ok=True)
    cfg_file = out_dir / "config.json"
    cfg_text = json.dumps(cfg, ensure_ascii=False, indent=2) + "\n"
    if cfg_file.exists() and json.loads(cfg_file.read_text(encoding="utf-8")) != cfg:
        raise FileExistsError(f"{out_dir.name}의 설정이 처음 실행 때와 달라요. 결과를 보고 설정을 바꾸지 말고 새 research_id로 실행하세요.")
    cfg_file.write_text(cfg_text, encoding="utf-8")
    with (out_dir / "run_log.jsonl").open("a", encoding="utf-8") as f:   # "a" = 끝에 덧붙이기. 지난 실행 기록은 지우지 않습니다
        f.write(json.dumps(log_line, ensure_ascii=False) + "\n")
    (out_dir / "results.json").write_text(json.dumps({"run": log_line, **res}, ensure_ascii=False, indent=2) + "\n",
                                          encoding="utf-8")
    (out_dir / "report.md").write_text(report_md(cfg, res, log_line["researchRun"]), encoding="utf-8")


# ── 전체 흐름 ─────────────────────────────────────────────────

def load_close(cfg: dict, data_csv: str | Path | None) -> tuple[pd.Series, str, str]:
    """주가 파일을 읽어 기간만 자릅니다. 새로 받지 않습니다(같은 파일이면 같은 숫자)."""
    f = Path(data_csv) if data_csv else data.CACHE / f"{cfg['symbol']}.csv"
    raw = pd.read_csv(f, index_col="date", parse_dates=["date"])
    close = data.window(data.clean(raw), cfg["start"], cfg["end"])["close"]
    return close, str(f), sha256_bytes(f.read_bytes())


def run_experiment(config_path, close: pd.Series | None = None, data_csv=None, reports_dir=None) -> dict:
    """설정 파일 하나로 연구 한 바퀴를 돌리고 reports/<research_id>/ 에 기록합니다. results를 돌려줍니다."""
    config_path = Path(config_path)
    cfg = read_config(config_path)
    if close is None:
        close, source, data_sha = load_close(cfg, data_csv)
    else:   # 테스트처럼 주가를 직접 넘기면, 그 값 자체의 지문을 남깁니다
        close = data.window(close.to_frame("close"), cfg["start"], cfg["end"])["close"]
        source, data_sha = "close (메모리)", sha256_bytes(close.to_csv().encode())
    res, backtests = run_research(cfg, close)

    out_dir = Path(reports_dir or REPORTS) / cfg["research_id"]
    log = out_dir / "run_log.jsonl"
    prior = len(log.read_text(encoding="utf-8").splitlines()) if log.exists() else 0
    log_line = {"timestamp": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
                "configSha256": sha256_bytes(config_path.read_bytes()),
                "dataFile": source, "dataSha256": data_sha, "codeVersion": code_version(),
                "researchRun": prior + 1,          # 이 연구를 몇 번째 돌렸는지(같은 검증 구간을 여러 번 보면 그것도 과최적화)
                "backtests": backtests,            # 이번 실행 안에서 돌린 백테스트 횟수
                "verdict": res["judgment"]["verdict"]}
    res["validationRecord"] = {side: validation_record(res, side, log_line) for side in ("baseline", "candidate")}
    write_report(cfg, res, out_dir, log_line)
    return {"run": log_line, **res}


def main(argv=None):
    p = argparse.ArgumentParser(description="설정 파일 하나로 연구 한 바퀴를 실행합니다.")
    p.add_argument("--config", required=True, help="예: experiments/R001.json")
    p.add_argument("--data-csv", help="주가 CSV 경로(기본: data/prices/<symbol>.csv)")
    a = p.parse_args(argv)
    r = run_experiment(a.config, data_csv=a.data_csv)
    rid = json.loads(Path(a.config).read_text(encoding="utf-8"))["research_id"]
    print(f"{rid} 실행 {r['run']['researchRun']}번째 · 백테스트 {r['run']['backtests']}번 · "
          f"검사 {r['checksPassed']}/6 · 판정 {r['judgment']['verdict']}")
    print(f"보고서: {REPORTS / rid / 'report.md'}")


if __name__ == "__main__":
    main()
