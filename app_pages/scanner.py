"""Top Performers: multi-factor rankings, core longs, the Shark Score list and an honest check of whether the
ranking works."""


import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from sharkfin import catalysts, data, factors, leader_dip, ratings, risk, ui
from sharkfin.explain import tip

ui.header("Top Performers",
          "Scores every stock in an index on momentum, trend, short-term reversal, earnings surprises, value, quality "
          "and growth, each compared within its own sector, and ranks them. Weights come from a 2000-2026 test.")

c1, c2, c3 = st.columns([2, 2, 2], vertical_alignment="bottom")
uni_name = c1.selectbox("Universe", ["S&P 500", "Nasdaq-100", "Dow 30", "S&P 500 + Nasdaq-100", "My watchlist + portfolio"],
                        key="tp_uni", persist_state="session")
use_fund = c2.toggle("Include fundamentals and earnings", value=True, key="tp_fund", persist_state="session",
                     help="Adds the Earnings, Value, Quality, Growth and Analysts themes, and is needed for Core longs. "
                          "Company data is kept for 12 hours and earnings history until each company reports again, so "
                          "only the first scan is slow.")
top_n = c3.slider("Show top / bottom", 5, 25, 10, key="tp_top", persist_state="session")

with st.expander("What counts, and how much"):
    st.caption("Each theme is scored in standard deviations versus the stock's own sector, then combined with these weights. "
               "The defaults come from the 2000-2026 test on the last tab; Low Risk and Analysts start at zero because "
               "they pointed the wrong way there. Hover a slider for what the test found.")
    tw = {}
    cols = st.columns(4)
    for i, (theme, w) in enumerate(factors.DEFAULT_THEME_WEIGHTS.items()):
        if not use_fund and (theme in factors.FUNDAMENTAL_FACTORS or theme in factors.EARNINGS_FACTORS):
            continue
        tw[theme] = cols[i % 4].slider(theme, 0.0, 0.5, w, 0.05, key=f"tw_{theme}", persist_state="session", help=factors.THEME_HELP[theme])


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


@data.ttl_cache(6 * 3600, disk=True)
def factor_backtest(symbols: tuple, weights: tuple, with_earnings: bool, point_in_time: bool):
    if point_in_time:  # everyone who was in the S&P 500 over the decade, traded only while a member
        symbols = tuple(dict.fromkeys(symbols + tuple(data.sp500_ever(pd.Timestamp.now() - pd.DateOffset(years=10)))))
    long = data.point_in_time_prices(symbols, period="10y") if point_in_time else data.download_prices(symbols, period="10y")
    members = data.sp500_members(long.index, long.columns) if point_in_time else None
    earn = data.earnings_histories(tuple(long.columns)) if with_earnings else None
    return factors.walk_forward(long, theme_weights=dict(weights), earnings=earn or None, members=members)


def market_close() -> pd.Series:
    m = data.market_history("2y")
    return m["Close"] if not m.empty else pd.Series(dtype=float)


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

# The scan runs for the settings that were current when Scan was pressed. Weight changes only re-score, so they
# apply at once; a new universe or the fundamentals toggle needs another press, because it means new downloads.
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
    what = f"{req_name} {'with' if req_fund else 'without'} fundamentals"
    if not scan_data.cached(req_syms, req_fund):
        note.info(f"You changed the settings while {what} was scanning, so that scan stopped. Press **Scan** to scan "
                "with the new settings. Downloads that already finished are kept.")
        st.stop()
    note.info(f"Showing the last scan ({what}). Press **Scan** to update it to the new settings.")
if load_scan(req_syms, req_fund, note) is None:
    st.error("Couldn't download prices for this universe right now. Try again in a minute.")
    st.stop()
use_fund = req_fund
for theme, w in factors.DEFAULT_THEME_WEIGHTS.items():
    if theme in factors.FUNDAMENTAL_FACTORS or theme in factors.EARNINGS_FACTORS:
        if use_fund:
            tw.setdefault(theme, st.session_state.get(f"tw_{theme}", w))
        else:
            tw.pop(theme, None)
scores, px, info_df = scan(req_syms, use_fund, tuple(sorted(tw.items())))
syms = list(req_syms)

themes = [t for t in factors.DEFAULT_THEME_WEIGHTS if t in scores.columns]
top_n = min(top_n, len(scores) // 2)
n_fund = int(info_df["sector"].notna().sum()) if use_fund and "sector" in info_df else 0
if use_fund and n_fund < 0.8 * len(scores):
    st.warning(f"Yahoo only returned company data for {n_fund} of {len(scores)} stocks (it rate-limits bursts of requests), "
               "so fundamental themes are missing for the rest. Re-run the scan in a few minutes to fill them in.")

# Only the open tab runs, so the slow replay costs nothing until opened.
tabs = st.tabs(["Rankings", "Core longs", "Shark Score list", "Does the ranking work?"],
               key="tp_view", on_change="rerun")


def card(row, sym, kind):
    pos, neg = factors.explain(row, weights=tw)
    drivers = "".join(ui.pill(p, "pos") for p in pos) + "".join(ui.pill(n, "neg") for n in neg)
    if bool(row.get("Falling knife", False)):
        drivers += ui.pill("Falling knife: no dip credit", "neg")
    if row.get("cyclical", 0) > 0:
        drivers += ui.pill("Cyclical: valued on 5-year earnings", "neu")
    sub = " · ".join(ui.h(x) for x in (row.get("Name"), row.get("Sector")) if isinstance(x, str) and x)
    st.markdown(
        f"<div class='sf-card {kind}'><span class='t'>{sym}</span> <span class='sf-muted'>{sub}</span>"
        f"<div class='row'>Score <b>{row['Composite']:+.2f}</b> · beats {row['Percentile']:.0f}% of the list · "
        f"{ui.h(ui.fmt_money(row['Price']))} · 1M {ui.fmt_pct(row.get('ret_1m'), 1, True)} · "
        f"3M {ui.fmt_pct(row.get('ret_3m'), 0, True)} · off high {ui.fmt_pct(row.get('high_52w', np.nan) - 1, 0, True)} · "
        f"12M {ui.fmt_pct(row.get('mom_12_1'), 0, True)}</div><div class='row'>{drivers}</div></div>",
        unsafe_allow_html=True)


def ratings_tab():
    st.markdown(
        "<div class='sf-note'><b>SharkFin Ratings</b> score each stock from 0 to 100 against the other stocks in its own "
        "sector (50 = the sector's middle stock): <b>Value</b> (earnings and dividend yield), <b>Momentum</b> (the past "
        "year's climb and how steady it was), <b>Earnings</b> (beating estimates), <b>Pullback</b> (last month's drop) "
        "and <b>Risk</b> (volatility and worst drop). The <b>Shark Score</b> averages Value, Momentum and Earnings, the "
        f"three that held up in both halves of the 2002-2026 test. {ratings.LIST_RESULT}</div>", unsafe_allow_html=True)
    if not use_fund:
        st.info("Turn on **Include fundamentals and earnings** above: Value and Earnings need each company's data.")
        return
    rat = sector_ratings(tuple(syms), use_fund)
    if rat.empty or rat["Shark Score"].notna().sum() < 25:
        st.info("Not enough company data came back to rate this list. Pick a bigger universe or re-run in a few minutes.")
        return
    reg = leader_dip.regime(market_close()) if len(market_close()) else {}
    if reg.get("ten_month_on") is False:
        st.warning("The S&P 500 closed last month below its 10-month average, so this list's rule is to hold cash "
                   "until a month ends back above it.")
    elif reg.get("ten_month_on"):
        st.caption(f"The S&P 500 closed {reg['month_end']:%B} above its 10-month average, so the list is on.")
    cols = ["Shark Score", "Value", "Momentum", "Earnings", "Pullback", "Risk"]
    top = ratings.score_list(rat)
    show = top.join(scores[["Name", "Sector", "Price"]], how="left")
    cfg = {k: st.column_config.ProgressColumn(ratings.NAMES[k], min_value=0, max_value=100, format="%.0f",
                                              help=ratings.HELP[k]) for k in cols}
    st.dataframe(show[["Name", "Sector", "Price", *cols, "List rank"]], width="stretch",
                 column_config={**cfg, "Price": st.column_config.NumberColumn(format="$%.2f"),
                                "List rank": st.column_config.NumberColumn("Rank in list", format="%d",
                                                                           help="Sell a holding once it drops below 60th.")})
    with st.expander("Every stock's ratings"):
        allr = rat.join(scores[["Name", "Sector"]], how="left").sort_values("Shark Score", ascending=False)
        st.dataframe(allr[["Name", "Sector", *cols]], width="stretch", height=420, column_config=cfg)
    st.caption("Ratings use today's prices, Yahoo's latest company data and each company's earnings history. Research "
               "& Valuation shows the same ratings for any single stock.")


with tabs[0]:
    if tabs[0].open is not False:
        l, r = st.columns(2)
        with l:
            st.subheader(f"Top {top_n}", help="The strongest overall profile right now.")
            for sym_, row in scores.head(top_n).iterrows():
                card(row, sym_, "buy")
        with r:
            st.subheader(f"Bottom {top_n}", help="The weakest overall profile: the stocks the factors say to avoid.")
            for sym_, row in scores.tail(top_n).iloc[::-1].iterrows():
                card(row, sym_, "sell")
        st.subheader("Full ranking", help="Theme columns are standard deviations above (+) or below (−) the stock's sector "
                                          "average. Hover a column name for what it measures.")
        show = ["Name", "Sector", "Price", "Composite", "Percentile", *themes, "ret_1m", "ret_3m", "mom_12_1",
                "Falling knife", "volatility"]
        show = [c for c in show if c in scores.columns]
        st.dataframe(scores[show], width="stretch", height=460, column_config={
            "Price": st.column_config.NumberColumn(format="$%.2f"),
            "Composite": st.column_config.NumberColumn("Score", format="%+.2f", help="Weighted blend of the theme scores."),
            "Percentile": st.column_config.ProgressColumn("Rank", min_value=0, max_value=100, format="%.0f",
                                                          help="Share of the list this stock beats."),
            "ret_1m": st.column_config.NumberColumn("1M", format="percent"),
            "ret_3m": st.column_config.NumberColumn("3M", format="percent"),
            "Falling knife": st.column_config.CheckboxColumn(
                "Falling knife", help="Down 20%+ in a month and under its 50-day average. Such a drop usually has "
                                      "news behind it and tends to keep going, so it gets no credit from Reversal."),
            "mom_12_1": st.column_config.NumberColumn("12M (ex last month)", format="percent"),
            "volatility": st.column_config.NumberColumn("Volatility", format="percent"),
            **{t: st.column_config.NumberColumn(format="%+.2f", help=factors.THEME_HELP[t]) for t in themes},
        })
        st.download_button("Download ranking (CSV)", scores[show].to_csv().encode(), "sharkfin_scan.csv", "text/csv")

with tabs[1]:
    if tabs[1].open is not False:
        st.markdown(f"<div class='sf-note'>{catalysts.CORE_LONG_INTRO}</div>", unsafe_allow_html=True)
        if not use_fund:
            st.info("Turn on **Include fundamentals and analyst data** above to build the core-long list.")
        else:
            core, funnel = catalysts.core_long_screen(scores, info_df)
            with st.expander("The rules, and how many stocks pass each one", expanded=core.empty):
                fdf = pd.DataFrame(funnel)
                st.dataframe(fdf, hide_index=True, width="stretch", column_config={
                    "Rule": st.column_config.TextColumn(width="medium"),
                    "Still in": st.column_config.ProgressColumn(min_value=0, max_value=int(fdf["Still in"].max() or 1), format="%d"),
                    "Why": st.column_config.TextColumn(width="large")})
            if core.empty:
                st.info("No stock passes every rule in this universe right now. The table above shows which rule removed "
                        "the most; in a falling market the trend rules can screen out almost everything, which is the point.")
            else:
                cols = [c for c in ("Name", "Sector", "Price", "Core score", "mom_12_1", "fip", "Value", "volatility",
                                    "roe", "fcf_yield", "earnings_yield") if c in core]
                st.dataframe(core[cols], width="stretch", column_config={
                    "Price": st.column_config.NumberColumn(format="$%.2f"),
                    "Core score": st.column_config.NumberColumn(format="%+.2f", help=catalysts.CORE_SCORE_HELP),
                    "Value": st.column_config.NumberColumn("Value vs sector", format="%+.2f", help=factors.THEME_HELP["Value"]),
                    "fip": st.column_config.ProgressColumn("Steady climb", min_value=-0.2, max_value=0.2, format="%+.2f",
                                                           help="Share of up days minus share of down days over the past year (skipping the last month)."),
                    "roe": st.column_config.NumberColumn("ROE", format="percent"),
                    "fcf_yield": st.column_config.NumberColumn("FCF yield", format="percent"),
                    "earnings_yield": st.column_config.NumberColumn("Earnings yield", format="percent"),
                    "mom_12_1": st.column_config.NumberColumn("12M return", format="percent"),
                    "volatility": st.column_config.NumberColumn("Volatility", format="percent"),
                })
                st.caption("For a passive core, hold 15-30 of these across different sectors and re-check quarterly rather "
                           "than concentrating. Check each one on Research & Valuation → Trade setup (long-term checklist).")

with tabs[2]:
    if tabs[2].open is not False:
        ratings_tab()

RESEARCH_TAKEAWAYS = [
    "<b>No ranking built from public data reliably picks S&amp;P 500 winners.</b> Over 2000-2026 we tested 50 signals "
    "one by one, in blends and with a machine-learning model trained only on past data. The best blend pointed the "
    "right way in 60% of months, and its top 20% beat the average stock by under 1% a year. Professional quant funds "
    "work with edges about this size; anyone promising 70% accuracy on big stocks is overfitting.",
    "<b>Analyst price targets and ratings did not help.</b> Across 2012-2026 (about 200,000 rating and target changes) a "
    "big gap to the target came slightly more often before big losers than big winners, and upgrades, downgrades, "
    "initiations and target raises left the next 3-12 months about where the average stock went.",
    "<b>Insider buying did not help in big companies.</b> Of 11,700 open-market purchases by officers and directors of "
    "S&amp;P 500 members (2004-2026), even CEO buys and clusters of three or more insiders did no better than average "
    "over the next 6-12 months. The famous insider effect lives in small companies.",
    "<b>What came before big winners:</b> volatility, more than anything. The Could run tab shows that profile and "
    "its honest odds.",
    "<b>What the defaults changed:</b> Low Risk and Analysts start at zero (they pointed the wrong way), an Earnings "
    "theme was added (steady in both halves), Momentum now rewards a steady climb instead of closeness to the 52-week "
    "high, and Reversal looks at the last month as well as the last week.",
]

with tabs[3]:
    if tabs[3].open is not False:
        st.markdown("<div class='sf-note'>A ranking is only useful if the stocks at the top go on to do better. This tab "
                    "has two checks: a <b>24-year test</b> on the stocks that were actually in the S&amp;P 500 at each "
                    "date, and a <b>replay of the last ~4 years</b> on this list with your weights.</div>",
                    unsafe_allow_html=True)
        st.subheader("What 24 years of testing found",
                     help="Point-in-time S&P 500 members, 2000-2026: every month, buy the top 20% by score, hold a month, "
                          "compare with the equal-weight average of the members. Earnings history starts in 2002 and analyst "
                          "history in 2012; fundamental themes were tested with earnings yield, dividend yield and earnings "
                          "stability, the parts with history.")
        st.markdown("<div class='sf-card'>" + "".join(f"<div class='row'>{t}</div>" for t in RESEARCH_TAKEAWAYS) + "</div>",
                    unsafe_allow_html=True)
        st.dataframe(factors.RESEARCH, hide_index=True, width="stretch", column_config={
            "Ranking": st.column_config.TextColumn(width="large"),
            "Top 20% vs average": st.column_config.NumberColumn(format="percent",
                                                                help="Yearly return of the top 20% minus the average member."),
            "Right direction": st.column_config.NumberColumn(format="percent",
                                                             help="Share of months where higher scores went on to do better.")})

        st.subheader("Replay: walk-forward over the last 10 years")
        with_earn = bool(use_fund and tw.get("Earnings", 0) > 0)
        replayed = [t for t in factors.REPLAYABLE if tw.get(t, 0) > 0 and (with_earn or t in factors.PRICE_FACTORS)]
        st.caption("Every month, buy the top 20% of this list using only what was known then, hold a month, pay trading "
                   f"costs, repeat. It can rebuild {', '.join(replayed) if replayed else 'no theme'} from history; Value, "
                   "Quality, Growth and Analysts are left out because free data doesn't keep their past values.")
        with st.spinner("Replaying the ranking month by month…"):
            try:
                bt = factor_backtest(tuple(px.columns), tuple(sorted(tw.items())), with_earn, uni_name == "S&P 500")
            except ValueError as e:
                st.warning(str(e))
                bt = None
        if bt:
            s_stats = risk.summary(bt["strategy"], bt["benchmark"])
            b_stats = risk.summary(bt["benchmark"])
            edge = s_stats["CAGR"] - b_stats["CAGR"]
            verdict = ("The top of the ranking beat the average stock" if edge > 0.01 else
                       "The top of the ranking did about the same as the average stock" if edge > -0.01 else
                       "The top of the ranking lagged the average stock")
            st.markdown(f"<div class='sf-card'>{ui.pill('Ahead' if edge > 0.01 else 'Even' if edge > -0.01 else 'Behind', 'pos' if edge > 0.01 else 'neu' if edge > -0.01 else 'neg')}"
                        f"<span class='sf-note'>{verdict}: <b>{s_stats['CAGR']:.1%}</b> a year vs <b>{b_stats['CAGR']:.1%}</b> "
                        f"for an equal-weight basket of the same stocks. The top 20% beat the basket in "
                        f"<b>{bt['beat_rate']:.0%}</b> of months. A few years is short: the 24-year test above is the "
                        "better guide to what to expect.</span></div>", unsafe_allow_html=True)
            eq = pd.DataFrame({"Top 20% each month": (1 + bt["strategy"]).cumprod() * 10_000,
                               "Average stock in the list": (1 + bt["benchmark"]).cumprod() * 10_000})
            fig = go.Figure([go.Scatter(x=eq.index, y=eq[c], name=c, line=dict(width=2 if i == 0 else 1.5,
                                                                              color=ui.GREEN if i == 0 else ui.MUTED))
                             for i, c in enumerate(eq)])
            fig.update_layout(title="What $10,000 became", yaxis=dict(tickprefix="$", tickformat=",.0f"), hovermode="x unified")
            ui.plotly(fig, 400)
            ui.metrics([
                {"label": "Return per year", "value": ui.fmt_pct(s_stats["CAGR"]), "delta": f"{edge:+.1%} vs average",
                 "delta_color": "normal"},
                {"label": "Worst drop", "value": ui.fmt_pct(s_stats["Max Drawdown"]),
                 "delta": f"average {ui.fmt_pct(b_stats['Max Drawdown'])}", "delta_color": "off", "delta_arrow": "off"},
                {"label": "Sharpe ratio", "value": ui.fmt_num(s_stats["Sharpe"]),
                 "delta": f"average {ui.fmt_num(b_stats['Sharpe'])}", "delta_color": "off", "delta_arrow": "off",
                 "help": tip("Sharpe")},
                {"label": "Months ahead", "value": ui.fmt_pct(bt["beat_rate"], 0),
                 "help": "Share of months the top 20% returned more than the equal-weight basket."},
                {"label": "Right direction", "value": ui.fmt_pct(bt["hit_rate"], 0),
                 "help": "Share of months where higher-ranked stocks did better than lower-ranked ones across the whole list "
                         f"(positive rank correlation; the average was {bt['ic_mean']:.3f}). Real signals in big stocks "
                         "land around 52-60%."},
                {"label": "Portfolio turnover", "value": ui.fmt_pct(bt["avg_turnover"], 0),
                 "help": "Share of the portfolio replaced each month. Higher turnover means more trading costs (10 bps charged)."},
            ], key="btm")
            ui.walk_forward_table(bt, "btm_wf",
                                  "S&P 500: only that month's members are ranked and bought; Yahoo lacks prices for "
                                  "some that left, so a little survivorship bias remains. Other lists use today's "
                                  "members, which flatters both lines. Past results don't guarantee future ones.")

ui.disclaimer()
