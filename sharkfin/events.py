"""Catalysts besides earnings, for the Forecasts page.

* FDA decisions: a PDUFA date named in the stock's recent headlines, inside the forecast window, adds a jump to the
  forecast. Its size comes from SharkFin's Nov 2026 study of 295 FDA decisions on approvals and rejections
  (``research_data/catalyst_lab/fda_decisions.csv``): the chance of approval and the 3-day move after each outcome,
  by company size.
* Everything else (launches, contracts, patents, trial readouts, product events, deals): headlines are tagged so they
  can be listed, and sized by the stock's own big news days. These aren't scheduled in any free data source, and
  published event studies find small average reactions (about +0.4-1% for product and contract news, -2% to +1% for
  large-company trial news) with a wide spread, so they inform the reading but are not added to the forecast range.
"""
from __future__ import annotations

import re
from pathlib import Path

import numpy as np
import pandas as pd

FDA_FILE = Path(__file__).with_name("research_data") / "catalyst_lab" / "fda_decisions.csv"

KINDS = {
    "FDA decision": r"\bPDUFA\b|target action date|FDA (approv|accept|grant)|complete response letter|\bCRL\b",
    "Trial results": r"\b(topline|phase (1|2|3|i{1,3})\b.*(data|results)|trial (met|missed|results))",
    "Launch or product": r"\b(launch(es|ed)?|unveil(s|ed)?|introduc(es|ed)|rollout|new product|product event)\b",
    "Contract or deal": r"\b(contract|award(ed)?|agreement|partnership|order(s)? (worth|valued)|acquir(e|es|ed)|merger)\b",
    "Patent or ruling": r"\b(patent|ruling|court|lawsuit|settlement|verdict)\b",
}
MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"
DATE_RE = re.compile(rf"({MONTHS})\s+(\d{{1,2}}),?\s+(20\d\d)")


def tag(text: str) -> list[str]:
    t = text or ""
    return [k for k, rx in KINDS.items() if re.search(rx, t, re.I)]


def recent(articles: list[dict], days: int = 30) -> list[dict]:
    """Recent headlines that name a catalyst: [{kind, title, link, when}]."""
    cut = pd.Timestamp.now(tz="UTC") - pd.Timedelta(days=days)
    out = []
    for a in articles or []:
        when = pd.to_datetime(a.get("published"), utc=True, errors="coerce")
        if pd.notna(when) and when < cut:
            continue
        kinds = tag(f"{a.get('title', '')} {a.get('summary', '')}")
        if kinds:
            out.append({"kind": kinds[0], "title": a.get("title", ""), "link": a.get("link", ""), "when": when})
    return out


def pdufa_dates(articles: list[dict], after: pd.Timestamp) -> list[pd.Timestamp]:
    """Future dates named next to 'PDUFA' / 'target action date' in headlines or summaries."""
    out = set()
    for a in articles or []:
        text = f"{a.get('title', '')} {a.get('summary', '')}"
        if not re.search(KINDS["FDA decision"], text, re.I):
            continue
        for m in DATE_RE.finditer(text):
            d = pd.to_datetime(" ".join(m.groups()), errors="coerce")
            if pd.notna(d) and d > after:
                out.add(d.normalize())
    return sorted(out)


def size_bucket(market_cap: float) -> str:
    if not np.isfinite(market_cap) or market_cap < 3e8:
        return "Micro (under $300M)"
    if market_cap < 2e9:
        return "Small ($300M-2B)"
    if market_cap < 1e10:
        return "Mid ($2-10B)"
    return "Large (over $10B)"


def fda_move(market_cap: float) -> dict:
    """Chance of approval and the average 3-day move after an approval and after a rejection, for this company size
    (all sizes when the size has too few decisions)."""
    try:
        t = pd.read_csv(FDA_FILE)
    except Exception:
        return {}
    sub = t[t["Company size"] == size_bucket(market_cap)]
    if sub[sub["Decision"].isin(["Approval", "Rejection (CRL)"])]["Decisions"].sum() < 15:
        sub = t[t["Company size"] == "All sizes"]
    row = sub.set_index("Decision")
    try:
        na, nr = float(row.at["Approval", "Decisions"]), float(row.at["Rejection (CRL)", "Decisions"])
        return {"p_approve": na / (na + nr), "approve": float(row.at["Approval", "Decision (3 days)"]),
                "reject": float(row.at["Rejection (CRL)", "Decision (3 days)"]), "n": int(na + nr)}
    except KeyError:
        return {}


def fda_jumps(market_cap: float, n_paths: int, seed: int = 5) -> np.ndarray | None:
    """Log moves for an FDA decision, one per simulated path: approval or rejection by the measured odds, each the
    measured average move with a spread of half its size."""
    m = fda_move(market_cap)
    if not m:
        return None
    rng = np.random.default_rng(seed)
    ok = rng.random(n_paths) < m["p_approve"]
    mean = np.where(ok, m["approve"], m["reject"])
    return np.log1p(np.clip(mean + rng.standard_normal(n_paths) * np.abs(mean) / 2, -0.9, 3.0))


def news_day_size(log_ret: pd.Series, report_days: pd.DatetimeIndex) -> float:
    """How big this stock's big news days are: the median absolute move of its non-earnings days beyond three
    standard deviations over the last two years (NaN with fewer than 3 such days)."""
    r = log_ret.iloc[-504:]
    r = r[~r.index.isin(report_days)]
    big = r[r.abs() > 3 * r.std()]
    return float(big.abs().median()) if len(big) >= 3 else np.nan
