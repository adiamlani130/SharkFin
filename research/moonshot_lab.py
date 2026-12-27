"""Moonshot lab (Dec 2026): deep-tech stocks, theme ETFs, leveraged ETFs and rules built on them, graded on the
last 1, 2 and 3 years (to Dec 24 2026) with the most weight on the last year.

Research only: nothing in the app imports this. Run ``python -m research.moonshot_lab [.lab8]``; the first run
downloads daily prices from Yahoo into that folder (gitignored).

Honesty rules, the same as SharkFin's other labs:
  * Every rule decides at the close with data up to that close and trades at the next open (or holds a basket
    whose weights were set at the previous rebalance). Costs: 0.10% a side on stocks, 0.02% on ETFs.
  * The universe is the problem. A deep-tech list written in December 2026 knows which themes worked. To keep
    that honest, the list follows SharkFin's October 2026 Speculation Radar themes plus the well-known names in
    each theme that were already listed by the start of 2023, losers included (SPCE, QS, PLUG, CHPT, LAZR ...),
    and every result is also shown on the 2022 crash. Stocks that went to zero and left Yahoo are missing, so
    basket returns are still flattered.
  * Rules come from a small grid of standard settings (lookback, number of stocks, switch); the write-up shows
    the median of the grid next to the best one, so a lucky setting can't pass for an edge.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parents[1] / "docs" / "moonshot_lab"
END = "2026-12-24"
START = "2019-01-01"
STOCK_COST = 0.0010
ETF_COST = 0.0002
LEV_FEE = 0.0095

# Deep-tech themes. Names listed before 2023 are in the backtest from their first day; later listings join when
# they have 6 months of prices (a rule can't rank a stock it can't measure).
THEMES = {
    "AI chips & memory": "NVDA AMD AVGO MU ARM TSM ASML MRVL CRDO ALAB SMCI AMKR ONTO CAMT AEHR WDC STX SNDK LRCX "
                         "KLAC AMAT INTC WOLF",
    "AI data centers & neoclouds": "CRWV NBIS VRT ANET CLS APLD IREN CIFR WULF CORZ HUT DELL",
    "AI software": "PLTR APP SNOW AI SOUN BBAI TEM PATH CRWD NET U",
    "Optics": "LITE COHR AAOI POET FN LWLG",
    "Power for AI": "GEV NVT BE FLNC VST CEG TLN EOSE PLUG FCEL",
    "Nuclear": "BWXT LEU OKLO SMR NNE CCJ UEC",
    "Quantum": "IONQ RGTI QBTS QUBT ARQQ",
    "Space": "RKLB ASTS LUNR RDW PL BKSY SPCE IRDM SATS SPIR",
    "Robots & autonomy": "TSLA SYM SERV AMBA ISRG TER MBLY OUST LAZR",
    "Drones & defense tech": "KTOS AVAV ONDS RCAT UMAC",
    "Critical minerals": "MP UUUU USAR UAMY",
    "Gene editing & AI biotech": "CRSP BEAM NTLA RXRX ABCL RLAY TWST DNA",
    "Batteries & EV tech": "QS SLDP MVST CHPT",
    "Flying taxis": "JOBY ACHR",
    "Bitcoin": "MSTR COIN MARA RIOT CLSK",
}
THEMES = {k: v.split() for k, v in THEMES.items()}

ETFS = {
    "SMH": "Semiconductors (VanEck)", "SOXX": "Semiconductors (iShares)", "XSD": "Semiconductors, equal weight",
    "ARKK": "ARK Innovation", "ARKQ": "ARK Autonomous & Robotics", "ARKX": "ARK Space", "ARKG": "ARK Genomics",
    "ARKW": "ARK Next Internet", "QTUM": "Quantum & machine learning", "UFO": "Space", "ROKT": "Space & deep sea",
    "NLR": "Nuclear energy", "URA": "Uranium", "URNM": "Uranium miners", "NUKZ": "Nuclear renaissance",
    "BOTZ": "Robotics & AI", "ROBO": "Robotics", "AIQ": "AI & big data", "IGV": "Software", "ITA": "Aerospace & defense",
    "XAR": "Aerospace & defense, equal weight", "SHLD": "Defense tech", "GRID": "Smart grid", "IBIT": "Bitcoin",
    "WGMI": "Bitcoin miners", "FFTY": "IBD 50 leaders", "MAGS": "Magnificent 7", "QQQ": "Nasdaq-100", "SPY": "S&P 500",
    "XLK": "Tech sector", "QQQE": "Nasdaq-100 equal weight", "IWM": "Small caps",
}
LEVERAGED = {"TQQQ": "3x Nasdaq-100", "SOXL": "3x semiconductors", "TECL": "3x tech", "USD": "2x semiconductors",
             "QLD": "2x Nasdaq-100", "NVDL": "2x NVIDIA", "TSLL": "2x Tesla", "FNGU": "3x FANG+", "BITX": "2x bitcoin",
             "MSTU": "2x MicroStrategy", "CONL": "2x Coinbase"}
MARKET = ["^IRX", "^VIX"]


def universe() -> list[str]:
    return list(dict.fromkeys(t for v in THEMES.values() for t in v))


def theme_of() -> dict:
    return {t: k for k, v in THEMES.items() for t in v}


# ------------------------------------------------------------------------------------------------- data


def download(folder: Path) -> None:  # pragma: no cover - network
    import yfinance as yf

    folder.mkdir(parents=True, exist_ok=True)
    names = universe() + list(ETFS) + list(LEVERAGED) + MARKET
    raw = yf.download(names, start=START, end=pd.Timestamp(END) + pd.Timedelta(days=1), auto_adjust=True,
                      progress=False, threads=True, group_by="column")
    for f in ("Open", "High", "Low", "Close"):
        raw[f].to_parquet(folder / f"{f.lower()}.parquet")
    # the app's Breakout Rider universe (S&P 500 tech + communication stocks), to see what it held
    from sharkfin import breakout_rider as brk, data as sd

    tech = [t for t in brk.tech_universe(sd.sp500_table()) if t not in raw["Close"]]
    tr = yf.download(tech, start=START, end=pd.Timestamp(END) + pd.Timedelta(days=1), auto_adjust=True,
                     progress=False, threads=True, group_by="column")
    for f in ("Open", "High", "Low", "Close"):
        tr[f].to_parquet(folder / f"tech_{f.lower()}.parquet")


def load(folder: str | Path) -> dict:
    f = Path(folder)
    if not (f / "close.parquet").exists():
        download(f)
    c = pd.read_parquet(f / "close.parquet").sort_index()
    o = pd.read_parquet(f / "open.parquet").sort_index()
    dates = c["SPY"].dropna().index
    c, o = c.reindex(dates), o.reindex(dates)
    hi = pd.read_parquet(f / "high.parquet").sort_index().reindex(dates)
    lo = pd.read_parquet(f / "low.parquet").sort_index().reindex(dates)
    irx = c["^IRX"].ffill().rolling(5, min_periods=1).median()  # Yahoo's T-bill series has the odd bad print
    rf = (irx / 100 / 252).fillna(0.0)
    d = {"close": c, "open": o, "high": hi, "low": lo, "dates": dates, "rf": rf, "tbill": irx.dropna() / 100}
    if (f / "tech_close.parquet").exists():
        d["tech"] = {k: pd.concat([pd.read_parquet(f / f"tech_{k.lower()}.parquet").reindex(dates), x], axis=1)
                     for k, x in (("Open", o), ("High", hi), ("Low", lo), ("Close", c))}
    return d


# ------------------------------------------------------------------------------------------------- engines


def basket(d: dict, weights: pd.DataFrame, cost: float = STOCK_COST) -> pd.Series:
    """Daily returns of holding ``weights`` (rows = dates the weights were decided, at that close). The weights
    take effect from the next session's close-to-close return, so a decision never sees its own day's move.
    Weights drift with prices between decision dates; cost is charged on the turnover at each decision."""
    c = d["close"]
    names = weights.columns
    r = c[names].pct_change(fill_method=None).fillna(0.0)
    W = weights.reindex(c.index).ffill().fillna(0.0)
    cash = 1 - W.sum(axis=1).clip(upper=1)
    out = np.zeros(len(c))
    w = np.zeros(len(names))
    decided = weights.reindex(c.index).notna().any(axis=1).to_numpy()
    Wv, Rv, rf = W.to_numpy(), r.to_numpy(), d["rf"].to_numpy()
    cash_w = 0.0
    for i in range(1, len(c)):
        port = float(w @ Rv[i]) + cash_w * rf[i]
        tot = w.sum() + cash_w
        out[i] = port / tot if tot > 0 else 0.0
        w = w * (1 + Rv[i])
        cash_w = cash_w * (1 + rf[i])
        s = w.sum() + cash_w
        if s > 0:
            w, cash_w = w / s, cash_w / s
        if decided[i]:
            new = Wv[i]
            out[i] -= cost * float(np.abs(new - w).sum())
            w, cash_w = new.copy(), float(1 - new.sum())
    return pd.Series(out, index=c.index)


def month_ends(dates: pd.DatetimeIndex, every: int = 1) -> pd.DatetimeIndex:
    s = pd.Series(dates, index=dates)
    m = s.groupby([dates.year, dates.month]).last()
    return pd.DatetimeIndex(m.values[::every])


def equal_weight(d: dict, names: list[str], every: int = 1, min_hist: int = 126) -> pd.Series:
    """Hold every listed name with ``min_hist`` days of prices, equal weight, rebalanced every ``every`` months."""
    c = d["close"][[n for n in names if n in d["close"]]]
    have = c.notna().cumsum() >= min_hist
    rows = []
    for t in month_ends(c.index, every):
        ok = have.loc[t] & c.loc[t].notna()
        rows.append((ok / ok.sum()).rename(t) if ok.sum() else (ok * 0.0).rename(t))
    return basket(d, pd.DataFrame(rows), STOCK_COST)


def momentum(d: dict, names: list[str], top: int = 10, look: int = 126, skip: int = 0, every: int = 1,
             gate: str | None = None, min_hist: int = 126, cap_theme: int | None = None) -> pd.Series:
    """Each month end, buy the ``top`` names with the biggest ``look``-day gain (skipping the last ``skip`` days),
    equal weight. ``gate``: hold cash while QQQ (or SMH) closes under its 200-day. ``cap_theme``: at most that many
    names from one theme."""
    c = d["close"][[n for n in names if n in d["close"]]]
    have = c.notna().cumsum() >= max(min_hist, look + skip)
    th = theme_of()
    g = None
    if gate:
        q = d["close"][gate]
        g = q > q.rolling(200).mean()
    rows = []
    for t in month_ends(c.index, every):
        w = pd.Series(0.0, index=c.columns, name=t)
        if g is not None and not bool(g.loc[t]):
            rows.append(w)
            continue
        i = c.index.get_loc(t)
        past = c.iloc[i - skip] / c.iloc[i - skip - look] - 1
        past = past[have.loc[t] & c.loc[t].notna()].dropna().sort_values(ascending=False)
        pick, per = [], {}
        for n in past.index:
            if cap_theme and per.get(th.get(n), 0) >= cap_theme:
                continue
            pick.append(n)
            per[th.get(n)] = per.get(th.get(n), 0) + 1
            if len(pick) == top:
                break
        if pick:
            w[pick] = 1 / len(pick)
        rows.append(w)
    return basket(d, pd.DataFrame(rows), STOCK_COST)


def theme_rotation(d: dict, top_themes: int = 2, look: int = 126, gate: str | None = None) -> pd.Series:
    """Each month, rank the themes by the median ``look``-day gain of their names; hold every name of the
    ``top_themes`` best themes, equal weight."""
    c = d["close"]
    have = c.notna().cumsum() >= max(126, look)
    g = None
    if gate:
        q = c[gate]
        g = q > q.rolling(200).mean()
    allnames = [n for n in universe() if n in c]
    rows = []
    for t in month_ends(c.index):
        w = pd.Series(0.0, index=allnames, name=t)
        if g is not None and not bool(g.loc[t]):
            rows.append(w)
            continue
        i = c.index.get_loc(t)
        score = {}
        for k, v in THEMES.items():
            v = [n for n in v if n in c and have[n].iloc[i]]
            if len(v) >= 2:
                score[k] = float((c[v].iloc[i] / c[v].iloc[i - look] - 1).median())
        best = sorted(score, key=score.get, reverse=True)[:top_themes]
        pick = [n for k in best for n in THEMES[k] if n in c and have[n].iloc[i]]
        if pick:
            w[pick] = 1 / len(pick)
        rows.append(w)
    return basket(d, pd.DataFrame(rows), STOCK_COST)


def breakout_rider(d: dict, names: list[str] | None = None, slots: int = 10, breakout_days: int = 20,
                   gate: str = "QQQ", members: pd.DataFrame | None = None, panel: dict | None = None) -> pd.Series:
    """The app's Tech Breakout Rider engine (same signal, half-ATR limit buy, EMA exit, 90-day cap, 0.1% costs,
    T-bills on idle cash) on another list of stocks. ``gate``: the ETF whose 21/50-day EMA switch allows new
    trades. With no ``members`` every stock is eligible from the day it has 6 months of prices."""
    from sharkfin import breakout_rider as brk

    if panel is None:
        names = [n for n in names if n in d["close"] and d["close"][n].notna().any()]
        panel = {"Open": d["open"][names], "High": d["high"][names], "Low": d["low"][names], "Close": d["close"][names]}
    res = brk.backtest(panel, d["close"][gate], d["tbill"], slots, brk.COST_BPS, start="2020-01-01",
                       breakout_days=breakout_days, members=members)
    return res["returns"].reindex(d["dates"]).fillna(0.0), res["trades"]


def app_universe(d: dict, drop_media: bool = False, add: list[str] | None = None) -> tuple[dict, pd.DataFrame]:
    """The app's Breakout Rider stocks (S&P 500 members at the time), optionally without the media and telecom
    names (Communication Services except GOOGL/GOOG/META/NFLX), optionally plus extra always-eligible names."""
    from sharkfin import breakout_rider as brk, data as sd

    tab = sd.sp500_table()
    sec = dict(zip(tab["Symbol"], tab["Sector"]))
    T = d["tech"]
    uni = [t for t in brk.tech_universe(tab) if t in T["Close"] and T["Close"][t].notna().any()]
    if drop_media:
        keep = {"GOOGL", "GOOG", "META", "NFLX"}
        uni = [t for t in uni if sec.get(t) != "Communication Services" or t in keep]
    mem = sd.sp500_members(d["dates"], uni)
    for x in brk.TECH_EXTRA:
        if x in mem:
            mem[x] = True
    extra = [t for t in (add or []) if t not in uni and t in T["Close"] and T["Close"][t].notna().any()]
    uni = uni + extra
    for t in extra:
        mem[t] = True
    panel = {k: v.loc[:, ~v.columns.duplicated()][uni] for k, v in T.items()}
    return panel, mem.reindex(columns=uni).fillna(True)


def etf(d: dict, name: str, pos: pd.Series | None = None, lev: float = 1.0, fee: float = 0.0) -> pd.Series:
    """Daily returns of an ETF (``lev`` x its daily return, less ``fee`` a year), in it while ``pos`` (decided at
    the previous close) is 1, else T-bills."""
    r = d["close"][name].pct_change(fill_method=None)
    rf = d["rf"]
    lr = lev * r - (lev - 1) * rf - fee / 252
    if pos is None:
        return lr.fillna(0.0)
    p = pos.shift(1).fillna(0.0)
    trade = p.diff().abs().fillna(0.0)
    return (p * lr.fillna(0.0) + (1 - p) * rf - trade * ETF_COST).where(r.notna() | (p == 0), rf)


def above_200(d: dict, name: str) -> pd.Series:
    q = d["close"][name]
    return (q > q.rolling(200).mean()).astype(float)


def ema_trend(d: dict, name: str) -> pd.Series:
    q = d["close"][name]
    return (q.ewm(span=21, adjust=False).mean() > q.ewm(span=50, adjust=False).mean()).astype(float)


def etf_momentum(d: dict, names: list[str], top: int = 1, look: int = 126, gate: str | None = "QQQ") -> pd.Series:
    """Each month hold the ``top`` theme ETFs with the biggest ``look``-day gain (T-bills under ``gate``'s 200-day)."""
    c = d["close"][[n for n in names if n in d["close"]]]
    have = c.notna().cumsum() >= look + 1
    g = above_200(d, gate) if gate else None
    rows = []
    for t in month_ends(c.index):
        w = pd.Series(0.0, index=c.columns, name=t)
        if g is None or g.loc[t] > 0:
            i = c.index.get_loc(t)
            past = (c.iloc[i] / c.iloc[i - look] - 1)[have.loc[t]].dropna().sort_values(ascending=False)
            pick = list(past.index[:top])
            if pick:
                w[pick] = 1 / len(pick)
        rows.append(w)
    return basket(d, pd.DataFrame(rows), ETF_COST)


# ------------------------------------------------------------------------------------------------- grading


def windows(dates: pd.DatetimeIndex) -> dict:
    end = dates[dates <= pd.Timestamp(END)][-1]
    i = dates.get_loc(end)
    return {"Last 1 year": (dates[i - 252], end), "Last 2 years": (dates[i - 504], end),
            "Last 3 years": (dates[i - 756], end), "2022": (pd.Timestamp("2021-12-31"), pd.Timestamp("2022-12-30"))}


def grade(r: pd.Series, rf: pd.Series, a, b) -> dict:
    r = r.loc[a:b].iloc[1:].dropna()
    if len(r) < 120 or (r == 0).mean() > 0.9:
        return {}
    e = (1 + r).cumprod()
    yrs = len(r) / 252
    ex = r - rf.reindex(r.index).fillna(0.0)
    sd = r.std()
    return {"ret": float(e.iloc[-1] ** (1 / yrs) - 1), "total": float(e.iloc[-1] - 1),
            "sharpe": float(ex.mean() / sd * math.sqrt(252)) if sd > 0 else np.nan,
            "dd": float((e / e.cummax() - 1).min())}


def table(series: dict, d: dict) -> pd.DataFrame:
    w = windows(d["dates"])
    rows = {}
    for k, r in series.items():
        row = {}
        for wn, (a, b) in w.items():
            g = grade(r, d["rf"], a, b)
            if not g:
                continue
            if wn == "2022":
                row["2022"] = g["total"]
            else:
                tag = wn.replace("Last ", "").replace(" years", "y").replace(" year", "y")
                row[f"{tag} a year"] = g["ret"]
                row[f"{tag} Sharpe"] = g["sharpe"]
                row[f"{tag} worst drop"] = g["dd"]
        rows[k] = row
    t = pd.DataFrame(rows).T
    cols = [c for c in ["1y a year", "1y Sharpe", "1y worst drop", "2y a year", "2y Sharpe", "2y worst drop",
                        "3y a year", "3y Sharpe", "3y worst drop", "2022"] if c in t]
    return t[cols]


def by_year(series: dict, start: str = "2020-01-01") -> pd.DataFrame:
    return pd.DataFrame({k: (1 + v.loc[start:END]).groupby(v.loc[start:END].index.year).prod() - 1
                         for k, v in series.items()}).T


# ------------------------------------------------------------------------------------------------- runs


def run_all(d: dict) -> tuple[dict, dict]:
    """Returns (headline series, momentum grid series)."""
    s: dict[str, pd.Series] = {}
    c = d["close"]
    names = [n for n in universe() if n in c]
    for k in ["SPY", "QQQ", "SMH", "ARKK", "ARKX", "UFO", "QTUM", "NLR", "URA", "BOTZ", "AIQ", "SHLD", "XAR", "IGV",
              "FFTY", "WGMI", "IBIT", "GRID", "ARKQ", "ARKG", "ROBO", "NUKZ", "MAGS", "XSD"]:
        if k in c and c[k].notna().sum() > 200:
            s[f"{k} ({ETFS[k]})"] = etf(d, k)
    # real leveraged ETFs, held
    for k in ["TQQQ", "SOXL", "TECL", "USD", "NVDL", "FNGU"]:
        if k in c and c[k].notna().sum() > 200:
            s[f"{k} held ({LEVERAGED[k]})"] = etf(d, k)
    # leveraged with a switch (real ETFs, decided on the underlying's close)
    s["SOXL, only while SMH is over its 200-day"] = etf(d, "SOXL", above_200(d, "SMH"))
    s["TQQQ, only while QQQ is over its 200-day"] = etf(d, "TQQQ", above_200(d, "QQQ"))
    s["USD (2x chips), only while SMH is over its 200-day"] = etf(d, "USD", above_200(d, "SMH"))
    s["SOXL, only while SMH's 21-day EMA > 50-day"] = etf(d, "SOXL", ema_trend(d, "SMH"))
    s["2x ARKK (modelled), ARKK over 200-day"] = etf(d, "ARKK", above_200(d, "ARKK"), lev=2.0, fee=LEV_FEE)
    # baskets
    s["Deep-tech basket, equal weight, monthly"] = equal_weight(d, names)
    for k in ["AI chips & memory", "Quantum", "Space", "Nuclear", "Power for AI", "Optics", "AI data centers & neoclouds",
              "Drones & defense tech", "AI software", "Robots & autonomy", "Critical minerals",
              "Gene editing & AI biotech", "Batteries & EV tech", "Flying taxis", "Bitcoin"]:
        s[f"Theme basket: {k}"] = equal_weight(d, THEMES[k])
    # rules on the deep-tech list
    s["Moonshot momentum: top 10 by 6-month gain, monthly"] = momentum(d, names, 10, 126)
    s["Moonshot momentum: top 10, 6-month, QQQ 200-day switch"] = momentum(d, names, 10, 126, gate="QQQ")
    s["Moonshot momentum: top 10, 6-month, max 2 per theme, QQQ switch"] = momentum(d, names, 10, 126, gate="QQQ",
                                                                                     cap_theme=2)
    s["Moonshot momentum: top 5, 3-month, QQQ switch"] = momentum(d, names, 5, 63, gate="QQQ")
    s["Moonshot momentum: top 20, 12-1 month, QQQ switch"] = momentum(d, names, 20, 231, skip=21, gate="QQQ")
    s["Theme rotation: best 2 themes by 6-month gain"] = theme_rotation(d, 2, 126)
    s["Theme rotation: best 2 themes, QQQ switch"] = theme_rotation(d, 2, 126, gate="QQQ")
    s["Theme rotation: best 3 themes by 3-month gain, QQQ switch"] = theme_rotation(d, 3, 63, gate="QQQ")
    trades = {}
    p, mem = app_universe(d)
    s["Tech Breakout Rider (app, as is)"], trades["app"] = breakout_rider(d, panel=p, members=mem)
    p, mem = app_universe(d, drop_media=True)
    s["Breakout Rider, app list without media/telecom"], trades["no media"] = breakout_rider(d, panel=p, members=mem)
    p, mem = app_universe(d, drop_media=True, add=names)
    s["Breakout Rider, app list without media + the deep-tech list"], trades["app+deep"] = breakout_rider(
        d, panel=p, members=mem)
    s["Breakout Rider on the deep-tech list"], trades["deep"] = breakout_rider(d, names)
    s["Breakout Rider on the deep-tech list, 5 slots"], trades["deep5"] = breakout_rider(d, names, slots=5)
    s["Breakout Rider on the deep-tech list, SMH switch"], _ = breakout_rider(d, names, gate="SMH")
    themed = [k for k in ["SMH", "ARKK", "ARKX", "UFO", "QTUM", "NLR", "URA", "BOTZ", "AIQ", "SHLD", "XAR", "IGV",
                          "WGMI", "GRID", "ARKQ", "ARKG", "ROBO", "XSD", "ITA", "URNM", "ARKW", "SOXX"] if k in c]
    s["Theme-ETF momentum: best 1 of 22 theme ETFs, QQQ switch"] = etf_momentum(d, themed, 1, 126)
    s["Theme-ETF momentum: best 3 theme ETFs, QQQ switch"] = etf_momentum(d, themed, 3, 126)
    # grid for the momentum rule, to show the median as well as the best
    grid = {}
    for top in (5, 10, 20):
        for look in (63, 126, 252):
            for gate in (None, "QQQ"):
                grid[f"top {top}, {look}d, {'QQQ switch' if gate else 'no switch'}"] = momentum(d, names, top, look,
                                                                                               gate=gate)
    bgrid = {}
    for slots in (5, 10, 15):
        for bd in (20, 40):
            for gate in ("QQQ", "SMH"):
                bgrid[f"{slots} slots, {bd}-day high, {gate} switch"] = breakout_rider(d, names, slots, bd, gate)[0]
    return s, grid, bgrid, trades


def robustness(d: dict, names: list[str]) -> pd.DataFrame:
    """Breakout Rider on the deep-tech list with its 5 best stocks of the last year removed, and with each theme
    left out in turn: does the result rest on a handful of names or one theme?"""
    c = d["close"]
    a, b = windows(d["dates"])["Last 1 year"]
    gains = (c[names].loc[b] / c[names].loc[a] - 1).dropna().sort_values(ascending=False)
    rows = {}
    for k, drop in [("all names", []), ("without the year's 5 best stocks (" + ", ".join(gains.index[:5]) + ")",
                                         list(gains.index[:5])),
                    ("without the year's 10 best stocks", list(gains.index[:10]))] + \
                   [(f"without {t}", THEMES[t]) for t in THEMES]:
        r, _ = breakout_rider(d, [n for n in names if n not in drop])
        g1, g3 = grade(r, d["rf"], a, b), grade(r, d["rf"], *windows(d["dates"])["Last 3 years"])
        rows[k] = {"1y a year": g1["ret"], "1y Sharpe": g1["sharpe"], "3y a year": g3["ret"], "3y Sharpe": g3["sharpe"]}
    return pd.DataFrame(rows).T


def main(folder: str) -> None:  # pragma: no cover - needs the downloaded data
    OUT.mkdir(parents=True, exist_ok=True)
    d = load(folder)
    s, grid, bgrid, trades = run_all(d)
    mixes = {"Mix: 50% app Breakout / 50% deep-tech Breakout":
             0.5 * s["Tech Breakout Rider (app, as is)"] + 0.5 * s["Breakout Rider on the deep-tech list"]}
    s.update(mixes)  # daily-rebalanced 50/50, a slight simplification of a monthly rebalance
    t = table(s, d)
    g = table(grid, d)
    bg = table(bgrid, d)
    yr = by_year(s)
    names = [n for n in universe() if n in d["close"] and d["close"][n].notna().any()]
    rob = robustness(d, names)
    t.to_csv(OUT / "results.csv", float_format="%.4f")
    g.to_csv(OUT / "momentum_grid.csv", float_format="%.4f")
    bg.to_csv(OUT / "breakout_grid.csv", float_format="%.4f")
    yr.to_csv(OUT / "by_year.csv", float_format="%.4f")
    rob.to_csv(OUT / "breakout_robustness.csv", float_format="%.4f")
    for k, tr in trades.items():
        tr.to_csv(OUT / f"trades_{k.replace(' ', '_').replace('+', '_')}.csv", index=False, float_format="%.4f")
    a, b = windows(d["dates"])["Last 1 year"]
    a3 = windows(d["dates"])["Last 3 years"][0]
    c = d["close"]
    stocks = pd.DataFrame({"theme": pd.Series(theme_of()).reindex(names),
                           "1y": c[names].loc[b] / c[names].loc[a] - 1,
                           "3y": c[names].loc[b] / c[names].loc[a3] - 1,
                           "first day": c[names].apply(lambda x: x.first_valid_index())})
    stocks.sort_values("1y", ascending=False).to_csv(OUT / "stocks.csv", float_format="%.4f")
    pd.DataFrame(s).loc["2023-01-01":END].to_csv(OUT / "daily_returns.csv", float_format="%.6g")
    missing = [n for n in universe() + list(ETFS) + list(LEVERAGED) if n not in c or c[n].notna().sum() < 100]
    with pd.option_context("display.width", 250, "display.max_columns", 40, "display.max_colwidth", 70):
        print(t.round(3).to_string())
        print(g.round(3).to_string(), "\nmomentum grid median\n", g.median(numeric_only=True).round(3))
        print(bg.round(3).to_string(), "\nbreakout grid median\n", bg.median(numeric_only=True).round(3))
        print(yr.round(3).to_string())
        print(rob.round(3).to_string())
        print("missing:", missing)


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1] if len(sys.argv) > 1 else ".lab8")
