"""The price vault: saved daily prices for stocks that have left the S&P 500, so backtests keep them.

Yahoo stops serving a stock's history some time after it is taken over or delisted. A backtest that re-downloads
history then silently loses those stocks, and takeover targets (which often jump) are exactly the ones that go
missing. Re-running SharkFin's Nov 2026 research on Dec 4 2026 matched it to the decimal until mid-2025 and then
fell short, because names such as EA, Warner Bros. Discovery, Kenvue and Ansys no longer downloaded.

``research_data/price_vault.parquet`` holds split- and dividend-adjusted daily bars for every stock that was in the
S&P 500 at some point since 2005 and isn't in it now, from two years before it joined to a month after it left
(Yahoo where Yahoo still has the history, else Alpaca from 2016 on). Backtests fill missing or patchy columns from
it (``fill``); current members still come from Yahoo.

Refresh it with ``python -m sharkfin.vault [DATA_DIR]`` (DATA_DIR: optional folder with a fresh ``sp500_ohlcv.pkl``
from the research download). It is append-only: a stock's saved bars are kept, and only new stocks and days are
added, so a later Yahoo or Alpaca outage can't erase history.
"""

from __future__ import annotations

import functools
import logging
import sys
from pathlib import Path

import numpy as np
import pandas as pd

log = logging.getLogger(__name__)

FILE = Path(__file__).with_name("research_data") / "price_vault.parquet"
FIELDS = ("Open", "High", "Low", "Close", "Volume")
SINCE = "2005-01-01"
BEFORE = pd.DateOffset(years=2)   # history kept before a stock joined (indicator warm-up)
AFTER = pd.Timedelta(days=31)     # and after it left (a held position still has prices to sell at)
MIN_COVER = 0.9                   # a download covering less than this share of the vault's days counts as missing


@functools.lru_cache(maxsize=1)
def _load_cached(mtime: float) -> dict:
    long = pd.read_parquet(FILE)
    long["Date"] = pd.to_datetime(long["Date"])
    return {f: long.pivot(index="Date", columns="sym", values=f).astype(float).sort_index() for f in FIELDS}


def load() -> dict:
    """{field: dates x tickers} from the vault ({} if there is no vault file)."""
    if not FILE.exists():
        return {}
    return {f: x.copy() for f, x in _load_cached(FILE.stat().st_mtime).items()}


def fill(frames: dict, vault: dict | None = None, members: pd.DataFrame | None = None) -> dict:
    """``frames`` (a download_ohlcv-style dict) with every vault stock whose download is missing or patchy taken
    from the vault instead, over the frames' own date range, and with tickers whose prices look like a broken feed
    (``broken_columns``; checked on member days with ``members``) dropped. Columns the download has in full are
    left alone."""
    if "Close" not in frames or frames["Close"].empty:
        return frames
    bad = broken_columns(frames["Close"], members)
    if bad:
        log.info("Dropped tickers with broken price feeds: %s", bad)
        frames = {f: x.drop(columns=[c for c in bad if c in x]) for f, x in frames.items()}
    v = load() if vault is None else vault
    if not v:
        return frames
    C = frames["Close"]
    lo, hi = C.index.min(), C.index.max()
    vc = v["Close"].loc[lo:hi]
    have = vc.notna().sum()
    take = []
    for s in vc.columns[have > 0]:
        got = C[s].reindex(vc.index).notna().sum() if s in C else 0
        if got < MIN_COVER * have[s]:
            take.append(s)
    if not take:
        return frames
    idx = C.index.union(vc.index[vc[take].notna().any(axis=1)])
    out = {}
    for f, x in frames.items():
        x = x.reindex(idx)
        if f in v:
            add = v[f].loc[lo:hi, take].reindex(idx)
            x = pd.concat([x.drop(columns=[c for c in take if c in x]), add], axis=1)
        out[f] = x
    log.info("Price vault filled %d stocks Yahoo no longer serves in full", len(take))
    return out


def fill_close(close: pd.DataFrame, vault: dict | None = None, members: pd.DataFrame | None = None) -> pd.DataFrame:
    """``fill`` for a closes-only panel (dates x tickers)."""
    return fill({"Close": close}, vault, members)["Close"]


# ------------------------------------------------------------------------------------------------ building


def _windows(spells: pd.DataFrame, current: set, today: pd.Timestamp) -> dict:
    """{ticker: (first day to keep, last day to keep, first day in the index)} for every ticker that was a member after ``SINCE`` and
    isn't one now (by today's S&P 500 table, which catches takeovers the spells file hasn't recorded yet)."""
    out = {}
    for t, g in spells.groupby("ticker"):
        end = g["end"].max() if g["end"].notna().all() else pd.NaT
        if t in current and pd.isna(end):
            continue
        if pd.notna(end) and end < pd.Timestamp(SINCE):
            continue
        a = max(g["start"].min() - BEFORE, pd.Timestamp("2004-01-01"))
        b = min((end if pd.notna(end) else today) + AFTER, today)
        out[t] = (a, b, g["start"].min())
    return out


def _bad(r: pd.Series) -> bool:
    """Daily returns that aren't a real stock's: a reused ticker or a broken feed swings 25%+ and straight back,
    again and again (Yahoo's "EP" and "CPWR", and "PARA" in 2024). Real crisis names (Fannie Mae, Lincoln National
    in 2008) flip like that at most 3 times, and with few big days overall."""
    r = r.dropna()
    if not len(r):
        return False
    flips = int(((r.abs() > 0.25) & (r.shift(-1).abs() > 0.2) & (np.sign(r) != np.sign(r.shift(-1)))).sum())
    return flips >= 5 or (flips >= 3 and float((r.abs() > 0.25).mean()) > 0.01)


def _broken(df: pd.DataFrame) -> bool:
    return _bad(df["Close"].pct_change(fill_method=None))


def broken_columns(close: pd.DataFrame, members: pd.DataFrame | None = None) -> list:
    """Tickers whose prices (on days they were S&P 500 members, with ``members``) look like a broken feed."""
    r = close.astype(float).pct_change(fill_method=None)
    if members is not None:
        r = r.where(members.reindex(index=r.index, columns=r.columns).fillna(False).astype(bool))
    return [c for c in r.columns if _bad(r[c])]


def _from_alpaca(sym: str, a: pd.Timestamp, b: pd.Timestamp) -> pd.DataFrame:
    from . import data

    end = min(pd.Timestamp(b).tz_localize("UTC"), pd.Timestamp.now(tz="UTC") - pd.Timedelta(minutes=20))
    df = data.alpaca_bars(sym, "1Day", max(pd.Timestamp(a), pd.Timestamp("2016-01-01")), end)
    if df.empty:
        return df
    df.index = df.index.tz_localize(None).normalize()
    return df.rename(columns={"o": "Open", "h": "High", "l": "Low", "c": "Close", "v": "Volume"})[list(FIELDS)]


def build(yahoo: dict | None = None, today=None) -> pd.DataFrame:
    """Add every former member that isn't in the vault yet (and new days for those that are) and write the file.
    ``yahoo`` is a download_ohlcv-style panel of the S&P 500's past and present members."""
    from . import data

    today = pd.Timestamp(today or pd.Timestamp.now()).normalize()
    old = pd.read_parquet(FILE) if FILE.exists() else pd.DataFrame(columns=["Date", "sym", *FIELDS])
    if len(old):
        old["Date"] = pd.to_datetime(old["Date"])
    wins = _windows(data.sp500_spells(), set(data.sp500_table()["Symbol"]), today)
    rows, src = [], {"yahoo": 0, "alpaca": 0, "none": 0}
    for t, (a, b, joined) in sorted(wins.items()):
        df = pd.DataFrame()
        if yahoo and "Close" in yahoo and t in yahoo["Close"]:
            y = pd.DataFrame({f: yahoo[f][t] for f in FIELDS if f in yahoo and t in yahoo[f]}).loc[a:b]
            expect = len(pd.bdate_range(max(a, yahoo["Close"].index.min()), min(b, yahoo["Close"].index.max())))
            if y["Close"].notna().sum() >= 0.8 * expect and not _broken(y):
                df, kind = y.dropna(subset=["Close"]), "yahoo"
        if df.empty:
            df, kind = _from_alpaca(t, a, b), "alpaca"
            if len(df) and _broken(df):
                df = pd.DataFrame()
        if df.empty:
            src["none"] += 1
            continue
        src[kind] += 1
        df = df.loc[a:b].copy()
        # A one-day move of more than 50% before the stock joined is almost always a different company's prices
        # under the same ticker (or a renamed one), not a real move: keep the history from that day on only.
        jump = df["Close"].pct_change(fill_method=None).abs()
        jump = jump[(jump > 0.5) & (jump.index <= joined)]
        if len(jump):
            df = df.loc[jump.index[-1]:]
        df.index.name = "Date"
        rows.append(df.reset_index().assign(sym=t))
    new = pd.concat(rows, ignore_index=True) if rows else old.iloc[:0]
    # append-only: what is already saved wins; only (sym, day) pairs not in the vault are added
    both = pd.concat([old, new], ignore_index=True).drop_duplicates(["sym", "Date"], keep="first")
    both = both.sort_values(["sym", "Date"]).reset_index(drop=True)
    for f in FIELDS:
        both[f] = both[f].astype("float32")
    FILE.parent.mkdir(exist_ok=True)
    both[["Date", "sym", *FIELDS]].to_parquet(FILE, compression="zstd", index=False)
    _load_cached.cache_clear()
    log.warning("Price vault: %d stocks (%s), %d rows", both["sym"].nunique(), src, len(both))
    return both


if __name__ == "__main__":  # pragma: no cover - manual refresh
    import pickle

    logging.basicConfig(level=logging.WARNING)
    panel = None
    if len(sys.argv) > 1 and (Path(sys.argv[1]) / "sp500_ohlcv.pkl").exists():
        # written by SharkFin's own research download into a local folder, never taken from elsewhere
        panel = pickle.load(open(Path(sys.argv[1]) / "sp500_ohlcv.pkl", "rb"))
    build(panel)
