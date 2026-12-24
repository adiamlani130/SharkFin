"""Overnight lab: what 23-hour US stock trading (Nasdaq / NYSE Arca night sessions from Dec 6 2026) changes, and
which overnight edges survive costs. Research only; nothing here feeds the app.

Data: research.overnight_data (cache .lab5/). Every rule here decides with what was known at the decision time and
fills at a later price:
- Daily rules decide on the close (or earlier) and fill at the next session price named in the rule.
- Hourly rules decide on a bar's close and fill at the NEXT bar's open (or later), never inside the signal bar.
- Picks (thresholds, which variant) are made on an early window and graded on a later one; both are reported.
Costs are stated per rule; overnight spreads come from real Blue Ocean quotes (spreads()).

Run: python -m research.overnight_lab  (writes CSVs to OUT and prints the tables used in the write-up).
"""

from __future__ import annotations

import os
from pathlib import Path

import numpy as np
import pandas as pd

from research.overnight_data import CACHE, EARN_PATH, ETFS, MEGA, NY

OUT = Path(os.environ.get("OVERNIGHT_OUT", CACHE / "results"))
YEAR = 252


def _load(name):
    return pd.read_pickle(CACHE / name)


def stats(r: pd.Series, per_year: float = YEAR) -> dict:
    r = r.dropna()
    if len(r) < 5:
        return {"n": len(r)}
    eq = (1 + r).cumprod()
    yrs = len(r) / per_year
    return {"n": len(r), "cagr": eq.iloc[-1] ** (1 / yrs) - 1 if eq.iloc[-1] > 0 else -1.0,
            "vol": r.std() * np.sqrt(per_year), "sharpe": r.mean() / r.std() * np.sqrt(per_year) if r.std() else np.nan,
            "max_dd": (eq / eq.cummax() - 1).min(), "hit": (r > 0).mean(), "avg_bps": r.mean() * 1e4}


def tstat(x: pd.Series) -> float:
    x = x.dropna()
    return x.mean() / x.std() * np.sqrt(len(x)) if len(x) > 2 and x.std() else np.nan


# ---------------------------------------------------------------------------------------------------------------
# A. Daily: overnight (close -> open) vs day (open -> close), 1993-2026
# ---------------------------------------------------------------------------------------------------------------

def split(df: pd.DataFrame) -> pd.DataFrame:
    o, c = df["Open"], df["Close"]
    out = pd.DataFrame({"night": o / c.shift() - 1, "day": c / o - 1, "hold": c / c.shift() - 1})
    out["gap_days"] = (df.index.to_series().diff().dt.days).values
    return out.dropna()


def decomposition(daily: dict, cost_bps: float = 1.0) -> pd.DataFrame:
    """Annual return and Sharpe of holding only nights, only days, or all the time, by era. Cost: cost_bps a side,
    one round trip a day for the night/day legs."""
    rows = []
    eras = [("1993-2005", "1993", "2005"), ("2006-2015", "2006", "2015"), ("2016-2026", "2016", "2026"),
            ("All", "1993", "2026")]
    for sym in ETFS + MEGA:
        if sym not in daily:
            continue
        s = split(daily[sym])
        for era, a, b in eras:
            x = s.loc[a:b]
            if len(x) < 250:
                continue
            for leg in ("night", "day", "hold"):
                r = x[leg] - (2 * cost_bps / 1e4 if leg != "hold" else 0)
                st = stats(r)
                rows.append({"sym": sym, "era": era, "leg": leg, **st, "gross_bps": x[leg].mean() * 1e4})
    return pd.DataFrame(rows)


def weekend_table(daily: dict) -> pd.DataFrame:
    """Average night by which night it is: Mon-Thu nights vs the weekend (Fri close -> Mon open) vs holidays."""
    rows = []
    for sym in ["SPY", "QQQ", "IWM", "TQQQ", "NVDA", "TSLA", "AAPL"]:
        s = split(daily[sym]).loc["2006":]
        kind = np.where(s.gap_days == 1, "weeknight", np.where((s.index.dayofweek == 0) & (s.gap_days == 3),
                                                                 "weekend", "holiday/long"))
        for k in ["weeknight", "weekend", "holiday/long"]:
            for era, a, b in [("2006-2015", "2006", "2015"), ("2016-2026", "2016", "2026")]:
                x = s.loc[a:b][kind[(s.index >= a) & (s.index <= b + "-12-31")] == k]["night"]
                rows.append({"sym": sym, "night": k, "era": era, "n": len(x), "avg_bps": x.mean() * 1e4,
                             "sd_bps": x.std() * 1e4, "t": tstat(x), "hit": (x > 0).mean()})
    return pd.DataFrame(rows)


def night_rules(daily: dict) -> pd.DataFrame:
    """Conditional nights, picked on 2006-2015 and graded 2016-2026. All conditions use the day's own close or earlier
    (decision at the close; in practice decide at 15:50 with a market-on-close order, or after 16:00 in the late
    session at a slightly worse price)."""
    vix = daily["^VIX"]["Close"]
    rows = []
    for sym in ["SPY", "QQQ", "IWM", "TQQQ", "SOXL", "UPRO"]:
        df = daily[sym]
        s = split(df)
        day_ret = (df["Close"] / df["Open"] - 1).reindex(s.index)
        ibs = ((df["Close"] - df["Low"]) / (df["High"] - df["Low"]).replace(0, np.nan)).reindex(s.index)
        trend = (df["Close"] > df["Close"].rolling(200).mean()).reindex(s.index)
        v = vix.reindex(df.index).ffill().reindex(s.index)
        # signal known at close t, applies to night t -> t+1
        conds = {
            "every night": pd.Series(True, index=s.index),
            "down day (close<open)": day_ret < 0,
            "down day > 1%": day_ret < -0.01,
            "weak close (IBS<0.2)": ibs < 0.2,
            "strong close (IBS>0.8)": ibs > 0.8,
            "VIX >= 20": v >= 20,
            "VIX < 15": v < 15,
            "above 200d": trend,
            "below 200d": ~trend,
            "weak close & above 200d": (ibs < 0.2) & trend,
            "Friday close (weekend)": pd.Series(s.index.dayofweek == 4, index=s.index),
        }
        nxt = s["night"].shift(-1)  # the night after day t
        for name, c in conds.items():
            for era, a, b in [("2006-2015 (pick)", "2006", "2015"), ("2016-2026 (test)", "2016", "2026")]:
                x = nxt[c.fillna(False)].loc[a:b]
                rows.append({"sym": sym, "rule": name, "era": era, "n": len(x), "avg_bps": x.mean() * 1e4,
                             "t": tstat(x), "hit": (x > 0).mean(),
                             "share_of_nights": len(x) / max(len(nxt.loc[a:b]), 1)})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------------------------------------------
# B. Hourly: where inside the 16:00 -> 09:30 gap the move happens (SIP 2016+, BOATS Sep 2024+)
# ---------------------------------------------------------------------------------------------------------------

def segments(sip: pd.DataFrame, daily: pd.DataFrame | None = None, boats: pd.DataFrame | None = None) -> pd.DataFrame:
    """Per symbol and session date D (the regular session that ends the gap), prices at:
    c16_prev (official close of the session before), p20_prev (last trade before 20:00 that evening),
    p04 (first trade at or after 04:00 on D: the 04:00 bar's open), p09 (09:00 bar open, the last half hour of
    pre-market), o930 (official open), c16 (official close). Official open/close come from Alpaca daily bars when
    given (they hold regular-hours trades only); otherwise the 9:00 bar's close and the 15:00 bar's close stand in.
    BOATS (overnight venue) adds b_first (first 20:00-21:00 trade) and b_last (last 03:00-04:00 trade)."""
    out = []
    dd = None
    if daily is not None and not daily.empty:
        dd = daily.assign(day=daily.t.dt.normalize()).set_index(["sym", "day"])
    for sym, g in sip.groupby("sym"):
        g = g.sort_values("t")
        day = g.t.dt.normalize()
        hr = g.t.dt.hour
        f = pd.DataFrame({"day": day, "hr": hr, "o": g.o, "c": g.c, "v": g.v}).reset_index(drop=True)
        reg = f[(f.hr >= 9) & (f.hr < 16)]
        if dd is not None and sym in dd.index.get_level_values(0):
            dsym = dd.loc[sym]
            reg_open, reg_close = dsym.o, dsym.c
        else:
            reg_open = f[f.hr == 9].groupby("day").c.first()
            reg_close = f[f.hr == 15].groupby("day").c.last()
        late = f[(f.hr >= 16) & (f.hr < 20)].groupby("day").c.last()
        early_o = f[(f.hr >= 4) & (f.hr < 9)].groupby("day").o.first()
        p09 = f[f.hr == 8].groupby("day").c.last()
        late_v = f[(f.hr >= 16) & (f.hr < 20)].groupby("day").v.sum()
        early_v = f[(f.hr >= 4) & (f.hr < 9)].groupby("day").v.sum()
        reg_v = reg.groupby("day").v.sum()
        idx = reg_v.index.intersection(reg_close.index)
        df = pd.DataFrame({"c16_prev": reg_close.reindex(idx).shift(), "p20_prev": late.reindex(idx).shift(),
                           "p04": early_o.reindex(idx), "p09": p09.reindex(idx),
                           "o930": reg_open.reindex(idx), "c16": reg_close.reindex(idx),
                           "late_vol_prev": late_v.reindex(idx).shift(), "early_vol": early_v.reindex(idx),
                           "reg_vol": reg_v.reindex(idx)}, index=idx)
        df["sym"] = sym
        out.append(df)
    seg = pd.concat(out).sort_index(kind="stable")
    seg["late"] = seg.p20_prev / seg.c16_prev - 1          # 16:00 -> 20:00 (old after-hours)
    seg["gap_20_04"] = seg.p04 / seg.p20_prev - 1           # 20:00 -> 04:00 (the new night session)
    seg["early"] = seg.o930 / seg.p04 - 1                   # 04:00 -> 09:30 (old pre-market)
    seg["night_total"] = seg.o930 / seg.c16_prev - 1
    seg["day"] = seg.c16 / seg.o930 - 1
    if boats is not None and not boats.empty:
        b = boats.copy()
        b["hr"] = b.t.dt.hour
        # bars from 20:00 on belong to the next session date's gap
        b["day"] = (b.t + pd.Timedelta(hours=5)).dt.normalize()
        first = b[b.hr.isin([20, 21])].groupby(["sym", "day"]).o.first()
        last = b[b.hr.isin([2, 3])].groupby(["sym", "day"]).c.last()
        vol = b.groupby(["sym", "day"]).v.sum()
        key = pd.MultiIndex.from_arrays([seg.sym, seg.index])
        seg["b_first"] = first.reindex(key).values
        seg["b_last"] = last.reindex(key).values
        seg["boats_vol"] = vol.reindex(key).values
    return seg


def segment_table(seg: pd.DataFrame, start="2016") -> pd.DataFrame:
    rows = []
    for sym, g in seg.loc[start:].groupby("sym"):
        g = g.dropna(subset=["late", "gap_20_04", "early", "day"])
        if len(g) < 200:
            continue
        row = {"sym": sym, "n": len(g)}
        for k in ["late", "gap_20_04", "early", "night_total", "day"]:
            row[k + "_bps"] = g[k].mean() * 1e4
            row[k + "_t"] = tstat(g[k])
            row[k + "_sd"] = g[k].std() * 1e4
        row["late_vol_share"] = (g.late_vol_prev / g.reg_vol).median()
        row["early_vol_share"] = (g.early_vol / g.reg_vol).median()
        rows.append(row)
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------------------------------------------
# C. Real overnight spreads (Blue Ocean quotes) vs day and extended hours
# ---------------------------------------------------------------------------------------------------------------

HOUR_NAMES = {10.0: "10:00 regular", 15.9: "15:54 regular", 17.0: "17:00 late", 19.5: "19:30 late",
              20.5: "20:30 night", 22.0: "22:00 night", 25.0: "01:00 night", 27.5: "03:30 night",
              28.5: "04:30 early", 32.0: "08:00 early"}


def spread_table(sp: pd.DataFrame) -> pd.DataFrame:
    t = sp.pivot_table(index="sym", columns="hour", values="spread_bps", aggfunc="median")
    t.columns = [HOUR_NAMES.get(c, c) for c in t.columns]
    return t


# ---------------------------------------------------------------------------------------------------------------
# D. Futures lead the night: does NQ/ES's move predict the next hours of QQQ/stock overnight prices?
# ---------------------------------------------------------------------------------------------------------------

def lead_lag(fut: dict, boats: pd.DataFrame, sip: pd.DataFrame) -> pd.DataFrame:
    """Hourly, 2024-09 on. Regress each symbol's NEXT-hour return on the last hour's NQ futures return minus its own
    (the catch-up gap). Fills at the next bar open; reports the gross edge per trade so the spread can be compared."""
    nq = fut["NQ=F"]["Close"]
    nq.index = nq.index.tz_convert(NY)
    bars = pd.concat([sip[sip.t >= "2024-09-01"], boats]).drop_duplicates(["sym", "t"]).sort_values(["sym", "t"])
    rows = []
    for sym, g in bars.groupby("sym"):
        g = g.set_index("t")
        g = g[~g.index.duplicated()]
        hr = g.index.hour
        night = (hr >= 20) | (hr < 4)
        nq_h = nq.reindex(g.index, method="ffill")
        own = g.c.pct_change()
        f = nq_h.pct_change()
        nxt = g.o.shift(-2) / g.o.shift(-1) - 1      # enter next bar open, exit the bar after's open
        gap = (f - own)
        for label, mask in [("night 20:00-04:00", night), ("late+early", ~night & ((hr >= 16) | (hr < 9))),
                            ("regular", (hr >= 9) & (hr < 16))]:
            x = pd.DataFrame({"gap": gap, "nxt": nxt, "v": g.v})[mask].dropna()
            x = x[np.isfinite(x.gap)]
            if len(x) < 200:
                continue
            beta = np.polyfit(x.gap, x.nxt, 1)[0]
            big = x[x.gap.abs() > x.gap.abs().quantile(0.9)]
            edge = (np.sign(big.gap) * big.nxt).mean() * 1e4
            rows.append({"sym": sym, "window": label, "n": len(x), "beta": beta,
                         "corr": np.corrcoef(x.gap, x.nxt)[0, 1], "top10pct_edge_bps": edge,
                         "top10pct_t": tstat(np.sign(big.gap) * big.nxt), "median_bar_vol": x.v.median()})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------------------------------------------
# E. Earnings outside regular hours: does the first after-hours / overnight reaction keep going?
# ---------------------------------------------------------------------------------------------------------------

def earnings_paths(earn: pd.DataFrame, sip: pd.DataFrame, boats: pd.DataFrame,
                   daily: pd.DataFrame | None = None) -> pd.DataFrame:
    """For each report released after the close (16:00) or before the open: prices at fixed checkpoints.
    After-close reports: c16 (report day close), p17 (16:00-17:00 bar close: the first hour of reaction),
    p20 (19:00 bar close), n21 (BOATS 21:00 bar close), n03 (BOATS 03:00 bar close), pre9 (09:00 pre-market open
    proxy = 08:00 bar close), o930 (next regular open), c16n (next close), c5 (close 5 sessions later).
    Pre-open reports (05:00-08:00 stamps): c16 (prior close), first (bar after the stamp), o930, c16n, c5."""
    bars = pd.concat([sip, boats]).drop_duplicates(["sym", "t"]).sort_values(["sym", "t"])
    by = {s: g.set_index("t") for s, g in bars.groupby("sym")}
    reg = {s: g[(g.index.hour >= 9) & (g.index.hour < 16)] for s, g in by.items()}
    off = {}
    if daily is not None:
        off = {s: g.assign(day=g.t.dt.normalize()).set_index("day") for s, g in daily.groupby("sym")}
    rows = []
    for _, e in earn.iterrows():
        g = by.get(e.sym)
        if g is None:
            continue
        ts = pd.Timestamp(e.ts).tz_convert(NY)
        after = ts.hour >= 16
        rg = reg[e.sym]
        days = rg.index.normalize().unique()
        if after:
            d0 = ts.normalize()
        else:
            prior = days[days < ts.normalize()]
            if len(prior) == 0:
                continue
            d0 = prior[-1]
        later = days[days > d0]
        if d0 not in days or len(later) < 6:
            continue
        d1, d5 = later[0], later[4]

        def px(t0, t1, field="c", last=True):
            w = g[(g.index >= t0) & (g.index < t1)]
            if w.empty:
                return np.nan
            return w[field].iloc[-1] if last else w[field].iloc[0]
        c16 = px(d0 + pd.Timedelta(hours=15), d0 + pd.Timedelta(hours=16))
        row = {"sym": e.sym, "ts": ts, "after_close": after, "c16": c16,
               "surprise": e.surprise, "implied_move": e.implied_move}
        if after:
            row.update(p17=px(d0 + pd.Timedelta(hours=16), d0 + pd.Timedelta(hours=17)),
                       e17=px(d0 + pd.Timedelta(hours=17), d0 + pd.Timedelta(hours=18), "o", last=False),
                       e18=px(d0 + pd.Timedelta(hours=18), d0 + pd.Timedelta(hours=19), "o", last=False),
                       p20=px(d0 + pd.Timedelta(hours=19), d0 + pd.Timedelta(hours=20)),
                       n21=px(d0 + pd.Timedelta(hours=21), d0 + pd.Timedelta(hours=22)),
                       n03=px(d1 + pd.Timedelta(hours=3), d1 + pd.Timedelta(hours=4)))
        else:
            row.update(p17=px(ts, ts + pd.Timedelta(hours=1)),
                       e17=px(ts + pd.Timedelta(hours=1), ts + pd.Timedelta(hours=2), "o", last=False),
                       e18=np.nan, p20=np.nan, n21=np.nan, n03=np.nan)
        row.update(pre9=px(d1 + pd.Timedelta(hours=8), d1 + pd.Timedelta(hours=9)),
                   o930=px(d1 + pd.Timedelta(hours=9), d1 + pd.Timedelta(hours=10), "o", last=False),
                   c16n=px(d1 + pd.Timedelta(hours=15), d1 + pd.Timedelta(hours=16)),
                   c5=px(d5 + pd.Timedelta(hours=15), d5 + pd.Timedelta(hours=16)))
        od = off.get(e.sym)
        if od is not None and d1 in od.index and d5 in od.index and d0 in od.index:
            # official 09:30 open and 16:00 closes (Alpaca daily bars hold regular-hours trades only)
            row.update(c16=od.loc[d0, "c"], o930=od.loc[d1, "o"], c16n=od.loc[d1, "c"], c5=od.loc[d5, "c"])
        rows.append(row)
    return pd.DataFrame(rows)


def earnings_table(p: pd.DataFrame, cost_bps: float = 20.0) -> pd.DataFrame:
    """Trade in the direction of the first-hour reaction, entering at each later checkpoint, exiting at the next
    close or 5 sessions later. cost_bps is a round trip (half-spread in and out plus slippage)."""
    rows = []
    for after in (True, False):
        g = p[p.after_close == after].copy()
        g["first"] = g.p17 / g.c16 - 1
        sign = np.sign(g["first"])
        big = g["first"].abs() >= 0.04
        # p17 is only the signal (first hour's last trade); trades start at the NEXT bar's first trade (e17)
        entries = ["e17", "e18", "p20", "n21", "n03", "pre9", "o930"] if after else ["e17", "pre9", "o930"]
        for ent in entries:
            for ex in ["o930", "c16n", "c5"]:
                if entries.index(ent) >= (entries.index(ex) if ex in entries else 99):
                    continue
                r = sign * (g[ex] / g[ent] - 1) - cost_bps / 1e4
                for label, m in [("all", pd.Series(True, index=g.index)), ("first move >= 4%", big),
                                 ("first move >= 4%, up", big & (sign > 0)), ("first move >= 4%, down", big & (sign < 0)),
                                 ("first move >= 4%, 2024", big & (g.ts.dt.year == 2024)),
                                 ("first move >= 4%, 2025-26", big & (g.ts.dt.year >= 2025))]:
                    x = r[m].dropna()
                    rows.append({"release": "after close" if after else "before open", "entry": ent, "exit": ex,
                                 "subset": label, "n": len(x), "avg_bps": x.mean() * 1e4, "median_bps": x.median() * 1e4,
                                 "t": tstat(x), "hit": (x > 0).mean()})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------------------------------------------
# F. News that lands outside regular hours (Alpaca news, Apr-Nov 2026): reaction and follow-through by type
# ---------------------------------------------------------------------------------------------------------------

TOPICS = {
    "patent / IP": r"\bpatent|(?-i:\bITC\b)|infring|intellectual property",
    "FDA / trial": r"\bFDA\b|phase [123]|trial|approval of|PDUFA|clinical",
    "M&A": r"acquir|merger|to buy |takeover|buyout|deal to",
    "guidance / earnings": r"guidance|outlook|earnings|results|quarter|EPS|revenue",
    "contract / partnership": r"contract|partnership|agreement|collaborat|award",
    "analyst rating": r"upgrade|downgrade|price target|initiat",
    "offering / dilution": r"offering|priced|private placement|ATM program",
    "legal / regulatory": r"lawsuit|sue|probe|investigation|SEC |DOJ|antitrust|fine",
}


def classify(headline: str) -> str:
    import re
    for k, pat in TOPICS.items():
        if re.search(pat, headline, flags=re.I):
            return k
    return "other"


def news_events(nw: pd.DataFrame, bars: pd.DataFrame, max_symbols: int = 1) -> pd.DataFrame:
    """One row per single-symbol headline stamped outside 09:30-16:00 on a symbol we have hourly bars for.
    Reaction is measured from the last price before the stamp (pre), the first bar that starts after the stamp
    (entry = that bar's close, i.e. you need up to an hour to act), the next 09:30 open and the next 16:00 close."""
    nw = nw[nw.symbols.str.count(",") < max_symbols].copy()
    nw["sym"] = nw.symbols
    by = {s: g.set_index("t").sort_index() for s, g in bars.groupby("sym")}
    nw = nw[nw.sym.isin(by)]
    hr = nw.t.dt.hour + nw.t.dt.minute / 60
    nw = nw[(hr < 9.5) | (hr >= 16) | (nw.t.dt.dayofweek >= 5)]
    rows = []
    for _, n in nw.iterrows():
        g = by[n.sym]
        before = g[g.index + pd.Timedelta(hours=1) <= n.t]
        after = g[g.index > n.t]
        if before.empty or len(after) < 2:
            continue
        reg = after[(after.index.hour + after.index.minute / 60 >= 9.5) & (after.index.hour < 16)]
        if reg.empty:
            reg = after[(after.index.hour >= 9) & (after.index.hour < 16)]
        if reg.empty:
            continue
        d1 = reg.index[0].normalize()
        o930 = reg.o.iloc[0]
        c16 = reg[reg.index.normalize() == d1].c.iloc[-1]
        rows.append({"sym": n.sym, "t": n.t, "headline": n.headline, "topic": classify(n.headline),
                     "overnight": (n.t.hour >= 20) or (n.t.hour < 4) or n.t.dayofweek >= 5,
                     "pre": before.c.iloc[-1], "entry": after.c.iloc[0], "entry_vol": after.v.iloc[0],
                     "o930": o930, "c16": c16})
    ev = pd.DataFrame(rows)
    ev["react"] = ev.entry / ev.pre - 1
    ev["to_open"] = ev.o930 / ev.entry - 1
    ev["to_close"] = ev.c16 / ev.entry - 1
    return ev


def news_table(ev: pd.DataFrame, cost_bps: float = 20.0) -> pd.DataFrame:
    rows = []
    for (topic, night), g in ev.groupby(["topic", "overnight"]):
        for label, m in [("all", g.react.abs() >= 0), ("react >= 3%", g.react.abs() >= 0.03)]:
            x = g[m]
            if len(x) < 5:
                continue
            follow = np.sign(x.react) * x.to_close - cost_bps / 1e4
            rows.append({"topic": topic, "when": "20:00-04:00 or weekend" if night else "16-20 / 04-09:30",
                         "subset": label, "n": len(x), "abs_react_bps": x.react.abs().mean() * 1e4,
                         "follow_to_open_bps": (np.sign(x.react) * x.to_open).mean() * 1e4,
                         "follow_to_close_net_bps": follow.mean() * 1e4, "t": tstat(follow), "hit": (follow > 0).mean()})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------------------------------------------
# G. Holding only the night-session window, the Blue Ocean check, Sunday nights, S&P 500 overnight persistence
# ---------------------------------------------------------------------------------------------------------------

# Round-trip cost (bps) to enter around 19:00-20:00 and exit around 04:00, from the measured spreads
# (half the 19:30 spread + half the 04:30 spread).
NIGHT_COST = {"SPY": 0.8, "QQQ": 1.0, "IWM": 2.1, "TQQQ": 2.3, "AAPL": 6.0, "NVDA": 2.9, "TSLA": 5.3}


def _hour_vwap(g: pd.DataFrame, h: int) -> pd.Series:
    return g[g.t.dt.hour == h].assign(day=lambda z: z.t.dt.normalize()).set_index("day").vw


def night_session_hold(sip: pd.DataFrame, daily: pd.DataFrame) -> pd.DataFrame:
    """Buy across the 19:00 hour (its VWAP), sell across the 04:00 hour, every night, vs close->open in the auctions
    (1 bp a side) and buy & hold. A night with no trades in either hour counts as flat (no trade)."""
    rows = []
    for sym, cost in NIGHT_COST.items():
        g = sip[sip.sym == sym]
        d = daily[daily.sym == sym].assign(day=lambda z: z.t.dt.normalize()).set_index("day")
        ibs = (d.c - d.l) / (d.h - d.l)
        df = pd.DataFrame({"c16p": d.c.shift(), "vw19p": _hour_vwap(g, 19).reindex(d.index).shift(),
                           "vw4": _hour_vwap(g, 4).reindex(d.index), "o": d.o, "c": d.c, "ibs_p": ibs.shift()}).iloc[1:]
        sess = (df.vw4 / df.vw19p - 1 - cost / 1e4).fillna(0)
        cto = (df.o / df.c16p - 1 - 2 / 1e4).fillna(0)
        hold = df.c / df.c16p - 1
        weak = df.ibs_p < 0.2
        for era, a, b in [("2016-20", "2016", "2020"), ("2021-26", "2021", "2026")]:
            for name, r in [("night session 19h->04h", sess), ("close->open", cto),
                            ("night session, weak close only", sess.where(weak, 0)), ("buy & hold", hold)]:
                st = stats(r.loc[a:b])
                rows.append({"sym": sym, "era": era, "rule": name, **{k: st[k] for k in ["cagr", "sharpe", "max_dd", "vol"]}})
    return pd.DataFrame(rows)


def boats_night(boats: pd.DataFrame, sip: pd.DataFrame, spreads: pd.DataFrame,
                syms=("SPY", "QQQ", "IWM", "TQQQ", "AAPL", "NVDA", "TSLA", "AMD", "PLTR", "COIN", "SMCI")) -> pd.DataFrame:
    """On the venue itself (Blue Ocean, Sep 2024 on): 20:00-hour VWAP -> 03:00-hour VWAP, against the measured
    overnight spread (crossing it once in, once out costs about one full spread)."""
    bsp = spreads[spreads.feed == "boats"].groupby("sym").spread_bps.median()
    rows = []
    for sym in syms:
        x = boats[boats.sym == sym].copy()
        x["hr"], x["day"] = x.t.dt.hour, (x.t + pd.Timedelta(hours=5)).dt.normalize()
        r = (x[x.hr == 3].set_index("day").vw / x[x.hr == 20].set_index("day").vw - 1).dropna()
        dol = (x.v * x.vw).groupby(x.day).sum()
        g = sip[sip.sym == sym]
        s = (_hour_vwap(g, 4) / _hour_vwap(g, 19).shift(1) - 1).loc["2024-09":]
        rows.append({"sym": sym, "nights": len(r), "boats_20_to_03_bps": r.mean() * 1e4, "t": tstat(r),
                     "sd_bps": r.std() * 1e4, "spread_bps": bsp.get(sym, np.nan),
                     "net_bps": r.mean() * 1e4 - bsp.get(sym, np.nan), "sip_19_to_04_same_nights_bps": s.mean() * 1e4,
                     "median_night_dollar_vol_musd": dol.median() / 1e6})
    return pd.DataFrame(rows)


def sunday_open(boats: pd.DataFrame, daily: pd.DataFrame, syms=("SPY", "QQQ", "IWM", "TQQQ", "NVDA", "TSLA", "AAPL",
                "AMD", "META", "AMZN", "MSFT", "GOOGL", "PLTR", "COIN", "MU", "AVGO")) -> pd.DataFrame:
    """Sunday 20:00-hour VWAP vs Friday's close (the weekend gap), and what follows to Monday's open and close."""
    rows = []
    for sym in syms:
        x = boats[(boats.sym == sym) & (boats.t.dt.dayofweek == 6) & (boats.t.dt.hour == 20)]
        d = daily[daily.sym == sym].assign(day=lambda z: z.t.dt.normalize()).set_index("day")
        for _, r in x.iterrows():
            mon = r.t.normalize() + pd.Timedelta(days=1)
            prev = d.index[d.index < r.t.normalize()]
            if mon not in d.index or len(prev) == 0:
                continue
            rows.append({"sym": sym, "day": mon, "gap": r.vw / d.loc[prev[-1], "c"] - 1,
                         "to_open": d.loc[mon, "o"] / r.vw - 1, "mon_day": d.loc[mon, "c"] / d.loc[mon, "o"] - 1})
    return pd.DataFrame(rows)


def sunday_table(w: pd.DataFrame) -> pd.DataFrame:
    """Follow-through of the Sunday gap; t-stats are on weekend averages (symbols move together)."""
    rows = []
    for th in (0.0, 0.01, 0.02):
        z = w[w.gap.abs() >= th].assign(f=lambda q: np.sign(q.gap) * q.to_open,
                                         f2=lambda q: np.sign(q.gap) * (q.to_open + q.mon_day))
        g = z.groupby("day")[["f", "f2"]].mean()
        rows.append({"min_gap": th, "pairs": len(z), "weekends": len(g), "to_monday_open_bps": g.f.mean() * 1e4,
                     "t_by_weekend": tstat(g.f), "to_monday_close_bps": g.f2.mean() * 1e4, "t2_by_weekend": tstat(g.f2)})
    return pd.DataFrame(rows)


def overnight_persistence(px: dict, look: int = 21) -> pd.DataFrame:
    """S&P 500 members of the day (Yahoo prices; delisted names are mostly missing, so this is survivor-tilted).
    At each month end rank members by their average overnight return over the last `look` sessions; report the next
    month's night and day returns of the top and bottom tenth and of all members (equal weight, gross)."""
    from sharkfin import data
    O, C = px["Open"], px["Close"]
    C = C.loc["2007-06":]
    O = O.reindex_like(C)
    mem = data.sp500_members(C.index, C.columns).reindex(index=C.index, columns=C.columns).fillna(False).astype(bool)
    night = (O / C.shift() - 1).where(lambda z: z.abs() < 0.5)
    day = (C / O - 1).where(lambda z: z.abs() < 0.5)
    sig = night.rolling(look, min_periods=int(look * 0.8)).mean()
    me = C.index.to_series().groupby(C.index.to_period("M")).last()
    rows = []
    for i in range(len(me) - 1):
        d0, d1 = me.iloc[i], me.iloc[i + 1]
        s = sig.loc[d0][mem.loc[d0]].dropna()
        if len(s) < 200:
            continue
        q = pd.qcut(s.rank(method="first"), 10, labels=False)
        per = C.index[(C.index > d0) & (C.index <= d1)]
        for dec, names in [("bottom tenth", q[q == 0].index), ("top tenth", q[q == 9].index), ("all", s.index)]:
            rows.append({"month": d1, "group": dec, "n_days": len(per),
                         "night": night.loc[per, names].mean(axis=1).add(1).prod() - 1,
                         "day": day.loc[per, names].mean(axis=1).add(1).prod() - 1})
    r = pd.DataFrame(rows)
    out = []
    for era, a, b in [("2008-2015", "2008", "2015-12-31"), ("2016-2026", "2016", "2026-12-31")]:
        x = r[(r.month >= a) & (r.month <= b)]
        for grp, g in x.groupby("group"):
            out.append({"era": era, "group": grp, "night_pct_yr": g.night.mean() * 1200, "day_pct_yr": g.day.mean() * 1200,
                        "night_bps_per_night": (g.night / g.n_days).mean() * 1e4, "t_night": tstat(g.night)})
    return pd.DataFrame(out)


def night_portfolios(daily: dict) -> pd.DataFrame:
    """Daily (Yahoo, 2006 on): hold only selected nights (close -> next open, auction fills, cost a side as given) vs
    buy & hold. Rules decide at the close."""
    rows = []
    for sym, cost in [("QQQ", 1), ("SPY", 1), ("TQQQ", 2), ("UPRO", 2), ("SOXL", 3)]:
        df = daily[sym]
        s = split(df)
        ibs = ((df.Close - df.Low) / (df.High - df.Low)).reindex(s.index)
        tr = (df.Close > df.Close.rolling(200).mean()).reindex(s.index)
        nxt = s.night.shift(-1)
        for name, c in [("every night", pd.Series(True, index=s.index)), ("weak close IBS<0.2", ibs < 0.2),
                        ("above 200d", tr), ("weak close & above 200d", (ibs < 0.2) & tr)]:
            r = (nxt - 2 * cost / 1e4).where(c, 0.0)
            for era, a, b in [("2006-15", "2006", "2015"), ("2016-26", "2016", "2026")]:
                st = stats(r.loc[a:b])
                rows.append({"sym": sym, "rule": name, "era": era, **{k: st[k] for k in ["cagr", "sharpe", "max_dd"]},
                             "in_market": c.loc[a:b].mean()})
        for era, a, b in [("2006-15", "2006", "2015"), ("2016-26", "2016", "2026")]:
            st = stats(s.hold.loc[a:b])
            rows.append({"sym": sym, "rule": "buy & hold", "era": era, **{k: st[k] for k in ["cagr", "sharpe", "max_dd"]},
                         "in_market": 1.0})
    return pd.DataFrame(rows)


def segments_vwap(sip: pd.DataFrame, daily: pd.DataFrame, syms=("SPY", "QQQ", "IWM", "TQQQ", "AAPL", "NVDA", "TSLA")):
    """Where the 16:00 -> 09:30 move happens, using hour VWAPs (less sensitive to one stray print than last trades):
    close -> 16h VWAP -> 19h VWAP -> 04h VWAP (the night-session window) -> 08h VWAP -> official open -> close."""
    rows = []
    for sym in syms:
        g = sip[sip.sym == sym]
        d = daily[daily.sym == sym].assign(day=lambda z: z.t.dt.normalize()).set_index("day")
        v = {h: _hour_vwap(g, h).reindex(d.index) for h in (4, 8, 16, 19)}
        x = pd.DataFrame({"c16p": d.c.shift(), "v16p": v[16].shift(), "v19p": v[19].shift(), "v4": v[4], "v8": v[8],
                          "o": d.o, "c": d.c}).dropna()
        for era, a, b in [("2016-20", "2016", "2020"), ("2021-26", "2021", "2026")]:
            y = x.loc[a:b]
            for k, r in {"16:00 close -> 16h": y.v16p / y.c16p - 1, "16h -> 19h": y.v19p / y.v16p - 1,
                         "19h -> 04h (night session)": y.v4 / y.v19p - 1, "04h -> 08h": y.v8 / y.v4 - 1,
                         "08h -> 09:30 open": y.o / y.v8 - 1, "09:30 -> 16:00 (day)": y.c / y.o - 1}.items():
                rows.append({"sym": sym, "era": era, "segment": k, "bps": r.mean() * 1e4, "t": tstat(r), "n": len(r)})
    return pd.DataFrame(rows)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    pd.set_option("display.width", 220)
    pd.set_option("display.max_columns", 40)
    daily = _load("daily.pkl")
    dec = decomposition(daily)
    dec.to_csv(OUT / "decomposition.csv", index=False)
    print(dec[dec.era.isin(["2016-2026", "All"])].pivot_table(index=["sym", "era"], columns="leg",
                                                              values=["cagr", "sharpe"]).round(3))
    wk = weekend_table(daily)
    wk.to_csv(OUT / "weekend.csv", index=False)
    print(wk.round(2))
    nr = night_rules(daily)
    nr.to_csv(OUT / "night_rules.csv", index=False)
    print(nr.pivot_table(index=["sym", "rule"], columns="era", values=["avg_bps", "t"]).round(2))

    sip, dd, boats = _load("sip_hourly.pkl"), _load("sip_daily.pkl"), _load("boats_hourly.pkl")
    long_syms = ["SPY", "QQQ", "IWM", "TQQQ", "AAPL", "NVDA", "TSLA"]
    seg = segments(sip[sip.sym.isin(long_syms)], dd[dd.sym.isin(long_syms)])
    for era, a, b in [("2016-2020", "2016", "2020"), ("2021-2026", "2021", "2026")]:
        t = segment_table(seg.loc[a:b], start=a).assign(era=era)
        t.to_csv(OUT / f"segments_{era}.csv", index=False)
        print(era, t.round(2).to_string())
    sp = _load("spreads.pkl")
    spread_table(sp).to_csv(OUT / "spreads_by_hour.csv")
    print(spread_table(sp).round(1).to_string())
    for name, df in [("night_portfolios", night_portfolios(daily)), ("segments_vwap", segments_vwap(sip, dd)),
                     ("night_session_hold", night_session_hold(sip, dd)), ("boats_night", boats_night(boats, sip, sp)),
                     ("sunday_open", sunday_table(sunday_open(boats, dd))),
                     ("lead_lag", lead_lag(_load("fut_hourly.pkl"), boats, sip))]:
        df.to_csv(OUT / f"{name}.csv", index=False)
        print(name, df.round(3).to_string())
    paths = earnings_paths(pd.read_csv(EARN_PATH), sip, boats, dd)
    et = earnings_table(paths)
    et.to_csv(OUT / "earnings_follow.csv", index=False)
    print(et.round(1).to_string())
    bars = pd.concat([sip[sip.t >= "2026-04-01"], boats[boats.t >= "2026-04-01"]]).drop_duplicates(["sym", "t"])
    ev = news_events(_load("news.pkl"), bars.sort_values(["sym", "t"]))
    ev.to_csv(OUT / "news_events.csv", index=False)
    nt = news_table(ev)
    nt.to_csv(OUT / "news_follow.csv", index=False)
    print(nt.round(1).to_string())
    if (CACHE / "sp500_ohlcv.pkl").exists():
        op = overnight_persistence(_load("sp500_ohlcv.pkl"))
        op.to_csv(OUT / "overnight_persistence.csv", index=False)
        print(op.round(2).to_string())


if __name__ == "__main__":
    main()
