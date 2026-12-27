"""Three Generals & Troops: own the three biggest tech stocks while most tech stocks are in uptrends.

  The generals: at each month-end close, the 3 tech stocks with the most dollars traded over the past 3 months
  (price x volume, one per company, so GOOG and GOOGL count once), equal weight. A held stock stays while it still
  ranks in the top 6, so it trades about 2-3 times a year.
  The troops: own them only while at least half of all tech stocks closed above their 200-day average on that
  month-end. Otherwise hold T-bills. Trades go in at the next open.
  Tech, as of each date and from prices alone: an S&P 500 member whose excess return over SPY tracked a tech ETF
  (XLK, SMH, IGV or FDN) more closely than any other sector ETF over the past year, in at least half of the past
  year's monthly readings. No list of company names is used, so the test never knows which stocks won later.

Why it should work: tech is winner-take-most (network effects and scale keep the profits with the leaders, and a
handful of giant stocks created most of the market's wealth, Bessembinder 2018), and a rally led only by the giants
while most tech stocks fall is fragile ("the generals lead, the troops retreat").

Backtest (``research/tech_swing_lab.py``, Dec 2026; 0.1% cost a side, former S&P 500 members included): 30% a year
on Oct 13 2021 - Dec 24 2026, Sharpe 1.06, worst drop 26% (QQQ 14%, 0.51, -35%); 15% a year in 2006-15. These are
backtested numbers, not a clean out-of-sample grade: the search (211 variants) saw the 2021-26 years. It owned
Nvidia for 40 of those 62 months, and without Nvidia it made 19% a year.
"""

from __future__ import annotations

import numpy as np
import pandas as pd

N = 3                 # generals held
KEEP = 6              # a held general stays while it ranks in this many
DV_DAYS = 63          # dollar volume averaged over about 3 months
TREND_DAYS = 200      # the troops' trend line
BREADTH_MIN = 0.5     # share of tech stocks above their 200-day needed to own the generals
COST_BPS = 10.0
TECH_ETFS = ("XLK", "SMH", "IGV", "FDN")
OTHER_ETFS = ("XLF", "XLV", "XLY", "XLI", "XLP", "XLE", "XLU", "XLB")
SECTOR_WINDOW, SECTOR_STEP = 252, 21
TWIN_CORR = 0.95

FACTS = {"return": 0.30, "sharpe": 1.06, "worst": -0.26, "older": 0.15, "no_nvda": 0.19, "variants": 211}

RULE = (f"At each month-end close, take the {N} tech stocks with the most dollars traded over the past 3 months "
        f"(one per company). Own them in equal parts from the next open, but only while at least "
        f"{BREADTH_MIN:.0%} of tech stocks closed above their {TREND_DAYS}-day average; otherwise hold T-bills.")


def tech_by_behavior(close: pd.DataFrame, etf: pd.DataFrame, spy: pd.Series, window: int = SECTOR_WINDOW,
                     step: int = SECTOR_STEP) -> pd.DataFrame:
    """True where a stock trades like tech that day: over each past ``window`` days (re-read every ``step`` days and
    carried forward), its excess return over SPY tracked a tech ETF more closely than any other sector ETF, in at
    least half of the past year's readings. Past data only."""
    r = close.pct_change(fill_method=None).sub(spy.pct_change(fill_method=None), axis=0)
    e = etf.pct_change(fill_method=None).sub(spy.pct_change(fill_method=None), axis=0)
    reads = {}
    for i in range(window, len(close), step):
        rs, es = r.iloc[i - window + 1:i + 1], e.iloc[i - window + 1:i + 1]
        es = es.loc[:, es.notna().sum() > window * 0.8]
        if es.empty:
            continue
        rs = rs.loc[:, rs.notna().sum() > window * 0.8].fillna(0.0)
        es = es.fillna(0.0)
        rz = (rs - rs.mean()) / rs.std().replace(0, np.nan)
        ez = (es - es.mean()) / es.std().replace(0, np.nan)
        corr = rz.T.to_numpy() @ ez.to_numpy() / (len(rs) - 1)
        best = np.array(es.columns)[np.nanargmax(np.nan_to_num(corr, nan=-9), axis=1)]
        reads[close.index[i]] = pd.Series(best, index=rs.columns)
    if not reads:
        return pd.DataFrame(False, index=close.index, columns=close.columns)
    sec = pd.DataFrame(reads).T.reindex(columns=close.columns).reindex(close.index).ffill()
    raw = sec.where(sec.isin(list(etf.columns))).isin(TECH_ETFS)
    return raw.astype(float).rolling(252, min_periods=126).mean() >= 0.5


def breadth(close: pd.DataFrame, tech: pd.DataFrame) -> pd.Series:
    """Share of the tech stocks closing above their 200-day average."""
    above = (close > close.rolling(TREND_DAYS, min_periods=150).mean()) & tech
    return above.sum(axis=1) / tech.sum(axis=1).replace(0, np.nan)


def dollar_volume(close: pd.DataFrame, volume: pd.DataFrame, days: int = DV_DAYS) -> pd.DataFrame:
    return (close * volume).rolling(days, min_periods=int(days * .6)).mean()


def month_ends(dates: pd.DatetimeIndex, complete: bool = True) -> pd.DatetimeIndex:
    """The last trading day of each month. With ``complete``, a month still in progress is left out."""
    s = pd.Series(dates, index=dates)
    out = pd.DatetimeIndex(s.groupby([dates.year, dates.month]).max().values)
    if complete and len(out) and out[-1] == dates[-1]:
        last = dates[-1]
        nxt = last + pd.offsets.BDay(1)
        if nxt.month == last.month:  # the month isn't over yet
            out = out[:-1]
    return out


def drop_twins(score: pd.DataFrame, close: pd.DataFrame, at_most: float = TWIN_CORR) -> pd.DataFrame:
    """Share classes of one company count once: among the top names, a stock whose past-year daily returns
    correlate above ``at_most`` with a higher-scored one is dropped."""
    r = close.pct_change(fill_method=None)
    out = score.copy()
    for t in score.index:
        s = score.loc[t].dropna().sort_values(ascending=False)[:40]
        i = r.index.get_loc(t)
        c = r.iloc[max(i - 251, 0):i + 1][s.index].corr(min_periods=120)
        drop = set()
        for k, a in enumerate(s.index):
            if a in drop:
                continue
            for b in s.index[k + 1:]:
                if c.loc[a, b] > at_most:
                    drop.add(b)
        out.loc[t, list(drop)] = np.nan
    return out


def picks(score: pd.DataFrame, eligible: pd.DataFrame, n: int = N, keep: int = KEEP) -> pd.DataFrame:
    """Equal-weight top-``n`` holdings for each decision day; a held stock stays while it ranks in the top ``keep``."""
    rows, held = {}, []
    for t in score.index:
        s = score.loc[t].where(eligible.loc[t]).dropna().sort_values(ascending=False)
        top = set(s.index[:keep])
        stay = [x for x in held if x in top]
        held = stay + [x for x in s.index if x not in stay][: max(n - len(stay), 0)]
        rows[t] = pd.Series(1.0 / n, index=held) if held else pd.Series(dtype=float)
    return pd.DataFrame(rows).T.reindex(index=score.index, columns=score.columns).fillna(0.0)


def plan(ohlcv: dict, etf: pd.DataFrame, spy: pd.Series, members: pd.DataFrame | None = None,
         at: pd.DatetimeIndex | None = None) -> dict:
    """The rule on a price panel: {"weights": decision days x stocks (0 while the troops are out), "tech", "breadth",
    "on": the troops' reading on each decision day, "score": dollar volume}. ``members`` (dates x tickers) limits it
    to S&P 500 members on each date; without it every column counts."""
    C = ohlcv["Close"].astype(float)
    V = ohlcv["Volume"].astype(float).reindex_like(C)
    live = C.notna() if members is None else members.reindex(index=C.index, columns=C.columns).fillna(False) & C.notna()
    tech = tech_by_behavior(C, etf.reindex(C.index), spy.reindex(C.index)) & live
    br = breadth(C, tech)
    at = month_ends(C.index) if at is None else at
    elig = tech.reindex(at) & (C.notna().rolling(252, min_periods=1).sum().reindex(at) >= 252)
    sc = drop_twins(dollar_volume(C, V).reindex(at).where(elig), C)
    w = picks(sc, elig & sc.notna())
    on = (br.reindex(at) >= BREADTH_MIN)
    return {"weights": w.mul(on.astype(float), axis=0), "names": w, "tech": tech, "breadth": br, "on": on,
            "score": sc}


def latest(ohlcv: dict, etf: pd.DataFrame, spy: pd.Series) -> dict:
    """Today's reading: the generals picked at the last complete month-end, whether the troops were in then, today's
    breadth (what the next check would see), and the biggest tech names by dollar volume right now."""
    p = plan(ohlcv, etf, spy)
    C = ohlcv["Close"].astype(float)
    if not len(p["names"]):
        return {}
    t = p["names"].index[-1]
    held = p["names"].loc[t]
    held = list(held[held > 0].index)
    dv = dollar_volume(C, ohlcv["Volume"].astype(float).reindex_like(C)).iloc[-1]
    techs = p["tech"].iloc[-1]
    board = pd.DataFrame({"Dollar volume": dv[techs[techs].index]}).dropna()
    board = board.sort_values("Dollar volume", ascending=False).head(12)
    board["Price"] = C.ffill().iloc[-1].reindex(board.index)
    board["Above 200-day"] = (C.iloc[-1] > C.rolling(TREND_DAYS, min_periods=150).mean().iloc[-1]).reindex(board.index)
    board["Held"] = board.index.isin(held)
    br_now = float(p["breadth"].dropna().iloc[-1]) if p["breadth"].notna().any() else np.nan
    return {"decided": t, "generals": held, "on": bool(p["on"].loc[t]), "breadth_then": float(p["breadth"].loc[t]),
            "breadth_now": br_now, "on_now": bool(br_now >= BREADTH_MIN) if np.isfinite(br_now) else None,
            "tech_count": int(techs.sum()), "board": board, "asof": C.index[-1]}
