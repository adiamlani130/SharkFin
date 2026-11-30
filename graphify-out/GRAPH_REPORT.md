# Graph Report - SharkFin  (2026-11-30)

## Corpus Check
- 94 files · ~185,443 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 68 file(s) not represented in the graph (top: .csv 66, (none) 1, .toml 1)
- WARNING: 68 of 177 files seen (38%) have no supported extractor and are missing from this graph entirely. It may look complete while representing only part of the codebase.

## Summary
- 2134 nodes · 5543 edges · 109 communities (82 shown, 27 thin omitted)
- Extraction: 97% EXTRACTED · 3% INFERRED · 0% AMBIGUOUS · INFERRED: 165 edges (avg confidence: 0.85)
- Token cost: 156,881 input · 0 output

## Graph Freshness
- Built from commit: `c2416c28`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- Valuation & Quality Scores
- _cached_panel
- sec_lab.py
- builder.py
- App Pages & Landing Animation
- Return Forecasting Models
- fakes.py
- neuro_lab.py
- breakout_rider.py
- catalysts_view
- day_night.py
- live.py
- DataFrame
- strategy_lab.py
- DataFrame
- test_app.py
- streamlit
- overnight_lab.py
- nq_regimes.py
- Genome
- sharkfin/portfolio.py
- surface
- factors.py
- catalyst_lab.py
- steps
- growth_lab.py
- nq_gex_plays.py
- sp500_members
- nq_lab.py
- Day
- leader_dip.py
- run
- indicators.py
- pandas
- assess
- Sign-in and private portfolios: setup
- load_scan
- Evolving trading strategies with NEAT, plus Merton jump-diffusion (Nov 2026)
- drivers.py
- MCP Servers
- Current Logo
- 3. Results
- walkforward.py
- main
- Offline Test Design
- test_core.py
- backtest.py
- ui.py
- sharkfin/playbook.py
- Results
- edge_lab.py
- targets.py
- market_today.py
- voice.py
- test_voice_import.py
- follow_up
- sentiment.py
- frontier_build.py
- json
- Phone alerts (free, through ntfy)
- test_voice_import.py
- store.py
- daily_cash
- test_catalyst_lab.py
- alerts.py
- 2. How the Speculation Radar finds themes, and whether that works
- research.py
- scanner.py
- levels.py
- test_nq_lab.py
- ratings.py
- test_store.py
- Voice commands and screenshot import
- describe
- neat_core.py
- app_pages/playbook.py
- ping
- numpy
- overnight_data.py
- swing_choice
- pathlib
- _fetch_prices
- GarchFit
- raw_features
- _intraday_ttl
- Neat
- opex_days
- OverlayTask
- TimingTask
- technical_signal
- swing_returns
- hurst_exponent

## God Nodes (most connected - your core abstractions)
1. `Financials` - 39 edges
2. `ttl_cache()` - 39 edges
3. `_line()` - 28 edges
4. `build_tab()` - 25 edges
5. `catalysts_view()` - 25 edges
6. `main()` - 25 edges
7. `quality_metrics()` - 22 edges
8. `_sw()` - 22 edges
9. `main()` - 21 edges
10. `backtest()` - 21 edges

## Surprising Connections (you probably didn't know these)
- `7. What to re-run later` --references--> `spread_job()`  [INFERRED]
  docs/OVERNIGHT_LAB.md → sharkfin/overnight_data.py
- `Rules` --references--> `sp500_members()`  [INFERRED]
  docs/GROWTH_LAB.md → sharkfin/data.py
- `How the backtests avoid leakage` --references--> `run()`  [INFERRED]
  docs/NQ_STRATEGY_LAB.md → sharkfin/walkforward.py
- `Code` --references--> `save_list()`  [INFERRED]
  docs/SIGN_IN_SETUP.md → sharkfin/ui.py
- `Code` --references--> `init_state()`  [INFERRED]
  docs/SIGN_IN_SETUP.md → sharkfin/ui.py

## Import Cycles
- None detected.

## Hyperedges (group relationships)
- **Three Researched Swing/Intraday Strategies in Combined Plan** — readme_leader_dip_plus_7, readme_tech_breakout_rider, readme_tqqq_day_night, readme_combined_plan [EXTRACTED 1.00]
- **Far-to-Near Swell Rendering Pipeline** — sharkfin_assets_ocean_draw, sharkfin_assets_ocean_surface, sharkfin_assets_ocean_fillbelow, sharkfin_assets_ocean_reach, sharkfin_assets_ocean_swell [EXTRACTED 1.00]
- **Backtest Integrity Safeguards** — readme_sliding_walk_forward, readme_no_lookahead_leak_test, readme_point_in_time_sp500 [INFERRED 0.85]

## Communities (109 total, 27 thin omitted)

### Community 0 - "Valuation & Quality Scores"
Cohesion: 0.05
Nodes (33): core_long_checklist(), net_buyback_yield(), altman_z(), dcf(), DCFResult, default_growth(), fair_value_summary(), Financials (+25 more)

### Community 1 - "_cached_panel"
Cohesion: 0.09
Nodes (18): _cached_panel(), _copy(), _earnings_fresh(), _earnings_from_disk(), earnings_history(), _earnings_to_disk(), market_status(), news() (+10 more)

### Community 2 - "sec_lab.py"
Cohesion: 0.09
Nodes (26): _Client, dilution_table(), _era(), full_text(), future_dates(), headline_class(), main(), pdufa_dates() (+18 more)

### Community 3 - "builder.py"
Cohesion: 0.05
Nodes (50): market_beta(), _add(), C(), _close(), compare_templates(), condition_mask(), describe(), describe_strategy() (+42 more)

### Community 4 - "App Pages & Landing Animation"
Cohesion: 0.06
Nodes (40): SharkFin README, AI Analyst Research Note (Claude), Alpaca Market Data (read-only), Combined Plan (50/20/30), Core Longs Screen, Could Run Screen, Forecasts Page (Walk-forward Ensemble), GARCH(1,1) Filtered Historical Simulation (+32 more)

### Community 5 - "Return Forecasting Models"
Cohesion: 0.09
Nodes (16): ArimaModel, BayesianDrift, DampedTrendETS, ensemble_forecast(), fit_garch(), nll(), ForecastResult, _garch_recursion() (+8 more)

### Community 6 - "fakes.py"
Cohesion: 0.16
Nodes (18): analyst_data(), _base_info(), download_ohlcv(), download_prices(), financials(), history(), info(), install() (+10 more)

### Community 7 - "neuro_lab.py"
Cohesion: 0.24
Nodes (6): evolve(), _fit(), load_px(), sharpe(), StatArbTask, stats_of()

### Community 8 - "breakout_rider.py"
Cohesion: 0.18
Nodes (10): backtest(), latest(), qqq_gate(), signal_frames(), stock_status(), tech_universe(), walk_forward(), evaluate() (+2 more)

### Community 9 - "catalysts_view"
Cohesion: 0.10
Nodes (19): stat(), tile(), catalysts_view(), _filings(), switch_strip(), card(), pct(), stage_pill() (+11 more)

### Community 10 - "day_night.py"
Cohesion: 0.11
Nodes (18): backtest(), bands(), close_location(), day_leg(), decision_location(), hold_after_check(), leg_stats(), night_leg() (+10 more)

### Community 11 - "live.py"
Cohesion: 0.14
Nodes (12): download_ohlcv(), ttl_cache(), breakout_today(), dive_zone_latest(), dive_zone_misses(), leader_dip_today(), sector_ret3(), sp500_ohlcv() (+4 more)

### Community 12 - "DataFrame"
Cohesion: 0.10
Nodes (21): _col(), core_long_screen(), could_run(), earnings_beat_flag(), earnings_summary(), filing_change(), html_to_text(), insider_summary() (+13 more)

### Community 13 - "strategy_lab.py"
Cohesion: 0.16
Nodes (14): build_tab(), _cat(), catalyst_tab(), condition_rows(), _load(), _pct_cols(), _remove(), rules_key() (+6 more)

### Community 14 - "DataFrame"
Cohesion: 0.10
Nodes (18): alpaca_bars(), chunk(), alpaca_daily(), _alpaca_get(), alpaca_keys(), _edgar_filings(), intraday_bars(), latest_trade() (+10 more)

### Community 15 - "test_app.py"
Cohesion: 0.23
Nodes (18): _ok(), _page(), _scanned(), test_forecast_drivers_change_with_the_timeframe(), test_news_catalysts_view_and_10k_compare(), test_news_flags_big_beats(), test_playbook_every_view_and_scan(), test_research_target_and_entry_tab() (+10 more)

### Community 16 - "streamlit"
Cohesion: 0.12
Nodes (9): render(), _tone_line(), alerts_box(), checklist(), disclaimer(), fetch_all(), hero(), _load() (+1 more)

### Community 17 - "overnight_lab.py"
Cohesion: 0.09
Nodes (29): boats_night(), classify(), decomposition(), earnings_paths(), earnings_table(), _hour_vwap(), lead_lag(), _load() (+21 more)

### Community 18 - "nq_regimes.py"
Cohesion: 0.12
Nodes (17): _allowed(), _bands(), catalogue(), cell_names(), _cut(), day_matrix(), day_router(), fear_bounce() (+9 more)

### Community 19 - "Genome"
Cohesion: 0.23
Nodes (5): genome_from_json(), Conn, Genome, Innovations, Node

### Community 20 - "sharkfin/portfolio.py"
Cohesion: 0.15
Nodes (13): _cluster_var(), compare_allocations(), efficient_frontier(), expected_returns(), hrp(), max_sharpe(), min_variance(), _portfolio_stats() (+5 more)

### Community 21 - "surface"
Cohesion: 0.09
Nodes (20): download(), surface(), summary(), bs_price(), calibrate_surface(), resid(), safe(), cumulant_functions() (+12 more)

### Community 22 - "factors.py"
Cohesion: 0.11
Nodes (21): backtest_price_composite(), composite_scores(), earnings_factor_frame(), _earnings_table(), explain(), falling_knife(), fundamental_factor_frame(), is_cyclical() (+13 more)

### Community 23 - "catalyst_lab.py"
Cohesion: 0.09
Nodes (23): beat_model(), breadth_setups(), earnings_events(), _earnings_table(), entry_delay_table(), fda_study(), fda_table(), first_in() (+15 more)

### Community 24 - "steps"
Cohesion: 0.06
Nodes (30): permissions, runs-on, steps, timeout-minutes, concurrency, cancel-in-progress, group, default (+22 more)

### Community 25 - "growth_lab.py"
Cohesion: 0.14
Nodes (20): breakout(), bucket_table(), crash_events(), crash_guards(), dive_zone(), earnings_horizons(), entry_zones(), fear_buyer() (+12 more)

### Community 26 - "nq_gex_plays.py"
Cohesion: 0.13
Nodes (14): bs(), _call_wall_fade(), _days(), fly_trades(), value(), move_vs_implied(), _neg_gamma_breakout(), _opex_fly() (+6 more)

### Community 27 - "sp500_members"
Cohesion: 0.14
Nodes (10): get_universe(), prices(), all_symbols(), nasdaq100(), search(), sp500_ever(), universe(), download() (+2 more)

### Community 28 - "nq_lab.py"
Cohesion: 0.15
Nodes (25): buy_hold(), dip_in_calm(), donchian(), ema(), ema_cross(), ema_pullback(), ema_vix_sized(), gex_pct() (+17 more)

### Community 29 - "Day"
Cohesion: 0.13
Nodes (16): bollinger_fade(), bracket(), Day, day_long_only(), ema_cross_5m(), _ema_rows(), _filter(), gap_fade() (+8 more)

### Community 31 - "leader_dip.py"
Cohesion: 0.07
Nodes (37): _align(), backtest(), _band(), bundled_misses(), drop_recent_misses(), latest(), market_on(), _members() (+29 more)

### Community 32 - "run"
Cohesion: 0.11
Nodes (17): Data: what was real and what was approximated, Day-trade results (test years Apr 2019 to Oct 2026), Does GEX shrink the day? Yes, Fear day long, checked, How the backtests avoid leakage, How the strategies that held up work, NQ strategy lab: results (October 2026), Part 2: GEX and VIX as a daily playbook (+9 more)

### Community 33 - "indicators.py"
Cohesion: 0.15
Nodes (19): build_features(), adx(), atr(), bollinger(), compute_all(), donchian(), ema(), macd() (+11 more)

### Community 34 - "pandas"
Cohesion: 0.26
Nodes (10): breadth(), panel(), test_after_close_report_reacts_next_session_and_features_ignore_later_prices(), test_breadth_counts_members_only_and_ignores_later_days(), test_breadth_flags_a_washout_day(), test_falling_knife_gets_no_reversal_credit(), test_first_in_takes_one_entry_per_episode(), test_kalshi_uses_the_next_meeting_and_market_codes() (+2 more)

### Community 35 - "assess"
Cohesion: 0.17
Nodes (12): assess(), level_of(), next_earnings(), portfolio_returns(), _ramp(), _prices(), test_calm_portfolio_is_low(), test_crash_concentration_and_market_stress_is_high() (+4 more)

### Community 36 - "Sign-in and private portfolios: setup"
Cohesion: 0.11
Nodes (13): 1. Supabase (about 3 minutes), 2. Google sign-in (about 5 minutes), 3. Streamlit secrets, Code, Moving to your own domain later, Sign-in and private portfolios: setup, price_of(), account_box() (+5 more)

### Community 37 - "load_scan"
Cohesion: 0.16
Nodes (8): load_scan(), _is_empty(), prefetch(), deco(), cached(), wrapper(), fresh(), test_prefetch_skips_cached_reports_progress_and_stops_on_interrupt()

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

### Community 42 - "3. Results"
Cohesion: 0.07
Nodes (26): 1. What actually changes on Sunday Dec 6, 23-Hour Trading: Where the Edges Are (and Where They Aren't), 2. Data and the honesty rules, 3.10 S&P 500 "overnight winners" keep winning overnight, 3.11 Leveraged ETFs at night, 3.1 Nights carry the market (daily, 1993-2026), 3.2 Where inside the night the money is made (hourly, 2016-2026), 3.3 Can you harvest it? (+18 more)

### Community 43 - "walkforward.py"
Cohesion: 0.11
Nodes (13): gate_grid(), _day(), Fold, folds(), grid(), _neighbours(), pick(), run() (+5 more)

### Community 44 - "main"
Cohesion: 0.08
Nodes (17): catalogue(), main(), atr(), deflated_sharpe(), fetch(), first_usable(), _folds_beating_cash(), intraday_frames() (+9 more)

### Community 47 - "test_core.py"
Cohesion: 0.08
Nodes (17): earnings_history(), _earn_table(), test_alpaca_bars_retries_a_failed_span_and_never_returns_a_holed_history(), run(), test_drawdown_simple(), test_earnings_factors_use_only_past_reports(), test_factor_replay_with_earnings(), test_failed_downloads_are_remembered_briefly_and_keep_the_last_good_answer() (+9 more)

### Community 48 - "backtest.py"
Cohesion: 0.31
Nodes (5): compare(), positions(), run(), Strategy, test_backtest_no_lookahead()

### Community 49 - "ui.py"
Cohesion: 0.09
Nodes (23): overview(), clean_text(), asset(), color(), compact_frame(), day_color(), _finite(), fmt_big() (+15 more)

### Community 50 - "sharkfin/playbook.py"
Cohesion: 0.16
Nodes (14): best_weights(), correlations(), drawdowns(), _grid(), growth(), load(), mix(), sleeve() (+6 more)

### Community 52 - "Results"
Cohesion: 0.18
Nodes (10): Caveats, Entry ranges, Growth lab (Nov 2026), Results, Rules, Strategies (graded Oct 2021 to Nov 6 2026), Strategy Lab starting points, Tested and not adopted (+2 more)

### Community 58 - "edge_lab.py"
Cohesion: 0.09
Nodes (29): baseline_events(), _both(), breakout_confluences(), combos(), confluences(), earnings_frames(), load(), main() (+21 more)

### Community 60 - "targets.py"
Cohesion: 0.29
Nodes (4): entry_range(), _ok(), price_target(), rsi_pullback_price()

### Community 62 - "market_today.py"
Cohesion: 0.16
Nodes (8): breadth(), direction(), headline_drivers(), macro_drivers(), move_z(), _ret(), sector_leaders(), street_view()

### Community 63 - "voice.py"
Cohesion: 0.15
Nodes (12): voice_box(), brief_text(), last2(), _clean(), Command, _component(), mic(), _num() (+4 more)

### Community 66 - "sentiment.py"
Cohesion: 0.15
Nodes (12): could_run_tab(), aggregate_sentiment(), BM25, dedupe(), hours_old(), is_noise(), label(), rank_articles() (+4 more)

### Community 67 - "frontier_build.py"
Cohesion: 0.23
Nodes (7): evolve_all(), _genome(), genome_json(), original_s1(), original_s2(), publish(), tag_of()

### Community 69 - "json"
Cohesion: 0.29
Nodes (5): api_key(), available(), _default(), stream_answer(), stream_report()

### Community 70 - "Phone alerts (free, through ntfy)"
Cohesion: 0.29
Nodes (6): Each user (in the app), Keeping it running, One-time setup (about 3 minutes), Phone alerts and the threat level, Phone alerts (free, through ntfy), Portfolio threat level

### Community 71 - "test_voice_import.py"
Cohesion: 0.16
Nodes (9): claude_positions(), clean_rows(), _json_array(), ocr_text(), parse_positions(), _to_float(), test_claude_reply_is_cleaned(), test_oversized_image_refused_before_decoding() (+1 more)

### Community 72 - "store.py"
Cohesion: 0.18
Nodes (13): auth_configured(), cloud_all(), _cloud_read(), _cloud_write(), hash_id(), _headers(), identity(), _secrets() (+5 more)

### Community 73 - "daily_cash"
Cohesion: 0.11
Nodes (12): daily_cash(), panel_adx(), panel_atr(), run(), stats(), _panel(), test_a_stock_that_stops_trading_sells_when_that_is_known(), test_cash_before_the_first_yield_is_not_back_filled() (+4 more)

### Community 77 - "test_catalyst_lab.py"
Cohesion: 0.17
Nodes (8): Play, radar(), stage(), stage_history(), stats(), Theme, test_broken_stage(), test_speculation_stages_follow_the_price_action()

### Community 78 - "alerts.py"
Cohesion: 0.13
Nodes (18): compose(), holding_exits(), new_topic(), portfolio_threat(), run(), send(), signal_lines(), threat_line() (+10 more)

### Community 79 - "2. How the Speculation Radar finds themes, and whether that works"
Cohesion: 0.13
Nodes (14): 1. Improving Dive Zone, Breakout Rider and the ranking, 2. How the Speculation Radar finds themes, and whether that works, 3. Your idea: a "low bar" earnings beat in a beaten-down growth sector, As a portfolio, Dive Zone (as is: 20.5%/yr pick, Sharpe 1.20; 27.6%/yr grade, Sharpe 1.13), Edge lab: strategy research, round 2 (Nov 14 2026), Firing now (as of Nov 13 2026), How big is a breakthrough? (+6 more)

### Community 80 - "research.py"
Cohesion: 0.08
Nodes (19): run_forecast(), index_panel(), peer_table(), sector_etf_prices(), stock_ratings(), zone_study(), lab_walk_forward(), leader_dip_run() (+11 more)

### Community 81 - "scanner.py"
Cohesion: 0.15
Nodes (16): breakout_tab(), factor_backtest(), leader_dip_tab(), log_prices(), log_signals(), market_close(), ratings_tab(), rule_signals() (+8 more)

### Community 82 - "levels.py"
Cohesion: 0.22
Nodes (6): nearest_levels(), pivots(), rsi_bearish_divergence(), sr_zones(), weekly_trend(), test_levels_zones_and_divergence()

### Community 83 - "test_nq_lab.py"
Cohesion: 0.18
Nodes (12): cut(), _market(), _settings(), _signal(), test_bracket_counts_the_stop_when_stop_and_target_share_a_bar(), test_cutting_off_the_future_changes_no_past_result(), test_day_trades_decide_each_bar_from_earlier_bars_only(), test_gex_plays_decide_from_earlier_bars_only() (+4 more)

### Community 84 - "ratings.py"
Cohesion: 0.17
Nodes (9): _blend(), price_components(), ratings(), score_list(), sector_context(), sector_rank(), shark_score(), value_inputs() (+1 more)

### Community 85 - "test_store.py"
Cohesion: 0.15
Nodes (14): Identity, load(), _local_path(), _read_file(), save(), FakeResp, test_accounts_are_separate(), test_cloud_outage_raises() (+6 more)

### Community 86 - "Voice commands and screenshot import"
Cohesion: 0.50
Nodes (3): "Hey SharkFin" (sidebar, every page), Import from a screenshot (Portfolio), Voice commands and screenshot import

### Community 87 - "describe"
Cohesion: 0.50
Nodes (3): describe(), expr(), cb()

### Community 88 - "neat_core.py"
Cohesion: 0.24
Nodes (5): activate(), Config, topo_order(), visit(), test_neat_learns_a_product_rule_and_stays_acyclic()

### Community 90 - "app_pages/playbook.py"
Cohesion: 0.13
Nodes (25): backtest_summary(), both_view(), br_backtest(), br_signals(), breakout_view(), dive_zone_view(), kpis(), lab_table() (+17 more)

### Community 92 - "ping"
Cohesion: 0.10
Nodes (19): concurrency, cancel-in-progress, group, SUPABASE_KEY, SUPABASE_URL, jobs, ping, name (+11 more)

### Community 93 - "numpy"
Cohesion: 0.09
Nodes (25): bs_price(), crash_odds(), features_from_fits(), fit_error(), forward_record(), implied_vol(), load(), load_csv() (+17 more)

### Community 94 - "overnight_data.py"
Cohesion: 0.21
Nodes (12): alpaca_bars(), bars_cached(), one(), fetch(), _get(), news(), quote_samples(), _session() (+4 more)

### Community 95 - "swing_choice"
Cohesion: 0.38
Nodes (4): choices(), my_swing_rules(), swing_choice(), swing_picker()

### Community 96 - "pathlib"
Cohesion: 0.15
Nodes (4): reload_changed_sharkfin(), make_ohlcv(), ohlcv(), price_panel()

### Community 97 - "_fetch_prices"
Cohesion: 0.32
Nodes (7): _fetch_ohlcv(), _fetch_prices(), fetch(), financials(), _naive(), quarterly_financials(), _yf()

### Community 99 - "raw_features"
Cohesion: 0.31
Nodes (3): market_features(), raw_features(), to_cube()

### Community 100 - "_intraday_ttl"
Cohesion: 0.50
Nodes (3): _intraday_ttl(), test_intraday_cache_is_short_while_the_market_is_open(), f()

### Community 102 - "opex_days"
Cohesion: 0.21
Nodes (6): opex_days(), opex_week(), evaluate(), day_view(), known(), test_opex_is_the_third_friday_or_the_day_before_a_holiday()

## Knowledge Gaps
- **8 isolated node(s):** `Core Longs Screen`, `Could Run Screen`, `GARCH(1,1) Filtered Historical Simulation`, `Strategy Returns Research Data`, `Valuation Lab (DCF, Reverse DCF, Monte Carlo DCF)` (+3 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 750 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **27 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `spread_job()` connect `overnight_data.py` to `3. Results`, `pandas`?**
  _High betweenness centrality (0.030) - this node is a cross-community bridge._
- **What connects `Core Longs Screen`, `Could Run Screen`, `GARCH(1,1) Filtered Historical Simulation` to the rest of the system?**
  _8 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `Valuation & Quality Scores` be split into smaller, more focused modules?**
  _Cohesion score 0.05401234567901234 - nodes in this community are weakly interconnected._
- **Why does `7. What to re-run later` connect `3. Results` to `overnight_data.py`?**
  _High betweenness centrality (0.029) - this node is a cross-community bridge._
- **Should `_cached_panel` be split into smaller, more focused modules?**
  _Cohesion score 0.08974358974358974 - nodes in this community are weakly interconnected._
- **Should `sec_lab.py` be split into smaller, more focused modules?**
  _Cohesion score 0.08695652173913043 - nodes in this community are weakly interconnected._
- **Should `builder.py` be split into smaller, more focused modules?**
  _Cohesion score 0.050286058416139714 - nodes in this community are weakly interconnected._