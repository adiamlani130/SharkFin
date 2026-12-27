"""Strategy Playbook: SharkFin's two researched strategies (Dive Zone and Three Generals & Troops), how each works,
today's signals and holdings, and how to use them together."""

from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from sharkfin import data, leader_dip, live, playbook as pb, three_generals as tg, ui
from sharkfin.explain import tip

ui.header("Strategy Playbook",
          "Two researched strategies for growth investors: Dive Zone buys sharp dips in market leaders, Three Generals "
          "holds the biggest tech stocks while most of tech is rising. Results for Oct 2021 - Dec 18 2026.")

START = 10_000
LD, BR = pb.LD, pb.BR
BOTH = "Using both"
VIEWS = [LD, BR, BOTH]
SPY, QQQ, EW = "S&P 500 (SPY)", "Nasdaq-100 (QQQ)", pb.EW
LAB = Path(pb.__file__).with_name("research_data") / "growth_lab"
TAGS = {LD: "Swing · about 5 days · out of sample", BR: "Monthly · about 6 months · backtest"}
BLURB = {
    LD: "Buys a sharp two-day selloff in one of the S&P 500's strongest stocks and sells into the bounce. Idle cash "
        "rides SPY.",
    BR: "Owns the 3 most-traded tech stocks while at least half of all tech stocks are above their 200-day average. "
        "Checked once a month.",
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
               "on each date. Dive Zone's settings were picked on older data, so its window is out of sample. Three "
               "Generals came from a Dec 2026 search that saw these years, so its numbers are a backtest: expect less.")


def switch_strip():
    sw = live.switches()
    if not sw:
        return
    ld_, br_ = sw.get("leader_dip"), sw.get("generals")
    bits = []
    if ld_:
        why = (f"SPY {ld_['gap']:+.1%} vs its 200-day" if ld_.get("gap") is not None and np.isfinite(ld_["gap"]) else "")
        if ld_.get("panic"):
            why += f", VIX {ld_['vix']:.0f} (panic: buying allowed)"
        bits.append(ui.pill(f"Dive Zone switch {'on' if ld_['on'] else 'off'}", "pos" if ld_["on"] else "neg") +
                    f"<span class='sf-muted'>{ui.h(why)} · idle cash in {ld_.get('idle') or 'T-bills'}</span>")
    if br_:
        now_ = br_.get("breadth_now")
        bits.append(ui.pill(f"Troops switch {'on' if br_['on'] else 'off'}", "pos" if br_["on"] else "neg") +
                    f"<span class='sf-muted'>{br_['breadth']:.0%} of tech stocks above their 200-day at the "
                    f"{pd.Timestamp(br_['decided']):%b %d} check"
                    + (f", {now_:.0%} today" if now_ is not None and np.isfinite(now_) else "") +
                    f" (needs {tg.BREADTH_MIN:.0%})</span>")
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
        {"label": "Average trade", "value": pct(f["edge"], 1, True),
         "delta": f"{f['avg_win']:+.1%} / {f['avg_loss']:+.1%}", "delta_color": "off", "delta_arrow": "off",
         "help": "What the average trade made after costs. Underneath: the average winner / the average loser."},
        {"label": "2026 selloff", "value": pct(f["nov2026"], 1, True), "delta": f"SPY {spy['nov2026']:+.1%}",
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


# ---- Three Generals & Troops -------------------------------------------------
def generals_view():
    f = pb.FACTS[BR]
    kpis(BR, "pb_br")
    st.caption(f"These numbers are a backtest, not an out-of-sample grade: the Dec 2026 search that found this rule "
               f"({f['variants']} versions tried) could see these years. It held Nvidia for 40 of the last 62 months; "
               f"without Nvidia it made {f['no_nvda']:.0%} a year. Expect less going forward.")
    a, b = st.columns([1, 1])
    with a:
        steps_card("How it works", [
            "<b>Tech, as of each date.</b> An S&amp;P 500 stock counts as tech when its moves tracked a tech ETF (XLK, "
            "SMH, IGV or FDN) more closely than any other sector over the past year. No list of today's names.",
            f"<b>The generals.</b> At each month-end close, the {tg.N} tech stocks with the most dollars traded over the "
            f"past 3 months (one per company), equal weight. A held stock stays while it ranks in the top {tg.KEEP}.",
            f"<b>The troops.</b> Own the generals only while at least {tg.BREADTH_MIN:.0%} of all tech stocks closed "
            "above their 200-day average that month-end. Otherwise hold T-bills.",
            "<b>Trade at the next open</b>, once a month at most. Most months nothing changes.",
        ])
    with b:
        text_card("Why it works",
                  "Tech is winner-take-most: network effects and scale keep the profits with the leaders, and a "
                  "handful of giant stocks created most of the market's wealth (Bessembinder, 2018). The money "
                  "traded in a stock shows where big investors are committed right now, without guessing at winners. "
                  "The troops check is the safety: a rally led only by the giants while most tech stocks fall "
                  "is fragile, so it steps aside.", "buy")
        text_card("The risks",
                  f"Three stocks is concentrated. It lost {abs(f['y2022']):.0%} in 2022 and {abs(f['nov2026']):.0%} in "
                  f"the Nov 2026 chip selloff, and its worst drop was {abs(f['worst']):.0%}. It leans on Nvidia "
                  f"({f['no_nvda']:.0%} a year without it). The check day matters: shifting it by a week moved the "
                  "last year's return a lot. On older data: 19.3% a year in 2006-21, "
                  f"{f['older']}. In a partial dot-com test it fell 38% in 2000-02 (QQQ fell 75%).", "sell")
    research_charts([BR, QQQ, SPY], "br")

    st.subheader("Today's holdings", help="The generals picked at the last month-end close, and today's troops reading.")
    if ui.result_button("Check tech stocks now", "pb_br_scan", live.generals_today, type="primary"):
        with st.spinner("Downloading tech stocks and reading the troops…"):
            now = live.generals_today()
        if not now:
            st.warning("Couldn't download the tech stocks right now. Try again shortly.")
        else:
            generals_card(now)
    else:
        st.caption("Downloads two years of prices for the S&P 500 and the sector ETFs.")


def generals_card(now: dict):
    names = data.sp500_table().set_index("Symbol")
    nm = names["Name"] if "Name" in names else pd.Series(dtype=str)
    held = ", ".join(f"<b>{s}</b> ({nm.get(s, s)})" for s in now["generals"])
    decided = pd.Timestamp(now["decided"])
    if now["on"]:
        text_card(f"Hold since the {decided:%b %d} check", f"{held}, in equal parts.", "buy")
    else:
        text_card(f"In T-bills since the {decided:%b %d} check",
                  f"Only {now['breadth_then']:.0%} of tech stocks were above their 200-day (needs "
                  f"{tg.BREADTH_MIN:.0%}), so the generals ({held}) are not held.", "sell")
    bn = now.get("breadth_now")
    if bn is not None and np.isfinite(bn):
        flip = (now["on_now"] is not None) and (now["on_now"] != now["on"])
        st.caption(f"Today {bn:.0%} of {now['tech_count']} tech stocks are above their 200-day. "
                   + ("If that holds to the month-end close, the switch flips at the next check."
                      if flip else "Nothing changes until the month-end check."))
    board = now["board"].join(nm.rename("Name"), how="left")
    board["Dollar volume"] = board["Dollar volume"] / 1e9
    board = board.rename(columns={"Held": "General"})
    st.dataframe(board[[c for c in ("Name", "Dollar volume", "Price", "Above 200-day", "General") if c in board]],
                 width="stretch", key="pb_br_board", column_config={
                     "Dollar volume": st.column_config.NumberColumn("Traded a day, 3 months ($B)", format="$%.1fB"),
                     "Price": st.column_config.NumberColumn("Close", format="$%.2f")})
    st.caption("The biggest tech stocks by money traded a day over the past 3 months. The top "
               f"{tg.N} are the generals; a held one stays until it drops out of the top {tg.KEEP}.")


# Dec 2026 test, same rules and costs; buys and sells only count on the review day. Trades per year in brackets.
PASSIVE = pd.DataFrame([
    {"Strategy": "Dive Zone, daily (now, 71 trades a year)", "2006-21 a year": 0.172, "2021-26 a year": 0.282, "Worst drop 2021-26": -0.21},
    {"Strategy": "Dive Zone, weekly (22)", "2006-21 a year": 0.101, "2021-26 a year": 0.098, "Worst drop 2021-26": -0.20},
    {"Strategy": "Dive Zone, monthly (6)", "2006-21 a year": 0.096, "2021-26 a year": 0.086, "Worst drop 2021-26": -0.19},
    {"Strategy": "S&P 500 (SPY), for comparison", "2006-21 a year": np.nan, "2021-26 a year": 0.120, "Worst drop 2021-26": -0.245},
])


# ---- Using both -------------------------------------------------------------
def both_view():
    f = pb.FACTS[pb.MIX]
    wl = round(pb.WEIGHTS[LD] * 100)
    corr = pb.correlations(d, names=(LD, BR)).iloc[0, 1]
    a, b = st.columns([3, 2])
    with a:
        text_card(f"{wl}% Dive Zone, {100 - wl}% Three Generals",
                  f"Since Oct 2021 this mix made <b>{f['return']:.1%} a year</b> with a Sharpe of "
                  f"{f['sharpe']:.2f} and a worst drop of {abs(f['worst']):.0%} ({f['y2022']:+.1%} in 2022): smoother "
                  f"than either alone, because the two seldom move together (correlation {corr:.2f}). Every split "
                  f"from 0 to 100% Dive Zone was tested on 2006-21, before this window: {wl} / {100 - wl} came out best. "
                  "Three Generals' part of these numbers is a backtest that saw these years.", "")
    with b:
        steps_card("Running it", [
            "<b>After the close:</b> scan Dive Zone and note each signal's limit price.",
            "<b>Before the open:</b> place the limit buys (day orders) for your free slots, strongest first; add Dive "
            "Zone's profit-target sell once a buy fills.",
            "<b>Month-end:</b> check Three Generals and trade its changes at the next open.",
            f"<b>Monthly:</b> move money between the two to get back to {wl} / {100 - wl}.",
        ])
    names = [pb.MIX, LD, BR, SPY, QQQ, EW]
    ser = {pb.MIX: pb.mix(d, pb.WEIGHTS), LD: series[LD], BR: series[BR], SPY: series[SPY], QQQ: series[QQQ],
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
    with st.expander("Less active: Dive Zone checked once a week instead of every day", icon=":material/event_repeat:"):
        st.dataframe(PASSIVE, hide_index=True, width="stretch", column_config={
            c: st.column_config.NumberColumn(format="percent") for c in ("2006-21 a year", "2021-26 a year",
                                                                          "Worst drop 2021-26")})
        st.caption("Same rules with fixed settings (so the daily row differs slightly from the headline numbers, which "
                   "re-tune each year), but buys and sells only count at the Friday close (or the last close of the month); "
                   "profit targets and time limits still work as resting orders. Dive Zone buys short dips that "
                   "recover within days, so a weekly check misses most of them and it falls to SPY-like returns. "
                   "Three Generals is already a once-a-month strategy, so it needs no less-active version. The "
                   "low-effort plan: Three Generals at each month-end, plus Dive Zone through limit orders placed "
                   "once each evening.")

    c1, c2 = st.columns([3, 2])
    with c1:
        st.subheader("Try your own split", help="Re-runs the research's daily returns, rebalanced monthly.")
        w = st.slider("Share in Dive Zone", 0, 100, round(pb.WEIGHTS[LD] * 100), 5, key="pb_w_ld", persist_state="session", format="%d%%")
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
                 "Positions": {LD: f"up to {leader_dip.SLOTS}", BR: f"{tg.N}"}[k]}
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
    generals_view()
else:
    both_view()

st.caption("All research numbers are backtests after trading costs on the stocks that were in the S&P 500 on each date. "
           "Dive Zone's settings were picked on earlier data and graded on Oct 2021 - Dec 2026, and its walk-forward test "
           "re-picks them every year. Three Generals was found in Dec 2026 on data that included those years. Past results don't guarantee future ones, and none of this is investment advice. "
           "SharkFin never places orders.")
ui.disclaimer()
