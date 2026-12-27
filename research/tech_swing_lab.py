"""Tech swing lab (Dec 2026): simple, paper-backed swing rules for tech stocks and indices, graded out of sample
against Tech Breakout Rider and Dive Zone.

Run ``python -m research.tech_swing_lab DATA_DIR`` (downloads first if needed). DATA_DIR holds ``ohlcv.pkl`` ({"Open"|"High"|"Low"|"Close"|
"Volume": dates x tickers}: every stock that was in the S&P 500 at some point since 2005, plus index and sector
ETFs, the VIX and ^IRX, from Yahoo, split and dividend adjusted), written by ``download``.

Rules against hindsight, everywhere:
  * The tech universe is picked as of each date, from data only: an S&P 500 member that day whose excess return
    over SPY tracked a tech ETF (XLK, SMH, IGV or FDN) more closely than any other sector ETF over the past year
    (``edge_lab.pit_sector``). No list of today's tech names, and no stock that only joined later.
  * Every decision uses closes up to the decision day; trades fill at the next open; 0.10% cost a side on stocks
    and 0.02% on ETFs. Stocks that left the index or were bought out stay in the data (price vault).
  * One fixed calendar: settings are compared on 2006-2015 ("design"), checked on 2016 - Oct 12 2021 ("check"),
    and the frozen choice is graded once on Oct 13 2021 - Dec 24 2026 ("holdout", the window Dive Zone and
    Breakout Rider are graded on). Every variant tried is counted for the deflated Sharpe.
"""

from __future__ import annotations

import math
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

DESIGN = ("2006-01-03", "2015-12-31")
CHECK = ("2016-01-04", "2021-10-12")
HOLDOUT = ("2021-10-13", "2026-12-24")
PERIODS = {"design": DESIGN, "check": CHECK, "holdout": HOLDOUT}
STOCK_COST = 10.0
ETF_COST = 2.0
TECH_ETFS = ("XLK", "SMH", "IGV", "FDN")
OTHER_ETFS = ("XLF", "XLV", "XLY", "XLI", "XLP", "XLE", "XLU", "XLB")
MARKET = ("SPY QQQ IWM RSP DIA MDY IJR EFA EEM XLK XLF XLV XLY XLC XLI XLP XLE XLU XLRE XLB VGT IYW SMH SOXX IGV "
          "FDN IEF TLT SHY GLD HYG ^VIX ^IRX").split()


# ------------------------------------------------------------------------------------------------- data


def download(folder: str | Path) -> None:  # pragma: no cover - network
    """Pull prices from Yahoo into ``folder`` (a local scratch folder; never commit it)."""
    import time

    import yfinance as yf

    from sharkfin import data as sd
    allt = list(dict.fromkeys(sd.sp500_ever("2005-01-01") + MARKET))
    frames = []
    for i in range(0, len(allt), 100):
        for k in range(3):
            try:
                frames.append(yf.download(allt[i:i + 100], start="2003-01-01", auto_adjust=True, progress=False))
                break
            except Exception:
                time.sleep(10 * (k + 1))
    px = {k: pd.concat([d[k] for d in frames], axis=1) for k in ("Open", "High", "Low", "Close", "Volume")}
    px = {k: v.loc[:, ~v.columns.duplicated()].sort_index() for k, v in px.items()}
    Path(folder).mkdir(parents=True, exist_ok=True)
    pickle.dump(px, open(Path(folder) / "ohlcv.pkl", "wb"))


def load(folder: str | Path, since: str = "2005-01-01", until: str | None = None) -> dict:
    """Read ``download``'s file (pickle: only ever load files you made yourself) and build the point-in-time
    universes."""
    from research.edge_lab import pit_sector
    from sharkfin import data as sd
    from sharkfin import vault

    px = pickle.load(open(Path(folder) / "ohlcv.pkl", "rb"))
    keep = px["Close"]["SPY"].notna() & (px["Close"].index >= pd.Timestamp(since) - pd.DateOffset(years=1))
    px = {k: v.loc[keep].astype(float) for k, v in px.items()}
    C = px["Close"]
    stocks = [s for s in sd.sp500_ever(since, until) if s not in MARKET and s in C]
    panel = {k: px[k].reindex(columns=stocks) for k in ("Open", "High", "Low", "Close", "Volume")}
    members0 = sd.sp500_members(C.index, stocks)
    panel = vault.fill(panel, members=members0)
    panel = {k: v.reindex(C.index) for k, v in panel.items()}
    have = panel["Close"].notna().sum() > 260
    panel = {k: v.loc[:, have] for k, v in panel.items()}
    names = panel["Close"].columns
    members = sd.sp500_members(C.index, names).reindex(index=C.index, columns=names).fillna(False)
    etf = C[[e for e in TECH_ETFS + OTHER_ETFS if e in C]]
    sector = pit_sector(panel["Close"], etf, C["SPY"])
    raw = sector.isin(TECH_ETFS)
    # steadier: tech in at least half of the past year's monthly reads (one odd month doesn't flip a stock)
    steady = raw.astype(float).rolling(252, min_periods=126).mean() >= 0.5
    live = members & panel["Close"].notna()
    d = {"panel": panel, "members": live, "tech": steady & live, "tech_raw": raw & live, "sector": sector,
         "etf_open": px["Open"][[c for c in MARKET if c in C]], "etf_close": C[[c for c in MARKET if c in C]],
         "dates": C.index, "rf": rf_daily(C["^IRX"], C.index)}
    return d


def rf_daily(irx: pd.Series, dates: pd.DatetimeIndex) -> pd.Series:
    """Daily T-bill return from the 13-week yield, known at each close (carried forward from the past only)."""
    y = (irx / 100).reindex(dates).ffill().fillna(0.0)
    return (1 + y) ** (1 / 252) - 1


def month_ends(dates: pd.DatetimeIndex, start=None) -> pd.DatetimeIndex:
    s = pd.Series(dates, index=dates)
    m = s.groupby([dates.year, dates.month]).max()
    out = pd.DatetimeIndex(m.values)
    out = out[out < dates[-1]]  # the last day can't be traded on
    return out[out >= pd.Timestamp(start)] if start is not None else out


# ------------------------------------------------------------------------------------------------- engine


def simulate(target: pd.DataFrame, open_: pd.DataFrame, close: pd.DataFrame, rf: pd.Series,
             cost_bps: float, start=None) -> dict:
    """Trade to ``target`` weights (rows = decision days, known at that close; columns = assets; the rest of
    equity sits in T-bills) at the next open, and hold with weights drifting until the next decision.

    A held asset with no price that day earns nothing (its last price is carried); one with no price at a
    decision is sold at its last price. Returns daily returns, exposure and a trade list (entry/exit dates)."""
    dates = close.index
    cols = target.columns
    O = open_.reindex(index=dates, columns=cols).to_numpy(float)
    Cl = close.reindex(index=dates, columns=cols).to_numpy(float)
    Cl = pd.DataFrame(Cl).ffill().to_numpy()          # carry the last known price (from the past only)
    O = np.where(np.isfinite(O), O, np.roll(Cl, 1, axis=0))
    rfv = rf.reindex(dates).fillna(0.0).to_numpy()
    tgt = target.reindex(columns=cols).fillna(0.0)
    pos = {dates.get_loc(t) + 1: tgt.loc[t].to_numpy(float) for t in tgt.index if dates.get_loc(t) + 1 < len(dates)}
    t0 = dates.searchsorted(pd.Timestamp(start)) if start is not None else min(pos) - 1
    w = np.zeros(len(cols))
    ret = np.zeros(len(dates))
    expo = np.zeros(len(dates))
    held_since = {}
    trades = []
    c = cost_bps / 1e4
    for i in range(max(t0, 1), len(dates)):
        cash = 1 - w.sum()
        if i in pos:
            gap = np.nan_to_num(O[i] / Cl[i - 1] - 1)
            g = 1 + cash * 0 + (w * gap).sum()
            w = w * (1 + gap) / g
            new = pos[i].copy()
            ok = np.isfinite(O[i]) & np.isfinite(Cl[i])
            new[~ok] = 0.0
            if new.sum() > 1 + 1e-9:
                new = new / new.sum()
            turn = np.abs(new - w).sum()
            for j in np.flatnonzero((w > 1e-9) & (new <= 1e-9)):
                trades.append((cols[j], dates[held_since.pop(j, i)], dates[i]))
            for j in np.flatnonzero((new > 1e-9) & (w <= 1e-9)):
                held_since[j] = i
            intr = np.nan_to_num(Cl[i] / O[i] - 1)
            r_in = (new * intr).sum() + (1 - new.sum()) * rfv[i]
            ret[i] = g * (1 - turn * c) * (1 + r_in) - 1
            w = new * (1 + intr) / (1 + r_in)
        else:
            dr = np.nan_to_num(Cl[i] / Cl[i - 1] - 1)
            r = (w * dr).sum() + cash * rfv[i]
            ret[i] = r
            w = w * (1 + dr) / (1 + r)
        expo[i] = w.sum()
    for j, k in held_since.items():
        trades.append((cols[j], dates[k], pd.NaT))
    r = pd.Series(ret, index=dates).iloc[max(t0, 1):]
    tr = pd.DataFrame(trades, columns=["Ticker", "In", "Out"])
    return {"returns": r, "exposure": pd.Series(expo, index=dates).loc[r.index], "trades": tr}


# ------------------------------------------------------------------------------------------------- scores


def momentum(close: pd.DataFrame, months: int, skip: int = 21) -> pd.DataFrame:
    """Jegadeesh-Titman: the gain from ``months`` ago to ``skip`` days ago (the latest month is skipped because
    one-month returns tend to reverse)."""
    return close.shift(skip) / close.shift(21 * months) - 1


def high_ratio(close: pd.DataFrame, high: pd.DataFrame) -> pd.DataFrame:
    """George-Hwang: today's close over the highest high of the past year (1 = at the 52-week high)."""
    return close / high.rolling(252, min_periods=200).max()


def smoothness(close: pd.DataFrame, months: int = 12, skip: int = 21) -> pd.DataFrame:
    """Da-Gurun-Warachka information discreteness over the momentum window: sign(gain) x (% down days - % up
    days). Low (negative) = the gain came as many small steps, which the paper finds keeps going."""
    r = close.pct_change(fill_method=None)
    n = 21 * months - skip
    up = (r > 0).astype(float).where(r.notna()).rolling(n, min_periods=int(n * .8)).mean().shift(skip)
    dn = (r < 0).astype(float).where(r.notna()).rolling(n, min_periods=int(n * .8)).mean().shift(skip)
    return np.sign(momentum(close, months, skip)) * (dn - up)


def residual_momentum(close: pd.DataFrame, bench: pd.Series, at: pd.DatetimeIndex, months: int = 12,
                      skip: int = 21) -> pd.DataFrame:
    """Blitz-Huij-Martens: the stock's return net of its market beta over the momentum window, divided by the
    volatility of that residual. Beta comes from the same past window (QQQ as the market). Only ``at`` rows."""
    r = close.pct_change(fill_method=None)
    b = bench.pct_change(fill_method=None).reindex(r.index)
    n = 21 * months
    out = {}
    R, B = r.to_numpy(), b.to_numpy()
    for t in at:
        i = r.index.get_loc(t)
        if i < n:
            continue
        x = R[i - n + 1:i + 1]
        m = B[i - n + 1:i + 1]
        ok = np.isfinite(m)
        x, m = x[ok], m[ok]
        valid = np.isfinite(x).mean(axis=0) > 0.8
        xm = np.where(np.isfinite(x), x, 0.0)
        mm = m - m.mean()
        beta = (xm - xm.mean(axis=0)).T @ mm / (mm @ mm)
        e = xm - np.outer(m, beta)
        e = e[: len(e) - skip]
        with np.errstate(divide="ignore", invalid="ignore"):
            sc = e.sum(axis=0) / (e.std(axis=0) * math.sqrt(len(e)))
        out[t] = pd.Series(np.where(valid, sc, np.nan), index=r.columns)
    return pd.DataFrame(out).T


# ------------------------------------------------------------------------------------------------- stock rules


def pick_with_buffer(score: pd.DataFrame, eligible: pd.DataFrame, n: int, keep: int) -> pd.DataFrame:
    """Equal-weight top-``n`` portfolios, one row per decision day. A held stock stays while it still ranks in
    the top ``keep`` (fewer trades, longer holds), and the free slots go to the best-ranked others."""
    rows = {}
    held: list = []
    for t in score.index:
        s = score.loc[t].where(eligible.loc[t]).dropna().sort_values(ascending=False)
        top_keep = set(s.index[:keep])
        stay = [x for x in held if x in top_keep]
        fresh = [x for x in s.index if x not in stay][: max(n - len(stay), 0)]
        held = stay + fresh
        rows[t] = pd.Series(1.0 / n, index=held) if held else pd.Series(dtype=float)
    return pd.DataFrame(rows).T.reindex(columns=score.columns).fillna(0.0)


def stock_rule(d: dict, kind: str, months: int = 12, n: int = 10, keep: int = 20, gate: str = "none",
               universe: str = "tech", vol_target: float | None = None, start=DESIGN[0]) -> dict:
    """A monthly stock rule on the point-in-time universe. ``kind``: momentum | residual | smooth | high52.
    ``gate``: none | qqq200 (only own stocks while QQQ closed above its 200-day average on the decision day)."""
    P = d["panel"]
    C = P["Close"]
    at = month_ends(d["dates"], pd.Timestamp(start) - pd.Timedelta(days=40))
    elig = (d["tech"] if universe == "tech" else d["members"]).reindex(index=at, columns=C.columns).fillna(False)
    hist = C.notna().rolling(252, min_periods=1).sum().reindex(at) >= 252
    elig = elig & hist
    if kind == "momentum":
        sc = momentum(C, months).reindex(at)
    elif kind == "residual":
        sc = residual_momentum(C, d["etf_close"]["QQQ"], at, months).reindex(index=at, columns=C.columns)
    elif kind == "smooth":  # top 30% by momentum, then the smoothest of those
        mom = momentum(C, months).reindex(at).where(elig)
        sm = smoothness(C, months).reindex(at)
        strong = mom.rank(axis=1, pct=True) >= 0.70
        sc = (-sm).where(strong)
    elif kind == "high52":
        sc = high_ratio(C, P["High"]).reindex(at)
    else:
        raise KeyError(kind)
    w = pick_with_buffer(sc, elig, n, keep)
    if gate == "qqq200":
        q = d["etf_close"]["QQQ"]
        on = (q > q.rolling(200).mean()).reindex(at)
        w = w.mul(on.astype(float), axis=0)
    if vol_target:
        w = w.mul(vol_scale(C, w, vol_target), axis=0)
    res = simulate(w, P["Open"], C, d["rf"], STOCK_COST, start=start)
    res["weights"] = w
    return res


def vol_scale(close: pd.DataFrame, w: pd.DataFrame, target: float, lookback: int = 126) -> pd.Series:
    """Barroso-Santa-Clara: scale the chosen basket to ``target`` yearly volatility, using the basket's own past
    ``lookback`` days of returns (known at the decision), never above 100% invested."""
    r = close.pct_change(fill_method=None)
    out = {}
    for t in w.index:
        names = w.columns[w.loc[t] > 0]
        if not len(names):
            out[t] = 0.0
            continue
        i = r.index.get_loc(t)
        past = r.iloc[max(i - lookback + 1, 0):i + 1][names].fillna(0.0).mean(axis=1)
        v = past.std() * math.sqrt(252)
        out[t] = min(1.0, target / v) if v > 0 else 1.0
    return pd.Series(out)


# ------------------------------------------------------------------------------------------------- index rules


def etf_rule(d: dict, kind: str, asset: str = "QQQ", start=DESIGN[0], **kw) -> dict:
    """Index and ETF rules, decided at month-end closes (``hold``, ``sma10``: own it while the month-end close is
    above its 10-month average, Faber 2007; ``dual``: QQQ or SPY, whichever gained more over 12 months, if that
    beats T-bills, else IEF, Antonacci; ``rotate``: the best of ``pool`` by 6-month gain while it is above its
    10-month average; ``halloween``: own it November-April only, Bouman-Jacobsen 2002)."""
    C, O = d["etf_close"], d["etf_open"]
    at = month_ends(d["dates"], pd.Timestamp(start) - pd.Timedelta(days=40))
    M = C.reindex(at)
    if kind == "hold":
        w = pd.DataFrame({asset: 1.0}, index=at)
    elif kind == "sma10":
        w = pd.DataFrame({asset: (M[asset] > M[asset].rolling(10).mean()).astype(float)}, index=at)
    elif kind == "dual":
        pool = kw.get("pool", ("QQQ", "SPY"))
        g = M[list(pool)] / M[list(pool)].shift(12) - 1
        bill = (1 + d["rf"]).cumprod().reindex(at)
        billg = bill / bill.shift(12) - 1
        best = g.fillna(-np.inf).idxmax(axis=1)
        w = pd.DataFrame(0.0, index=at, columns=list(pool) + ["IEF"])
        for t in at:
            if not np.isfinite(g.loc[t]).any():
                continue
            pick = best.loc[t] if g.loc[t].max() > billg.loc[t] else "IEF"
            w.loc[t, pick] = 1.0
    elif kind == "rotate":
        pool = list(kw.get("pool", ("XLK", "SMH", "IGV", "QQQ")))
        g = M[pool] / M[pool].shift(6) - 1
        above = M[pool] > M[pool].rolling(10).mean()
        w = pd.DataFrame(0.0, index=at, columns=pool)
        top = int(kw.get("top", 1))
        for t in at:
            s = g.loc[t].where(above.loc[t]).dropna().sort_values(ascending=False)[:top]
            w.loc[t, s.index] = 1.0 / top
    elif kind == "halloween":
        nxt = (at + pd.offsets.MonthBegin(1)).month
        w = pd.DataFrame({asset: np.isin(nxt, [11, 12, 1, 2, 3, 4]).astype(float)}, index=at)
    else:
        raise KeyError(kind)
    return simulate(w, O, C, d["rf"], ETF_COST, start=start)


# ------------------------------------------------------------------------------------------------- grading


def stats(r: pd.Series, rf: pd.Series, a=None, z=None) -> dict:
    x = r.loc[a:z].dropna()
    if len(x) < 60:
        return {}
    e = (1 + x).cumprod()
    ex = x - rf.reindex(x.index).fillna(0.0)
    yrs = len(x) / 252
    return {"Return/yr": e.iloc[-1] ** (1 / yrs) - 1, "Sharpe": ex.mean() / x.std() * math.sqrt(252),
            "Worst drop": (e / e.cummax() - 1).min(), "Vol": x.std() * math.sqrt(252),
            "Skew": float(ex.skew()), "Kurt": float(ex.kurt()), "Days": len(x)}


def grade(r: pd.Series, rf: pd.Series) -> dict:
    out = {}
    for p, (a, z) in PERIODS.items():
        for k, v in stats(r, rf, a, z).items():
            if k in ("Return/yr", "Sharpe", "Worst drop"):
                out[f"{p} {k}"] = v
    for y in range(2006, 2027):
        x = r.loc[str(y)]
        if len(x):
            out[str(y)] = (1 + x).prod() - 1
    end = pd.Timestamp(HOLDOUT[1])
    for yrs in (1, 3, 5):
        x = r.loc[end - pd.DateOffset(years=yrs):end]
        out[f"last {yrs}y /yr"] = (1 + x).prod() ** (1 / yrs) - 1
    return out


def hold_days(trades: pd.DataFrame, dates: pd.DatetimeIndex) -> tuple[float, float]:
    t = trades.dropna(subset=["Out"])
    if not len(t):
        return np.nan, np.nan
    days = dates.searchsorted(t["Out"]) - dates.searchsorted(t["In"])
    yrs = (dates[-1] - dates[0]).days / 365.25
    return float(np.median(days)), len(t) / yrs


def deflated_sharpe(sr: float, srs: list, n_days: int, skew: float, kurt: float) -> float:
    """Bailey & Lopez de Prado: the chance the chosen Sharpe beats the best of ``len(srs)`` skill-free tries."""
    from scipy.stats import norm
    n = max(len(srs), 2)
    s = np.array([x for x in srs if np.isfinite(x)]) / math.sqrt(252)
    v = max(float(np.var(s)), 1e-6)
    g = 0.5772156649
    sr0 = math.sqrt(v) * ((1 - g) * norm.ppf(1 - 1 / n) + g * norm.ppf(1 - 1 / (n * math.e)))
    x = sr / math.sqrt(252)
    den = math.sqrt(max(1 - skew * x + (kurt + 2) / 4 * x * x, 1e-9))
    return float(norm.cdf((x - sr0) * math.sqrt(n_days - 1) / den))




# ------------------------------------------------------------------------------------------------- hypotheses
# Each idea has a reason first and one fixed rule (conventional settings: 200-day average, month-end checks),
# so there is nothing to tune. Read at month-end closes, traded at the next open.


def signals(d: dict) -> dict:
    """True = 'own tech' for each hypothesis, at every close (use only at month ends)."""
    C = d["etf_close"]
    sma = lambda x, n=200: x > x.rolling(n).mean()
    px = d["panel"]["Close"]
    above = (px > px.rolling(200, min_periods=150).mean()).where(d["tech"])
    breadth = above.sum(axis=1) / d["tech"].sum(axis=1).replace(0, np.nan)
    return {
        # Semis are upstream: chip orders turn before the rest of tech (bullwhip), so a chip downtrend warns early.
        "chips lead": sma(C["SMH"]),
        # Tech is long-duration (most of its value is far-off cash flows), so rising rates hit it hardest.
        "rates calm": sma(C["IEF"]),
        # A rally carried by a few names is fragile; most tech stocks above their 200-day = a healthy trend.
        "broad tech": breadth >= 0.5,
        # Industry momentum (Moskowitz-Grinblatt): own tech while it is out-running the market.
        "tech leading": sma(C["QQQ"] / C["SPY"]),
        # Plain trend (Faber's rule on QQQ itself), the control every other switch has to beat.
        "QQQ trend": sma(C["QQQ"]),
    }


def switch_rule(d: dict, on: pd.Series, asset: str = "QQQ", off: str | None = None, start=DESIGN[0]) -> dict:
    """Hold ``asset`` while ``on`` was True at the month-end close, else ``off`` (an ETF) or T-bills."""
    at = month_ends(d["dates"], pd.Timestamp(start) - pd.Timedelta(days=40))
    s = on.reindex(at).fillna(False).astype(float)
    w = pd.DataFrame({asset: s})
    if off:
        w[off] = 1 - s
    return simulate(w, d["etf_open"], d["etf_close"], d["rf"], ETF_COST, start=start)


def levered(close: pd.Series, open_: pd.Series, rf: pd.Series, lev: float, fee: float = 0.0095) -> tuple:
    """A daily-reset ``lev``-times fund on an index: ``lev`` x the day's move, minus borrowing for the extra
    (T-bill rate) and the fund fee. The open is the fund's value at the index's open (moves from the prior
    close). Returns (open, close)."""
    r = close.pct_change(fill_method=None).fillna(0.0)
    c = (1 + lev * r - (lev - 1) * rf.reindex(r.index).fillna(0.0) - fee / 252).cumprod()
    o = c.shift(1) * (1 + lev * (open_ / close.shift(1) - 1))
    return o, c


def add_levered(d: dict, base: str = "QQQ", levs=(2, 3)) -> None:
    for L_ in levs:
        o, c = levered(d["etf_close"][base], d["etf_open"][base], d["rf"], L_)
        d["etf_close"][f"{base}x{L_}"] = c
        d["etf_open"][f"{base}x{L_}"] = o


def peer_gap(d: dict, at: pd.DatetimeIndex, peers: int = 10, window: int = 252, recent: int = 21) -> dict:
    """For every stock at each decision day: its ``peers`` closest twins (highest daily-return correlation with it
    over the past ``window`` days, among that day's S&P 500 members), the twins' average gain over the last
    ``recent`` days, and its own. Returns {"peer": ..., "own": ..., "gap": peer - own} (decision days x stocks).

    The idea joins two literatures: news spreads slowly to related firms (Hou 2007, Cohen-Frazzini 2008,
    Ali-Hirshleifer 2020), and twins that drift apart tend to come back together (Gatev-Goetzmann-Rouwenhorst
    2006). Both say a stock that lagged its twins tends to catch up."""
    C = d["panel"]["Close"]
    R = C.pct_change(fill_method=None)
    G = C / C.shift(recent) - 1
    mem = d["members"]
    out = {"peer": {}, "own": {}}
    for t in at:
        i = C.index.get_loc(t)
        if i < window:
            continue
        x = R.iloc[i - window + 1:i + 1]
        live = mem.loc[t] & (x.notna().mean() > 0.9)
        x = x.loc[:, live]
        z = (x - x.mean()) / x.std()
        z = z.fillna(0.0).to_numpy()
        corr = z.T @ z / (len(z) - 1)
        np.fill_diagonal(corr, -np.inf)
        idx = np.argsort(-corr, axis=1)[:, :peers]
        g = G.loc[t, x.columns].to_numpy()
        pg = np.nanmean(g[idx], axis=1)
        out["peer"][t] = pd.Series(pg, index=x.columns)
        out["own"][t] = pd.Series(g, index=x.columns)
    res = {k: pd.DataFrame(v).T.reindex(columns=C.columns) for k, v in out.items()}
    res["gap"] = res["peer"] - res["own"]
    return res


def score_rule(d: dict, score: pd.DataFrame, n: int = 10, keep: int = 20, universe: str = "tech",
               gate: pd.Series | None = None, start=DESIGN[0]) -> dict:
    """Monthly top-``n`` by any score (decision days x stocks) on a point-in-time universe."""
    C = d["panel"]["Close"]
    at = score.index
    elig = (d["tech"] if universe == "tech" else d["members"]).reindex(index=at, columns=C.columns).fillna(False)
    elig = elig & (C.notna().rolling(252, min_periods=1).sum().reindex(at) >= 252)
    w = pick_with_buffer(score, elig, n, keep)
    if gate is not None:
        w = w.mul(gate.reindex(at).fillna(False).astype(float), axis=0)
    res = simulate(w, d["panel"]["Open"], C, d["rf"], STOCK_COST, start=start)
    res["weights"] = w
    return res


def dollar_volume(d: dict, days: int = 63) -> pd.DataFrame:
    """Average daily dollars traded over the past ``days``: a size-and-attention reading known at each close."""
    P = d["panel"]
    return (P["Close"] * P["Volume"]).rolling(days, min_periods=int(days * .6)).mean()


def drop_twins(score: pd.DataFrame, close: pd.DataFrame, at_most: float = 0.95) -> pd.DataFrame:
    """Share classes of one company (GOOG / GOOGL, FOX / FOXA ...) count once: among stocks whose past-year
    daily returns correlate above ``at_most``, keep only the higher score. Uses past data only."""
    r = close.pct_change(fill_method=None)
    out = score.copy()
    for t in score.index:
        s = score.loc[t].dropna().sort_values(ascending=False)[:40]
        i = r.index.get_loc(t)
        x = r.iloc[max(i - 251, 0):i + 1][s.index]
        c = x.corr(min_periods=120)
        drop = set()
        for a_i, a in enumerate(s.index):
            if a in drop:
                continue
            for b in s.index[a_i + 1:]:
                if c.loc[a, b] > at_most:
                    drop.add(b)
        out.loc[t, list(drop)] = np.nan
    return out


def tech_giants(d: dict, n: int = 5, gate: pd.Series | None = None, days: int = 63, keep: int | None = None,
                universe: str = "tech", at: pd.DatetimeIndex | None = None, cost_bps: float = STOCK_COST,
                start=DESIGN[0]) -> dict:
    """"Tech Giants": own the ``n`` most-traded tech stocks (dollar volume, one per company), equal weight, while
    ``gate`` was on at the decision close, else T-bills. Decided at month ends (or ``at``), traded next open."""
    C = d["panel"]["Close"]
    at = month_ends(d["dates"], pd.Timestamp(start) - pd.Timedelta(days=40)) if at is None else at
    elig = (d["tech"] if universe == "tech" else d["members"]).reindex(index=at, columns=C.columns).fillna(False)
    elig = elig & (C.notna().rolling(252, min_periods=1).sum().reindex(at) >= 252)
    sc = drop_twins(dollar_volume(d, days).reindex(at).where(elig), C)
    w = pick_with_buffer(sc, elig & sc.notna(), n, keep or 2 * n)
    if gate is not None:
        w = w.mul(gate.reindex(at).fillna(False).astype(float), axis=0)
    res = simulate(w, d["panel"]["Open"], C, d["rf"], cost_bps, start=start)
    res["weights"] = w
    return res


def breadth(d: dict) -> pd.Series:
    """Share of the point-in-time tech stocks closing above their 200-day average."""
    px = d["panel"]["Close"]
    above = (px > px.rolling(200, min_periods=150).mean()) & d["tech"]
    return above.sum(axis=1) / d["tech"].sum(axis=1).replace(0, np.nan)


def headline(folder: str | Path) -> pd.DataFrame:
    """Rebuild the write-up's main rows (docs/TECH_SWING_LAB.md) from ``download``'s file."""
    d = load(folder)
    sig = signals(d)
    rows = {"Generals & Troops": tech_giants(d, gate=sig["broad tech"])["returns"],
            "Generals only, no switch": tech_giants(d)["returns"],
            "QQQ only while tech breadth >= 50%": switch_rule(d, sig["broad tech"], "QQQ")["returns"],
            "QQQ": etf_rule(d, "hold", "QQQ")["returns"], "SPY": etf_rule(d, "hold", "SPY")["returns"]}
    return pd.DataFrame({k: grade(v, d["rf"]) for k, v in rows.items()}).T


if __name__ == "__main__":  # pragma: no cover
    folder = sys.argv[1] if len(sys.argv) > 1 else ".lab8"
    if not (Path(folder) / "ohlcv.pkl").exists():
        download(folder)
    print(headline(folder).round(3).to_string())
