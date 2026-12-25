"""Strategy Playbook: SharkFin's two researched strategies (Dive Zone and Tech Breakout Rider), how each works,
today's signals and how to use them together."""

from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from sharkfin import breakout_rider, data, leader_dip, live, options, playbook as pb, ui
from sharkfin.explain import tip

ui.header("Strategy Playbook",
          "Two researched strategies for growth investors: Dive Zone buys sharp dips in market leaders, Tech Breakout "
          "Rider rides tech trends for months. Graded on Oct 2021 - Dec 18 2026, years the settings never saw.")

START = 10_000
LD, BR = pb.LD, pb.BR
BOTH = "Using both"
VIEWS = [LD, BR, BOTH]
SPY, QQQ, EW = "S&P 500 (SPY)", "Nasdaq-100 (QQQ)", pb.EW
LAB = Path(pb.__file__).with_name("research_data") / "growth_lab"
TAGS = {LD: "Swing · about 5 days", BR: "Trend · about 3 months"}
BLURB = {
    LD: "Buys a sharp two-day selloff in one of the S&P 500's strongest stocks and sells into the bounce. Idle cash "
        "rides SPY.",
    BR: "Buys tech leaders breaking out to a new one-month high and rides the trend until it bends.",
}


@st.cache_data(ttl=24 * 3600, show_spinner=False)
def research(version: tuple) -> pd.DataFrame:
    # Keyed on the data file's size and time, so a new research file never meets an old cached copy (a cache
    # from before the Nov 2026 rename had other columns and crashed the page).
    return pb.load()


@st.cache_data(ttl=24 * 3600, show_spinner=False)
def lab_table(name: str) -> pd.DataFrame:
    return pd.read_csv(LAB / f"{name}.csv")


d = research((pb.DATA.stat().st_mtime_ns, pb.DATA.stat().st_size, tuple(pb.COLUMNS.values())))
series = {k: pb.sleeve(d, k) for k in (LD, BR, SPY, QQQ, EW)}


def pct(x, digits=1, sign=False):
    return ui.fmt_pct(x, digits, sign) if x is not None and np.isfinite(x) else "—"


# ---- Overview ---------------------------------------------------------------
def overview():
    cards = []
    for k in (LD, BR):
        f = pb.FACTS[k]
        cards.append(
            f"<div class='sf-strat' style='--c:{ui.color(pb.COLORS[k])}'><div class='nm'>{ui.h(k)}</div>"
            f"<div class='tg'>{ui.h(TAGS[k])}</div><div class='big'>{f['return']:.1%}<span> a year</span></div>"
            f"<div class='sub'>Sharpe {f['sharpe']:.2f} · worst drop {abs(f['worst']):.0%} · 2022 {f['y2022']:+.0%}</div>"
            f"<div class='bl'>{ui.h(BLURB[k])}</div></div>")
    st.markdown(f"<div class='sf-strats'>{''.join(cards)}</div>", unsafe_allow_html=True)
    st.caption("Oct 13 2021 to Dec 18 2026, after 0.1% costs on every buy and sell, on the stocks that were in the S&P 500 "
               "on each date. Settings were picked on older data, so this window is out of sample.")


def switch_strip():
    sw = live.switches()
    if not sw:
        return
    ld_, br_ = sw.get("leader_dip"), sw.get("breakout")
    bits = []
    if ld_:
        why = (f"SPY {ld_['gap']:+.1%} vs its 200-day" if ld_.get("gap") is not None and np.isfinite(ld_["gap"]) else "")
        if ld_.get("panic"):
            why += f", VIX {ld_['vix']:.0f} (panic: buying allowed)"
        bits.append(ui.pill(f"Dive Zone switch {'on' if ld_['on'] else 'off'}", "pos" if ld_["on"] else "neg") +
                    f"<span class='sf-muted'>{ui.h(why)} · idle cash in {ld_.get('idle') or 'T-bills'}</span>")
    if br_:
        bits.append(ui.pill(f"Tech switch {'on' if br_['on'] else 'off'}", "pos" if br_["on"] else "neg") +
                    f"<span class='sf-muted'>QQQ 21-day EMA {br_['gap']:+.1%} vs its 50-day</span>")
    st.markdown(f"<div class='sf-card'>{'<br>'.join(bits)}</div>", unsafe_allow_html=True)


overview()
view = st.segmented_control("Strategy", VIEWS, default=LD, key="pb_view", persist_state="session", label_visibility="collapsed") or LD
if view in (LD, BR):
    switch_strip()


# ---- Shared pieces ----------------------------------------------------------
def kpis(name: str, key: str):
    f = pb.FACTS[name]
    spy = pb.FACTS[SPY]
    ui.metrics([
        {"label": "Return per year", "value": pct(f["return"]), "delta": f"{(f['return'] - spy['return']) * 100:+.1f} pts vs SPY",
         "help": "Compound yearly return over the last 5 years, after trading costs."},
        {"label": "Sharpe ratio", "value": f"{f['sharpe']:.2f}", "delta": f"SPY {spy['sharpe']:.2f}", "delta_color": "off",
         "delta_arrow": "off", "help": tip("Sharpe") + " Measured after T-bill interest."},
        {"label": "Worst drop", "value": pct(f["worst"], 0), "delta": f"SPY {spy['worst']:.0%}", "delta_color": "off",
         "delta_arrow": "off", "help": "The biggest fall from a high to a later low: the pain you'd have had to sit through."},
        {"label": "Win rate", "value": pct(f["win"], 0), "delta": f"{f['trades_yr']:.0f} trades a year", "delta_color": "off",
         "delta_arrow": "off", "help": tip("Win rate")},
        {"label": "Edge per trade", "value": pct(f["edge"], 1, True),
         "delta": f"wins {f['avg_win']:+.1%} · losses {f['avg_loss']:+.1%}", "delta_color": "off", "delta_arrow": "off",
         "help": "What the average trade made after costs."},
        {"label": "Worst month-long slide", "value": pct(f["nov2026"], 1, True), "delta": f"SPY {spy['nov2026']:+.1%}",
         "delta_color": "off", "delta_arrow": "off",
         "help": "Oct 13 to Nov 6 2026, when chip and software stocks fell hard: the kind of stretch to expect."},
    ], key=key, cols=6)


def steps_card(title: str, steps: list[str]):
    lis = "".join(f"<li>{s}</li>" for s in steps)
    st.markdown(f"<div class='sf-card'><div class='t'>{title}</div><ol class='sf-steps'>{lis}</ol></div>",
                unsafe_allow_html=True)


def text_card(title: str, body: str, cls: str = ""):
    st.markdown(f"<div class='sf-card {cls}'><div class='t'>{title}</div><div class='row'>{body}</div></div>",
                unsafe_allow_html=True)


def research_charts(names: list[str], key: str, since: str = pb.GRADE[0]):
    g = pb.growth({k: series[k] for k in names}, since)
    fig = go.Figure()
    for k in names:
        bench = k in (SPY, QQQ, EW)
        fig.add_scatter(x=g.index, y=g[k], name=k, line=dict(color=pb.COLORS.get(k, ui.MUTED), width=1.4 if bench else 2.2,
                                                                dash="dot" if bench else None))
    fig.update_layout(title=f"What ${START:,} became (research backtest, from {pd.Timestamp(since):%b %Y})",
                      yaxis_tickprefix="$", hovermode="x unified")
    yr = pb.yearly({k: series[k] for k in names}).loc[2016:]
    fig2 = go.Figure([go.Bar(x=yr.index.astype(str), y=yr[k] * 100, name=k, marker_color=pb.COLORS.get(k, ui.MUTED))
                      for k in names])
    fig2.update_layout(title="Year by year (2026 to Dec 18)", yaxis_ticksuffix="%", barmode="group", hovermode="x unified")
    a, b = st.columns([3, 2])
    with a:
        ui.plotly(fig, 360, key=f"{key}_g")
    with b:
        ui.plotly(fig2, 360, key=f"{key}_y")


def trades_table(tr: pd.DataFrame, key: str):
    st.dataframe(tr.iloc[::-1], hide_index=True, width="stretch", height=320, key=key, column_config={
        "Signal date": st.column_config.DateColumn(format="MMM D, YYYY"),
        "Bought": st.column_config.DateColumn(format="MMM D, YYYY"),
        "Sold": st.column_config.DateColumn(format="MMM D, YYYY"),
        "Buy price": st.column_config.NumberColumn(format="$%.2f"),
        "Sell price": st.column_config.NumberColumn(format="$%.2f"),
        "Return": st.column_config.NumberColumn(format="percent")})


def backtest_summary(stt: dict, bench: dict, bench_name: str, key: str):
    ui.metrics([
        {"label": "Return per year", "value": pct(stt["Return per year"]),
         "delta": f"{(stt['Return per year'] - bench['Return per year']) * 100:+.1f} pts vs {bench_name}"},
        {"label": "Sharpe ratio", "value": ui.fmt_num(stt["Sharpe"]), "delta": f"{bench_name} {ui.fmt_num(bench['Sharpe'])}",
         "delta_color": "off", "delta_arrow": "off"},
        {"label": "Worst drop", "value": pct(stt["Worst drop"], 0), "delta": f"{bench_name} {pct(bench['Worst drop'], 0)}",
         "delta_color": "off", "delta_arrow": "off"},
        {"label": "Win rate", "value": pct(stt.get("Win rate"), 0),
         "delta": f"{stt.get('Trades per year', 0):.0f} trades a year", "delta_color": "off", "delta_arrow": "off"},
        {"label": "Avg trade", "value": pct(stt.get("Avg trade"), 2, True),
         "delta": f"held {stt.get('Avg days held', np.nan):.0f} days" if np.isfinite(stt.get("Avg days held", np.nan)) else None,
         "delta_color": "off", "delta_arrow": "off"},
        {"label": "Risk : reward", "value": f"1 : {stt['Payoff']:.1f}" if np.isfinite(stt.get("Payoff", np.nan)) else None},
    ], key=key)


SURVIVOR_NOTE = ("Stocks are only ranked and traded on days they were in the S&P 500 (point-in-time membership). "
                 "Stocks Yahoo no longer serves come from SharkFin's saved price history (Alpaca's from 2016 on), so "
                 "most takeovers and failures stay in; some that left before 2016 have no prices anywhere free, so a "
                 "little survivorship bias remains in the 20-year test.")
YEARS = {"10y": 10, "20y": 20}
TECH_SURVIVOR_NOTE = ("Stocks are only traded on days they were in the S&P 500. This live test uses today's tech list, "
                      "so tech names that have since left the index are missing and the result runs high; the research "
                      "numbers above include the ones free data still has prices for.")


# ---- Dive Zone ----------------------------------------------------------------
@data.ttl_cache(12 * 3600, disk=True)
def ld_backtest(years: str, cash: str, slots: int, cost_bps: float) -> dict:
    return live.dive_zone_walk_forward(YEARS[years], cash, slots, cost_bps)


def dive_zone_view():
    f = pb.FACTS[LD]
    kpis(LD, "pb_ld")
    a, b = st.columns([1, 1])
    with a:
        steps_card("How it works", [
            "<b>Leaders only.</b> Stocks above their 200-day average whose 6-month gain beats 70% of the S&amp;P 500.",
            "<b>The dive.</b> The 2-day RSI closes under 10 (two sharp down days), with at least one sign it's a real "
            "flush: 2.5+ ATRs under the 10-day high, 10%+ under the 52-week high, the sector ETF down 2%+ in 3 days, "
            "or VIX above 20.",
            "<b>No fresh earnings miss.</b> Skip a stock that missed (or only matched) earnings estimates in the last "
            "30 trading days: that kind of dip is a re-rating, not a flush.",
            "<b>Buy cheaper.</b> A limit order 3% under the signal close, next day only.",
            "<b>Sell into the bounce.</b> At the signal close + 1.5 ATR, or at the next open once the 2-day RSI tops "
            "70, the stock closes under its 200-day, or 10 days pass. No stop loss.",
            "<b>Size and switch.</b> 7 equal slots, strongest first. New trades only while SPY is above its 200-day "
            "(or VIX is above 25). Idle cash sits in SPY while SPY is above its 200-day, T-bills otherwise.",
        ])
    with b:
        text_card("Why it works",
                  "Funds rebalancing, stop-loss cascades and scary headlines knock good stocks down for a day or two. "
                  f"Leaders get bought back fast: the average trade lasts {f['hold']} and makes {f['edge']:+.1%}, and "
                  f"{f['win']:.0%} win. It made {f['return']:.1%} a year against SPY's {pb.FACTS[SPY]['return']:.1%}, "
                  f"with a Sharpe of {f['sharpe']:.2f}. Older data agrees: {f['older']}.", "buy")
        text_card("The risks",
                  f"Buying dips fails when a whole sector breaks: from Oct 13 to Nov 6 2026 it lost "
                  f"{abs(f['nov2026']):.0%} (SPY {pb.FACTS[SPY]['nov2026']:+.1%}) buying chip and software leaders "
                  f"that kept falling. No stop loss, so one trade can lose 20%. With fills 0.25% worse: {f['stress']}. "
                  "<b>Plan on 15-25% a year</b>, with drops of 20%+.", "sell")
    research_charts([LD, SPY, QQQ, EW], "ld")

    st.subheader("Today's signals", help="Every S&P 500 stock checked against the rules at the last close.")
    if ui.result_button("Scan the S&P 500 now", "pb_ld_scan", live.leader_dip_today, type="primary"):
        with st.spinner("Downloading the S&P 500 and checking every stock…"):
            now = live.leader_dip_today()
        if now.empty:
            st.warning("Couldn't download the S&P 500 right now. Try again shortly.")
        else:
            ld_signals(now)
    else:
        st.caption("Downloads two years of prices for every S&P 500 stock, so the first scan takes a minute.")

    with st.expander("Walk-forward test on the S&P 500 of each date"):
        q = st.columns(3)
        years = q[0].segmented_control("History", list(YEARS), default="10y", key="pb_ld_years", persist_state="session") or "10y"
        cash_lbl = q[1].selectbox("Idle cash", list(leader_dip.CASH_CHOICES), key="pb_ld_cash", persist_state="session", help=leader_dip.CASH_HELP)
        slots = q[2].slider("Slots", 3, 15, leader_dip.SLOTS, key="pb_ld_slots", persist_state="session", help=tip("ld_slots"))
        ld_args = (years, leader_dip.CASH_CHOICES[cash_lbl], int(slots), leader_dip.COST_BPS)
        if ui.result_button("Run the walk-forward test", "pb_ld_run", ld_backtest, *ld_args):
            try:
                with st.spinner("Downloading every stock that was in the S&P 500, then picking settings year by year…"):
                    res = ld_backtest(*ld_args)
            except ValueError as e:
                st.warning(str(e))
                return
            backtest_summary(res["stats"], res["spy_stats"], "SPY", "pb_ldbt")
            eq = res["equity"] * START
            fig = go.Figure([go.Scatter(x=eq.index, y=eq, name=LD, line=dict(color=ui.GREEN, width=2)),
                             go.Scatter(x=eq.index, y=res["spy_equity"] * START, name="SPY", line=dict(color=ui.MUTED, width=1.4))])
            fig.update_layout(title=f"What ${START:,} became", yaxis_type="log", yaxis_tickprefix="$", hovermode="x unified")
            ui.plotly(fig, 340, key="pb_ld_eq")
            if len(res["trades"]):
                why = res["trades"]["Why it sold"].value_counts(normalize=True)
                st.caption("How trades ended: " + ", ".join(f"{v:.0%} {k}" for k, v in why.items()) + ".")
            trades_table(res["trades"], "pb_ld_tr")
            ui.walk_forward_table(res, "pb_ld_wf", SURVIVOR_NOTE)


def ld_signals(now: pd.DataFrame):
    sig = now[now["Signal"]].sort_values("6-month gain", ascending=False)
    sw = live.switches().get("leader_dip", {})
    if sw.get("on") is False:
        st.warning("The market switch is **off** (SPY below its 200-day and VIX calm), so no new trades. Signals are for "
                   "reference only.")
    if sig.empty:
        st.info("No S&P 500 stock passed every rule at the last close. Dive Zone fires on a few stocks a week, less often "
                "in calm, rising markets.")
    else:
        names = data.sp500_table().set_index("Symbol")
        show = sig.join(names[["Name"]] if "Name" in names else pd.DataFrame(index=sig.index), how="left")
        st.dataframe(show[[c for c in ("Name", "Price", "Limit", "Target", "RSI2", "Quality points", "6-month gain",
                                       "Strength") if c in show]],
                     width="stretch", key="pb_ld_sig", column_config={
                         "Price": st.column_config.NumberColumn("Close", format="$%.2f"),
                         "Limit": st.column_config.NumberColumn("Limit buy (next session)", format="$%.2f", help=tip("ld_limit")),
                         "Target": st.column_config.NumberColumn("Profit target", format="$%.2f",
                                                                 help="Signal close + 1.5 ATR: a sell limit once you own it."),
                         "RSI2": st.column_config.NumberColumn("2-day RSI", format="%.1f", help=tip("ld_rsi2")),
                         "6-month gain": st.column_config.NumberColumn(format="percent"),
                         "Strength": st.column_config.ProgressColumn("Strength rank", min_value=0, max_value=1, format="percent")})
        st.caption(f"{len(sig)} signal{'s' if len(sig) != 1 else ''} at the last close, strongest first. With more "
                   f"signals than free slots ({leader_dip.SLOTS}), take them from the top.")
    if "Recent miss" in now and now["Recent miss"].any():
        st.caption(f"Skipped for missing earnings estimates in the last {leader_dip.MISS_DAYS} trading days: "
                   f"{', '.join(now.index[now['Recent miss'].astype(bool)][:12])}.")


# ---- Tech Breakout Rider ----------------------------------------------------
@data.ttl_cache(12 * 3600, disk=True)
def br_backtest(years: str, slots: int, cost_bps: float) -> dict:
    n = YEARS[years]
    period = data.yahoo_period(n)
    ohlcv = data.last_years(data.download_ohlcv(tuple(breakout_rider.tech_universe(data.sp500_table())), period=period), n)
    if "Close" not in ohlcv or ohlcv["Close"].shape[1] < 10:
        raise ValueError("Couldn't download prices for the tech stocks right now.")
    m = live.market_inputs(period)
    if not len(m["qqq"]):
        raise ValueError("Couldn't download QQQ, which the tech switch needs.")
    members = data.sp500_members(ohlcv["Close"].index, ohlcv["Close"].columns)
    members[[c for c in breakout_rider.TECH_EXTRA if c in members]] = True  # AMZN and TSLA are always in its universe
    return breakout_rider.walk_forward(ohlcv, m["qqq"], data.tbill_yields(period), slots, cost_bps,
                                       market_close=m["spy"] if len(m["spy"]) else None, members=members)


def breakout_view():
    f = pb.FACTS[BR]
    kpis(BR, "pb_br")
    a, b = st.columns([1, 1])
    with a:
        steps_card("How it works", [
            "<b>Tech leaders.</b> S&amp;P 500 tech and communication stocks plus AMZN and TSLA, in the top 30% of that "
            "group by 6-month gain.",
            "<b>The breakout.</b> A close above the highest high of the previous 20 days, on an up day, with ADX(14) "
            "above 20 (a real trend).",
            "<b>Tech switch.</b> New trades only while QQQ's 21-day EMA is above its 50-day EMA.",
            "<b>Buy on a small pullback.</b> A limit order half an ATR under the signal close, next day only.",
            "<b>Ride it.</b> Hold until the stock's 21-day EMA closes under its 50-day, then sell at the next open (or "
            "after 90 trading days). Up to 10 positions; cash earns T-bill interest.",
        ])
    with b:
        text_card("Why it works",
                  "Trend following. Tech leaders breaking out tend to keep running for months, because the earnings "
                  "revisions and fund flows behind them don't stop overnight. It is wrong half the time, but losers "
                  f"are cut at about {f['avg_loss']:.0%} while winners average {f['avg_win']:+.0%}: a "
                  f"{f['payoff']:.1f}-to-1 payoff, which is where the return comes from.", "buy")
        text_card("The risks",
                  f"It leans on a few big winners a year. It lost {abs(f['y2022']):.0%} in 2022, its worst drop was "
                  f"{abs(f['worst']):.0%}, and on older data it was ordinary: 14.6% a year in 2006-21 (QQQ 15.8%), "
                  f"{f['older']}. "
                  "<b>Keep it the smaller part of the money</b>, and let winners run: cutting them early removes the "
                  "edge.", "sell")
    research_charts([BR, QQQ, SPY], "br")

    st.subheader("Today's signals", help="Every tech stock checked against the rules at the last close.")
    if ui.result_button("Scan tech stocks now", "pb_br_scan", live.breakout_today, type="primary"):
        with st.spinner("Downloading tech stocks and checking for breakouts…"):
            now = live.breakout_today()
        if now.empty:
            st.warning("Couldn't download the tech stocks right now. Try again shortly.")
        else:
            br_signals(now)
    else:
        st.caption("Downloads two years of prices for about 100 tech stocks.")

    with st.expander("Walk-forward test on tech stocks"):
        q = st.columns(3)
        years = q[0].segmented_control("History", list(YEARS), default="10y", key="pb_br_years", persist_state="session") or "10y"
        slots = q[1].slider("Slots", 3, 20, breakout_rider.SLOTS, key="pb_br_slots", persist_state="session")
        cost = q[2].number_input("Cost per side (bps)", 0.0, 50.0, breakout_rider.COST_BPS, 1.0, key="pb_br_cost", persist_state="session")
        br_args = (years, int(slots), float(cost))
        if ui.result_button("Run the walk-forward test", "pb_br_run", br_backtest, *br_args):
            try:
                with st.spinner("Picking settings year by year and trading each next year…"):
                    res = br_backtest(*br_args)
            except ValueError as e:
                st.warning(str(e))
                return
            backtest_summary(res["stats"], res["qqq_stats"], "QQQ", "pb_brbt")
            eq = res["equity"] * START
            fig = go.Figure([go.Scatter(x=eq.index, y=eq, name=BR, line=dict(color=ui.BLUE, width=2)),
                             go.Scatter(x=eq.index, y=res["qqq_equity"] * START, name="QQQ", line=dict(color=ui.MUTED, width=1.4))])
            fig.update_layout(title=f"What ${START:,} became", yaxis_type="log", yaxis_tickprefix="$", hovermode="x unified")
            ui.plotly(fig, 340, key="pb_br_eq")
            tr = res["trades"]
            done = tr[tr["Why it sold"] != "Open"] if len(tr) else tr
            if len(done):
                top = done.groupby("Symbol")["Return"].sum().sort_values(ascending=False)
                st.caption(f"Biggest contributors: {', '.join(f'{s} ({v:+.0%})' for s, v in top.head(5).items())}. "
                           "A trend system's results always hinge on a handful of names.")
            trades_table(tr, "pb_br_tr")
            ui.walk_forward_table(res, "pb_br_wf", TECH_SURVIVOR_NOTE)


def br_signals(now: pd.DataFrame):
    gate = now.attrs.get("gate_on")
    if gate is False:
        st.warning("The tech switch is **off** (QQQ's 21-day EMA is under its 50-day), so no new trades.")
    sig = now[now["Signal"]].sort_values("1-month gain", ascending=False)
    names = data.sp500_table().set_index("Symbol")
    nm = names[["Name"]] if "Name" in names else pd.DataFrame(index=now.index)
    cfg = {"Price": st.column_config.NumberColumn("Close", format="$%.2f"),
           "Limit": st.column_config.NumberColumn("Limit buy (next session)", format="$%.2f",
                                                  help="Signal close minus half an ATR, good for the next session only."),
           "20-day high": st.column_config.NumberColumn("Prior 20-day high", format="$%.2f"),
           "ADX": st.column_config.NumberColumn(format="%.0f"),
           "1-month gain": st.column_config.NumberColumn(format="percent"),
           "6-month gain": st.column_config.NumberColumn(format="percent"),
           "vs 20-day high": st.column_config.NumberColumn(format="percent"),
           "Strength": st.column_config.ProgressColumn("Strength vs tech", min_value=0, max_value=1, format="percent")}
    if sig.empty:
        st.info("No tech stock broke out under every rule at the last close. Expect about one new signal a week on average, "
                "in bursts when tech is running.")
    else:
        show = sig.join(nm, how="left")
        st.dataframe(show[[c for c in ("Name", "Price", "Limit", "20-day high", "ADX", "1-month gain", "6-month gain",
                                       "Strength") if c in show]], width="stretch", key="pb_br_sig", column_config=cfg)
        st.caption(f"{len(sig)} signal{'s' if len(sig) != 1 else ''}, biggest 1-month gainers first (the order the system "
                   "fills its 10 slots).")
        calls_view(list(sig.index[:6]))
    near = now[~now["Signal"] & (now["Strength"] >= breakout_rider.STRENGTH_MIN) & (now["vs 20-day high"] > -0.03)
               & now["Trend intact"]].sort_values("vs 20-day high", ascending=False)
    if len(near):
        with st.expander(f"Near a breakout ({len(near)}): tech leaders within 3% of their 20-day high"):
            show = near.join(nm, how="left")
            st.dataframe(show[[c for c in ("Name", "Price", "20-day high", "vs 20-day high", "ADX", "Strength") if c in show]],
                         width="stretch", key="pb_br_near", column_config=cfg)
    broken = now[~now["Trend intact"] & (now["Strength"] >= breakout_rider.STRENGTH_MIN)]
    if len(broken):
        st.caption(f"Trend exits (21-day EMA under the 50-day) among tech leaders: {', '.join(broken.index[:15])}. "
                   "If you hold one of these from a Breakout Rider signal, it sells at the next open.")


def calls_view(syms: list[str]):
    """Optional: the same signals as ~8-month at-the-money calls, priced from today's option chains."""
    with st.expander("Trade these with calls instead (optional)"):
        st.markdown(
            "<div class='sf-note'>We replayed 73 real Breakout Rider trades from Feb 2024 on with ~8-month at-the-money "
            "calls at real prices. Calls averaged <b>+55% a trade</b> against +12% for the same trades in shares, but the "
            "median call trade <b>lost 15%</b> and only 42% won: a few big winners carry the average. Used with about a "
            "quarter of the money you'd put in shares, calls roughly matched shares with the loss capped at the premium. "
            "This changes nothing in the strategy itself.</div>", unsafe_allow_html=True)
        if not st.toggle("Load today's option prices", key="pb_br_calls_on"):
            return
        ui.fetch_all([(data.long_call, (s,)) for s in syms])
        rows = []
        for s in syms:
            c = data.long_call(s)
            if not c:
                continue
            v = options.call_view(c["price"], c["strike"], c["T"], c["call"])
            rows.append({"Symbol": s, "Expiry": c["expiry"], "Strike": c["strike"], "Call": c["call"],
                         "Per contract": v["cost"], "Implied vol": v["iv"], "Breakeven move": v["breakeven_move"],
                         "Stock +20% in 3 months": v["up20"], "Flat 3 months": v["flat"], "Stock -10% in 3 months": v["down10"],
                         "Bid/ask spread": c["spread"]})
        if not rows:
            st.caption("No usable long-dated option chains for today's signals.")
            return
        st.dataframe(pd.DataFrame(rows).set_index("Symbol"), width="stretch", key="pb_br_calls", column_config={
            "Strike": st.column_config.NumberColumn(format="$%.2f"),
            "Call": st.column_config.NumberColumn("Call (mid)", format="$%.2f", help="Bid/ask midpoint, per share."),
            "Per contract": st.column_config.NumberColumn(format="$%.0f", help="100 shares per contract: the most you can lose."),
            "Implied vol": st.column_config.NumberColumn(format="percent"),
            "Breakeven move": st.column_config.NumberColumn(format="percent", help="How far the stock must rise by expiry "
                                                                                   "for the call to break even."),
            "Stock +20% in 3 months": st.column_config.NumberColumn(format="percent", help="Call's gain or loss, Black-Scholes "
                                                                                           "at today's implied vol."),
            "Flat 3 months": st.column_config.NumberColumn(format="percent", help="Time decay alone."),
            "Stock -10% in 3 months": st.column_config.NumberColumn(format="percent"),
            "Bid/ask spread": st.column_config.NumberColumn(format="percent", help="Wide spreads (over ~5%) eat into returns."),
        })
        st.caption("Breakout Rider sells on the 21-day EMA crossing under the 50-day, usually within a few months, so the "
                   "call is sold then too. Prices from Yahoo, delayed.")


# Dec 2026 test, same rules and costs; buys and sells only count on the review day. Trades per year in brackets.
PASSIVE = pd.DataFrame([
    {"Strategy": "Dive Zone, daily (now, 71 trades a year)", "2006-21 a year": 0.172, "2021-26 a year": 0.282, "Worst drop 2021-26": -0.21},
    {"Strategy": "Dive Zone, weekly (22)", "2006-21 a year": 0.101, "2021-26 a year": 0.098, "Worst drop 2021-26": -0.20},
    {"Strategy": "Dive Zone, monthly (6)", "2006-21 a year": 0.096, "2021-26 a year": 0.086, "Worst drop 2021-26": -0.19},
    {"Strategy": "Breakout Rider, daily (now, 29)", "2006-21 a year": 0.148, "2021-26 a year": 0.279, "Worst drop 2021-26": -0.31},
    {"Strategy": "Breakout Rider, weekly (18)", "2006-21 a year": 0.102, "2021-26 a year": 0.194, "Worst drop 2021-26": -0.34},
    {"Strategy": "Breakout Rider, monthly (5)", "2006-21 a year": 0.028, "2021-26 a year": 0.086, "Worst drop 2021-26": -0.19},
    {"Strategy": "S&P 500 (SPY), for comparison", "2006-21 a year": np.nan, "2021-26 a year": 0.120, "Worst drop 2021-26": -0.245},
])


# ---- Using both -------------------------------------------------------------
def both_view():
    f = pb.FACTS["Both (70 / 30)"]
    a, b = st.columns([3, 2])
    with a:
        text_card("70% Dive Zone, 30% Tech Breakout Rider",
                  f"Since Oct 2021 this mix made <b>{f['return']:.1%} a year</b> with a Sharpe of "
                  f"{f['sharpe']:.2f} and a worst drop of {abs(f['worst']):.0%} ({f['y2022']:+.1%} in 2022): smoother "
                  f"than either alone, because the two only move together about half the time (correlation 0.52). "
                  "Every split from 0 to 100% Dive Zone was tested, counting the last 3 years double: 70-80% Dive "
                  "Zone came out best (within a few tenths of a point of each other), so 70 / 30 keeps the larger "
                  "tech tilt. The last 3 years alone favored 40%, but by under one point a year.", "")
    with b:
        steps_card("Running it", [
            "<b>After the close:</b> scan both strategies on this page and note each signal's limit price.",
            "<b>Before the open:</b> place the limit buys (day orders) for your free slots, strongest first; add Dive "
            "Zone's profit-target sell once a buy fills.",
            "<b>Exits:</b> sell at the open anything whose exit fired at the close.",
            "<b>Monthly:</b> move money between the two to get back to 70 / 30.",
        ])
    names = ["Both (70 / 30)", LD, BR, SPY, QQQ, EW]
    ser = {"Both (70 / 30)": pb.mix(d, pb.WEIGHTS), LD: series[LD], BR: series[BR], SPY: series[SPY], QQQ: series[QQQ],
           EW: series[EW]}
    g = pb.growth(ser, pb.GRADE[0])
    fig = go.Figure()
    for k in names:
        bench = k in (SPY, QQQ, EW)
        fig.add_scatter(x=g.index, y=g[k], name=k, line=dict(color=pb.COLORS.get(k, ui.MUTED),
                                                             width=3 if k == names[0] else 1.3 if bench else 1.6,
                                                             dash="dot" if bench else None))
    fig.update_layout(title=f"What ${START:,} became since Oct 2021", yaxis_tickprefix="$", yaxis_type="log",
                      hovermode="x unified")
    ui.plotly(fig, 380, key="pb_both_g")

    with st.expander("Yearly health check", icon=":material/monitor_heart:"):
        hc = pb.health(d)
        st.dataframe(hc, hide_index=True, width="stretch", column_config={
            c: st.column_config.NumberColumn(format="percent") for c in ("Last 12 months", "SPY, last 12 months",
                                                                          "Percentile vs 2006-21")})
        st.caption("The settings stay frozen. Once a year each strategy's last 12 months is compared with its own "
                   "12-month returns before 2021: a year worse than 9 in 10 of those means re-test the rules on fresh "
                   "data, never re-tune them to fit the bad year.")
    with st.expander("Less active: checking once a week instead of every day", icon=":material/event_repeat:"):
        st.dataframe(PASSIVE, hide_index=True, width="stretch", column_config={
            c: st.column_config.NumberColumn(format="percent") for c in ("2006-21 a year", "2021-26 a year",
                                                                          "Worst drop 2021-26")})
        st.caption("Same rules with fixed settings (so the daily rows differ slightly from the headline numbers, which "
                   "re-tune each year), but buys and sells only count at the Friday close (or the last close of the month); "
                   "profit targets and time limits still work as resting orders. Dive Zone buys short dips that "
                   "recover within days, so a weekly check misses most of them and it falls to SPY-like returns. "
                   "Breakout Rider holds for weeks and keeps most of its edge weekly. The low-effort plan: Breakout "
                   "Rider checked every Friday, or both run daily through limit orders placed once each evening.")

    c1, c2 = st.columns([3, 2])
    with c1:
        st.subheader("Try your own split", help="Re-runs the research's daily returns, rebalanced monthly.")
        w = st.slider("Share in Dive Zone", 0, 100, 70, 5, key="pb_w_ld", persist_state="session", format="%d%%")
        mine = pb.mix(d, {LD: w / 100, BR: 1 - w / 100})
        sm = pb.stats(mine.loc[pb.GRADE[0]:pb.GRADE[1]], d["tbill"])
        pick = pb.stats(mine.loc[pb.PICK[0]:pb.PICK[1]], d["tbill"])
        ui.metrics([
            {"label": "Return per year", "value": pct(sm["Return per year"]), "delta": "last 5 years", "delta_color": "off",
             "delta_arrow": "off"},
            {"label": "Sharpe ratio", "value": f"{sm['Sharpe']:.2f}"},
            {"label": "Worst drop", "value": pct(sm["Worst drop"], 0)},
            {"label": "2022", "value": pct(sm["2022"], 1, True)},
            {"label": "Sharpe in 2006-21", "value": f"{pick['Sharpe']:.2f}", "delta": "before the test window",
             "delta_color": "off", "delta_arrow": "off"},
        ], key="pb_mine")
        st.caption("Tuning the split until the recent years look best is how backtests fool people; the last tile "
                   "shows the same split on the older data.")
    with c2:
        st.subheader("Your money")
        amount = st.number_input("Account size ($)", 1_000, 100_000_000, 50_000, 5_000, key="pb_amount", persist_state="session")
        sp_ = pb.split(float(amount), {LD: w / 100, BR: 1 - w / 100})
        rows = [{"Strategy": k, "Share": v["weight"], "Money": v["sleeve"],
                 "Each position": v["position"] if v["sleeve"] > 0 else np.nan,
                 "Positions": {LD: f"up to {leader_dip.SLOTS}", BR: f"up to {breakout_rider.SLOTS}"}[k]}
                for k, v in sp_.items()]
        st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch", key="pb_split", column_config={
            "Share": st.column_config.NumberColumn(format="percent"),
            "Money": st.column_config.NumberColumn(format="$%,.0f"),
            "Each position": st.column_config.NumberColumn(format="$%,.0f")})

    yr = pb.yearly(ser).loc[2016:]
    with st.expander("Year by year"):
        st.dataframe(yr, width="stretch", key="pb_years",
                     column_config={k: st.column_config.NumberColumn(format="percent") for k in yr.columns})
        st.caption("2026 runs to Dec 18. Years before Oct 2021 are the window the settings were picked on.")


if view == LD:
    dive_zone_view()
elif view == BR:
    breakout_view()
else:
    both_view()

st.caption("All research numbers are backtests after trading costs on the stocks that were in the S&P 500 on each date. "
           "Settings were picked on earlier data and graded on Oct 2021 - Dec 2026; the walk-forward tests on this page "
           "re-pick them every year. Past results don't guarantee future ones, and none of this is investment advice. "
           "SharkFin never places orders.")
ui.disclaimer()
