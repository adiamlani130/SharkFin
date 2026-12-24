"""Portfolio: holdings & P/L, risk analytics, optimisation, watchlist."""

import io

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from sharkfin import data, portfolio, risk, threat, ui

ui.header("Portfolio", "Your holdings with live profit and loss, how risky the mix really is, and what a better-balanced version would look like.")
ss = st.session_state
ui.guest_notice()

# ---- Add / import ---------------------------------------------------------------------
with st.expander("Add a position", expanded=not ss.portfolio):
    with st.form("add_pos", clear_on_submit=True):
        c = st.columns([2, 1, 1, 1])
        sym_in = c[0].text_input("Ticker", placeholder="e.g. MSFT").strip().upper()
        shares_in = c[1].number_input("Shares", min_value=0.0001, value=1.0, step=1.0, format="%.4f")
        price_in = c[2].number_input("Cost per share ($, 0 = current price)", min_value=0.0, value=0.0, step=0.01)
        date_in = c[3].date_input("Purchase date", value=None)
        if st.form_submit_button("Add position", type="primary") and sym_in:
            px_now = data.price_of(data.info(sym_in))
            cost = price_in if price_in > 0 else px_now
            if not np.isfinite(cost):
                st.error(f"Couldn't find a price for {sym_in}.")
            else:
                ss.portfolio.append({"symbol": sym_in, "shares": float(shares_in), "buy_price": float(cost),
                                     "date": str(date_in) if date_in else None})
                ui.save_state()
                st.rerun()

with st.expander("Import or export (CSV)"):
    up = st.file_uploader("Import CSV with columns symbol, shares, buy_price (optional: date)", type="csv")
    if up is not None and st.button("Import"):
        df = pd.read_csv(up)
        df.columns = [c.strip().lower() for c in df.columns]
        need = {"symbol", "shares", "buy_price"}
        if not need.issubset(df.columns):
            st.error(f"CSV needs columns: {', '.join(sorted(need))}")
        else:
            for _, r in df.iterrows():
                ss.portfolio.append({"symbol": str(r["symbol"]).upper().strip(), "shares": float(r["shares"]),
                                     "buy_price": float(r["buy_price"]), "date": r.get("date")})
            ui.save_state()
            st.rerun()
    if ss.portfolio:
        buf = io.StringIO()
        pd.DataFrame(ss.portfolio).to_csv(buf, index=False)
        st.download_button("Export portfolio CSV", buf.getvalue(), "sharkfin_portfolio.csv", "text/csv")

with st.expander("Import from a screenshot", icon=":material/photo_camera:"):
    from sharkfin import ai, screenshot_import as shot

    use_ai, use_ocr = ai.available(), shot.tesseract_available()
    if not (use_ai or use_ocr):
        st.caption("Screenshot import needs the Tesseract OCR engine (packages.txt) or an Anthropic API key.")
    else:
        st.caption("Upload or snap your brokerage's positions screen. "
                   + ("Claude reads it." if use_ai else "Free OCR reads it; check every number, it misreads busy screens.")
                   + " Nothing is added until you click **Add these positions**. Leave the cost empty to use today's price.")
        img = st.file_uploader("Screenshot", type=["png", "jpg", "jpeg", "webp"], key="shot_up", label_visibility="collapsed")
        if img is not None and st.button("Read screenshot", key="shot_read"):
            with st.spinner("Reading…"):
                try:
                    raw = img.getvalue()
                    rows = (shot.claude_positions(raw, img.type or "image/png") if use_ai
                            else shot.parse_positions(shot.ocr_text(raw)))
                except ValueError as e:
                    rows = []
                    st.error("That image is too large. Crop it to just the holdings list." if "too large" in str(e)
                             else "Couldn't read it.")
                except Exception as e:
                    rows = []
                    st.error(f"Couldn't read it ({e.__class__.__name__}).")
            ss.shot_rows = rows
            if not rows:
                st.warning("No positions found. Try a tighter crop of just the holdings list.")
        if ss.get("shot_rows"):
            draft = st.data_editor(pd.DataFrame(ss.shot_rows, columns=["symbol", "shares", "buy_price"]),
                                   num_rows="dynamic", width="stretch", key="shot_edit",
                                   column_config={"symbol": "Ticker", "shares": st.column_config.NumberColumn("Shares"),
                                                  "buy_price": st.column_config.NumberColumn("Cost per share ($)", format="$%.2f")})
            if st.button("Add these positions", type="primary", key="shot_add"):
                added = 0
                for r in draft.to_dict("records"):
                    sym = str(r.get("symbol") or "").upper().strip()
                    sh = float(r.get("shares") or 0)
                    if not sym or not np.isfinite(sh) or sh <= 0:
                        continue
                    cost = r.get("buy_price")
                    cost = float(cost) if cost is not None and np.isfinite(float(cost)) and float(cost) > 0 \
                        else data.price_of(data.info(sym))
                    if np.isfinite(cost):
                        ss.portfolio.append({"symbol": sym, "shares": sh, "buy_price": cost, "date": None})
                        added += 1
                ss.pop("shot_rows", None)
                ui.save_state()
                st.toast(f"Added {added} position{'s' if added != 1 else ''}.")
                st.rerun()

ui.alerts_box()

if not ss.portfolio:
    st.info("Add your first position to see live P/L, risk analytics and optimised allocations.")
    st.stop()

# ---- Holdings -----------------------------------------------------------------------------
lots = pd.DataFrame(ss.portfolio)
lots["cost"] = lots["shares"] * lots["buy_price"]
pos = lots.groupby("symbol").agg(shares=("shares", "sum"), cost=("cost", "sum"))
pos["avg_cost"] = pos["cost"] / pos["shares"]
syms = tuple(pos.index)

with st.spinner("Pricing holdings…"):
    px = data.download_prices(syms + ("SPY",), period="3y")

last = px.ffill().iloc[-1] if not px.empty else pd.Series(dtype=float)
prev = px.ffill().iloc[-2] if len(px) > 1 else last
pos["price"] = [last.get(s, np.nan) if np.isfinite(last.get(s, np.nan)) else data.price_of(data.info(s)) for s in pos.index]
pos["value"] = pos["shares"] * pos["price"]
pos["pnl"] = pos["value"] - pos["cost"]
pos["pnl_pct"] = pos["pnl"] / pos["cost"]
pos["day_pnl"] = pos["shares"] * (pos["price"] - prev.reindex(pos.index))
pos["weight"] = pos["value"] / pos["value"].sum()

tv, tc = pos["value"].sum(), pos["cost"].sum()
day = pos["day_pnl"].sum()
ui.metrics([
    {"label": "Market value", "value": ui.fmt_money(tv)},
    {"label": "Total gain", "value": ui.fmt_money(tv - tc), "delta": ui.fmt_pct((tv - tc) / tc, 2, True) if tc else None},
    {"label": "Today", "value": ui.fmt_money(day), "delta": ui.fmt_pct(day / (tv - day), 2, True) if tv != day else None},
    {"label": "Positions", "value": str(len(pos))},
], key="pf")

# ---- Threat level ---------------------------------------------------------------------------
infos = data.infos(syms)
vix_h = data.history("^VIX", "1y")
th = threat.assess(px, pos["weight"], infos.get("sector"), threat.next_earnings(infos),
                   float(vix_h["Close"].iloc[-1]) if not vix_h.empty else np.nan)
ui.threat_banner(th)

st.dataframe(pos[["shares", "avg_cost", "price", "value", "weight", "pnl", "pnl_pct", "day_pnl"]], width="stretch",
             column_config={"shares": st.column_config.NumberColumn("Shares", format="%.4g"),
                            "avg_cost": st.column_config.NumberColumn("Avg cost", format="$%.2f"),
                            "price": st.column_config.NumberColumn("Price", format="$%.2f"),
                            "value": st.column_config.NumberColumn("Value", format="$%.2f"),
                            "weight": st.column_config.ProgressColumn("Weight", min_value=0, max_value=1, format="percent"),
                            "pnl": st.column_config.NumberColumn("Gain", format="$%.2f"),
                            "pnl_pct": st.column_config.NumberColumn("Gain %", format="percent"),
                            "day_pnl": st.column_config.NumberColumn("Today", format="$%.2f")})

with st.expander("Edit or remove purchases"):
    edited = st.data_editor(pd.DataFrame(ss.portfolio), num_rows="dynamic", width="stretch", key="lots_editor")
    if st.button("Save changes"):
        ss.portfolio = [r for r in edited.to_dict("records") if r.get("symbol") and r.get("shares")]
        ui.save_state()
        st.rerun()

tabs = st.tabs(["Allocation", "Risk", "Optimizer", "Watchlist"])

with tabs[0]:
    l, r = st.columns(2)
    fig = go.Figure(go.Pie(labels=pos.index, values=pos["value"], hole=0.55, textinfo="label+percent"))
    fig.update_layout(title="By holding", showlegend=False)
    with l:
        ui.plotly(fig, 380)
    sec = infos.get("sector", pd.Series(index=infos.index, dtype=object)).fillna("Other / ETF")
    by_sec = pos["value"].groupby(sec.reindex(pos.index).fillna("Other / ETF")).sum()
    fig = go.Figure(go.Pie(labels=by_sec.index, values=by_sec.values, hole=0.55, textinfo="label+percent"))
    fig.update_layout(title="By sector", showlegend=False)
    with r:
        ui.plotly(fig, 380)
    hhi = float((pos["weight"] ** 2).sum())
    st.caption(f"Effective number of positions: **{1 / hhi:.1f}** (1/HHI). Largest position: "
               f"**{pos['weight'].idxmax()}** at {pos['weight'].max():.0%}.")

rets = px.pct_change(fill_method=None).dropna(how="all")
held = [s for s in syms if s in rets and rets[s].notna().sum() > 120]

with tabs[1]:
    if len(held) < 1 or "SPY" not in rets:
        st.info("Not enough price history to compute risk analytics.")
    else:
        window = st.segmented_control("Lookback", ["1Y", "3Y"], default="1Y", key="risk_lb", persist_state="session")
        n = 252 if window == "1Y" else 756
        R = rets[held].iloc[-n:].fillna(0)
        w = pos["weight"].reindex(held).fillna(0)
        w = w / w.sum()
        port = R @ w
        spy = rets["SPY"].iloc[-n:]
        rf = data.risk_free_rate()
        s_p, s_b = risk.summary(port, spy, rf), risk.summary(spy, rf=rf)
        st.caption("Current weights applied historically (a 'what if I had held this mix' view).")
        rows = ["CAGR", "Volatility", "Sharpe", "Max Drawdown", "Beta"]
        tbl = pd.DataFrame({"Portfolio": [s_p.get(k) for k in rows], "S&P 500 (SPY)": [s_b.get(k) for k in rows]}, index=rows)
        l, r = st.columns([1, 2])
        with l:
            ratio_rows = {"Sharpe", "Sortino", "Beta", "Information Ratio"}
            nice = {"CAGR": "Return per year", "Max Drawdown": "Worst drop", "Alpha (ann.)": "Alpha per year",
                    "VaR 95% (1d)": "Bad day (1 in 20)", "CVaR 95% (1d)": "Avg of worst 5% days"}
            fmt = lambda k, v: "—" if v is None or not np.isfinite(v) else (f"{v:.2f}" if k in ratio_rows else f"{v:.1%}")
            st.dataframe(pd.DataFrame({c: [fmt(k, tbl.loc[k, c]) for k in tbl.index] for c in tbl.columns},
                                      index=[nice.get(k, k) for k in tbl.index]), width="stretch")
            var_d = s_p["CVaR 95% (1d)"] * tv
            ui.metrics([
                {"label": "Loss on a bad day", "value": ui.fmt_money(var_d),
                 "help": "Average loss on the worst 5% of days, at today's portfolio value."},
                {"label": "If the S&P 500 falls 10%", "value": ui.fmt_money(-0.10 * s_p.get("Beta", 1) * tv),
                 "help": "What your portfolio would move, based on its beta to the market."},
            ], key="pfr", cols=2)
        warn = portfolio.exposure_warnings(pos["weight"], infos.get("sector", pd.Series(dtype=object)),
                                           R.corr() if len(held) > 2 else None, s_p.get("Beta", np.nan))
        for wmsg in warn:
            st.warning(wmsg, icon=":material/warning:")
        st.subheader("Stress test", help="Today's mix replayed through the three big falls of the last 20 years.")
        long = {s_: data.history(s_, "max")["Close"] for s_ in held}
        for s_, c_ in long.items():
            if c_.index.tz is not None:
                long[s_] = c_.tz_localize(None)
        spy_l = data.history("SPY", "max")["Close"]
        spy_l = spy_l.tz_localize(None) if spy_l.index.tz is not None else spy_l
        betas = pd.Series({s_: risk.summary(R[s_], spy, rf).get("Beta", 1.0) for s_ in held})
        stt = portfolio.stress_test(w, long, spy_l, betas)
        if not stt.empty:
            stt["In dollars today"] = stt["Your mix"] * tv
            st.dataframe(stt, hide_index=True, width="stretch", column_config={
                "Your mix": st.column_config.NumberColumn(format="percent"),
                "S&P 500": st.column_config.NumberColumn(format="percent"),
                "In dollars today": st.column_config.NumberColumn(format="dollar")})
            st.caption("Each holding's real return over the fall when it traded then; newer stocks use their beta "
                       "times the S&P 500's fall.")
        with r:
            eq = pd.DataFrame({"Portfolio": (1 + port).cumprod(), "S&P 500": (1 + spy).cumprod()})
            fig = go.Figure([go.Scatter(x=eq.index, y=eq["Portfolio"], name="Your mix", line=dict(color=ui.GREEN, width=2)),
                             go.Scatter(x=eq.index, y=eq["S&P 500"], name="S&P 500", line=dict(color=ui.MUTED, width=1.4))])
            fig.update_layout(title="Growth of $1")
            ui.plotly(fig, 300)
            dd = risk.drawdown_series(port)
            fig = go.Figure(go.Scatter(x=dd.index, y=dd * 100, fill="tozeroy", line=dict(color=ui.RED, width=1),
                                       fillcolor="rgba(255,92,122,0.18)"))
            fig.update_layout(title="Drop from peak (%)")
            ui.plotly(fig, 240)
        if len(held) > 1:
            l, r = st.columns(2)
            corr = R.corr()
            fig = go.Figure(go.Heatmap(z=corr.values, x=corr.columns, y=corr.index, zmin=-1, zmax=1, colorscale=ui.DIVERGING,
                                       text=np.round(corr.values, 2), texttemplate="%{text}"))
            fig.update_layout(title="How closely your holdings move together")
            with l:
                ui.plotly(fig, 420)
            cov = portfolio.shrunk_covariance(R)
            rc = risk.risk_contributions(w.values, cov.values)
            fig = go.Figure([go.Bar(x=held, y=w.values * 100, name="Share of money %", marker_color=ui.BLUE),
                             go.Bar(x=held, y=rc * 100, name="Share of risk %", marker_color=ui.ORANGE)])
            fig.update_layout(title="Where your risk actually comes from", barmode="group")
            with r:
                ui.plotly(fig, 420)

with tabs[2]:
    if len(held) < 2:
        st.info("Add at least two holdings with a year of history to run the optimiser.")
    else:
        cap = st.slider("Max weight per holding", 0.1, 1.0, 0.35, 0.05, key="pf_cap", persist_state="session")
        R = rets[held].iloc[-756:].dropna()
        cur = pos["value"].reindex(held)
        w_tbl, stats, mu, cov = portfolio.compare_allocations(R, cur, rf=data.risk_free_rate(), max_weight=cap)
        l, r = st.columns([3, 2])
        with l:
            st.dataframe(w_tbl, width="stretch", column_config={c: st.column_config.NumberColumn(format="percent") for c in w_tbl})
            st.dataframe(stats.T, width="stretch", column_config={
                "Exp. return": st.column_config.NumberColumn(format="percent"),
                "Volatility": st.column_config.NumberColumn(format="percent"),
                "Sharpe": st.column_config.NumberColumn(format="%.2f"),
                "Effective N": st.column_config.NumberColumn(format="%.1f")})
        with r:
            fr = portfolio.efficient_frontier(mu, cov, max_weight=cap)
            fig = go.Figure(go.Scatter(x=fr["volatility"] * 100, y=fr["return"] * 100, mode="lines", name="Efficient frontier"))
            for name in stats.columns:
                fig.add_trace(go.Scatter(x=[stats.loc["Volatility", name] * 100], y=[stats.loc["Exp. return", name] * 100],
                                         mode="markers+text", text=[name], textposition="top center", name=name,
                                         marker=dict(size=11)))
            fig.update_layout(title="Risk / return (ex-ante)", xaxis_title="Volatility %", yaxis_title="Expected return %",
                              showlegend=False)
            ui.plotly(fig, 420)
        method = st.selectbox("Rebalance to", [c for c in w_tbl.columns if c != "Current"], index=1, key="pf_method",
                              persist_state="session")
        trades = pd.DataFrame({"Target weight": w_tbl[method], "Current weight": w_tbl.get("Current")})
        trades["Target $"] = trades["Target weight"] * cur.sum()
        trades["Trade $"] = trades["Target $"] - cur
        trades["Trade shares"] = trades["Trade $"] / pos["price"].reindex(held)
        st.dataframe(trades, width="stretch", column_config={
            "Target weight": st.column_config.NumberColumn(format="percent"),
            "Current weight": st.column_config.NumberColumn(format="percent"),
            "Target $": st.column_config.NumberColumn(format="$%.0f"),
            "Trade $": st.column_config.NumberColumn(format="$%.0f"),
            "Trade shares": st.column_config.NumberColumn(format="%.2f")})
        st.caption("Expected returns blend historical means with CAPM equilibrium returns; covariance uses Ledoit-Wolf shrinkage. "
                   "HRP and risk parity don't need return forecasts at all, which makes them the most robust choices.")

with tabs[3]:
    wl = ss.watchlist
    c = st.columns([3, 1], vertical_alignment="bottom")
    add = c[0].text_input("Add a ticker to your watchlist", placeholder="e.g. NVDA").strip().upper()
    if c[1].button("Add", width="stretch") and add and add not in wl:
        wl.append(add)
        ui.save_state()
        st.rerun()
    if not wl:
        st.caption("Your watchlist is empty. Stocks you add here also appear on the Market Dashboard.")
    else:
        wpx = data.download_prices(tuple(wl), period="3mo")
        rows = []
        for s_ in wl:
            col = wpx[s_].dropna() if s_ in wpx else pd.Series(dtype=float)
            rows.append({"Ticker": s_, "Price": col.iloc[-1] if len(col) else np.nan,
                         "Today": col.iloc[-1] / col.iloc[-2] - 1 if len(col) > 1 else np.nan,
                         "1 month": col.iloc[-1] / col.iloc[-22] - 1 if len(col) > 22 else np.nan,
                         "Trend": col.tolist()[-63:]})
        st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch", column_config={
            "Price": st.column_config.NumberColumn(format="$%.2f"),
            "Today": st.column_config.NumberColumn(format="percent"), "1 month": st.column_config.NumberColumn(format="percent"),
            "Trend": st.column_config.LineChartColumn("3 months")})
        c = st.columns([3, 1], vertical_alignment="bottom")
        rm = c[0].selectbox("Remove a ticker", wl, index=None, placeholder="Pick a ticker to remove")
        if c[1].button("Remove", width="stretch", disabled=rm is None):
            wl.remove(rm)
            ui.save_state()
            st.rerun()

ui.disclaimer()
