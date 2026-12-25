"""QQQ lab (Dec 2026): can a Nasdaq-100 (QQQ) version of anything SharkFin has tested beat what the app runs now?

Research only: nothing in the app imports this, and the live strategies are unchanged.

What is compared, over the last 1, 3 and 5 years (to Dec 24 2026) and on the 2006 - Oct 2021 picking window:
  * the app as it is: Dive Zone (idle cash in SPY) and Tech Breakout Rider, plus plain QQQ and SPY;
  * QQQ timing rules from earlier labs: the 200-day switch, the jump-share gate (model-free version, PR #41),
    the VIX fear buyer, overnight-only holding, and the NQ lab's swing catalogue (IBS reversion, VIX rules, ...);
  * leveraged QQQ (2x and 3x, held or behind the 200-day switch);
  * QQQ versions of the app's own ideas: Dive Zone with idle cash in QQQ, Dive Zone with its market switch keyed on
    QQQ, Breakout Rider with idle cash in QQQ, momentum leaders on the tech list;
  * a modelled option version (QQQ calls behind the 200-day switch), checked against real Alpaca option trades.

Rules that keep it honest:
  * every signal uses closes up to the signal day, and trades fill at the next open (``etf_returns``);
  * any setting that is chosen is chosen on the picking window (2006-01-03 to 2021-10-12, the same split the app
    uses) and never on the window being reported; most rules here use settings fixed in earlier labs;
  * the 1- and 3-year windows are short and were a strong run for tech, so each row also shows how often the rule
    beat QQQ over all rolling 12-month spans since 2006 and whether it beat QQQ on the picking window.

Run ``python -m research.qqq_lab DATA_DIR`` with DATA_DIR holding ``sp500_ohlcv.pkl`` and ``market.pkl`` (see
``research.growth_lab``; ``market.pkl`` also needs QLD, TQQQ, ^VXN and ^NDX). Tables go to docs/qqq_lab/.
"""

from __future__ import annotations

import math
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd

from research import growth_lab as gl
from research import nq_lab as nq
from sharkfin import breakout_rider as brk
from sharkfin import leader_dip as ld
from sharkfin import swing_engine
from sharkfin import walkforward as wf

OUT = Path(__file__).resolve().parents[1] / "docs" / "qqq_lab"
PICK = gl.PICK
COST = 0.0001            # 1 bp a side for QQQ and leveraged ETFs
LEV_FEE = 0.0095         # TQQQ / QLD expense ratio, a year
MISSES = Path(__file__).resolve().parents[1] / "sharkfin" / "research_data" / "earnings_misses.csv"


# ------------------------------------------------------------------------------------------------- data


def load(folder: str | Path) -> dict:
    """``growth_lab.load`` plus QQQ's adjusted OHLC, the VXN and a daily T-bill return, all on the stock dates."""
    d = gl.load(folder)
    mk = pickle.load(open(Path(folder) / "market.pkl", "rb"))  # written by our own download step, never shared
    dates = d["dates"]
    cf = lambda s: wf.carry_forward(s.reindex(s.index.union(dates))).reindex(dates)
    d["qqq_px"] = pd.DataFrame({k: cf(mk[f]["QQQ"]) for k, f in (("o", "Open"), ("h", "High"), ("l", "Low"),
                                                                    ("c", "Close"))})
    d["vxn"] = cf(mk["Close"]["^VXN"])
    d["rf"] = gl.rf_daily(d)
    d["real"] = {k: cf(mk["Close"][k]) for k in ("QLD", "TQQQ")}
    return d


def nq_view(d: dict) -> dict:
    """The input dict ``research.nq_lab`` swing strategies expect, built from the same daily QQQ prices."""
    return {"px": d["qqq_px"], "rf": d["rf"], "vix": d["vix"], "vix3m": d["vix3m"], "vxn": d["vxn"]}


# ------------------------------------------------------------------------------------------------- engines


def etf_returns(px: pd.DataFrame, pos: pd.Series, rf: pd.Series, lev: float = 1.0, fee: float = 0.0,
                cost: float = COST) -> pd.Series:
    """Daily returns of holding ``pos`` (0..1, decided at each close and filled at the next open) of a fund that
    gives ``lev`` times QQQ's daily move, re-levered each close (like QLD / TQQQ), less its fee and the cost of
    borrowing the extra exposure at the T-bill rate. Money not in the fund earns T-bills."""
    pos = pos.reindex(px.index).fillna(0.0).clip(0, 1)
    held_day = pos.shift(1).fillna(0.0)          # bought at today's open (decided yesterday)
    held_night = pos.shift(2).fillna(0.0)        # owned through last night (decided the day before)
    night = (px["o"] / px["c"].shift(1) - 1).fillna(0.0)
    day = (px["c"] / px["o"] - 1).fillna(0.0)
    cc = (1 + night) * (1 + day) - 1
    both = np.minimum(held_night, held_day)
    r = both * lev * cc + (held_night - both) * lev * night + (held_day - both) * lev * day
    carry = (lev - 1) * rf + fee / wf.DAYS_A_YEAR
    r = r - held_day * carry + (1 - held_day) * rf - (held_day - held_night).abs() * cost
    return r


def qqq_200(d: dict, band: float = 0.0) -> pd.Series:
    """1 while QQQ closed above its 200-day average (the app's market switch, keyed on QQQ)."""
    c = d["qqq_px"]["c"]
    return (c > c.rolling(200).mean() * (1 + band)).astype(float)


def jump_gate(d: dict, window: int = 504, top: float = 0.05) -> pd.Series:
    """PR #41's model-free jump-share gate on QQQ: hold while the share of the past two years' variance that came from
    the biggest 5% of days is above its own one-year average (z > 0). Before the signal exists, hold."""
    c = d["qqq_px"]["c"]
    r2 = np.log(c).diff() ** 2

    def share(a):
        a = np.sort(a)
        k = max(1, int(round(len(a) * top)))
        return a[-k:].sum() / a.sum() if a.sum() > 0 else np.nan
    s = r2.rolling(window, min_periods=window).apply(share, raw=True)
    z = (s - s.rolling(252, min_periods=120).mean()) / s.rolling(252, min_periods=120).std()
    return (z > 0).astype(float).where(z.notna()).fillna(1.0)


def fear_pos(d: dict, level: float = 30.0, hold: int = 126) -> pd.Series:
    """The growth lab's fear buyer as a position: own QQQ for ``hold`` sessions after any VIX close above ``level``."""
    sig = (d["vix"] > level).fillna(False).to_numpy()
    out, left = np.zeros(len(sig)), 0
    for t in range(len(sig)):
        if sig[t]:
            left = hold
        if left > 0:
            out[t] = 1.0
            left -= 1
    return pd.Series(out, index=d["vix"].index)


def overnight_only(d: dict) -> pd.Series:
    """Own QQQ from each close to the next open, every night (1 bp each way)."""
    px, rf = d["qqq_px"], d["rf"]
    night = (px["o"] / px["c"].shift(1) - 1).fillna(0.0)
    return night - 2 * COST


# ------------------------------------------------------------------------------------------------- app strategies


def dive_zone(d: dict, cash: str = "spy", switch: str = "spy") -> pd.Series:
    """Dive Zone exactly as published (no-recent-miss check, idle cash in the market fund above its 200-day, traded
    at the open and close), with the idle-cash fund and the market switch each SPY or QQQ."""
    miss = pd.read_csv(MISSES, parse_dates=["day"])
    cash_close, cash_open = d[cash], d[f"{cash}_open"]
    orig = ld.market_on
    if switch != cash:  # the switch normally follows the cash fund; point it at the other one
        sw = d[switch]
        ld.market_on = lambda m, vix=None: orig(sw, vix)
    try:
        res = ld.backtest(d["panel"], cash_close, "spy_trend", d["tbill"], ld.SLOTS, gl.COST_BPS, start=PICK[0],
                          rules="plus", vix=d["vix"], sector_ret3=d["sector_ret3"], members=d["members"],
                          misses=miss, market_open=cash_open)
    finally:
        ld.market_on = orig
    return res["returns"]


def breakout(d: dict, cash: str = "tbills") -> pd.Series:
    """Tech Breakout Rider as published (idle cash in T-bills), or with idle cash in QQQ while QQQ is above its
    200-day (T-bills otherwise), traded at the open and close like Dive Zone's cash."""
    panel, mem = gl.tech_panel(d)
    if cash == "tbills":
        return brk.backtest(panel, d["qqq"], d["tbill"], brk.SLOTS, gl.COST_BPS, start=PICK[0], members=mem)["returns"]
    C = panel["Close"].astype(float).sort_index().dropna(axis=1, how="all")
    dates = C.index
    p = {f: panel[f].reindex(index=dates, columns=C.columns).astype(float) for f in ("Open", "High", "Low")}
    p["Close"] = C
    q = d["qqq"].reindex(dates)
    qo = d["qqq_open"].reindex(dates)
    gate = brk.qqq_gate(q).fillna(False).to_numpy(bool)
    rf = swing_engine.daily_cash(dates, d["tbill"])
    up = np.r_[False, (q > q.rolling(200).mean()).fillna(False).to_numpy()[:-1]]
    night, day = (qo / q.shift(1) - 1).to_numpy(), (q / qo - 1).to_numpy()
    ok = up & np.isfinite(night) & np.isfinite(day)
    cash_r = (np.where(ok, night, rf), np.where(ok, day, 0.0))
    t0 = max(brk.STRENGTH_DAYS + 20, int(dates.searchsorted(pd.Timestamp(PICK[0]))))
    sig = brk.signal_frames(p, brk.BREAKOUT_DAYS, brk.ADX_MIN, mem)
    run = swing_engine.run(p, sig["buy"], sig["score"], gate, cash_r, exit_signal=sig["exit"], limit=sig["limit"],
                           max_days=brk.MAX_DAYS, slots=brk.SLOTS, cost_bps=gl.COST_BPS, t0=t0,
                           exit_label="21 EMA under 50 EMA")
    return run["equity"].pct_change().fillna(0.0)


# ------------------------------------------------------------------------------------------------- options (model)


def call_overlay(d: dict, share: float = 0.25, months: int = 6, roll: int = 21, markup: float = 0.02,
                 iv_add: float = 0.01) -> pd.Series:
    """Keep ``share`` of the money in ~``months``-month at-the-money QQQ calls while QQQ is above its 200-day, the rest
    (and everything while it is below) in T-bills. Calls are bought at the open after the signal, re-bought every
    ``roll`` sessions, priced with Black-Scholes at VXN + ``iv_add`` and paying ``markup`` of the premium each way
    for the spread. A MODEL: real option prices only exist from Feb 2024 (see ``real_call_check``)."""
    from research.bs import bs_price
    px, rf = d["qqq_px"], d["rf"]
    on = qqq_200(d).to_numpy()
    o, c = px["o"].to_numpy(), px["c"].to_numpy()
    iv = (d["vxn"] / 100 + iv_add).to_numpy()
    r_ann = (rf * wf.DAYS_A_YEAR).to_numpy()
    T0 = months * 21
    out = rf.to_numpy().copy()
    k = left = age = 0
    held = False
    val_prev = 0.0
    for t in range(1, len(px)):
        if not np.isfinite(iv[t]):
            held = False
            continue
        if held:
            v = float(bs_price(c[t], k, max(left, 1) / wf.DAYS_A_YEAR, iv[t], 1, r_ann[t]))
            out[t] = share * (v / val_prev - 1) + (1 - share) * rf.iloc[t]
            val_prev, left, age = v, left - 1, age + 1
            if not on[t]:  # switch off at this close: sold at the close (a 3:55 pm check), spread paid
                out[t] -= share * markup
                held = False
            elif age >= roll:  # roll at the close into a fresh ~6-month at-the-money call, spread paid both ways
                out[t] -= share * 2 * markup
                k, left, age = c[t], T0, 0
                val_prev = float(bs_price(c[t], k, T0 / wf.DAYS_A_YEAR, iv[t], 1, r_ann[t]))
        elif on[t - 1] and np.isfinite(o[t]):  # switch was on at yesterday's close: buy at today's open
            k, left, age = o[t], T0 - 1, 1
            premium = float(bs_price(o[t], k, T0 / wf.DAYS_A_YEAR, iv[t], 1, r_ann[t]))
            v = float(bs_price(c[t], k, left / wf.DAYS_A_YEAR, iv[t], 1, r_ann[t]))
            out[t] = share * (v / premium - 1 - markup) + (1 - share) * rf.iloc[t]
            val_prev, held = v, True
    return pd.Series(out, index=px.index)


def real_call_check(d: dict, folder: str | Path, months: int = 6, every: int = 21) -> pd.DataFrame:
    """Price check for ``call_overlay``: on every ``every``-th session since Feb 2024, the monthly QQQ call nearest
    ``months`` out and nearest the money, its real Alpaca daily trade price against the model (VXN + 1 point)."""
    from research import options_data as od
    from research.bs import bs_price
    f = Path(folder) / "qqq_calls.pkl"
    px = d["qqq_px"]
    from sharkfin.data import alpaca_bars
    raw = alpaca_bars("QQQ", "1Day", od.FIRST_DAY, px.index[-1] - pd.Timedelta(days=1), adjustment="raw")["c"]
    raw.index = pd.DatetimeIndex(raw.index).tz_localize(None).normalize()  # traded prices, for strikes
    days = [t for t in px.loc[od.FIRST_DAY:].index[::every] if t in raw.index]
    rows = []
    want = []
    for t in days:
        target = t + pd.Timedelta(days=months * 30.4)
        fri = pd.date_range(target - pd.Timedelta(days=45), target + pd.Timedelta(days=45), freq="WOM-3FRI")
        exp = min(fri, key=lambda x: abs(x - target))
        s = raw.loc[t]
        k = round(s / 5) * 5
        want.append((t, exp, k, s))
    syms = sorted({od.occ("QQQ", e, "C", k) for _, e, k, _ in want})
    if f.exists():
        bars = pd.read_pickle(f)
    else:
        bars = od.option_bars(syms, "1Day", od.FIRST_DAY, px.index[-1] - pd.Timedelta(days=1))  # free feed: not today
        pd.to_pickle(bars, f)
    if bars.empty:
        return pd.DataFrame()
    bars["day"] = bars["t"].dt.normalize().dt.tz_localize(None)
    for t, e, k, s in want:
        sym = od.occ("QQQ", e, "C", k)
        b = bars[(bars["symbol"] == sym) & (bars["day"] == t)]
        if b.empty:
            continue
        T = (e - t).days / 365
        model = bs_price(s, k, T, d["vxn"].loc[t] / 100 + 0.01, 1, d["rf"].loc[t] * wf.DAYS_A_YEAR)
        rows.append({"Day": t.date(), "Contract": sym, "QQQ": s, "Real (close trade)": float(b["c"].iloc[-1]),
                     "Model": model, "Real / model": float(b["c"].iloc[-1]) / model})
    return pd.DataFrame(rows)


# ------------------------------------------------------------------------------------------------- grading


def windows(end: pd.Timestamp, dates: pd.DatetimeIndex) -> dict:
    i = len(dates[dates <= end]) - 1
    return {"Last 1 year": (dates[i - 252], end), "Last 3 years": (dates[i - 756], end),
            "Last 5 years": (dates[i - 1260], end), "Picking window 2006-Oct 2021": (pd.Timestamp(PICK[0]),
                                                                                    pd.Timestamp(PICK[1]))}


def grade(r: pd.Series, rf: pd.Series, a, b) -> dict:
    r = r.loc[a:b].iloc[1:].dropna()
    if len(r) < 60:
        return {}
    e = (1 + r).cumprod()
    yrs = len(r) / wf.DAYS_A_YEAR
    ex = r - rf.reindex(r.index).fillna(0.0)
    return {"Return/yr": float(e.iloc[-1] ** (1 / yrs) - 1), "Sharpe": float(ex.mean() / r.std() * math.sqrt(252)),
            "Worst drop": float((e / e.cummax() - 1).min())}


def rolling_beat(r: pd.Series, bench: pd.Series, start=PICK[0], n: int = 252) -> float:
    """Share of all rolling ``n``-session spans since ``start`` in which ``r`` grew more than ``bench``."""
    a = np.log1p(r.loc[start:].dropna())
    b = np.log1p(bench.reindex(a.index).fillna(0.0))
    diff = (a - b).rolling(n).sum().dropna()
    return float((diff > 0).mean())


def excess_t(r: pd.Series, bench: pd.Series, a, b) -> float:
    """t-stat of the mean daily return over ``bench`` (above ~2 is unlikely to be luck alone)."""
    x = (r - bench).loc[a:b].iloc[1:].dropna()
    return float(x.mean() / x.std() * math.sqrt(len(x))) if len(x) > 20 and x.std() > 0 else np.nan


def table(series: dict, d: dict) -> pd.DataFrame:
    rf, q = d["rf"], series["QQQ buy and hold"]
    w = windows(d["dates"][-1], d["dates"])
    rows = []
    for name, r in series.items():
        row = {"Strategy": name}
        for label, (a, b) in w.items():
            for k, v in grade(r, rf, a, b).items():
                row[f"{label}: {k}"] = v
        a5, b5 = w["Last 5 years"]
        row["t vs QQQ (5y)"] = excess_t(r, q, a5, b5)
        row["Beat QQQ in rolling 12m since 2006"] = rolling_beat(r, q)
        rows.append(row)
    return pd.DataFrame(rows).set_index("Strategy")


def catalogue(d: dict) -> tuple[dict, pd.DataFrame]:
    """The NQ lab's swing catalogue on daily QQQ (VIX rules included; GEX rules skipped: no GEX file this run).
    Each rule's setting is the one with the best Sharpe on the picking window; it is then graded after it."""
    v = nq_view(d)
    rf = d["rf"]
    out, rows = {}, []
    for s in nq.CATALOGUE:
        if s.kind != "swing" or "gex" in s.needs or s.name == "Buy and hold":
            continue
        best, best_sr, srs = None, -9, []
        for p in s.points:
            try:
                r = s.evaluate(v, p, d["dates"][0])["returns"]
            except Exception:
                continue
            g = grade(r, rf, *PICK)
            sr = g.get("Sharpe", np.nan)
            srs.append(sr)
            if np.isfinite(sr) and sr > best_sr:
                best, best_sr, best_r = p, sr, r
        if best is None:
            continue
        x = (best_r - rf).loc[PICK[0]:PICK[1]]
        dsr = nq.deflated_sharpe(best_sr, srs, len(x), float(x.skew()), float(x.kurt()))
        out[f"NQ lab: {s.name}"] = best_r
        rows.append({"Strategy": f"NQ lab: {s.name}", "Setting (picked 2006-Oct 2021)": str(best),
                     "Settings tried": len(srs), "Pick Sharpe": best_sr, "Deflated Sharpe (pick)": dsr})
    return out, pd.DataFrame(rows).set_index("Strategy")


def run_all(d: dict) -> dict:
    px, rf = d["qqq_px"], d["rf"]
    ones = pd.Series(1.0, index=px.index)
    s = {}
    s["QQQ buy and hold"] = etf_returns(px, ones, rf, cost=0.0)
    s["SPY buy and hold"] = d["spy"].pct_change(fill_method=None).fillna(0.0)
    s["Dive Zone (app: idle cash in SPY)"] = dive_zone(d, "spy", "spy")
    s["Tech Breakout Rider (app: idle cash in T-bills)"] = breakout(d, "tbills")
    s["App mix 70% Dive Zone / 30% Breakout"] = 0.7 * s["Dive Zone (app: idle cash in SPY)"] + \
        0.3 * s["Tech Breakout Rider (app: idle cash in T-bills)"]
    # QQQ versions of the app's own ideas
    s["Dive Zone, idle cash in QQQ (switch on SPY)"] = dive_zone(d, "qqq", "spy")
    s["Dive Zone, idle cash + switch on QQQ"] = dive_zone(d, "qqq", "qqq")
    s["Breakout Rider, idle cash in QQQ"] = breakout(d, "qqq")
    s["Mix 70/30, both idle cash in QQQ"] = 0.7 * s["Dive Zone, idle cash in QQQ (switch on SPY)"] + \
        0.3 * s["Breakout Rider, idle cash in QQQ"]
    s["Momentum leaders, tech list (top 10, SPY 200-day)"] = gl.momentum_leaders(d, universe="tech")["returns"]
    q_off = ~(d["qqq"] > d["qqq"].rolling(200).mean())
    s["Momentum leaders, tech list (top 10, QQQ 200-day)"] = gl.momentum_leaders(d, universe="tech", gate="none",
                                                                                risk_off=q_off)["returns"]
    # QQQ timing
    s["QQQ 200-day switch"] = etf_returns(px, qqq_200(d), rf)
    s["QQQ jump-share gate (PR #41)"] = etf_returns(px, jump_gate(d), rf)
    s["QQQ fear buyer (VIX > 30, hold 6 months)"] = etf_returns(px, fear_pos(d), rf)
    s["QQQ overnight only"] = overnight_only(d)
    s["50% Dive Zone / 50% QQQ 200-day"] = 0.5 * s["Dive Zone (app: idle cash in SPY)"] + 0.5 * s["QQQ 200-day switch"]
    # leverage
    s["2x QQQ held (QLD-like)"] = etf_returns(px, ones, rf, 2.0, LEV_FEE, 0.0)
    s["3x QQQ held (TQQQ-like)"] = etf_returns(px, ones, rf, 3.0, LEV_FEE, 0.0)
    s["2x QQQ with 200-day switch"] = etf_returns(px, qqq_200(d), rf, 2.0, LEV_FEE)
    s["3x QQQ with 200-day switch"] = etf_returns(px, qqq_200(d), rf, 3.0, LEV_FEE)
    # options (model)
    s["QQQ 6-month calls, 25% of money, 200-day switch (model)"] = call_overlay(d)
    return s


def lev_check(d: dict, series: dict) -> pd.DataFrame:
    """How close the modelled 2x / 3x funds track the real QLD / TQQQ (their full lives)."""
    rows = []
    for name, real in (("2x QQQ held (QLD-like)", d["real"]["QLD"]), ("3x QQQ held (TQQQ-like)", d["real"]["TQQQ"])):
        rr = real.pct_change(fill_method=None).dropna()
        m = series[name].reindex(rr.index)
        yrs = len(rr) / 252
        rows.append({"Fund": name, "From": rr.index[0].date(), "Real return/yr": (1 + rr).prod() ** (1 / yrs) - 1,
                     "Model return/yr": (1 + m).prod() ** (1 / yrs) - 1, "Daily correlation": rr.corr(m)})
    return pd.DataFrame(rows)


def main(folder: str) -> None:  # pragma: no cover - needs the downloaded data
    OUT.mkdir(parents=True, exist_ok=True)
    d = load(folder)
    s = run_all(d)
    cat, cat_info = catalogue(d)
    t = table(s, d)
    tc = table({"QQQ buy and hold": s["QQQ buy and hold"], **cat}, d).drop(index="QQQ buy and hold")
    t.to_csv(OUT / "results.csv", float_format="%.4f")
    tc.join(cat_info).to_csv(OUT / "nq_catalogue.csv", float_format="%.4f")
    lev_check(d, s).to_csv(OUT / "leverage_check.csv", index=False, float_format="%.4f")
    pd.DataFrame(s).loc["2021-01-01":].to_csv(OUT / "daily_returns.csv", float_format="%.6g")
    try:  # real option prices (Alpaca keys needed); the model's price check
        rc = real_call_check(d, folder)
        rc.to_csv(OUT / "real_call_check.csv", index=False, float_format="%.4f")
        print(rc.round(3).to_string(), "\nmedian real/model", rc["Real / model"].median())
    except Exception as e:  # no keys or no network: the rest of the lab still stands
        print("real option check skipped:", e)
    # year by year, 2018 on
    yr = pd.DataFrame({k: (1 + v.loc["2018-01-01":]).groupby(v.loc["2018-01-01":].index.year).prod() - 1
                       for k, v in s.items()}).T
    yr.to_csv(OUT / "by_year.csv", float_format="%.4f")
    with pd.option_context("display.width", 250, "display.max_columns", 40, "display.max_colwidth", 60):
        print(t.round(3).to_string())
        print(tc.join(cat_info).round(3).to_string())
        print(lev_check(d, s).round(3).to_string())
        print(yr.round(3).to_string())


if __name__ == "__main__":  # pragma: no cover
    main(sys.argv[1] if len(sys.argv) > 1 else ".lab7")
