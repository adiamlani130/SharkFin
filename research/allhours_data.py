"""Data for the all-hours lab (round 2 of the 23-hour research). Cache in a gitignored folder (default .lab6/).

New data on top of the overnight lab (sharkfin/overnight_data.py):
- Crypto hourly bars (Alpaca, BTC/USD and ETH/USD, 2021 on). Crypto trades 24/7, so it is the longest real
  "always open" market we can test.
- Crypto stocks and the spot bitcoin ETF (COIN, MSTR, MARA, RIOT, IBIT), hourly with extended hours (SIP) and
  overnight (Blue Ocean, "BOATS").
- A fresh earnings sample: S&P 500 names that were NOT in the 77-name list the first lab used, with release times from
  Yahoo and 5-minute extended-hours bars around each release. This is an out-of-sample check of the best edge.
- Overseas chip results that land while the US is shut (ASML, TSMC ADRs) and US chip-equipment peers, hourly.
- First nights of exchange overnight trading (from Sun Dec 6 2026): SIP vs Blue Ocean volume and quoted spreads.
- Trump Truth Social posts with timestamps (public archive on GitHub, Feb-Oct 2025) and SPY/QQQ 1-minute bars.
- SEC EDGAR acceptance times for earnings 8-Ks (item 2.02), to compare with when prices actually moved.
"""

from __future__ import annotations

import io
import os
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import requests

from research.overnight_data import DATA, NY, _get, _session, alpaca_bars, quote_samples

CACHE = Path(os.environ.get("ALLHOURS_CACHE", Path(__file__).resolve().parents[1] / ".lab6"))
OLD_EARN = Path("/mnt/project-files/sharpe-hunt/results/earnings_events.csv")
CRYPTO_STOCKS = ["COIN", "MSTR", "MARA", "RIOT", "IBIT"]
CHIP_ADRS = ["ASML", "TSM"]
CHIP_PEERS = ["AMAT", "LRCX", "KLAC", "SMH", "NVDA", "AMD", "MU"]
TRUTH_URL = "https://raw.githubusercontent.com/stiles/trump-truth-social-archive/main/data/truth_archive.csv"
SEC_UA = {"User-Agent": os.environ.get("SEC_USER_AGENT", "SharkFin research script")}
# Free SIP data refuses the latest 15 minutes, so stop 20 minutes ago.
END = (pd.Timestamp.now(tz="UTC") - pd.Timedelta(minutes=20)).floor("min").strftime("%Y-%m-%dT%H:%M:%SZ")


def crypto_bars(symbols: list[str], start: str, end: str, timeframe: str = "1Hour") -> pd.DataFrame:
    s, rows = _session(), []
    params = {"symbols": ",".join(symbols), "timeframe": timeframe, "start": start, "end": end, "limit": 10000}
    while True:
        d = _get(s, f"{DATA}/v1beta3/crypto/us/bars", params)
        for sym, bars in (d.get("bars") or {}).items():
            for b in bars:
                b["sym"] = sym
                rows.append(b)
        if not d.get("next_page_token"):
            break
        params["page_token"] = d["next_page_token"]
    df = pd.DataFrame(rows)
    df["t"] = pd.to_datetime(df["t"], utc=True)
    return df[["sym", "t", "o", "h", "l", "c", "v"]].sort_values(["sym", "t"]).reset_index(drop=True)


def _per_symbol(symbols, start, end, feed, timeframe="1Hour"):
    with ThreadPoolExecutor(4) as ex:
        parts = list(ex.map(lambda x: alpaca_bars([x], start, end, feed=feed, timeframe=timeframe), symbols))
    return pd.concat([p for p in parts if not p.empty], ignore_index=True)


def sp500_now() -> list[str]:
    t = pd.read_csv((Path(__file__).resolve().parents[1] / "sharkfin" / "research_data") / "sp500_ticker_start_end.csv")
    return sorted(set(t[t.end_date.isna()].ticker.str.replace(".", "-")))


def earnings_dates(symbols: list[str]) -> pd.DataFrame:
    """Yahoo earnings timestamps (New York). Release hour 16+ = after close, before 9:30 = before open."""
    import yfinance as yf
    rows = []
    for i, sym in enumerate(symbols):
        for attempt in range(3):
            try:
                d = yf.Ticker(sym).get_earnings_dates(limit=16)
                break
            except Exception as e:  # Yahoo rate limits in bursts
                d = None
                time.sleep(5 * (attempt + 1))
        if d is None or d.empty:
            continue
        d = d.reset_index().rename(columns={"Earnings Date": "ts", "Surprise(%)": "surprise",
                                            "EPS Estimate": "est", "Reported EPS": "eps"})
        d["sym"] = sym
        rows.append(d[["sym", "ts", "est", "eps", "surprise"]])
        if i % 50 == 0:
            print("earnings dates", i, flush=True)
        time.sleep(0.3)
    e = pd.concat(rows, ignore_index=True)
    e["ts"] = pd.to_datetime(e["ts"], utc=True).dt.tz_convert(NY)
    return e


def event_windows(events: pd.DataFrame, minutes: int = 5) -> pd.DataFrame:
    """5-minute SIP bars from 3:00 pm on the release day (or the day before, for pre-open releases) to the close of
    the next session."""
    def one(row):
        day = row.ts.normalize()
        if row.ts.hour < 12:            # before-open report: start the previous evening
            day = day - pd.tseries.offsets.BDay(1)
        start = (day + pd.Timedelta(hours=15)).tz_convert("UTC")
        end = (day + pd.tseries.offsets.BDay(1) + pd.Timedelta(hours=16, minutes=5)).tz_convert("UTC")
        try:
            b = alpaca_bars([row.sym], start.isoformat(), end.isoformat(), feed="sip", timeframe=f"{minutes}Min")
        except Exception:
            return None
        if b.empty:
            return None
        b["event"] = row.name
        return b
    with ThreadPoolExecutor(4) as ex:
        parts = list(ex.map(one, [r for _, r in events.iterrows()]))
    return pd.concat([p for p in parts if p is not None], ignore_index=True)


def sec_cik_map(symbols: list[str]) -> dict[str, int]:
    """Ticker -> CIK through EDGAR's entity search (www.sec.gov/files/company_tickers.json refuses this client)."""
    out = {}
    for sym in symbols:
        r = requests.get("https://efts.sec.gov/LATEST/search-index", params={"keysTyped": sym.replace("-", ".")},
                         headers=SEC_UA, timeout=60)
        time.sleep(0.15)
        if r.status_code != 200:
            continue
        for h in r.json().get("hits", {}).get("hits", []):
            tick = [t.strip() for t in str(h["_source"].get("tickers", "")).split(",")]
            if sym.replace("-", ".") in tick or sym in tick:
                out[sym] = int(h["_id"])
                break
    return out


def sec_8k_times(symbols: list[str]) -> pd.DataFrame:
    """Every 8-K's EDGAR acceptance time (New York) and item list, from each company's submissions file."""
    ciks, rows = sec_cik_map(symbols), []
    for sym in symbols:
        if sym not in ciks:
            continue
        r = requests.get(f"https://data.sec.gov/submissions/CIK{ciks[sym]:010d}.json", headers=SEC_UA, timeout=60)
        if r.status_code != 200:
            time.sleep(1)
            continue
        f = r.json()["filings"]["recent"]
        df = pd.DataFrame({k: f[k] for k in ("form", "acceptanceDateTime", "items", "filingDate")})
        df = df[df.form == "8-K"]
        df["sym"] = sym
        rows.append(df)
        time.sleep(0.15)            # SEC asks for at most 10 requests a second
    out = pd.concat(rows, ignore_index=True)
    out["accepted"] = pd.to_datetime(out.acceptanceDateTime, utc=True).dt.tz_convert(NY)
    return out


def truth_posts() -> pd.DataFrame:
    df = pd.read_csv(io.BytesIO(requests.get(TRUTH_URL, timeout=120).content))
    df["t"] = pd.to_datetime(df["created_at"], utc=True).dt.tz_convert(NY)
    return df


def first_nights_job() -> dict:
    """Night one and two of exchange overnight trading vs Blue Ocean: hourly volume and quoted spreads."""
    syms = ["SPY", "QQQ", "NVDA", "TSLA", "AAPL", "AMD", "PLTR", "IBIT", "COIN", "SMCI", "SOXL", "TQQQ"]
    bars = {feed: _per_symbol(syms, "2026-11-15T00:00:00Z", END, feed) for feed in ("sip", "boats")}
    nights = [pd.Timestamp("2026-11-30"), pd.Timestamp("2026-12-01"), pd.Timestamp("2026-12-02"),
              pd.Timestamp("2026-12-06")]
    hrs = [21.5, 23.0, 25.0, 27.5]
    q = pd.concat([quote_samples(syms, nights, hrs, "sip"), quote_samples(syms, nights, hrs, "boats")])
    return {"bars": bars, "quotes": q}


def fetch(cache: Path = CACHE) -> None:
    cache.mkdir(exist_ok=True)
    old = set(pd.read_csv(OLD_EARN).sym)
    fresh = [s for s in sp500_now() if s not in old]

    def earn_bars():
        e = pd.read_pickle(cache / "earn_dates.pkl")
        e = e[(e.ts >= "2024-02-01") & (e.ts < "2026-12-05") & e.eps.notna()].reset_index(drop=True)
        hr = e.ts.dt.hour + e.ts.dt.minute / 60
        e = e[(hr >= 16) | (hr < 9.5)].reset_index(drop=True)
        return {"events": e, "bars": event_windows(e)}

    jobs = [
        ("crypto_hourly.pkl", lambda: crypto_bars(["BTC/USD", "ETH/USD"], "2021-01-01T00:00:00Z", END)),
        ("crypto_stocks_sip.pkl", lambda: _per_symbol(CRYPTO_STOCKS + ["QQQ", "SPY"], "2021-01-01T00:00:00Z", END, "sip")),
        ("crypto_stocks_boats.pkl", lambda: _per_symbol(CRYPTO_STOCKS + ["QQQ"], "2024-09-01T00:00:00Z", END, "boats")),
        ("crypto_stocks_daily.pkl", lambda: _per_symbol(CRYPTO_STOCKS + ["QQQ", "SPY"], "2021-01-01T00:00:00Z", END,
                                                        "sip", "1Day")),
        ("first_nights.pkl", first_nights_job),
        ("chip_sip.pkl", lambda: _per_symbol(CHIP_ADRS + CHIP_PEERS, "2016-01-01T00:00:00Z", END, "sip")),
        ("chip_daily.pkl", lambda: _per_symbol(CHIP_ADRS + CHIP_PEERS, "2016-01-01T00:00:00Z", END, "sip", "1Day")),
        ("chip_earn.pkl", lambda: earnings_dates(CHIP_ADRS)),
        ("truth.pkl", truth_posts),
        ("spy_min.pkl", lambda: _per_symbol(["SPY", "QQQ"], "2025-01-15T00:00:00Z", "2026-05-06T00:00:00Z", "sip",
                                             "1Min")),
        ("spy_min_boats.pkl", lambda: _per_symbol(["SPY", "QQQ"], "2025-01-15T00:00:00Z", "2026-05-06T00:00:00Z",
                                                  "boats", "1Min")),
        ("earn_dates.pkl", lambda: earnings_dates(fresh)),
        ("earn_bars.pkl", earn_bars),
        ("sec_8k.pkl", lambda: sec_8k_times(sorted(set(pd.read_pickle(cache / "earn_bars.pkl")["events"].sym)))),
    ]
    for name, job in jobs:
        p = cache / name
        if p.exists():
            continue
        t = time.time()
        try:
            pd.to_pickle(job(), p)
            print(name, f"{time.time() - t:.0f}s", flush=True)
        except Exception as e:
            print("FAILED", name, repr(e)[:300], flush=True)


if __name__ == "__main__":
    fetch()
