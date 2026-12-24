"""Data for the overnight (23-hour trading) lab. Downloads into a gitignored cache folder (default .lab5/).

Sources
- Yahoo daily OHLC (split and dividend adjusted, so close -> next open includes the dividend), ETFs, mega-caps,
  index futures and VIX.
- Yahoo hourly index futures (ES=F, NQ=F): Yahoo keeps only the last ~730 days of hourly bars.
- Alpaca SIP hourly bars with extended hours (4:00 am - 8:00 pm New York), 2016 on.
- Alpaca BOATS hourly bars: Blue Ocean ATS, the 8:00 pm - 4:00 am overnight venue most retail brokers route to.
  Alpaca's history starts in Sep 2024.
- Alpaca quotes (SIP and BOATS) sampled at fixed clock times, to measure real bid-ask spreads by hour.
- Alpaca news (Benzinga and others) with timestamps. Alpaca's archive for this account starts in Apr 2026.

Alpaca keys come from ALPACA_API_KEY / ALPACA_SECRET_KEY.
"""

from __future__ import annotations

import json
import os
import time
from pathlib import Path

import numpy as np
import pandas as pd
import requests

NY = "America/New_York"
CACHE = Path(os.environ.get("OVERNIGHT_CACHE", Path(__file__).resolve().parents[1] / ".lab5"))
DATA = "https://data.alpaca.markets"

ETFS = ["SPY", "QQQ", "IWM", "DIA", "TQQQ", "SQQQ", "SOXL", "UPRO", "SMH", "TLT", "GLD", "XLE", "XLF", "ARKK"]
MEGA = ["AAPL", "MSFT", "NVDA", "AMZN", "GOOGL", "META", "TSLA", "AMD", "AVGO", "NFLX"]
LONG = ["SPY", "QQQ", "IWM", "TQQQ", "SOXL", "AAPL", "NVDA", "TSLA"]   # extended-hours history from 2016
EARN_PATH = Path("/mnt/project-files/sharpe-hunt/results/earnings_events.csv")


def _session() -> requests.Session:
    s = requests.Session()
    s.headers.update({"APCA-API-KEY-ID": os.environ["ALPACA_API_KEY"],
                      "APCA-API-SECRET-KEY": os.environ["ALPACA_SECRET_KEY"]})
    return s


def _get(s: requests.Session, url: str, params: dict) -> dict:
    for attempt in range(8):
        r = s.get(url, params=params, timeout=60)
        if r.status_code == 429:
            time.sleep(3 * (attempt + 1))
            continue
        r.raise_for_status()
        return r.json()
    raise RuntimeError(f"rate limited: {url}")


def alpaca_bars(symbols: list[str], start: str, end: str, feed: str = "sip", timeframe: str = "1Hour") -> pd.DataFrame:
    """Long frame: sym, t (New York time, bar start), o h l c v vw n."""
    s, rows = _session(), []
    for i in range(0, len(symbols), 10):
        params = {"symbols": ",".join(symbols[i:i + 10]), "timeframe": timeframe, "start": start, "end": end,
                  "feed": feed, "limit": 10000, "adjustment": "all"}
        while True:
            d = _get(s, f"{DATA}/v2/stocks/bars", params)
            for sym, bars in (d.get("bars") or {}).items():
                for b in bars:
                    b["sym"] = sym
                    rows.append(b)
            if not d.get("next_page_token"):
                break
            params["page_token"] = d["next_page_token"]
    df = pd.DataFrame(rows)
    if df.empty:
        return df
    df["t"] = pd.to_datetime(df["t"], utc=True).dt.tz_convert(NY)
    return df[["sym", "t", "o", "h", "l", "c", "v", "vw", "n"]].sort_values(["sym", "t"]).reset_index(drop=True)


def quote_samples(symbols: list[str], nights: list[pd.Timestamp], hours: list[float], feed: str) -> pd.DataFrame:
    """Median quoted spread (bps of mid) in a 2-minute window at each clock time, per symbol and night."""
    s, out = _session(), []
    for day in nights:
        for h in hours:
            t0 = (pd.Timestamp(day).tz_localize(NY) + pd.Timedelta(hours=h)).tz_convert("UTC")
            for one in symbols:
                params = {"symbols": one, "start": t0.isoformat().replace("+00:00", "Z"),
                          "end": (t0 + pd.Timedelta(minutes=2)).isoformat().replace("+00:00", "Z"),
                          "feed": feed, "limit": 3000}
                d = _get(s, f"{DATA}/v2/stocks/quotes", params)
                sym, qs = one, (d.get("quotes") or {}).get(one, [])
                if not qs:
                    continue
                q = pd.DataFrame(qs)
                q = q[(q.bp > 0) & (q.ap > q.bp)]
                if q.empty:
                    continue
                mid = (q.ap + q.bp) / 2
                out.append({"sym": sym, "day": day, "hour": h, "feed": feed,
                            "spread_bps": float(((q.ap - q.bp) / mid * 1e4).median()),
                            "bid_size": float(q["bs"].median()), "ask_size": float(q["as"].median()),
                            "n_quotes": len(q)})
    return pd.DataFrame(out)


def news(start: str, end: str, symbols: list[str] | None = None) -> pd.DataFrame:
    s, rows = _session(), []
    params = {"start": start, "end": end, **({"symbols": ",".join(symbols)} if symbols else {}), "limit": 50, "sort": "asc", "include_content": "false"}
    while True:
        d = _get(s, f"{DATA}/v1beta1/news", params)
        for n in d.get("news", []):
            rows.append({"id": n["id"], "t": n["created_at"], "headline": n["headline"], "summary": n.get("summary", ""),
                         "source": n.get("source", ""), "symbols": ",".join(n.get("symbols", []))})
        if not d.get("next_page_token"):
            break
        params["page_token"] = d["next_page_token"]
    df = pd.DataFrame(rows)
    df["t"] = pd.to_datetime(df["t"], utc=True).dt.tz_convert(NY)
    return df


def yahoo_daily(symbols: list[str], start: str = "1999-01-01") -> dict[str, pd.DataFrame]:
    import yfinance as yf
    raw = yf.download(symbols, start=start, auto_adjust=True, progress=False, group_by="ticker", threads=True)
    return {s: raw[s].dropna(how="all") for s in symbols if s in raw.columns.get_level_values(0)}


def yahoo_hourly(symbols: list[str]) -> dict[str, pd.DataFrame]:
    import yfinance as yf
    out = {}
    for sym in symbols:
        df = yf.download(sym, period="730d", interval="1h", auto_adjust=True, progress=False)
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        df.index = df.index.tz_convert(NY)
        out[sym] = df
    return out


SPREAD_SYMS = ["SPY", "QQQ", "TQQQ", "IWM", "SOXL", "AAPL", "NVDA", "TSLA", "AMD", "PLTR", "SMCI", "COIN", "ROKU",
               "ARKK", "DKNG"]


def spread_job() -> pd.DataFrame:
    """12 random Tue-Thu sessions, Mar 2025 - Nov 2026: SIP at day/extended clock times, BOATS overnight.
    Hours are counted from midnight of the session day, so 25.0 is 1:00 am the next morning."""
    days = [d for d in pd.bdate_range("2025-03-01", "2026-11-20") if d.weekday() in (1, 2, 3)]
    days = sorted(np.random.default_rng(0).choice(days, 12, replace=False))
    sip = quote_samples(SPREAD_SYMS, days, [10.0, 15.9, 17.0, 19.5, 28.5, 32.0], "sip")
    boats = quote_samples(SPREAD_SYMS, days, [20.5, 22.0, 25.0, 27.5], "boats")
    return pd.concat([sip, boats], ignore_index=True)


def bars_cached(symbols: list[str], start: str, end: str, feed: str, cache: Path, timeframe: str = "1Hour") -> pd.DataFrame:
    """One cached file per symbol (so an interrupted download resumes), four symbols at a time."""
    from concurrent.futures import ThreadPoolExecutor
    folder = cache / (f"bars_{feed}" if timeframe == "1Hour" else f"bars_{feed}_{timeframe}")
    folder.mkdir(parents=True, exist_ok=True)

    def one(sym):
        f = folder / f"{sym}.pkl"
        if not f.exists():
            pd.to_pickle(alpaca_bars([sym], start, end, feed=feed, timeframe=timeframe), f)
            print(feed, sym, flush=True)
        return pd.read_pickle(f)
    with ThreadPoolExecutor(4) as ex:
        return pd.concat(list(ex.map(one, symbols)), ignore_index=True)


def sp500_job() -> dict:
    """Daily OHLCV since 2007 for every stock in the S&P 500 since 2008 (Yahoo has no prices for many delisted ones)."""
    import yfinance as yf
    t = pd.read_csv((Path(__file__).resolve().parents[1] / "sharkfin" / "research_data") / "sp500_ticker_start_end.csv")
    t = t[t.end_date.isna() | (t.end_date >= "2008-01-01")]
    raw = yf.download(sorted(set(t.ticker.str.replace(".", "-"))), start="2007-01-01", auto_adjust=True,
                      progress=False, threads=True)
    return {k: raw[k] for k in ["Open", "High", "Low", "Close", "Volume"]}


def fetch(cache: Path = CACHE) -> None:
    cache.mkdir(exist_ok=True)
    earn = pd.read_csv(EARN_PATH)
    stocks = sorted(set(earn.sym) - set(MEGA))
    jobs = [
        ("daily.pkl", lambda: yahoo_daily(ETFS + MEGA + ["ES=F", "NQ=F", "^VIX", "^GSPC", "^NDX"], "1993-01-01")),
        ("fut_hourly.pkl", lambda: yahoo_hourly(["ES=F", "NQ=F"])),
        ("sip_hourly.pkl", lambda: pd.concat([
            bars_cached(LONG, "2016-01-01T00:00:00Z", "2026-11-28T00:00:00Z", "sip", cache),
            bars_cached([x for x in ETFS + MEGA + stocks if x not in LONG], "2024-01-01T00:00:00Z",
                        "2026-11-28T00:00:00Z", "sip", cache)])),
        ("boats_hourly.pkl", lambda: bars_cached(ETFS + MEGA + stocks, "2024-09-01T00:00:00Z", "2026-11-28T00:00:00Z",
                                                 "boats", cache)),
        ("sip_daily.pkl", lambda: bars_cached(ETFS + MEGA + stocks, "2016-01-01T00:00:00Z", "2026-11-28T00:00:00Z",
                                              "sip", cache, "1Day")),
        ("news.pkl", lambda: news("2026-04-01T00:00:00Z", "2026-11-29T00:00:00Z", ETFS + MEGA + stocks)),
        ("spreads.pkl", spread_job),
        ("sp500_ohlcv.pkl", sp500_job),
    ]
    for name, job in jobs:
        p = cache / name
        if p.exists():
            continue
        t = time.time()
        pd.to_pickle(job(), p)
        print(name, f"{time.time() - t:.0f}s", flush=True)


if __name__ == "__main__":
    fetch()
