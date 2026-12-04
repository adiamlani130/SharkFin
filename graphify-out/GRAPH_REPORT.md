# Graph Report - SharkFin  (2026-12-04)

## Corpus Check
- 93 files · ~179,806 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 69 file(s) not represented in the graph (top: .csv 66, (none) 1, .toml 1)
- WARNING: 69 of 177 files seen (39%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 2100 nodes · 5465 edges · 101 communities (84 shown, 17 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 166 edges (avg confidence: 0.85)
- Token cost: 156,881 input · 0 output

## Graph Freshness
- Built from commit: `16ed6a54`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Valuation & Quality Scores
- pickle
- sec_lab.py
- builder.py
- App Pages & Landing Animation
- forecasting.py
- test_voice_import.py
- neuro_lab.py
- breakout_rider.py
- app_pages/speculation.py
- day_night.py
- live.py
- DataFrame
- sentiment.py
- data.py
- test_app.py
- test_audit.py
- pathlib
- nq_regimes.py
- frontier_build.py
- sharkfin/portfolio.py
- surface
- factors.py
- catalyst_lab.py
- steps
- growth_lab.py
- nq_gex_plays.py
- research.py
- nq_lab.py
- Day
- leader_dip.py
- run
- indicators.py
- pandas
- assess
- Sign-in and private portfolios: setup
- ttl_cache
- Evolving trading strategies with NEAT, plus Merton jump-diffusion (Nov 2026)
- drivers.py
- MCP Servers
- Current Logo
- vault.py
- walkforward.py
- main
- Offline Test Design
- test_core.py
- backtest.py
- ui.py
- SharkFin audit, Dec 4 2026
- Results
- predictions.py
- risk.py
- strategy_lab.py
- edge_lab.py
- numpy
- DataFrame
- market_today.py
- voice.py
- GarchFit
- rsi
- run_one
- backtest
- json
- Phone alerts (free, through ntfy)
- test_voice_import.py
- store.py
- daily_cash
- test_catalyst_lab.py
- test_catalyst_lab.py
- alerts.py
- 2. How the Speculation Radar finds themes, and whether that works
- color
- scanner.py
- levels.py
- load
- ratings.py
- test_store.py
- Voice commands and screenshot import
- test_leaks.py
- sp500_table
- streamlit
- ping
- numpy
- asset
- risk_contributions
- _load
- missed_recently
- fakes.py
- opex_days

## God Nodes (most connected - your core abstractions)
1. `ttl_cache()` - 39 edges
2. `Financials` - 39 edges
3. `_line()` - 28 edges
4. `build_tab()` - 25 edges
5. `main()` - 25 edges
6. `catalysts_view()` - 25 edges
7. `backtest()` - 23 edges
8. `quality_metrics()` - 22 edges
9. `_sw()` - 22 edges
10. `download_prices()` - 21 edges

## Surprising Connections (you probably didn't know these)
- `Rules` --references--> `sp500_members()`  [INFERRED]
  docs/GROWTH_LAB.md → sharkfin/data.py
- `How the backtests avoid leakage` --references--> `run()`  [INFERRED]
  docs/NQ_STRATEGY_LAB.md → sharkfin/walkforward.py
- `3. A cash-timing shortcut in the engine (fixed: see section 8)` --references--> `run()`  [INFERRED]
  docs/AUDIT_2026_12.md → sharkfin/swing_engine.py
- `2. The live scan matches the backtest` --references--> `test_dive_zone_live_reading_matches_the_backtest_signal()`  [INFERRED]
  docs/AUDIT_2026_12.md → tests/test_audit.py
- `2. The live scan matches the backtest` --references--> `test_breakout_live_reading_matches_the_backtest_signal()`  [INFERRED]
  docs/AUDIT_2026_12.md → tests/test_audit.py

## Import Cycles
- 2-file cycle: `sharkfin/data.py -> sharkfin/vault.py -> sharkfin/data.py`

## Hyperedges (group relationships)
- **Three Researched Swing/Intraday Strategies in Combined Plan** — readme_leader_dip_plus_7, readme_tech_breakout_rider, readme_tqqq_day_night, readme_combined_plan [EXTRACTED 1.00]
- **Far-to-Near Swell Rendering Pipeline** — sharkfin_assets_ocean_draw, sharkfin_assets_ocean_surface, sharkfin_assets_ocean_fillbelow, sharkfin_assets_ocean_reach, sharkfin_assets_ocean_swell [EXTRACTED 1.00]
- **Backtest Integrity Safeguards** — readme_sliding_walk_forward, readme_no_lookahead_leak_test, readme_point_in_time_sp500 [INFERRED 0.85]

## Communities (101 total, 17 thin omitted)

### Community 0 - "Valuation & Quality Scores"
Cohesion: 0.05
Nodes (33): core_long_checklist(), net_buyback_yield(), altman_z(), dcf(), DCFResult, default_growth(), fair_value_summary(), Financials (+25 more)

### Community 1 - "pickle"
Cohesion: 0.13
Nodes (14): _cached_panel(), _earnings_fresh(), _earnings_from_disk(), _earnings_to_disk(), _intraday_ttl(), _panel_file(), _panel_load(), _panel_save() (+6 more)

### Community 2 - "sec_lab.py"
Cohesion: 0.09
Nodes (26): _Client, dilution_table(), _era(), full_text(), future_dates(), headline_class(), main(), pdufa_dates() (+18 more)

### Community 3 - "builder.py"
Cohesion: 0.07
Nodes (36): _add(), C(), _close(), compare_templates(), condition_mask(), describe(), describe_strategy(), _fmt_value() (+28 more)

### Community 4 - "App Pages & Landing Animation"
Cohesion: 0.06
Nodes (40): SharkFin README, AI Analyst Research Note (Claude), Alpaca Market Data (read-only), Combined Plan (50/20/30), Core Longs Screen, Could Run Screen, Forecasts Page (Walk-forward Ensemble), GARCH(1,1) Filtered Historical Simulation (+32 more)

### Community 5 - "forecasting.py"
Cohesion: 0.08
Nodes (18): ArimaModel, BayesianDrift, build_features(), DampedTrendETS, ensemble_forecast(), fit_garch(), nll(), ForecastResult (+10 more)

### Community 6 - "test_voice_import.py"
Cohesion: 0.14
Nodes (7): offline(), test_page_renders(), offline(), tmp_cwd(), offline(), test_parse(), test_parse_positions_one_line_and_two_line_layouts()

### Community 7 - "neuro_lab.py"
Cohesion: 0.27
Nodes (3): market_features(), raw_features(), to_cube()

### Community 8 - "breakout_rider.py"
Cohesion: 0.22
Nodes (8): backtest(), latest(), qqq_gate(), signal_frames(), stock_status(), walk_forward(), evaluate(), test_breakout_live_reading_matches_the_backtest_signal()

### Community 9 - "app_pages/speculation.py"
Cohesion: 0.40
Nodes (3): pct(), stage_pill(), updown()

### Community 10 - "day_night.py"
Cohesion: 0.11
Nodes (18): backtest(), bands(), close_location(), day_leg(), decision_location(), hold_after_check(), leg_stats(), night_leg() (+10 more)

### Community 11 - "live.py"
Cohesion: 0.14
Nodes (11): tech_universe(), breakout_today(), dive_zone_latest(), leader_dip_today(), sector_map(), sector_ret3(), sp500_ohlcv(), summary_rows() (+3 more)

### Community 12 - "DataFrame"
Cohesion: 0.10
Nodes (20): could_run_tab(), _col(), core_long_screen(), could_run(), earnings_beat_flag(), earnings_summary(), filing_change(), insider_summary() (+12 more)

### Community 13 - "sentiment.py"
Cohesion: 0.18
Nodes (11): aggregate_sentiment(), BM25, clean_text(), dedupe(), hours_old(), is_noise(), label(), rank_articles() (+3 more)

### Community 14 - "data.py"
Cohesion: 0.09
Nodes (19): html_to_text(), _copy(), _edgar_filings(), _fetch_ohlcv(), _fetch_prices(), fetch(), market_status(), _naive() (+11 more)

### Community 15 - "test_app.py"
Cohesion: 0.23
Nodes (18): _ok(), _page(), _scanned(), test_forecast_drivers_change_with_the_timeframe(), test_news_catalysts_view_and_10k_compare(), test_news_flags_big_beats(), test_playbook_every_view_and_scan(), test_research_target_and_entry_tab() (+10 more)

### Community 16 - "test_audit.py"
Cohesion: 0.15
Nodes (9): _bought_by(), _panel(), _scramble_after(), test_breakout_rider_backtest_is_blind_to_later_prices(), test_broken_price_feeds_are_dropped_but_real_crashes_are_kept(), test_dive_zone_backtest_is_blind_to_later_prices(), test_earnings_miss_check_is_blind_to_later_reports(), test_every_signal_is_the_same_with_the_future_cut_off() (+1 more)

### Community 17 - "pathlib"
Cohesion: 0.15
Nodes (4): reload_changed_sharkfin(), make_ohlcv(), ohlcv(), price_panel()

### Community 18 - "nq_regimes.py"
Cohesion: 0.11
Nodes (19): _allowed(), _bands(), catalogue(), cell_names(), _cut(), day_matrix(), day_router(), fear_bounce() (+11 more)

### Community 19 - "frontier_build.py"
Cohesion: 0.06
Nodes (30): evolve_all(), _genome(), genome_json(), original_s1(), original_s2(), publish(), tag_of(), genome_from_json() (+22 more)

### Community 20 - "sharkfin/portfolio.py"
Cohesion: 0.18
Nodes (11): _cluster_var(), compare_allocations(), efficient_frontier(), expected_returns(), hrp(), max_sharpe(), min_variance(), _portfolio_stats() (+3 more)

### Community 21 - "surface"
Cohesion: 0.09
Nodes (19): download(), surface(), bs_price(), calibrate_surface(), resid(), safe(), cumulant_functions(), fit_merton() (+11 more)

### Community 22 - "factors.py"
Cohesion: 0.12
Nodes (18): backtest_price_composite(), composite_scores(), earnings_factor_frame(), _earnings_table(), explain(), falling_knife(), fundamental_factor_frame(), is_cyclical() (+10 more)

### Community 23 - "catalyst_lab.py"
Cohesion: 0.10
Nodes (22): beat_model(), breadth_setups(), earnings_events(), _earnings_table(), entry_delay_table(), fda_study(), fda_table(), first_in() (+14 more)

### Community 24 - "steps"
Cohesion: 0.06
Nodes (30): permissions, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group, default (+22 more)

### Community 25 - "growth_lab.py"
Cohesion: 0.14
Nodes (20): breakout(), bucket_table(), crash_events(), crash_guards(), dive_zone(), earnings_horizons(), entry_zones(), fear_buyer() (+12 more)

### Community 26 - "nq_gex_plays.py"
Cohesion: 0.13
Nodes (16): bs(), _call_wall_fade(), catalogue(), _days(), fly_trades(), value(), main(), move_vs_implied() (+8 more)

### Community 27 - "research.py"
Cohesion: 0.13
Nodes (10): index_panel(), market_beta(), peer_table(), sector_etf_prices(), stock_ratings(), zone_study(), portfolio_threat(), download_prices() (+2 more)

### Community 28 - "nq_lab.py"
Cohesion: 0.15
Nodes (25): buy_hold(), dip_in_calm(), donchian(), ema(), ema_cross(), ema_pullback(), ema_vix_sized(), gex_pct() (+17 more)

### Community 29 - "Day"
Cohesion: 0.12
Nodes (18): bollinger_fade(), bracket(), Day, evaluate(), day_long_only(), day_view(), ema_cross_5m(), _ema_rows() (+10 more)

### Community 31 - "leader_dip.py"
Cohesion: 0.15
Nodes (12): _align(), _band(), market_on(), percentile_against(), quality_points(), regime(), sector_returns(), stock_status() (+4 more)

### Community 32 - "run"
Cohesion: 0.11
Nodes (17): Data: what was real and what was approximated, Day-trade results (test years Apr 2019 to Oct 2026), Does GEX shrink the day? Yes, Fear day long, checked, How the backtests avoid leakage, How the strategies that held up work, NQ strategy lab: results (October 2026), Part 2: GEX and VIX as a daily playbook (+9 more)

### Community 33 - "indicators.py"
Cohesion: 0.15
Nodes (19): adx(), atr(), bollinger(), compute_all(), donchian(), ema(), macd(), mfi() (+11 more)

### Community 34 - "pandas"
Cohesion: 0.22
Nodes (14): pit_sector(), bundled_misses(), closes(), _earnings(), test_backtest_misses_only_remove_buys(), test_breakout_buy_ok_only_removes_trades(), test_drop_recent_misses_switches_off_only_those_signals(), test_earnings_frames_count_from_the_reaction_day() (+6 more)

### Community 35 - "assess"
Cohesion: 0.14
Nodes (12): assess(), level_of(), next_earnings(), portfolio_returns(), _ramp(), _prices(), test_calm_portfolio_is_low(), test_crash_concentration_and_market_stress_is_high() (+4 more)

### Community 36 - "Sign-in and private portfolios: setup"
Cohesion: 0.18
Nodes (8): 1. Supabase (about 3 minutes), 2. Google sign-in (about 5 minutes), 3. Streamlit secrets, Code, Moving to your own domain later, Sign-in and private portfolios: setup, account_box(), guest_notice()

### Community 37 - "ttl_cache"
Cohesion: 0.11
Nodes (18): load_scan(), scan_data(), analyst_data(), earnings_histories(), earnings_history(), financials(), industry_members(), info() (+10 more)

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
Cohesion: 0.15
Nodes (10): _bad(), _broken(), broken_columns(), build(), fill(), fill_close(), _from_alpaca(), load() (+2 more)

### Community 43 - "walkforward.py"
Cohesion: 0.05
Nodes (37): best_weights(), correlations(), drawdowns(), _grid(), growth(), load(), mix(), sleeve() (+29 more)

### Community 44 - "main"
Cohesion: 0.08
Nodes (15): atr(), deflated_sharpe(), fetch(), _folds_beating_cash(), intraday_frames(), known(), load(), main() (+7 more)

### Community 47 - "test_core.py"
Cohesion: 0.08
Nodes (15): hurst_exponent(), _earn_table(), test_alpaca_bars_retries_a_failed_span_and_never_returns_a_holed_history(), run(), test_drawdown_simple(), test_earnings_factors_use_only_past_reports(), test_factor_backtest_positive_ic(), test_failed_downloads_are_remembered_briefly_and_keep_the_last_good_answer() (+7 more)

### Community 48 - "backtest.py"
Cohesion: 0.31
Nodes (5): compare(), positions(), run(), Strategy, test_backtest_no_lookahead()

### Community 49 - "ui.py"
Cohesion: 0.07
Nodes (31): catalysts_view(), _filings(), render(), _tone_line(), price_of(), compact_frame(), disclaimer(), esc() (+23 more)

### Community 50 - "SharkFin audit, Dec 4 2026"
Cohesion: 0.20
Nodes (8): 1. Look-ahead: none found, 4. Yahoo is quietly deleting stocks from the backtests (fixed: see section 8), 5. Fixes, 6. Pages, Day and Night (Playwright), 7. Library checks, 8. The fixes (Dec 4 2026, after Adi's go-ahead), SharkFin audit, Dec 4 2026, test_theme_basket_keeps_a_foreign_listing_return_across_holidays()

### Community 52 - "Results"
Cohesion: 0.18
Nodes (10): Caveats, Entry ranges, Growth lab (Nov 2026), Results, Rules, Strategies (graded Oct 2021 to Nov 6 2026), Strategy Lab starting points, Tested and not adopted (+2 more)

### Community 55 - "predictions.py"
Cohesion: 0.10
Nodes (18): br_backtest(), ld_backtest(), run_forecast(), factor_backtest(), lab_walk_forward(), leader_dip_run(), download_ohlcv(), history() (+10 more)

### Community 56 - "risk.py"
Cohesion: 0.19
Nodes (14): annualized_return(), annualized_vol(), beta_alpha(), blume_adjusted_beta(), calmar_ratio(), cornish_fisher_var(), drawdown_series(), historical_cvar() (+6 more)

### Community 57 - "strategy_lab.py"
Cohesion: 0.14
Nodes (14): build_tab(), _cat(), catalyst_tab(), condition_rows(), _load(), _pct_cols(), _remove(), rules_key() (+6 more)

### Community 58 - "edge_lab.py"
Cohesion: 0.11
Nodes (25): baseline_events(), _both(), breakout_confluences(), combos(), confluences(), earnings_frames(), main(), publish_dive_zone() (+17 more)

### Community 60 - "numpy"
Cohesion: 0.15
Nodes (12): bs_price(), fit_error(), implied_vol(), merton_iv(), merton_price(), surface_grid(), entry_range(), _ok() (+4 more)

### Community 61 - "DataFrame"
Cohesion: 0.14
Nodes (11): alpaca_bars(), chunk(), alpaca_daily(), _alpaca_get(), alpaca_keys(), intraday_bars(), latest_trade(), _parse_spells() (+3 more)

### Community 62 - "market_today.py"
Cohesion: 0.16
Nodes (8): breadth(), direction(), headline_drivers(), macro_drivers(), move_z(), _ret(), sector_leaders(), street_view()

### Community 63 - "voice.py"
Cohesion: 0.15
Nodes (12): voice_box(), brief_text(), last2(), _clean(), Command, _component(), mic(), _num() (+4 more)

### Community 65 - "rsi"
Cohesion: 0.29
Nodes (5): rsi(), follow_up(), test_leader_dip_follow_up(), test_rsi_bounds_and_wilder(), test_rsi_matches_reference_formula()

### Community 66 - "run_one"
Cohesion: 0.33
Nodes (3): first_usable(), run_one(), Strategy

### Community 67 - "backtest"
Cohesion: 0.19
Nodes (11): backtest(), latest(), _members(), plus_frames(), signal_frames(), six_month_gain(), test_dive_zone_live_reading_matches_the_backtest_signal(), _panel() (+3 more)

### Community 69 - "json"
Cohesion: 0.29
Nodes (5): api_key(), available(), _default(), stream_answer(), stream_report()

### Community 70 - "Phone alerts (free, through ntfy)"
Cohesion: 0.29
Nodes (6): Each user (in the app), Keeping it running, One-time setup (about 3 minutes), Phone alerts and the threat level, Phone alerts (free, through ntfy), Portfolio threat level

### Community 71 - "test_voice_import.py"
Cohesion: 0.14
Nodes (9): claude_positions(), clean_rows(), _json_array(), ocr_text(), parse_positions(), _to_float(), clean_text(), test_claude_reply_is_cleaned() (+1 more)

### Community 72 - "store.py"
Cohesion: 0.20
Nodes (12): auth_configured(), cloud_all(), _cloud_read(), _cloud_write(), hash_id(), _headers(), identity(), _secrets() (+4 more)

### Community 73 - "daily_cash"
Cohesion: 0.11
Nodes (9): 3. A cash-timing shortcut in the engine (fixed: see section 8), daily_cash(), panel_adx(), panel_atr(), run(), stats(), test_engine_cash_returns_split_at_the_open(), test_money_set_aside_for_an_unfilled_buy_sits_out_of_spy_that_day() (+1 more)

### Community 74 - "test_catalyst_lab.py"
Cohesion: 0.21
Nodes (10): breadth(), panel(), test_after_close_report_reacts_next_session_and_features_ignore_later_prices(), test_breadth_counts_members_only_and_ignores_later_days(), test_breadth_flags_a_washout_day(), test_earnings_frame_reports_five_year_average_eps(), test_falling_knife_gets_no_reversal_credit(), test_first_in_takes_one_entry_per_episode() (+2 more)

### Community 77 - "test_catalyst_lab.py"
Cohesion: 0.12
Nodes (10): theme_turn(), Play, radar(), stage(), stage_history(), stats(), Theme, test_speculation_stage_history_uses_only_past_prices() (+2 more)

### Community 78 - "alerts.py"
Cohesion: 0.13
Nodes (18): compose(), holding_exits(), new_topic(), run(), send(), signal_lines(), threat_line(), todays_signals() (+10 more)

### Community 79 - "2. How the Speculation Radar finds themes, and whether that works"
Cohesion: 0.13
Nodes (14): 1. Improving Dive Zone, Breakout Rider and the ranking, 2. How the Speculation Radar finds themes, and whether that works, 3. Your idea: a "low bar" earnings beat in a beaten-down growth sector, As a portfolio, Dive Zone (as is: 20.5%/yr pick, Sharpe 1.20; 27.6%/yr grade, Sharpe 1.13), Edge lab: strategy research, round 2 (Nov 14 2026), Firing now (as of Nov 13 2026), How big is a breakthrough? (+6 more)

### Community 80 - "color"
Cohesion: 0.17
Nodes (8): overview(), color(), day_color(), mode(), setup(), _template(), theme_css(), _waves()

### Community 81 - "scanner.py"
Cohesion: 0.12
Nodes (20): stat(), tile(), breakout_tab(), card(), get_universe(), leader_dip_tab(), log_prices(), log_signals() (+12 more)

### Community 82 - "levels.py"
Cohesion: 0.22
Nodes (6): nearest_levels(), pivots(), rsi_bearish_divergence(), sr_zones(), weekly_trend(), test_levels_zones_and_divergence()

### Community 83 - "load"
Cohesion: 0.22
Nodes (5): prices(), download(), get(), load(), all_tickers()

### Community 84 - "ratings.py"
Cohesion: 0.15
Nodes (11): _blend(), price_components(), ratings(), score_list(), sector_context(), sector_rank(), shark_score(), to_gics() (+3 more)

### Community 85 - "test_store.py"
Cohesion: 0.13
Nodes (16): Identity, load(), _local_path(), _read_file(), save(), FakeResp, test_accounts_are_separate(), test_cloud_outage_raises() (+8 more)

### Community 86 - "Voice commands and screenshot import"
Cohesion: 0.50
Nodes (3): "Hey SharkFin" (sidebar, every page), Import from a screenshot (Portfolio), Voice commands and screenshot import

### Community 87 - "test_leaks.py"
Cohesion: 0.28
Nodes (6): _panel(), test_a_stock_that_stops_trading_sells_when_that_is_known(), test_factor_replay_keeps_a_holding_that_stops_trading_in_the_average(), test_limit_fill_and_target_on_the_same_bar_do_not_both_count(), test_negative_shifts_are_only_trade_outcomes(), test_nothing_is_back_filled()

### Community 88 - "sp500_table"
Cohesion: 0.33
Nodes (5): all_symbols(), nasdaq100(), search(), sp500_table(), universe()

### Community 90 - "streamlit"
Cohesion: 0.18
Nodes (22): backtest_summary(), both_view(), br_signals(), breakout_view(), dive_zone_view(), kpis(), lab_table(), ld_signals() (+14 more)

### Community 92 - "ping"
Cohesion: 0.10
Nodes (19): concurrency, cancel-in-progress, group, SUPABASE_KEY, SUPABASE_URL, jobs, ping, name (+11 more)

### Community 93 - "numpy"
Cohesion: 0.10
Nodes (18): crash_odds(), features_from_fits(), forward_record(), load(), load_csv(), market_inputs(), merton_skew(), network_layout() (+10 more)

### Community 97 - "missed_recently"
Cohesion: 0.18
Nodes (7): 2. The live scan matches the backtest, drop_recent_misses(), missed_recently(), misses_from_histories(), recent_miss(), report_days(), test_missed_recently_covers_the_same_sessions_as_the_backtest()

### Community 98 - "fakes.py"
Cohesion: 0.16
Nodes (18): analyst_data(), _base_info(), download_ohlcv(), download_prices(), earnings_history(), financials(), history(), info() (+10 more)

### Community 102 - "opex_days"
Cohesion: 0.43
Nodes (3): opex_days(), opex_week(), test_opex_is_the_third_friday_or_the_day_before_a_holiday()

## Knowledge Gaps
- **8 isolated node(s):** `Core Longs Screen`, `Could Run Screen`, `GARCH(1,1) Filtered Historical Simulation`, `Strategy Returns Research Data`, `Valuation Lab (DCF, Reverse DCF, Monte Carlo DCF)` (+3 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 728 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **17 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `sp500_members()` connect `predictions.py` to `pandas`, `fakes.py`, `neuro_lab.py`, `data.py`, `load`, `Results`, `catalyst_lab.py`, `growth_lab.py`, `numpy`, `DataFrame`?**
  _High betweenness centrality (0.016) - this node is a cross-community bridge._
- **What connects `Core Longs Screen`, `Could Run Screen`, `GARCH(1,1) Filtered Historical Simulation` to the rest of the system?**
  _8 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Valuation & Quality Scores` be split into smaller, more focused modules?**
  _Cohesion score 0.05401234567901234 - nodes in this community are weakly interconnected._
- **Why does `publish()` connect `frontier_build.py` to `store.py`, `pickle`, `pandas`, `numpy`?**
  _High betweenness centrality (0.014) - this node is a cross-community bridge._
- **Should `pickle` be split into smaller, more focused modules?**
  _Cohesion score 0.12681159420289856 - nodes in this community are weakly interconnected._
- **Why does `test_router_only_learns_from_finished_days()` connect `nq_regimes.py` to `walkforward.py`, `numpy`?**
  _High betweenness centrality (0.014) - this node is a cross-community bridge._
- **Should `sec_lab.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08695652173913043 - nodes in this community are weakly interconnected._