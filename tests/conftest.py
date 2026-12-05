"""단계별 테스트 공통 설정 — 기본으로 내가 만든 mylab/ 폴더를 검사합니다.

    pytest tests/test_01_data.py              # mylab/data.py 검사
    QL_PKG=quantlab pytest                    # 정답 코드(quantlab/) 검사
    $env:QL_PKG="quantlab"; pytest            # 위와 같음, Windows PowerShell
"""
import importlib
import os

import numpy as np
import pandas as pd
import pytest

PKG = os.environ.get("QL_PKG", "mylab")   # 검사할 폴더 이름. 환경변수 QL_PKG로 바꿀 수 있습니다


def load(name: str):
    """mylab/<name>.py 를 불러옵니다. 아직 만들지 않았으면 어느 단계부터 하면 되는지 안내하고 멈춥니다."""
    try:
        return importlib.import_module(f"{PKG}.{name}")
    except ModuleNotFoundError as e:
        if e.name in (PKG, f"{PKG}.{name}"):
            pytest.fail(f"{PKG}/{name}.py 파일이 아직 없습니다. steps/ 안내를 따라 먼저 만들어 주세요.", pytrace=False)
        raise


@pytest.fixture
def data():
    return load("data")


@pytest.fixture
def engine():
    return load("engine")


@pytest.fixture
def research():
    return load("research")


@pytest.fixture
def ledger(tmp_path, monkeypatch):
    m = load("ledger")
    monkeypatch.setattr(m, "DB", tmp_path / "ledger.sqlite")  # 테스트는 임시 파일에 써서 내 실제 일지를 건드리지 않습니다
    return m


@pytest.fixture
def prices():
    """테스트용 가짜 종가 4년치(인터넷 없이, 시드를 고정해 매번 같은 값). 실제 주가가 아닙니다."""
    rng = np.random.default_rng(7)
    idx = pd.bdate_range("2021-01-04", periods=1008)
    return pd.Series(100 * np.cumprod(1 + rng.normal(0.0004, 0.01, len(idx))), index=idx)


@pytest.fixture
def pipeline():
    return load("pipeline")


@pytest.fixture
def analytics():
    return load("analytics")


@pytest.fixture
def costs():
    return load("costs")
