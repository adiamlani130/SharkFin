"""All-hours lab (round 2 of the 23-hour research): crypto around the clock, crypto stocks and the bitcoin ETF at night,
a fresh out-of-sample check of the after-hours earnings rule, overseas chip results, the first nights of exchange
overnight trading, and whether early sources (Truth Social posts, SEC filings, X) lead prices.
Research only; nothing here feeds the app.

Rules, as in research.overnight_lab:
- A rule decides with what was known at the decision time and fills at a later price (the next bar's open, or a
  named later session price). Never inside the signal bar.
- Picks are made on an early window and graded on a later one. Both windows are reported.
- Every number is after the stated cost.

Run: python -m research.allhours_data (once), then python -m research.allhours_lab.
"""

from __future__ import annotations

import os
import re
from pathlib import Path

import numpy as np
import pandas as pd

from research.allhours_data import CACHE, NY

OUT = Path(os.environ.get("ALLHOURS_OUT", CACHE / "results"))


def _load(name):
    # Our own cache, written by research.allhours_data; never loaded from anywhere else.
    return pd.read_pickle(CACHE / name)


def tstat(x) -> float:
    x = pd.Series(x).dropna()
    return x.mean() / x.std() * np.sqrt(len(x)) if len(x) > 2 and x.std() else np.nan


def summarize(x: pd.Series, label: dict) -> dict:
    x = pd.Series(x).dropna()
    return {**label, "n": len(x), "avg_bps": x.mean() * 1e4, "median_bps": x.median() * 1e4, "t": tstat(x),
            "win": (x > 0).mean() if len(x) else np.nan}


def ann_stats(r: pd.Series, per_year: float) -> dict:
    r = r.dropna()
    eq = (1 + r).cumprod()
    yrs = len(r) / per_year
    return {"cagr": eq.iloc[-1] ** (1 / yrs) - 1, "sharpe": r.mean() / r.std() * np.sqrt(per_year),
            "max_dd": (eq / eq.cummax() - 1).min()}


# ---------------------------------------------------------------------------------------------------------------
# A. Crypto, the market that never closes
# ---------------------------------------------------------------------------------------------------------------

def crypto_closes() -> pd.DataFrame:
    c = _load("crypto_hourly.pkl")
    p = c.pivot(index="t", columns="sym", values="c")
    p.index = p.index.tz_convert(NY)
    return p.reindex(pd.date_range(p.index.min(), p.index.max(), freq="h")).ffill()


def segment(idx: pd.DatetimeIndex) -> pd.Series:
    """Label each hourly bar (by its start time, New York) with the US stock-market session it falls in."""
    h, d = idx.hour, idx.dayofweek
    weekend = (d >= 5) | ((d == 4) & (h >= 16)) | ((d == 0) & (h < 4))
    us_day = ~weekend & (h >= 10) & (h < 16) | (~weekend & (h == 9))
    ext = ~weekend & ~us_day & (((h >= 16) & (h < 20)) | ((h >= 4) & (h < 9)))
    lab = np.where(weekend, "weekend", np.where(us_day, "US day 9-16", np.where(ext, "US pre/after 4-9, 16-20",
                                                                                    "US night 20-4")))
    return pd.Series(lab, index=idx)


def crypto_segments() -> pd.DataFrame:
    """Where crypto makes its money in the week: before and after the spot bitcoin ETFs (Jan 11 2024)."""
    p = crypto_closes()
    r = np.log(p).diff().dropna()
    seg = segment(r.index)
    rows = []
    for era, a, b in [("2021-23 (before ETFs)", "2021-01-01", "2024-01-10"), ("2024-26 (spot ETFs)", "2024-01-11", "2026-12-31")]:
        x, s = r.loc[a:b], seg.loc[a:b]
        yrs = (x.index[-1] - x.index[0]).days / 365.25
        for sym in p.columns:
            for lab in sorted(s.unique()):
                y = x.loc[s == lab, sym]
                rows.append({"era": era, "sym": sym, "segment": lab, "hours_share": (s == lab).mean(),
                             "log_ret_per_year": y.sum() / yrs, "vol_share": (y ** 2).sum() / (x[sym] ** 2).sum(),
                             "avg_bps_per_hour": y.mean() * 1e4, "t": tstat(y)})
    return pd.DataFrame(rows)


def crypto_hour_stability() -> pd.DataFrame:
    """Hour-of-day and day-of-week averages, 2021-23 vs 2024-26, and whether they line up at all."""
    p = crypto_closes()
    r = np.log(p).diff().dropna()
    rows = []
    for sym in p.columns:
        for key, grp in [("hour", r.index.hour), ("weekday", r.index.dayofweek)]:
            a = r.loc[:"2023", sym].groupby(grp[r.index <= "2023-12-31 23:59"]).agg(["mean", "std", "count"])
            b = r.loc["2024":, sym].groupby(grp[r.index >= "2024-01-01"]).agg(["mean", "std", "count"])
            corr = a["mean"].corr(b["mean"])
            for k in a.index:
                rows.append({"sym": sym, "by": key, "bucket": k, "bps_2021_23": a.loc[k, "mean"] * 1e4,
                             "t_2021_23": a.loc[k, "mean"] / a.loc[k, "std"] * np.sqrt(a.loc[k, "count"]),
                             "bps_2024_26": b.loc[k, "mean"] * 1e4,
                             "t_2024_26": b.loc[k, "mean"] / b.loc[k, "std"] * np.sqrt(b.loc[k, "count"]),
                             "corr_between_eras": corr})
    return pd.DataFrame(rows)


def crypto_hour_rule(cost_bps: float = 10.0, k: int = 6) -> pd.DataFrame:
    """Pick the k best hours of the day on 2021-23, hold BTC (or ETH) only in those hours in 2024-26.
    cost_bps per round trip, charged once per contiguous block of held hours."""
    p = crypto_closes()
    r = p.pct_change().dropna()
    rows = []
    for sym in p.columns:
        train = r.loc[:"2023", sym]
        best = train.groupby(train.index.hour).mean().nlargest(k).index
        for era, a, b in [("2021-23 (picked here)", "2021", "2023"), ("2024-26 (graded)", "2024", "2026")]:
            x = r.loc[a:b, sym]
            held = pd.Series(x.index.hour.isin(best), index=x.index)
            entries = (held & ~held.shift(fill_value=False)).sum()
            gross = (1 + x[held]).prod()
            yrs = (x.index[-1] - x.index[0]).days / 365.25
            net = gross * (1 - cost_bps / 1e4) ** entries
            bh = (1 + x).prod()
            rows.append({"sym": sym, "era": era, "hours": ",".join(map(str, sorted(best))), "k": k,
                         "trades_per_year": entries / yrs, "gross_cagr": gross ** (1 / yrs) - 1,
                         "net_cagr": net ** (1 / yrs) - 1, "buy_hold_cagr": bh ** (1 / yrs) - 1})
    return pd.DataFrame(rows)


def crypto_day_night_by_year() -> pd.DataFrame:
    """BTC and ETH split into the US stock day (9:30-16:00 weekdays) and everything else, by calendar year."""
    p = crypto_closes()
    r = np.log(p).diff().dropna()
    seg = segment(r.index)
    day = seg == "US day 9-16"
    rows = []
    for y, x in r.groupby(r.index.year):
        d = day.loc[x.index]
        for sym in p.columns:
            rows.append({"year": y, "sym": sym, "us_day_logret": x.loc[d, sym].sum(),
                         "rest_logret": x.loc[~d, sym].sum(), "total_logret": x[sym].sum()})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------------------------------------------
# B. Crypto stocks and the bitcoin ETF: nights vs days, and how the open prices bitcoin's night
# ---------------------------------------------------------------------------------------------------------------

def _daily(name: str) -> dict[str, pd.DataFrame]:
    d = _load(name)
    out = {}
    for sym, g in d.groupby("sym"):
        g = g.set_index(g.t.dt.tz_localize(None).dt.normalize() if g.t.dt.tz is None else
                        g.t.dt.tz_convert(NY).dt.tz_localize(None).dt.normalize())
        out[sym] = g[["o", "h", "l", "c", "v"]]
    return out


def crypto_stock_nights(cost_side_bps: dict | None = None) -> pd.DataFrame:
    """Hold each name only close -> next open, or only open -> close, by year. Costs per side."""
    cost_side_bps = cost_side_bps or {"IBIT": 1.0, "QQQ": 0.5, "SPY": 0.5}
    rows = []
    for sym, g in _daily("crypto_stocks_daily.pkl").items():
        night = g.o / g.c.shift() - 1
        day = g.c / g.o - 1
        c = cost_side_bps.get(sym, 3.0) / 1e4
        for y in sorted(set(g.index.year)):
            m = g.index.year == y
            n, dd = night[m].dropna(), day[m].dropna()
            rows.append({"sym": sym, "year": y, "days": len(n), "night_gross": (1 + n).prod() - 1,
                         "day_gross": (1 + dd).prod() - 1, "night_net": (1 + n - 2 * c).prod() - 1,
                         "day_net": (1 + dd - 2 * c).prod() - 1, "hold": (1 + g.c[m].pct_change().fillna(
                             n.iloc[0] if len(n) else 0)).prod() - 1, "night_t": tstat(n), "day_t": tstat(dd)})
    return pd.DataFrame(rows)


def btc_at(p: pd.Series, when: pd.Timestamp) -> float:
    """Last hourly BTC close at or before `when` (hourly bar t closes at t+1h)."""
    i = p.index.searchsorted(when - pd.Timedelta(hours=1), side="right") - 1
    return p.iloc[i] if i >= 0 else np.nan


def btc_open_gap(cost_bps: float = 10.0) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Does a crypto stock's 9:30 open fully price bitcoin's move since 4 pm? Signal (known at 9:00): the stock's
    expected gap = beta x BTC 4 pm -> 9 am move, with beta fitted on 2021-23 only. Residual = actual open gap minus
    expected. Trade open -> close against (or with) the residual. Thresholds and direction are picked on 2021-23."""
    btc = crypto_closes()["BTC/USD"]
    rows = []
    for sym, g in _daily("crypto_stocks_daily.pkl").items():
        if sym in ("SPY",):
            continue
        idx = g.index
        for i in range(1, len(idx)):
            d0, d1 = idx[i - 1], idx[i]
            b0 = btc_at(btc, pd.Timestamp(d0).tz_localize(NY) + pd.Timedelta(hours=16))
            b1 = btc_at(btc, pd.Timestamp(d1).tz_localize(NY) + pd.Timedelta(hours=9))
            rows.append({"sym": sym, "date": d1, "weekend": (d1 - d0).days > 1, "btc_night": b1 / b0 - 1,
                         "gap": g.o.iloc[i] / g.c.iloc[i - 1] - 1, "oc": g.c.iloc[i] / g.o.iloc[i] - 1})
    df = pd.DataFrame(rows).dropna()
    out, res = [], []
    for sym, x in df.groupby("sym"):
        tr = x[x.date < "2024-01-01"] if (x.date < "2024-01-01").sum() > 200 else x[x.date < "2025-01-01"]
        beta = np.polyfit(tr.btc_night, tr.gap, 1)[0]
        x = x.assign(resid=x.gap - beta * x.btc_night, beta=beta)
        res.append(x)
        for era, m in [("train", x.date.isin(tr.date)), ("test", ~x.date.isin(tr.date))]:
            y = x[m]
            out.append({"sym": sym, "era": era, "beta": beta, "n": len(y),
                        "corr_gap_btc": y.gap.corr(y.btc_night),
                        "slope_oc_on_resid": np.polyfit(y.resid, y.oc, 1)[0] if len(y) > 30 else np.nan,
                        "corr_oc_resid": y.oc.corr(y.resid), "corr_oc_btcnight": y.oc.corr(y.btc_night)})
    res = pd.concat(res)
    # Rule: fade (or follow) residuals beyond a threshold; direction + threshold from the train window.
    rules = []
    for thr in (0.01, 0.02, 0.03):
        for sym, x in res.groupby("sym"):
            tr_end = "2024-01-01" if (x.date < "2024-01-01").sum() > 200 else "2025-01-01"
            sig = x[x.resid.abs() > thr]
            tr = sig[sig.date < tr_end]
            direction = -1 if (np.sign(tr.resid) * tr.oc).mean() < 0 else 1   # fade if fading paid in train
            for era, y in [("train", tr), ("test", sig[sig.date >= tr_end])]:
                pnl = direction * np.sign(y.resid) * y.oc - cost_bps / 1e4
                rules.append(summarize(pnl, {"sym": sym, "thr": thr, "rule": "fade" if direction < 0 else "follow",
                                             "era": era}))
    return pd.DataFrame(out), pd.DataFrame(rules)


def ibit_night_tracking(spread_bps: float = 5.0, crypto_cost_bps: float = 10.0) -> pd.DataFrame:
    """At each overnight hour on Blue Ocean (8 pm - 4 am), how far has IBIT drifted from bitcoin since 4 pm, and does
    the gap close by the 9:30 open? Fill: the next BOATS bar's open. Hedged return = IBIT minus BTC over the same
    span, which is what a long-IBIT / short-BTC trade would earn."""
    btc = crypto_closes()["BTC/USD"]
    b = _load("crypto_stocks_boats.pkl")
    daily = _daily("crypto_stocks_daily.pkl")
    rows = []
    for sym in ("IBIT", "COIN", "MSTR"):
        g = b[b.sym == sym].set_index("t").sort_index()
        dd = daily[sym]
        days = dd.index
        for i in range(len(days) - 1):
            d0, d1 = days[i], days[i + 1]
            t16 = pd.Timestamp(d0).tz_localize(NY) + pd.Timedelta(hours=16)
            t930 = pd.Timestamp(d1).tz_localize(NY) + pd.Timedelta(hours=9, minutes=30)
            night = g[(g.index >= t16 + pd.Timedelta(hours=4)) & (g.index < t930 - pd.Timedelta(hours=5, minutes=30))]
            if len(night) < 3:
                continue
            c0, o1, b0 = dd.c.iloc[i], dd.o.iloc[i + 1], btc_at(btc, t16)
            b930 = btc_at(btc, t930)
            for j in range(len(night) - 1):
                t_end = night.index[j] + pd.Timedelta(hours=1)
                nxt = night.iloc[j + 1]
                m = np.log(night.c.iloc[j] / c0) - (beta := 1.0) * np.log(btc_at(btc, t_end) / b0)
                fill = nxt.o
                ret = o1 / fill - 1
                bret = b930 / btc_at(btc, night.index[j + 1]) - 1
                rows.append({"sym": sym, "date": d1, "hour": t_end.hour, "gap_vs_btc": m, "ret_to_open": ret,
                             "btc_ret_same": bret, "hedged": ret - bret})
    df = pd.DataFrame(rows)
    out = []
    for sym, x in df.groupby("sym"):
        out.append({"sym": sym, "obs": len(x), "nights": x.date.nunique(), "gap_sd_bps": x.gap_vs_btc.std() * 1e4,
                    "slope_hedged_on_gap": np.polyfit(x.gap_vs_btc, x.hedged, 1)[0],
                    "corr_hedged_gap": x.hedged.corr(x.gap_vs_btc)})
        for thr in (0.005, 0.01, 0.02):
            y = x[x.gap_vs_btc.abs() > thr].groupby("date").first()      # one trade a night, first signal
            pnl = -np.sign(y.gap_vs_btc) * y.hedged - (2 * spread_bps / 2 + crypto_cost_bps) / 1e4
            out.append(summarize(pnl, {"sym": sym, "rule": f"fade gap > {thr:.1%}, hedged with BTC"}))
    return pd.DataFrame(out)


# ---------------------------------------------------------------------------------------------------------------
# E. Following one person: Trump's Truth Social posts vs SPY, minute by minute (Jan 20 2025 - May 2026)
# ---------------------------------------------------------------------------------------------------------------

TOPICS = {
    "trade/tariffs": r"tariff|trade deal|reciprocal|\bchina\b|\bxi\b|negotiat|\bpause\b|trade war|exports?\b|imports?\b",
    "Fed/rates": r"\bfed\b|powell|interest rate|rate cut|federal reserve|too late",
    "stocks/markets": r"stock market|great time to buy|\bdow\b|nasdaq|s&p|record high|all.time high|401",
}


def truth_posts() -> pd.DataFrame:
    t = _load("truth.pkl")
    t = t[t.t >= "2025-01-20"].copy()
    t["txt"] = t.content.fillna("").str.replace(r"<[^>]+>", " ", regex=True).str.replace("&amp;", "&").str.strip()
    t = t[t.txt.str.len() > 0]
    t["topic"] = "other"
    for k, pat in reversed(list(TOPICS.items())):
        t.loc[t.txt.str.contains(pat, case=False, regex=True), "topic"] = k
    return t.sort_values("t").reset_index(drop=True)


def _minute_prices(sym: str = "SPY") -> pd.Series:
    s = _load("spy_min.pkl")
    s = s[s.sym == sym].set_index("t").c.sort_index()
    return s[~s.index.duplicated()]


def truth_event_study(sym: str = "SPY", cost_bps: float = 2.0) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Posts made 9:31-15:00 on trading days. P0 = last 1-minute close BEFORE the post's minute (no peeking at the
    minute the post landed in). Windows: 0-5, 5-30, 30-120 minutes. Baseline: the same clock window on every other
    trading day in the sample. Follow rule: after a 5-minute move of more than `thr`, trade in that direction from
    minute 5 to minute 30 (or 60), cost_bps round trip."""
    px = _minute_prices(sym)
    rth = px[(px.index.time >= pd.Timestamp("09:30").time()) & (px.index.time <= pd.Timestamp("16:00").time())]
    days = pd.Index(sorted(set(rth.index.normalize())))
    posts = truth_posts()
    posts = posts[posts.t.dt.normalize().isin(days)]
    posts = posts[(posts.t.dt.time > pd.Timestamp("09:31").time()) & (posts.t.dt.time < pd.Timestamp("15:00").time())]
    # Only the first post in any 30-minute cluster, so bursts of posts are one event.
    posts = posts[posts.t.diff().dt.total_seconds().fillna(1e9) > 1800]

    def price_at(ts):
        i = rth.index.searchsorted(ts, side="right") - 1
        return rth.iloc[i] if i >= 0 else np.nan

    rows = []
    for _, p in posts.iterrows():
        t0 = p.t.floor("min")
        pts = {k: price_at(t0 + pd.Timedelta(minutes=k) - pd.Timedelta(seconds=1)) for k in (0, 5, 30, 60, 120)}
        rows.append({"t": p.t, "topic": p.topic, "r0_5": pts[5] / pts[0] - 1, "r5_30": pts[30] / pts[5] - 1,
                     "r5_60": pts[60] / pts[5] - 1, "r30_120": pts[120] / pts[30] - 1,
                     "text": p.txt[:140]})
    ev = pd.DataFrame(rows).dropna()
    # Baseline: same clock windows on all days.
    base = []
    for _, e in ev.iterrows():
        clock = e.t.floor("min") - e.t.normalize()
        vals = []
        for d in days:
            t0 = d + clock
            a, b5 = price_at(t0 - pd.Timedelta(seconds=1)), price_at(t0 + pd.Timedelta(minutes=5) - pd.Timedelta(seconds=1))
            vals.append(abs(b5 / a - 1))
        base.append(np.nanmean(vals))
    ev["base_abs0_5"] = base
    summ = []
    for topic, x in list(ev.groupby("topic")) + [("all", ev)]:
        summ.append({"topic": topic, "events": len(x), "abs_move_0_5_bps": x.r0_5.abs().mean() * 1e4,
                     "baseline_abs_0_5_bps": x.base_abs0_5.mean() * 1e4,
                     "ratio": x.r0_5.abs().mean() / x.base_abs0_5.mean(),
                     "avg_signed_0_5_bps": x.r0_5.mean() * 1e4, "t_signed": tstat(x.r0_5)})
    rules = []
    for thr in (0.001, 0.002, 0.003):
        for era, m in [("Jan-Jun 2025", ev.t < "2025-07-01"), ("Jul 2025-May 2026", ev.t >= "2025-07-01")]:
            for topic in ("all", "trade/tariffs"):
                x = ev[m & ((ev.topic == topic) | (topic == "all")) & (ev.r0_5.abs() > thr)]
                for hold in ("r5_30", "r5_60"):
                    pnl = np.sign(x.r0_5) * x[hold] - cost_bps / 1e4
                    rules.append(summarize(pnl, {"thr": thr, "era": era, "topic": topic, "hold": hold}))
    return pd.DataFrame(summ), pd.DataFrame(rules).assign(events=None).drop(columns="events"), ev


# ---------------------------------------------------------------------------------------------------------------
# C. After-hours earnings, out of sample: S&P 500 names the first lab never used
# ---------------------------------------------------------------------------------------------------------------

def _price_at(g: pd.DataFrame, ts: pd.Timestamp, field: str = "c") -> float:
    """Close of the last 5-minute bar that ENDED at or before ts (bar t covers t..t+5min)."""
    i = g.index.searchsorted(ts - pd.Timedelta(minutes=5), side="right") - 1
    return g[field].iloc[i] if i >= 0 else np.nan


def _first_open_at_or_after(g: pd.DataFrame, ts: pd.Timestamp, until: pd.Timestamp) -> tuple[float, pd.Timestamp]:
    x = g[(g.index >= ts) & (g.index < until)]
    return (x.o.iloc[0], x.index[0]) if len(x) else (np.nan, None)


def earnings_trades() -> pd.DataFrame:
    """One row per report with prices at fixed clock times. After-close reports: base = 4:00 pm close; signal at
    4:30 / 5:00 / 6:00 pm; entry = first trade at or after the signal time. Exits: next 9:30 open (first regular-hours
    bar's open), next 4:00 close. Before-open reports: base = previous 4:00 close, signal 60 min after the release
    time, entry at the first trade after that, exit at the 9:30 open and the 4:00 close."""
    d = _load("earn_bars.pkl")
    ev, bars = d["events"], d["bars"]
    rows = []
    for eid, g in bars.groupby("event"):
        e = ev.loc[eid]
        g = g.set_index("t").sort_index()
        days = sorted(set(g.index.normalize()))
        reg = g[(g.index.time >= pd.Timestamp("09:30").time()) & (g.index.time < pd.Timestamp("16:00").time())]
        rdays = sorted(set(reg.index.normalize()))
        amc = e.ts.hour >= 16
        if amc:
            d0 = e.ts.normalize()
            nxt = [x for x in rdays if x > d0]
            if d0 not in rdays or not nxt:
                continue
            d1 = nxt[0]
            base = _price_at(g, d0 + pd.Timedelta(hours=16))
            r = {"sym": e.sym, "ts": e.ts, "kind": "after close", "surprise": e.surprise, "base": base}
            exit_open = reg[reg.index.normalize() == d1].o.iloc[0]
            exit_close = _price_at(reg, d1 + pd.Timedelta(hours=16))
            for lab, mins in [("16:30", 30), ("17:00", 60), ("18:00", 120), ("20:00", 235)]:
                ts = d0 + pd.Timedelta(hours=16, minutes=mins)
                sig = _price_at(g, ts)
                entry, et = _first_open_at_or_after(g, ts, d0 + pd.Timedelta(hours=20))
                r[f"move_{lab}"] = sig / base - 1
                r[f"to_open_{lab}"] = exit_open / entry - 1 if entry == entry else np.nan
                r[f"to_close_{lab}"] = exit_close / entry - 1 if entry == entry else np.nan
            ah = g[(g.index >= d0 + pd.Timedelta(hours=16)) & (g.index < d0 + pd.Timedelta(hours=17))]
            r["dollar_vol_4_5pm"] = float((ah.v * ah.vw).sum())
            r["gap_open"] = exit_open / base - 1
            rows.append(r)
        else:
            d1 = e.ts.normalize()
            prev = [x for x in rdays if x < d1]
            if d1 not in rdays or not prev:
                continue
            base = _price_at(reg, prev[-1] + pd.Timedelta(hours=16))
            ts = max(e.ts, d1 + pd.Timedelta(hours=4)) + pd.Timedelta(minutes=60)
            if ts > d1 + pd.Timedelta(hours=9, minutes=25):
                continue
            sig = _price_at(g, ts)
            entry, et = _first_open_at_or_after(g, ts, d1 + pd.Timedelta(hours=9, minutes=30))
            exit_open = reg[reg.index.normalize() == d1].o.iloc[0]
            r = {"sym": e.sym, "ts": e.ts, "kind": "before open", "surprise": e.surprise, "base": base,
                 "move_+60m": sig / base - 1, "to_open_+60m": exit_open / entry - 1,
                 "to_close_+60m": _price_at(reg, d1 + pd.Timedelta(hours=16)) / entry - 1}
            rows.append(r)
    return pd.DataFrame(rows)


def earnings_rules(tr: pd.DataFrame, costs=(20, 40), thresholds=(0.04,)) -> pd.DataFrame:
    out = []
    for kind, sigs in [("after close", ["16:30", "17:00", "18:00", "20:00"]), ("before open", ["+60m"])]:
        x = tr[tr.kind == kind]
        for s in sigs:
            for thr in thresholds:
                y = x[x[f"move_{s}"].abs() >= thr]
                for exit_ in ("open", "close"):
                    for c in costs:
                        pnl = np.sign(y[f"move_{s}"]) * y[f"to_{exit_}_{s}"] - c / 1e4
                        for sub, m in [("all", slice(None)), ("drops", y[f"move_{s}"] < 0),
                                       ("pops", y[f"move_{s}"] > 0), ("2024", y.ts.dt.year == 2024),
                                       ("2025-26", y.ts.dt.year >= 2025)]:
                            out.append(summarize(pnl[m], {"kind": kind, "signal": s, "thr": thr, "exit": exit_,
                                                          "cost_bps": c, "subset": sub}))
    return pd.DataFrame(out)


# ---------------------------------------------------------------------------------------------------------------
# D. Overseas chip results that land while the US sleeps (ASML ~1 am ET, TSMC ~2 am ET)
# ---------------------------------------------------------------------------------------------------------------

def chip_overnight(thr: float = 0.03, cost_bps: float = 20.0) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Signal: the ADR's move from the prior 4 pm close to 5:00 am (end of the first pre-market hour). Trade US
    chip-equipment peers in the same direction from the 5:00 am bar's open to the 9:30 open, or to the 4 pm close."""
    e = _load("chip_earn.pkl")
    h = _load("chip_sip.pkl")
    dly = _daily("chip_daily.pkl")
    rows = []
    for _, r in e[e.eps.notna()].iterrows():
        d = r.ts.normalize().tz_localize(None)
        if 9 <= r.ts.hour < 16:                  # released during US hours (ASML's Oct 15 2024 leak): not this test
            continue
        if r.ts.hour >= 16:                      # stamped the US evening before
            d = d + pd.tseries.offsets.BDay(1)
        adr = dly.get(r.sym)
        if adr is None or d not in adr.index:
            continue
        i = adr.index.get_loc(d)
        if i == 0:
            continue
        prev_close = adr.c.iloc[i - 1]
        ha = h[h.sym == r.sym].set_index("t").sort_index()
        t5 = pd.Timestamp(d).tz_localize(NY) + pd.Timedelta(hours=5)
        x = ha[(ha.index >= t5 - pd.Timedelta(hours=1)) & (ha.index < t5)]
        if x.empty:
            continue
        sig = x.c.iloc[-1] / prev_close - 1
        row = {"adr": r.sym, "date": d, "adr_move_5am": sig, "adr_open_gap": adr.o.iloc[i] / prev_close - 1,
               "adr_open_to_close": adr.c.iloc[i] / adr.o.iloc[i] - 1}
        for peer in ("AMAT", "LRCX", "KLAC", "SMH"):
            hp = h[h.sym == peer].set_index("t").sort_index()
            dp = dly.get(peer)
            if dp is None or d not in dp.index:
                continue
            j = dp.index.get_loc(d)
            ent = hp[(hp.index >= t5) & (hp.index < t5 + pd.Timedelta(hours=4))]
            row[f"{peer}_moved_by_5am"] = (hp[hp.index < t5].c.iloc[-1] / dp.c.iloc[j - 1] - 1) if len(hp[hp.index < t5]) else np.nan
            row[f"{peer}_gap"] = dp.o.iloc[j] / dp.c.iloc[j - 1] - 1
            if len(ent):
                row[f"{peer}_to_open"] = dp.o.iloc[j] / ent.o.iloc[0] - 1
                row[f"{peer}_to_close"] = dp.c.iloc[j] / ent.o.iloc[0] - 1
            row[f"{peer}_open_to_close"] = dp.c.iloc[j] / dp.o.iloc[j] - 1
        rows.append(row)
    ev = pd.DataFrame(rows)
    out = []
    big = ev[ev.adr_move_5am.abs() >= thr]
    for peer in ("AMAT", "LRCX", "KLAC", "SMH"):
        for leg in ("to_open", "to_close", "open_to_close"):
            col = f"{peer}_{leg}"
            if col not in big:
                continue
            pnl = np.sign(big.adr_move_5am) * big[col] - cost_bps / 1e4
            for era, m in [("2016-2020", big.date < "2021-01-01"), ("2021-2026", big.date >= "2021-01-01")]:
                out.append(summarize(pnl[m], {"peer": peer, "leg": leg, "era": era}))
    return ev, pd.DataFrame(out)


# ---------------------------------------------------------------------------------------------------------------
# F. When does the price move vs when the filing hits EDGAR? (after-close earnings 8-Ks, item 2.02)
# ---------------------------------------------------------------------------------------------------------------

def edgar_vs_price(tr_bars: dict | None = None) -> pd.DataFrame:
    d = _load("earn_bars.pkl")
    ev, bars = d["events"], d["bars"]
    k = _load("sec_8k.pkl")
    k = k[k["items"].astype(str).str.contains("2.02")]
    rows = []
    for eid, g in bars.groupby("event"):
        e = ev.loc[eid]
        if e.ts.hour < 16:
            continue
        d0 = e.ts.normalize()
        f = k[(k.sym == e.sym) & (k.accepted >= d0 + pd.Timedelta(hours=15, minutes=30)) &
              (k.accepted < d0 + pd.Timedelta(hours=20))]
        if f.empty:
            continue
        acc = f.accepted.min()
        g = g.set_index("t").sort_index()
        base = _price_at(g, d0 + pd.Timedelta(hours=16))
        p17 = _price_at(g, d0 + pd.Timedelta(hours=17))
        if not (base == base and p17 == p17) or abs(p17 / base - 1) < 0.02:
            continue
        move = p17 / base - 1
        # share of the 5 pm move already done by the end of the 5-minute bar in which the filing was accepted
        at_acc = _price_at(g, acc.ceil("5min"))
        first5 = _price_at(g, d0 + pd.Timedelta(hours=16, minutes=5))
        rows.append({"sym": e.sym, "ts": e.ts, "accepted": acc,
                     "accept_min_after_4pm": (acc - (d0 + pd.Timedelta(hours=16))).total_seconds() / 60,
                     "move_5pm": move, "share_done_at_filing": (at_acc / base - 1) / move,
                     "share_done_by_4_05": (first5 / base - 1) / move})
    return pd.DataFrame(rows)


def news_feed_latency(tr: pd.DataFrame, edgar: pd.DataFrame) -> pd.DataFrame:
    """For after-close reports since Apr 29 2026 (all the news history this Alpaca account has), when did the first
    headline about the stock land in the feed, compared with the EDGAR filing and the price move?"""
    from research.overnight_data import news
    x = tr[(tr.kind == "after close") & (tr.ts >= "2026-04-29") & (tr["move_17:00"].abs() >= 0.03)]
    rows = []
    for _, r in x.iterrows():
        d0 = r.ts.normalize()
        try:
            n = news((d0 + pd.Timedelta(hours=15, minutes=55)).tz_convert("UTC").isoformat(),
                     (d0 + pd.Timedelta(hours=19)).tz_convert("UTC").isoformat(), [r.sym])
        except Exception:
            continue
        if n.empty:
            first = pd.NaT
        else:
            first = n.t.min()
        e = edgar[(edgar.sym == r.sym) & (edgar.ts == r.ts)]
        rows.append({"sym": r.sym, "ts": r.ts, "first_headline_min": (first - (d0 + pd.Timedelta(hours=16))
                                                                      ).total_seconds() / 60 if first == first else np.nan,
                     "first_source": n.loc[n.t.idxmin(), "source"] if not n.empty else None,
                     "edgar_min": e.accept_min_after_4pm.iloc[0] if len(e) else np.nan, "move_5pm": r["move_17:00"]})
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------------------------------------------
# G. The first nights of exchange overnight trading
# ---------------------------------------------------------------------------------------------------------------

def first_nights() -> tuple[pd.DataFrame, pd.DataFrame]:
    d = _load("first_nights.pkl")
    rows = []
    for feed, b in d["bars"].items():
        b = b.copy()
        b["night_of"] = (b.t - pd.Timedelta(hours=12)).dt.normalize().dt.tz_localize(None)
        h = b.t.dt.hour
        b = b[(h >= 20) | (h < 4)]
        g = b.groupby(["sym", "night_of"]).agg(shares=("v", "sum"), dollars=("vw", lambda s: 0), trades=("n", "sum"))
        g["dollars"] = b.assign(dv=b.v * b.vw).groupby(["sym", "night_of"]).dv.sum()
        g["feed"] = feed
        rows.append(g.reset_index())
    vol = pd.concat(rows)
    q = d["quotes"]
    return vol, q


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    pd.set_option("display.width", 220)
    pd.set_option("display.max_columns", 30)
    jobs = {
        "crypto_segments": crypto_segments,
        "crypto_hour_stability": crypto_hour_stability,
        "crypto_hour_rule": lambda: pd.concat([crypto_hour_rule(k=k) for k in (3, 6, 12)]),
        "crypto_day_night_by_year": crypto_day_night_by_year,
        "crypto_stock_nights": crypto_stock_nights,
        "btc_open_gap_rules": lambda: btc_open_gap()[1],
        "ibit_night_tracking": ibit_night_tracking,
        "chip_overnight": lambda: chip_overnight()[1],
        "truth_summary": lambda: truth_event_study()[0],
        "truth_follow_rules": lambda: truth_event_study()[1],
    }
    if (CACHE / "earn_bars.pkl").exists():
        tr = earnings_trades()
        tr.to_csv(OUT / "earnings_trades.csv", index=False)
        jobs["earnings_rules"] = lambda: earnings_rules(tr)
    if (CACHE / "sec_8k.pkl").exists():
        jobs["edgar_vs_price"] = edgar_vs_price
    if (CACHE / "first_nights.pkl").exists():
        jobs["first_nights_volume"] = lambda: first_nights()[0]
        jobs["first_nights_quotes"] = lambda: first_nights()[1]
    for name, fn in jobs.items():
        df = fn()
        df.to_csv(OUT / f"{name}.csv", index=False)
        print(f"\n== {name} ==")
        print(df.head(60).round(3).to_string())


if __name__ == "__main__":
    main()


def entry_spreads(tr: pd.DataFrame, thr: float = 0.04) -> pd.DataFrame:
    """Real quoted spread (median over 3 minutes of SIP quotes) at each before-open trade's entry time, so the
    before-open rule can be charged half its own spread to get in, plus 5 bps to get out in the opening auction."""
    from research.overnight_data import DATA, _get, _session
    s = _session()
    b = tr[(tr.kind == "before open") & (tr["move_+60m"].abs() >= thr)]
    out = []
    for i, r in b.iterrows():
        t0 = max(r.ts, r.ts.normalize() + pd.Timedelta(hours=4)) + pd.Timedelta(minutes=60)
        d = _get(s, f"{DATA}/v2/stocks/quotes", {"symbols": r.sym, "start": t0.tz_convert("UTC").isoformat(),
                                                 "end": (t0 + pd.Timedelta(minutes=3)).tz_convert("UTC").isoformat(),
                                                 "feed": "sip", "limit": 2000})
        q = pd.DataFrame((d.get("quotes") or {}).get(r.sym, []))
        sp = np.nan
        if not q.empty:
            q = q[(q.bp > 0) & (q.ap > q.bp)]
            if len(q):
                sp = float(((q.ap - q.bp) / ((q.ap + q.bp) / 2) * 1e4).median())
        out.append({"idx": i, "entry_spread_bps": sp})
    return pd.DataFrame(out).set_index("idx")
