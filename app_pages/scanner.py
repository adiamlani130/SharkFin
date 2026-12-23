"""Top Performers: the Shark list (six safety rules, then the highest Shark Scores), every stock's ratings, and what
SharkFin's 2010-26 study found about ranking stocks."""


from pathlib import Path

import pandas as pd
import streamlit as st

from sharkfin import catalysts, data, factors, ratings, ui

ui.header("Top Performers",
          "Rates every stock in an index against its own sector on value, quality and momentum (the Shark Score), and "
          "lists the ones that also pass six safety rules.")

c1, c2, c3 = st.columns([2, 2, 2], vertical_alignment="bottom")
uni_name = c1.selectbox("Universe", ["S&P 500", "Nasdaq-100", "Dow 30", "S&P 500 + Nasdaq-100", "My watchlist + portfolio"],
                        key="tp_uni", persist_state="session")
use_fund = c2.toggle("Include company data", value=True, key="tp_fund", persist_state="session",
                     help="Value, Quality and the Shark list need each company's figures. They are kept for 12 hours, "
                          "so only the first scan is slow.")
top_n = c3.slider("Show top / bottom", 5, 25, 10, key="tp_top", persist_state="session")
tw = dict(factors.DEFAULT_THEME_WEIGHTS)  # the safety rules read trend, steadiness, volatility and value from these


def get_universe(name):
    if name == "My watchlist + portfolio":
        return sorted(set(st.session_state.watchlist) | {p["symbol"] for p in st.session_state.portfolio})
    return data.universe(name)


@data.ttl_cache(1800, disk=True)
def scan_data(symbols: tuple, with_fund: bool) -> dict | None:
    """Everything a scan needs except the weights, so moving a weight slider only re-scores."""
    px = data.download_prices(symbols, period="2y")
    px = px.dropna(axis=1, thresh=int(len(px) * 0.8)) if len(px) else px
    if px.empty or px.shape[1] < 5:
        return None
    out = {"px": px, "pf": factors.price_factor_frame(px), "ff": None, "ef": None, "sectors": None,
           "names": pd.Series(dtype=object), "info": pd.DataFrame()}
    tab = data.sp500_table().set_index("Symbol")
    if with_fund:
        info_df = data.infos(symbols).reindex(px.columns)
        out.update(info=info_df, ff=factors.fundamental_factor_frame(info_df),
                   ef=factors.earnings_factor_frame({s: e for s, e in data.earnings_histories(symbols).items()
                                                     if s in px.columns}),
                   sectors=info_df["sector"] if "sector" in info_df else None,
                   names=info_df["shortName"] if "shortName" in info_df else out["names"])
    if out["sectors"] is None or out["sectors"].isna().all():
        out["sectors"] = tab["Sector"].reindex(px.columns) if "Sector" in tab else None
    if not len(out["names"]):
        out["names"] = tab["Name"].reindex(px.columns) if "Name" in tab else out["names"]
    return out


def load_scan(symbols: tuple, with_fund: bool, slot) -> dict | None:
    """Download what the scan needs with a progress bar, then build it. Each download is cached as soon as it
    finishes, so a scan interrupted by a settings change resumes where it stopped."""
    if scan_data.cached(symbols, with_fund):
        return scan_data(symbols, with_fund)
    jobs = [(data.download_prices, (symbols,), {"period": "2y"})]
    if with_fund:
        need_info = not getattr(data.infos, "cached", lambda *a: False)(symbols)
        need_earn = not getattr(data.earnings_histories, "cached", lambda *a: False)(symbols)
        for s in symbols:  # interleaved, so the slow earnings pages don't wait behind the company data
            jobs += [(data.earnings_history, (s,))] * need_earn + [(data.info, (s,))] * need_info
    with slot.container(), st.status(f"Scanning {len(symbols)} stocks…", expanded=True) as box:
        what = "prices, company data and earnings history" if with_fund else "prices"
        bar = st.progress(0.0, text=f"Downloading {what}…")
        st.caption("Earnings history is the slow part the first time (Yahoo serves it one stock at a time). It is "
                   "saved until each company reports again, so later scans are much quicker.")

        def tick(done, total):
            bar.progress(done / total, text=f"Downloading {what}: {done:,} of {total:,} done")

        data.prefetch(jobs, progress=tick)
        box.update(label="Scoring…")
        out = scan_data(symbols, with_fund)
        box.update(label=f"Scanned {out['px'].shape[1]} stocks" if out else "Scan failed",
                   state="complete" if out else "error", expanded=False)
    return out


@st.cache_data(ttl=1800, show_spinner=False)
def scan(symbols: tuple, with_fund: bool, weights: tuple):
    d = scan_data(symbols, with_fund)
    if d is None:
        return None, None, None
    scores = factors.composite_scores(d["pf"], d["ff"], d["sectors"], dict(weights), earn_f=d["ef"])
    scores["Sector"] = d["sectors"].reindex(scores.index) if d["sectors"] is not None else None
    scores["Name"] = d["names"].reindex(scores.index)
    scores["Price"] = d["px"].iloc[-1].reindex(scores.index)
    return scores.dropna(subset=["Composite"]).sort_values("Composite", ascending=False), d["px"], d["info"]


@st.cache_data(ttl=1800, show_spinner=False)
def sector_ratings(symbols: tuple, with_fund: bool) -> pd.DataFrame:
    d = scan_data(symbols, with_fund)
    if d is None:
        return pd.DataFrame()
    return ratings.ratings(d["px"], d["sectors"], d["info"] if with_fund else None, d["ef"] if with_fund else None)


syms = get_universe(uni_name)
if len(syms) < 5:
    st.info("Add at least 5 stocks to your watchlist or portfolio to scan them, or pick an index.")
    st.stop()

# The scan runs for the settings that were current when Scan was pressed: a new universe or the company-data toggle
# needs another press, because it means new downloads.
want = (uni_name, tuple(syms), bool(use_fund))
if st.button(f"Scan {len(syms)} stocks", type="primary", width="stretch"):
    st.session_state.scan_req = want
elif "scan_req" not in st.session_state and scan_data.cached(want[1], want[2]):
    st.session_state.scan_req = want  # this scan is already saved (an earlier visit): show it without a press
req = st.session_state.get("scan_req")
if req is None:
    st.stop()
note = st.empty()  # one fixed spot for the progress or a settings notice, so the tabs below never shift
req_name, req_syms, req_fund = req
if req != want:
    what = f"{req_name} {'with' if req_fund else 'without'} company data"
    if not scan_data.cached(req_syms, req_fund):
        note.info(f"You changed the settings while {what} was scanning, so that scan stopped. Press **Scan** to scan "
                "with the new settings. Downloads that already finished are kept.")
        st.stop()
    note.info(f"Showing the last scan ({what}). Press **Scan** to update it to the new settings.")
if load_scan(req_syms, req_fund, note) is None:
    st.error("Couldn't download prices for this universe right now. Try again in a minute.")
    st.stop()
use_fund = req_fund
if not use_fund:
    tw = {t: w for t, w in tw.items() if t not in factors.FUNDAMENTAL_FACTORS and t not in factors.EARNINGS_FACTORS}
scores, px, info_df = scan(req_syms, use_fund, tuple(sorted(tw.items())))
syms = list(req_syms)

top_n = min(top_n, len(scores) // 2)
n_fund = int(info_df["sector"].notna().sum()) if use_fund and "sector" in info_df else 0
if use_fund and n_fund < 0.8 * len(scores):
    st.warning(f"Yahoo only returned company data for {n_fund} of {len(scores)} stocks (it rate-limits bursts of requests), "
               "so Value and Quality are missing for the rest. Re-run the scan in a few minutes to fill them in.")

tabs = st.tabs(["Shark list", "All stocks", "Does it work?"], key="tp_view", on_change="rerun")
RATING_COLS = ["Shark Score", "Value", "Quality", "Momentum", "Earnings", "Risk"]
CFG = {k: st.column_config.ProgressColumn(ratings.NAMES[k], min_value=0, max_value=100, format="%.0f", help=ratings.HELP[k])
       for k in RATING_COLS}


def rated() -> pd.DataFrame:
    rat = sector_ratings(tuple(syms), use_fund)
    return rat.join(scores[["Name", "Sector", "Price"]], how="left") if not rat.empty else rat


with tabs[0]:
    if tabs[0].open is not False:
        st.markdown(f"<div class='sf-note'>{catalysts.CORE_LONG_INTRO}</div>", unsafe_allow_html=True)
        rat = rated() if use_fund else pd.DataFrame()
        if not use_fund:
            st.info("Turn on **Include company data** above to build the Shark list.")
        elif rat.empty or rat["Shark Score"].notna().sum() < min(25, max(5, len(syms) // 2)):
            st.info("Not enough company data came back to rate this list. Pick a bigger universe or re-run in a few minutes.")
        else:
            core, funnel = catalysts.core_long_screen(scores, info_df, top=25, rank_by=rat["Shark Score"])
            with st.expander("The six rules, and how many stocks pass each one", expanded=core.empty):
                fdf = pd.DataFrame(funnel)
                st.dataframe(fdf, hide_index=True, width="stretch", column_config={
                    "Rule": st.column_config.TextColumn(width="medium"),
                    "Still in": st.column_config.ProgressColumn(min_value=0, max_value=int(fdf["Still in"].max() or 1), format="%d"),
                    "Why": st.column_config.TextColumn(width="large")})
            if core.empty:
                st.info("No stock passes every rule in this universe right now. The table above shows which rule removed "
                        "the most; in a falling market the trend rules can screen out almost everything, which is the point.")
            else:
                show = core[[]].join(rat, how="left")
                show = show.sort_values("Shark Score", ascending=False)
                st.dataframe(show[["Name", "Sector", "Price", *RATING_COLS[:4], "mom_12_1", "volatility"]], width="stretch",
                             column_config={**CFG, "Price": st.column_config.NumberColumn(format="$%.2f"),
                                            "mom_12_1": st.column_config.NumberColumn("12M return", format="percent"),
                                            "volatility": st.column_config.NumberColumn("Volatility", format="percent")})
                st.caption("Hold 15-25 of these across different sectors and re-check every month or two rather than "
                           "concentrating. Check each one on Research & Valuation before buying.")

with tabs[1]:
    if tabs[1].open is not False:
        rat = rated()
        if rat.empty:
            st.info("Not enough data to rate this list right now.")
        else:
            rat = rat.dropna(subset=["Shark Score"]).sort_values("Shark Score", ascending=False)
            if not use_fund:
                st.caption("Without company data the Shark Score is Momentum alone. Turn on **Include company data** for "
                           "Value and Quality.")
            cols = [c for c in RATING_COLS if rat[c].notna().any()]
            l, r = st.columns(2)
            l.subheader(f"Highest {top_n}", help="The highest Shark Scores, before the safety rules.")
            l.dataframe(rat.head(top_n)[["Name", "Shark Score"]], width="stretch", column_config=CFG)
            r.subheader(f"Lowest {top_n}", help="The lowest Shark Scores: expensive, weak or falling for their sector.")
            r.dataframe(rat.tail(top_n).iloc[::-1][["Name", "Shark Score"]], width="stretch", column_config=CFG)
            st.subheader("Every stock", help="0-100 against the stock's own sector, where 50 is the sector's middle stock.")
            st.dataframe(rat[["Name", "Sector", "Price", *cols, "Pullback"]], width="stretch", height=460,
                         column_config={**CFG, "Price": st.column_config.NumberColumn(format="$%.2f"),
                                        "Pullback": st.column_config.ProgressColumn("Pullback", min_value=0, max_value=100,
                                                                                    format="%.0f", help=ratings.HELP["Pullback"])})
            st.download_button("Download ratings (CSV)", rat[["Name", "Sector", "Price", *cols]].to_csv().encode(),
                               "sharkfin_ratings.csv", "text/csv")

CHECK = pd.read_csv(Path(__file__).resolve().parents[1] / "sharkfin" / "research_data" / "ranking_check.csv")
PORTFOLIOS = pd.DataFrame([
    {"Portfolio (monthly, 0.1% costs)": "S&P 500 (SPY)", "2010-21 a year": 0.152, "2021-26 a year": 0.112, "Worst drop 2021-26": -0.224},
    {"Portfolio (monthly, 0.1% costs)": "Every member, equal weight", "2010-21 a year": 0.155, "2021-26 a year": 0.087, "Worst drop 2021-26": -0.182},
    {"Portfolio (monthly, 0.1% costs)": "Top 25 Shark Scores", "2010-21 a year": 0.134, "2021-26 a year": 0.099, "Worst drop 2021-26": -0.191},
    {"Portfolio (monthly, 0.1% costs)": "Shark list (rules, then top 25)", "2010-21 a year": 0.120, "2021-26 a year": 0.062, "Worst drop 2021-26": -0.149},
])

with tabs[2]:
    if tabs[2].open is not False:
        st.markdown(
            "<div class='sf-card'><div class='row'><b>No ranking picked next year's winners.</b> Every month since 2010 we "
            "ranked the stocks that were in the S&amp;P 500 at the time, using company figures from SEC filings as they "
            "were known then, and checked the next 12 months. Each multiple alone, value, quality, momentum, the Shark "
            "Score and a machine-learning blend of all of them came out near zero (a rank correlation of 0.05 would "
            "already be a strong signal), and none held in both 2010-21 and 2021-25.</div>"
            "<div class='row'><b>The safety rules do something useful:</b> they halve the odds of a big loss. Of the "
            "Shark list's picks, 6% lost a fifth or more over the next year in 2010-21 and 8% in 2021-25, against 10% "
            "and 14% of all members, while the average pick did about as well as the average stock.</div>"
            "<div class='row'><b>As a portfolio it trails SPY</b>, so use the list to choose individual long-term "
            "holdings, and the Strategy Playbook for an edge over the market.</div></div>", unsafe_allow_html=True)
        st.dataframe(CHECK, hide_index=True, width="stretch", column_config={
            "Ranking": st.column_config.TextColumn(width="large"),
            "2010-21": st.column_config.NumberColumn(format="%+.3f", help="Average monthly rank correlation between the "
                                                     "ranking and the next 12 months' returns (0 = no relation)."),
            "2021-25": st.column_config.NumberColumn(format="%+.3f")})
        st.dataframe(PORTFOLIOS, hide_index=True, width="stretch", column_config={
            c: st.column_config.NumberColumn(format="percent") for c in PORTFOLIOS.columns[1:]})

ui.disclaimer()
