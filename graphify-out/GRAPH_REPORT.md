# Graph Report - SharkFin  (2026-12-27)

## Corpus Check
- 90 files · ~146,875 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 64 file(s) not represented in the graph (top: .csv 62, (none) 1, .toml 1)
- WARNING: 64 of 167 files seen (38%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 1945 nodes · 5063 edges · 110 communities (84 shown, 26 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 161 edges (avg confidence: 0.85)
- Token cost: 156,881 input · 0 output

## Graph Freshness
- Built from commit: `fe5d5b6f`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Valuation & Quality Scores
- swing_options_lab.py
- sec_lab.py
- builder.py
- App Pages & Landing Animation
- Return Forecasting Models
- test_app.py
- indicators.py
- time
- ui.py
- day_night.py
- live.py
- DataFrame
- app_pages/playbook.py
- data.py
- sharkfin/playbook.py
- sentiment.py
- store.py
- nq_regimes.py
- stock_ratings
- sharkfin/portfolio.py
- leader_dip.py
- factors.py
- DataFrame
- steps
- nq_gex_plays.py
- scanner.py
- nq_lab.py
- Day
- breakout_rider.py
- sharpe_lab.py
- run
- alerts.py
- levels.py
- assess
- options_lab.py
- load_scan
- numpy
- drivers.py
- MCP Servers
- Current Logo
- risk.py
- test_store.py
- Series
- Offline Test Design
- test_core.py
- leader_dip_run
- walkforward.py
- ratings.py
- Results
- growth_lab.py
- targets.py
- math
- voice.py
- pandas
- strategy_lab.py
- ttl_cache
- color
- json
- Phone alerts (free, through ntfy)
- test_voice_import.py
- Options for swing trades: strong plays, hedges and news (Nov 2026)
- test_leaks.py
- test_voice_import.py
- FakeResp
- _load
- test_leaks.py
- bs.py
- app_options_portfolio.py
- catalyst_lab.py
- Sign-in and private portfolios: setup
- market_today.py
- Voice commands and screenshot import
- The Sharpe-2 hunt: stock strategies and options strategies (Nov 2026)
- options_earnings.py
- asset
- app_pages/speculation.py
- home.py
- pathlib
- backtest.py
- pathlib
- opex_days
- QQQ 0DTE iron fly: forward test (Dec 27 2026)
- pdufa_dates
- _Client
- carry_forward
- json
- risk_contributions
- re
- rsi
- fakes.py
- fetch_all
- test_page_renders
- _one_day_matrix

## God Nodes (most connected - your core abstractions)
1. `Financials` - 39 edges
2. `ttl_cache()` - 39 edges
3. `_line()` - 28 edges
4. `catalysts_view()` - 25 edges
5. `build_tab()` - 25 edges
6. `_sw()` - 22 edges
7. `quality_metrics()` - 22 edges
8. `download_prices()` - 20 edges
9. `assess()` - 19 edges
10. `history()` - 19 edges

## Surprising Connections (you probably didn't know these)
- `How the backtests avoid leakage` --references--> `run()`  [INFERRED]
  docs/NQ_STRATEGY_LAB.md → sharkfin/walkforward.py
- `Rules` --references--> `sp500_members()`  [INFERRED]
  docs/GROWTH_LAB.md → sharkfin/data.py
- `Code` --references--> `init_state()`  [INFERRED]
  docs/SIGN_IN_SETUP.md → sharkfin/ui.py
- `Code` --references--> `save_list()`  [INFERRED]
  docs/SIGN_IN_SETUP.md → sharkfin/ui.py
- `Code` --references--> `save_state()`  [INFERRED]
  docs/SIGN_IN_SETUP.md → sharkfin/ui.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Three Researched Swing/Intraday Strategies in Combined Plan** — readme_leader_dip_plus_7, readme_tech_breakout_rider, readme_tqqq_day_night, readme_combined_plan [EXTRACTED 1.00]
- **Far-to-Near Swell Rendering Pipeline** — sharkfin_assets_ocean_draw, sharkfin_assets_ocean_surface, sharkfin_assets_ocean_fillbelow, sharkfin_assets_ocean_reach, sharkfin_assets_ocean_swell [EXTRACTED 1.00]
- **Backtest Integrity Safeguards** — readme_sliding_walk_forward, readme_no_lookahead_leak_test, readme_point_in_time_sp500 [INFERRED 0.85]

## Communities (110 total, 26 thin omitted)

### Community 0 - "Valuation & Quality Scores"
Cohesion: 0.05
Nodes (33): core_long_checklist(), net_buyback_yield(), altman_z(), dcf(), DCFResult, default_growth(), fair_value_summary(), Financials (+25 more)

### Community 1 - "swing_options_lab.py"
Cohesion: 0.14
Nodes (13): breakout_calls(), classify(), folder_daily(), hedge_study(), hold_return(), load(), main(), pair_signals() (+5 more)

### Community 2 - "sec_lab.py"
Cohesion: 0.12
Nodes (19): dilution_table(), full_text(), headline_class(), main(), pdufa_events(), pdufa_study(), pdufa_table(), pop_study() (+11 more)

### Community 3 - "builder.py"
Cohesion: 0.07
Nodes (32): C(), _close(), compare_templates(), condition_mask(), describe(), describe_strategy(), _fmt_value(), Indicator (+24 more)

### Community 4 - "App Pages & Landing Animation"
Cohesion: 0.06
Nodes (40): SharkFin README, AI Analyst Research Note (Claude), Alpaca Market Data (read-only), Combined Plan (50/20/30), Core Longs Screen, Could Run Screen, Forecasts Page (Walk-forward Ensemble), GARCH(1,1) Filtered Historical Simulation (+32 more)

### Community 5 - "Return Forecasting Models"
Cohesion: 0.08
Nodes (17): ArimaModel, BayesianDrift, DampedTrendETS, ensemble_forecast(), fit_garch(), nll(), ForecastResult, _garch_recursion() (+9 more)

### Community 6 - "test_app.py"
Cohesion: 0.23
Nodes (18): _ok(), _page(), _scanned(), test_forecast_drivers_change_with_the_timeframe(), test_news_catalysts_view_and_10k_compare(), test_news_flags_big_beats(), test_playbook_every_view_and_scan(), test_research_target_and_entry_tab() (+10 more)

### Community 7 - "indicators.py"
Cohesion: 0.13
Nodes (20): build_features(), adx(), atr(), bollinger(), compute_all(), donchian(), ema(), macd() (+12 more)

### Community 8 - "time"
Cohesion: 0.13
Nodes (14): _alpaca_get(), alpaca_keys(), _cached_panel(), _earnings_fresh(), _earnings_from_disk(), _earnings_to_disk(), _panel_file(), _panel_load() (+6 more)

### Community 9 - "ui.py"
Cohesion: 0.08
Nodes (30): catalysts_view(), _filings(), card(), price_of(), checklist(), compact_frame(), esc(), _finite() (+22 more)

### Community 10 - "day_night.py"
Cohesion: 0.12
Nodes (17): backtest(), bands(), close_location(), day_leg(), decision_location(), hold_after_check(), leg_stats(), night_leg() (+9 more)

### Community 11 - "live.py"
Cohesion: 0.13
Nodes (10): todays_signals(), sector_returns(), breakout_today(), leader_dip_today(), sector_ret3(), sp500_ohlcv(), summary_rows(), switches() (+2 more)

### Community 12 - "DataFrame"
Cohesion: 0.11
Nodes (17): _col(), core_long_screen(), earnings_beat_flag(), earnings_summary(), filing_change(), insider_summary(), new_sentences(), revision_balance() (+9 more)

### Community 13 - "app_pages/playbook.py"
Cohesion: 0.18
Nodes (26): backtest_summary(), both_view(), br_signals(), breakout_view(), dive_zone_view(), kpis(), lab_table(), ld_signals() (+18 more)

### Community 14 - "data.py"
Cohesion: 0.10
Nodes (19): get_universe(), html_to_text(), all_symbols(), _copy(), _edgar_filings(), _fetch_ohlcv(), _fetch_prices(), fetch() (+11 more)

### Community 15 - "sharkfin/playbook.py"
Cohesion: 0.16
Nodes (14): best_weights(), correlations(), drawdowns(), _grid(), growth(), load(), mix(), sleeve() (+6 more)

### Community 16 - "sentiment.py"
Cohesion: 0.14
Nodes (14): render(), _tone_line(), aggregate_sentiment(), BM25, clean_text(), dedupe(), hours_old(), is_noise() (+6 more)

### Community 17 - "store.py"
Cohesion: 0.20
Nodes (12): auth_configured(), cloud_all(), _cloud_read(), _cloud_write(), hash_id(), _headers(), identity(), _secrets() (+4 more)

### Community 18 - "nq_regimes.py"
Cohesion: 0.11
Nodes (19): evaluate(), swing_returns(), _allowed(), _bands(), catalogue(), cell_names(), _cut(), day_matrix() (+11 more)

### Community 19 - "stock_ratings"
Cohesion: 0.11
Nodes (14): run_forecast(), index_panel(), market_beta(), peer_table(), sector_etf_prices(), stock_ratings(), zone_study(), lab_walk_forward() (+6 more)

### Community 20 - "sharkfin/portfolio.py"
Cohesion: 0.18
Nodes (11): _cluster_var(), compare_allocations(), efficient_frontier(), expected_returns(), hrp(), max_sharpe(), min_variance(), _portfolio_stats() (+3 more)

### Community 21 - "leader_dip.py"
Cohesion: 0.13
Nodes (18): _align(), backtest(), _band(), latest(), market_on(), _members(), percentile_against(), plus_frames() (+10 more)

### Community 22 - "factors.py"
Cohesion: 0.09
Nodes (25): could_run_tab(), could_run(), backtest_price_composite(), composite_scores(), earnings_factor_frame(), _earnings_table(), explain(), falling_knife() (+17 more)

### Community 23 - "DataFrame"
Cohesion: 0.12
Nodes (12): alpaca_bars(), chunk(), alpaca_daily(), intraday_bars(), latest_trade(), _parse_spells(), sec_filings(), _session() (+4 more)

### Community 24 - "steps"
Cohesion: 0.06
Nodes (30): permissions, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group, default (+22 more)

### Community 26 - "nq_gex_plays.py"
Cohesion: 0.13
Nodes (18): bs(), _call_wall_fade(), catalogue(), _days(), fly_trades(), value(), main(), move_vs_implied() (+10 more)

### Community 27 - "scanner.py"
Cohesion: 0.17
Nodes (15): breakout_tab(), factor_backtest(), leader_dip_tab(), log_prices(), log_signals(), market_close(), ratings_tab(), rule_signals() (+7 more)

### Community 28 - "nq_lab.py"
Cohesion: 0.12
Nodes (28): buy_hold(), dip_in_calm(), donchian(), ema(), ema_cross(), ema_pullback(), ema_vix_sized(), gex_pct() (+20 more)

### Community 29 - "Day"
Cohesion: 0.15
Nodes (17): bollinger_fade(), bracket(), Day, _day(), day_long_only(), ema_cross_5m(), _ema_rows(), _filter() (+9 more)

### Community 30 - "breakout_rider.py"
Cohesion: 0.19
Nodes (9): backtest(), latest(), qqq_gate(), signal_frames(), stock_status(), tech_universe(), walk_forward(), evaluate() (+1 more)

### Community 31 - "sharpe_lab.py"
Cohesion: 0.11
Nodes (22): both(), cost_of(), fear_day_long(), _hold(), ibs_basket(), inverse_vol_blend(), load(), main() (+14 more)

### Community 32 - "run"
Cohesion: 0.11
Nodes (17): Data: what was real and what was approximated, Day-trade results (test years Apr 2019 to Oct 2026), Does GEX shrink the day? Yes, Fear day long, checked, How the backtests avoid leakage, How the strategies that held up work, NQ strategy lab: results (October 2026), Part 2: GEX and VIX as a daily playbook (+9 more)

### Community 33 - "alerts.py"
Cohesion: 0.14
Nodes (17): compose(), holding_exits(), new_topic(), run(), send(), signal_lines(), threat_line(), valid_topic() (+9 more)

### Community 34 - "levels.py"
Cohesion: 0.22
Nodes (6): nearest_levels(), pivots(), rsi_bearish_divergence(), sr_zones(), weekly_trend(), test_levels_zones_and_divergence()

### Community 35 - "assess"
Cohesion: 0.16
Nodes (12): assess(), level_of(), next_earnings(), portfolio_returns(), _ramp(), _prices(), test_calm_portfolio_is_low(), test_crash_concentration_and_market_stress_is_high() (+4 more)

### Community 36 - "options_lab.py"
Cohesion: 0.15
Nodes (17): smile_iv(), stock_bars(), build_days(), context(), day_snapshot(), grade(), iron_condor(), iron_fly() (+9 more)

### Community 37 - "load_scan"
Cohesion: 0.20
Nodes (7): _is_empty(), prefetch(), deco(), cached(), wrapper(), fresh(), test_prefetch_skips_cached_reports_progress_and_stops_on_interrupt()

### Community 38 - "numpy"
Cohesion: 0.16
Nodes (14): evaluate(), day_view(), cut(), _market(), _settings(), _signal(), test_bracket_counts_the_stop_when_stop_and_target_share_a_bar(), test_cutting_off_the_future_changes_no_past_result() (+6 more)

### Community 39 - "drivers.py"
Cohesion: 0.21
Nodes (7): drivers(), earnings_record(), estimate_trend(), _naive(), _num(), _tone(), test_drivers_earnings_record_and_estimates()

### Community 40 - "MCP Servers"
Cohesion: 0.50
Nodes (3): alphavantage, context7, firecrawl

### Community 41 - "Current Logo"
Cohesion: 0.67
Nodes (4): SharkFin Brand Identity (finance / stock-gains theme), SharkFin Logo, Shark Fin Over Waves Icon, SharkFin Wordmark (rising chart line in 'i')

### Community 42 - "risk.py"
Cohesion: 0.20
Nodes (13): annualized_return(), annualized_vol(), beta_alpha(), calmar_ratio(), cornish_fisher_var(), drawdown_series(), historical_cvar(), historical_var() (+5 more)

### Community 43 - "test_store.py"
Cohesion: 0.21
Nodes (11): Identity, load(), _local_path(), save(), test_accounts_are_separate(), test_cloud_outage_raises(), test_cloud_round_trip(), test_guest_never_touches_disk() (+3 more)

### Community 44 - "Series"
Cohesion: 0.08
Nodes (13): atr(), deflated_sharpe(), fetch(), first_usable(), _folds_beating_cash(), intraday_frames(), load(), main() (+5 more)

### Community 47 - "test_core.py"
Cohesion: 0.08
Nodes (19): _intraday_ttl(), hurst_exponent(), _earn_table(), _panel(), test_alpaca_bars_retries_a_failed_span_and_never_returns_a_holed_history(), run(), test_drawdown_simple(), test_earnings_factors_use_only_past_reports() (+11 more)

### Community 48 - "leader_dip_run"
Cohesion: 0.18
Nodes (9): br_backtest(), ld_backtest(), leader_dip_run(), last_years(), sp500_ever(), tbill_yields(), ttm(), yahoo_period() (+1 more)

### Community 49 - "walkforward.py"
Cohesion: 0.12
Nodes (12): gate_grid(), _day(), Fold, folds(), grid(), _neighbours(), pick(), run() (+4 more)

### Community 50 - "ratings.py"
Cohesion: 0.15
Nodes (11): _blend(), price_components(), ratings(), score_list(), sector_context(), sector_rank(), shark_score(), to_gics() (+3 more)

### Community 52 - "Results"
Cohesion: 0.18
Nodes (10): Caveats, Entry ranges, Growth lab (Nov 2026), Results, Rules, Strategies (graded Oct 2021 to Nov 6 2026), Strategy Lab starting points, Tested and not adopted (+2 more)

### Community 58 - "growth_lab.py"
Cohesion: 0.14
Nodes (20): breakout(), bucket_table(), crash_events(), crash_guards(), dive_zone(), earnings_horizons(), entry_zones(), fear_buyer() (+12 more)

### Community 60 - "targets.py"
Cohesion: 0.19
Nodes (5): blume_adjusted_beta(), entry_range(), _ok(), price_target(), rsi_pullback_price()

### Community 62 - "math"
Cohesion: 0.19
Nodes (9): bs_delta(), calibrate(), check_fit(), fit_real_smiles(), main(), model_iv(), run(), stats() (+1 more)

### Community 63 - "voice.py"
Cohesion: 0.17
Nodes (8): voice_box(), brief_text(), last2(), _component(), mic(), speak_button(), transcribe(), whisper_available()

### Community 64 - "pandas"
Cohesion: 0.24
Nodes (6): _days(), fetch(), score(), occ(), option_bars(), _era()

### Community 65 - "strategy_lab.py"
Cohesion: 0.16
Nodes (10): _add(), _cat(), catalyst_tab(), condition_rows(), _load(), _pct_cols(), _remove(), rules_key() (+2 more)

### Community 66 - "ttl_cache"
Cohesion: 0.12
Nodes (15): load_scan(), scan_data(), analyst_data(), earnings_histories(), earnings_history(), financials(), industry_members(), info() (+7 more)

### Community 67 - "color"
Cohesion: 0.17
Nodes (7): color(), day_color(), mode(), setup(), _template(), theme_css(), _waves()

### Community 69 - "json"
Cohesion: 0.29
Nodes (5): api_key(), available(), _default(), stream_answer(), stream_report()

### Community 70 - "Phone alerts (free, through ntfy)"
Cohesion: 0.29
Nodes (6): Each user (in the app), Keeping it running, One-time setup (about 3 minutes), Phone alerts and the threat level, Phone alerts (free, through ntfy), Portfolio threat level

### Community 71 - "test_voice_import.py"
Cohesion: 0.21
Nodes (7): claude_positions(), clean_rows(), _json_array(), ocr_text(), _to_float(), test_claude_reply_is_cleaned(), test_oversized_image_refused_before_decoding()

### Community 72 - "Options for swing trades: strong plays, hedges and news (Nov 2026)"
Cohesion: 0.17
Nodes (11): 1. Breakout Rider with calls: the "strong play" version, 2. After a big news day, sell a put instead of buying, 3. Hedges: when they're worth it, Files, Follow-up: how often the two app strategies trade, and what options and hedges do to them, How often they trade (2006-2026 backtests), If you only want a couple of things to watch, Options for swing trades: strong plays, hedges and news (Nov 2026) (+3 more)

### Community 73 - "test_leaks.py"
Cohesion: 0.15
Nodes (6): daily_cash(), panel_adx(), panel_atr(), run(), stats(), test_cash_before_the_first_yield_is_not_back_filled()

### Community 77 - "test_voice_import.py"
Cohesion: 0.17
Nodes (3): parse_positions(), offline(), test_parse_positions_one_line_and_two_line_layouts()

### Community 78 - "FakeResp"
Cohesion: 0.22
Nodes (5): init_state(), FakeResp, get(), post(), test_outage_blocks_saving()

### Community 79 - "_load"
Cohesion: 0.31
Nodes (5): choices(), _load(), my_swing_rules(), swing_choice(), swing_picker()

### Community 80 - "test_leaks.py"
Cohesion: 0.32
Nodes (6): _panel(), test_a_stock_that_stops_trading_sells_when_that_is_known(), test_folds_slide_and_never_overlap(), test_limit_fill_and_target_on_the_same_bar_do_not_both_count(), test_negative_shifts_are_only_trade_outcomes(), test_nothing_is_back_filled()

### Community 81 - "bs.py"
Cohesion: 0.19
Nodes (6): bs_price(), fit_smile(), implied_vol(), Surface, test_put_call_parity_and_iv_round_trip(), test_smile_fit_recovers_shape()

### Community 82 - "app_options_portfolio.py"
Cohesion: 0.47
Nodes (5): add(), hedge_series(), overlay(), ret_over(), stats()

### Community 83 - "catalyst_lab.py"
Cohesion: 0.05
Nodes (42): prices(), beat_model(), breadth(), breadth_setups(), earnings_events(), _earnings_table(), entry_delay_table(), fda_study() (+34 more)

### Community 84 - "Sign-in and private portfolios: setup"
Cohesion: 0.18
Nodes (8): 1. Supabase (about 3 minutes), 2. Google sign-in (about 5 minutes), 3. Streamlit secrets, Code, Moving to your own domain later, Sign-in and private portfolios: setup, account_box(), guest_notice()

### Community 85 - "market_today.py"
Cohesion: 0.19
Nodes (7): breadth(), direction(), macro_drivers(), move_z(), _ret(), sector_leaders(), street_view()

### Community 86 - "Voice commands and screenshot import"
Cohesion: 0.50
Nodes (3): "Hey SharkFin" (sidebar, every page), Import from a screenshot (Portfolio), Voice commands and screenshot import

### Community 87 - "The Sharpe-2 hunt: stock strategies and options strategies (Nov 2026)"
Cohesion: 0.15
Nodes (12): 1. Stocks and ETFs: nothing reaches 2, 2. Black-Scholes and the implied-vol surface, 3. Twenty years of S&P premium selling (model, checked above), 4. Same-day (0DTE) QQQ and SPY: the one near-2 result, 5. Earnings options (821 real reports, 77 stocks), 6. Our own signals, traded with options (real prices, 2024-2026), Data, Files (+4 more)

### Community 88 - "options_earnings.py"
Cohesion: 0.26
Nodes (7): _at(), drift_call(), event_rows(), grade(), _leg(), main(), summarise()

### Community 90 - "app_pages/speculation.py"
Cohesion: 0.40
Nodes (3): pct(), stage_pill(), updown()

### Community 93 - "backtest.py"
Cohesion: 0.24
Nodes (5): compare(), positions(), run(), Strategy, test_backtest_no_lookahead()

### Community 94 - "pathlib"
Cohesion: 0.20
Nodes (6): main(), replay(), summary(), make_ohlcv(), ohlcv(), price_panel()

### Community 95 - "opex_days"
Cohesion: 0.43
Nodes (3): opex_days(), opex_week(), test_opex_is_the_third_friday_or_the_day_before_a_holiday()

### Community 96 - "QQQ 0DTE iron fly: forward test (Dec 27 2026)"
Cohesion: 0.50
Nodes (3): Is 28 days enough?, QQQ 0DTE iron fly: forward test (Dec 27 2026), Results

### Community 97 - "pdufa_dates"
Cohesion: 0.50
Nodes (3): future_dates(), pdufa_dates(), test_pdufa_dates_only_future_dates_near_the_word()

### Community 98 - "_Client"
Cohesion: 0.33
Nodes (3): _Client, user_agent(), test_needs_a_contact()

### Community 102 - "re"
Cohesion: 0.20
Nodes (7): headline_drivers(), clean_text(), _clean(), Command, _num(), parse(), test_parse()

### Community 103 - "rsi"
Cohesion: 0.29
Nodes (5): rsi(), follow_up(), test_leader_dip_follow_up(), test_rsi_bounds_and_wilder(), test_rsi_matches_reference_formula()

### Community 104 - "fakes.py"
Cohesion: 0.13
Nodes (20): analyst_data(), _base_info(), download_ohlcv(), download_prices(), earnings_history(), financials(), history(), info() (+12 more)

## Knowledge Gaps
- **8 isolated node(s):** `Core Longs Screen`, `Could Run Screen`, `GARCH(1,1) Filtered Historical Simulation`, `Strategy Returns Research Data`, `Valuation Lab (DCF, Reverse DCF, Monte Carlo DCF)` (+3 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 673 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **26 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `run()` connect `walkforward.py` to `builder.py`, `day_night.py`, `leader_dip.py`, `factors.py`, `breakout_rider.py`, `run`, `numpy`, `Series`, `pandas`?**
  _High betweenness centrality (0.029) - this node is a cross-community bridge._
- **What connects `Core Longs Screen`, `Could Run Screen`, `GARCH(1,1) Filtered Historical Simulation` to the rest of the system?**
  _8 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Valuation & Quality Scores` be split into smaller, more focused modules?**
  _Cohesion score 0.05401234567901234 - nodes in this community are weakly interconnected._
- **Why does `How the backtests avoid leakage` connect `run` to `walkforward.py`?**
  _High betweenness centrality (0.017) - this node is a cross-community bridge._
- **Should `swing_options_lab.py` be split into smaller, more focused modules?**
  _Cohesion score 0.14153846153846153 - nodes in this community are weakly interconnected._
- **Should `sec_lab.py` be split into smaller, more focused modules?**
  _Cohesion score 0.11746031746031746 - nodes in this community are weakly interconnected._
- **Should `builder.py` be split into smaller, more focused modules?**
  _Cohesion score 0.07407407407407407 - nodes in this community are weakly interconnected._