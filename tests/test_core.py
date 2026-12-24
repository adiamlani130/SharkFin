import numpy as np
import pandas as pd
import pytest

from sharkfin import factors, forecasting, indicators, portfolio, risk, sentiment, valuation
from research import backtest


# --------------------------------------------------------------------- indicators

def test_rsi_bounds_and_wilder(ohlcv):
    r = indicators.rsi(ohlcv["Close"])
    assert r.dropna().between(0, 100).all()
    up = pd.Series(np.arange(1, 60, dtype=float))
    assert indicators.rsi(up).iloc[-1] == 100


def test_rsi_matches_reference_formula():
    # Wilder's example-style check against an explicit recursive implementation.
    rng = np.random.default_rng(3)
    c = pd.Series(100 + np.cumsum(rng.normal(0, 1, 200)))
    d = c.diff().values[1:]
    g, l = np.maximum(d, 0), np.maximum(-d, 0)
    ag, al = g[:14].mean(), l[:14].mean()
    for i in range(14, len(d)):
        ag = (ag * 13 + g[i]) / 14
        al = (al * 13 + l[i]) / 14
    ref = 100 - 100 / (1 + ag / al)
    # ewm with adjust=False seeds from the first value rather than an SMA, so
    # allow a small tolerance after 200 bars of decay.
    assert abs(indicators.rsi(c).iloc[-1] - ref) < 1.0


def test_compute_all_and_signal(ohlcv):
    panel = indicators.compute_all(ohlcv)
    assert {"rsi_14", "adx", "bb_pct_b", "atr_14", "sma_200"}.issubset(panel.columns)
    sig = indicators.technical_signal(panel)
    assert -1 <= sig["score"] <= 1
    assert sig["label"] in {"Strong Buy", "Buy", "Neutral", "Sell", "Strong Sell"}


def test_hurst_random_walk_near_half(ohlcv):
    h = indicators.hurst_exponent(ohlcv["Close"])
    assert 0.35 < h < 0.65


# --------------------------------------------------------------------- risk

def test_risk_summary(ohlcv):
    r = ohlcv["Close"].pct_change().dropna()
    s = risk.summary(r, r * 0.9)
    assert s["Max Drawdown"] <= 0
    assert s["CVaR 95% (1d)"] >= s["VaR 95% (1d)"] > 0
    assert s["Beta"] == pytest.approx(1 / 0.9, rel=1e-6)


def test_drawdown_simple():
    r = pd.Series([0.1, -0.5, 0.2])
    assert risk.max_drawdown(r) == pytest.approx(-0.5)


# --------------------------------------------------------------------- forecasting

def test_garch_recovers_parameters():
    rng = np.random.default_rng(1)
    w, a, b = 2e-6, 0.08, 0.9
    s2, r = w / (1 - a - b), []
    for _ in range(3000):
        e = np.sqrt(s2) * rng.standard_normal()
        r.append(e)
        s2 = w + a * e * e + b * s2
    fit = forecasting.fit_garch(np.array(r))
    assert fit.alpha == pytest.approx(a, abs=0.04)
    assert fit.beta == pytest.approx(b, abs=0.05)


def test_ensemble_forecast_is_deterministic_and_coherent(ohlcv):
    a = forecasting.ensemble_forecast(ohlcv, "T", horizon=10, n_origins=4)
    b = forecasting.ensemble_forecast(ohlcv, "T", horizon=10, n_origins=4)
    np.testing.assert_allclose(a.expected_price, b.expected_price)  # no random noise
    q = a.quantiles
    assert (q[0.05] <= q[0.5]).all() and (q[0.5] <= q[0.95]).all()
    # Uncertainty grows with horizon
    width = q[0.95] - q[0.05]
    assert width.iloc[-1] > width.iloc[0]
    assert sum(s.weight for s in a.scores) == pytest.approx(1.0)
    assert 0 <= a.at(10)["prob_up"] <= 1


def test_features_have_no_lookahead(ohlcv):
    f1 = forecasting.build_features(ohlcv)
    f2 = forecasting.build_features(ohlcv.iloc[:600])
    pd.testing.assert_frame_equal(f1.iloc[:600], f2, check_freq=False)


# --------------------------------------------------------------------- valuation

def test_dcf_gordon_consistency():
    # Zero growth everywhere -> perpetuity value FCF/WACC (mid-year adjusted).
    res = valuation.dcf(100, 0.0, 0.10, 0.0, net_debt=0, shares=1, high_growth_years=5, fade_years=0)
    assert res.enterprise_value == pytest.approx(100 / 0.10 * 1.10 ** 0.5, rel=0.01)


def test_reverse_dcf_roundtrip():
    v = valuation.dcf(50, 0.12, 0.09, 0.025, net_debt=100, shares=10).value_per_share
    g = valuation.reverse_dcf(v, 50, 0.09, 0.025, 100, 10)
    assert g == pytest.approx(0.12, abs=1e-4)


def test_monte_carlo_dcf_centered():
    base = valuation.dcf(50, 0.08, 0.09, 0.025, 0, 10).value_per_share
    sims = valuation.monte_carlo_dcf(50, 0.08, 0.09, 0.025, 0, 10, fcf_sd=0.0, growth_sd=0.001, wacc_sd=0.0001, tg_sd=0.0001)
    assert np.median(sims) == pytest.approx(base, rel=0.02)


def test_wacc_bounds():
    w = valuation.wacc(1e11, 2e10, beta=1.2, rf=0.04, erp=0.05, interest_expense=1e9, tax_rate=0.21)
    assert 0.04 < w.wacc < 0.12
    assert w.weight_equity + w.weight_debt == pytest.approx(1)


def _statements():
    cols = pd.to_datetime(["2025-12-31", "2024-12-31", "2023-12-31"])
    inc = pd.DataFrame({
        "Total Revenue": [1200, 1000, 900], "Gross Profit": [600, 480, 420], "EBIT": [300, 240, 200],
        "Net Income": [220, 170, 150], "Pretax Income": [280, 215, 190], "Tax Provision": [60, 45, 40],
        "EBITDA": [360, 300, 260], "Interest Expense": [10, 11, 12],
    }, index=cols).T
    bal = pd.DataFrame({
        "Total Assets": [2000, 1900, 1800], "Current Assets": [800, 700, 650], "Current Liabilities": [400, 400, 380],
        "Long Term Debt": [300, 350, 360], "Total Debt": [320, 370, 380], "Stockholders Equity": [1100, 950, 900],
        "Retained Earnings": [700, 550, 450], "Ordinary Shares Number": [100, 100, 101],
        "Total Liabilities Net Minority Interest": [900, 950, 900], "Cash And Cash Equivalents": [200, 150, 120],
    }, index=cols).T
    cf = pd.DataFrame({"Operating Cash Flow": [300, 230, 200], "Capital Expenditure": [-60, -50, -45],
                       "Free Cash Flow": [240, 180, 155], "Stock Based Compensation": [20, 18, 15]}, index=cols).T
    return valuation.Financials(inc, bal, cf)


def test_piotroski_and_altman():
    fin = _statements()
    f = valuation.piotroski_f_score(fin)
    assert f is not None and f.score >= 7 and f.label == "Strong"
    z = valuation.altman_z(fin, market_cap=5000)
    assert z.label == "Safe"
    q = valuation.quality_metrics(fin, 5000)
    assert q["Gross margin"] == pytest.approx(0.5)
    assert fin.revenue_cagr(2) == pytest.approx((1200 / 900) ** 0.5 - 1)


def test_forward_growth_prefers_next_year_consensus():
    ge = pd.DataFrame({"stockTrend": [0.97, -0.08, np.nan], "indexTrend": [0.5, 0.34, 0.12]}, index=["0q", "+1y", "LTG"])
    assert valuation.forward_growth(ge) == pytest.approx(-0.08)
    ge.loc["+1y", "stockTrend"] = np.nan
    assert np.isnan(valuation.forward_growth(ge))
    assert np.isnan(valuation.forward_growth(None))


def test_fmt_money_negative_sign_before_dollar():
    from sharkfin import ui
    assert ui.fmt_money(-104.5) == "-$104.50"
    assert ui.fmt_money(-2.5e9) == "-$2.50B"


def test_implied_prices_from_peers():
    peers = pd.DataFrame({"EV/EBITDA": [8, 10, 12, 14, 200], "P/E (ttm)": [15, 18, 20, 22, 25]})
    target = {"price": 50, "shares": 10, "net_debt": 100, "ebitda": 50, "trailing_eps": 2.5}
    df = valuation.implied_prices(target, peers).set_index("Multiple")
    assert df.loc["P/E (ttm)", "Median"] == pytest.approx(20 * 2.5)
    # Outlier multiple of 200 is removed by the IQR filter
    assert df.loc["EV/EBITDA", "Median"] == pytest.approx((11 * 50 - 100) / 10)


def test_fair_value_blend():
    out = valuation.fair_value_summary(100, {"DCF": (120, 1), "Peer multiples": (150, 1), "c": (np.nan, 1)})
    assert out["fair_value"] == pytest.approx(np.sqrt(120 * 150))
    assert out["n_methods"] == 2 and out["label"] == "Fairly valued"  # +20% and +50% rank 60th and 72nd in the S&P 500
    assert valuation.fair_value_summary(100, {"DCF": (500, 1), "Peer multiples": (300, 1)})["label"] == "Significantly undervalued"
    # A quality grower the DCF calls 40% too dear, peers 23% too dear, analysts 38% cheap: fair for the S&P 500
    msft = valuation.fair_value_summary(100, {"DCF": (60, 0.4), "Peer multiples": (77, 0.4), "Analyst targets": (138, 0.2)})
    assert msft["label"] == "Fairly valued" and 30 <= msft["percentile"] <= 70
    one = valuation.fair_value_summary(100, {"DCF": (10, 1)})  # one method alone is never "significantly" anything
    assert one["label"] == "Overvalued"
    both = valuation.fair_value_summary(100, {"DCF": (10, 1), "Peer multiples": (25, 1)})
    assert both["label"] == "Significantly overvalued"


# --------------------------------------------------------------------- factors

def test_factor_composite_ranks_planted_winners(price_panel):
    pf = factors.price_factor_frame(price_panel)
    sc = factors.composite_scores(pf)
    top = sc["Composite"].nlargest(8).index
    # Planted drift increases with the column number
    assert np.mean([int(s[1:]) for s in top]) > 25


def test_sector_neutral_z():
    s = pd.Series([1, 2, 3, 4, 5, 10, 20, 30, 40, 50], index=list("abcdefghij"), dtype=float)
    sec = pd.Series(["x"] * 5 + ["y"] * 5, index=s.index)
    z = factors.sector_neutral_z(s, sec)
    assert z[:5].mean() == pytest.approx(0, abs=1e-9) and z[5:].mean() == pytest.approx(0, abs=1e-9)


def test_factor_backtest_positive_ic(price_panel):
    res = factors.backtest_price_composite(price_panel)
    assert res["ic_mean"] > 0
    assert len(res["strategy"]) > 100


# --------------------------------------------------------------------- portfolio

def test_optimizers_sum_to_one(price_panel):
    rets = price_panel.iloc[:, :8].pct_change().dropna()
    w, stats, mu, cov = portfolio.compare_allocations(rets, max_weight=0.4)
    np.testing.assert_allclose(w.sum().values, 1.0, atol=1e-6)
    assert (w >= -1e-9).all().all()
    assert stats.loc["Volatility", "Min Variance"] <= stats.loc["Volatility", "Equal Weight"] + 1e-9
    rc = risk.risk_contributions(w["Risk Parity"].values, cov.values)
    assert np.allclose(rc, 1 / 8, atol=0.02)


# --------------------------------------------------------------------- backtest

def test_backtest_no_lookahead(ohlcv):
    res = backtest.run(ohlcv, "Buy & Hold", cost_bps=0)
    # First day can't earn the first return (position is lagged a bar)
    assert res["returns"].iloc[0] == 0
    eq, st = backtest.compare(ohlcv)
    assert set(backtest.STRATEGIES).issubset(eq.columns)


# --------------------------------------------------------------------- sentiment

@pytest.mark.parametrize("text,sign", [
    ("Apple beats estimates and raises guidance", 1),
    ("Company cuts guidance as sales plunge", -1),
    ("Profits did not decline despite fears", 1),
])
def test_sentiment_direction(text, sign):
    assert np.sign(sentiment.score_text(text)) == sign


def test_rank_and_dedupe():
    arts = [
        {"title": "Nvidia beats estimates on AI demand", "summary": ""},
        {"title": "Nvidia beats estimates on AI demand, shares rise", "summary": ""},
        {"title": "Oil prices fall on supply glut", "summary": ""},
    ]
    ranked = sentiment.rank_articles(arts, "nvidia earnings")
    assert len(ranked) == 2
    assert "Nvidia" in ranked[0]["title"]


# --------------------------------------------------------------------- leader dip / levels

def _panel(n=900, k=40, seed=5):
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("2021-01-04", periods=n)
    mkt = rng.normal(0.0004, 0.01, n)
    r = mkt[:, None] * rng.uniform(0.6, 1.4, k) + np.linspace(-0.0005, 0.001, k) + rng.normal(0, 0.018, (n, k))
    c = 100 * np.exp(np.cumsum(r, 0))
    o = np.vstack([c[:1], c[:-1]]) * np.exp(rng.normal(0, 0.01, (n, k)))
    h = np.maximum(o, c) * (1 + np.abs(rng.normal(0, 0.008, (n, k))))
    lo = np.minimum(o, c) * (1 - np.abs(rng.normal(0, 0.015, (n, k))))
    cols = [f"S{i:02d}" for i in range(k)]
    f = lambda a: pd.DataFrame(a, index=idx, columns=cols)
    return {"Open": f(o), "High": f(h), "Low": f(lo), "Close": f(c)}, pd.Series(100 * np.exp(np.cumsum(mkt)), index=idx)


def test_leader_dip_signals_have_no_lookahead():
    from sharkfin import leader_dip
    px, _ = _panel()
    full = leader_dip.signal_frames(px["Close"])
    part = leader_dip.signal_frames(px["Close"].iloc[:600])
    pd.testing.assert_frame_equal(full["buy"].iloc[:600], part["buy"])
    assert full["buy"].values.sum() > 20
    lat = leader_dip.latest(px["Close"].iloc[:600])
    assert lat["Signal"].equals(part["buy"].iloc[-1].reindex(lat.index))
    assert np.allclose(lat["Limit"], lat["Price"] * 0.97)


def test_leader_dip_backtest_fills_limits_and_exits():
    from sharkfin import leader_dip
    px, spy = _panel()
    res = leader_dip.backtest(px, spy, cash="tbills", tbill_yields=pd.Series(0.0, index=spy.index), slots=1, cost_bps=0,
                              rules="classic")
    tr = res["trades"]
    done = tr[tr["Why it sold"] != "Open"]
    assert len(done) > 10
    sig = leader_dip.signal_frames(px["Close"])
    on = leader_dip.market_on(spy)
    for _, t in done.iterrows():
        d0, d1 = t["Signal date"], t["Bought"]
        assert sig["buy"].loc[d0, t["Symbol"]] and on.loc[d0]
        limit = px["Close"].loc[d0, t["Symbol"]] * 0.97
        assert px["Low"].loc[d1, t["Symbol"]] <= limit + 1e-9
        assert t["Buy price"] == pytest.approx(min(px["Open"].loc[d1, t["Symbol"]], limit))
        assert t["Sell price"] == pytest.approx(px["Open"].loc[t["Sold"], t["Symbol"]])
        assert t["Days held"] <= leader_dip.MAX_DAYS
    # One slot, no costs, idle cash earning nothing: the account compounds the trades, except that each trade is
    # sized from the prior close's account value, so a gap up at the exit open leaves a sliver in cash.
    assert res["equity"].iloc[-1] == pytest.approx(float(np.prod(1 + tr["Return"])), rel=0.01)
    st = res["stats"]
    assert 0 <= st["Win rate"] <= 1 and st["Trades"] == len(done)


def test_leader_dip_idle_cash_choices():
    from sharkfin import leader_dip
    px, spy = _panel()
    runs = {c: leader_dip.backtest(px, spy, cash=c, tbill_yields=pd.Series(0.02, index=spy.index))["equity"]
            for c in ("tbills", "spy_trend", "spy")}
    assert runs["tbills"].iloc[-1] != runs["spy"].iloc[-1]
    assert runs["spy_trend"].iloc[-1] != runs["tbills"].iloc[-1]


def test_regime_band_and_switch():
    from sharkfin import leader_dip
    idx = pd.bdate_range("2020-01-01", periods=600)
    up = pd.Series(np.linspace(100, 200, 600), index=idx)
    r = leader_dip.regime(up)
    assert r["leader_dip_on"] and r["band_on"] and r["ten_month_on"] and r["idle_cash"] == "SPY"
    down = up.copy()
    down.iloc[-30:] = np.linspace(190, 150, 30)
    r = leader_dip.regime(down)
    assert not r["leader_dip_on"] and r["band_on"] is False and r["idle_cash"] == "T-bills"
    # Inside the 2% band the banded switch keeps its last state.
    sma = pd.Series(100.0, index=idx[:5])
    assert list(leader_dip._band(pd.Series([103, 101, 99, 97, 99.5], index=idx[:5]), sma, 0.02)) == [True, True, True, False, False]


def test_leader_dip_follow_up():
    from sharkfin import leader_dip
    idx = pd.bdate_range("2026-01-05", periods=15)
    c = pd.Series([100, 96, 95, 97, 99, 101, 103, 104, 103, 102, 101, 100, 99, 98, 97], index=idx, dtype=float)
    o, lo = c.shift(1).fillna(100), c * 0.98
    lo.iloc[2] = 92.0  # reaches the 93.12 limit the day after the signal
    px = {"Open": pd.DataFrame({"AAA": o, "BBB": o}), "Low": pd.DataFrame({"AAA": lo, "BBB": c}),
          "Close": pd.DataFrame({"AAA": c, "BBB": c})}
    log = pd.DataFrame({"Date": [f"{idx[1]:%Y-%m-%d}"] * 2, "Symbol": ["AAA", "BBB"], "Close": [96.0, 96.0],
                        "Limit": [93.12, 93.12]})
    fu = leader_dip.follow_up(log, px).set_index("Symbol")
    assert fu.loc["AAA", "Filled"] and fu.loc["AAA", "Fill price"] == pytest.approx(min(o.iloc[2], 93.12))
    assert fu.loc["AAA", "Status"] in ("Closed", "Open", "Sell at the next open")
    assert fu.loc["BBB", "Filled"] is False or fu.loc["BBB", "Filled"] == False  # noqa: E712


def test_levels_zones_and_divergence(ohlcv):
    from sharkfin import levels
    zones = levels.sr_zones(ohlcv)
    assert zones and all(z["low"] <= z["high"] for z in zones)
    res, sup = levels.nearest_levels(ohlcv, zones)
    price = ohlcv["Close"].iloc[-1]
    assert (not np.isfinite(res) or res > price) and (not np.isfinite(sup) or sup < price)
    high = pd.Series([10, 11, 12, 13, 12, 11, 11.5, 12, 12.5, 13.5], dtype=float)
    rsi = pd.Series([50, 60, 70, 75, 65, 55, 58, 62, 64, 68], dtype=float)
    div = levels.rsi_bearish_divergence(high, rsi, window=8)
    assert div.iloc[-1] and not div.iloc[:-1].any()


# --------------------------------------------------------------------- ratings

def test_sector_relative_ratings(price_panel):
    from sharkfin import factors, ratings
    from tests import fakes
    sectors = pd.Series(["A"] * 20 + ["B"] * 20, index=price_panel.columns)
    px_ = price_panel.iloc[-1].values
    info = pd.DataFrame({"trailingEps": np.linspace(-1, 8, 40), "currentPrice": px_, "marketCap": np.full(40, 1e10),
                         "freeCashflow": np.linspace(-1, 8, 40) * 1e8, "totalRevenue": np.linspace(1, 40, 40) * 1e8,
                         "returnOnEquity": np.linspace(-0.1, 0.4, 40), "grossMargins": np.linspace(0.1, 0.7, 40)},
                        index=price_panel.columns)
    ef = factors.earnings_factor_frame({s: fakes.earnings_history(s) for s in price_panel.columns})
    rat = ratings.ratings(price_panel, sectors, info, ef)
    for k in ("Shark Score", "Value", "Quality", "Momentum", "Earnings", "Pullback", "Risk"):
        assert rat[k].dropna().between(0, 100).all() and rat[k].notna().sum() >= 30, k
    # Ranked within each sector: every sector has stocks near the top and the bottom.
    assert (rat.groupby(sectors)["Momentum"].max() > 75).all() and (rat.groupby(sectors)["Momentum"].min() < 25).all()
    # Cheaper stocks (higher earnings, cash-flow and sales yields, later columns here) rate higher on Value.
    assert np.corrcoef(rat["Value"], np.arange(40))[0, 1] > 0.3
    # Momentum follows relative strength: the planted winners (higher columns) climb better.
    assert np.corrcoef(rat["mom_12_1"], np.arange(40))[0, 1] > 0.3
    assert np.corrcoef(rat["Momentum"], rat["mom_12_1"].groupby(sectors).rank())[0, 1] > 0.6
    assert np.corrcoef(rat["Quality"], np.arange(40))[0, 1] > 0.3
    assert rat["Shark Score"].round(6).equals(rat[["Value", "Quality", "Momentum"]].mean(axis=1).round(6))
    assert ratings.shark_score({"Value": 80.0, "Momentum": 40.0, "Quality": np.nan}) == 60.0
    assert np.isnan(ratings.shark_score({"Value": 80.0}))
    # Without company data only Momentum counts.
    bare = ratings.ratings(price_panel, sectors)
    assert bare["Value"].isna().all() and bare["Shark Score"].round(6).equals(bare["Momentum"].round(6))
    # ROIC and margin steadiness drive Quality when they are available.
    info2 = info.assign(operatingMargins=np.linspace(0.0, 0.4, 40), bookValue=10.0, sharesOutstanding=1e9,
                        totalDebt=0.0, totalCash=0.0)
    q = ratings.ratings(price_panel, sectors, info2)["Quality"]
    assert np.corrcoef(q, pd.Series(np.arange(40), index=q.index).groupby(sectors).rank())[0, 1] > 0.9


def test_sector_context(price_panel):
    from sharkfin import ratings
    etfs = price_panel.iloc[:, :11].copy()
    etfs.columns = list(ratings.GICS_OF_ETF)
    sec = pd.Series(["Information Technology"] * 10 + ["Energy"] * 30, index=price_panel.columns)
    ctx = ratings.sector_context("S00", price_panel["S00"], "Technology", etfs, price_panel, sec)
    assert ctx["etf"] == "XLK" and 1 <= ctx["rank"] <= 11 and ctx["breadth_n"] == 10
    assert ctx["vs_sector"] == pytest.approx(ctx["stock_6m"] - ctx["sector_6m"])
    assert ratings.sector_context("S00", price_panel["S00"], "Unknown", etfs) == {}


# --------------------------------------------------------------------- catalysts

def test_earnings_and_insider_summaries():
    from sharkfin import catalysts
    from tests import fakes
    ad = fakes.analyst_data("AAPL")
    e = catalysts.earnings_summary(ad["earnings_dates"], now=pd.Timestamp("2026-09-01"))
    assert e["last_surprise"] == pytest.approx(0.105)
    assert e["drift_window"] and e["beats_last4"] == 3
    assert e["next_date"] == pd.Timestamp("2026-10-20")
    ins = catalysts.insider_summary(ad["insider_transactions"], now=pd.Timestamp("2026-09-30"))
    assert ins["buys"] == 2 and ins["buyers"] == 2 and ins["cluster"] and ins["sells"] == 1
    assert catalysts.revision_balance(ad["eps_revisions"]) == pytest.approx(10 / 12)


def test_earnings_beat_flag():
    from sharkfin import catalysts
    from tests import fakes
    ed = fakes.analyst_data("AAPL")["earnings_dates"]  # last report Jul 20 2026, +10.5% surprise
    idx = pd.bdate_range("2026-06-01", "2026-09-30")
    flat = pd.Series(100.0, index=idx)
    jump = flat.copy()
    jump[jump.index >= "2026-07-21"] = 107.0  # +7% on the first trading day after the report
    hit = catalysts.earnings_beat_flag(ed, jump.loc[:"2026-08-20"])
    assert hit["flag"] and hit["active"] and hit["jump"] == pytest.approx(0.07) and hit["surprise"] == pytest.approx(0.105)
    # The same jump is no flag when the whole market rose with it.
    assert not catalysts.earnings_beat_flag(ed, jump.loc[:"2026-08-20"], jump)["flag"]
    assert not catalysts.earnings_beat_flag(ed, flat)["flag"]
    stale = catalysts.earnings_beat_flag(ed, jump)  # ~50 trading days later: still inside the window
    late = catalysts.earnings_beat_flag(ed, pd.concat([jump, pd.Series(107.0, index=pd.bdate_range("2026-10-01", "2026-12-31"))]))
    assert stale["active"] and late["flag"] and not late["active"]


def test_filing_change_finds_new_risk_language():
    from sharkfin import catalysts
    from tests import fakes
    toc = "Table of contents Item 1A. Risk Factors 12 Item 1B. Unresolved Staff Comments 20 "
    old = toc + fakes.sec_document_text("https://example.com/k0")
    new = toc + fakes.sec_document_text("https://example.com/k1")
    assert len(catalysts.risk_factors_section(new)) > 1000
    ch = catalysts.filing_change(old, new)
    assert ch["section"].startswith("Risk factors")
    assert 0 < ch["similarity"] < 0.99
    assert any("tariffs" in s for s in ch["new_sentences"])
    assert catalysts.text_similarity("same words here", "same words here") == pytest.approx(1.0)
    assert catalysts.html_to_text("<p>Hello&nbsp;<b>world</b></p><script>x()</script>") == "Hello world"


def test_core_long_screen_filters_value_traps():
    from sharkfin import catalysts
    idx = list("ABCDE")
    df = pd.DataFrame({"Value": [0.5, 0.2, 1.0, -1.5, 0.3], "mom_12_1": [0.2, -0.1, 0.3, 0.1, 0.4],
                       "trend_200": [0.05, -0.02, 0.1, 0.02, 0.1], "fip": [0.1, 0.1, 0.1, 0.1, 0.12],
                       "volatility": [0.2, 0.2, 0.25, 0.2, 0.9], "Sector": ["Technology"] * 5}, index=idx)
    inf = pd.DataFrame({"netIncomeToCommon": [1e9, 1e9, -1e8, 1e9, 1e9], "freeCashflow": [1e9] * 5,
                        "totalDebt": [1e9] * 5, "totalCash": [5e8] * 5, "ebitda": [2e9] * 5}, index=idx)
    out, funnel = catalysts.core_long_screen(df, inf)
    # B downtrend, C loses money, D expensive, E too volatile
    assert list(out.index) == ["A"]
    assert funnel[0]["Still in"] == 5 and funnel[-1]["Still in"] == 1
    assert [f["Still in"] for f in funnel] == sorted([f["Still in"] for f in funnel], reverse=True)


def _ohlc(close):
    idx = pd.bdate_range("2020-01-01", periods=len(close))
    c = pd.Series(close, index=idx, dtype=float)
    return pd.DataFrame({"Open": c, "High": c * 1.01, "Low": c * 0.99, "Close": c, "Volume": 1e6})


def test_builder_fills_next_open_and_stops():
    from sharkfin import builder
    close = [100.0] * 60 + [101.0] + [102.0] * 5 + [90.0] * 10 + [95.0] * 20
    d = _ohlc(close)
    d.iloc[61, d.columns.get_loc("Open")] = 100.5  # day after the signal opens here
    s = {"logic": "ALL", "entry": [builder.C("Price", "crosses above", value=100.5)], "exit": [], "stop": 5.0}
    r = builder.run(d, s, cost_bps=0)
    t = r["trades"].iloc[0]
    assert t["Entry date"] == d.index[61] and t["Entry"] == 100.5  # signal on day 60's close, filled next open
    assert t["Exit reason"] == "Stop loss" and t["Exit"] == 90.0  # gapped through the stop: filled at the open
    assert r["stats"]["Trades"] == 1


def test_builder_templates_run_and_describe():
    from sharkfin import builder
    rng = np.random.default_rng(0)
    d = _ohlc(100 * np.exp(np.cumsum(rng.normal(0.0005, 0.015, 900))))
    for name in builder.TEMPLATES:
        r = builder.run(d, builder.template(name), 5, 0.02)
        assert np.isfinite(r["stats"]["Return per year"])
        assert len(r["equity"]) == len(r["bh_equity"])
    buy, sell = builder.describe_strategy(builder.template("Golden cross"))
    assert buy == "the 50-day average price (SMA) is above the 200-day average price (SMA)"
    assert sell == "the 50-day average price (SMA) is below the 200-day average price (SMA)"
    rising = builder.describe(builder.C("Price", "is rising", lookback=5))
    assert rising == "the closing price is higher than it was 5 trading days ago"  # what "5" means, spelled out
    cross = builder.describe(builder.C("RSI", "crosses above", value=30))
    assert cross == "the 14-day RSI crosses above 30 (it was below it the day before)"
    assert builder.describe(builder.C("Return over N days %", "is above", value=5)).endswith("is above 5%")
    assert set(builder.TEMPLATES) == {"Buy and hold", "Above the 200-day EMA", "Golden cross", "12-month momentum",
                                      "Start from scratch"}
    hold = builder.run(d, builder.template("Buy and hold"), 0, 0.0)
    assert hold["stats"]["Trades"] <= 1 and hold["stats"]["Time in market"] > 0.95
    runs = builder.compare_templates(d, ["Golden cross", "12-month momentum"], 5, 0.0)
    a, b = runs.values()
    assert a["equity"].index[0] == b["equity"].index[0]


# --------------------------------------------------------------------- earnings theme

def _earn_table(dates, est, rep):
    idx = pd.DatetimeIndex(pd.to_datetime(dates)).tz_localize("America/New_York")
    est, rep = np.array(est, float), np.array(rep, float)
    return pd.DataFrame({"EPS Estimate": est, "Reported EPS": rep, "Surprise(%)": (rep - est) / np.abs(est) * 100},
                        index=idx)[::-1]


def test_earnings_factors_use_only_past_reports():
    t = _earn_table(["2025-01-20", "2025-04-20", "2025-07-20", "2025-10-20", "2026-01-20", "2026-04-20"],
                    [1.0, 1.0, 1.0, 1.0, 1.0, 1.0], [0.9, 1.1, 1.2, 1.05, 1.5, 1.4])
    now = factors.earnings_factor_frame({"A": t}, asof=pd.Timestamp("2026-05-01")).loc["A"]
    assert now["eps_surprise"] == pytest.approx(40.0)
    assert now["beat_streak"] == 5
    assert now["eps_yoy"] == pytest.approx((1.4 - 1.1) / 1.1)
    before = factors.earnings_factor_frame({"A": t}, asof=pd.Timestamp("2025-03-01")).loc["A"]
    assert before["eps_surprise"] == pytest.approx(-10.0) and before["beat_streak"] == 0
    stale = factors.earnings_factor_frame({"A": t}, asof=pd.Timestamp("2026-12-01")).loc["A"]
    assert np.isnan(stale["eps_surprise"])


def test_composite_adds_earnings_theme_and_drops_zero_weight_themes(price_panel):
    pf = factors.price_factor_frame(price_panel)
    ef = pd.DataFrame({"eps_surprise": np.linspace(-20, 20, len(pf)), "beat_streak": np.arange(len(pf)) % 5},
                      index=pf.index)
    sc = factors.composite_scores(pf, earn_f=ef)
    assert "Earnings" in sc.columns
    assert factors.DEFAULT_THEME_WEIGHTS["Low Risk"] == 0 and factors.DEFAULT_THEME_WEIGHTS["Analysts"] == 0
    only_earn = factors.composite_scores(pf, theme_weights={"Earnings": 1.0}, earn_f=ef)
    assert only_earn["Composite"].corr(ef["eps_surprise"]) > 0.9


def test_factor_replay_with_earnings(price_panel):
    from tests import fakes
    earn = {s: fakes.earnings_history(s) for s in price_panel.columns}
    res = factors.backtest_price_composite(price_panel, earnings=earn)
    assert "Earnings" in res["themes"] and 0 <= res["beat_rate"] <= 1
    with pytest.raises(ValueError):
        factors.backtest_price_composite(price_panel, theme_weights={"Value": 1.0})


def test_prefetch_skips_cached_reports_progress_and_stops_on_interrupt():
    from sharkfin import data
    data._cache.clear()
    seen = []

    @data.ttl_cache(60)
    def slow(x):
        seen.append(x)
        return x * 2

    slow(1)
    ticks = []
    data.prefetch([(slow, (i,)) for i in range(1, 6)], workers=2, progress=lambda d, t: ticks.append((d, t)))
    assert sorted(seen) == [1, 2, 3, 4, 5] and ticks[-1] == (4, 4) and slow.cached(5)

    import time as _t

    @data.ttl_cache(60)
    def sleepy(x):
        _t.sleep(0.2)
        return x

    def stop(done, total):
        raise RuntimeError("user changed a setting")
    with pytest.raises(RuntimeError):
        data.prefetch([(sleepy, (i,)) for i in range(40)], workers=2, progress=stop)
    _t.sleep(0.5)
    assert sum(sleepy.cached(i) for i in range(40)) < 10  # the queued calls were dropped
    data._cache.clear()


def test_saved_earnings_are_reused_until_the_next_report(monkeypatch, tmp_path):
    from sharkfin import data
    now = pd.Timestamp("2026-10-08", tz="UTC").timestamp()
    day = 86400
    ed = pd.DataFrame({"Reported EPS": [np.nan, 1.2]},
                      index=pd.DatetimeIndex(["2026-10-20", "2026-07-20"]).tz_localize("America/New_York"))
    assert data._earnings_fresh(ed, now - 2 * day, now)
    assert not data._earnings_fresh(ed, now - 8 * day, now)  # a week old
    assert not data._earnings_fresh(ed, now - 2 * day, pd.Timestamp("2026-10-21", tz="UTC").timestamp())  # reported

    monkeypatch.setattr(data, "EARNINGS_DIR", tmp_path / "earn")
    data._earnings_to_disk("AAPL", 28, ed)
    back = data._earnings_from_disk("AAPL", 28)
    assert back is not None and back.equals(ed)


def test_playbook_numbers_match_the_research():
    from sharkfin import playbook as pb
    d = pb.load()
    for name in (pb.LD, pb.BR, "S&P 500 (SPY)", "Nasdaq-100 (QQQ)"):
        st_ = pb.stats(pb.sleeve(d, name).loc[pb.GRADE[0]:pb.GRADE[1]], d["tbill"])
        f = pb.FACTS[name]
        assert abs(st_["Return per year"] - f["return"]) < 0.005 and abs(st_["Sharpe"] - f["sharpe"]) < 0.01
        assert abs(st_["Worst drop"] - f["worst"]) < 0.005 and abs(st_["2022"] - f["y2022"]) < 0.005
    both = pb.stats(pb.mix(d, pb.WEIGHTS).loc[pb.GRADE[0]:pb.GRADE[1]], d["tbill"])
    assert abs(both["Return per year"] - pb.FACTS["Both (70 / 30)"]["return"]) < 0.005
    w = pb.best_weights(d)  # picked on 2006-21 only: 80-90% Dive Zone, as the page says
    assert 0.8 <= round(w[pb.LD], 1) <= 0.9
    sp = pb.split(100_000)
    assert abs(sum(v["sleeve"] for v in sp.values()) - 100_000) < 1e-6


def test_day_night_legs_never_overlap_and_are_buy_only():
    from sharkfin import day_night
    from tests import fakes
    bars = fakes.intraday_bars("TQQQ", 60)
    res = day_night.backtest(bars)
    assert len(res["both"]) and res["both"].notna().all()
    tr = res["day_trades"]
    assert (tr["Sell price"] > 0).all() and (tr["Buy price"] > 0).all()
    t = day_night.today(bars, None, pd.Timestamp("2026-09-28 12:10", tz="America/New_York"))
    assert t and 0 <= t["close_location"] <= 1 and len(t["band"]) == len(day_night.CHECKS)


def _one_day_matrix(price, vwap, band=101.0):
    """A session matrix of LOOKBACK flat days (each check 1% from the open) and a last day whose band is ``band`` at
    every check, with the given closes and VWAP at the checks (each check fills at its own close)."""
    from sharkfin import day_night
    n, last = day_night.LOOKBACK + 1, day_night.LOOKBACK
    days = pd.bdate_range("2026-01-05", periods=n)
    c = np.full((n, day_night.BARS), 101.0)
    c[last, :len(price)] = price
    c[last, len(price):] = price[-1]
    vw = np.full((n, day_night.BARS), 100.0)
    vw[last, :len(vwap)] = vwap
    vw[last, len(vwap):] = vwap[-1]
    o = np.c_[np.full(n, 100.0), c[:, :-1]]
    frame = lambda a: pd.DataFrame(a, index=days, columns=range(day_night.BARS))
    M = {"c": frame(c), "o": frame(o), "vwap": frame(vw), "open": pd.Series(100.0, index=days),
         "prev_close": pd.Series(100.0, index=days)}
    M["open"].iloc[last] = M["prev_close"].iloc[last] = band / 1.01
    return M


def test_day_leg_buys_only_above_band_and_vwap_and_never_rebuys_at_the_sell_check():
    from sharkfin import day_night
    T = day_night.CHECK_TIMES
    # 10:00 above both (buy); 10:30 above the band but under VWAP (sell, and no buy back at the same price);
    # 11:00 still under VWAP (stay flat); 11:30 above both again (buy)
    M = _one_day_matrix([102.0, 101.5, 101.6, 103.0], [101.0, 102.0, 102.0, 102.0])
    tr = day_night.day_leg(M, cost_bps=0)[1]
    assert list(zip(tr["Signal at"], tr["Sold at"])) == [(T[0], T[1]), (T[3], "16:00")]
    # above the band from the first check but under VWAP all day: never buys
    M = _one_day_matrix([102.0, 102.5, 103.0], [104.0, 104.0, 104.0])
    assert day_night.day_leg(M)[1].empty
    assert day_night.hold_after_check(True, 102.0, 101.0, np.nan) and not day_night.hold_after_check(False, 101.0, 101.0, 100.0)


def test_day_night_today_replays_the_same_day_trades_as_the_backtest():
    from sharkfin import day_night
    from tests import fakes
    bars = fakes.intraday_bars("TQQQ", 60)
    M = day_night.session_matrix(bars)
    tr = day_night.day_leg(M)[1]
    day = pd.DatetimeIndex(bars.index.tz_localize(None)).normalize()
    checked = 0
    for d in M["c"].index[day_night.LOOKBACK + 1:]:
        t = day_night.today(bars[day <= d], None, pd.Timestamp(d) + pd.Timedelta(hours=17))
        ev = t["events"]
        times = [e[0] for e in ev]
        assert len(times) == len(set(times)), "a check both sold and bought"
        want = [(x, "Buy") for x in tr.loc[tr["Date"] == d, "Signal at"]] + \
               [(x, "Sell") for x in tr.loc[tr["Date"] == d, "Sold at"] if x != "16:00"]
        assert sorted((e[0], e[1]) for e in ev) == sorted(want)
        checked += bool(ev)
    assert checked >= 3


def test_intraday_cache_is_short_while_the_market_is_open():
    from sharkfin import data
    ny = lambda s: pd.Timestamp(s, tz="America/New_York")
    assert data._intraday_ttl(ny("2026-10-14 11:05")) == 90       # Wednesday, session open
    assert data._intraday_ttl(ny("2026-10-14 16:10")) == 90       # the delayed feed is still catching up
    assert data._intraday_ttl(ny("2026-10-14 09:00")) == 1800
    assert data._intraday_ttl(ny("2026-10-14 16:30")) == 1800
    assert data._intraday_ttl(ny("2026-10-17 12:00")) == 1800     # Saturday
    data._cache.clear()
    life = {"s": 60}
    calls = []

    @data.ttl_cache(lambda: life["s"])
    def f(x):
        calls.append(x)
        return [x]

    f(1), f(1)
    assert calls == [1] and f.cached(1)
    life["s"] = 0
    assert not f.cached(1)
    f(1)
    assert calls == [1, 1]
    data._cache.clear()


def test_alpaca_bars_retries_a_failed_span_and_never_returns_a_holed_history(monkeypatch):
    import threading
    from sharkfin import data
    start, end = pd.Timestamp("2026-01-02", tz="UTC"), pd.Timestamp("2026-07-31", tz="UTC")  # 3 spans of <= 92 days
    lock, tries = threading.Lock(), {}

    def run(fail_times):
        tries.clear()

        def fake_get(path, params):
            a = pd.Timestamp(params["start"])
            with lock:
                tries[a] = tries.get(a, 0) + 1
                n = tries[a]
            if a > start and n <= fail_times:  # the second span's first page fails
                return {}
            return {"symbol": "TQQQ", "next_page_token": None,
                    "bars": [{"t": (a + pd.Timedelta(days=1, hours=15)).isoformat(), "o": 1, "h": 1, "l": 1, "c": 1,
                              "v": 1, "vw": 1}]}
        monkeypatch.setattr(data, "_alpaca_get", fake_get)
        return data.alpaca_bars("TQQQ", "30Min", start, end)

    assert len(run(0)) == 3
    assert len(run(1)) == 3                      # one failure: the first page is tried again
    assert run(2).empty                          # still failing: no history rather than one missing a quarter


def test_live_breakout_readings_match_breakout_rider(monkeypatch):
    from sharkfin import breakout_rider, data, live
    from tests import fakes
    fakes.install(monkeypatch)
    data._cache.clear()
    sw = live.switches()["breakout"]
    assert sw["on"] == bool(breakout_rider.qqq_gate(fakes.history("QQQ")["Close"]).iloc[-1])
    ohlc = live.tech_ohlcv()
    want = breakout_rider.signal_frames(ohlc)["gain"].iloc[-1].dropna()
    pd.testing.assert_series_equal(live.tech_gains(), want, check_names=False)
    data._cache.clear()


def test_breakout_rider_signals_need_a_new_high():
    from sharkfin import breakout_rider
    from tests import fakes
    ohlc = fakes.download_ohlcv(fakes.SYMS)
    now = breakout_rider.latest(ohlc, fakes.history("QQQ")["Close"])
    sig = now[now["Signal"]]
    assert (sig["Price"] > sig["20-day high"]).all() and (sig["ADX"] > breakout_rider.ADX_MIN).all()
    res = breakout_rider.backtest(ohlc, fakes.history("QQQ")["Close"])
    assert {"equity", "trades", "stats"}.issubset(res) and res["equity"].iloc[0] > 0


def test_price_panel_is_kept_on_disk_and_only_topped_up(monkeypatch, tmp_path):
    import pickle
    import time

    from sharkfin import data

    monkeypatch.setattr(data, "PANEL_DIR", tmp_path)
    syms = tuple(f"S{i}" for i in range(25))
    days = pd.bdate_range("2024-01-01", periods=300)
    price = lambda idx: pd.DataFrame(np.add.outer(np.arange(len(idx)) + 100.0, np.zeros(len(syms))), index=idx,
                                     columns=list(syms))
    full, new_days = price(days), pd.bdate_range(days[-3], periods=5)
    recent = price(new_days) + 297  # the same values as ``full`` on the 3 overlapping days
    recent["S0"] *= 0.5             # S0 split since the copy was saved: its past was re-adjusted
    calls = []

    def fetch(s, period):
        calls.append((len(s), period))
        return {"Close": (recent if period == "5d" else full)[list(s)]}

    data._cached_panel("t", syms, "2y", fetch, "Close")
    data._cached_panel("t", syms, "2y", fetch, "Close")
    assert calls == [(25, "2y")]  # the second call came from disk
    path = data._panel_file("t", syms, "2y")
    with open(path, "rb") as f:
        _, frames = pickle.load(f)
    with open(path, "wb") as f:
        pickle.dump((time.time() - 3600, frames), f)  # an hour old: top it up
    out = data._cached_panel("t", syms, "2y", fetch, "Close")["Close"]
    assert calls[1:] == [(25, "5d"), (1, "2y")]  # only the latest days, plus S0 again in full
    assert out.index[-1] == new_days[-1] and not out.index.duplicated().any()
    assert out["S1"].iloc[-1] == recent["S1"].iloc[-1]


def test_speculation_stages_follow_the_price_action():
    from sharkfin import speculation as sp

    idx = pd.bdate_range("2022-01-03", periods=600)
    flat = pd.Series(100.0, index=idx)
    turning = pd.Series(np.r_[np.linspace(100, 80, 400), np.linspace(80, 105, 200)], index=idx)
    running = pd.Series(np.geomspace(50, 400, 600), index=idx)
    cooling = pd.Series(np.r_[np.geomspace(50, 400, 500), np.linspace(400, 240, 100)], index=idx)
    spy = flat * np.linspace(1, 1.05, 600)
    assert sp.stats(turning, spy)["stage"] == "Turning up"
    assert sp.stats(running, spy)["stage"] == "Running"
    assert sp.stats(cooling, spy)["stage"] == "Cooling"
    assert sp.stats(pd.Series(np.linspace(120, 90, 600), index=idx), spy)["stage"] == "Quiet"
    # the history is read one day at a time, so a later crash can't change an earlier reading
    h1 = sp.stage_history(running.iloc[:400], spy, step=20)
    h2 = sp.stage_history(pd.concat([running.iloc[:400], pd.Series(1.0, index=idx[400:])]), spy, step=20)
    assert h2.loc[:h1.index[-1]].equals(h1)


def test_every_speculation_theme_is_complete():
    from sharkfin import speculation as sp

    assert len({t.key for t in sp.THEMES}) == len(sp.THEMES)
    for t in sp.THEMES:
        assert t.plays and t.why_now and t.proof and t.risks and t.bottleneck
        assert all(p.tier in sp.TIER_HELP for p in t.plays)


def test_failed_downloads_are_remembered_briefly_and_keep_the_last_good_answer(monkeypatch):
    import time as _t
    from sharkfin import data
    data._cache.clear()
    calls, reply = [], {"v": [1]}

    @data.ttl_cache(0.05)
    def f(x):
        calls.append(x)
        return list(reply["v"])

    assert f(1) == [1]
    _t.sleep(0.08)
    reply["v"] = []                        # the refresh fails...
    assert f(1) == [1] and f.cached(1)     # ...so the last good answer stays, and isn't refetched on every rerun
    assert f(1) == [1] and len(calls) == 2
    monkeypatch.setattr(data, "FAIL_TTL", 0.02)
    _t.sleep(0.03)
    reply["v"] = [2]
    assert f(1) == [2]                     # retried once the short failure window passed

    @data.ttl_cache(60)
    def empty():
        calls.append("e")
        return []

    empty(), empty()
    assert calls.count("e") == 1
    data._cache.clear()


def test_rss_feeds_download_with_a_timeout(monkeypatch):
    import requests
    from sharkfin import data
    seen = {}

    class Reply:
        content = (b"<?xml version='1.0'?><rss><channel><item><title>Fed holds</title><link>https://x/1</link>"
                   b"<pubDate>Fri, 06 Nov 2026 15:00:00 GMT</pubDate></item></channel></rss>")

        def raise_for_status(self):
            pass

    def get(url, **kw):
        seen.update(kw)
        return Reply()

    monkeypatch.setattr(requests, "get", get)
    arts = data._rss("https://example.com/feed", "Test")
    assert seen.get("timeout") and arts and arts[0]["title"] == "Fed holds"

    def hang(url, **kw):
        raise requests.Timeout("no answer")

    monkeypatch.setattr(requests, "get", hang)
    assert data._rss("https://example.com/feed", "Test") == []


def test_drivers_earnings_record_and_estimates():
    from sharkfin import drivers

    idx = pd.bdate_range("2025-01-01", "2026-11-06")
    close = pd.Series(100.0, index=idx)
    close.loc["2026-07-21":] = 110.0  # +10% the session after a Jul 20 after-close report
    ed = pd.DataFrame({"EPS Estimate": [2.0, 1.9], "Reported EPS": [np.nan, 2.3], "Surprise(%)": [np.nan, 21.0]},
                      index=pd.to_datetime(["2026-11-20 16:05", "2026-07-20 16:05"]))
    er = drivers.earnings_record(ed, close, now=pd.Timestamp("2026-11-06"))
    assert er["days_to_next"] == 14 and er["beats"] == 1
    assert abs(er["last_reaction"] - 0.10) < 1e-9 and abs(er["last_surprise"] - 0.21) < 1e-9
    trend = pd.DataFrame({"current": [5.5], "30daysAgo": [5.0], "90daysAgo": [4.4]}, index=["+1y"])
    rev = pd.DataFrame({"upLast30days": [6], "downLast30days": [2]}, index=["+1y"])
    est = drivers.estimate_trend(trend, rev)
    assert abs(est["chg30"] - 0.10) < 1e-9 and abs(est["chg90"] - 0.25) < 1e-9 and est["balance"] == 0.5
    info = {"forwardPE": 30, "earningsGrowth": 0.25, "returnOnEquity": 0.3, "targetMeanPrice": 130}
    news = {"n": 0}
    week = drivers.drivers(5, info=info, earnings=er, estimates=est, news=news, close=close, vix=18.0)
    year = drivers.drivers(252, info=info, earnings=er, estimates=est, news=news, close=close, vix=18.0)
    assert [i["name"] for i in week["items"]][0] == "Earnings report"
    assert "Valuation" in [i["name"] for i in year["items"]] and "Earnings report" not in [i["name"] for i in year["items"]]


def test_first_yfinance_import_is_safe_from_many_threads():
    """The warm-up and the page both reach for yfinance first. A thread arriving partway through the other's import used
    to get a half-loaded module, which looked like a Yahoo outage. Slowed imports make that overlap certain."""
    import subprocess
    import sys

    from sharkfin import data

    code = """
import sys, threading, time
from sharkfin import data

class Slow:
    def find_spec(self, name, path=None, target=None):
        if name.startswith("yfinance"):
            time.sleep(0.02)

sys.meta_path.insert(0, Slow())
errors = []

def call(fn):
    try:
        fn()
    except Exception as e:
        errors.append(repr(e))

threads = [threading.Thread(target=call, args=(f,)) for f in [lambda: data._yf().Ticker] + [data._yahoo_session] * 12]
for t in threads:
    t.start()
    time.sleep(0.025)
for t in threads:
    t.join()
sys.exit("; ".join(errors) or 0)
"""
    root = str(data.Path(data.__file__).parents[1])
    r = subprocess.run([sys.executable, "-W", "ignore", "-c", code], cwd=root, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-500:]


def test_same_call_from_two_threads_downloads_once_and_stale_answers_refresh_behind():
    import threading
    import time

    from sharkfin import data

    calls = []

    @data.ttl_cache(0.3, stale=30)
    def slow(x):
        calls.append(x)
        time.sleep(0.15)
        return [len(calls)]

    ts = [threading.Thread(target=slow, args=(1,)) for _ in range(6)]
    [t.start() for t in ts]
    [t.join() for t in ts]
    assert len(calls) == 1
    time.sleep(0.35)
    assert slow(1) == [1]  # expired: the old answer comes back at once, and one refresh starts behind it
    deadline = time.time() + 10
    while len(calls) < 2 and time.time() < deadline:
        time.sleep(0.02)
    assert len(calls) == 2
    assert slow(1)[0] in (1, 2)


def test_saved_results_come_back_after_a_restart_and_never_from_older_code(monkeypatch):
    import os
    import time

    from sharkfin import data

    calls = []

    def slow_backtest(years, slots):
        calls.append((years, slots))
        return pd.DataFrame({"r": [0.1 * slots]})

    backtest = data.ttl_cache(3600, disk=True)(slow_backtest)
    assert not backtest.cached("10y", 7)
    first = backtest("10y", 7)
    data._cache.clear()  # what a restart loses
    assert backtest.cached("10y", 7)
    assert backtest("10y", 7).equals(first) and len(calls) == 1  # read back from disk, not recomputed
    backtest("10y", 8)
    assert len(calls) == 2  # other settings are their own result

    data._cache.clear()
    monkeypatch.setattr(data, "_version", ["changed-code"])
    assert not backtest.cached("10y", 7)  # a code update never shows the old code's numbers
    backtest("10y", 7)
    assert len(calls) == 3
    assert [p.name for p in data.CALL_DIR.iterdir()] == ["changed-code"]  # and the old copies are deleted

    data._cache.clear()
    old = data._call_file((slow_backtest.__qualname__, ("10y", 7), ()))
    past = time.time() - 7200
    os.utime(old, (past, past))
    assert not backtest.cached("10y", 7)  # expired copies don't count
    assert not old.exists()


def test_empty_results_are_not_saved_to_disk():
    from sharkfin import data

    flaky = data.ttl_cache(3600, disk=True)(lambda x: pd.DataFrame())
    flaky(1)
    assert not list(data.CALL_DIR.rglob("*.pkl"))


def test_treasury_yields_are_read_from_the_official_file(monkeypatch):
    import requests

    from sharkfin import data

    csv = ('Date,"1 Mo","3 Mo","10 Yr"\n12/21/2026,4.31,4.45,5.02\n12/18/2026,4.31,4.42,4.98\n')

    class Reply:
        text = csv

        def raise_for_status(self):
            pass

    monkeypatch.setattr(requests, "get", lambda *a, **k: Reply())
    data._cache.clear()
    t = data.treasury_yields()
    assert list(t.index.strftime("%Y-%m-%d")) == ["2026-12-18", "2026-12-21"]  # oldest first
    assert abs(t["10 Yr"].iloc[-1] - 0.0502) < 1e-12 and abs(t["3 Mo"].iloc[0] - 0.0442) < 1e-12

    monkeypatch.setattr(requests, "get", lambda *a, **k: (_ for _ in ()).throw(requests.ConnectionError("down")))
    data._cache.clear()
    monkeypatch.setattr(data, "CALL_DIR", data.CALL_DIR / "empty")
    assert data.treasury_yields().empty  # unreachable: empty, and the callers fall back to Yahoo


def test_forecast_widens_for_reports_and_drifts_after_big_beats():
    rng = np.random.default_rng(3)
    idx = pd.bdate_range("2022-01-03", periods=800)
    lr = pd.Series(rng.normal(0, 0.01, len(idx)), index=idx)
    rep_days = idx[60::63]
    lr[rep_days] = rng.choice([-0.12, 0.12], len(rep_days))  # big moves on report days
    times = [pd.Timestamp(d) + pd.Timedelta(hours=8) for d in rep_days]  # before the open: reacts the same day
    nxt = idx[-1] + pd.offsets.BDay(5)
    earn = pd.DataFrame({"Surprise(%)": [20.0] * len(times) + [np.nan]},
                        index=pd.DatetimeIndex(times + [nxt + pd.Timedelta(hours=16)]).tz_localize("America/New_York"))
    days, ahead = forecasting.report_days(earn, idx)
    assert set(days) == set(rep_days) and ahead == [nxt + pd.offsets.BDay(1)]
    steps = forecasting.event_steps(idx[-1], ahead, 21)
    assert steps == [6]
    _, plain = forecasting.garch_with_events(lr, pd.DatetimeIndex([]), [], 21, 2000)
    _, ev = forecasting.garch_with_events(lr, days, steps, 21, 2000)
    assert ev[:, 4].std() < plain[:, 4].std() * 1.05  # before the report: ordinary-day risk only
    assert ev[:, -1].std() > plain[:, -1].std() * 1.15  # after it: the report's typical move is in the range
    # The last report (20% beat) was 800 - 1 - index of the last report day sessions ago: drift only if within 63.
    d, note = forecasting.earnings_drift(earn.iloc[:-1], idx[: int(idx.get_loc(rep_days[-1])) + 10], 63)
    assert d[-1] > 0 and "more than 15%" in note
    d0, _ = forecasting.earnings_drift(earn.iloc[:-1], idx, 63)
    assert not d0.any() if len(idx) - 1 - int(idx.get_loc(rep_days[-1])) >= 63 else d0[-1] > 0
