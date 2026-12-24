"""Today's readings for the three playbook strategies, shared by the Strategy Playbook, Top Performers, Research and
the Market Dashboard. Everything here is cached in the data layer, so pages can call it freely."""

from __future__ import annotations

import threading
import time

import numpy as np
import pandas as pd

from . import breakout_rider, data, day_night, leader_dip

SECTOR_ETFS = tuple(data.SECTOR_ETFS.values())
# Index futures trade nearly around the clock, so their move since the last settlement is the pre-market / overnight mood.
FUTURES = {"S&P 500 futures": "ES=F", "Nasdaq futures": "NQ=F"}
OVERVIEW = tuple(data.MARKET_TICKERS.values()) + SECTOR_ETFS + tuple(FUTURES.values())
HEADLINES = "stock market economy Fed earnings"
# The biggest US companies: Wall Street's view of them is most of Wall Street's view of the index.
MEGA_CAPS = ("NVDA", "MSFT", "AAPL", "GOOGL", "AMZN", "META", "AVGO", "TSLA", "BRK-B", "JPM", "LLY", "WMT", "V",
             "ORCL", "MA", "XOM", "NFLX", "COST", "JNJ", "PLTR", "HD", "ABBV", "BAC", "PG", "AMD", "UNH", "KO", "GE",
             "CSCO", "MU")
WARM_EVERY = 600  # seconds between background refreshes while someone is using the app
_warmed = 0.0
_stocks_warmed: dict = {}


def warm() -> None:
    """Start fetching what most pages share (index and sector prices, the S&P 500 panel, the biggest stocks' company
    data) in the background. Called on every page run and does nothing within ``WARM_EVERY`` of the last time, so the
    data is usually there before the visitor leaves the Welcome page and stays fresh while the app is in use. A page
    that needs one of these sooner joins the download already running (see ``data.ttl_cache``)."""
    global _warmed
    if time.time() - _warmed < WARM_EVERY:
        return
    _warmed = time.time()
    threading.Thread(target=_warm, daemon=True, name="sharkfin-warm").start()


def _warm() -> None:
    data.prefetch([(data.download_prices, (OVERVIEW,), {"period": "1y"}), (data.news, (HEADLINES,)), (market_inputs, ()),
                   (sp500_close, ()), (data.infos, (MEGA_CAPS,))])
    # Today's strategy signals (the Dashboard's watchlist and the Playbook read them); slower, so after the rest.
    data.prefetch([(leader_dip_today, ()), (breakout_today, ())], workers=2)


def watch_signals(symbols) -> dict | None:
    """{symbol: "Dive Zone buy" / "Breakout Rider buy" / exit readings} from today's saved scans, or None while those
    scans haven't finished (they start in the background; this never waits for them)."""
    if not (leader_dip_today.cached() and breakout_today.cached()):
        threading.Thread(target=lambda: data.prefetch([(leader_dip_today, ()), (breakout_today, ())], workers=2),
                         daemon=True, name="sharkfin-signals").start()
        return None
    ld, br = leader_dip_today(), breakout_today()
    out = {}
    for s in symbols:
        tags = []
        if len(ld) and s in ld.index:
            if bool(ld.at[s, "Signal"]):
                tags.append("Dive Zone buy")
            elif "Sell signal" in ld and bool(ld.at[s, "Sell signal"]):
                tags.append("Dive Zone exit")
        if len(br) and s in br.index:
            if bool(br.at[s, "Signal"]):
                tags.append("Breakout buy")
            elif "Trend intact" in br and not bool(br.at[s, "Trend intact"]):
                tags.append("Breakout trend broke")
        out[s] = ", ".join(tags)
    return out


def warm_stock(symbol: str) -> None:
    """Start fetching a stock's peers, their earnings and its news in the background (Research's slower sections)."""
    def run():
        inf = data.info(symbol)
        name = inf.get("longName") or inf.get("shortName") or symbol
        data.prefetch([(data.news, (f"{name} {symbol}",), {"symbol": symbol}), (_warm_peers, (symbol, inf))])

    if time.time() - _stocks_warmed.get(symbol, 0) > WARM_EVERY:
        _stocks_warmed[symbol] = time.time()
        threading.Thread(target=run, daemon=True, name="sharkfin-warm-stock").start()


def _warm_peers(symbol: str, inf: dict) -> None:
    peers = tuple(data.peers_for(symbol, inf))
    if peers:
        data.prefetch([(data.infos, (peers,)), (data.earnings_histories, ((symbol, *peers),))])


def sp500_close() -> pd.DataFrame:
    """Two years of closes for the S&P 500."""
    return data.download_prices(tuple(data.universe("S&P 500")), period="2y")


@data.ttl_cache(900)
def market_inputs(period: str = "2y") -> dict:
    """SPY, QQQ and VIX closes and the sector ETFs, the inputs every switch needs (plus SPY's opens, which the
    Dive Zone backtest uses to account for idle cash parked in SPY)."""
    spy = data.market_history(period)
    qqq = data.history("QQQ", period)
    vix = data.history("^VIX", period)
    etf = data.download_prices(SECTOR_ETFS, period=period)
    return {"spy": spy["Close"] if not spy.empty else pd.Series(dtype=float),
            "spy_open": spy["Open"] if not spy.empty and "Open" in spy else pd.Series(dtype=float),
            "qqq": qqq["Close"] if not qqq.empty else pd.Series(dtype=float),
            "vix": vix["Close"] if not vix.empty else pd.Series(dtype=float), "etf": etf}


def sector_map() -> dict:
    """{ticker: sector ETF} for S&P 500 members."""
    tab = data.sp500_table()
    if "Sector" not in tab:
        return {}
    return {s: leader_dip.GICS_ETF.get(sec) for s, sec in zip(tab["Symbol"], tab["Sector"]) if leader_dip.GICS_ETF.get(sec)}


def switches() -> dict:
    """Today's on/off state of each strategy's market switch."""
    m = market_inputs()
    out = {}
    if len(m["spy"]) > leader_dip.TREND_DAYS:
        on = leader_dip.market_on(m["spy"], m["vix"] if len(m["vix"]) else None)
        reg = leader_dip.regime(m["spy"], m["vix"] if len(m["vix"]) else None)
        out["leader_dip"] = {"on": bool(on.iloc[-1]), "gap": reg.get("gap200"), "vix": reg.get("vix"),
                             "panic": reg.get("panic"), "idle": reg.get("idle_cash")}
    if len(m["qqq"]) > 60:
        q = m["qqq"].astype(float)
        f, s = q.ewm(span=breakout_rider.FAST, adjust=False).mean(), q.ewm(span=breakout_rider.SLOW, adjust=False).mean()
        out["breakout"] = {"on": bool(breakout_rider.qqq_gate(q).iloc[-1]), "gap": float(f.iloc[-1] / s.iloc[-1] - 1)}
    return out


def sp500_ohlcv(period: str = "2y") -> dict:
    return data.download_ohlcv(tuple(data.universe("S&P 500")), period=period)


def tech_ohlcv(period: str = "2y") -> dict:
    """Breakout Rider's stocks: cut from the S&P 500 panel when that covers them, else their own download."""
    names = breakout_rider.tech_universe(data.sp500_table())
    if set(names) <= set(data.universe("S&P 500")):
        frames = sp500_ohlcv(period)
        return {f: x[[s for s in names if s in x]] for f, x in frames.items()}
    return data.download_ohlcv(tuple(names), period=period)


def sector_ret3(ohlc: dict, period: str = "2y") -> pd.DataFrame | None:
    m = market_inputs(period)
    c = ohlc.get("Close", pd.DataFrame())
    return leader_dip.sector_returns(c.index, c.columns, sector_map(), m["etf"]) if not c.empty else None


def dive_zone_latest(ohlc: dict, ref: pd.Series | None = None) -> pd.DataFrame:
    """``leader_dip.latest`` with every Dive Zone check: quality points and, for the stocks that signal, the
    no-recent-earnings-miss check (their earnings histories come from the data layer)."""
    m = market_inputs()
    c = ohlc["Close"]
    now = leader_dip.latest(c, ref, ohlc=ohlc, vix=m["vix"] if len(m["vix"]) else None, sector_ret3=sector_ret3(ohlc))
    sig = tuple(now.index[now["Signal"].astype(bool)])
    hist = data.earnings_histories(sig) if sig else {}
    return leader_dip.drop_recent_misses(now, hist, asof=c.index[-1])


def dive_zone_misses(symbols) -> pd.DataFrame:
    """Missed reports for backtests: the research file (S&P 500 members to Dec 18 2026) for the given symbols."""
    m = leader_dip.bundled_misses()
    return m[m["sym"].isin(set(symbols))] if len(m) else m


@data.ttl_cache(1800, disk=True)
def leader_dip_today() -> pd.DataFrame:
    """Every S&P 500 stock's Dive Zone reading at the last close (signals have Signal == True)."""
    ohlc = sp500_ohlcv()
    if "Close" not in ohlc or ohlc["Close"].shape[1] < 10:
        return pd.DataFrame()
    c = ohlc["Close"]
    ref = leader_dip.six_month_gain(c.ffill()).iloc[-1].dropna()
    return dive_zone_latest(ohlc, ref)


def dive_zone_walk_forward(years: int, cash: str, slots: int, cost_bps: float, rules: str = "plus",
                           universe: str = "S&P 500") -> dict:
    """Dive Zone's walk-forward test on fresh prices. The S&P 500 is traded point in time (everyone who was a member,
    while a member); other lists use today's names."""
    point_in_time = universe == "S&P 500"
    period = data.yahoo_period(years)
    start = pd.Timestamp.now().normalize() - pd.DateOffset(years=years)
    syms = tuple(data.sp500_ever(start) if point_in_time else data.universe(universe))
    ohlcv = data.last_years((data.point_in_time_ohlcv if point_in_time else data.download_ohlcv)(syms, period=period), years)
    if "Close" not in ohlcv or ohlcv["Close"].shape[1] < 10:
        raise ValueError("Couldn't download prices for the index right now.")
    m = market_inputs(period)
    if not len(m["spy"]):
        raise ValueError("Couldn't download SPY, which the market switch needs.")
    c = ohlcv["Close"]
    return leader_dip.walk_forward(ohlcv, m["spy"], cash=cash, tbill_yields=data.tbill_yields(period), slots=slots,
                                   cost_bps=cost_bps, rules=rules, vix=m["vix"] if len(m["vix"]) else None,
                                   sector_ret3=sector_ret3(ohlcv, period),
                                   members=data.sp500_members(c.index, c.columns) if point_in_time else None,
                                   misses=dive_zone_misses(c.columns),
                                   market_open=m["spy_open"] if len(m["spy_open"]) else None)


@data.ttl_cache(1800, disk=True)
def breakout_today() -> pd.DataFrame:
    """Every tech stock's Breakout Rider reading at the last close."""
    ohlc = tech_ohlcv()
    if "Close" not in ohlc or ohlc["Close"].shape[1] < 10:
        return pd.DataFrame()
    return breakout_rider.latest(ohlc, market_inputs()["qqq"])


@data.ttl_cache(3600)
def tech_gains() -> pd.Series:
    """Tech stocks' 6-month gains: the yardstick for Breakout Rider's strength rank."""
    ohlc = tech_ohlcv()
    if "Close" not in ohlc:
        return pd.Series(dtype=float)
    c = ohlc["Close"].astype(float)
    return (c / c.shift(breakout_rider.STRENGTH_DAYS) - 1).iloc[-1].dropna()


def day_night_today() -> dict:
    """Where TQQQ stands today for both legs, using the latest real-time trade when Alpaca keys are set."""
    bars = data.intraday_bars(day_night.SYMBOL, 35)
    if bars.empty:
        return {}
    lt = data.latest_trade(day_night.SYMBOL)
    out = day_night.today(bars, lt.get("price"), pd.Timestamp.now(tz="America/New_York"))
    if out:
        out["source"] = bars.attrs.get("source", "")
        out["live_time"] = lt.get("time")
    return out


def summary_rows(ld: pd.DataFrame | None, br: pd.DataFrame | None, dn: dict | None = None) -> list[dict]:
    """One status line per strategy for dashboards."""
    sw = switches()
    rows = []
    ldsw = sw.get("leader_dip", {})
    n_ld = int(ld["Signal"].sum()) if ld is not None and len(ld) else None
    rows.append({"Strategy": "Dive Zone", "Switch": ldsw.get("on"),
                 "Today": (f"{n_ld} signal{'s' if n_ld != 1 else ''}" if n_ld is not None else "Signals on the Strategy Playbook page"),
                 "Note": ("SPY above its 200-day" if ldsw.get("gap", np.nan) and ldsw.get("gap", 0) > 0 else
                          "VIX panic: buying allowed" if ldsw.get("panic") else "SPY below its 200-day: no new trades")
                 if ldsw else "market data unavailable"})
    brsw = sw.get("breakout", {})
    n_br = int(br["Signal"].sum()) if br is not None and len(br) else None
    rows.append({"Strategy": "Tech Breakout Rider", "Switch": brsw.get("on"),
                 "Today": (f"{n_br} signal{'s' if n_br != 1 else ''}" if n_br is not None else "Signals on the Strategy Playbook page"),
                 "Note": ("QQQ 21-day EMA above its 50-day" if brsw.get("on") else "QQQ 21-day EMA under its 50-day: no new trades")
                 if brsw else "QQQ data unavailable"})
    return rows
