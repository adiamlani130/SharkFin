"""Forward test of the 0DTE QQQ iron fly (Dec 2026). Research only, nothing in the app imports this.

The rule is frozen exactly as the Sharpe-2 hunt (sharkfin/options_lab.py) picked it on 2024: at 09:45 New York sell
the at-the-money QQQ same-day call and put, buy wings 1.5% away, hold to the 16:00 close, only on days when the prior
close's GEX is positive, risking 2% of the account per trade. This module only fetches the newer data and re-scores:

  * ``fetch(folder)``  : 09:45 option trade bars for every QQQ trading day from Feb 2024 to now (Alpaca/OPRA),
                         QQQ 5-minute stock bars, and the VIX family from Yahoo into ``folder``.
  * ``score(folder)``  : the full record and the post-original-test forward window, at 1.5, 3 and 5 cents slippage.

DIX.csv (SqueezeMetrics GEX) must be saved in ``folder`` by hand; without it only the unfiltered fly is scored."""
from __future__ import annotations

import math
import os
import sys
from pathlib import Path

import pandas as pd

NY = "America/New_York"
START, ORIG_END = "2024-02-01", pd.Timestamp("2026-11-13")  # the original grading window ended Nov 13 2026


def fetch(folder: str | Path, end: str | None = None) -> None:
    import yfinance as yf

    from sharkfin.data import alpaca_bars
    from sharkfin.options_data import occ, option_bars

    folder = Path(folder)
    (folder / "0dte").mkdir(parents=True, exist_ok=True)
    end = pd.Timestamp(end or pd.Timestamp.now(tz=NY).normalize().tz_localize(None))
    stk = folder / "stk_QQQ_5Min.pkl"
    if not stk.exists():
        s = alpaca_bars("QQQ", "5Min", pd.Timestamp("2024-01-25", tz=NY), pd.Timestamp(end, tz=NY), adjustment="raw")
        s.to_pickle(stk)
    s = pd.read_pickle(stk)
    if not (folder / "idx.pkl").exists():
        idx = yf.download(["^VIX", "^VIX1D", "^VIX9D", "^VXN", "^VIX3M"], start="2023-01-01", progress=False,
                          auto_adjust=False)
        idx.to_pickle(folder / "idx.pkl")
    entry = s[s.index.strftime("%H:%M") == "09:45"]
    for t, row in entry.iterrows():
        day = f"{t:%Y-%m-%d}"
        f = folder / "0dte" / f"QQQ_{day}.pkl"
        if f.exists() or t.tz_localize(None) < pd.Timestamp(START):
            continue
        S = float(row["vw"])
        ks = range(int(S * 0.96), int(S * 1.04) + 2)
        syms = [occ("QQQ", day, cp, k) for k in ks for cp in ("C", "P")]
        ob = option_bars(syms, "5Min", f"{day} 09:45", f"{day} 09:50")
        ob = ob[ob["t"] == pd.Timestamp(f"{day} 09:45", tz=NY)] if len(ob) else ob
        ob.to_pickle(f)


def score(folder: str | Path, out: str | Path) -> pd.DataFrame:
    from sharkfin import options_lab as ol

    folder, out = Path(folder), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    has_gex = (folder / "DIX.csv").exists()
    rows, daily = [], {}
    for slip in (0.015, 0.03, 0.05):
        ol.SLIP = slip
        df = _days(folder, ol, has_gex)
        df.to_pickle(out / f"days_slip{slip}.pkl")
        filters = {"every day": pd.Series(True, index=df.index)}
        if has_gex:
            filters["GEX positive (the rule)"] = (df["gex"] > 0).fillna(False)
        for fname, m in filters.items():
            r = ol.trade_returns(df, "fly_0.015", m)
            daily[f"{fname} | {slip}"] = r
            for wname, lo, hi in (("pick 2024", None, ol.PICK_END), ("original test Jan 2025-Nov 13 2026",
                                  ol.PICK_END + pd.Timedelta(days=1), ORIG_END),
                                  ("NEW forward Nov 14 2026-now", ORIG_END + pd.Timedelta(days=1), None),
                                  ("full 2025-now", ol.PICK_END + pd.Timedelta(days=1), None)):
                d = ol.summarise(r, m, lo, hi)
                rr = r.loc[lo:hi]
                d.update({"filter": fname, "slip_per_leg": slip, "window": wname, "days": len(rr),
                          "total_return": float((1 + rr).prod() - 1)})
                rows.append(d)
    res = pd.DataFrame(rows)
    res.to_csv(out / "fly_forward_results.csv", index=False)
    pd.DataFrame(daily).to_csv(out / "fly_forward_daily.csv")
    return res


def _days(folder: Path, ol, has_gex: bool) -> pd.DataFrame:
    """options_lab.build_days for QQQ, with the context reduced to what's on hand (GEX only if DIX.csv exists)."""
    stock = pd.read_pickle(folder / "stk_QQQ_5Min.pkl")
    days = sorted({f.stem.split("_")[1] for f in (folder / "0dte").glob("QQQ_*.pkl")})
    recs = []
    for day in days:
        s = ol.day_snapshot("QQQ", day, folder, stock)
        if s is None:
            continue
        fly = ol.iron_fly(s, 0.015)
        recs.append({"day": s["day"], "S": s["S"], "settle": s["settle"], "fly_0.015_pnl": fly["pnl"],
                     "fly_0.015_ml": fly["max_loss"], "fly_0.015_real": fly["real"], "credit": fly["credit"]})
    df = pd.DataFrame(recs).set_index("day")
    if has_gex:
        g = pd.read_csv(folder / "DIX.csv", parse_dates=["date"]).set_index("date")["gex"]
        g = g.reindex(g.index.union(df.index)).ffill(limit=3).shift(1)  # prior close only
        df = df.join(g.rename("gex"))
    return df


if __name__ == "__main__":
    cmd = sys.argv[1]
    if cmd == "fetch":
        fetch(sys.argv[2])
    else:
        r = score(sys.argv[2], sys.argv[3])
        pd.set_option("display.width", 250)
        print(r.round(3).to_string())
