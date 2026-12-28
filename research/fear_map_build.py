"""Build the "fear map": SPY and QQQ implied-volatility surfaces for every trading day since February 2024, from real
option trades, plus a check of how option-implied odds compared with what really happened.

    python -m research.fear_map_build            # fetch (cached in .lab_fear/), fit, write the app's files

Data: Alpaca's historical option trade bars (OPRA, from February 2024; daily close of each contract) for the
monthly expiries (third Friday, or the Thursday before when that Friday is a market holiday), strikes on $5 steps
from 70% to 125% of the price, while each contract has 7 to 200 days left. Stock closes are Alpaca's unadjusted
daily bars (strikes are in unadjusted dollars). Trade bars have no bid/ask, so each contract's last trade of the day
is the price, weighted by how many contracts traded; a stale last trade is the main source of noise.

Each day and expiry gets an SVI smile (``sharkfin.implied``); the surface is then read on a fixed grid of moneyness
(strike / price) and days to expiry, interpolating total variance linearly in time between expiries.

Writes ``sharkfin/research_data/fear_map/``:
    surface.csv.gz  symbol, date, days, moneyness, iv     (weekly frames, for the 3D time-lapse)
    daily.csv       symbol, date, spot, atm30, put90, call110, skew, atm90, term, n   (every day)
    odds_check.csv  symbol, date, expiry, days, spot, p_down5, p_up5, p_down10, pit, ret   (calibration)
"""
from __future__ import annotations

import math
import time
from pathlib import Path

import numpy as np
import pandas as pd
import requests

from sharkfin import implied
from sharkfin.data import alpaca_bars, alpaca_keys

ROOT = Path(__file__).resolve().parents[1]
LAB = ROOT / ".lab_fear"
OUT = ROOT / "sharkfin" / "research_data" / "fear_map"
SYMBOLS = ("SPY", "QQQ")
FIRST = pd.Timestamp("2024-02-01")
LAST = pd.Timestamp("2026-12-24")
CONTRACTS = "https://paper-api.alpaca.markets/v2/options/contracts"
BARS = "https://data.alpaca.markets/v1beta1/options/bars"
GRID_M = np.round(np.arange(0.80, 1.1501, 0.025), 3)
GRID_D = (14, 30, 60, 90, 120, 180)


def _hdr() -> dict:
    k, s = alpaca_keys()
    return {"APCA-API-KEY-ID": k, "APCA-API-SECRET-KEY": s}


def _get(url: str, params: dict) -> dict:
    for attempt in range(6):
        try:
            r = requests.get(url, params=params, headers=_hdr(), timeout=60)
            if r.status_code == 429 or r.status_code >= 500:
                time.sleep(3 * (attempt + 1))
                continue
            r.raise_for_status()
            return r.json()
        except requests.RequestException:
            time.sleep(3 * (attempt + 1))
    raise RuntimeError(f"{url} failed: {str(params)[:120]}")


def rate(d: pd.Timestamp) -> float:
    """Rough T-bill rate (only nudges the discounting; the forward comes from put-call parity)."""
    return 0.053 if d < pd.Timestamp("2024-09-18") else 0.045 if d < pd.Timestamp("2025-09-17") else 0.039


def stock(sym: str) -> pd.Series:
    f = LAB / f"stk_{sym}.pkl"
    if f.exists():
        return pd.read_pickle(f)
    b = alpaca_bars(sym, "1Day", pd.Timestamp("2023-06-01", tz="America/New_York"),
                    pd.Timestamp("2026-12-26", tz="America/New_York"), adjustment="raw")
    s = b["c"].copy()
    s.index = s.index.tz_localize(None).normalize()
    s.to_pickle(f)
    return s


def monthly_expiries(sym: str) -> list[pd.Timestamp]:
    """Third Friday of each month (or the Thursday before when the Friday is a holiday), as listed by Alpaca."""
    out = []
    for m in pd.date_range(FIRST, LAST + pd.Timedelta(days=210), freq="MS"):
        fri = pd.date_range(m, m + pd.Timedelta(days=27), freq="W-FRI")[2]
        for d in (fri, fri - pd.Timedelta(days=1)):
            found = False
            for status in ("inactive", "active"):
                j = _get(CONTRACTS, dict(underlying_symbols=sym, status=status, limit=5, expiration_date=d.strftime("%Y-%m-%d")))
                if any(c.get("root_symbol") == sym for c in j.get("option_contracts") or []):
                    found = True
                    break
            if found:
                out.append(d)
                break
    return out


def occ(sym: str, exp: pd.Timestamp, cp: str, k: float) -> str:
    return f"{sym}{exp:%y%m%d}{cp}{int(round(k * 1000)):08d}"


def option_bars(sym: str, exp: pd.Timestamp, px: pd.Series) -> pd.DataFrame:
    """Daily bars of the expiry's contracts while they have 7-200 days left (cached per expiry)."""
    f = LAB / f"opt_{sym}_{exp:%Y%m%d}.pkl"
    if f.exists():
        return pd.read_pickle(f)
    start = max(FIRST, exp - pd.Timedelta(days=200))
    end = min(LAST, exp - pd.Timedelta(days=7))
    if end <= start:
        return pd.DataFrame()
    win = px[(px.index >= start) & (px.index <= end)]
    lo, hi = 5 * math.floor(win.min() * 0.70 / 5), 5 * math.ceil(win.max() * 1.25 / 5)
    syms = [occ(sym, exp, cp, k) for k in range(lo, hi + 1, 5) for cp in ("C", "P")]
    rows = []
    for i in range(0, len(syms), 100):
        params = dict(symbols=",".join(syms[i:i + 100]), timeframe="1Day", limit=10000,
                      start=start.strftime("%Y-%m-%d"), end=end.strftime("%Y-%m-%d"))
        token = None
        while True:
            if token:
                params["page_token"] = token
            j = _get(BARS, params)
            for s, bars in (j.get("bars") or {}).items():
                for b in bars:
                    rows.append((s, b["t"][:10], b["c"], b["v"]))
            token = j.get("next_page_token")
            if not token:
                break
    df = pd.DataFrame(rows, columns=["symbol", "date", "c", "v"])
    if len(df):
        df["date"] = pd.to_datetime(df["date"])
        tail = df["symbol"].str[-9:]
        df["cp"] = np.where(tail.str[0] == "C", 1, -1)
        df["strike"] = tail.str[1:].astype(int) / 1000
        df["expiry"] = exp
    df.to_pickle(f)
    return df


def fit_symbol(sym: str) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    px = stock(sym)
    exps = monthly_expiries(sym)
    print(sym, len(exps), "monthly expiries", exps[0].date(), "->", exps[-1].date(), flush=True)
    bars = pd.concat([option_bars(sym, e, px) for e in exps], ignore_index=True)
    print(sym, len(bars), "option bars", flush=True)
    bars = bars[(bars["c"] > 0) & (bars["v"] > 0)]
    days = [d for d in px.index if FIRST <= d <= LAST]
    grid_rows, daily_rows, check_rows = [], [], []
    weekly = set(pd.Series(days).groupby(pd.Series(days).dt.to_period("W")).max())
    by_day = dict(tuple(bars.groupby("date")))
    for d in days:
        q = by_day.get(d)
        if q is None or len(q) < 20:
            continue
        spot = float(px[d])
        q = q.assign(mid=q["c"], weight=np.sqrt(q["v"]), expiry=q["expiry"].dt.strftime("%Y-%m-%d"))
        surf = implied.build(sym, spot, q, d, rate(d), "Alpaca trades")
        sm = [s for s in surf.smiles if s.days >= 10 and s.n >= 8]
        if len(sm) < 2:
            continue
        g = implied.Surface(sym, spot, d, surf.source, sm).regular_grid(GRID_M, GRID_D).values
        gi = {(dd, m): g[i, j] for i, dd in enumerate(GRID_D) for j, m in enumerate(GRID_M)}
        daily_rows.append(dict(symbol=sym, date=d, spot=spot, atm30=gi[(30, 1.0)], put90=gi[(30, 0.9)],
                               call110=gi[(30, 1.1)], skew=gi[(30, 0.9)] - gi[(30, 1.1)], atm90=gi[(90, 1.0)],
                               term=gi[(30, 1.0)] - gi[(90, 1.0)], n=sum(s.n for s in sm)))
        if d in weekly:
            grid_rows += [dict(symbol=sym, date=d, days=dd, moneyness=m, iv=round(float(v), 4)) for (dd, m), v in gi.items()]
        # Calibration: the expiry 20-45 days out, its odds against where the price really closed on expiry.
        near = [s for s in sm if 20 <= s.days <= 45]
        if near:
            s = min(near, key=lambda x: abs(x.days - 30))
            exp_close = px[px.index <= s.expiry]
            if s.expiry <= LAST and len(exp_close) and exp_close.index[-1] >= s.expiry - pd.Timedelta(days=1):
                dist = implied.distribution(s)
                end_px = float(exp_close.iloc[-1])
                check_rows.append(dict(symbol=sym, date=d, expiry=s.expiry, days=s.days, spot=spot,
                                       p_down5=dist.prob_below(spot * 0.95), p_up5=dist.prob_above(spot * 1.05),
                                       p_down10=dist.prob_below(spot * 0.90), pit=dist.prob_below(end_px),
                                       ret=end_px / spot - 1))
    return pd.DataFrame(grid_rows), pd.DataFrame(daily_rows), pd.DataFrame(check_rows)


def main():
    LAB.mkdir(exist_ok=True)
    OUT.mkdir(parents=True, exist_ok=True)
    g, d, c = zip(*(fit_symbol(s) for s in SYMBOLS))
    g, d, c = (pd.concat(x, ignore_index=True) for x in (g, d, c))
    g.to_csv(OUT / "surface.csv.gz", index=False, compression="gzip")
    d.round(5).to_csv(OUT / "daily.csv", index=False)
    c.round(5).to_csv(OUT / "odds_check.csv", index=False)
    print(d.groupby("symbol")[["atm30", "skew", "term"]].describe().T.round(3))
    print(summary(c).to_string())


def summary(c: pd.DataFrame) -> pd.DataFrame:
    """Implied odds vs how often it happened: every day (overlapping windows) and one per expiry (independent)."""
    rows = []
    for sym, x in c.groupby("symbol"):
        one = x.loc[(x["days"] - 30).abs().groupby(x["expiry"]).idxmin()]  # the day closest to a month out
        for label, y in (("every day", x), ("one per expiry", one)):
            rows.append(dict(symbol=sym, sample=label, n=len(y),
                             implied_down5=y["p_down5"].mean(), real_down5=(y["ret"] <= -0.05).mean(),
                             implied_up5=y["p_up5"].mean(), real_up5=(y["ret"] >= 0.05).mean(),
                             implied_down10=y["p_down10"].mean(), real_down10=(y["ret"] <= -0.10).mean()))
    return pd.DataFrame(rows)


if __name__ == "__main__":
    main()
