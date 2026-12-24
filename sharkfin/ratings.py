"""SharkFin Ratings: six ratings and an overall Shark Score, each a percentile within the stock's own sector
(0-100, where 50 is the sector's middle stock).

  Value     five multiples against the sector: earnings yield (P/E), free-cash-flow yield, sales yield (P/S),
            EBITDA / enterprise value and book / price.
  Quality   return on invested capital (ROIC) and how steady the operating margin has been over five years (from SEC
            filings; ROIC from Yahoo, with SEC filling gaps).
  Momentum  the past year's gain skipping the last month, how steady the climb was, and the gain per unit of risk
            (the gain divided by volatility).
  Earnings  the last quarter's EPS surprise and the run of quarters that beat estimates. Context.
  Pullback  how far the stock fell over the last month (a bigger drop scores higher). Context.
  Risk      volatility and the worst drop over the past year (higher = riskier). Context.

The Shark Score averages Value, Quality and Momentum. SharkFin's Dec 2026 study rebuilt all three from SEC filings
for every S&P 500 member since 2010: no ranking (these, each multiple alone, or a machine-learning blend) reliably
picked the next year's winners, but the Shark list (the six safety rules, then the highest Shark Scores) cut the
share of picks that lost 20%+ within a year from 10-14% to 6-8%.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

SEC_QUALITY = Path(__file__).with_name("research_data") / "sec_quality.csv"


@lru_cache(maxsize=1)
def sec_quality() -> pd.DataFrame:
    """ROIC, operating margin and the 5-year spread of the operating margin per S&P 500 stock, from SEC filings
    (``research_data/sec_quality.csv``, rebuilt from the SEC's company facts)."""
    try:
        return pd.read_csv(SEC_QUALITY, index_col=0)
    except Exception:
        return pd.DataFrame(columns=["op_margin_std_5y", "op_margin", "roic"])

SCORE_PARTS = ("Value", "Quality", "Momentum")
NAMES = {"Shark Score": "Shark Score", "Value": "Value", "Quality": "Quality", "Momentum": "Momentum",
         "Earnings": "Earnings", "Pullback": "Pullback", "Risk": "Risk"}
HELP = {
    "Shark Score": "The average of the Value, Quality and Momentum ratings: 0-100 against the stock's sector, where 50 "
                   "is the middle stock.",
    "Value": "Five multiples against the sector: P/E, price to free cash flow, price to sales, EV/EBITDA and price to "
             "book. Higher = cheaper than its sector.",
    "Quality": "Return on invested capital and how steady the operating margin has been over five years, against the "
               "sector. Higher = a business that earns more on its capital, more reliably.",
    "Momentum": "The past year's gain (skipping the last month), how steady the climb was, and the gain per unit of "
                "volatility, against the sector. Higher = a stronger, smoother uptrend.",
    "Earnings": "The last quarter's EPS surprise and the run of quarters that beat estimates, against the sector. "
                "Context: not part of the Shark Score.",
    "Pullback": "How far the stock fell over the last month, against the sector. Higher = a bigger recent drop. Context.",
    "Risk": "Volatility and the worst drop over the past year, against the sector. Higher = riskier. Context.",
}

# Sector names from Yahoo and from the S&P 500 (GICS) list, mapped to the SPDR sector ETFs.
SECTOR_ETF = {
    "Technology": "XLK", "Information Technology": "XLK",
    "Financial Services": "XLF", "Financials": "XLF",
    "Healthcare": "XLV", "Health Care": "XLV",
    "Consumer Cyclical": "XLY", "Consumer Discretionary": "XLY",
    "Communication Services": "XLC",
    "Industrials": "XLI",
    "Consumer Defensive": "XLP", "Consumer Staples": "XLP",
    "Energy": "XLE", "Utilities": "XLU", "Real Estate": "XLRE",
    "Basic Materials": "XLB", "Materials": "XLB",
}
GICS_OF_ETF = {"XLK": "Information Technology", "XLF": "Financials", "XLV": "Health Care", "XLY": "Consumer Discretionary",
               "XLC": "Communication Services", "XLI": "Industrials", "XLP": "Consumer Staples", "XLE": "Energy",
               "XLU": "Utilities", "XLRE": "Real Estate", "XLB": "Materials"}


def to_gics(sector) -> str | None:
    etf = SECTOR_ETF.get(str(sector)) if sector is not None else None
    return GICS_OF_ETF.get(etf) if etf else None


def sector_rank(x: pd.Series, sectors: pd.Series | None, min_group: int = 5) -> pd.Series:
    """Percentile within each sector on a 0-100 scale (50 = the sector's middle).
    Sectors with fewer than ``min_group`` stocks fall back to the whole list."""
    x = pd.to_numeric(x, errors="coerce")
    out = x.rank(pct=True) * 100
    if sectors is None:
        return out
    sec = sectors.reindex(x.index)
    for _, idx in sec.groupby(sec).groups.items():
        grp = x.loc[idx]
        if grp.notna().sum() >= min_group:
            out.loc[idx] = grp.rank(pct=True) * 100
    return out.where(x.notna())


def _blend(parts: list[pd.Series]) -> pd.Series:
    """Average of the available percentile ranks (NaN where none is available)."""
    return pd.concat(parts, axis=1).mean(axis=1, skipna=True) if parts else pd.Series(dtype=float)


def price_components(close: pd.DataFrame) -> pd.DataFrame:
    """Raw price inputs at the last row of a dates x tickers panel."""
    close = close.astype(float)
    c = close.ffill()
    n = len(c)
    out = pd.DataFrame(index=close.columns)
    out["mom_12_1"] = c.iloc[-22] / c.iloc[-253] - 1 if n > 252 else np.nan
    rets = close.pct_change(fill_method=None)
    w = rets.iloc[-252:-21]
    out["steady_climb"] = ((w > 0).mean() - (w < 0).mean()).where(w.notna().sum() >= 150) if len(w) else np.nan
    out["ret_1m"] = c.iloc[-1] / c.iloc[-22] - 1 if n > 22 else np.nan
    yr = close.iloc[-252:]
    out["volatility"] = yr.pct_change(fill_method=None).std() * np.sqrt(252)
    out["risk_adj_mom"] = out["mom_12_1"] / out["volatility"].where(out["volatility"] > 0)
    out["worst_drop"] = (yr / yr.cummax() - 1).min()
    out.loc[yr.notna().sum() < 200, ["volatility", "worst_drop", "risk_adj_mom"]] = np.nan
    return out


def value_inputs(info_df: pd.DataFrame) -> pd.DataFrame:
    """The five value multiples (as yields, higher = cheaper) and the quality inputs, from Yahoo company data."""
    g = lambda c: pd.to_numeric(info_df[c], errors="coerce") if c in info_df else pd.Series(np.nan, index=info_df.index)
    price = g("currentPrice").fillna(g("regularMarketPrice"))
    mcap = g("marketCap").where(lambda x: x > 0)
    ev = g("enterpriseValue").where(lambda x: x > 0)
    ey = (g("trailingEps") / price.where(price > 0)).fillna(1 / g("trailingPE").where(lambda x: x > 0))
    ni, ocf, rev = g("netIncomeToCommon"), g("operatingCashflow"), g("totalRevenue")
    # ROIC: after-tax operating profit over the capital invested (equity + debt - cash); SEC fills Yahoo's gaps
    equity = g("bookValue") * g("sharesOutstanding")
    invested = (equity + g("totalDebt").fillna(0) - g("totalCash").fillna(0)).where(lambda x: x > 0)
    sec = sec_quality().reindex(info_df.index)
    roic = (g("operatingMargins") * rev * 0.79 / invested).fillna(sec["roic"])
    return pd.DataFrame({
        "earnings_yield": ey.clip(-0.5, 0.5), "fcf_yield": (g("freeCashflow") / mcap).clip(-0.5, 0.5),
        "sales_yield": (rev / mcap).clip(0, 20), "ebitda_ev": (g("ebitda") / ev).clip(-0.5, 0.5),
        "book_yield": (1 / g("priceToBook").where(lambda x: x > 0)).clip(0, 20),
        "roe": g("returnOnEquity").clip(-1, 1), "roa": g("returnOnAssets").clip(-0.5, 0.5),
        "gross_margin": g("grossMargins").clip(-1, 1), "cash_conversion": ((ocf - ni) / rev.where(rev > 0)).clip(-1, 1),
        "roic": roic.clip(-1, 2), "margin_steadiness": -sec["op_margin_std_5y"],
    })


def ratings(close: pd.DataFrame, sectors: pd.Series | None, info_df: pd.DataFrame | None = None,
            earn_f: pd.DataFrame | None = None) -> pd.DataFrame:
    """Value, Momentum, Earnings, Pullback, Risk and the Shark Score (0-100 within sector) for every column of
    ``close``. ``info_df`` is Yahoo company data and ``earn_f`` is ``factors.earnings_factor_frame`` output; without
    them Value and Earnings are left empty and the Shark Score uses Momentum alone."""
    pc = price_components(close)
    secs = sectors.reindex(pc.index) if sectors is not None else None
    rk = lambda x: sector_rank(x, secs)
    out = pd.DataFrame(index=pc.index)
    if info_df is not None and not info_df.empty:
        vi = value_inputs(info_df.reindex(pc.index))
        out["Value"] = _blend([rk(vi[c]) for c in ("earnings_yield", "fcf_yield", "sales_yield", "ebitda_ev", "book_yield")])
        q = [rk(vi[c]) for c in ("roic", "margin_steadiness") if vi[c].notna().any()]
        out["Quality"] = _blend(q or [rk(vi[c]) for c in ("roe", "roa", "gross_margin", "cash_conversion")])
        pc = pc.join(vi)
    else:
        out["Value"], out["Quality"] = np.nan, np.nan
    out["Momentum"] = _blend([rk(pc["mom_12_1"]), rk(pc["steady_climb"]), rk(pc["risk_adj_mom"])])
    if earn_f is not None and not earn_f.empty:
        ef = earn_f.reindex(pc.index)
        out["Earnings"] = _blend([rk(ef[c]) for c in ("eps_surprise", "beat_streak") if c in ef])
        pc = pc.join(ef[[c for c in ("eps_surprise", "beat_streak") if c in ef]])
    else:
        out["Earnings"] = np.nan
    out["Pullback"] = rk(-pc["ret_1m"])
    out["Risk"] = _blend([rk(pc["volatility"]), rk(-pc["worst_drop"])])
    out["Shark Score"] = shark_score(out)
    return out.join(pc)


def shark_score(r: pd.DataFrame | dict) -> pd.Series | float:
    """Average of the available Value, Quality and Momentum ratings (needs at least two, or Momentum alone when
    no company data was loaded at all)."""
    if isinstance(r, dict):
        vals = [r.get(k) for k in SCORE_PARTS if r.get(k) is not None and np.isfinite(r.get(k))]
        return float(np.mean(vals)) if len(vals) >= 2 else np.nan
    parts = r[list(SCORE_PARTS)]
    n = parts.notna().sum(axis=1)
    need = 2 if parts[["Value", "Quality"]].notna().any().any() else 1
    return parts.mean(axis=1, skipna=True).where(n >= need)


def sector_context(symbol: str, stock_close: pd.Series, sector, etf_close: pd.DataFrame,
                   member_close: pd.DataFrame | None = None, member_sectors: pd.Series | None = None) -> dict:
    """How the stock's sector is doing, and the stock against it.

    ``etf_close`` holds the SPDR sector ETFs (columns = tickers);
    ``member_close``/``member_sectors`` are the S&P 500 closes and GICS sectors
    for the breadth reading."""
    etf = SECTOR_ETF.get(str(sector)) if sector else None
    if not etf or etf not in etf_close or etf_close[etf].dropna().shape[0] < 130:
        return {}
    six = {c: float(s.iloc[-1] / s.iloc[-127] - 1) for c in etf_close for s in [etf_close[c].dropna()] if len(s) > 127}
    ranked = sorted(six, key=six.get, reverse=True)
    e = etf_close[etf].dropna()
    out = {"etf": etf, "gics": GICS_OF_ETF[etf], "sector_6m": six[etf], "rank": ranked.index(etf) + 1, "n_sectors": len(six),
           "off_high": float(e.iloc[-1] / e.iloc[-252:].max() - 1)}
    s = stock_close.dropna()
    out["stock_6m"] = float(s.iloc[-1] / s.iloc[-127] - 1) if len(s) > 127 else np.nan
    out["vs_sector"] = out["stock_6m"] - out["sector_6m"] if np.isfinite(out["stock_6m"]) else np.nan
    out["breadth"], out["breadth_n"] = np.nan, 0
    if member_close is not None and member_sectors is not None:
        cols = [c for c in member_sectors.index[member_sectors == out["gics"]] if c in member_close]
        if cols:
            mc = member_close[cols].iloc[-260:]
            last, sma = mc.ffill().iloc[-1], mc.iloc[-200:].mean()
            ok = sma.notna() & (mc.notna().sum() >= 200)
            if ok.sum() >= 5:
                out["breadth"], out["breadth_n"] = float((last[ok] > sma[ok]).mean()), int(ok.sum())
    return out
