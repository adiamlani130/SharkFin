"""Financial statements, consensus growth, and accounting quality / distress scores.

All functions operate on plain numbers or pandas objects so they are testable
without network access. ``Financials`` normalises yfinance statement frames
(rows = line items, columns = fiscal period end dates, newest first).
"""

from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

DEFAULT_TAX = 0.21


# ---------------------------------------------------------------------------
# Statement normalisation
# ---------------------------------------------------------------------------


def _line(df: pd.DataFrame | None, *names: str) -> pd.Series:
    """First matching statement line as a Series (newest first), else empty."""
    if df is None or df.empty:
        return pd.Series(dtype=float)
    for n in names:
        if n in df.index:
            s = pd.to_numeric(df.loc[n], errors="coerce")
            if isinstance(s, pd.DataFrame):
                s = s.iloc[0]
            return s
    return pd.Series(dtype=float)


def _v(s: pd.Series, i: int = 0, default=np.nan) -> float:
    s = s.dropna() if s is not None else s
    if s is None or len(s) <= i:
        return default
    return float(s.iloc[i])


@dataclass
class Financials:
    income: pd.DataFrame | None = None
    balance: pd.DataFrame | None = None
    cashflow: pd.DataFrame | None = None

    def revenue(self): return _line(self.income, "Total Revenue", "Operating Revenue")
    def gross_profit(self): return _line(self.income, "Gross Profit")
    def ebit(self): return _line(self.income, "EBIT", "Operating Income")
    def ebitda(self): return _line(self.income, "EBITDA", "Normalized EBITDA")
    def net_income(self): return _line(self.income, "Net Income", "Net Income Common Stockholders")
    def interest_expense(self): return _line(self.income, "Interest Expense", "Interest Expense Non Operating").abs()
    def pretax_income(self): return _line(self.income, "Pretax Income")
    def tax(self): return _line(self.income, "Tax Provision")
    def total_assets(self): return _line(self.balance, "Total Assets")
    def total_liabilities(self): return _line(self.balance, "Total Liabilities Net Minority Interest", "Total Liabilities")
    def current_assets(self): return _line(self.balance, "Current Assets")
    def current_liabilities(self): return _line(self.balance, "Current Liabilities")
    def long_term_debt(self): return _line(self.balance, "Long Term Debt", "Long Term Debt And Capital Lease Obligation")
    def total_debt(self): return _line(self.balance, "Total Debt")
    def cash(self): return _line(self.balance, "Cash Cash Equivalents And Short Term Investments", "Cash And Cash Equivalents")
    def equity(self): return _line(self.balance, "Stockholders Equity", "Common Stock Equity")
    def retained_earnings(self): return _line(self.balance, "Retained Earnings")
    def shares(self): return _line(self.balance, "Ordinary Shares Number", "Share Issued")
    def cfo(self): return _line(self.cashflow, "Operating Cash Flow", "Cash Flow From Continuing Operating Activities")
    def capex(self): return _line(self.cashflow, "Capital Expenditure").abs()
    def sbc(self): return _line(self.cashflow, "Stock Based Compensation")

    def fcf(self) -> pd.Series:
        f = _line(self.cashflow, "Free Cash Flow")
        if f.dropna().empty:
            f = self.cfo() - self.capex()
        return f

    def effective_tax_rate(self) -> float:
        t, p = self.tax(), self.pretax_income()
        rates = (t / p).replace([np.inf, -np.inf], np.nan).dropna()
        rates = rates[(rates > 0) & (rates < 0.5)]
        return float(rates.iloc[:3].mean()) if len(rates) else DEFAULT_TAX

    def revenue_cagr(self, years: int = 3) -> float:
        r = self.revenue().dropna()
        if len(r) < 2:
            return np.nan
        n = min(years, len(r) - 1)
        if r.iloc[n] <= 0 or r.iloc[0] <= 0:
            return np.nan
        return float((r.iloc[0] / r.iloc[n]) ** (1 / n) - 1)


def forward_growth(growth_estimates) -> float:
    """Consensus next-fiscal-year growth (``+1y`` row of Yahoo's growth
    estimates), falling back to long-term growth; NaN when unavailable."""
    if not isinstance(growth_estimates, pd.DataFrame) or growth_estimates.empty:
        return np.nan
    col = "stockTrend" if "stockTrend" in growth_estimates.columns else growth_estimates.columns[0]
    for row in ("+1y", "LTG"):
        if row in growth_estimates.index:
            v = pd.to_numeric(pd.Series([growth_estimates.at[row, col]]), errors="coerce").iloc[0]
            if np.isfinite(v):
                return float(v)
    return np.nan


# ---------------------------------------------------------------------------
# Quality and distress scores
# ---------------------------------------------------------------------------


@dataclass
class ScoreResult:
    score: float
    max_score: float
    label: str
    components: list = field(default_factory=list)  # (name, value/passed, detail)


def piotroski_f_score(fin: Financials) -> ScoreResult | None:
    """Piotroski (2000) 9-point F-score from two consecutive fiscal years."""
    ni, cfo, ta = fin.net_income(), fin.cfo(), fin.total_assets()
    if len(ta.dropna()) < 3 or len(ni.dropna()) < 2:
        return None
    ta0, ta1, ta2 = _v(ta, 0), _v(ta, 1), _v(ta, 2)
    roa0, roa1 = _v(ni, 0) / ((ta0 + ta1) / 2), _v(ni, 1) / ((ta1 + ta2) / 2)
    cfo0 = _v(cfo, 0)
    ltd = fin.long_term_debt()
    lev0, lev1 = _v(ltd, 0, 0) / ta0, _v(ltd, 1, 0) / ta1
    ca, cl = fin.current_assets(), fin.current_liabilities()
    cr0, cr1 = _v(ca, 0) / _v(cl, 0), _v(ca, 1) / _v(cl, 1)
    sh = fin.shares()
    rev, gp = fin.revenue(), fin.gross_profit()
    gm0, gm1 = _v(gp, 0) / _v(rev, 0), _v(gp, 1) / _v(rev, 1)
    at0, at1 = _v(rev, 0) / ta1, _v(rev, 1) / ta2

    tests = [
        ("Positive ROA", roa0 > 0, f"ROA {roa0:.1%}"),
        ("Positive operating cash flow", cfo0 > 0, f"CFO {cfo0/1e9:.2f}B"),
        ("Improving ROA", roa0 > roa1, f"{roa1:.1%} → {roa0:.1%}"),
        ("Cash earnings > accounting earnings (accruals)", cfo0 / ta0 > roa0, f"CFO/TA {cfo0/ta0:.1%}"),
        ("Falling leverage", lev0 <= lev1, f"LTD/TA {lev1:.1%} → {lev0:.1%}"),
        ("Improving liquidity", cr0 > cr1, f"Current ratio {cr1:.2f} → {cr0:.2f}"),
        ("No dilution", _v(sh, 0, 0) <= _v(sh, 1, 0) * 1.005 if len(sh.dropna()) > 1 else True, "Share count"),
        ("Improving gross margin", gm0 > gm1, f"{gm1:.1%} → {gm0:.1%}"),
        ("Improving asset turnover", at0 > at1, f"{at1:.2f} → {at0:.2f}"),
    ]
    tests = [(n, bool(p) if np.isfinite(float(p)) else False, d) for n, p, d in tests]
    s = sum(p for _, p, _ in tests)
    label = "Strong" if s >= 7 else "Average" if s >= 4 else "Weak"
    return ScoreResult(s, 9, label, tests)


def altman_z(fin: Financials, market_cap: float) -> ScoreResult | None:
    """Altman Z-score (original public-company model)."""
    ta = _v(fin.total_assets())
    if not np.isfinite(ta) or ta <= 0:
        return None
    wc = _v(fin.current_assets()) - _v(fin.current_liabilities())
    re = _v(fin.retained_earnings(), 0, 0.0)
    ebit = _v(fin.ebit())
    tl = _v(fin.total_liabilities())
    sales = _v(fin.revenue())
    parts = [
        ("Working capital / assets", 1.2, wc / ta),
        ("Retained earnings / assets", 1.4, re / ta),
        ("EBIT / assets", 3.3, ebit / ta),
        ("Market cap / liabilities", 0.6, market_cap / tl if tl else np.nan),
        ("Sales / assets", 1.0, sales / ta),
    ]
    z = sum(w * x for _, w, x in parts if np.isfinite(x))
    label = "Safe" if z > 2.99 else "Grey zone" if z > 1.81 else "Distress"
    return ScoreResult(float(z), np.nan, label, [(n, x, f"weight {w}") for n, w, x in parts])


def quality_metrics(fin: Financials, market_cap: float = np.nan) -> dict:
    """ROIC, gross profitability, accruals, margins, cash conversion, leverage."""
    ta = _v(fin.total_assets())
    ebit, t = _v(fin.ebit()), fin.effective_tax_rate()
    invested = _v(fin.total_debt(), 0, 0.0) + _v(fin.equity()) - _v(fin.cash(), 0, 0.0)
    rev = _v(fin.revenue())
    ni, cfo = _v(fin.net_income()), _v(fin.cfo())
    out = {
        "ROIC": ebit * (1 - t) / invested if invested and invested > 0 else np.nan,
        "ROE": ni / _v(fin.equity()) if _v(fin.equity()) > 0 else np.nan,
        "Gross profitability (GP/TA)": _v(fin.gross_profit()) / ta if ta else np.nan,
        "Gross margin": _v(fin.gross_profit()) / rev if rev else np.nan,
        "Operating margin": ebit / rev if rev else np.nan,
        "FCF margin": _v(fin.fcf()) / rev if rev else np.nan,
        "Cash conversion (CFO/NI)": cfo / ni if ni and ni > 0 else np.nan,
        "Sloan accruals (NI-CFO)/TA": (ni - cfo) / ta if ta else np.nan,
        "Net debt / EBITDA": (_v(fin.total_debt(), 0, 0.0) - _v(fin.cash(), 0, 0.0)) / _v(fin.ebitda())
        if _v(fin.ebitda()) and _v(fin.ebitda()) > 0 else np.nan,
        "Interest coverage (EBIT/int)": ebit / _v(fin.interest_expense()) if _v(fin.interest_expense()) else np.nan,
        "SBC / revenue": _v(fin.sbc(), 0, np.nan) / rev if rev else np.nan,
        "Revenue CAGR (3y)": fin.revenue_cagr(3),
    }
    if np.isfinite(market_cap) and market_cap > 0:
        out["FCF yield"] = _v(fin.fcf()) / market_cap
        out["Earnings yield"] = ni / market_cap
    return {k: float(v) if v is not None and np.isfinite(v) else np.nan for k, v in out.items()}
