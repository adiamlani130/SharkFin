# Graph Report - sharkfin  (2026-12-22)

## Corpus Check
- 91 files · ~215,887 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 69 file(s) not represented in the graph (top: .csv 66, (none) 1, .toml 1)

## Summary
- 2123 nodes · 5422 edges · 94 communities (84 shown, 10 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 164 edges (avg confidence: 0.86)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `6d1ceea9`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Financials
- pickle
- sec_lab.py
- builder.py
- Top Performers Page
- forecasting.py
- earnings_history
- alerts.py
- test_audit.py
- home.py
- day_night.py
- live.py
- DataFrame
- sentiment.py
- data.py
- test_app.py
- streamlit
- sharkfin/__init__.py
- nq_regimes.py
- neat_core.py
- sharkfin/portfolio.py
- math
- factors.py
- catalyst_lab.py
- steps
- growth_lab.py
- nq_gex_plays.py
- walkforward.py
- nq_lab.py
- Day
- test_nq_lab.py
- leader_dip.py
- run
- indicators.py
- pandas
- assess
- Sign-in and private portfolios: setup
- cached
- Evolving trading strategies with NEAT, plus Merton jump-diffusion (Nov 2026)
- drivers.py
- MCP Servers
- Current Logo
- vault.py
- sharkfin/playbook.py
- load
- Offline Test Design
- test_core.py
- store.py
- ui.py
- SharkFin audit, Dec 4 2026
- NQ strategy lab: results (October 2026)
- Results
- neuro_lab.py
- draw
- DataFrame
- catalysts.py
- strategy_lab.py
- edge_lab.py
- SharkFin App
- targets.py
- alpaca_bars
- today_view
- voice.py
- _finite
- sharkfin/__init__.py
- kalshi_daily
- theme_turn
- frontier_build.py
- json
- Phone alerts (free, through ntfy)
- test_voice_import.py
- intraday_bars
- swing_engine.py
- test_catalyst_lab.py
- ttl_cache
- fda_study
- test_catalyst_lab.py
- load
- 2. How the Speculation Radar finds themes, and whether that works
- forward_growth
- scanner.py
- carry_forward
- ratings.py
- Identity
- Forecasts Page (Walk-forward Ensemble)
- opex_days
- streamlit
- Strategy check, Dec 19 2026
- ping
- numpy
- test_rss_feeds_download_with_a_timeout
- fakes.py
- test_failed_downloads_are_remembered_briefly_and_keep_the_last_good_answer

## God Nodes (most connected - your core abstractions)
1. `ttl_cache()` - 50 edges
2. `Financials` - 39 edges
3. `_line()` - 28 edges
4. `catalysts_view()` - 25 edges
5. `main()` - 25 edges
6. `build_tab()` - 23 edges
7. `backtest()` - 23 edges
8. `_sw()` - 22 edges
9. `quality_metrics()` - 22 edges
10. `sp500_members()` - 19 edges

## Surprising Connections (you probably didn't know these)
- `Rules` --references--> `sp500_members()`  [INFERRED]
  docs/GROWTH_LAB.md → sharkfin/data.py
- `3. A cash-timing shortcut in the engine (fixed: see section 8)` --references--> `run()`  [INFERRED]
  docs/AUDIT_2026_12.md → sharkfin/swing_engine.py
- `How the backtests avoid leakage` --references--> `run()`  [INFERRED]
  docs/NQ_STRATEGY_LAB.md → sharkfin/walkforward.py
- `2. The live scan matches the backtest` --references--> `recent_miss()`  [INFERRED]
  docs/AUDIT_2026_12.md → sharkfin/leader_dip.py
- `2. The live scan matches the backtest` --references--> `missed_recently()`  [INFERRED]
  docs/AUDIT_2026_12.md → sharkfin/leader_dip.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Three Researched Swing/Intraday Strategies in Combined Plan** — readme_leader_dip_plus_7, readme_tech_breakout_rider, readme_tqqq_day_night, readme_combined_plan [EXTRACTED 1.00]
- **Far-to-Near Swell Rendering Pipeline** — sharkfin_assets_ocean_draw, sharkfin_assets_ocean_surface, sharkfin_assets_ocean_fillbelow, sharkfin_assets_ocean_reach, sharkfin_assets_ocean_swell [EXTRACTED 1.00]
- **Backtest Integrity Safeguards** — readme_sliding_walk_forward, readme_no_lookahead_leak_test, readme_point_in_time_sp500 [INFERRED 0.85]

## Communities (94 total, 10 thin omitted)

### Community 0 - "Financials"
Cohesion: 0.06
Nodes (29): core_long_checklist(), net_buyback_yield(), altman_z(), dcf(), DCFResult, default_growth(), Financials, implied_prices() (+21 more)

### Community 1 - "pickle"
Cohesion: 0.13
Nodes (16): _cached_panel(), _call_file(), _call_load(), _call_save(), code_version(), _earnings_fresh(), _earnings_from_disk(), _earnings_to_disk() (+8 more)

### Community 2 - "sec_lab.py"
Cohesion: 0.08
Nodes (27): clean_text(), _Client, dilution_table(), _era(), full_text(), future_dates(), headline_class(), main() (+19 more)

### Community 3 - "builder.py"
Cohesion: 0.07
Nodes (40): market_beta(), C(), _close(), compare_templates(), condition_mask(), describe(), describe_strategy(), _fmt_value() (+32 more)

### Community 4 - "Top Performers Page"
Cohesion: 0.19
Nodes (11): Combined Plan (50/20/30), Core Longs Screen, Could Run Screen, Market Dashboard Page, Market Regime Light, SharkFin Ratings and Shark Score, Strategy Lab Page, Strategy Playbook Page (+3 more)

### Community 5 - "forecasting.py"
Cohesion: 0.06
Nodes (18): run_forecast(), ArimaModel, BayesianDrift, DampedTrendETS, ensemble_forecast(), fit_garch(), nll(), ForecastResult (+10 more)

### Community 6 - "earnings_history"
Cohesion: 0.33
Nodes (4): analyst_data(), load(), earnings_histories(), earnings_history()

### Community 7 - "alerts.py"
Cohesion: 0.14
Nodes (17): compose(), holding_exits(), new_topic(), portfolio_threat(), run(), send(), signal_lines(), threat_line() (+9 more)

### Community 8 - "test_audit.py"
Cohesion: 0.09
Nodes (19): 2. The live scan matches the backtest, backtest(), latest(), qqq_gate(), signal_frames(), stock_status(), tech_universe(), walk_forward() (+11 more)

### Community 9 - "home.py"
Cohesion: 0.13
Nodes (15): stat(), tile(), today_view(), overview(), switch_strip(), card(), pct(), stage_pill() (+7 more)

### Community 10 - "day_night.py"
Cohesion: 0.14
Nodes (13): backtest(), bands(), close_location(), day_leg(), decision_location(), hold_after_check(), leg_stats(), night_leg() (+5 more)

### Community 11 - "live.py"
Cohesion: 0.08
Nodes (22): br_backtest(), todays_signals(), last_years(), sp500_table(), universe(), yahoo_period(), breakout_today(), dive_zone_latest() (+14 more)

### Community 12 - "DataFrame"
Cohesion: 0.16
Nodes (10): _col(), core_long_screen(), earnings_beat_flag(), earnings_summary(), insider_summary(), revision_balance(), volume_read(), _z() (+2 more)

### Community 13 - "sentiment.py"
Cohesion: 0.16
Nodes (12): aggregate_sentiment(), BM25, clean_text(), dedupe(), hours_old(), is_noise(), label(), rank_articles() (+4 more)

### Community 14 - "data.py"
Cohesion: 0.09
Nodes (18): all_symbols(), financials(), industry_members(), info(), infos(), market_caps(), market_status(), news() (+10 more)

### Community 15 - "test_app.py"
Cohesion: 0.15
Nodes (19): offline(), _ok(), _page(), _scanned(), test_forecast_drivers_change_with_the_timeframe(), test_news_catalysts_view_and_10k_compare(), test_news_flags_big_beats(), test_page_renders() (+11 more)

### Community 16 - "streamlit"
Cohesion: 0.12
Nodes (17): catalysts_view(), _filings(), render(), _tone_line(), disclaimer(), esc(), fetch_all(), header() (+9 more)

### Community 17 - "sharkfin/__init__.py"
Cohesion: 0.14
Nodes (5): reload_changed_sharkfin(), make_ohlcv(), ohlcv(), price_panel(), _saved_results_per_test()

### Community 18 - "nq_regimes.py"
Cohesion: 0.10
Nodes (20): evaluate(), swing_returns(), _allowed(), _bands(), catalogue(), cell_names(), _cut(), day_matrix() (+12 more)

### Community 19 - "neat_core.py"
Cohesion: 0.12
Nodes (12): genome_from_json(), activate(), Config, Conn, Genome, Innovations, Neat, Node (+4 more)

### Community 20 - "sharkfin/portfolio.py"
Cohesion: 0.15
Nodes (13): _cluster_var(), compare_allocations(), efficient_frontier(), expected_returns(), hrp(), max_sharpe(), min_variance(), _portfolio_stats() (+5 more)

### Community 21 - "math"
Cohesion: 0.10
Nodes (19): download(), surface(), bs_price(), calibrate_surface(), resid(), safe(), cumulant_functions(), fit_merton() (+11 more)

### Community 22 - "factors.py"
Cohesion: 0.10
Nodes (23): backtest_price_composite(), composite_scores(), earnings_factor_frame(), _earnings_table(), explain(), falling_knife(), fundamental_factor_frame(), is_cyclical() (+15 more)

### Community 23 - "catalyst_lab.py"
Cohesion: 0.15
Nodes (18): beat_model(), breadth_setups(), earnings_events(), _earnings_table(), entry_delay_table(), fda_table(), _forward(), _hold_for() (+10 more)

### Community 24 - "steps"
Cohesion: 0.06
Nodes (30): permissions, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group, default (+22 more)

### Community 25 - "growth_lab.py"
Cohesion: 0.14
Nodes (20): breakout(), bucket_table(), crash_events(), crash_guards(), dive_zone(), earnings_horizons(), entry_zones(), fear_buyer() (+12 more)

### Community 26 - "nq_gex_plays.py"
Cohesion: 0.12
Nodes (17): bs(), _call_wall_fade(), catalogue(), _days(), fly_trades(), value(), main(), move_vs_implied() (+9 more)

### Community 27 - "walkforward.py"
Cohesion: 0.11
Nodes (13): gate_grid(), _day(), Fold, folds(), grid(), _neighbours(), pick(), run() (+5 more)

### Community 28 - "nq_lab.py"
Cohesion: 0.12
Nodes (29): atr(), buy_hold(), dip_in_calm(), donchian(), ema(), ema_cross(), ema_pullback(), ema_vix_sized() (+21 more)

### Community 29 - "Day"
Cohesion: 0.17
Nodes (15): bollinger_fade(), bracket(), Day, day_long_only(), ema_cross_5m(), _ema_rows(), _filter(), gap_fade() (+7 more)

### Community 30 - "test_nq_lab.py"
Cohesion: 0.14
Nodes (14): cut(), test_engine_cash_returns_split_at_the_open(), test_money_set_aside_for_an_unfilled_buy_sits_out_of_spy_that_day(), _market(), _settings(), _signal(), test_bracket_counts_the_stop_when_stop_and_target_share_a_bar(), test_cutting_off_the_future_changes_no_past_result() (+6 more)

### Community 31 - "leader_dip.py"
Cohesion: 0.09
Nodes (26): dive_zone_status(), _align(), backtest(), _band(), drop_recent_misses(), latest(), market_on(), _members() (+18 more)

### Community 32 - "run"
Cohesion: 0.20
Nodes (9): Does GEX shrink the day? Yes, Fear day long, checked, Part 2: GEX and VIX as a daily playbook, Part 3: three GEX setups (call-wall fade, negative-gamma breakout, OpEx fly/condor), Results (out of sample), Results (unseen test years; swing May 2015 to Oct 2026, day trades Apr 2019 to Oct 2026), What each level meant (whole-sample description, not a tested trade), What was real and what was approximated (+1 more)

### Community 33 - "indicators.py"
Cohesion: 0.06
Nodes (36): compare(), positions(), run(), Strategy, build_features(), adx(), atr(), bollinger() (+28 more)

### Community 34 - "pandas"
Cohesion: 0.14
Nodes (21): bundled_misses(), test_broken_price_feeds_are_dropped_but_real_crashes_are_kept(), test_vault_fills_missing_stocks_and_leaves_full_downloads_alone(), closes(), _earnings(), test_backtest_misses_only_remove_buys(), test_breakout_buy_ok_only_removes_trades(), test_drop_recent_misses_switches_off_only_those_signals() (+13 more)

### Community 35 - "assess"
Cohesion: 0.16
Nodes (12): assess(), level_of(), next_earnings(), portfolio_returns(), _ramp(), _prices(), test_calm_portfolio_is_low(), test_crash_concentration_and_market_stress_is_high() (+4 more)

### Community 36 - "Sign-in and private portfolios: setup"
Cohesion: 0.18
Nodes (9): 1. Supabase (about 3 minutes), 2. Google sign-in (about 5 minutes), 3. Streamlit secrets, Moving to your own domain later, Sign-in and private portfolios: setup, "Hey SharkFin" (sidebar, every page), Import from a screenshot (Portfolio), Voice commands and screenshot import (+1 more)

### Community 37 - "cached"
Cohesion: 0.22
Nodes (13): _copy(), _is_empty(), prefetch(), deco(), cached(), from_disk(), key_of(), load() (+5 more)

### Community 38 - "Evolving trading strategies with NEAT, plus Merton jump-diffusion (Nov 2026)"
Cohesion: 0.12
Nodes (16): 1. The NEAT engine (`sharkfin/neat_core.py`), 2. What evolution found, 3. Merton jump-diffusion (`sharkfin/jump_lab.py`), A+ and B+: with VIX term structure and jump features as inputs, A. ETF timing from raw bars: no edge, B. Stock stat-arb from raw bars: no better than noise, C. Evolved exposure overlay for Dive Zone and Breakout Rider: failed, Code and files (+8 more)

### Community 39 - "drivers.py"
Cohesion: 0.21
Nodes (7): drivers(), earnings_record(), estimate_trend(), _naive(), _num(), _tone(), test_drivers_earnings_record_and_estimates()

### Community 40 - "MCP Servers"
Cohesion: 0.50
Nodes (3): alphavantage, context7, firecrawl

### Community 41 - "Current Logo"
Cohesion: 0.67
Nodes (4): SharkFin Brand Identity (finance / stock-gains theme), SharkFin Logo, Shark Fin Over Waves Icon, SharkFin Wordmark (rising chart line in 'i')

### Community 42 - "vault.py"
Cohesion: 0.14
Nodes (10): _bad(), _broken(), broken_columns(), build(), fill(), fill_close(), _from_alpaca(), load() (+2 more)

### Community 43 - "sharkfin/playbook.py"
Cohesion: 0.16
Nodes (14): best_weights(), correlations(), drawdowns(), _grid(), growth(), load(), mix(), sleeve() (+6 more)

### Community 44 - "load"
Cohesion: 0.09
Nodes (11): deflated_sharpe(), fetch(), first_usable(), _folds_beating_cash(), intraday_frames(), load(), main(), rotation() (+3 more)

### Community 47 - "test_core.py"
Cohesion: 0.07
Nodes (25): _intraday_ttl(), fair_value_summary(), _earn_table(), _one_day_matrix(), _panel(), test_alpaca_bars_retries_a_failed_span_and_never_returns_a_holed_history(), run(), test_day_leg_buys_only_above_band_and_vwap_and_never_rebuys_at_the_sell_check() (+17 more)

### Community 48 - "store.py"
Cohesion: 0.17
Nodes (13): auth_configured(), cloud_all(), _cloud_read(), _cloud_write(), hash_id(), _headers(), _read_file(), _secrets() (+5 more)

### Community 49 - "ui.py"
Cohesion: 0.08
Nodes (23): Code, price_of(), account_box(), alerts_box(), asset(), color(), day_color(), guest_notice() (+15 more)

### Community 50 - "SharkFin audit, Dec 4 2026"
Cohesion: 0.18
Nodes (9): 1. Look-ahead: none found, 3. A cash-timing shortcut in the engine (fixed: see section 8), 4. Yahoo is quietly deleting stocks from the backtests (fixed: see section 8), 5. Fixes, 6. Pages, Day and Night (Playwright), 7. Library checks, 8. The fixes (Dec 4 2026, after Adi's go-ahead), SharkFin audit, Dec 4 2026 (+1 more)

### Community 51 - "NQ strategy lab: results (October 2026)"
Cohesion: 0.25
Nodes (8): Data: what was real and what was approximated, Day-trade results (test years Apr 2019 to Oct 2026), How the backtests avoid leakage, How the strategies that held up work, NQ strategy lab: results (October 2026), Rerun, Swing results (test years May 2015 to Oct 2026), What GEX showed

### Community 52 - "Results"
Cohesion: 0.18
Nodes (10): Caveats, Entry ranges, Growth lab (Nov 2026), Results, Rules, Strategies (graded Oct 2021 to Nov 6 2026), Strategy Lab starting points, Tested and not adopted (+2 more)

### Community 53 - "neuro_lab.py"
Cohesion: 0.11
Nodes (11): evolve(), _fit(), load_px(), market_features(), OverlayTask, raw_features(), sharpe(), StatArbTask (+3 more)

### Community 54 - "draw"
Cohesion: 0.23
Nodes (12): Animation Loop (30 fps throttle), draw(), finState(), horizon(), SharkFin Landing Sea Animation, lineAt(), moonX(), paintSky() (+4 more)

### Community 55 - "DataFrame"
Cohesion: 0.14
Nodes (10): factor_backtest(), download_ohlcv(), download_prices(), _fetch(), get(), point_in_time_ohlcv(), point_in_time_prices(), sp500_members() (+2 more)

### Community 56 - "catalysts.py"
Cohesion: 0.27
Nodes (7): filing_change(), html_to_text(), new_sentences(), risk_factors_section(), _sentences(), text_similarity(), test_filing_change_finds_new_risk_language()

### Community 57 - "strategy_lab.py"
Cohesion: 0.18
Nodes (11): _add(), build_tab(), condition_rows(), lab_walk_forward(), leader_dip_run(), _load(), multi_run(), _remove() (+3 more)

### Community 58 - "edge_lab.py"
Cohesion: 0.10
Nodes (27): baseline_events(), _both(), breakout_confluences(), combos(), confluences(), get(), earnings_frames(), main() (+19 more)

### Community 59 - "SharkFin App"
Cohesion: 0.19
Nodes (12): AI Analyst Research Note (Claude), Alpaca Market Data (read-only), News Page, Portfolio Page (Risk + Optimizer), Research & Valuation Page, SEC EDGAR Filings, SharkFin App, Stock Catalysts (+4 more)

### Community 60 - "targets.py"
Cohesion: 0.29
Nodes (4): entry_range(), _ok(), price_target(), rsi_pullback_price()

### Community 61 - "alpaca_bars"
Cohesion: 0.11
Nodes (16): alpaca_bars(), chunk(), alpaca_daily(), _alpaca_get(), alpaca_keys(), _edgar_filings(), intraday_bars(), latest_trade() (+8 more)

### Community 62 - "today_view"
Cohesion: 0.16
Nodes (8): breadth(), direction(), headline_drivers(), macro_drivers(), move_z(), _ret(), sector_leaders(), street_view()

### Community 63 - "voice.py"
Cohesion: 0.15
Nodes (10): _clean(), Command, _component(), mic(), _num(), parse(), speak_button(), transcribe() (+2 more)

### Community 64 - "_finite"
Cohesion: 0.29
Nodes (5): compact_frame(), _finite(), fmt_big(), fmt_num(), fmt_x()

### Community 68 - "frontier_build.py"
Cohesion: 0.16
Nodes (10): evolve_all(), _genome(), genome_json(), original_s1(), original_s2(), publish(), tag_of(), describe() (+2 more)

### Community 69 - "json"
Cohesion: 0.25
Nodes (5): api_key(), available(), _default(), stream_answer(), stream_report()

### Community 70 - "Phone alerts (free, through ntfy)"
Cohesion: 0.29
Nodes (6): Each user (in the app), Keeping it running, One-time setup (about 3 minutes), Phone alerts and the threat level, Phone alerts (free, through ntfy), Portfolio threat level

### Community 71 - "test_voice_import.py"
Cohesion: 0.12
Nodes (9): claude_positions(), clean_rows(), _json_array(), ocr_text(), parse_positions(), _to_float(), test_claude_reply_is_cleaned(), test_oversized_image_refused_before_decoding() (+1 more)

### Community 72 - "intraday_bars"
Cohesion: 0.50
Nodes (3): intraday_bars(), test_day_night_legs_never_overlap_and_are_buy_only(), test_night_leg_ignores_everything_after_1530()

### Community 73 - "swing_engine.py"
Cohesion: 0.16
Nodes (5): daily_cash(), panel_adx(), panel_atr(), run(), stats()

### Community 74 - "test_catalyst_lab.py"
Cohesion: 0.24
Nodes (8): breadth(), first_in(), panel(), test_after_close_report_reacts_next_session_and_features_ignore_later_prices(), test_breadth_counts_members_only_and_ignores_later_days(), test_breadth_flags_a_washout_day(), test_first_in_takes_one_entry_per_episode(), test_stage_panel_matches_the_radar()

### Community 75 - "ttl_cache"
Cohesion: 0.11
Nodes (14): report_change(), history(), market_history(), _naive(), risk_free_rate(), sec_document_text(), tbill_yields(), _treasury() (+6 more)

### Community 77 - "test_catalyst_lab.py"
Cohesion: 0.13
Nodes (11): prices(), all_tickers(), Play, radar(), stage(), stage_history(), stats(), Theme (+3 more)

### Community 79 - "2. How the Speculation Radar finds themes, and whether that works"
Cohesion: 0.13
Nodes (14): 1. Improving Dive Zone, Breakout Rider and the ranking, 2. How the Speculation Radar finds themes, and whether that works, 3. Your idea: a "low bar" earnings beat in a beaten-down growth sector, As a portfolio, Dive Zone (as is: 20.5%/yr pick, Sharpe 1.20; 27.6%/yr grade, Sharpe 1.13), Edge lab: strategy research, round 2 (Nov 14 2026), Firing now (as of Nov 13 2026), How big is a breakthrough? (+6 more)

### Community 81 - "scanner.py"
Cohesion: 0.19
Nodes (7): get_universe(), load_scan(), market_close(), ratings_tab(), scan(), scan_data(), sector_ratings()

### Community 83 - "carry_forward"
Cohesion: 0.20
Nodes (6): _market_gap(), nasdaq100(), sp500_ever(), download(), load(), carry_forward()

### Community 84 - "ratings.py"
Cohesion: 0.11
Nodes (14): peer_table(), stock_ratings(), zone_study(), _blend(), price_components(), ratings(), score_list(), sector_context() (+6 more)

### Community 85 - "Identity"
Cohesion: 0.13
Nodes (15): Identity, load(), _local_path(), save(), FakeResp, test_accounts_are_separate(), test_cloud_outage_raises(), test_cloud_round_trip() (+7 more)

### Community 86 - "Forecasts Page (Walk-forward Ensemble)"
Cohesion: 0.29
Nodes (4): Forecasts Page (Walk-forward Ensemble), GARCH(1,1) Filtered Historical Simulation, anthropic dependency (optional AI analyst), statsmodels / scipy dependencies

### Community 88 - "opex_days"
Cohesion: 0.31
Nodes (5): opex_days(), opex_week(), evaluate(), day_view(), test_opex_is_the_third_friday_or_the_day_before_a_holiday()

### Community 90 - "streamlit"
Cohesion: 0.16
Nodes (20): backtest_summary(), both_view(), br_signals(), breakout_view(), dive_zone_view(), kpis(), lab_table(), ld_backtest() (+12 more)

### Community 91 - "Strategy check, Dec 19 2026"
Cohesion: 0.40
Nodes (4): Breakout Rider without hindsight, Fresh data, Strategy check, Dec 19 2026, Twelve ideas, rules fixed before seeing results

### Community 92 - "ping"
Cohesion: 0.10
Nodes (19): concurrency, cancel-in-progress, group, SUPABASE_KEY, SUPABASE_URL, jobs, ping, name (+11 more)

### Community 93 - "numpy"
Cohesion: 0.07
Nodes (26): bs_price(), crash_odds(), features_from_fits(), fit_error(), forward_record(), implied_vol(), load(), load_csv() (+18 more)

### Community 98 - "fakes.py"
Cohesion: 0.12
Nodes (20): analyst_data(), _base_info(), download_ohlcv(), download_prices(), earnings_history(), financials(), history(), info() (+12 more)

## Knowledge Gaps
- **8 isolated node(s):** `Core Longs Screen`, `Could Run Screen`, `Strategy Returns Research Data`, `Shark Fin Over Waves Icon`, `Offline Page Tests (tests/fakes.py)` (+3 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 748 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **10 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `Code` connect `ui.py` to `Sign-in and private portfolios: setup`?**
  _High betweenness centrality (0.049) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `Financials` (e.g. with `financials()` and `quarterly_financials()`) actually correct?**
  _`Financials` has 2 INFERRED edges - model-reasoned connections that need verification._
- **What connects `Core Longs Screen`, `Could Run Screen`, `Strategy Returns Research Data` to the rest of the system?**
  _8 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Financials` be split into smaller, more focused modules?**
  _Cohesion score 0.0609009009009009 - nodes in this community are weakly interconnected._
- **Why does `Sign-in and private portfolios: setup` connect `Sign-in and private portfolios: setup` to `ui.py`?**
  _High betweenness centrality (0.048) - this node is a cross-community bridge._
- **Should `pickle` be split into smaller, more focused modules?**
  _Cohesion score 0.12535612535612536 - nodes in this community are weakly interconnected._
- **Why does `SharkFin README` connect `Sign-in and private portfolios: setup` to `Forecasts Page (Walk-forward Ensemble)`, `SharkFin App`, `Phone alerts (free, through ntfy)`?**
  _High betweenness centrality (0.046) - this node is a cross-community bridge._