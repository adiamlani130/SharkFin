"""Strategy Lab: build a trading strategy from indicators, backtest it, compare ideas."""

import itertools
import json

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

from sharkfin import ai, builder, data, leader_dip, live, mystrategy, ui
from sharkfin.explain import tip

ui.header("Strategy Lab",
          "Start from one of four well-known strategies or build your own from indicators, then see how it would have "
          "traded. Signals use the day's close and fill at the next open, and every trade pays costs. The last tab "
          "backtests Dive Zone, SharkFin's researched dip-buying system, as a yardstick.")

c1, c2, c3 = st.columns([3, 2, 2], vertical_alignment="bottom")
with c1:
    sym = ui.symbol_picker("lab")
period = c2.segmented_control("History", ["5y", "10y", "max"], default="10y", help=tip("history"), key="lab_period",
                              persist_state="session") or "10y"
cost = c3.number_input("Trading cost per trade (bps)", 0.0, 100.0, 5.0, 1.0, help=tip("cost"), key="lab_cost",
                       persist_state="session")
if not sym:
    st.stop()

hist = data.history(sym, period)
if len(hist) < 260:
    st.error("Need at least a year of price history for this ticker.")
    st.stop()
mkt_df = data.market_history(period)
market = mkt_df["Close"] if not mkt_df.empty else None
rf = data.risk_free_rate()
START = 10_000

IND_KEYS = list(builder.INDICATORS)


@data.ttl_cache(6 * 3600, disk=True)
def lab_walk_forward(ticker: str, period_: str, rules_json: str, cost_bps: float, rf_: float) -> dict:
    """Walk-forward test of one rule set on one ticker (cached by its rules)."""
    h_ = data.history(ticker, period_)
    if len(h_) < 260:
        raise ValueError(f"Not enough price history for {ticker}.")
    m_ = data.market_history(period_)
    return builder.walk_forward(h_, json.loads(rules_json), cost_bps, rf_, m_["Close"] if not m_.empty else None)


@data.ttl_cache(6 * 3600, disk=True)
def multi_run(tickers: tuple, period_: str, rules_json: str, cost_bps: float, rf_: float) -> pd.DataFrame:
    """The same rules walked forward on each ticker: one row of results per ticker that has enough history."""
    out = []
    for t in tickers:
        try:
            r_ = lab_walk_forward(t, period_, rules_json, cost_bps, rf_)["stats"]
        except (ValueError, KeyError):
            continue
        out.append({"Ticker": t, "Strategy / yr": r_["Return per year"], "Buy & hold / yr": r_["Buy & hold per year"],
                    "Worst drop": r_["Worst drop"], "B&H worst drop": r_["Buy & hold worst drop"],
                    "Trades": r_["Trades"], "Winning trades": r_["Win rate"],
                    "Beat B&H": "Yes" if r_["Return per year"] > r_["Buy & hold per year"] else "No"})
    return pd.DataFrame(out)


def rules_key(s_: dict) -> str:
    return json.dumps(s_, sort_keys=True, default=float)


def split_open_trade(wf: dict, last_day) -> tuple[pd.DataFrame, dict | None]:
    """The walk-forward's trades, with a position still held on the last day split out as the open trade."""
    tr = wf["trades"]
    if len(tr) and tr.iloc[-1]["Exit reason"] == "End of test window" and tr.iloc[-1]["Exit date"] == last_day:
        last = tr.iloc[-1]
        return tr.iloc[:-1], {"Entry date": last["Entry date"], "Entry": last["Entry"], "Return": last["Exit"] / last["Entry"] - 1}
    return tr, None
RHS_KEYS = [builder.VALUE] + IND_KEYS
_ids = itertools.count(int(pd.Timestamp.now().timestamp() * 1000))


def _load(name: str):
    s = builder.template(name)
    for c in s["entry"] + s["exit"]:
        c["id"] = next(_ids)
    st.session_state.lab_strategy = s
    st.session_state.lab_ver = st.session_state.get("lab_ver", 0) + 1


if "lab_strategy" not in st.session_state:
    _load("Above the 200-day EMA")


def _add(kind: str):
    base = builder.C("RSI", "is below", value=30) if kind == "entry" else builder.C("RSI", "is above", value=70)
    st.session_state.lab_strategy[kind].append({**base, "id": next(_ids)})


def _remove(kind: str, cid: int):
    st.session_state.lab_strategy[kind] = [c for c in st.session_state.lab_strategy[kind] if c["id"] != cid]


def _value_step(key: str) -> float:
    return {"osc": 1.0, "pct": 1.0, "ratio": 0.1, "macd": 0.1, "price": 1.0}.get(builder.INDICATORS[key].kind, 1.0)


WIDTHS = [2.4, 1.0, 1.7, 2.4, 1.1, 0.45]


def condition_rows(kind: str):
    s = st.session_state.lab_strategy
    ver = st.session_state.lab_ver
    if s[kind]:  # one row of column names, so every number says what it is
        for col, name in zip(st.columns(WIDTHS, gap="small"), ["Indicator", "Length (days)", "Condition",
                                                              "Compared with / days back", "Value", ""]):
            col.caption(name)
    for c in s[kind]:
        k = f"{kind}{ver}_{c['id']}"
        box = st.container(key=f"sfrule-{k}")
        row = box.columns(WIDTHS, vertical_alignment="bottom", gap="small")
        c["ind"] = row[0].selectbox("Indicator", IND_KEYS, index=IND_KEYS.index(c["ind"]), key=f"{k}_i",
                                    label_visibility="collapsed", help=builder.INDICATORS[c["ind"]].help)
        dn = builder.INDICATORS[c["ind"]].default_n
        if dn:
            c["n"] = row[1].number_input("Days", 2, 400, int(c.get("n") or dn), key=f"{k}_n_{c['ind']}",
                                         label_visibility="collapsed", help="Length in days")
        else:
            c["n"] = None
        c["op"] = row[2].selectbox("Condition", builder.OPS, index=builder.OPS.index(c["op"]), key=f"{k}_o",
                                   label_visibility="collapsed")
        if c["op"] in builder.UNARY:
            c["lookback"] = row[3].number_input("vs days ago", 1, 100, int(c.get("lookback") or 5), key=f"{k}_lb",
                                                label_visibility="collapsed", help="Compared with its value this many days ago.")
        else:
            rhs = c.get("rhs", builder.VALUE)
            c["rhs"] = row[3].selectbox("Compared with", RHS_KEYS, index=RHS_KEYS.index(rhs), key=f"{k}_r",
                                        label_visibility="collapsed",
                                        format_func=lambda x: "a number" if x == builder.VALUE else x)
            if c["rhs"] == builder.VALUE:
                c["value"] = row[4].number_input("Value", value=float(c.get("value", 0.0)), step=_value_step(c["ind"]),
                                                 key=f"{k}_v_{c['ind']}", label_visibility="collapsed", format="%g")
            elif builder.INDICATORS[c["rhs"]].default_n:
                rn = c.get("rn") or builder.INDICATORS[c["rhs"]].default_n
                c["rn"] = row[4].number_input("Days", 2, 400, int(rn), key=f"{k}_rn_{c['rhs']}",
                                              label_visibility="collapsed", help="Length in days")
            else:
                c["rn"] = None
        row[5].button("", icon=":material/close:", key=f"{k}_x", on_click=_remove, args=(kind, c["id"]),
                      help="Remove this rule", type="tertiary")
        box.caption("→ " + builder.describe(c)[0].upper() + builder.describe(c)[1:] + ".")


BASKET = ("SPY", "QQQ", "AAPL", "MSFT", "NVDA", "AMZN", "JPM", "XOM", "JNJ", "KO", "CAT", "WMT")


def basket_card(s_: dict):
    """The rules on a fixed mix of 12 stocks and ETFs first: one stock can make any rule look good."""
    with st.spinner("Testing the rules on 12 stocks and ETFs…"):
        b = multi_run(BASKET, period, rules_key(s_), float(cost), float(rf))
    if b.empty:
        return
    beat = int((b["Beat B&H"] == "Yes").sum())
    med_s, med_b = b["Strategy / yr"].median(), b["Buy & hold / yr"].median()
    dd_s, dd_b = b["Worst drop"].median(), b["B&H worst drop"].median()
    tone = "buy" if beat >= len(b) / 2 else "sell" if beat <= len(b) / 4 else ""
    st.markdown(
        f"<div class='sf-card {tone}'><div class='t'>On 12 stocks and ETFs: beat buy-and-hold on {beat} of {len(b)}</div>"
        f"<div class='row'>Median {ui.fmt_pct(med_s, 1)} a year vs {ui.fmt_pct(med_b, 1)} for buying and holding; "
        f"median worst drop {ui.fmt_pct(dd_s, 0)} vs {ui.fmt_pct(dd_b, 0)}. "
        + ("The rules hold up across very different stocks." if tone == "buy" else
           "Mostly worse than holding: treat a good result on one stock below with suspicion." if tone == "sell" else
           "Mixed: it helps on some stocks and hurts on others.")
        + f"</div><div class='row sf-muted'>{', '.join(BASKET)}</div></div>", unsafe_allow_html=True)
    with st.expander("Each of the 12"):
        st.dataframe(b, hide_index=True, width="stretch", column_config={
            c: st.column_config.NumberColumn(format="percent") for c in
            ("Strategy / yr", "Buy & hold / yr", "Worst drop", "B&H worst drop", "Winning trades")})
    st.markdown(f"**On {sym}**")


# ---------------------------------------------------------------------------
tabs = st.tabs(["Build and test", "Compare strategies", "Compare with Dive Zone"])

def build_tab():
    ui.note(f"<b>How the test works.</b> It uses one bar per trading day: the rules are checked "
                f"at each day's close, and a buy or sell happens at the next day's open. <b>History</b> (top of the "
                f"page) is how far back it goes, {period} here. Every length is in trading days (about 21 a month, 252 a "
                "year). The numbers you set are a starting point: each year the test tries them at 80%, 100% and 120%, "
                "keeps whichever worked best over the previous three years, and trades the next year with it, so the "
                "result is never fitted to the years it reports.", "ⓘ How the test works (daily bars, trading days)")
    if ai.available():
        with st.container(border=True):
            idea = st.text_area("Describe a strategy in plain English", key="lab_idea", height=70,
                                placeholder="e.g. Buy when the 50-day average crosses above the 200-day and RSI is "
                                            "under 70; sell if it falls 8% or the 50-day crosses back under.",
                                persist_state="session")
            if st.button("Turn into rules", key="lab_idea_go", disabled=not idea.strip()):
                with st.spinner("Reading your idea…"):
                    strat, summary, unsupported = ai.rules_from_text(idea.strip(), builder.INDICATORS, builder.OPS)
                if strat is None:
                    st.session_state.lab_idea_msg = ("warn", unsupported)
                else:
                    for c in strat["entry"] + strat["exit"]:
                        c["id"] = next(_ids)
                    st.session_state.lab_strategy = strat
                    st.session_state.lab_ver = st.session_state.get("lab_ver", 0) + 1
                    st.session_state.lab_idea_msg = ("ok", summary + (f" Left out: {unsupported}" if unsupported else ""))
            kind, msg = st.session_state.get("lab_idea_msg", ("", ""))
            if msg:
                (st.success if kind == "ok" else st.warning)(msg + (" Check the rules below; you can edit any of them."
                                                                    if kind == "ok" else ""))
    names = list(builder.TEMPLATES)
    t1, t2 = st.columns([2, 5], vertical_alignment="bottom")
    pick = t1.selectbox("Start from", names, index=None, placeholder="Load a ready-made strategy…", key="lab_tpl",
                        on_change=lambda: _load(st.session_state.lab_tpl) if st.session_state.lab_tpl else None)
    if pick:
        t2.caption(builder.TEMPLATES[pick]["about"])
    s = st.session_state.lab_strategy

    b, x = st.container(border=True), st.container(border=True)
    with b:
        st.markdown("**Buy when**")
        s["logic"] = "ALL" if st.radio("Combine buy rules", ["all of these are true", "any of these is true"],
                                       index=0 if s.get("logic", "ALL") == "ALL" else 1, horizontal=True,
                                       key=f"logic{st.session_state.lab_ver}", label_visibility="collapsed"
                                       ).startswith("all") else "ANY"
        condition_rows("entry")
        st.button("Add a buy rule", icon=":material/add:", on_click=_add, args=("entry",), type="tertiary")
        s["market_filter"] = st.toggle("Only buy while the S&P 500 is above its 200-day average",
                                       s.get("market_filter", False), key=f"mf{st.session_state.lab_ver}",
                                       help="A market-trend filter. It keeps you out of most bear markets, at the cost of some late entries.")
    with x:
        st.markdown("**Sell when any of these happens**")
        condition_rows("exit")
        st.button("Add a sell rule", icon=":material/add:", on_click=_add, args=("exit",), type="tertiary")
        v = st.session_state.lab_ver
        r = st.container(key=f"sfrule-risk{v}").columns(4)
        s["stop"] = r[0].number_input("Stop loss %", 0.0, 50.0, float(s.get("stop") or 0), 1.0, key=f"stop{v}",
                                      help="Sell if price falls this far below the entry. 0 = off.")
        s["trail"] = r[1].number_input("Trailing stop %", 0.0, 50.0, float(s.get("trail") or 0), 1.0, key=f"trail{v}",
                                       help="Sell if price falls this far from its highest close since entry. 0 = off.")
        s["target"] = r[2].number_input("Take profit %", 0.0, 500.0, float(s.get("target") or 0), 5.0, key=f"tgt{v}",
                                        help="Sell when price rises this far above the entry. 0 = off.")
        s["max_days"] = r[3].number_input("Max days held", 0, 1000, int(s.get("max_days") or 0), 5, key=f"md{v}",
                                          help="Sell after this many trading days. 0 = no limit.")

    if not s["entry"]:
        st.info("Add at least one buy rule.")
        return
    try:
        with st.spinner("Picking the rule's numbers year by year, then trading each next year…"):
            res = lab_walk_forward(sym, period, rules_key(s), float(cost), float(rf))
    except ValueError as e:
        st.warning(f"{e} Pick a longer history or shorter indicator lengths.")
        return
    basket_card(s)
    stt = res["stats"]
    tr, open_trade = split_open_trade(res, hist.index[-1])
    stt["Trades"] = int(len(tr))
    buy_txt, sell_txt = builder.describe_strategy(s)
    end_val, bh_val = START * (1 + stt["Total return"]), START * (1 + stt["Buy & hold return"])
    beat = stt["Return per year"] > stt["Buy & hold per year"]
    smoother = stt["Sharpe"] > stt["Buy & hold Sharpe"]
    if stt["Trades"] == 0:
        verdict, cls = "These rules never triggered a buy over this period. Loosen a rule or pick a longer history.", ""
    else:
        verdict = ("It beat buying and holding." if beat else
                   "It earned less than buying and holding, but with a smoother ride (more return per unit of risk)."
                   if smoother else "Simply buying and holding did better on both return and risk.")
        cls = "buy" if beat or smoother else "sell"
        if stt["Trades"] < 10:
            verdict += (f" Only {stt['Trades']} trade{'s' if stt['Trades'] > 1 else ''}, though: "
                        "too few to tell skill from luck.")
    st.markdown(
        f"<div class='sf-card {cls}'><div class='t'>${end_val:,.0f} from ${START:,} over {stt['Years']:.1f} "
        f"out-of-sample years</div>"
        f"<div class='row'><b>Buys when</b> {ui.h(buy_txt)}.</div><div class='row'><b>Sells when</b> {ui.h(sell_txt)}.</div>"
        f"<div class='row'>That is {ui.fmt_pct(stt['Return per year'], 1)} a year; buying and holding {sym} turned "
        f"${START:,} into ${bh_val:,.0f} ({ui.fmt_pct(stt['Buy & hold per year'], 1)} a year). "
        f"{ui.h(verdict)}</div></div>".replace("$", "&#36;"), unsafe_allow_html=True)

    ui.metrics([
        {"label": "Return per year", "value": ui.fmt_pct(stt["Return per year"], 1),
         "delta": f"{(stt['Return per year'] - stt['Buy & hold per year']) * 100:+.1f} pts vs buy & hold",
         "help": "Compound annual return, after costs, with idle cash earning the risk-free rate."},
        {"label": "Worst drop", "value": ui.fmt_pct(stt["Worst drop"], 0),
         "delta": f"buy & hold {ui.fmt_pct(stt['Buy & hold worst drop'], 0)}", "delta_color": "off", "delta_arrow": "off",
         "help": "Largest fall from a peak in the strategy's account value."},
        {"label": "Trades", "value": f"{stt['Trades']}",
         "delta": f"avg {stt['Avg days held']:.0f} days" if np.isfinite(stt["Avg days held"]) else None,
         "delta_color": "off", "delta_arrow": "off"},
        {"label": "Winning trades", "value": ui.fmt_pct(stt["Win rate"], 0),
         "delta": (f"avg win {ui.fmt_pct(stt['Avg win'], 1)}, loss {ui.fmt_pct(stt['Avg loss'], 1)}"
                   if np.isfinite(stt["Avg win"]) and np.isfinite(stt["Avg loss"]) else None),
         "delta_color": "off", "delta_arrow": "off", "help": tip("Win rate")},
        {"label": "Time in market", "value": ui.fmt_pct(stt["Time in market"], 0),
         "help": "Share of days holding the stock. The rest of the time the money sits in cash earning interest."},
        {"label": "Sharpe ratio", "value": ui.fmt_num(stt["Sharpe"]),
         "delta": f"buy & hold {ui.fmt_num(stt['Buy & hold Sharpe'])}", "delta_color": "off", "delta_arrow": "off",
         "help": tip("Sharpe")},
    ], key="labm", cols=6)
    if stt["Trades"]:
        exp, bh, mine = stt["Time in market"], stt["Buy & hold per year"], stt["Return per year"]
        same_time = (1 + bh) ** exp * (1 + rf) ** (1 - exp) - 1  # holding the stock that share of the time, at random
        edge = mine - same_time
        if edge > 0.01:
            why = ("That extra is what the rules' timing earned. Before trusting it, run the same rules on other stocks "
                   "(below): timing that only works on one stock is usually luck.")
        elif edge < -0.01:
            why = "So the timing cost money: the gains came from the stock rising, and the rules got in its way."
        else:
            why = ("So nearly all of the gain came from the stock rising, not from the rules' timing. Average-crossing "
                   "rules mostly make money by staying in a stock that rises over time and stepping aside in long "
                   "declines, which cuts the worst drops more than it adds return.")
        luck = builder.luck_test(hist["Close"].pct_change(fill_method=None).reindex(res["returns"].index), exp,
                                 stt["Avg days held"], stt["Total return"], rf)
        luck_txt = ("" if not np.isfinite(luck) else
                    f" <b>Luck test:</b> {luck:.0%} of 500 random schedules (same stock, same share of time, similar "
                    "trade lengths) did as well. " + ("Under 10%: the timing is unlikely to be luck." if luck < 0.1 else
                                                     "Around half or more: a coin flip would have done as well."
                                                     if luck >= 0.4 else "Not convincing either way."))
        st.markdown(
            f"<div class='sf-card'><div class='t'>Why did it make money?</div><div class='row'>{sym} itself rose "
            f"{ui.fmt_pct(bh, 1)} a year over these years, and the rules held it {exp:.0%} of the time. Holding it for "
            f"that share of the time at random (cash earning interest otherwise) would have made about "
            f"{ui.fmt_pct(same_time, 1)} a year. The rules made {ui.fmt_pct(mine, 1)}, so their timing added "
            f"<b>{edge * 100:+.1f} points a year</b>. {why}{luck_txt}</div></div>", unsafe_allow_html=True)
    sv = st.columns([1, 3], vertical_alignment="center")
    if sv[0].button("Save as my strategy", icon=":material/bookmark:", key="lab_save_mine"):
        rules = {k: v for k, v in s.items() if k not in ("about",)}
        rules = {**rules, "entry": [{k: v for k, v in c.items() if k != "id"} for c in s["entry"]],
                 "exit": [{k: v for k, v in c.items() if k != "id"} for c in s["exit"]]}
        st.session_state.my_strategy = rules
        kept = ui.save_list(mystrategy.LIST, [{"rules": rules, "summary": f"Buy when {buy_txt}; sell when {sell_txt}.",
                                               "saved": str(pd.Timestamp.now().date())}])
        st.toast("Saved. The Dashboard checks it on your watchlist and holdings every day" +
                 (", and your phone alerts include it." if kept else " (sign in to keep it after this visit)."))
    sv[1].caption("Your saved strategy is checked every day on your watchlist and holdings: on the Dashboard, and in "
                  "your phone alerts if you've set them up.")
    tuned_txt = (f"Tuned each year from 80-120% of your numbers: {', '.join(res['knobs'])}." if res["knobs"]
                 else "No numbers to tune, so your rules ran as set in every test year.")
    ui.walk_forward_table(res, "lab_wf", tuned_txt)
    if open_trade:
        ot = open_trade
        st.caption(f"Currently in a trade: bought {ot['Entry date']:%b %d, %Y} at ${ot['Entry']:,.2f}, "
                   f"{ui.fmt_pct(ot['Return'], 1, True)} so far.".replace("$", "\\$"))

    # Price chart with the indicators the rules use and the trades.
    used = []
    for c in s["entry"] + s["exit"]:
        for k_, n_ in ((c["ind"], c.get("n")), (c.get("rhs"), c.get("rn"))):
            if k_ and k_ != builder.VALUE and (k_, n_) not in used:
                used.append((k_, n_))
    price_ind = [(k_, n_) for k_, n_ in used if builder.INDICATORS[k_].kind == "price" and k_ != "Price"]
    lower = [(k_, n_) for k_, n_ in used if builder.INDICATORS[k_].kind != "price"]
    lower_kind = builder.INDICATORS[lower[0][0]].kind if lower else None
    lower = [(k_, n_) for k_, n_ in lower if builder.INDICATORS[k_].kind == lower_kind]
    view = hist.loc[res["equity"].index[0]:]
    fig = make_subplots(rows=2 if lower else 1, cols=1, shared_xaxes=True, row_heights=[0.72, 0.28] if lower else [1],
                        vertical_spacing=0.04)
    fig.add_scatter(x=view.index, y=view["Close"], name=sym, line=dict(color="#c9d1dc", width=1.3), row=1, col=1)
    palette = [ui.BLUE, ui.ORANGE, ui.PURPLE, "#f472b6", "#facc15"]
    for (k_, n_), col in zip(price_ind, palette):
        fig.add_scatter(x=view.index, y=builder.series(hist, k_, n_, market).loc[view.index], name=builder.label(k_, n_),
                        line=dict(width=1.1, color=col), row=1, col=1)
    if not tr.empty:
        fig.add_scatter(x=tr["Entry date"], y=tr["Entry"], mode="markers", name="Buy",
                        marker=dict(symbol="triangle-up", size=10, color=ui.GREEN, line=dict(width=0)), row=1, col=1)
        fig.add_scatter(x=tr["Exit date"], y=tr["Exit"], mode="markers", name="Sell", text=tr["Exit reason"],
                        hovertemplate="%{text}: $%{y:.2f}<extra></extra>",
                        marker=dict(symbol="triangle-down", size=10, color=ui.RED, line=dict(width=0)), row=1, col=1)
    if open_trade:
        fig.add_scatter(x=[open_trade["Entry date"]], y=[open_trade["Entry"]], mode="markers", name="Open trade",
                        marker=dict(symbol="triangle-up", size=12, color=ui.GREEN, line=dict(width=2, color="#fff")))
    for (k_, n_), col in zip(lower, palette[::-1]):
        fig.add_scatter(x=view.index, y=builder.series(hist, k_, n_, market).loc[view.index], name=builder.label(k_, n_),
                        line=dict(width=1.1, color=col), row=2, col=1)
    if lower:
        for c in s["entry"] + s["exit"]:
            if c.get("rhs") == builder.VALUE and builder.INDICATORS[c["ind"]].kind == lower_kind and c["op"] not in builder.UNARY:
                fig.add_hline(y=c["value"], line=dict(color=ui.MUTED, dash="dot", width=1), row=2, col=1)
    span_start = max(view.index[0], view.index[-1] - pd.DateOffset(years=2))
    fig.update_xaxes(range=[span_start, view.index[-1]])
    vis = view["Close"].loc[span_start:]
    fig.update_yaxes(range=[vis.min() * 0.93, vis.max() * 1.05], row=1, col=1)
    fig.update_xaxes(rangeselector=dict(buttons=[dict(count=1, label="1y", step="year", stepmode="backward"),
                                                 dict(count=2, label="2y", step="year", stepmode="backward"),
                                                 dict(count=5, label="5y", step="year", stepmode="backward"),
                                                 dict(step="all", label="All")],
                                        bgcolor=ui.PANEL, activecolor=ui.BORDER, font=dict(size=11), y=1.02, x=1,
                                        xanchor="right"), row=1, col=1)
    fig.update_layout(title=f"{sym}: every buy and sell", hovermode="x unified")
    ui.plotly(fig, 520 if lower else 440)

    eq = pd.DataFrame({"Strategy": res["equity"] * START, f"Buy & hold {sym}": res["bh_equity"] * START})
    fig = go.Figure([go.Scatter(x=eq.index, y=eq["Strategy"], name="Your strategy", line=dict(color=ui.GREEN, width=2)),
                     go.Scatter(x=eq.index, y=eq.iloc[:, 1], name=f"Buy & hold {sym}", line=dict(color=ui.MUTED, width=1.4))])
    fig.update_layout(title=f"What ${START:,} became", yaxis_type="log", yaxis_tickprefix="$", hovermode="x unified")
    ui.plotly(fig, 360)

    with st.expander(f"Every trade ({len(tr)})"):
        if tr.empty:
            st.caption("No completed trades.")
        else:
            st.dataframe(tr.iloc[::-1], hide_index=True, width="stretch", column_config={
                "Entry date": st.column_config.DateColumn("Bought", format="MMM D, YYYY"),
                "Exit date": st.column_config.DateColumn("Sold", format="MMM D, YYYY"),
                "Entry": st.column_config.NumberColumn("Buy price", format="$%.2f"),
                "Exit": st.column_config.NumberColumn("Sell price", format="$%.2f"),
                "Return": st.column_config.NumberColumn(format="percent"), "Days": st.column_config.NumberColumn("Days held"),
                "Exit reason": "Why it sold"})
    with st.expander("Full statistics"):
        rows = [("Total return", stt["Total return"], stt["Buy & hold return"], "pct"),
                ("Return per year", stt["Return per year"], stt["Buy & hold per year"], "pct"),
                ("Worst drop", stt["Worst drop"], stt["Buy & hold worst drop"], "pct"),
                ("Sharpe ratio", stt["Sharpe"], stt["Buy & hold Sharpe"], "num"),
                ("Sortino ratio", stt["Sortino"], np.nan, "num"), ("Volatility", stt["Volatility"], np.nan, "pct"),
                ("Profit factor", stt["Profit factor"], np.nan, "num"), ("Time in market", stt["Time in market"], 1.0, "pct")]
        f = lambda v, k: "—" if not np.isfinite(v) else (ui.fmt_pct(v, 1) if k == "pct" else ui.fmt_num(v))
        st.dataframe(pd.DataFrame([{"": n, "Strategy": f(a, k), "Buy & hold": f(b_, k)} for n, a, b_, k in rows]),
                     hide_index=True, width="stretch")
        st.caption("Profit factor = total gains on winning trades divided by total losses on losing ones. Above 1.5 is good.")

    with st.expander("Does it work on other stocks?"):
        st.caption("A rule that only works on one stock is probably luck. Run the same rules on a few others.")
        others = st.text_input("Tickers (comma separated)", "SPY, QQQ, MSFT, NVDA, JPM, XOM, KO", key="lab_multi",
                               persist_state="session")
        multi_args = (tuple(t.strip().upper() for t in others.split(",") if t.strip())[:15], period, rules_key(s),
                      float(cost), float(rf))
        if ui.result_button("Run on these tickers", "lab_multi_run", multi_run, *multi_args):
            with st.spinner("Walking the rules forward on each ticker…"):
                out = multi_run(*multi_args).to_dict("records")
            if out:
                odf = pd.DataFrame(out)
                st.dataframe(odf, hide_index=True, width="stretch", column_config={
                    c: st.column_config.NumberColumn(format="percent") for c in
                    ("Strategy / yr", "Buy & hold / yr", "Worst drop", "B&H worst drop", "Winning trades")})
                st.caption(f"Beat buy-and-hold on {(odf['Beat B&H'] == 'Yes').sum()} of {len(odf)} tickers.")
            else:
                st.info("Couldn't load any of those tickers.")


with tabs[0]:
    build_tab()

# ---------------------------------------------------------------------------
with tabs[1]:
    st.caption("Every ready-made strategy on the same stock and the same dates, side by side.")
    chosen = st.multiselect("Strategies", list(builder.TEMPLATES)[1:-1],
                            default=list(builder.TEMPLATES)[1:-1], key="lab_cmp", persist_state="session")
    if chosen:
        runs = {}
        with st.spinner("Walking each strategy forward…"):
            for n in chosen:
                try:
                    runs[n] = lab_walk_forward(sym, period, rules_key(builder.template(n)), float(cost), float(rf))
                except ValueError:
                    pass
        if not runs:
            st.warning("Not enough history for a walk-forward test of these strategies. Pick a longer history.")
            st.stop()
        common = max(r_["equity"].index[0] for r_ in runs.values())
        for r_ in runs.values():  # same test days for every line, so the curves compare fairly
            for k in ("equity", "bh_equity"):
                e = r_[k].loc[common:]
                r_[k] = e / e.iloc[0]
        first = next(iter(runs.values()))
        fig = go.Figure(go.Scatter(x=first["bh_equity"].index, y=first["bh_equity"] * START, name=f"Buy & hold {sym}",
                                   line=dict(color=ui.MUTED, width=2, dash="dot")))
        for n, r_ in runs.items():
            fig.add_scatter(x=r_["equity"].index, y=r_["equity"] * START, name=n, line=dict(width=1.5))
        fig.update_layout(title=f"What ${START:,} became in {sym}", yaxis_type="log", yaxis_tickprefix="$", hovermode="x unified")
        ui.plotly(fig, 440)
        rows = [{"Strategy": f"Buy & hold {sym}", "Per year": first["stats"]["Buy & hold per year"],
                 "Worst drop": first["stats"]["Buy & hold worst drop"], "Sharpe": first["stats"]["Buy & hold Sharpe"],
                 "Trades": np.nan, "Winning trades": np.nan, "Time in market": 1.0}]
        rows += [{"Strategy": n, "Per year": r_["stats"]["Return per year"], "Worst drop": r_["stats"]["Worst drop"],
                  "Sharpe": r_["stats"]["Sharpe"], "Trades": r_["stats"]["Trades"], "Winning trades": r_["stats"]["Win rate"],
                  "Time in market": r_["stats"]["Time in market"]} for n, r_ in runs.items()]
        cdf = pd.DataFrame(rows).sort_values("Sharpe", ascending=False)
        st.dataframe(cdf, hide_index=True, width="stretch", column_config={
            "Per year": st.column_config.NumberColumn(format="percent", help="Compound annual return after costs."),
            "Worst drop": st.column_config.NumberColumn(format="percent"),
            "Sharpe": st.column_config.NumberColumn(format="%.2f", help=tip("Sharpe")),
            "Trades": st.column_config.NumberColumn(format="%d"),
            "Winning trades": st.column_config.NumberColumn(format="percent"),
            "Time in market": st.column_config.NumberColumn(format="percent")})
        best = cdf.iloc[0]["Strategy"]
        st.caption(f"Sorted by Sharpe ratio (return per unit of risk). Best here: {best}. Load any of them in "
                   "Build and test to tweak the rules. " + ui.WALK_FORWARD_NOTE)

# ---------------------------------------------------------------------------
@data.ttl_cache(12 * 3600, disk=True)
def leader_dip_run(universe: str, years: str, cash: str, slots: int, cost_bps: float, rules: str = "plus") -> dict:
    return live.dive_zone_walk_forward(int(years.rstrip("y")), cash, slots, cost_bps, rules, universe)


def leader_dip_tab():
    st.markdown(
        "<div class='sf-card'><div class='row'><b>A yardstick for your own rules.</b> Dive Zone is the dip-buying "
        "system from SharkFin's research, kept here for comparison: backtest it the same way as the rules you build "
        "(same costs, same year-by-year settings) and see whether yours does better. It is not a signal service.</div>"
        "</div>", unsafe_allow_html=True)
    ui.note(
        "<b>Dive Zone</b> buys a sharp two-day drop (2-day RSI under 10) in a stock that is above its 200-day average and "
        "among the 30% strongest in the S&amp;P 500 over 6 months, if it has at least one quality point (a deep dip, a "
        "stock well off its high, a sector selloff or VIX above 20), and it has not missed earnings estimates in "
        "the last 30 trading days, with a limit order 3% under the signal close. It "
        "sells at a profit target of the signal close + 1.5 ATR, or at the next open once the 2-day RSI closes above 70, "
        "the stock closes under its 200-day, or 10 days pass. It opens trades while SPY is above its 200-day or VIX is "
        "above 25, holds 7 at a time, and parks idle cash in SPY. The idea: strong stocks that fall hard for a day or "
        "two, with no bad news on earnings, tend to bounce back within a week or two.",
        "ⓘ The Dive Zone rules")
    q = st.columns(4)
    universe = q[0].selectbox("Stocks", ["S&P 500", "Nasdaq-100"], key="ld_uni", persist_state="session")
    years = q[1].segmented_control("History", ["10y", "20y"], default="10y", key="ld_years", persist_state="session") or "10y"
    cash_label = q[2].selectbox("Idle cash", list(leader_dip.CASH_CHOICES), index=0, key="ld_cash", persist_state="session",
                                help=leader_dip.CASH_HELP)
    slots = q[3].slider("Slots", 3, 20, leader_dip.SLOTS, key="ld_slots_plus", persist_state="session", help=tip("ld_slots"))
    st.caption(f"Costs: {cost:g} bps on each buy and each sell (set at the top of the page; the research used 10).")
    run_args = (universe, years, leader_dip.CASH_CHOICES[cash_label], int(slots), float(cost))
    if not ui.result_button(f"Backtest Dive Zone on the {universe}", "ld_run", leader_dip_run, *run_args, type="primary"):
        st.caption("Downloads daily prices for every stock in the index, so the first run takes a minute.")
        return
    try:
        with st.spinner(f"Downloading the {universe}, then picking settings year by year…"):
            res = leader_dip_run(*run_args)
    except ValueError as e:
        st.warning(str(e))
        return
    stt, spy, bsk = res["stats"], res["spy_stats"], res["basket_stats"]
    end_val = START * (1 + stt["Total return"])
    st.markdown(
        f"<div class='sf-card {'buy' if stt['Sharpe'] > spy['Sharpe'] else ''}'><div class='t'>${end_val:,.0f} from "
        f"${START:,} over {stt['Years']:.1f} years</div><div class='row'>That is {ui.fmt_pct(stt['Return per year'], 1)} "
        f"a year with a worst drop of {ui.fmt_pct(stt['Worst drop'], 0)}. SPY did {ui.fmt_pct(spy['Return per year'], 1)} "
        f"a year (worst drop {ui.fmt_pct(spy['Worst drop'], 0)}) and an equal-weight basket of the same "
        f"{res['symbols']} stocks did {ui.fmt_pct(bsk['Return per year'], 1)}.</div></div>".replace("$", "&#36;"),
        unsafe_allow_html=True)
    ui.metrics([
        {"label": "Return per year", "value": ui.fmt_pct(stt["Return per year"], 1),
         "delta": f"{(stt['Return per year'] - spy['Return per year']) * 100:+.1f} pts vs SPY"},
        {"label": "Worst drop", "value": ui.fmt_pct(stt["Worst drop"], 0), "delta": f"SPY {ui.fmt_pct(spy['Worst drop'], 0)}",
         "delta_color": "off", "delta_arrow": "off"},
        {"label": "Sharpe ratio", "value": ui.fmt_num(stt["Sharpe"]), "delta": f"SPY {ui.fmt_num(spy['Sharpe'])}",
         "delta_color": "off", "delta_arrow": "off", "help": tip("Sharpe")},
        {"label": "Trades per year", "value": ui.fmt_num(stt["Trades per year"], 0),
         "delta": f"avg {stt['Avg days held']:.1f} days" if np.isfinite(stt["Avg days held"]) else None,
         "delta_color": "off", "delta_arrow": "off"},
        {"label": "Winning trades", "value": ui.fmt_pct(stt["Win rate"], 0), "help": tip("Win rate")},
        {"label": "Avg trade", "value": ui.fmt_pct(stt["Avg trade"], 2, True), "help": "Average return per trade after costs."},
    ], key="ldm", cols=6)

    eq = res["equity"] * START
    fig = go.Figure([go.Scatter(x=eq.index, y=eq, name=f"Dive Zone, idle cash in {cash_label.split(' while')[0]}",
                                line=dict(color=ui.GREEN, width=2)),
                     go.Scatter(x=eq.index, y=res["spy_equity"] * START, name="SPY", line=dict(color=ui.MUTED, width=1.4)),
                     go.Scatter(x=eq.index, y=res["basket_equity"] * START, name=f"Equal-weight {universe}",
                                line=dict(color=ui.BLUE, width=1.2, dash="dot"))])
    fig.update_layout(title=f"What ${START:,} became", yaxis_type="log", yaxis_tickprefix="$", hovermode="x unified")
    ui.plotly(fig, 380)
    expo = res["exposure"].rolling(21).mean()
    fig = go.Figure(go.Scatter(x=expo.index, y=expo * 100, fill="tozeroy", line=dict(color=ui.BLUE, width=1),
                               name="Invested in trades"))
    fig.update_layout(title="Share of the account in Dive Zone trades (1-month average)", yaxis=dict(ticksuffix="%", range=[0, 100]))
    ui.plotly(fig, 220)

    ui.walk_forward_table(res, "ld_wf")
    tr = res["trades"]
    mine = tr[tr["Symbol"] == sym] if len(tr) else tr
    if len(mine):
        st.caption(f"{sym} was traded {len(mine)} times in this backtest; those trades are marked below.")
        view = hist.loc[max(hist.index[0], res["equity"].index[0]):]
        fig = go.Figure(go.Scatter(x=view.index, y=view["Close"], name=sym, line=dict(color="#c9d1dc", width=1.3)))
        fig.add_scatter(x=mine["Bought"], y=mine["Buy price"], mode="markers", name="Buy",
                        marker=dict(symbol="triangle-up", size=10, color=ui.GREEN))
        done = mine.dropna(subset=["Sold"])
        fig.add_scatter(x=done["Sold"], y=done["Sell price"], mode="markers", name="Sell", text=done["Why it sold"],
                        hovertemplate="%{text}: $%{y:.2f}<extra></extra>",
                        marker=dict(symbol="triangle-down", size=10, color=ui.RED))
        fig.update_layout(title=f"{sym}: Dive Zone buys and sells", hovermode="x unified")
        ui.plotly(fig, 360)
    with st.expander(f"Every trade ({len(tr)})"):
        st.dataframe(tr.iloc[::-1], hide_index=True, width="stretch", height=360, column_config={
            "Signal date": st.column_config.DateColumn(format="MMM D, YYYY"),
            "Bought": st.column_config.DateColumn(format="MMM D, YYYY"),
            "Sold": st.column_config.DateColumn(format="MMM D, YYYY"),
            "Buy price": st.column_config.NumberColumn(format="$%.2f"),
            "Sell price": st.column_config.NumberColumn(format="$%.2f"),
            "Return": st.column_config.NumberColumn(format="percent")})
        by_year = tr.dropna(subset=["Sold"]).assign(Year=lambda d: pd.to_datetime(d["Bought"]).dt.year)
        yr = res["equity"].resample("YE").last().pct_change()
        yr.iloc[0] = res["equity"].resample("YE").last().iloc[0] / res["equity"].iloc[0] - 1
        spy_yr = res["spy_equity"].resample("YE").last().pct_change()
        spy_yr.iloc[0] = res["spy_equity"].resample("YE").last().iloc[0] / res["spy_equity"].iloc[0] - 1
        ytab = pd.DataFrame({"Dive Zone": yr.values, "SPY": spy_yr.values}, index=yr.index.year)
        ytab["Trades"] = by_year.groupby("Year").size().reindex(ytab.index).fillna(0).astype(int)
        st.markdown("**Year by year**")
        st.dataframe(ytab, width="stretch", column_config={
            "Dive Zone": st.column_config.NumberColumn(format="percent"), "SPY": st.column_config.NumberColumn(format="percent")})
    st.caption("S&P 500: stocks are only ranked and traded on days they were in the index. Yahoo no longer has prices "
               "for some that left (usually takeovers and failures), so a little survivorship bias remains. Nasdaq-100: "
               "SharkFin has no membership history for it, so it uses today's members and the results run high.")


with tabs[2]:
    leader_dip_tab()


st.caption("A backtest on one stock is one path of history. Rules tuned until they look perfect on the past usually "
           "disappoint in the future, so check them on other stocks too.")
ui.disclaimer()
