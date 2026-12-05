"""주가 데이터 — Yahoo Finance에서 받아 로컬에 저장하고, 계산 전에 점검·정리합니다 (KIT 02).

받은 데이터는 내 컴퓨터의 data/prices/<종목>.csv 에만 저장하고 다른 곳에 올리지 않습니다.
열: date, open, high, low, close, volume (배당·분할을 반영한 수정 주가)
"""
from __future__ import annotations

import re
import time
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent          # 프로젝트 폴더(farfold-quantlab)
CACHE = ROOT / "data" / "prices"                       # 받은 주가를 저장하는 곳
TICKER = re.compile(r"^[A-Za-z0-9.\-^=]{1,15}$")       # 종목 코드에 쓸 수 있는 글자: 영문·숫자와 . - ^ =
MAX_AGE_S = 12 * 3600                                  # 저장한 지 12시간이 지나면 다시 받습니다


def valid_ticker(t: str) -> str:
    """종목 코드를 정리하고(공백 제거·대문자) 형식이 맞는지 확인합니다. 예: AAPL, 005930.KS(삼성전자), ^KS11(코스피)"""
    t = (t or "").strip().upper()
    if not TICKER.match(t):
        raise ValueError("종목 코드는 영문·숫자와 . - ^ = 만 쓸 수 있어요 (예: AAPL, 005930.KS, ^GSPC)")
    return t


def download(ticker: str) -> pd.DataFrame:
    """Yahoo Finance에서 상장 이후 전체 일봉을 받습니다."""
    import yfinance as yf  # 여기서만 쓰므로 함수 안에서 불러옵니다(테스트는 인터넷 없이 돌도록)
    # auto_adjust=True: 배당·액면분할을 반영한 수정 주가. 분할일에 주가가 반토막 난 것처럼 보이는 일을 막습니다
    raw = yf.download(ticker, period="max", auto_adjust=True, progress=False, threads=False)
    if raw is None or raw.empty:
        raise LookupError(f"{ticker}: Yahoo Finance에서 가격을 받지 못했어요. 종목 코드를 확인해 주세요.")
    if isinstance(raw.columns, pd.MultiIndex):     # yfinance는 열 이름을 (항목, 종목) 두 줄로 줄 때가 있어 한 줄로 폅니다
        raw.columns = raw.columns.get_level_values(0)
    df = raw.rename(columns=str.lower)[["open", "high", "low", "close", "volume"]]
    df.index = pd.to_datetime(df.index).tz_localize(None).normalize()   # 시간대·시각을 지우고 날짜만 남깁니다
    df.index.name = "date"
    return df


def load(ticker: str, refresh: bool = False) -> tuple[pd.DataFrame, dict]:
    """저장해 둔 주가를 읽습니다. 없거나 오래됐거나 refresh=True면 새로 받습니다. (주가, 출처 정보)를 돌려줍니다."""
    ticker = valid_ticker(ticker)
    CACHE.mkdir(parents=True, exist_ok=True)
    f = CACHE / f"{ticker}.csv"
    fresh = f.exists() and time.time() - f.stat().st_mtime < MAX_AGE_S
    if refresh or not fresh:
        try:
            download(ticker).to_csv(f)
        except Exception:
            if not f.exists():   # 받기에 실패해도 예전에 저장한 파일이 있으면 그것으로 계속합니다
                raise
    df = pd.read_csv(f, index_col="date", parse_dates=["date"])
    src = {"ticker": ticker, "source": "Yahoo Finance (yfinance, 수정 종가)",
           "fetchedAt": time.strftime("%Y-%m-%d %H:%M", time.localtime(f.stat().st_mtime)), "file": str(f.relative_to(ROOT))}
    return df, src


def check(df: pd.DataFrame) -> dict:
    """계산 전에 데이터 문제를 셉니다. 고치지는 않고 보고만 합니다(고치는 건 clean)."""
    idx = df.index
    gaps = idx.to_series().diff().dt.days.dropna()      # 앞 날짜와 며칠 떨어져 있는지
    report = {
        "rows": int(len(df)),
        "first": idx.min().strftime("%Y-%m-%d"), "last": idx.max().strftime("%Y-%m-%d"),
        "sorted": bool(idx.is_monotonic_increasing),     # 날짜가 과거 → 최근 순서인가
        "duplicates": int(idx.duplicated().sum()),       # 같은 날짜가 두 번 이상 나온 수
        "missingClose": int(df["close"].isna().sum()),   # 종가가 빈 날
        "nonPositive": int((df["close"] <= 0).sum()),    # 종가가 0 이하인 날(있을 수 없는 값)
        # 5일 넘게 빈 구간: 주말·연휴보다 긴 공백. 오류일 수도, 9·11 같은 휴장일 수도 있어 참고용으로만 셉니다
        "longGaps": int((gaps > 5).sum()),
    }
    report["ok"] = report["sorted"] and not (report["duplicates"] or report["missingClose"] or report["nonPositive"])
    return report


def clean(df: pd.DataFrame) -> pd.DataFrame:
    """check에서 찾은 문제를 고칩니다: 중복 날짜는 마지막 값만, 날짜순 정렬, 빈 종가·0 이하 종가 제거."""
    df = df[~df.index.duplicated(keep="last")].sort_index()
    return df[df["close"].notna() & (df["close"] > 0)]


def window(df: pd.DataFrame, start: str | None, end: str | None) -> pd.DataFrame:
    """시작일~종료일만 잘라 냅니다. 비워 두면 처음부터/최근까지."""
    out = df.loc[start or None:end or None]
    if len(out) < 60:   # 이평선·결과표를 계산하기에 너무 짧은 기간은 막습니다
        raise ValueError("기간 안의 거래일이 60일보다 적어요. 기간을 넓혀 주세요.")
    return out
