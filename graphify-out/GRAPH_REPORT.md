# Graph Report - SmartNatureWind_v002  (2026-12-25)

> 문서 동기화(`graphify_sync_docs.py`) 후 `graphify_hook.py`가 다시 만든 보고서다. `graph.html`은 동기화 전 산출물이라 수치가 다르다. 엣지 수는 같은 노드 쌍의 링크를 하나로 센 값이다(`graph.json` 링크 12216개).

## Corpus Check
- 212 files · ~219,329 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 18 file(s) not represented in the graph (top: (none) 10, .csv 2, .example 2)

## Summary
- 3690 nodes · 12041 edges · 130 communities (105 shown, 25 thin omitted)
- Extraction: 89% EXTRACTED · 11% INFERRED · 0% AMBIGUOUS · INFERRED: 1339 edges (avg confidence: 0.81)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `a1fde1ca`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `python tools/graphify_hook.py run` after code or doc changes (re-sync docs; no API cost).

## Community Hubs (Navigation)
- CL_A30_LED
- maintenance.md
- sync-agent-configs.py
- md_links.py
- run_unit_0204.py
- W10_Web_Static_0204.cpp
- A20_Const_Motion_0204.h
- check_i18n.py
- W10_Web_0204.h · CL_W10_WebAPI::begin()
- graphify_sync_docs.py · AST
- W10_Web_Util_0204.cpp
- Handler
- graph_check.py
- commit_contracts_0204.py
- tool_common_0204.py
- CL_W10_WebAPI
- CL_C10_ConfigManager
- CT10_Ctl_0204.h
- WF10_WiFiMgr_0204.h
- e2e_ui_browser_check_0204.cjs
- W10_Web_Gemini_0204.cpp
- TM10_TimeMg_0204.h
- e2e_stage8_4.py
- pio_gzip_0204.py
- A40_Com_Utils_0204.h
- A22_Com_Lookup_0204.h
- graphify_init.py
- N10_NvsManager_0204.h
- graphify_sync_docs.py
- CL_N10_NvsManager
- Doc: Smart Nature Wind (WindScape)
- capture_manual_screenshots_0204.cjs
- fe_minify_0204.cjs
- package.json
- progress_audit.py
- CT10_Ctl_0204.h · CT10_Ctl_IOWS_0204.cpp
- D10_Logger_0204.h
- 998.offline_0204.js
- 200.page.dashboard.js
- 135.util.preview.js
- 033.util.template.js
- 240.page.settings.js
- 250.page.diagnostics.js
- 260.page.firmware.js
- 260.page.monitor.js
- 270.page.network.js
- 130.ui.form.js
- 147.ai.live.js
- 291.studio.js
- 293.schedule_panel.js
- 999a.nowplaying.js
- 300.page.windprofile.js
- 031.util.dom.js
- 020.i18n.js
- 110.ui.slider.js
- WsClient
- 035.util.feedback.js
- 040.api.js
- 070.router.js
- 115.ui.eq.js
- 117.ui.haptic.js
- 150.ui.rule_editor.js
- C10_Config_Sch_Util_0204.cpp
- C10_Config_UzProf_Util_0204.cpp
- C10_Config_0204.h
- A20_Const_Sch_0204.h · S20_resolveWindParams()
- W10_Web_0204.h
- A23_Com_ResetCfg_0204.h
- CL_CT10_ControlManager
- CT10_Ctl_0204.h · CL_CT10_ControlManager::checkTriggers()
- CT10_Ctl_0204.h · CT10_Ctl_Comfort_0204.cpp
- ST_CT10_SessionContext_t
- CT10_Ctl_0204.h · CT10_Ctl_Ctl_Seg_0204.cpp
- CT10_Ctl_0204.h · CT10_Ctl_Ctl_0204.cpp
- CT10_Ctl_0204.h · EN_CT10_RUN_USER_PROFILE
- ST_CT10_ScheduleHold_t
- e2e_phase2.py
- CT10_Monitor_0204.h · CT10_Monitor_0204.cpp
- CL_MON_Monitor
- CT10_Monitor_0204.h
- CT10_Monitor_0204.h · ._readHeader()
- CT10_Monitor_0204.h · .routeMonitor()
- ST_COLD_Aggregator
- EN_MON_EventType_t
- EN_A20_SEG_MODE_PRESET
- A20_Const_Sch_0204.h
- EN_A20_WindPreset_t
- A20_Const_Sys_0204.h
- CL_A40_MutexGuard_Semaphore
- A40_Com_Utils_0204.h · CL_A40_MuxGuard_Critical
- S10_Simul_0204.h
- CL_D10_Logger
- W10_Web_0204.h · W10_Web_Routes_Network_0204.cpp
- CL_M10_MotionLogic
- CL_P10_PWM
- CL_S10_Simulation
- S10_Simul_0204.h · CL_S10_Simulation::applyResolvedWind()
- S10_Simul_0204.h · CL_S10_Simulation::toChartJson()
- ST_ChartEntry
- N10_NvsManager_0204.h · .getAIDailyUsage()
- CL_TM10_TimeManager
- W10_Web_0204.h · .routeControl()
- W10_Web_Upload_0204.cpp
- ST_W10_PageEntry_t
- ST_W10_BodyAccum
- CL_WF10_WiFiManager
- enhance_index_links_0204.py
- tool_common_0204.cjs
- 🚀 주요 실행 명령
- check_doc_format_0204.py
- check_offline_secrets_0204.py
- check_src_header_0204.py
- validate_contracts.py
- graphify_hook.py
- graphify_sync_docs.py · run()
- graphify_sync_docs.py · sync_tests()
- graphify_sync_docs.py · fix_community_names()
- graphify_sync_docs.py · merge_external_types()
- plan_sync.py
- pre-commit.sh
- test_catalog.py

## God Nodes (most connected - your core abstractions)
1. `CL_CT10_ControlManager` - 223 edges
2. `CL_C10_ConfigManager` - 125 edges
3. `CL_W10_WebAPI` - 106 edges
4. `CL_S10_Simulation` - 104 edges
5. `EN_L10_LOG_INFO` - 101 edges
6. `EN_L10_LOG_ERROR` - 90 edges
7. `CL_MON_Monitor` - 79 edges
8. `t()` - 76 edges
9. `_fetch()` - 73 edges
10. `CL_N10_NvsManager` - 63 edges

## Surprising Connections (you probably didn't know these)
- `getReasonMeta()` --calls--> `t()`  [INFERRED]
  src/v0204/fe/src/html_v0204/js/core/100.ui.badge.js → src/v0204/fe/src/html_v0204/js/core/020.i18n.js
- `getStateMeta()` --calls--> `t()`  [INFERRED]
  src/v0204/fe/src/html_v0204/js/core/100.ui.badge.js → src/v0204/fe/src/html_v0204/js/core/020.i18n.js
- `msToSecLabel()` --calls--> `t()`  [INFERRED]
  src/v0204/fe/src/html_v0204/js/core/030.util.time.js → src/v0204/fe/src/html_v0204/js/core/020.i18n.js
- `_validate()` --calls--> `t()`  [INFERRED]
  src/v0204/fe/src/html_v0204/js/core/150.ui.rule_editor.js → src/v0204/fe/src/html_v0204/js/core/020.i18n.js
- `_renderNowPlaying()` --calls--> `renderStatic()`  [INFERRED]
  src/v0204/fe/src/html_v0204/js/app/200.page.dashboard.js → src/v0204/fe/src/html_v0204/js/core/115.ui.eq.js

## Import Cycles
- None detected.

## Communities (130 total, 25 thin omitted)

### Community 190 - "CL_A30_LED"
Cohesion: 0.17
Nodes (6): CL_A30_LED, _lastLedMs, _ledState, _numPixels, _pin, _pixel

### Community 231 - "maintenance.md"
Cohesion: 0.50
Nodes (4): 규칙 준수 여부 점검 (Audit), Doc: /maintenance - 규칙 유지보수 워크플로우, 규칙 고도화 (Improvement), 코드 보완 (Refactor)

### Community 26 - "sync-agent-configs.py"
Cohesion: 0.10
Nodes (21): 1. 개발 환경, 4. 주요 CLI (상세는 Skill 참조), 5.1 시작, 5.2 세션 학습 영속화, 5.3 종료, 5.4 문제 해결, 5. 세션 운영, 6. 코드 컨벤션 → 경로 트리거 rules (+13 more)

### Community 54 - "md_links.py"
Cohesion: 0.13
Nodes (19): 2.1 작업 유형별 경로, 2.2 문서 목록, 2. 문서 맵 — 작업 유형별 시작점 (섹션 단위 Read), anchors_of(), _bkey(), broken_links(), build_maps(), cmd_check() (+11 more)

### Community 109 - "run_unit_0204.py"
Cohesion: 0.13
Nodes (14): 3. 4대 불변 원칙 (위반 시 즉시 리젝트), 원칙 1 — 백엔드 수정 승인, 원칙 2 — Graph-First, 원칙 3 — 정적 에셋 파이프라인, 원칙 4 — 계약 문서 동시 갱신, changed_files(), _dist_stale_warning(), _git_lines() (+6 more)

### Community 19 - "W10_Web_Static_0204.cpp"
Cohesion: 0.20
Nodes (7): cloneStr2SharedStr_safe(), CL_W10_WebAPI::W10_getMenuJson(), CL_W10_WebAPI::W10_guessMime(), CL_W10_WebAPI::W10_loadPagesJson(), CL_W10_WebAPI::W10_registerStaticRoute(), W10_acceptsGzip(), W10_pathEndsWith()

### Community 69 - "A20_Const_Motion_0204.h"
Cohesion: 0.17
Nodes (5): CL_M10_MotionLogic, ST_A20_MotPirCfg_t, ST_A20_MotSimCfg_t, ST_A20_MotTiming_t, ST_A20_WifiCredentials_t

### Community 0 - "check_i18n.py"
Cohesion: 0.08
Nodes (15): check_missing(), collect_defined_keys(), collect_defined_keys_by_lang(), collect_used_keys(), find_repo_root(), main(), baseline_limits(), check_bundle_budget() (+7 more)

### Community 58 - "graphify_sync_docs.py · AST"
Cohesion: 0.67
Nodes (3): _called(), _func_paths(), paths_of()

### Community 31 - "W10_Web_Util_0204.cpp"
Cohesion: 0.25
Nodes (18): _ctlAccumJson(), _ctlOnReqEmptyCheck(), _netAccumJson(), _netOnReqEmptyCheck(), _sessAccumJson(), _sessOnReqEmptyCheck(), _routeMotionPatchBody(), _routeSystemPatchBody() (+10 more)

### Community 40 - "Handler"
Cohesion: 0.09
Nodes (4): _deep_merge(), Handler, MockState, _within()

### Community 18 - "graph_check.py"
Cohesion: 0.06
Nodes (50): _adjacency(), _bridge_sets(), cmd_det(), cmd_metrics(), cmd_queries(), _community_members(), _community_name(), compute_metrics() (+42 more)

### Community 90 - "commit_contracts_0204.py"
Cohesion: 0.17
Nodes (18): add_changelog(), add_revision(), bump_set_version(), bump_version(), _cells(), check_changelog_staged(), _err(), find_repo_root() (+10 more)

### Community 34 - "tool_common_0204.py"
Cohesion: 0.17
Nodes (8): create_run_dir(), find_free_port(), find_repo_root(), load_tool_config(), _merge(), RunDir, strip_jsonc(), _to_bool()

### Community 6 - "CL_W10_WebAPI"
Cohesion: 0.11
Nodes (19): CL_W10_WebAPI, G_W10_MAX_UPLOAD_SIZE, G_W10_PAGES_JSON, s_control, s_menu_state, s_server, s_upFile, s_uploadError (+11 more)

### Community 1 - "CL_C10_ConfigManager"
Cohesion: 0.04
Nodes (38): CL_C10_ConfigManager, _dirty_motion, _dirty_nvsSpec, _dirty_schedules, _dirty_system, _dirty_userProfiles, _dirty_webPage, _dirty_wifi (+30 more)

### Community 5 - "CT10_Ctl_0204.h"
Cohesion: 0.09
Nodes (14): CL_CT10_ControlManager::evalLowPauseHysteresis(), CL_CT10_ControlManager::findActiveScheduleIndex(), _ct10_dhtTask(), _ct10_ensureDhtTask(), _ct10_readDhtOnce(), ST_CT10_DhtCache, dht, hum (+6 more)

### Community 46 - "e2e_ui_browser_check_0204.cjs"
Cohesion: 0.13
Nodes (15): ADR-0010, listenFree(), ARGS, CFG, DIST_HTML_DIR, { execSync, spawn }, fs, HTML_DIR (+7 more)

### Community 127 - "W10_Web_Gemini_0204.cpp"
Cohesion: 0.11
Nodes (20): EN_W10_AiJobState_t, EN_W10_AI_JOB_DONE, EN_W10_AI_JOB_ERROR, EN_W10_AI_JOB_IDLE, EN_W10_AI_JOB_RUNNING, ST_W10_AiJobSlot_t, enqueuedMs, finishedMs (+12 more)

### Community 17 - "TM10_TimeMg_0204.h"
Cohesion: 0.24
Nodes (3): ST_A20_SystemConfig_t, CL_TM10_TimeManager::requestTimeSync(), _toPosixTz()

### Community 47 - "e2e_stage8_4.py"
Cohesion: 0.09
Nodes (28): _diag(), _headers(), _heap_avg(), _http(), main(), _mask(), post_gemini(), _post_gemini_raw() (+20 more)

### Community 50 - "pio_gzip_0204.py"
Cohesion: 0.11
Nodes (27): build_css_bundle(), build_js_bundle(), build_offline_zip(), _cache_bust_hash(), copy_json_assets(), _emit_bundle_chunk(), _env_flag(), find_project_root() (+19 more)

### Community 16 - "A40_Com_Utils_0204.h"
Cohesion: 0.10
Nodes (29): CL_C10_ConfigManager::loadNvsSpecConfig(), CL_C10_ConfigManager::loadWebPageConfig(), CL_C10_ConfigManager::patchNvsSpecFromJson(), CL_C10_ConfigManager::patchWebPageFromJson(), CL_C10_ConfigManager::toJson_NvsSpec(), CL_C10_ConfigManager::toJson_WebPage(), CL_C10_ConfigManager::addWindProfileFromJson(), CL_C10_ConfigManager::updateWindProfileFromJson() (+21 more)

### Community 78 - "graphify_init.py"
Cohesion: 0.14
Nodes (13): build_parser(), cmd_build(), cmd_check(), cmd_explain(), cmd_export(), cmd_mcp(), cmd_path(), cmd_query() (+5 more)

### Community 52 - "graphify_sync_docs.py"
Cohesion: 0.09
Nodes (16): _body_range(), _build_file_node_map(), _doc_text(), github_anchor(), header_doc_refs(), _innermost(), _line_starts(), main() (+8 more)

### Community 73 - "CL_N10_NvsManager"
Cohesion: 0.07
Nodes (28): CL_N10_NvsManager, G_N10_KEY_AI_AUDIO_SEC, G_N10_KEY_AI_COST, G_N10_KEY_AI_RESET_DATE, G_N10_KEY_AI_TURN_COUNT, G_N10_KEY_AUTO_COMFORT, G_N10_KEY_LAST_PROFILE, G_N10_KEY_LAST_SCHEDULE (+20 more)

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

### Community 51 - "progress_audit.py"
Cohesion: 0.19
Nodes (12): check_dist(), check_src(), main(), _node(), _node_check(), audit(), latest(), main() (+4 more)

### Community 20 - "CT10_Ctl_0204.h · CT10_Ctl_IOWS_0204.cpp"
Cohesion: 0.11
Nodes (11): loop(), CT10_markDirtyFromSim(), CT10_WS_applyPolicyFromSystem(), CT10_WS_buildPriorityOrderFromConfig(), CT10_WS_collectPending(), CT10_WS_measurePayloadBytes(), CT10_WS_setBrokers(), CT10_WS_tick() (+3 more)

### Community 59 - "D10_Logger_0204.h"
Cohesion: 0.10
Nodes (35): setup(), CL_C10_ConfigManager::loadWifiConfig(), CL_C10_ConfigManager::patchMotionFromJson(), CL_C10_ConfigManager::patchSystemFromJson(), CL_C10_ConfigManager::patchWifiFromJson(), CL_CT10_ControlManager::isScheduleHeld(), CL_CT10_ControlManager::onTriggerPause(), CL_CT10_ControlManager::begin() (+27 more)

### Community 84 - "998.offline_0204.js"
Cohesion: 0.10
Nodes (22): applyScenario(), ensureApi(), _offlineKeywordFallback(), exportBackup(), importBackup(), ADR-0002, loadAll(), persistCache() (+14 more)

### Community 24 - "200.page.dashboard.js"
Cohesion: 0.10
Nodes (41): _bindStore(), _calcRemainMs(), _fmtRemain(), _fmtRemainText(), _initAutoComfort(), _loadProfiles(), mount(), _onControlUpdate() (+33 more)

### Community 101 - "135.util.preview.js"
Cohesion: 0.07
Nodes (41): _applyInitial(), _drawOverlay(), _ensurePreviewBuffer(), _exportCsv(), ADR-0005, mount(), _onWsChart(), _pushPoint() (+33 more)

### Community 124 - "033.util.template.js"
Cohesion: 0.21
Nodes (12): mount(), ai(), chart(), diagnostics(), firmware(), logs(), network(), sensors() (+4 more)

### Community 62 - "240.page.settings.js"
Cohesion: 0.14
Nodes (15): asBool(), _bindTabs(), _doReload(), _loadSystem(), mount(), nz(), _onFactoryReset(), _onReload() (+7 more)

### Community 77 - "250.page.diagnostics.js"
Cohesion: 0.47
Nodes (3): mount(), _refresh(), _showConfig()

### Community 91 - "260.page.firmware.js"
Cohesion: 0.43
Nodes (4): _loadVersion(), mount(), _onUploadFile(), _onUploadFw()

### Community 53 - "260.page.monitor.js"
Cohesion: 0.19
Nodes (19): _bindStore(), _eventMarker(), _fmtAxisTime(), _fmtDuration(), _fmtTime(), _loadLiveData(), _loadRetro(), mount() (+11 more)

### Community 96 - "270.page.network.js"
Cohesion: 0.28
Nodes (12): _loadSystemTime(), _loadWifiConfig(), _loadWifiState(), mount(), _onAddSta(), _onConnectSsid(), _onDeleteSta(), _onSaveTime() (+4 more)

### Community 93 - "130.ui.form.js"
Cohesion: 0.14
Nodes (12): _exportJson(), _loadInitial(), mount(), append(), _drawSpark(), _levelClass(), refresh(), render() (+4 more)

### Community 97 - "147.ai.live.js"
Cohesion: 0.06
Nodes (61): _appendMessage(), _loadCostStatus(), mount(), _onClearHistory(), _onLiveToggle(), _onSend(), _onVoiceToggle(), _renderHistory() (+53 more)

### Community 39 - "291.studio.js"
Cohesion: 0.16
Nodes (12): _defaultStep(), _loadProfile(), mount(), _onAddStep(), _onCancel(), _onDeleteStep(), _onMoveStep(), _onSave() (+4 more)

### Community 132 - "293.schedule_panel.js"
Cohesion: 0.38
Nodes (8): _fmtTotal(), _load(), mount(), _onDelete(), _onToggle(), _openEditor(), _render(), _renderScheduleCard()

### Community 71 - "999a.nowplaying.js"
Cohesion: 0.06
Nodes (47): _bindEvents(), cancel(), _formatEndTime(), _formatTime(), getStatus(), init(), mount(), _notify() (+39 more)

### Community 133 - "300.page.windprofile.js"
Cohesion: 0.36
Nodes (7): _load(), mount(), _onAdd(), _onDelete(), _onEdit(), _openEditor(), _renderList()

### Community 130 - "031.util.dom.js"
Cohesion: 0.18
Nodes (11): _load(), mount(), _onEditRule(), _render(), _ruleSummary(), delegate(), escape(), html() (+3 more)

### Community 134 - "020.i18n.js"
Cohesion: 0.22
Nodes (15): start(), _stepFirstBreeze(), _stepLang(), _stepStartNow(), _stepWifi(), applyTo(), getLang(), hasKey() (+7 more)

### Community 12 - "110.ui.slider.js"
Cohesion: 0.17
Nodes (10): applyTo(), atLeast(), current(), set(), getReasonMeta(), getStateMeta(), finalize(), set() (+2 more)

### Community 92 - "WsClient"
Cohesion: 0.11
Nodes (10): debug(), isDebug(), closeAll(), get(), initByLevel(), WsClient, arrayBufferToBase64(), isSupported() (+2 more)

### Community 236 - "035.util.feedback.js"
Cohesion: 0.73
Nodes (5): _clamp(), getGustGuide(), getIntensityGuide(), getVariabilityGuide(), _tr()

### Community 2 - "040.api.js"
Cohesion: 0.05
Nodes (77): ackEvent(), addProfile(), addSchedule(), addWindProfile(), ApiError, buildQuery(), callAiLiveFunction(), cancelControlTimer() (+69 more)

### Community 74 - "070.router.js"
Cohesion: 0.35
Nodes (9): capitalize(), _clearMain(), _closeSidebarOnMobile(), dispatch(), init(), parseHash(), renderNavMenu(), _showError() (+1 more)

### Community 160 - "115.ui.eq.js"
Cohesion: 0.36
Nodes (7): clear(), push(), render(), renderStatic(), resize(), start(), tick()

### Community 83 - "117.ui.haptic.js"
Cohesion: 0.38
Nodes (9): error(), isSupported(), snap(), stepChange(), stop(), success(), toggle(), _vibrate() (+1 more)

### Community 177 - "150.ui.rule_editor.js"
Cohesion: 0.46
Nodes (7): _calcPreview(), _nz(), _renderRuleForm(), _setPath(), showModal(), _rebind(), _validate()

### Community 55 - "C10_Config_Sch_Util_0204.cpp"
Cohesion: 0.19
Nodes (14): CL_C10_ConfigManager::addScheduleFromJson(), CL_C10_ConfigManager::updateScheduleFromJson(), CL_C10_ConfigManager::patchSchedulesFromJson(), CL_C10_ConfigManager::toJson_Schedules(), CL_C10_ConfigManager::loadSchedules(), CL_C10_ConfigManager::saveSchedules(), C10_isSchIdDuplicated(), C10_isSchNoDuplicated() (+6 more)

### Community 32 - "C10_Config_UzProf_Util_0204.cpp"
Cohesion: 0.11
Nodes (32): C10_fromJson_ScheduleItem(), CL_C10_ConfigManager::addUserProfilesFromJson(), CL_C10_ConfigManager::updateUserProfilesFromJson(), C10_toJson_TriggerRule(), CL_C10_ConfigManager::patchUserProfilesFromJson(), CL_C10_ConfigManager::toJson_UserProfiles(), CL_C10_ConfigManager::loadUserProfiles(), CL_C10_ConfigManager::saveUserProfiles() (+24 more)

### Community 45 - "C10_Config_0204.h"
Cohesion: 0.23
Nodes (8): C10_allocSection(), CL_C10_ConfigManager::freeAll(), CL_C10_ConfigManager::queuePendingFree(), _buildPathWithSuffix(), _io_callerOrUnknown(), Load_File2JsonDoc_V21(), _parseJsonFileToDoc(), Save_JsonDoc2File_V21()

### Community 108 - "A20_Const_Sch_0204.h · S20_resolveWindParams()"
Cohesion: 0.11
Nodes (17): CL_C10_ConfigManager::patchWindDictFromJson(), CL_C10_ConfigManager::toJson_WindDict(), CL_C10_ConfigManager::loadWindDict(), CL_CT10_ControlManager::startOverridePreset(), EN_A20_WindStyle_t, EN_A20_WINDSTYLE_ACTIVE, EN_A20_WINDSTYLE_BALANCE, EN_A20_WINDSTYLE_COUNT (+9 more)

### Community 9 - "W10_Web_0204.h"
Cohesion: 0.37
Nodes (5): CL_C10_ConfigManager::getRootSnapshot(), _crudAccumJson(), _crudExtractTailId(), _crudOnReqEmptyCheck(), _routeWifiConfigPatchBody()

### Community 35 - "A23_Com_ResetCfg_0204.h"
Cohesion: 0.09
Nodes (42): CL_C10_ConfigManager::loadAll(), ST_A20_ConfigRoot_t, ST_A20_PIR_t, ST_A20_PresetEntry_t, ST_A20_SchedulePeriod_t, ST_A20_Step_t, ST_A20_StepType_t, ST_A20_StyleEntry_t (+34 more)

### Community 3 - "CL_CT10_ControlManager"
Cohesion: 0.03
Nodes (53): CL_CT10_ControlManager, active, AUTO_COMFORT_INTERVAL_MS, _autoOffLatched, curProfileIndex, curScheduleIndex, _dirtyChart, _dirtyMetrics (+45 more)

### Community 29 - "CT10_Ctl_0204.h · CL_CT10_ControlManager::checkTriggers()"
Cohesion: 0.10
Nodes (34): EN_CT10_pause_t, EN_CT10_PAUSE_DI_LOW, EN_CT10_PAUSE_MOTION, EN_CT10_PAUSE_NONE, EN_CT10_PAUSE_TEMP_LOW, EN_CT10_reason_t, EN_CT10_REASON_AUTOOFF_TIME, EN_CT10_REASON_AUTOOFF_TIMER (+26 more)

### Community 21 - "CT10_Ctl_0204.h · CT10_Ctl_Comfort_0204.cpp"
Cohesion: 0.17
Nodes (6): EN_CT10_rc_unit_t, EN_CT10_RC_UNIT_NONE, EN_CT10_RC_UNIT_PRESET, EN_CT10_RC_UNIT_PROFILE, EN_CT10_RC_UNIT_SCHEDULE, CL_CT10_ControlManager::applyRuleComfortStyle()

### Community 42 - "ST_CT10_SessionContext_t"
Cohesion: 0.07
Nodes (24): ST_CT10_SessionContext_t, activeSchId, activeSchNo, autoSelect, autoSwitchAtMs, autoSwitchReason, currentStepStartMs, endsAt (+16 more)

### Community 25 - "CT10_Ctl_0204.h · CT10_Ctl_Ctl_Seg_0204.cpp"
Cohesion: 0.18
Nodes (9): ST_CT10_RunContext_t, ST_CT10_SegmentRuntime_t, CL_CT10_ControlManager::applySegmentOn(), CL_CT10_ControlManager::tickSegmentSequence(), CL_CT10_ControlManager::updateRunCtxOnSegmentOn_Profile(), CL_CT10_ControlManager::updateRunCtxOnSegmentOn_Schedule(), CT10_resetActiveSegSnapshot(), ST_A20_ScheduleSegment_t (+1 more)

### Community 56 - "CT10_Ctl_0204.h · CT10_Ctl_Ctl_0204.cpp"
Cohesion: 0.08
Nodes (39): EN_CT10_session_type_t, EN_CT10_SESSION_AUTO_FULL, EN_CT10_SESSION_AUTO_SELECT, EN_CT10_SESSION_FIXED, EN_CT10_SESSION_NONE, EN_CT10_SESSION_PLAYLIST, EN_CT10_SESSION_PRESET, EN_CT10_trigger_t (+31 more)

### Community 11 - "CT10_Ctl_0204.h · EN_CT10_RUN_USER_PROFILE"
Cohesion: 0.15
Nodes (13): ST_CT10_PausedExec, override, profileIndex, profileSegRt, runSource, triggerRt, valid, EN_CT10_run_source_t (+5 more)

### Community 68 - "ST_CT10_ScheduleHold_t"
Cohesion: 0.50
Nodes (4): ST_CT10_ScheduleHold_t, active, schId, untilMs

### Community 182 - "e2e_phase2.py"
Cohesion: 0.07
Nodes (52): EN_CT10_rc_action_t, EN_CT10_RC_ACTION_ADJUSTED, EN_CT10_RC_ACTION_HINT, EN_CT10_RC_ACTION_NONE, CL_CT10_ControlManager::markUserManualChange(), _brief(), check(), get_state() (+44 more)

### Community 13 - "CL_MON_Monitor"
Cohesion: 0.04
Nodes (46): CL_MON_Monitor, COLD_CONFIG_CAP, COLD_SENSOR_CAP, COLD_STATE_CAP, COLD_SYSTEM_CAP, COLD_WIND_CAP, PATH_CONFIG, PATH_SENSOR (+38 more)

### Community 49 - "CT10_Monitor_0204.h"
Cohesion: 0.18
Nodes (8): ST_MON_ConfigEvent_t, ST_MON_Sensor5Min_t, ST_MON_SensorRaw_t, ST_MON_StateEvent_t, ST_MON_SystemEvent_t, ST_MON_TimelineEvent_t, ST_MON_Wind5Min_t, ST_MON_WindRaw_t

### Community 61 - "ST_COLD_Aggregator"
Cohesion: 0.11
Nodes (19): ST_COLD_Aggregator, bucketStart, gustCnt, humSum, lastConfigEpochFlushed, lastStateEpochFlushed, lastSystemEpochFlushed, motionCnt (+11 more)

### Community 57 - "EN_MON_EventType_t"
Cohesion: 0.22
Nodes (9): EN_MON_EventType_t, EN_MON_EVENT_AUTOOFF, EN_MON_EVENT_MANUAL_OVERRIDE, EN_MON_EVENT_PAUSE, EN_MON_EVENT_RESUME, EN_MON_EVENT_SESSION_END, EN_MON_EVENT_SESSION_START, EN_MON_EVENT_STATE_CHANGE (+1 more)

### Community 89 - "EN_A20_SEG_MODE_PRESET"
Cohesion: 0.39
Nodes (8): EN_A20_segment_mode_t, EN_A20_SEG_MODE_COUNT, EN_A20_SEG_MODE_FIXED, EN_A20_SEG_MODE_PRESET, ST_A20_SegmentMode_t, A20_findSegModeByCode(), A20_modeFromString(), A20_modeToString()

### Community 103 - "A20_Const_Sch_0204.h"
Cohesion: 0.28
Nodes (8): EN_A20_WindPhase_t, EN_A20_WIND_PHASE_CALM, EN_A20_WIND_PHASE_NORMAL, EN_A20_WIND_PHASE_STRONG, getRandom01(), getRandomRange(), CL_S10_Simulation::calcTurb(), S10_probFromRatePerSec()

### Community 81 - "EN_A20_WindPreset_t"
Cohesion: 0.18
Nodes (11): EN_A20_WindPreset_t, EN_A20_WINDPRESET_COUNTRY_BREEZE, EN_A20_WINDPRESET_DESERT_NIGHT, EN_A20_WINDPRESET_FOREST_CANOPY, EN_A20_WINDPRESET_HARBOR_BREEZE, EN_A20_WINDPRESET_MEDITERRANEAN, EN_A20_WINDPRESET_MOUNTAIN, EN_A20_WINDPRESET_OCEAN (+3 more)

### Community 197 - "A20_Const_Sys_0204.h"
Cohesion: 0.05
Nodes (45): ST_A20_cfg_jsonFile_t, motion, nvsSpec, schedules, system, userProfiles, webPage, wifi (+37 more)

### Community 113 - "CL_A40_MutexGuard_Semaphore"
Cohesion: 0.23
Nodes (4): CL_A40_MutexGuard_Semaphore, _acquired, _caller, _mutexPtr

### Community 534 - "A40_Com_Utils_0204.h · CL_A40_MuxGuard_Critical"
Cohesion: 0.30
Nodes (3): CL_A40_MuxGuard_Critical, _flagSpinlock, Dirty_clearAtomic()

### Community 65 - "S10_Simul_0204.h"
Cohesion: 0.27
Nodes (4): clampVal(), CL_S10_Simulation::applyFan(), CL_S10_Simulation::begin(), S10_millis2EpochMs()

### Community 14 - "CL_D10_Logger"
Cohesion: 0.11
Nodes (12): CL_D10_Logger, BUFFER_SIZE, _logLevel, s_buffer, s_bufMux, s_count, s_head, s_wsLogs (+4 more)

### Community 85 - "CL_M10_MotionLogic"
Cohesion: 0.17
Nodes (8): CL_M10_MotionLogic, _onChange, _pir, s_stateMutex, _state, ST_M10_MotionState_t, ST_M10_PIR_rt_t, T_M10_OnChangeCallback_t

### Community 95 - "CL_P10_PWM"
Cohesion: 0.16
Nodes (8): CL_P10_PWM, G_P10_CURVE_SPAN1, G_P10_CURVE_SPAN2, G_P10_CURVE_SPLIT1, G_P10_CURVE_SPLIT2, G_P10_CURVE_ZERO_THRESHOLD, _state, ST_P10_PWMState_t

### Community 4 - "CL_S10_Simulation"
Cohesion: 0.03
Nodes (61): CL_S10_Simulation, active, avgWindCached, baseMaxWind, baseMinWind, CHART_CAPACITY, currentWindSpeed, _fanCfgSnap (+53 more)

### Community 138 - "ST_ChartEntry"
Cohesion: 0.18
Nodes (11): ST_ChartEntry, gust_active, intensity, preset_index, pwm_duty, target_wind, thermal_active, timestamp (+3 more)

### Community 33 - "CL_TM10_TimeManager"
Cohesion: 0.11
Nodes (16): CL_TM10_TimeManager, s_activeServerIdx, s_lastRequestMs, s_lastSyncMs, s_mutex, s_nextActionMs, s_primary, s_running (+8 more)

### Community 7 - "ST_W10_PageEntry_t"
Cohesion: 0.17
Nodes (10): ST_W10_MenuState_t, main_path, pages_sorted, ST_W10_PageEntry_t, enable, isMain, label, order (+2 more)

### Community 99 - "ST_W10_BodyAccum"
Cohesion: 0.50
Nodes (4): ST_W10_BodyAccum, buf, cap, written

### Community 63 - "CL_WF10_WiFiManager"
Cohesion: 0.12
Nodes (18): CL_WF10_WiFiManager, EN_WF10_req_result_t, EN_WF10_REQ_COALESCED, EN_WF10_REQ_FAILED, EN_WF10_REQ_OK, G_WF10_BACKOFF_INIT_MS, G_WF10_BACKOFF_MAX_MS, G_WF10_BACKOFF_MUL (+10 more)

### Community 43 - "enhance_index_links_0204.py"
Cohesion: 0.18
Nodes (7): build_anchor_map(), find_block(), github_anchor(), linkify_block(), main(), process_doc(), verify_anchors()

### Community 36 - "tool_common_0204.cjs"
Cohesion: 0.24
Nodes (9): merge(), createRunDir(), DEFAULTS, ENV_MAP, fs, loadToolConfig(), path, stamp() (+1 more)

### Community 41 - "🚀 주요 실행 명령"
Cohesion: 0.14
Nodes (14): 1. 프론트엔드 번들링 & 배포 스테이징, 2-1. 통합 정적 게이트 (`test_unit/`), 2. CI / 품질 검증 게이트, 3. 스펙·계약·검증 문서 관리 (`docs/`), 4. 브라우저 UI E2E (`test_e2e/`), 5. 실기 장치 E2E (`test_device/`, 장치 연결 시), 6. 지식 그래프 (`graphify-out/`, 저장소 루트 `tools/`), 📒 Runbook — 변경 유형별 실행 순서 (+6 more)

### Community 15 - "check_doc_format_0204.py"
Cohesion: 0.21
Nodes (14): check_doc(), check_dup(), check_map_sync(), Findings, layer_of(), main(), parse(), _rel() (+6 more)

### Community 72 - "check_offline_secrets_0204.py"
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

### Community 100 - "plan_sync.py"
Cohesion: 0.20
Nodes (13): allow_list(), commit_cell(), find_plan_phases(), git(), main(), parse_phases(), plan_refs_key(), read_commits() (+5 more)

### Community 67 - "test_catalog.py"
Cohesion: 0.29
Nodes (7): build_table(), code_items(), doc_items(), doc_paths(), _key(), main(), _rel()

## Knowledge Gaps
- **413 isolated node(s):** `_dirty_motion`, `_dirty_nvsSpec`, `_dirty_schedules`, `_dirty_system`, `_dirty_userProfiles` (+408 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 835 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **25 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `CL_CT10_ControlManager` connect `CL_CT10_ControlManager` to `CL_C10_ConfigManager`, `CL_S10_Simulation`, `CT10_Ctl_0204.h`, `CL_W10_WebAPI`, `CT10_Ctl_0204.h · EN_CT10_RUN_USER_PROFILE`, `CT10_Ctl_0204.h · CT10_Ctl_IOWS_0204.cpp`, `CT10_Ctl_0204.h · CT10_Ctl_Comfort_0204.cpp`, `CT10_Ctl_0204.h · CT10_Ctl_Ctl_Seg_0204.cpp`, `CT10_Ctl_0204.h · CL_CT10_ControlManager::checkTriggers()`, `W10_Web_0204.h · CL_W10_WebAPI::begin()`, `ST_CT10_SessionContext_t`, `CT10_Ctl_0204.h · CT10_Ctl_Ctl_0204.cpp`, `D10_Logger_0204.h`, `ST_CT10_ScheduleHold_t`, `A20_Const_Motion_0204.h`, `W10_Web_0204.h · .routeControl()`, `CL_P10_PWM`, `A20_Const_Sch_0204.h · S20_resolveWindParams()`, `e2e_phase2.py`?**
  _High betweenness centrality (0.105) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `CL_CT10_ControlManager` (e.g. with `.routeChartHistory()` and `.routeControl()`) actually correct?**
  _`CL_CT10_ControlManager` has 9 INFERRED edges - model-reasoned connections that need verification._
- **What connects `_dirty_motion`, `_dirty_nvsSpec`, `_dirty_schedules` to the rest of the system?**
  _404 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `sync-agent-configs.py` be split into smaller, more focused modules?**
  _Cohesion score 0.10114942528735632 - nodes in this community are weakly interconnected._
- **Why does `CL_S10_Simulation` connect `CL_S10_Simulation` to `CL_C10_ConfigManager`, `CL_CT10_ControlManager`, `CT10_Ctl_0204.h`, `CT10_Ctl_0204.h · CT10_Ctl_Comfort_0204.cpp`, `CT10_Ctl_0204.h · CT10_Ctl_Ctl_Seg_0204.cpp`, `CT10_Ctl_0204.h · CL_CT10_ControlManager::checkTriggers()`, `D10_Logger_0204.h`, `S10_Simul_0204.h`, `A20_Const_Motion_0204.h`, `CL_P10_PWM`, `A20_Const_Sch_0204.h`, `S10_Simul_0204.h · CL_S10_Simulation::toChartJson()`, `A20_Const_Sch_0204.h · S20_resolveWindParams()`, `ST_ChartEntry`, `S10_Simul_0204.h · CL_S10_Simulation::applyResolvedWind()`, `A20_Const_Sys_0204.h`?**
  _High betweenness centrality (0.073) - this node is a cross-community bridge._
- **Are the 8 inferred relationships involving `CL_S10_Simulation` (e.g. with `.tickOverride()` and `CL_CT10_ControlManager::applyRuleComfortStyle()`) actually correct?**
  _`CL_S10_Simulation` has 8 INFERRED edges - model-reasoned connections that need verification._
- **Should `md_links.py` be split into smaller, more focused modules?**
  _Cohesion score 0.13230769230769232 - nodes in this community are weakly interconnected._