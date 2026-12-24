# Graph Report - SmartNatureWind_v002  (2026-12-24)

> 문서 동기화(`graphify_sync_docs.py`) 후 `graphify_hook.py`가 다시 만든 보고서다. `graph.html`은 동기화 전 산출물이라 수치가 다르다. 엣지 수는 같은 노드 쌍의 링크를 하나로 센 값이다(`graph.json` 링크 11953개).

## Corpus Check
- 212 files · ~215,521 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 18 file(s) not represented in the graph (top: (none) 10, .csv 2, .example 2)

## Summary
- 3626 nodes · 11778 edges · 126 communities (109 shown, 17 thin omitted)
- Extraction: 89% EXTRACTED · 11% INFERRED · 0% AMBIGUOUS · INFERRED: 1319 edges (avg confidence: 0.81)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `d07cc0f4`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `python tools/graphify_hook.py run` after code or doc changes (re-sync docs; no API cost).

## Community Hubs (Navigation)
- CL_A30_LED
- maintenance.md
- 4. 주요 CLI (상세는 Skill 참조)
- run_unit_0204.py
- W10_Web_0204.h
- CT10_Monitor_0204.h · CT10_Ctl_0204.h
- check_i18n.py
- W10_Web_0204.h · CL_C10_ConfigManager::getRootSnapshot()
- graphify_sync_docs.py · AST
- mock_api_0204.py
- Handler
- graph_check.py
- commit_contracts_0204.py
- tool_common_0204.py
- CL_W10_WebAPI
- CT10_Ctl_Basic_0204.cpp
- e2e_ui_browser_check_0204.cjs
- W10_Web_Gemini_0204.cpp
- CL_WF10_WiFiManager
- TM10_TimeMg_0204.h
- check_mock_reset_0204.py
- CT10_Monitor_0204.h
- pio_gzip_0204.py
- A40_Com_Utils_0204.h
- A20_Const_Motion_0204.h
- A40_Com_Utils_0204.h · A40_Com_Utils_0204.h
- graphify_init.py
- CL_N10_NvsManager
- graphify_sync_docs.py
- Doc: Smart Nature Wind (WindScape)
- capture_manual_screenshots_0204.cjs
- fe_minify_0204.cjs
- package.json
- D10_Logger_0204.h
- 998.offline_0204.js
- 200.page.dashboard.js
- 135.util.preview.js
- 033.util.template.js
- 240.page.settings.js
- 250.page.diagnostics.js
- 031.util.dom.js
- 260.page.monitor.js
- 270.page.network.js
- 130.ui.form.js
- 290.page.ai.js
- 290.page.automation.js
- 291.studio.js
- 293.schedule_panel.js
- 999a.nowplaying.js
- 300.page.windprofile.js
- 310.page.rules.js
- 020.i18n.js
- WsClient
- 117.ui.haptic.js
- 035.util.feedback.js
- 040.api.js
- 060.store.js
- 115.ui.eq.js
- 147.ai.live.js
- 150.ui.rule_editor.js
- CL_C10_ConfigManager
- C10_Config_Sch_Util_0204.cpp
- C10_Config_UzProf_Util_0204.cpp
- C10_Config_0204.h
- W10_Web_0204.h · W10_Web_Routes_CRUD_0204.cpp
- CL_CT10_ControlManager
- CT10_Ctl_0204.h · CT10_Ctl_Ctl_0204.cpp
- CT10_Ctl_0204.h · CL_CT10_ControlManager::checkTriggers()
- A20_Const_Sch_0204.h
- CT10_Ctl_0204.h · CT10_Ctl_Comfort_0204.cpp
- ST_CT10_SessionContext_t
- CT10_Ctl_0204.h
- CT10_Ctl_IOWS_0204.cpp
- EN_CT10_trigger_t
- CT10_Ctl_AIPrompt_0204.cpp
- e2e_phase2.py
- CT10_Ctl_AIAction_0204.cpp
- CL_MON_Monitor
- CT10_Monitor_0204.h · ._aggregateSensor()
- CT10_Monitor_0204.h · ._readHeader()
- CT10_Monitor_0204.h · .routeMonitor()
- ST_COLD_Aggregator
- EN_MON_EventType_t
- A20_Const_Sch_0204.h · A20_Const_Sch_0204.h
- S10_Simul_0204.h
- A20_Const_Sys_0204.h
- ST_A20_cfg_jsonFile_t
- CL_P10_PWM
- CL_A40_MutexGuard_Semaphore
- A40_Com_Utils_0204.h · CL_A40_MuxGuard_Critical
- CL_D10_Logger
- CL_M10_MotionLogic
- S10_Simul_0204.h · CL_S10_Simulation::toChartJson()
- CL_S10_Simulation
- S10_Simul_0204.h · CL_S10_Simulation::begin()
- ST_ChartEntry
- W10_Web_Util_0204.cpp
- W10_Web_0204.h · W10_Web_Upload_0204.cpp
- WF10_WiFiMgr_0204.h
- ST_W10_PageEntry_t
- ST_W10_BodyAccum
- enhance_index_links_0204.py
- tool_common_0204.cjs
- 🚀 주요 실행 명령
- e2e_stage8_4.py · e2e_stage8_4.py
- e2e_stage8_4.py
- MockState
- check_doc_format_0204.py
- check_offline_secrets_0204.py
- check_src_header_0204.py
- validate_contracts.py
- graphify_hook.py
- graphify_sync_docs.py · run()
- graphify_sync_docs.py · sync_tests()
- graphify_sync_docs.py · fix_community_names()
- graphify_sync_docs.py · merge_external_types()
- md_links.py
- plan_sync.py
- pre-commit.sh
- progress_audit.py
- sync-agent-configs.py
- test_catalog.py

## God Nodes (most connected - your core abstractions)
1. `CL_CT10_ControlManager` - 217 edges
2. `CL_C10_ConfigManager` - 125 edges
3. `CL_W10_WebAPI` - 106 edges
4. `CL_S10_Simulation` - 104 edges
5. `EN_L10_LOG_INFO` - 97 edges
6. `EN_L10_LOG_ERROR` - 90 edges
7. `CL_MON_Monitor` - 79 edges
8. `t()` - 76 edges
9. `_fetch()` - 73 edges
10. `CL_N10_NvsManager` - 63 edges

## Surprising Connections (you probably didn't know these)
- `msToSecLabel()` --calls--> `t()`  [INFERRED]
  src/v0204/fe/src/html_v0204/js/core/030.util.time.js → src/v0204/fe/src/html_v0204/js/core/020.i18n.js
- `getStateMeta()` --calls--> `t()`  [INFERRED]
  src/v0204/fe/src/html_v0204/js/core/100.ui.badge.js → src/v0204/fe/src/html_v0204/js/core/020.i18n.js
- `getReasonMeta()` --calls--> `t()`  [INFERRED]
  src/v0204/fe/src/html_v0204/js/core/100.ui.badge.js → src/v0204/fe/src/html_v0204/js/core/020.i18n.js
- `_validate()` --calls--> `t()`  [INFERRED]
  src/v0204/fe/src/html_v0204/js/core/150.ui.rule_editor.js → src/v0204/fe/src/html_v0204/js/core/020.i18n.js
- `C10_fromJson_UserProfileItem()` --uses_enum--> `EN_A20_STEP_TYPE_FIXED`  [INFERRED]
  src/v0204/fw/config/C10_Config_UzProf_Util_0204.cpp → src/v0204/fw/core/A20_Const_Sch_0204.h

## Import Cycles
- None detected.

## Communities (126 total, 17 thin omitted)

### Community 190 - "CL_A30_LED"
Cohesion: 0.17
Nodes (6): CL_A30_LED, _lastLedMs, _ledState, _numPixels, _pin, _pixel

### Community 231 - "maintenance.md"
Cohesion: 0.50
Nodes (4): 규칙 준수 여부 점검 (Audit), Doc: /maintenance - 규칙 유지보수 워크플로우, 규칙 고도화 (Improvement), 코드 보완 (Refactor)

### Community 35 - "4. 주요 CLI (상세는 Skill 참조)"
Cohesion: 0.12
Nodes (13): 1. 개발 환경, 2.1 작업 유형별 경로, 2.2 문서 목록, 2. 문서 맵 — 작업 유형별 시작점 (섹션 단위 Read), 4. 주요 CLI (상세는 Skill 참조), 5.1 시작, 5.2 세션 학습 영속화, 5.3 종료 (+5 more)

### Community 109 - "run_unit_0204.py"
Cohesion: 0.13
Nodes (14): 3. 4대 불변 원칙 (위반 시 즉시 리젝트), 원칙 1 — 백엔드 수정 승인, 원칙 2 — Graph-First, 원칙 3 — 정적 에셋 파이프라인, 원칙 4 — 계약 문서 동시 갱신, changed_files(), _dist_stale_warning(), _git_lines() (+6 more)

### Community 19 - "W10_Web_0204.h"
Cohesion: 0.18
Nodes (8): CL_W10_WebAPI::W10_getMenuJson(), CL_W10_WebAPI::W10_guessMime(), CL_W10_WebAPI::W10_loadPagesJson(), CL_W10_WebAPI::W10_registerStaticRoute(), W10_acceptsGzip(), W10_pathEndsWith(), CL_W10_WebAPI::_applyHeaders(), CL_W10_WebAPI::sendText()

### Community 69 - "CT10_Monitor_0204.h · CT10_Ctl_0204.h"
Cohesion: 0.12
Nodes (3): ST_MON_Sensor5Min_t, ST_MON_Wind5Min_t, CL_M10_MotionLogic

### Community 0 - "check_i18n.py"
Cohesion: 0.10
Nodes (17): check_missing(), collect_defined_keys(), collect_defined_keys_by_lang(), collect_used_keys(), find_repo_root(), main(), baseline_limits(), check_bundle_budget() (+9 more)

### Community 37 - "W10_Web_0204.h · CL_C10_ConfigManager::getRootSnapshot()"
Cohesion: 0.16
Nodes (4): CL_C10_ConfigManager::getRootSnapshot(), W10_exactUri(), CL_W10_WebAPI::begin(), W10_getGeminiApiKeySnapshot()

### Community 58 - "graphify_sync_docs.py · AST"
Cohesion: 0.67
Nodes (3): _called(), _func_paths(), paths_of()

### Community 48 - "mock_api_0204.py"
Cohesion: 0.16
Nodes (4): _deep_merge(), main(), _stop(), _watch_stdin()

### Community 18 - "graph_check.py"
Cohesion: 0.06
Nodes (50): _adjacency(), _bridge_sets(), cmd_det(), cmd_metrics(), cmd_queries(), _community_members(), _community_name(), compute_metrics() (+42 more)

### Community 90 - "commit_contracts_0204.py"
Cohesion: 0.18
Nodes (18): add_changelog(), add_revision(), bump_set_version(), bump_version(), _cells(), check_changelog_staged(), _err(), find_repo_root() (+10 more)

### Community 34 - "tool_common_0204.py"
Cohesion: 0.17
Nodes (8): create_run_dir(), find_free_port(), find_repo_root(), load_tool_config(), _merge(), RunDir, strip_jsonc(), _to_bool()

### Community 6 - "CL_W10_WebAPI"
Cohesion: 0.10
Nodes (19): CL_W10_WebAPI, G_W10_MAX_UPLOAD_SIZE, G_W10_PAGES_JSON, s_control, s_menu_state, s_server, s_upFile, s_uploadError (+11 more)

### Community 5 - "CT10_Ctl_Basic_0204.cpp"
Cohesion: 0.12
Nodes (10): _ct10_dhtTask(), _ct10_ensureDhtTask(), _ct10_readDhtOnce(), ST_CT10_DhtCache, dht, hum, lastReadMs, pin (+2 more)

### Community 46 - "e2e_ui_browser_check_0204.cjs"
Cohesion: 0.13
Nodes (15): ADR-0010, listenFree(), ARGS, CFG, DIST_HTML_DIR, { execSync, spawn }, fs, HTML_DIR (+7 more)

### Community 127 - "W10_Web_Gemini_0204.cpp"
Cohesion: 0.11
Nodes (20): EN_W10_AiJobState_t, EN_W10_AI_JOB_DONE, EN_W10_AI_JOB_ERROR, EN_W10_AI_JOB_IDLE, EN_W10_AI_JOB_RUNNING, ST_W10_AiJobSlot_t, enqueuedMs, finishedMs (+12 more)

### Community 63 - "CL_WF10_WiFiManager"
Cohesion: 0.11
Nodes (14): ST_A20_WifiConfig_t, CL_WF10_WiFiManager, G_WF10_BACKOFF_INIT_MS, G_WF10_BACKOFF_MAX_MS, G_WF10_BACKOFF_MUL, G_WF10_MULTI_RUN_TIMEOUT_MS, G_WF10_RECONNECT_MAX, s_lastStaStatus (+6 more)

### Community 17 - "TM10_TimeMg_0204.h"
Cohesion: 0.10
Nodes (19): ST_A20_SystemConfig_t, CL_TM10_TimeManager, s_activeServerIdx, s_lastRequestMs, s_lastSyncMs, s_mutex, s_nextActionMs, s_primary (+11 more)

### Community 45 - "check_mock_reset_0204.py"
Cohesion: 0.31
Nodes (4): main(), _req(), _snapshot(), _strip()

### Community 60 - "CT10_Monitor_0204.h"
Cohesion: 0.25
Nodes (3): _allocPsram(), ST_MON_Snapshot_t, ST_MON_WindRaw_t

### Community 50 - "pio_gzip_0204.py"
Cohesion: 0.12
Nodes (25): build_css_bundle(), build_js_bundle(), build_offline_zip(), _cache_bust_hash(), copy_json_assets(), _emit_bundle_chunk(), _env_flag(), find_project_root() (+17 more)

### Community 16 - "A40_Com_Utils_0204.h"
Cohesion: 0.11
Nodes (36): CL_C10_ConfigManager::loadNvsSpecConfig(), CL_C10_ConfigManager::loadWebPageConfig(), CL_C10_ConfigManager::patchNvsSpecFromJson(), CL_C10_ConfigManager::patchWebPageFromJson(), CL_C10_ConfigManager::toJson_NvsSpec(), CL_C10_ConfigManager::toJson_WebPage(), CL_C10_ConfigManager::patchMotionFromJson(), CL_C10_ConfigManager::patchSystemFromJson() (+28 more)

### Community 40 - "A20_Const_Motion_0204.h"
Cohesion: 0.18
Nodes (5): loop(), ST_A20_MotPirCfg_t, ST_A20_MotSimCfg_t, ST_A20_MotTiming_t, ST_A20_WifiCredentials_t

### Community 78 - "graphify_init.py"
Cohesion: 0.14
Nodes (13): build_parser(), cmd_build(), cmd_check(), cmd_explain(), cmd_export(), cmd_mcp(), cmd_path(), cmd_query() (+5 more)

### Community 73 - "CL_N10_NvsManager"
Cohesion: 0.06
Nodes (30): CL_N10_NvsManager, G_N10_KEY_AI_AUDIO_SEC, G_N10_KEY_AI_COST, G_N10_KEY_AI_RESET_DATE, G_N10_KEY_AI_TURN_COUNT, G_N10_KEY_AUTO_COMFORT, G_N10_KEY_LAST_PROFILE, G_N10_KEY_LAST_SCHEDULE (+22 more)

### Community 52 - "graphify_sync_docs.py"
Cohesion: 0.09
Nodes (16): _body_range(), _build_file_node_map(), _doc_text(), github_anchor(), header_doc_refs(), _innermost(), _line_starts(), main() (+8 more)

### Community 44 - "Doc: Smart Nature Wind (WindScape)"
Cohesion: 0.29
Nodes (7): Core Wind Metrics**, Doc: Smart Nature Wind (WindScape), Physics Engine Monitoring**, System Status Indicators**, V Fan (DIY USB‑Powered & Simple), V Fan (Noctua NV‑FS1 Fan Kit or DIY), Weather System Status**

### Community 28 - "capture_manual_screenshots_0204.cjs"
Cohesion: 0.17
Nodes (10): captureAll(), { execSync }, fs, HTML_DIR, http, IMG_DIR, JSON_DIR, path (+2 more)

### Community 64 - "fe_minify_0204.cjs"
Cohesion: 0.29
Nodes (5): esbuild, fs, main(), parseArgs(), path

### Community 142 - "package.json"
Cohesion: 0.20
Nodes (10): playwright, description, devDependencies, esbuild@0.28.2, playwright@1.62.1, engines, node, name (+2 more)

### Community 9 - "D10_Logger_0204.h"
Cohesion: 0.10
Nodes (30): setup(), C10_allocSection(), CL_C10_ConfigManager::freeAll(), CL_C10_ConfigManager::queuePendingFree(), CL_CT10_ControlManager::onTriggerPause(), CL_CT10_ControlManager::onTriggerStop(), CL_CT10_ControlManager::setProfileMode(), CL_CT10_ControlManager::startUserProfileByNo() (+22 more)

### Community 84 - "998.offline_0204.js"
Cohesion: 0.12
Nodes (20): applyScenario(), ensureApi(), _offlineKeywordFallback(), exportBackup(), importBackup(), ADR-0002, loadAll(), persistCache() (+12 more)

### Community 24 - "200.page.dashboard.js"
Cohesion: 0.11
Nodes (37): _bindStore(), _calcRemainMs(), _fmtRemain(), _fmtRemainText(), _initAutoComfort(), _loadProfiles(), mount(), _onControlUpdate() (+29 more)

### Community 101 - "135.util.preview.js"
Cohesion: 0.07
Nodes (41): _applyInitial(), _drawOverlay(), _ensurePreviewBuffer(), _exportCsv(), ADR-0005, mount(), _onWsChart(), _pushPoint() (+33 more)

### Community 124 - "033.util.template.js"
Cohesion: 0.21
Nodes (12): mount(), ai(), chart(), diagnostics(), firmware(), logs(), network(), sensors() (+4 more)

### Community 62 - "240.page.settings.js"
Cohesion: 0.14
Nodes (15): asBool(), _bindTabs(), _doReload(), _loadSystem(), mount(), nz(), _onFactoryReset(), _onReload() (+7 more)

### Community 135 - "250.page.diagnostics.js"
Cohesion: 0.47
Nodes (3): mount(), _refresh(), _showConfig()

### Community 130 - "031.util.dom.js"
Cohesion: 0.17
Nodes (10): _loadVersion(), mount(), _onUploadFile(), _onUploadFw(), delegate(), escape(), html(), raw() (+2 more)

### Community 53 - "260.page.monitor.js"
Cohesion: 0.19
Nodes (19): _bindStore(), _eventMarker(), _fmtAxisTime(), _fmtDuration(), _fmtTime(), _loadLiveData(), _loadRetro(), mount() (+11 more)

### Community 96 - "270.page.network.js"
Cohesion: 0.28
Nodes (12): _loadSystemTime(), _loadWifiConfig(), _loadWifiState(), mount(), _onAddSta(), _onConnectSsid(), _onDeleteSta(), _onSaveTime() (+4 more)

### Community 93 - "130.ui.form.js"
Cohesion: 0.14
Nodes (12): _exportJson(), _loadInitial(), mount(), append(), _drawSpark(), _levelClass(), refresh(), render() (+4 more)

### Community 97 - "290.page.ai.js"
Cohesion: 0.09
Nodes (39): _appendMessage(), _loadCostStatus(), mount(), _onClearHistory(), _onLiveToggle(), _onSend(), _onVoiceToggle(), _renderHistory() (+31 more)

### Community 39 - "291.studio.js"
Cohesion: 0.16
Nodes (12): _defaultStep(), _loadProfile(), mount(), _onAddStep(), _onCancel(), _onDeleteStep(), _onMoveStep(), _onSave() (+4 more)

### Community 132 - "293.schedule_panel.js"
Cohesion: 0.38
Nodes (8): _fmtTotal(), _load(), mount(), _onDelete(), _onToggle(), _openEditor(), _render(), _renderScheduleCard()

### Community 71 - "999a.nowplaying.js"
Cohesion: 0.11
Nodes (33): _bindEvents(), cancel(), _formatEndTime(), _formatTime(), getStatus(), init(), mount(), _notify() (+25 more)

### Community 133 - "300.page.windprofile.js"
Cohesion: 0.36
Nodes (7): _load(), mount(), _onAdd(), _onDelete(), _onEdit(), _openEditor(), _renderList()

### Community 175 - "310.page.rules.js"
Cohesion: 0.46
Nodes (5): _load(), mount(), _onEditRule(), _render(), _ruleSummary()

### Community 134 - "020.i18n.js"
Cohesion: 0.22
Nodes (15): start(), _stepFirstBreeze(), _stepLang(), _stepStartNow(), _stepWifi(), applyTo(), getLang(), hasKey() (+7 more)

### Community 92 - "WsClient"
Cohesion: 0.05
Nodes (37): _bindConnectionStatus(), _bindLangToggle(), _bindLastUpdate(), hide(), _remove(), _renderHeaderIndicator(), show(), start() (+29 more)

### Community 148 - "117.ui.haptic.js"
Cohesion: 0.15
Nodes (15): getReasonMeta(), getStateMeta(), finalize(), set(), snapToNearest(), updateUI(), error(), isSupported() (+7 more)

### Community 236 - "035.util.feedback.js"
Cohesion: 0.73
Nodes (5): _clamp(), getGustGuide(), getIntensityGuide(), getVariabilityGuide(), _tr()

### Community 2 - "040.api.js"
Cohesion: 0.05
Nodes (77): ackEvent(), addProfile(), addSchedule(), addWindProfile(), ApiError, buildQuery(), callAiLiveFunction(), cancelControlTimer() (+69 more)

### Community 10 - "060.store.js"
Cohesion: 0.60
Nodes (4): _applyState(), normalizeSession(), refreshNow(), start()

### Community 160 - "115.ui.eq.js"
Cohesion: 0.36
Nodes (7): clear(), push(), render(), renderStatic(), resize(), start(), tick()

### Community 81 - "147.ai.live.js"
Cohesion: 0.17
Nodes (22): _clearSessionTimers(), _emitState(), getTodayDateStr(), _handleClose(), _handleMessage(), _handleToolCall(), isConnecting(), _reportUsageDelta() (+14 more)

### Community 177 - "150.ui.rule_editor.js"
Cohesion: 0.46
Nodes (7): _calcPreview(), _nz(), _renderRuleForm(), _setPath(), showModal(), _rebind(), _validate()

### Community 1 - "CL_C10_ConfigManager"
Cohesion: 0.04
Nodes (47): CL_C10_ConfigManager, _dirty_motion, _dirty_nvsSpec, _dirty_schedules, _dirty_system, _dirty_userProfiles, _dirty_webPage, _dirty_wifi (+39 more)

### Community 55 - "C10_Config_Sch_Util_0204.cpp"
Cohesion: 0.20
Nodes (16): CL_C10_ConfigManager::addScheduleFromJson(), CL_C10_ConfigManager::updateScheduleFromJson(), CL_C10_ConfigManager::patchSchedulesFromJson(), CL_C10_ConfigManager::toJson_Schedules(), CL_C10_ConfigManager::loadSchedules(), CL_C10_ConfigManager::saveSchedules(), C10_fromJson_ScheduleItem(), C10_isSchIdDuplicated() (+8 more)

### Community 32 - "C10_Config_UzProf_Util_0204.cpp"
Cohesion: 0.15
Nodes (20): CL_C10_ConfigManager::addUserProfilesFromJson(), CL_C10_ConfigManager::updateUserProfilesFromJson(), C10_toJson_TriggerRule(), CL_C10_ConfigManager::patchUserProfilesFromJson(), CL_C10_ConfigManager::toJson_UserProfiles(), CL_C10_ConfigManager::loadUserProfiles(), CL_C10_ConfigManager::saveUserProfiles(), C10_isProfileIdDuplicated() (+12 more)

### Community 59 - "C10_Config_0204.h"
Cohesion: 0.13
Nodes (21): CL_C10_ConfigManager::addWindProfileFromJson(), CL_C10_ConfigManager::updateWindProfileFromJson(), C10_hasDupCode(), CL_C10_ConfigManager::patchWindDictFromJson(), CL_C10_ConfigManager::toJson_WindDict(), CL_C10_ConfigManager::loadWindDict(), CL_C10_ConfigManager::saveWindDict(), C10_fromJson_WindPreset() (+13 more)

### Community 25 - "W10_Web_0204.h · W10_Web_Routes_CRUD_0204.cpp"
Cohesion: 0.41
Nodes (3): _crudAccumJson(), _crudExtractTailId(), _crudOnReqEmptyCheck()

### Community 3 - "CL_CT10_ControlManager"
Cohesion: 0.03
Nodes (52): CL_CT10_ControlManager, active, AUTO_COMFORT_INTERVAL_MS, _autoOffLatched, curProfileIndex, curScheduleIndex, _dirtyChart, _dirtyMetrics (+44 more)

### Community 56 - "CT10_Ctl_0204.h · CT10_Ctl_Ctl_0204.cpp"
Cohesion: 0.09
Nodes (26): EN_CT10_RUN_NONE, EN_CT10_session_type_t, EN_CT10_SESSION_AUTO_FULL, EN_CT10_SESSION_AUTO_SELECT, EN_CT10_SESSION_FIXED, EN_CT10_SESSION_NONE, EN_CT10_SESSION_PLAYLIST, EN_CT10_SESSION_PRESET (+18 more)

### Community 29 - "CT10_Ctl_0204.h · CL_CT10_ControlManager::checkTriggers()"
Cohesion: 0.09
Nodes (35): EN_CT10_pause_t, EN_CT10_PAUSE_DI_LOW, EN_CT10_PAUSE_MOTION, EN_CT10_PAUSE_NONE, EN_CT10_PAUSE_TEMP_LOW, EN_CT10_reason_t, EN_CT10_REASON_AUTOOFF_TIME, EN_CT10_REASON_AUTOOFF_TIMER (+27 more)

### Community 49 - "A20_Const_Sch_0204.h"
Cohesion: 0.25
Nodes (8): CL_CT10_ControlManager::startOverridePreset(), ST_A20_ResolvedWind_t, ST_A20_SegmentOverride_t, A20_findPresetIndexByCode(), A20_findStyleIndexByCode(), A20_resetResolvedWindDefault(), CL_S10_Simulation::applyPresetCore(), S20_resolveWindParams()

### Community 21 - "CT10_Ctl_0204.h · CT10_Ctl_Comfort_0204.cpp"
Cohesion: 0.14
Nodes (7): EN_CT10_rc_unit_t, EN_CT10_RC_UNIT_NONE, EN_CT10_RC_UNIT_PRESET, EN_CT10_RC_UNIT_PROFILE, EN_CT10_RC_UNIT_SCHEDULE, CL_CT10_ControlManager::applyRuleComfortStyle(), CL_CT10_ControlManager::setAutoComfort()

### Community 42 - "ST_CT10_SessionContext_t"
Cohesion: 0.08
Nodes (22): ST_CT10_SessionContext_t, activeSchId, activeSchNo, autoSelect, autoSwitchAtMs, autoSwitchReason, currentStepStartMs, endsAt (+14 more)

### Community 11 - "CT10_Ctl_0204.h"
Cohesion: 0.08
Nodes (20): ST_CT10_PausedExec, override, profileIndex, profileSegRt, runSource, triggerRt, valid, EN_CT10_run_source_t (+12 more)

### Community 20 - "CT10_Ctl_IOWS_0204.cpp"
Cohesion: 0.12
Nodes (11): CL_CT10_ControlManager::exportChartJson(), CL_CT10_ControlManager::exportMetricsJson(), CL_CT10_ControlManager::exportSummaryJson(), CT10_WS_applyPolicyFromSystem(), CT10_WS_buildPriorityOrderFromConfig(), CT10_WS_collectPending(), CT10_WS_measurePayloadBytes(), CT10_WS_setBrokers() (+3 more)

### Community 120 - "EN_CT10_trigger_t"
Cohesion: 0.19
Nodes (10): EN_CT10_trigger_t, EN_CT10_TRIGGER_AUTO_COMFORT, EN_CT10_TRIGGER_MANUAL, EN_CT10_TRIGGER_MANUAL_AUTO_FULL, EN_CT10_TRIGGER_MANUAL_AUTO_SELECT, EN_CT10_TRIGGER_NONE, EN_CT10_TRIGGER_SCHEDULE, CL_CT10_ControlManager::findActiveScheduleIndex() (+2 more)

### Community 72 - "CT10_Ctl_AIPrompt_0204.cpp"
Cohesion: 0.39
Nodes (7): buildAIPromptStrict(), buildSpeechHint(), computeSessionHash(), getPromptCacheMutex(), presetCodeToKorean(), handleNaturalLanguageTurnWorker(), W10_appendHistoryAndMessage()

### Community 182 - "e2e_phase2.py"
Cohesion: 0.12
Nodes (34): EN_CT10_rc_action_t, EN_CT10_RC_ACTION_ADJUSTED, EN_CT10_RC_ACTION_HINT, EN_CT10_RC_ACTION_NONE, CL_CT10_ControlManager::markUserManualChange(), _brief(), check(), get_state() (+26 more)

### Community 13 - "CL_MON_Monitor"
Cohesion: 0.04
Nodes (50): CL_MON_Monitor, COLD_CONFIG_CAP, COLD_SENSOR_CAP, COLD_STATE_CAP, COLD_SYSTEM_CAP, COLD_WIND_CAP, PATH_CONFIG, PATH_SENSOR (+42 more)

### Community 61 - "ST_COLD_Aggregator"
Cohesion: 0.11
Nodes (19): ST_COLD_Aggregator, bucketStart, gustCnt, humSum, lastConfigEpochFlushed, lastStateEpochFlushed, lastSystemEpochFlushed, motionCnt (+11 more)

### Community 57 - "EN_MON_EventType_t"
Cohesion: 0.22
Nodes (9): EN_MON_EventType_t, EN_MON_EVENT_AUTOOFF, EN_MON_EVENT_MANUAL_OVERRIDE, EN_MON_EVENT_PAUSE, EN_MON_EVENT_RESUME, EN_MON_EVENT_SESSION_END, EN_MON_EVENT_SESSION_START, EN_MON_EVENT_STATE_CHANGE (+1 more)

### Community 108 - "A20_Const_Sch_0204.h · A20_Const_Sch_0204.h"
Cohesion: 0.05
Nodes (53): EN_A20_segment_mode_t, EN_A20_SEG_MODE_COUNT, EN_A20_SEG_MODE_FIXED, EN_A20_SEG_MODE_PRESET, EN_A20_step_type_t, EN_A20_STEP_TYPE_COUNT, EN_A20_STEP_TYPE_FIXED, EN_A20_STEP_TYPE_PRESET (+45 more)

### Community 103 - "S10_Simul_0204.h"
Cohesion: 0.22
Nodes (11): EN_A20_WindPhase_t, EN_A20_WIND_PHASE_CALM, EN_A20_WIND_PHASE_COUNT, EN_A20_WIND_PHASE_NORMAL, EN_A20_WIND_PHASE_STRONG, clampVal(), getRandom01(), getRandomRange() (+3 more)

### Community 197 - "A20_Const_Sys_0204.h"
Cohesion: 0.06
Nodes (39): ST_A20_CommonAsset_t, isCommon, path, uri, ST_A20_NvsEntry_t, defaultValue, key, type (+31 more)

### Community 51 - "ST_A20_cfg_jsonFile_t"
Cohesion: 0.22
Nodes (9): ST_A20_cfg_jsonFile_t, motion, nvsSpec, schedules, system, userProfiles, webPage, wifi (+1 more)

### Community 95 - "CL_P10_PWM"
Cohesion: 0.12
Nodes (10): ST_A20_FanConfig_t, CL_P10_PWM, G_P10_CURVE_SPAN1, G_P10_CURVE_SPAN2, G_P10_CURVE_SPLIT1, G_P10_CURVE_SPLIT2, G_P10_CURVE_ZERO_THRESHOLD, _state (+2 more)

### Community 113 - "CL_A40_MutexGuard_Semaphore"
Cohesion: 0.25
Nodes (4): CL_A40_MutexGuard_Semaphore, _acquired, _caller, _mutexPtr

### Community 534 - "A40_Com_Utils_0204.h · CL_A40_MuxGuard_Critical"
Cohesion: 0.30
Nodes (3): CL_A40_MuxGuard_Critical, _flagSpinlock, Dirty_clearAtomic()

### Community 14 - "CL_D10_Logger"
Cohesion: 0.11
Nodes (12): CL_D10_Logger, BUFFER_SIZE, _logLevel, s_buffer, s_bufMux, s_count, s_head, s_wsLogs (+4 more)

### Community 85 - "CL_M10_MotionLogic"
Cohesion: 0.16
Nodes (8): CL_M10_MotionLogic, _onChange, _pir, s_stateMutex, _state, ST_M10_MotionState_t, ST_M10_PIR_rt_t, T_M10_OnChangeCallback_t

### Community 105 - "S10_Simul_0204.h · CL_S10_Simulation::toChartJson()"
Cohesion: 0.19
Nodes (3): CL_S10_Simulation::patchFromJson(), CL_S10_Simulation::toChartJson(), CL_S10_Simulation::toJson()

### Community 4 - "CL_S10_Simulation"
Cohesion: 0.03
Nodes (61): CL_S10_Simulation, active, avgWindCached, baseMaxWind, baseMinWind, CHART_CAPACITY, currentWindSpeed, _fanCfgSnap (+53 more)

### Community 138 - "ST_ChartEntry"
Cohesion: 0.18
Nodes (11): ST_ChartEntry, gust_active, intensity, preset_index, pwm_duty, target_wind, thermal_active, timestamp (+3 more)

### Community 31 - "W10_Web_Util_0204.cpp"
Cohesion: 0.39
Nodes (15): _ctlAccumJson(), _ctlOnReqEmptyCheck(), _netAccumJson(), _sessAccumJson(), _sessOnReqEmptyCheck(), _routeMotionPatchBody(), _routeSystemPatchBody(), CL_W10_WebAPI::appendBody() (+7 more)

### Community 88 - "WF10_WiFiMgr_0204.h"
Cohesion: 0.27
Nodes (8): _netOnReqEmptyCheck(), _routeWifiConfigPatchBody(), _w10_compareSemVer(), EN_WF10_req_result_t, EN_WF10_REQ_COALESCED, EN_WF10_REQ_FAILED, EN_WF10_REQ_OK, CL_WF10_WiFiManager::requestReconnect()

### Community 7 - "ST_W10_PageEntry_t"
Cohesion: 0.17
Nodes (10): ST_W10_MenuState_t, main_path, pages_sorted, ST_W10_PageEntry_t, enable, isMain, label, order (+2 more)

### Community 67 - "ST_W10_BodyAccum"
Cohesion: 0.50
Nodes (4): ST_W10_BodyAccum, buf, cap, written

### Community 116 - "enhance_index_links_0204.py"
Cohesion: 0.18
Nodes (7): build_anchor_map(), find_block(), github_anchor(), linkify_block(), main(), process_doc(), verify_anchors()

### Community 36 - "tool_common_0204.cjs"
Cohesion: 0.24
Nodes (9): merge(), createRunDir(), DEFAULTS, ENV_MAP, fs, loadToolConfig(), path, stamp() (+1 more)

### Community 41 - "🚀 주요 실행 명령"
Cohesion: 0.14
Nodes (14): 1. 프론트엔드 번들링 & 배포 스테이징, 2-1. 통합 정적 게이트 (`test_unit/`), 2. CI / 품질 검증 게이트, 3. 스펙·계약·검증 문서 관리 (`docs/`), 4. 브라우저 UI E2E (`test_e2e/`), 5. 실기 장치 E2E (`test_device/`, 장치 연결 시), 6. 지식 그래프 (`graphify-out/`, 저장소 루트 `tools/`), 📒 Runbook — 변경 유형별 실행 순서 (+6 more)

### Community 47 - "e2e_stage8_4.py · e2e_stage8_4.py"
Cohesion: 0.20
Nodes (16): _diag(), _heap_avg(), main(), _mask(), post_gemini(), submit_gemini(), test_add_profile(), test_forbidden() (+8 more)

### Community 15 - "e2e_stage8_4.py"
Cohesion: 0.15
Nodes (8): _headers(), _http(), _post_gemini_raw(), _Resp, test_rate_limit(), test_stack_hwm(), _loop(), _wait_job()

### Community 12 - "check_doc_format_0204.py"
Cohesion: 0.21
Nodes (14): check_doc(), check_dup(), check_map_sync(), Findings, layer_of(), main(), parse(), _rel() (+6 more)

### Community 27 - "check_offline_secrets_0204.py"
Cohesion: 0.33
Nodes (9): default_targets(), _is_allowed(), _is_data_file(), _is_sensitive(), _is_target_rel(), main(), scan_bytes(), scan_text() (+1 more)

### Community 22 - "check_src_header_0204.py"
Cohesion: 0.23
Nodes (14): all_targets(), check_diff(), check_file(), _field_line(), header_block(), is_tool(), main(), normalized() (+6 more)

### Community 23 - "validate_contracts.py"
Cohesion: 0.38
Nodes (8): _api_docs(), check_ai_limits(), check_api_paths(), check_fsm_names(), check_spa_schema(), find_repo_root(), main(), _read()

### Community 38 - "graphify_hook.py"
Cohesion: 0.17
Nodes (14): _build_report(), drop_cosmetic_churn(), git(), git_dir(), _graph_key(), install(), _is_doc_node(), launch_background() (+6 more)

### Community 66 - "graphify_sync_docs.py · run()"
Cohesion: 0.12
Nodes (20): _api_base(), build_tid_map(), _build_uri_to_route_files(), collect_docs(), find_cpp_defs(), _link(), _node_id(), _norm() (+12 more)

### Community 79 - "graphify_sync_docs.py · sync_tests()"
Cohesion: 0.17
Nodes (6): _code_shaped(), _key(), Resolver, sync_tests(), add(), _tids()

### Community 54 - "md_links.py"
Cohesion: 0.16
Nodes (16): anchors_of(), _bkey(), broken_links(), build_maps(), cmd_check(), cmd_rewrite(), cmd_where(), github_anchor() (+8 more)

### Community 100 - "plan_sync.py"
Cohesion: 0.20
Nodes (13): allow_list(), commit_cell(), find_plan_phases(), git(), main(), parse_phases(), plan_refs_key(), read_commits() (+5 more)

### Community 43 - "progress_audit.py"
Cohesion: 0.29
Nodes (7): audit(), latest(), main(), run_backlog_checks(), sections(), strip_code(), table_rows()

### Community 26 - "sync-agent-configs.py"
Cohesion: 0.27
Nodes (11): convert_rule(), convert_workflow(), extract_globs(), main(), _prune_orphans(), split_frontmatter(), sync_rules(), sync_skills() (+3 more)

### Community 65 - "test_catalog.py"
Cohesion: 0.29
Nodes (7): build_table(), code_items(), doc_items(), doc_paths(), _key(), main(), _rel()

## Knowledge Gaps
- **409 isolated node(s):** `_dirty_motion`, `_dirty_nvsSpec`, `_dirty_schedules`, `_dirty_system`, `_dirty_userProfiles` (+404 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 815 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **17 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `CL_CT10_ControlManager` connect `CL_CT10_ControlManager` to `CL_C10_ConfigManager`, `CL_S10_Simulation`, `CT10_Ctl_Basic_0204.cpp`, `CL_W10_WebAPI`, `D10_Logger_0204.h`, `CT10_Ctl_0204.h`, `A40_Com_Utils_0204.h`, `CT10_Ctl_IOWS_0204.cpp`, `CT10_Ctl_0204.h · CT10_Ctl_Comfort_0204.cpp`, `CT10_Ctl_0204.h · CL_CT10_ControlManager::checkTriggers()`, `W10_Web_0204.h · CL_C10_ConfigManager::getRootSnapshot()`, `ST_CT10_SessionContext_t`, `A20_Const_Sch_0204.h`, `CT10_Ctl_0204.h · CT10_Ctl_Ctl_0204.cpp`, `CT10_Monitor_0204.h · CT10_Ctl_0204.h`, `CT10_Ctl_AIPrompt_0204.cpp`, `CL_P10_PWM`, `W10_Web_0204.h · .routeControl()`, `EN_CT10_trigger_t`, `e2e_phase2.py`?**
  _High betweenness centrality (0.119) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `CL_CT10_ControlManager` (e.g. with `.routeChartHistory()` and `.routeControl()`) actually correct?**
  _`CL_CT10_ControlManager` has 9 INFERRED edges - model-reasoned connections that need verification._
- **What connects `_dirty_motion`, `_dirty_nvsSpec`, `_dirty_schedules` to the rest of the system?**
  _400 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `4. 주요 CLI (상세는 Skill 참조)` be split into smaller, more focused modules?**
  _Cohesion score 0.12380952380952381 - nodes in this community are weakly interconnected._
- **Why does `t()` connect `020.i18n.js` to `200.page.dashboard.js`, `240.page.settings.js`, `999a.nowplaying.js`, `147.ai.live.js`, `WsClient`, `130.ui.form.js`, `270.page.network.js`, `290.page.ai.js`, `135.util.preview.js`, `033.util.template.js`, `031.util.dom.js`, `293.schedule_panel.js`, `300.page.windprofile.js`, `250.page.diagnostics.js`, `117.ui.haptic.js`, `310.page.rules.js`, `150.ui.rule_editor.js`, `035.util.feedback.js`?**
  _High betweenness centrality (0.047) - this node is a cross-community bridge._
- **Are the 8 inferred relationships involving `CL_S10_Simulation` (e.g. with `.tickOverride()` and `CL_CT10_ControlManager::applyRuleComfortStyle()`) actually correct?**
  _`CL_S10_Simulation` has 8 INFERRED edges - model-reasoned connections that need verification._
- **Should `run_unit_0204.py` be split into smaller, more focused modules?**
  _Cohesion score 0.12987012987012986 - nodes in this community are weakly interconnected._