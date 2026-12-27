"""Market dashboard: the indices, which way the market is going today and why, sectors, watchlist, headlines."""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from sharkfin import data, gex, jumps, live, market_today as mt, mystrategy, sentiment, threat, ui

status, ny = data.market_status()
ui.header("Market Dashboard", meta=ui.pill(f"NYSE {status}", "pos" if status == "Open" else "neu") +
          f"{ny:%A, %b %d · %I:%M %p} ET")

with st.spinner("Loading markets…"):
    ui.fetch_all([(data.download_prices, (live.OVERVIEW,), {"period": "1y"}), (data.news, (live.HEADLINES,))] +
                 ([(data.download_prices, (tuple(st.session_state.watchlist),), {"period": "3mo"})]
                  if st.session_state.watchlist else []))
    px = data.download_prices(live.OVERVIEW, period="1y")

if px.empty:
    st.error("Market data is unavailable right now (Yahoo Finance did not respond). Try again shortly.")
    st.stop()


def tile(name, sym):
    s = px[sym].dropna() if sym in px else pd.Series(dtype=float)
    if len(s) < 2:
        return None
    chg = s.iloc[-1] / s.iloc[-2] - 1
    ytd_base = s[s.index.year == s.index[-1].year]
    ytd = s.iloc[-1] / ytd_base.iloc[0] - 1 if len(ytd_base) else np.nan
    val = f"{s.iloc[-1]:.2f}%" if sym == "^TNX" else f"{s.iloc[-1]:,.0f}" if s.iloc[-1] > 10_000 else f"{s.iloc[-1]:,.2f}"
    return {"label": name, "value": val, "delta": f"{chg:+.2%}", "delta_color": "inverse" if sym == "^VIX" else "normal",
            "help": f"Year to date: {ui.fmt_pct(ytd, 1, True)}. The line shows the last 3 months.",
            "chart_data": s.iloc[-63:].values, "chart_type": "area"}


ui.metrics([t for n, sym in data.MARKET_TICKERS.items() if (t := tile(n, sym))], key="tiles")

arts = sentiment.rank_articles(data.news(live.HEADLINES)[:60], "stock market")

# ---- Today ---------------------------------------------------------------------------------------------
# This card needs 500 stocks' prices and 30 companies' targets, so its place is held here and it is filled in at the
# end of the page: everything else shows without waiting for it.
st.subheader("Today", help="Which way the market is moving, how broad the move is, what analysts expect, and anything "
                           "unusual driving it. A move counts as big when it is at least twice that asset's normal "
                           "daily move over the past year.")
today_card = st.empty()
if not st.session_state.get("_home_seen"):  # later runs have the data already; don't flash a placeholder
    today_card.markdown("<div class='sf-today'><div class='tx'>Reading every stock in the S&amp;P 500…</div>"
                        "<div style='height:150px'></div></div>", unsafe_allow_html=True)


def stat(k, v, s=""):
    return f"<div><div class='k'>{ui.h(k)}</div><div class='v'>{v}</div><div class='s'>{ui.h(s)}</div></div>"


def today_view():
    spx = px.get("^GSPC", pd.Series(dtype=float)).dropna()
    sp_px = live.sp500_close()
    br = mt.breadth(sp_px.iloc[-80:] if not sp_px.empty else sp_px)
    today = mt.direction(spx, px.get("^IXIC"), px.get("^VIX"), br)
    street = mt.street_view(data.infos(live.MEGA_CAPS))
    sect = mt.sector_leaders(px, data.SECTOR_ETFS)
    drivers = mt.macro_drivers(px)
    themes = mt.headline_drivers(arts[:40])

    color = {"pos": ui.GREEN, "neg": ui.RED}.get(today["tone"], ui.BLUE)
    trend = spx.iloc[-1] / spx.rolling(200).mean().iloc[-1] - 1 if len(spx) > 200 else np.nan
    off_high = spx.iloc[-1] / spx.iloc[-252:].max() - 1 if len(spx) else np.nan
    fut = {sym: (s.iloc[-1] / s.iloc[-2] - 1 if len(s := px.get(sym, pd.Series(dtype=float)).dropna()) > 1 else np.nan)
           for sym in live.FUTURES.values()}
    vx = px.get("^VIX", pd.Series(dtype=float)).dropna()
    vix_now = float(vx.iloc[-1]) if len(vx) else np.nan
    vix_chg = float(vx.iloc[-1] - vx.iloc[-2]) if len(vx) > 1 else np.nan
    stats_html = "".join([
        stat("S&P 500 today", ui.fmt_pct(today["move"], 2, True),
             f"{abs(today['z']):.1f}x a normal day" if np.isfinite(today.get("z", np.nan)) else ""),
        stat("Stocks rising", ui.fmt_pct(br["up_today"], 0) if np.isfinite(br["up_today"]) else "—",
             f"{ui.fmt_pct(br['above50'], 0)} above their 50-day" if np.isfinite(br["above50"]) else "of the S&P 500"),
        stat("Trend", f"{ui.fmt_pct(trend, 1, True)} vs 200-day" if np.isfinite(trend) else "—",
             f"{ui.fmt_pct(off_high, 1)} from its 1-year high" if np.isfinite(off_high) else ""),
        stat("Analysts' upside", ui.fmt_pct(street["upside"], 1, True) if street else "—",
             (f"to targets on the {street['n']} biggest stocks · {street['buy_share']:.0%} rated buy"
              if street and np.isfinite(street.get("buy_share", np.nan)) else "average 12-month target vs price")),
        stat("S&P futures" + (" (pre-market)" if status != "Open" else ""),
             ui.fmt_pct(fut.get("ES=F", np.nan), 2, True) if np.isfinite(fut.get("ES=F", np.nan)) else "—",
             f"Nasdaq futures {ui.fmt_pct(fut['NQ=F'], 2, True)}" if np.isfinite(fut.get("NQ=F", np.nan)) else
             "since the last settlement"),
        stat("VIX (fear gauge)", f"{vix_now:.1f}" if np.isfinite(vix_now) else "—",
             (f"{vix_chg:+.1f} today · " if np.isfinite(vix_chg) else "") +
             ("high fear" if vix_now >= 25 else "calm" if vix_now < 15 else "normal" if np.isfinite(vix_now) else "")),
    ])

    rows = []
    for d in drivers:
        rows.append(f"<div class='sf-driver'>{ui.pill(d['driver'] + ' ' + d['move'], 'info')}<span>{ui.h(d['text'])}</span></div>")
    if sect and abs(sect["spread"]) > 0.025:
        (bn, bv), (wn, wv) = sect["best"], sect["worst"]
        rows.append(f"<div class='sf-driver'>{ui.pill('Sectors', 'neu')}<span>{ui.h(bn)} leads ({bv:+.1%}) and {ui.h(wn)} "
                    f"lags ({wv:+.1%}): money is rotating, not just rising or falling together.</span></div>")
    for t in themes:
        rows.append(f"<div class='sf-driver'>{ui.pill(t['driver'], 'neu')}<span>In {t['hits']} of the latest headlines, "
                    f"e.g. <q>{ui.h(t['example'])}</q></span></div>")
    if not rows:
        rows.append("<div class='sf-driver'><span class='sf-muted'>No single big driver today: oil, rates, the dollar and "
                    "the headlines are all moving within their normal range.</span></div>")

    st.markdown(f"<div class='sf-today' style='--c:{ui.color(color)}'><div class='hd'><span class='lb'>{ui.h(today['label'])}</span>"
                f"{ui.pill(status, 'pos' if status == 'Open' else 'neu')}</div><div class='tx'>{ui.h(today['text'])}</div>"
                f"<div class='st'>{stats_html}</div>"
                f"<div class='sf-drivers'><div class='sf-muted'>What's driving it</div>{''.join(rows)}</div></div>",
                unsafe_allow_html=True)
    if street:
        with st.expander("Analyst targets on the biggest stocks"):
            up = pd.Series({**street["top"], **street["bottom"]}).sort_values(ascending=False)
            st.caption(f"Cap-weighted upside to the average 12-month analyst target across {street['n']} of the largest "
                       f"US companies: {street['upside']:+.1%} (median stock {street['median_upside']:+.1%}). Analysts "
                       "are usually too optimistic by a few points, so read it as a direction, not a forecast. Most and "
                       "least upside:")
            ui.kv([(k, f"{v:+.1%}") for k, v in up.items()])


# ---- Market mood ---------------------------------------------------------------------------------------
@st.cache_data(ttl=3600, show_spinner=False)
def _mood(last: str):
    m = data.download_prices(("^GSPC", "^VIX1D", "^VIX9D", "^VIX"), period="3y")
    if m.empty or "^GSPC" not in m:
        return None
    lastv = lambda s: float(m[s].dropna().iloc[-1]) / 100 if s in m and m[s].notna().any() else np.nan  # noqa: E731
    return jumps.market_mood(m["^GSPC"], {"day": lastv("^VIX1D"), "week": lastv("^VIX9D"), "month": lastv("^VIX")})


@st.cache_data(ttl=3600, show_spinner=False)
def _gex(last: str):
    g = data.gex_history()
    if g.empty:
        return None
    v = data.download_prices(("^VIX",), period="max")
    return gex.outlook(g, v["^VIX"] if "^VIX" in v else None)


def gex_line(o) -> str:
    """One line for the GEX reading beside the VIX, or a note that it's missing."""
    if not o:
        return ("<div class='sf-driver'>" + ui.pill("GEX n/a", "neu") + "<span class='sf-muted'>SqueezeMetrics' GEX file "
                "could not be reached, so the dealer-gamma reading is left out for now.</span></div>")
    vix_band = {"low": "calm", "mid": "middling", "high": "high"}.get(o["vix_band"], "")
    txt = (f"Dealer gamma (GEX) ${o['gex'] / 1e9:,.1f}B on {o['date']:%b %d}, higher than {o['pct']:.0%} of the past year. ")
    txt += {"Amplified": "Low GEX: dealers' hedging tends to add to moves, so swings run bigger than the VIX alone says. ",
            "Cushioned": "High GEX: dealers' hedging tends to damp moves, so days run quieter than the VIX alone says. ",
            "Normal": "GEX is in its normal range, so it changes little. "}[o["regime"]]
    if np.isfinite(o["expected_move"]):
        txt += (f"After days like this the S&P's next move averaged {o['ratio']:.2f}x the VIX's priced move: "
                f"±{o['expected_move']:.2%} today (VIX {o['vix']:.1f} prices ±{o['implied_day']:.2%}). ")
    if np.isfinite(o.get("drop_odds_both", np.nan)) and o["n_both"] >= 30 and vix_band:
        txt += f"With the VIX {vix_band} and GEX here, a 2%+ drop came next {o['drop_odds_both']:.1%} of the time ({o['n_both']:,} days)."
    elif np.isfinite(o.get("drop_odds", np.nan)):
        txt += f"A 2%+ drop came next {o['drop_odds']:.1%} of the time."
    if o["stale"]:
        txt += f" Note: the latest GEX reading is {o['age_days']} days old."
    return f"<div class='sf-driver'>{ui.pill('GEX ' + o['regime'], o['tone'])}<span>{ui.h(txt)}</span></div>"


mood = _mood(f"{ny:%Y-%m-%d %H}")
gx = _gex(f"{ny:%Y-%m-%d %H}")
if mood or gx:
    st.subheader("Market mood", help="How much movement options are pricing for the S&P 500 today, this week and this "
                                     "month (Cboe's VIX1D, VIX9D and VIX), against the 'fair' volatility Merton's jump "
                                     "model gets from the last two years of prices. Calm = options charge less than usual "
                                     "against history (bottom quarter of past days); Nervous = top quarter; Fearful = top "
                                     "tenth. It describes the "
                                     "mood only: tested from 1992 to 2026 as a buy/sell signal and as a filter on Dive "
                                     "Zone and Breakout Rider, it added nothing beyond the VIX itself. The GEX line "
                                     "adds SqueezeMetrics' dealer-gamma estimate: it says how big the next day's move "
                                     "tends to be next to what the VIX prices, not which way it goes.")
    cells = []
    for h, name in (("day", "Today"), ("week", "This week"), ("month", "This month")) if mood else ():
        x = mood[h]
        lab, tn = x["label"]
        cells.append(f"<div><span class='k' style='display:block'>{name}</span><span class='v' style='display:block'>"
                     f"{ui.pill(lab, tn)}</span><span class='s' style='display:block'>Options price a typical move of ±{x['move']:.1%}. "
                     f"{x['ratio']:.2f}x what history justifies. History's odds of a {abs(x['drop']):.0%}+ "
                     f"drop: {x['odds_history']:.1%}.</span></div>" if np.isfinite(x["move"]) else
                     f"<div><span class='k' style='display:block'>{name}</span><span class='v' style='display:block'>—</span>"
                     f"<span class='s' style='display:block'>No options reading.</span></div>")
    hist = (f"<div class='tx' style='font-size:.8rem'>\"What history justifies\" is the S&amp;P's volatility over the last "
            f"two years, with jump days counted: {mood['fair_vol']:.1%} a year.</div>" if mood else "")
    st.markdown(f"<div class='sf-today' style='--c:{ui.BLUE}'>" + (f"<div class='st'>{''.join(cells)}</div>" if cells else "") +
                f"<div class='sf-drivers'>{gex_line(gx)}</div>{hist}</div>", unsafe_allow_html=True)
    if gx and gx["stats"].get("by_gex"):
        with st.expander("How GEX changes the size of the next day's move"):
            s_ = gx["stats"]
            st.caption(f"S&P 500, {s_['start']:%b %Y} to {s_['end']:%b %Y} ({s_['n']:,} days). Each day's GEX is ranked "
                       "against the year before it only, then compared with the next day's move. Tested out of sample: "
                       "the bands were set on 2012-2020 and held in 2021-2026 (bottom fifth 0.72x the VIX's priced move "
                       "and 7.1% odds of a 2% drop, top fifth 0.48x and 0.8%). It is a size signal, not a direction "
                       "signal: GEX as a buy/sell rule or as a filter on Dive Zone and Breakout Rider did not help.")
            st.dataframe(gex.band_table(s_), hide_index=True, width="stretch")

# ---- Sector rotation ---------------------------------------------------------
st.subheader("Sectors", help="SPDR sector ETFs. The heatmap shows returns; the map shows which sectors are leading and "
                             "which are gaining or losing momentum.")
rows = []
for name, sym in data.SECTOR_ETFS.items():
    s = px.get(sym, pd.Series(dtype=float)).dropna()
    if len(s) < 130:
        continue
    rows.append({"Sector": name, "1D": s.iloc[-1] / s.iloc[-2] - 1, "1W": s.iloc[-1] / s.iloc[-6] - 1,
                 "1M": s.iloc[-1] / s.iloc[-22] - 1, "3M": s.iloc[-1] / s.iloc[-64] - 1,
                 "6M": s.iloc[-1] / s.iloc[-127] - 1})
if rows:
    sec = pd.DataFrame(rows).set_index("Sector").sort_values("1M", ascending=False)
    left, right = st.columns([3, 2])
    with left:
        z = sec.values * 100
        fig = go.Figure(go.Heatmap(z=np.clip(z, -15, 15), x=sec.columns, y=sec.index, colorscale=ui.DIVERGING,
                                   zmid=0, text=[[f"{v:+.1f}%" for v in r] for r in z], texttemplate="%{text}",
                                   showscale=False, xgap=2, ygap=2, hovertemplate="%{y} · %{x}: %{text}<extra></extra>"))
        fig.update_layout(title="Returns by sector", yaxis=dict(autorange="reversed", showgrid=False),
                          xaxis=dict(side="top", showgrid=False))
        ui.plotly(fig, 430, key="home_heat")
    with right:
        # Relative rotation: 3M momentum vs 1M change in momentum
        # Relative to the average sector, so the quadrants read as leading / lagging.
        x = (sec["3M"] - sec["3M"].mean()) * 100
        y = ((sec["1M"] - sec["3M"] / 3) - (sec["1M"] - sec["3M"] / 3).mean()) * 100
        colors = np.where((x >= 0) & (y >= 0), ui.GREEN, np.where(x >= 0, ui.ORANGE, np.where(y >= 0, ui.BLUE, ui.RED)))
        fig = go.Figure(go.Scatter(x=x, y=y, mode="markers+text", text=sec.index, textposition="top center",
                                   textfont=dict(size=10), marker=dict(size=11, color=colors),
                                   hovertemplate="%{text}<br>3M vs avg %{x:+.1f}%<br>Acceleration %{y:+.1f}%<extra></extra>"))
        fig.add_hline(y=0, line=dict(color="#2a3442"))
        fig.add_vline(x=0, line=dict(color="#2a3442"))
        mx, my = max(abs(x).max(), 1) * 1.25, max(abs(y).max(), 1) * 1.3
        for qx, qy, lbl, colr in ((1, 1, "Leading", ui.GREEN), (1, -1, "Weakening", ui.ORANGE),
                                  (-1, -1, "Lagging", ui.RED), (-1, 1, "Improving", ui.BLUE)):
            fig.add_annotation(x=qx * mx * 0.97, y=qy * my * 0.95, text=lbl, showarrow=False, font=dict(color=colr, size=11),
                               xanchor="right" if qx > 0 else "left", yanchor="top" if qy > 0 else "bottom", opacity=0.8)
        fig.update_layout(title="Rotation map", xaxis=dict(title="3-month return vs average sector (%)", range=[-mx, mx]),
                          yaxis=dict(title="Momentum change (%)", range=[-my, my]), showlegend=False)
        ui.plotly(fig, 430, key="home_rotation")

# ---- Watchlist + headlines -----------------------------------------------------------------------------
left, right = st.columns(2)
with left:
    st.subheader("Watchlist")
    wl = st.session_state.watchlist
    if wl:
        wpx = data.download_prices(tuple(wl), period="3mo")
        rows = []
        for s in wl:
            if s in wpx and wpx[s].notna().sum() > 22:
                ser = wpx[s].dropna()
                rows.append({"Symbol": s, "Price": ser.iloc[-1], "1D": ser.iloc[-1] / ser.iloc[-2] - 1,
                             "1M": ser.iloc[-1] / ser.iloc[-22] - 1, "Trend": ser.iloc[-40:].tolist()})
        if rows:
            wdf = pd.DataFrame(rows)
            nxt = threat.next_earnings(data.infos(tuple(wl)))
            wdf["Next report"] = [nxt[s].strftime("%b %d") if s in nxt else "" for s in wdf["Symbol"]]
            sig = live.watch_signals(tuple(wl))
            wdf["Signal"] = [(sig or {}).get(s, "") for s in wdf["Symbol"]]
            st.dataframe(wdf, hide_index=True, width="stretch", column_config={
                "Price": st.column_config.NumberColumn(format="$%.2f"),
                "1D": st.column_config.NumberColumn(format="percent"),
                "1M": st.column_config.NumberColumn(format="percent"),
                "Trend": st.column_config.LineChartColumn("2 months", width="small"),
                "Signal": st.column_config.TextColumn(help="Today's Dive Zone and Tech Breakout Rider readings at the "
                                                           "last close: a buy signal, or an exit reading if you hold it."),
            })
            if sig is None:
                st.caption("Strategy signals appear here once today's scan of the S&P 500 finishes (about a minute).")
    else:
        st.info("Your watchlist is empty. Add stocks from Research or the Portfolio page.")
    mine = st.session_state.get("my_strategy") or mystrategy.saved(ui.load_list(mystrategy.LIST))
    held_wl = list(dict.fromkeys(list(wl) + [str(r.get("symbol", "")).upper() for r in st.session_state.portfolio
                                            if isinstance(r, dict) and r.get("symbol")]))
    if mine and held_wl:
        st.session_state.my_strategy = mine
        rd = mystrategy.readings(mine, tuple(held_wl[:25]))
        hits = rd[rd["Reading"] != ""]
        st.markdown("**My strategy today**")
        if hits.empty:
            st.caption(f"No buy or sell readings on your {len(rd)} watchlist and portfolio stocks at the last close.")
        else:
            st.markdown(" ".join(ui.pill(f"{r.Symbol}: {r.Reading.lower()}", "pos" if r.Reading == "Buy" else "neg")
                                 for r in hits.itertuples()), unsafe_allow_html=True)
            st.caption("From the rules you saved in Strategy Lab, at the last close.")
with right:
    st.subheader("Headlines")
    agg = sentiment.aggregate_sentiment(arts[:40])
    st.markdown(ui.pill(f"Tone: {agg['label']}", ui.tone(agg["score"], 0.1)) +
                f"<span class='sf-muted'>{agg['positive']} positive · {agg['negative']} negative · {agg['neutral']} neutral "
                f"in the latest {agg['n']} stories</span>", unsafe_allow_html=True)
    # Big news on what you own: only for holdings that moved hard today (at least 2.5x their normal day, or 5%), so a
    # quiet day costs no extra requests.
    held = sorted({str(r.get("symbol", "")).upper() for r in st.session_state.portfolio if isinstance(r, dict)} - {""})
    if held:
        hpx = data.download_prices(tuple(held), period="1y")
        movers = []
        for sym in held:
            ser = hpx[sym].dropna() if sym in hpx else pd.Series(dtype=float)
            if len(ser) > 60:
                r = ser.pct_change().dropna()
                z = r.iloc[-1] / r.iloc[-252:-1].std() if r.iloc[-252:-1].std() > 0 else 0
                if abs(z) >= 2.5 or abs(r.iloc[-1]) >= 0.05:
                    movers.append((sym, float(r.iloc[-1])))
        for sym, mv in sorted(movers, key=lambda x: -abs(x[1]))[:3]:
            top = sentiment.rank_articles(data.news(sym, symbol=sym)[:30], sym)[:2]
            st.markdown(ui.pill(f"{sym} {mv:+.1%} today", "pos" if mv > 0 else "neg") +
                        "<span class='sf-muted'>you hold this · a big move for it</span>", unsafe_allow_html=True)
            for art in top:
                ui.news_item(art, show_summary=False)
        # Big SEC filings (a deal, layoffs, an executive change, a restatement...) on holdings in the last 3 days
        filings = [f for sym in held[:15] for f in data.important_filings(sym, 3)]
        for f in filings[:4]:
            st.markdown(ui.pill(f"{f['title'].split(' ')[0]}: SEC filing", "neu") +
                        "<span class='sf-muted'>you hold this</span>", unsafe_allow_html=True)
            ui.news_item(f, show_summary=False)
    for a in arts[:8]:
        ui.news_item(a, show_summary=False)

# ---- Fill in the Today card ----------------------------------------------------------------------------
ui.fetch_all([(live.sp500_close, ()), (data.infos, (live.MEGA_CAPS,))])
with today_card.container():
    today_view()
st.session_state._home_seen = True

ui.disclaimer()
