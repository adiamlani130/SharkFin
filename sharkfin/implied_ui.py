"""Research page "Options odds" tab: what a stock's option prices imply about where it ends up, its implied-volatility
surface, and the SPY / QQQ fear map (the surface replayed week by week since 2024)."""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from sharkfin import implied, ui
from sharkfin.data import ttl_cache

FEAR_DIR = Path(__file__).with_name("research_data") / "fear_map"

HOW_TO_READ = (
    "Every option has a price. Run the Black-Scholes formula backwards and each price says how much the stock is "
    "expected to swing (its implied volatility). Line those up across every strike and expiry and you get the surface. "
    "The way call prices bend across strikes then gives a full probability curve for the price on each expiry date "
    "(the Breeden-Litzenberger result: the curvature of call prices is the probability density). "
    "These are the odds that option prices imply, not a forecast. They include what buyers pay for crash insurance, "
    "so over long histories the downside odds tend to run a little higher than how often drops really happen. Out "
    "past the last traded strike the curve is extended smoothly, so the very far tails are rougher.")

SURFACE_NOTE = (
    "Left to right: strike as a share of today's price (below 1.0 = downside puts, above = upside calls). Front to "
    "back: days to expiry. Height: implied volatility. Two shapes tell the story. Skew: the surface rises to the left "
    "because crash insurance costs more than upside bets. Term structure: when short-dated options sit higher than "
    "long-dated ones, the market expects trouble soon (before earnings, or in a panic). Blank cells had no quotes.")

FEAR_NOTE = (
    "The same surface for the S&P 500 (SPY) or the Nasdaq-100 (QQQ), rebuilt from that week's real option trades and "
    "played forward one week per frame. Calm markets give a low, gently tilted sheet. In a panic the whole sheet "
    "jumps up, the front edge (short expiries) shoots above the back, and the left side (downside puts) steepens.")


@ttl_cache(1800)
def _surface(symbol: str, spot_key: float, r: float) -> implied.Surface | None:
    return implied.live_surface(symbol, spot_key, r)


def surface_for(symbol: str, spot: float, r: float) -> implied.Surface | None:
    # Cache by the price to 3 significant figures, so small ticks don't refetch the whole chain.
    key = float(f"{spot:.3g}") if spot > 0 else spot
    s = _surface(symbol, key, round(r if np.isfinite(r) else 0.04, 3))
    if s is not None and key != spot:
        s.spot = spot
    return s


def _expiry_label(row) -> str:
    return f"{pd.Timestamp(row['expiry']):%b %-d, %Y} ({int(row['days'])} days)"


def density_chart(sm: implied.Smile, spot: float, symbol: str) -> go.Figure:
    d = implied.distribution(sm)
    lo, hi = d.quantile(0.002), d.quantile(0.998)
    keep = (d.K >= lo) & (d.K <= hi)
    K, pdf = d.K[keep], d.pdf[keep] * spot / 100  # chance per 1% of today's price
    fig = go.Figure()
    for mask, fill, name in ((K <= spot * 0.8, "rgba(255,92,122,0.35)", "Down 20%+"),
                             (K >= spot * 1.2, "rgba(45,212,163,0.35)", "Up 20%+")):
        if mask.any():
            fig.add_trace(go.Scatter(x=K[mask], y=pdf[mask], fill="tozeroy", mode="none", name=name, fillcolor=fill,
                                     hoverinfo="skip"))
    fig.add_trace(go.Scatter(x=K, y=pdf, mode="lines", line=dict(color=ui.BLUE, width=2.4), name="Implied odds",
                             hovertemplate="$%{x:,.0f}: %{y:.2%} per 1% of price<extra></extra>"))
    a, b = d.quantile(0.16), d.quantile(0.84)
    fig.add_vrect(x0=a, x1=b, fillcolor="rgba(139,149,167,0.12)", line_width=0)
    fig.add_vline(x=spot, line=dict(color=ui.MUTED, dash="dot"), annotation_text=f"today ${spot:,.0f}",
                  annotation_position="bottom right", annotation_font_size=11)
    fig.update_layout(height=340, showlegend=True, yaxis=dict(tickformat=".1%", title="Chance per 1% of price"),
                      xaxis=dict(tickprefix="$", title=f"{symbol} price on {sm.expiry:%b %-d, %Y}"),
                      margin=dict(l=10, r=10, t=40, b=10),
                      title=f"Shaded band: the middle two-thirds of outcomes (${a:,.0f} to ${b:,.0f})")
    return fig


def surface_chart(grid: pd.DataFrame, title: str = "", zmax: float | None = None) -> go.Figure:
    fig = go.Figure(go.Surface(x=grid.columns.values, y=grid.index.values, z=grid.values * 100, colorscale=_SCALE,
                               cmin=None if zmax is None else 5, cmax=zmax, connectgaps=False,
                               colorbar=dict(title="IV %", thickness=12, len=0.6),
                               hovertemplate="strike %{x:.2f}x price · %{y} days · IV %{z:.1f}%<extra></extra>"))
    fig.update_layout(height=520, title=title, margin=dict(l=0, r=0, t=40, b=0), scene=_scene(zmax))
    return fig


def live_grid(s: implied.Surface) -> pd.DataFrame:
    """A regular grid for the 3D chart: strikes 75% to 125% of the price, from the first expiry at least 10 days
    out to the last, on days spaced evenly in square-root time (more detail at the short end, where it changes)."""
    first = next((x.days for x in s.smiles if x.days >= 10), s.smiles[0].days)
    days = sorted({int(round(v * v)) for v in np.linspace(np.sqrt(first), np.sqrt(s.smiles[-1].days), 24)})
    return s.regular_grid(np.linspace(0.75, 1.25, 41), days)


_SCALE = [[0, "#4ea8ff"], [0.35, "#a78bfa"], [0.7, "#f5a524"], [1, "#ff5c7a"]]


def _scene(zmax=None) -> dict:
    ax = dict(gridcolor="#2a3442", backgroundcolor="rgba(0,0,0,0)", showbackground=False)
    return dict(xaxis=dict(title="Strike / price", **ax), yaxis=dict(title="Days to expiry", **ax),
                zaxis=dict(title="Implied vol %", range=[0, zmax] if zmax else None, **ax),
                camera=dict(eye=dict(x=0.7, y=-1.95, z=0.85)), aspectmode="manual", aspectratio=dict(x=1.2, y=1.2, z=0.7))


def render_odds(symbol: str, spot: float, rf: float) -> None:
    st.subheader("What the options market is pricing")
    ui.note(HOW_TO_READ)
    with st.spinner(f"Reading {symbol}'s option chain…"):
        s = surface_for(symbol, spot, rf)
    if s is None or not s.smiles:
        st.info(f"No usable option prices for {symbol} right now (it may have no listed options, or the quote feed is "
                "down). Try again in a few minutes.")
        return
    odds = s.odds()
    labels = [_expiry_label(r) for _, r in odds.iterrows()]
    default = labels[int(np.argmin(np.abs(odds["days"].values - 90)))]
    pick = st.selectbox("Expiry", labels, index=labels.index(default), key=f"io_exp_{symbol}")
    i = labels.index(pick)
    row, sm = odds.iloc[i].to_dict(), s.smiles[i]
    st.markdown(implied.headline(row, spot, symbol).replace("$", "\\$"))
    ui.metrics([
        {"label": "Down 20% or more", "value": ui.fmt_pct(row["p-20"], 0),
         "help": f"Chance the price ends below ${spot * 0.8:,.2f} on this expiry, as option prices imply."},
        {"label": "Down 10% or more", "value": ui.fmt_pct(row["p-10"], 0), "help": f"Below ${spot * 0.9:,.2f}."},
        {"label": "Ends higher", "value": ui.fmt_pct(row["p_up"], 0),
         "help": "Chance it ends above today's price. Often a bit over 50%: the odds carry interest and the "
                 "skew, which makes small gains more likely and big drops bigger."},
        {"label": "Up 10% or more", "value": ui.fmt_pct(row["p+10"], 0), "help": f"Above ${spot * 1.1:,.2f}."},
        {"label": "Up 20% or more", "value": ui.fmt_pct(row["p+20"], 0), "help": f"Above ${spot * 1.2:,.2f}."},
        {"label": "Typical move", "value": f"±{row['move']:.1%}",
         "help": "Average size of the move from today's price by this expiry, up or down."},
    ], key=f"io_odds_{symbol}")
    ui.plotly(density_chart(sm, spot, symbol), key=f"io_pdf_{symbol}")

    with st.expander("Odds for every expiry"):
        t = pd.DataFrame({
            "Expiry": [pd.Timestamp(e).date() for e in odds["expiry"]], "Days": odds["days"].astype(int),
            "Implied vol": odds["atm_iv"], "Down 20%+": odds["p-20"], "Down 10%+": odds["p-10"],
            "Up 10%+": odds["p+10"], "Up 20%+": odds["p+20"], "Low (16%)": odds["lo68"], "High (84%)": odds["hi68"]})
        pct = st.column_config.NumberColumn(format="percent")
        st.dataframe(t, hide_index=True, width="stretch", column_config={
            **{c: pct for c in ("Implied vol", "Down 20%+", "Down 10%+", "Up 10%+", "Up 20%+")},
            "Low (16%)": st.column_config.NumberColumn(format="$%.2f"), "High (84%)": st.column_config.NumberColumn(format="$%.2f")})
        st.caption(f"Low and high: a one-in-six chance of ending below / above. Source: {s.source} option quotes "
                   f"(bid/ask midpoint), {sum(x.n for x in s.smiles)} quotes across {len(s.smiles)} expiries, each "
                   f"expiry's smile fitted with SVI (average miss "
                   f"{np.mean([x.rmse for x in s.smiles]) * 100:.1f} vol points).")

    st.subheader("Implied volatility surface")
    ui.note(SURFACE_NOTE)
    ui.plotly(surface_chart(live_grid(s), f"{symbol} today"), key=f"io_surf_{symbol}")
    sk, near, far = s.skew(30), s.smiles[0], s.smiles[-1]
    ui.metrics([
        {"label": "Skew (1 month)", "value": f"{sk * 100:+.1f} pts" if np.isfinite(sk) else None,
         "help": "Implied vol of a strike 10% below the price minus one 10% above, about a month out. Positive means "
                 "crash insurance costs more than upside bets; the bigger, the more the market fears a drop."},
        {"label": f"Implied vol, {near.days} days", "value": ui.fmt_pct(near.atm_iv(), 0)},
        {"label": f"Implied vol, {far.days} days", "value": ui.fmt_pct(far.atm_iv(), 0),
         "help": "When short-dated vol sits above long-dated (an inverted curve), the market expects a rough patch soon."},
    ], key=f"io_surfm_{symbol}")


# ------------------------------------------------------------------------------------------------- fear map
@st.cache_data(show_spinner=False)
def _fear_files(mtime: float):
    g = pd.read_csv(FEAR_DIR / "surface.csv.gz", parse_dates=["date"])
    d = pd.read_csv(FEAR_DIR / "daily.csv", parse_dates=["date"])
    c = pd.read_csv(FEAR_DIR / "odds_check.csv", parse_dates=["date", "expiry"])
    return g, d, c


def fear_data():
    f = FEAR_DIR / "surface.csv.gz"
    return _fear_files(f.stat().st_mtime) if f.exists() else None


def fear_animation(g: pd.DataFrame, symbol: str) -> go.Figure:
    x = g[g["symbol"] == symbol]
    dates = sorted(x["date"].unique())
    zmax = float(np.ceil(x["iv"].max() * 100 / 5) * 5)  # fixed axis across frames, so panics visibly rise

    def grid(d):
        p = x[x["date"] == d].pivot(index="days", columns="moneyness", values="iv")
        return p

    first = grid(dates[-1])
    fig = surface_chart(first, "", zmax)
    fig.data[0].update(cmin=5, cmax=zmax)
    fig.frames = [go.Frame(data=[go.Surface(z=grid(d).values * 100, x=first.columns.values, y=first.index.values)],
                           name=pd.Timestamp(d).strftime("%Y-%m-%d"),
                           layout=go.Layout(title=f"{symbol} · week of {pd.Timestamp(d):%b %-d, %Y}")) for d in dates]
    names = [pd.Timestamp(d).strftime("%Y-%m-%d") for d in dates]
    steps = [dict(method="animate", label=pd.Timestamp(d).strftime("%b %y") if i % 8 == 0 else "",
                  args=[[pd.Timestamp(d).strftime("%Y-%m-%d")],
                        dict(mode="immediate", frame=dict(duration=0, redraw=True), transition=dict(duration=0))])
             for i, d in enumerate(dates)]
    fig.update_layout(
        title=f"{symbol} · week of {pd.Timestamp(dates[-1]):%b %-d, %Y}", height=600,
        updatemenus=[dict(type="buttons", direction="left", showactive=False, x=0, y=0, xanchor="left", yanchor="top", pad=dict(t=40),
                          bgcolor=ui.PANEL, bordercolor=ui.BORDER, font=dict(color="#c9d1dc", size=12),
                          buttons=[dict(label="▶ Play from 2024", method="animate",
                                        args=[names, dict(frame=dict(duration=160, redraw=True), mode="immediate",
                                                          transition=dict(duration=0))]),
                                   dict(label="❚❚ Pause", method="animate",
                                        args=[[None], dict(mode="immediate", frame=dict(duration=0, redraw=False))])])],
        sliders=[dict(active=len(steps) - 1, steps=steps, x=0.24, len=0.76, y=0, yanchor="top", pad=dict(t=30),
                      currentvalue=dict(visible=False), tickcolor="#5b6574", font=dict(size=10))])
    return fig


def panics(d: pd.DataFrame, n: int = 3) -> pd.DataFrame:
    """The ``n`` highest 30-day implied-vol readings, at least two months apart."""
    out = []
    for _, r in d.sort_values("atm30", ascending=False).iterrows():
        if all(abs((r["date"] - o["date"]).days) > 60 for o in out):
            out.append(r)
        if len(out) == n:
            break
    return pd.DataFrame(out)


def history_chart(d: pd.DataFrame, symbol: str) -> go.Figure:
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=d["date"], y=d["atm30"] * 100, name="1-month implied vol", line=dict(color=ui.ORANGE, width=2)))
    fig.add_trace(go.Scatter(x=d["date"], y=d["skew"] * 100, name="Skew (90% minus 110% strike)",
                             line=dict(color=ui.PURPLE, width=1.6)))
    fig.add_trace(go.Scatter(x=d["date"], y=d["term"] * 100, name="1-month minus 3-month vol",
                             line=dict(color=ui.BLUE, width=1.2, dash="dot")))
    fig.add_hline(y=0, line=dict(color=ui.MUTED, width=1))
    for _, r in panics(d).iterrows():
        fig.add_annotation(x=r["date"], y=r["atm30"] * 100, text=f"{r['date']:%b %-d, %Y}", showarrow=True,
                           arrowhead=0, ay=-26, font=dict(size=11))
    fig.update_layout(height=340, yaxis=dict(title="Vol points"), margin=dict(l=10, r=10, t=30, b=10),
                      title=f"{symbol}: fear level, crash-insurance premium and curve, daily")
    return fig


def odds_check_text(c: pd.DataFrame, symbol: str) -> str:
    """Implied odds against what happened: one reading per monthly expiry (the day closest to a month before it), so
    the outcomes don't overlap."""
    x = c[c["symbol"] == symbol]
    if x.empty:
        return ""
    x = x.loc[(x["days"] - 30).abs().groupby(x["expiry"]).idxmin()]
    if len(x) < 10:
        return ""
    dn, up = (x["ret"] <= -0.05).mean(), (x["ret"] >= 0.05).mean()
    return (f"**Did the odds hold up?** On {len(x)} monthly expiries since {x['date'].min():%b %Y}, a month out, "
            f"options put the chance of a 5%+ drop by expiry at {x['p_down5'].mean():.0%} on average; it happened "
            f"{dn:.0%} of the time ({int((x['ret'] <= -0.05).sum())} times). A 5%+ gain was priced at "
            f"{x['p_up5'].mean():.0%} and happened {up:.0%}. {len(x)} months is a small sample, so read this as "
            f"\"in the right ballpark\", not as proof either way.")


def render_fear_map() -> None:
    st.subheader("Fear map: the market's surface since 2024")
    ui.note(FEAR_NOTE)
    fd = fear_data()
    if fd is None:
        st.info("The fear map's data isn't built yet (python -m research.fear_map_build).")
        return
    g, d, c = fd
    sym = st.segmented_control("Index", ["SPY", "QQQ"], default="SPY", key="io_fear_sym", persist_state="session",
                               label_visibility="collapsed") or "SPY"
    ui.plotly(fear_animation(g, sym), key=f"io_fear_{sym}")
    dd = d[d["symbol"] == sym]
    ui.plotly(history_chart(dd, sym), key=f"io_fear_hist_{sym}")
    txt = odds_check_text(c, sym)
    if txt:
        st.markdown(txt)
    st.caption(f"Built from real {sym} option trades (Alpaca/OPRA daily bars, monthly expiries, strikes 70% to 125% of "
               f"the price), {dd['date'].min():%b %-d, %Y} to {dd['date'].max():%b %-d, %Y}. Trades have no bid/ask, so "
               "a stale last trade adds some noise. Weekly frames; the line chart is daily.")
