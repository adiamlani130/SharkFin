"""Where GEX helps next to the VIX: the check behind the dashboard's GEX line (docs/GEX_IN_APP.md).

Inputs: SqueezeMetrics' DIX.csv (daily S&P 500 close and dealer GEX), Yahoo's ^VIX and ^VIX1D closes. A day's GEX
and VIX are both known by its close; each is ranked only against the 252 sessions before it (sharkfin.gex), and
compared with the next day's S&P move. The bands are fixed (bottom fifth, middle, top fifth) and were read on
2012-2020 first; 2021-2026 is the check.

    python -m research.gex_app_check            # downloads, prints the tables, writes .lab_gex/results.csv
"""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd

from sharkfin import data, gex

SPLIT = "2020-12-31"
OUT = Path(".lab_gex")


def by_band(t: pd.DataFrame, cols=("gb",)) -> pd.DataFrame:
    t = t.dropna(subset=["next", "implied"])
    return t.groupby(list(cols)).apply(lambda g: pd.Series({
        "days": len(g), "move_vs_vix": (g["next"].abs() / g["implied"]).mean(), "avg_move": g["next"].abs().mean(),
        "drop2_odds": (g["next"] <= gex.BIG_DROP).mean(), "avg_return": g["next"].mean(),
        "t_return": g["next"].mean() / g["next"].std() * math.sqrt(len(g)) if len(g) > 2 else np.nan}),
        include_groups=False)


def forecast_r2(t: pd.DataFrame, implied: str = "implied", split: str = SPLIT) -> dict:
    """Out-of-sample R2 of log |next move| on log implied move, with and without the GEX percentile."""
    a = t.dropna(subset=["next", implied, "gp"]).copy()
    a = a[a["next"].abs() > 0]
    a["ly"], a["li"] = np.log(a["next"].abs()), np.log(a[implied])
    tr, te = a[:split], a[pd.Timestamp(split) + pd.Timedelta(days=1):]
    out = {}
    for name, cols in (("vix_only", ["li"]), ("vix_plus_gex", ["li", "gp"])):
        X = lambda x: np.column_stack([np.ones(len(x))] + [x[c] for c in cols])  # noqa: E731
        b = np.linalg.lstsq(X(tr), tr["ly"], rcond=None)[0]
        p = X(te) @ b
        out[name] = 1 - np.sum((te["ly"] - p) ** 2) / np.sum((te["ly"] - te["ly"].mean()) ** 2)
    return out


def main() -> None:
    OUT.mkdir(exist_ok=True)
    g = data.gex_history()
    vix = data.download_prices(("^VIX", "^VIX1D"), period="max")
    t = gex.table(g, vix["^VIX"])
    t["implied1d"] = vix["^VIX1D"].reindex(t.index) / 100 / math.sqrt(252) if "^VIX1D" in vix else np.nan
    rows = []
    for name, part in (("2012-2020", t[:SPLIT]), ("2021-2026", t["2021":])):
        b = by_band(part)
        b["period"] = name
        rows.append(b.reset_index())
        print(f"\n{name}: next-day S&P move by GEX band\n", b.round(4))
        print(by_band(part, ("vb", "gb")).round(4))
    print("\nOut-of-sample R2, log next-day move (fit 2012-20, test 2021-26):", forecast_r2(t))
    v1 = t.dropna(subset=["implied1d"])
    if len(v1) > 300:
        print("Against VIX1D (fit to 2024, test 2025-26):", forecast_r2(v1, "implied1d", "2024-12-31"))
        print(v1.assign(implied=v1["implied1d"]).pipe(by_band).round(4))
    print("GEX vs VIX percentile correlation:", round(t[["gp", "vp"]].corr().iloc[0, 1], 2))
    pd.concat(rows).to_csv(OUT / "results.csv", index=False)


if __name__ == "__main__":
    main()
