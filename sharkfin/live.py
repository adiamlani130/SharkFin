"""Market inputs and background fetches shared by the Market Dashboard, Research and Strategy Lab (including the
Dive Zone comparison test). Everything here is cached in the data layer, so pages can call it freely."""

from __future__ import annotations

import threading
import time

import pandas as pd

from . import data, leader_dip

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
    """SPY, QQQ and VIX closes and the sector ETFs (plus SPY's opens, which the Dive Zone backtest uses to account for
    idle cash parked in SPY)."""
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


def sp500_ohlcv(period: str = "2y") -> dict:
    return data.download_ohlcv(tuple(data.universe("S&P 500")), period=period)


def sector_ret3(ohlc: dict, period: str = "2y") -> pd.DataFrame | None:
    m = market_inputs(period)
    c = ohlc.get("Close", pd.DataFrame())
    return leader_dip.sector_returns(c.index, c.columns, sector_map(), m["etf"]) if not c.empty else None


def dive_zone_misses(symbols) -> pd.DataFrame:
    """Missed reports for backtests: the research file (S&P 500 members to Dec 18 2026) for the given symbols."""
    m = leader_dip.bundled_misses()
    return m[m["sym"].isin(set(symbols))] if len(m) else m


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
