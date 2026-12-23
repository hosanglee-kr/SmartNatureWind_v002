# Graph Report - SmartNatureWind_v002  (2026-12-23)

## Corpus Check
- 207 files · ~199,794 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 18 file(s) not represented in the graph (top: (none) 10, .csv 2, .example 2)

## Summary
- 2956 nodes · 6739 edges · 154 communities (133 shown, 21 thin omitted)
- Extraction: 96% EXTRACTED · 4% INFERRED · 0% AMBIGUOUS · INFERRED: 302 edges (avg confidence: 0.85)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `e1b98fa8`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- C10_Config_Core_0204.cpp
- CL_C10_ConfigManager
- 040.api.js
- CL_CT10_ControlManager
- CL_S10_Simulation
- CT10_Ctl_Basic_0204.cpp
- CL_W10_WebAPI
- ST_W10_PageEntry_t
- src_v0204_fw_control_ct10_ctl_0204
- .log
- 060.store.js
- millis
- Json_copyStr
- CL_MON_Monitor
- CL_D10_Logger
- src_v0204_fw_core_a20_const_sch_0204
- .log
- TM10_TimeMg_0204.cpp
- graph_check.py
- .getLocalTime
- CT10_Ctl_IOWS_0204.cpp
- N10_NvsManager_0204.cpp
- mock_api_0204.py
- validate_contracts.py
- 200.page.dashboard.js
- ApiError
- ST_A20_SystemConfig_t
- 010.config.js
- capture_manual_screenshots_0204.cjs
- CT10_Ctl_IOWS_0204.cpp
- ST_A20_cfg_jsonFile_t
- _routeSystemPatchBody
- C10_Config_UzProf_Util_0204.cpp
- W10_Web_Static_0204.cpp
- mock_api_0204.py
- graphify_sync_docs.py
- tool_common_0204.cjs
- CL_W10_WebAPI::begin
- 146.ai.voice.js
- 291.studio.js
- Dirty_setAtomic
- 294.timer_panel.js
- MockState
- .markDirty
- Doc: Smart Nature Wind (WindScape)
- e2e_ui_browser_check_0204.cjs
- e2e_stage8_4.py
- test_stack_hwm
- ST_W10_AiJobSlot_t
- pio_gzip_0204.py
- C10_Config_Extras_0204.cpp
- A40_Com_Utils_0204.h
- 260.page.monitor.js
- tools/README.md
- C10_Config_Sch_Util_0204.cpp
- ST_CT10_SessionContext_t
- CT10_Monitor_0204.h
- .begin
- W10_Web_Routes_Control_0204.cpp
- CT10_Monitor_0204.cpp
- ST_COLD_Aggregator
- 240.page.settings.js
- CL_WF10_WiFiManager
- fe_minify_0204.cjs
- ST_A20_cfg_jsonFile_t
- check_offline_secrets_0204.py
- 🚀 주요 실행 명령
- pathlib
- .flush
- ST_CT10_PausedExec
- 999a.nowplaying.js
- CT10_Ctl_Ctl_0204.cpp
- CL_N10_NvsManager
- CL_CT10_ControlManager::exportStateJson_v02
- ._readHeader
- A23_Com_ResetCfg_0204.h
- .getDutyPercent
- graphify_init.py
- .isManualOvrSchedule
- 147.ai.live.js
- .addAIAudioUsage
- buildQuery
- 998.offline_0204.js
- CL_M10_MotionLogic
- .routeUpload
- check_js_syntax_0204.py
- W10_Web_Routes_Network_0204.cpp
- 030.util.level.js
- sys
- .getState
- WsClient
- 130.ui.form.js
- CT10_Monitor_0204.cpp
- CL_P10_PWM
- 270.page.network.js
- 290.page.ai.js
- W10_Web_Routes_AILive_0204.cpp
- .setManualOvrSchedule
- re
- 135.util.preview.js
- C10_Config_Sys_0204.cpp
- .tick
- .isManualOvrSchedule
- .getAIDailyUsage
- run_unit_0204.py
- Handler
- CL_A40_MutexGuard_Semaphore
- enhance_index_links_0204.py
- argparse
- 999.app.js
- 033.util.template.js
- 070.router.js
- W10_Web_Gemini_0204.cpp
- 031.util.dom.js
- 293.schedule_panel.js
- 300.page.windprofile.js
- 020.i18n.js
- 034.util.toast.js
- 147b.audio.playback.js
- ST_ChartEntry
- package.json
- 117.ui.haptic.js
- 115.ui.eq.js
- 120.ui.chart.js
- src_v0204_fw_control_ct10_monitor_0204
- 310.page.rules.js
- _rebind
- S10_Simul_Core_0204.cpp
- e2e_phase2.py
- CL_A30_LED
- A20_Const_Sys_0204.h
- 260.page.firmware.js
- 250.page.diagnostics.js
- 280.page.logs.js
- 998.overlay.onboarding.js
- 032.util.log.js
- 110.ui.slider.js
- 147a.audio.capture.js
- AIChatCore
- 290.page.automation.js
- 140.ui.simulation.js
- 1.3 🎵 Wind Playlist — 바람을 재생하다
- 4.2 🟠 P1 — 기능 확장 · i18n · 메모리/바인딩 안전성
- 999b.ai-sheet.js
- pre-commit.sh
- CL_C10_ConfigManager::getDirtyStatus

## God Nodes (most connected - your core abstractions)
1. `CL_CT10_ControlManager` - 217 edges
2. `CL_C10_ConfigManager` - 127 edges
3. `CL_W10_WebAPI` - 106 edges
4. `CL_S10_Simulation` - 104 edges
5. `` - 101 edges
6. `CL_MON_Monitor` - 79 edges
7. `_fetch()` - 73 edges
8. `` - 73 edges
9. `CL_N10_NvsManager` - 63 edges
10. `CL_W10_WebAPI::begin()` - 46 edges

## Surprising Connections (you probably didn't know these)
- `setup()` --calls--> `A00_init()`  [INFERRED]
  src/main.cpp → src/v0204/fw/core/A00_Main_0204.cpp
- `loop()` --calls--> `A00_run()`  [INFERRED]
  src/main.cpp → src/v0204/fw/core/A00_Main_0204.cpp
- `CL_C10_ConfigManager::loadAll()` --calls--> `A20_resetMotionDefault()`  [INFERRED]
  src/v0204/fw/config/C10_Config_Core_0204.cpp → src/v0204/fw/core/A23_Com_ResetCfg_0204.h
- `CL_C10_ConfigManager::loadAll()` --calls--> `A20_resetNvsSpecDefault()`  [INFERRED]
  src/v0204/fw/config/C10_Config_Core_0204.cpp → src/v0204/fw/core/A23_Com_ResetCfg_0204.h
- `CL_C10_ConfigManager::loadAll()` --calls--> `A20_resetSchedulesDefault()`  [INFERRED]
  src/v0204/fw/config/C10_Config_Core_0204.cpp → src/v0204/fw/core/A23_Com_ResetCfg_0204.h

## Import Cycles
- None detected.

## Communities (154 total, 21 thin omitted)

### Community 0 - "C10_Config_Core_0204.cpp"
Cohesion: 0.11
Nodes (12): CL_C10_ConfigManager::_loadCfgJsonFile() [def], CL_C10_ConfigManager::processPendingFree() [def], CL_C10_ConfigManager::saveDirtyConfigs() [def], CL_C10_ConfigManager::factoryResetFromDefault() [def], CL_C10_ConfigManager::begin() [def], CL_CT10_ControlManager::reloadAll() [def], C10_allocSection(), CL_C10_ConfigManager::freeAll() (+4 more)

### Community 1 - "CL_C10_ConfigManager"
Cohesion: 0.04
Nodes (23): CL_C10_ConfigManager, _dirty_motion, _dirty_nvsSpec, _dirty_schedules, _dirty_system, _dirty_userProfiles, _dirty_webPage, _dirty_wifi (+15 more)

### Community 2 - "040.api.js"
Cohesion: 0.05
Nodes (68): ackEvent(), addProfile(), addSchedule(), addWindProfile(), callAiLiveFunction(), cancelControlTimer(), checkFw(), deleteProfile() (+60 more)

### Community 3 - "CL_CT10_ControlManager"
Cohesion: 0.03
Nodes (41): CL_CT10_ControlManager, active, AUTO_COMFORT_INTERVAL_MS, _autoOffLatched, curProfileIndex, curScheduleIndex, _dirtyChart, _dirtyMetrics (+33 more)

### Community 4 - "CL_S10_Simulation"
Cohesion: 0.03
Nodes (61): CL_S10_Simulation, active, avgWindCached, baseMaxWind, baseMinWind, CHART_CAPACITY, currentWindSpeed, _fanCfgSnap (+53 more)

### Community 5 - "CT10_Ctl_Basic_0204.cpp"
Cohesion: 0.07
Nodes (30): CL_CT10_ControlManager::isPauseResumed() [def], CL_CT10_ControlManager::ackEventState() [def], CL_CT10_ControlManager::shouldHoldEventState() [def], CL_CT10_ControlManager::getCurrentTemperatureMock() [def], CL_CT10_ControlManager::getCurrentHumidityMock() [def], CL_CT10_ControlManager::calcOverrideRemainSec() [def], CL_CT10_ControlManager::getDiscomfortIndex() [def], EN_CT10_pause_t (+22 more)

### Community 6 - "CL_W10_WebAPI"
Cohesion: 0.07
Nodes (22): CL_W10_WebAPI::wsCleanupTick() [def], CL_W10_WebAPI::routeWebSocket() [def], CL_W10_WebAPI, G_W10_MAX_UPLOAD_SIZE, G_W10_PAGES_JSON, s_control, s_menu_state, s_server (+14 more)

### Community 7 - "ST_W10_PageEntry_t"
Cohesion: 0.17
Nodes (10): ST_W10_MenuState_t, main_path, pages_sorted, ST_W10_PageEntry_t, enable, isMain, label, order (+2 more)

### Community 8 - "src_v0204_fw_control_ct10_ctl_0204"
Cohesion: 0.04
Nodes (53): CL_CT10_ControlManager::stopOverride() [def], , EN_CT10_PAUSE_DI_LOW, EN_CT10_PAUSE_MOTION, EN_CT10_PAUSE_NONE, EN_CT10_PAUSE_TEMP_LOW, EN_CT10_RC_ACTION_ADJUSTED, EN_CT10_RC_ACTION_HINT (+45 more)

### Community 9 - ".log"
Cohesion: 0.14
Nodes (12): CL_CT10_ControlManager::isAutoComfortEnabled() [def], CL_CT10_ControlManager::getAutoComfortRemainSec() [def], CL_CT10_ControlManager::getRuleComfortUnit() [def], CL_CT10_ControlManager::isRuleComfortActive() [def], CL_CT10_ControlManager::getRuleComfortPeriodMs() [def], CL_CT10_ControlManager::getRuleComfortSegment() [def], CL_CT10_ControlManager::getComfortLevel() [def], CL_CT10_ControlManager::getRecommendedPresetCode() [def] (+4 more)

### Community 10 - "060.store.js"
Cohesion: 0.24
Nodes (5): _applyState(), normalizeSession(), refreshNow(), start(), Store

### Community 11 - "millis"
Cohesion: 0.10
Nodes (16): CL_CT10_ControlManager::tickLoop() [def], CL_CT10_ControlManager::updateRunCtxOnSegmentOff() [def], CL_CT10_ControlManager::tickOverride() [def], CL_CT10_ControlManager::applySegmentOff() [def], CL_CT10_ControlManager::tickUserProfile() [def], CL_CT10_ControlManager::tickSchedule() [def], CL_S10_Simulation::stop() [def], ST_CT10_RunContext_t (+8 more)

### Community 12 - "Json_copyStr"
Cohesion: 0.18
Nodes (24): CL_C10_ConfigManager::loadNvsSpecConfig(), CL_C10_ConfigManager::loadWebPageConfig(), CL_C10_ConfigManager::patchWebPageFromJson(), C10_fromJson_ScheduleItem(), CL_C10_ConfigManager::patchSystemFromJson(), C10_fromJson_TriggerRule(), C10_fromJson_UserProfileItem(), CL_CT10_ControlManager::startSession() (+16 more)

### Community 13 - "CL_MON_Monitor"
Cohesion: 0.04
Nodes (46): CL_MON_Monitor, COLD_CONFIG_CAP, COLD_SENSOR_CAP, COLD_STATE_CAP, COLD_SYSTEM_CAP, COLD_WIND_CAP, PATH_CONFIG, PATH_SENSOR (+38 more)

### Community 14 - "CL_D10_Logger"
Cohesion: 0.11
Nodes (11): CL_D10_Logger, BUFFER_SIZE, _logLevel, s_buffer, s_count, s_head, s_wsLogs, _serial (+3 more)

### Community 15 - "src_v0204_fw_core_a20_const_sch_0204"
Cohesion: 0.04
Nodes (55): , EN_A20_CONTROL_RUN_CONTINUE, EN_A20_CONTROL_RUN_SCHEDULE, EN_A20_control_runMode_t, EN_A20_RULE_MODE_PAUSE, EN_A20_RULE_MODE_STOP, EN_A20_SEG_MODE_COUNT, EN_A20_SEG_MODE_FIXED (+47 more)

### Community 16 - ".log"
Cohesion: 0.14
Nodes (11): CL_TM10_TimeManager::isTimeValid() [def], loop(), setup(), CL_CT10_ControlManager::exportMetricsJson(), CT10_WS_setBrokers(), A00_getControl(), A00_init(), A00_run() (+3 more)

### Community 17 - "TM10_TimeMg_0204.cpp"
Cohesion: 0.08
Nodes (30): CL_TM10_TimeManager::_stopSntp() [def], CL_TM10_TimeManager::_startSntpWithServer() [def], CL_TM10_TimeManager::_requestSync() [def], CL_TM10_TimeManager::_switchToNextServer() [def], CL_TM10_TimeManager::begin() [def], CL_TM10_TimeManager::_setDefaults() [def], CL_TM10_TimeManager::onWiFiDisconnected() [def], CL_TM10_TimeManager::tick() [def] (+22 more)

### Community 18 - "graph_check.py"
Cohesion: 0.09
Nodes (33): _bridge_sets(), cmd_det(), cmd_metrics(), cmd_queries(), compute_metrics(), _doc_targets(), _drop_file(), _enclosing() (+25 more)

### Community 19 - ".getLocalTime"
Cohesion: 0.38
Nodes (5): CL_CT10_ControlManager::updatePendingScheduleInfo() [def], CL_TM10_TimeManager::getLocalTime() [def], CL_CT10_ControlManager::applyRuleToTriggerRt(), CL_CT10_ControlManager::findActiveScheduleIndex(), A40_parseHHMMtoMin_24h()

### Community 20 - "CT10_Ctl_IOWS_0204.cpp"
Cohesion: 0.13
Nodes (15): CL_CT10_ControlManager::consumeDirtyState() [def], CL_CT10_ControlManager::consumeDirtyMetrics() [def], CL_CT10_ControlManager::consumeDirtyChart() [def], CL_CT10_ControlManager::consumeDirtySummary() [def], CL_CT10_ControlManager::consumeAllDirty() [def], CL_CT10_ControlManager::maybePushMetricsDirty() [def], CL_CT10_ControlManager::getMonitorSnapshot() [def], CL_CT10_ControlManager::markDirty() (+7 more)

### Community 21 - "N10_NvsManager_0204.cpp"
Cohesion: 0.13
Nodes (9): CL_N10_NvsManager::toJson() [def], CL_N10_NvsManager::setOverridePreset() [def], CL_N10_NvsManager::clearOverride() [def], CL_N10_NvsManager::getManualProfileNo() [def], CL_N10_NvsManager::isManualActive() [def], CL_N10_NvsManager::setAutoComfort() [def], CL_N10_NvsManager::clearAll() [def], CL_N10_NvsManager::markDirty() [def] (+1 more)

### Community 22 - "mock_api_0204.py"
Cohesion: 0.15
Nodes (4): _deep_merge(), main(), _stop(), _watch_stdin()

### Community 23 - "validate_contracts.py"
Cohesion: 0.49
Nodes (7): check_ai_limits(), check_api_paths(), check_fsm_names(), check_spa_schema(), find_repo_root(), main(), _read()

### Community 24 - "200.page.dashboard.js"
Cohesion: 0.11
Nodes (34): _bindStore(), _calcRemainMs(), _fmtRemain(), _fmtRemainText(), _initAutoComfort(), _loadProfiles(), mount(), _onControlUpdate() (+26 more)

### Community 25 - "ApiError"
Cohesion: 0.29
Nodes (6): ApiError, gemini(), getApiKey(), uploadFile(), uploadFirmware(), uploadWithProgress()

### Community 26 - "ST_A20_SystemConfig_t"
Cohesion: 0.24
Nodes (6): CL_TM10_TimeManager::applyTimeConfig() [def], CL_TM10_TimeManager::onWiFiConnected() [def], CL_TM10_TimeManager::_copySysTime() [def], CL_C10_ConfigManager::saveSystemConfig(), ST_A20_SystemConfig_t, CL_WF10_WiFiManager::attachWiFiEvents()

### Community 28 - "capture_manual_screenshots_0204.cjs"
Cohesion: 0.17
Nodes (10): captureAll(), { execSync }, fs, HTML_DIR, http, IMG_DIR, JSON_DIR, path (+2 more)

### Community 29 - "CT10_Ctl_IOWS_0204.cpp"
Cohesion: 0.50
Nodes (4): ST_W10_BodyAccum, buf, cap, written

### Community 30 - "ST_A20_cfg_jsonFile_t"
Cohesion: 0.50
Nodes (4): , EN_WF10_REQ_COALESCED, EN_WF10_REQ_FAILED, EN_WF10_REQ_OK

### Community 31 - "_routeSystemPatchBody"
Cohesion: 0.17
Nodes (19): _ctlAccumJson(), _ctlOnReqEmptyCheck(), _crudAccumJson(), _crudOnReqEmptyCheck(), _netAccumJson(), _netOnReqEmptyCheck(), _routeWifiConfigPatchBody(), _sessAccumJson() (+11 more)

### Community 32 - "C10_Config_UzProf_Util_0204.cpp"
Cohesion: 0.14
Nodes (22): CL_C10_ConfigManager::deleteSchedule(), CL_C10_ConfigManager::addUserProfilesFromJson(), CL_C10_ConfigManager::deleteUserProfiles(), CL_C10_ConfigManager::updateUserProfilesFromJson(), C10_toJson_TriggerRule(), CL_C10_ConfigManager::patchUserProfilesFromJson(), CL_C10_ConfigManager::toJson_UserProfiles(), CL_C10_ConfigManager::loadUserProfiles() (+14 more)

### Community 33 - "W10_Web_Static_0204.cpp"
Cohesion: 0.14
Nodes (10): CL_W10_WebAPI::W10_registerGzipServe() [def], CL_W10_WebAPI::routeStaticAssets() [def], cloneStr2SharedStr_safe(), CL_W10_WebAPI::W10_getMenuJson(), CL_W10_WebAPI::W10_guessMime(), CL_W10_WebAPI::W10_registerStaticRoute(), W10_acceptsGzip(), W10_pathEndsWith() (+2 more)

### Community 34 - "mock_api_0204.py"
Cohesion: 0.18
Nodes (8): create_run_dir(), find_free_port(), find_repo_root(), load_tool_config(), _merge(), RunDir, strip_jsonc(), _to_bool()

### Community 35 - "graphify_sync_docs.py"
Cohesion: 0.08
Nodes (33): _api_base(), _build_file_node_map(), build_tid_map(), _build_uri_to_route_files(), _called(), _code_shaped(), collect_docs(), find_cpp_defs() (+25 more)

### Community 36 - "tool_common_0204.cjs"
Cohesion: 0.24
Nodes (9): merge(), createRunDir(), DEFAULTS, ENV_MAP, fs, loadToolConfig(), path, stamp() (+1 more)

### Community 37 - "CL_W10_WebAPI::begin"
Cohesion: 0.12
Nodes (16): CL_W10_WebAPI::routeConfigDirtySave() [def], CL_W10_WebAPI::routeConfigInit() [def], CL_W10_WebAPI::routeReload() [def], CL_W10_WebAPI::routeWindProfileID() [def], CL_W10_WebAPI::routeSchedules() [def], CL_W10_WebAPI::routeSchedulesID() [def], CL_W10_WebAPI::routeUserProfiles() [def], CL_W10_WebAPI::routeUserProfilesID() [def] (+8 more)

### Community 38 - "146.ai.voice.js"
Cohesion: 0.38
Nodes (9): detectLang(), isSTTSupported(), isTTSSupported(), speak(), startListening(), startWakeDetection(), stopListening(), stopSpeaking() (+1 more)

### Community 39 - "291.studio.js"
Cohesion: 0.16
Nodes (12): _defaultStep(), _loadProfile(), mount(), _onAddStep(), _onCancel(), _onDeleteStep(), _onMoveStep(), _onSave() (+4 more)

### Community 40 - "Dirty_setAtomic"
Cohesion: 0.11
Nodes (26): CL_C10_ConfigManager::addWindProfileFromJson(), CL_C10_ConfigManager::updateWindProfileFromJson(), C10_hasDupCode(), CL_C10_ConfigManager::patchWindDictFromJson(), CL_C10_ConfigManager::loadWindDict(), CL_C10_ConfigManager::saveWindDict(), C10_fromJson_WindPreset(), C10_fromJson_WindStyle() (+18 more)

### Community 41 - "294.timer_panel.js"
Cohesion: 0.24
Nodes (14): _bindEvents(), cancel(), _formatEndTime(), _formatTime(), getStatus(), init(), mount(), _notify() (+6 more)

### Community 43 - ".markDirty"
Cohesion: 0.17
Nodes (10): CL_CT10_ControlManager::stopUserProfile() [def], CL_N10_NvsManager::setRunMode() [def], CL_N10_NvsManager::isAutoComfort() [def], CL_CT10_ControlManager::applyManual(), CL_CT10_ControlManager::begin(), CL_CT10_ControlManager::setProfileMode(), CL_CT10_ControlManager::startUserProfileByNo(), CL_CT10_ControlManager::applyManualResolved() (+2 more)

### Community 44 - "Doc: Smart Nature Wind (WindScape)"
Cohesion: 0.11
Nodes (33): Table of Contents, 12 V Fan (Noctua NV‑FS1 Fan Kit or DIY), USB Powered, With Buck Converter, Software Setup, Preset Library, Configuration Reference, Smart Nature Wind (WindScape) (+25 more)

### Community 46 - "e2e_ui_browser_check_0204.cjs"
Cohesion: 0.12
Nodes (15): ADR-0010, listenFree(), ARGS, CFG, DIST_HTML_DIR, { execSync, spawn }, fs, HTML_DIR (+7 more)

### Community 47 - "e2e_stage8_4.py"
Cohesion: 0.20
Nodes (16): _diag(), _heap_avg(), main(), _mask(), post_gemini(), submit_gemini(), test_add_profile(), test_forbidden() (+8 more)

### Community 48 - "test_stack_hwm"
Cohesion: 0.15
Nodes (9): CL_W10_WebAPI::routeDiag() [def], _headers(), _http(), _post_gemini_raw(), _Resp, test_rate_limit(), test_stack_hwm(), _loop() (+1 more)

### Community 49 - "ST_W10_AiJobSlot_t"
Cohesion: 0.13
Nodes (15): EN_W10_AiJobState_t, EN_W10_AI_JOB_DONE, EN_W10_AI_JOB_ERROR, EN_W10_AI_JOB_IDLE, EN_W10_AI_JOB_RUNNING, ST_W10_AiJobSlot_t, enqueuedMs, finishedMs (+7 more)

### Community 50 - "pio_gzip_0204.py"
Cohesion: 0.15
Nodes (23): build_css_bundle(), build_js_bundle(), build_offline_zip(), _cache_bust_hash(), copy_json_assets(), _emit_bundle_chunk(), _env_flag(), find_project_root() (+15 more)

### Community 51 - "C10_Config_Extras_0204.cpp"
Cohesion: 0.19
Nodes (12): CL_C10_ConfigManager::patchNvsSpecFromJson(), CL_C10_ConfigManager::saveNvsSpecConfig(), CL_C10_ConfigManager::toJson_NvsSpec(), CL_C10_ConfigManager::toJson_WebPage(), ST_A20_NvsEntry_t, defaultValue, key, type (+4 more)

### Community 52 - "A40_Com_Utils_0204.h"
Cohesion: 0.09
Nodes (16): CL_S10_Simulation::_getAvgWindFast() [def], , EN_C10_NoOverlapPolicy_t, EN_C10_OVL_FAIL_ON_OVERLAP, EN_C10_OVL_SKIP_DISABLED, EN_C10_OVL_WARN_ONLY, ST_C10_NoOverlapResult_t, CL_C10_ConfigManager::deleteWindProfile() (+8 more)

### Community 53 - "260.page.monitor.js"
Cohesion: 0.19
Nodes (19): _bindStore(), _eventMarker(), _fmtAxisTime(), _fmtDuration(), _fmtTime(), _loadLiveData(), _loadRetro(), mount() (+11 more)

### Community 54 - "tools/README.md"
Cohesion: 0.10
Nodes (18): 1. 개발 환경, 2. SSOT 계약 문서 맵 — **섹션 단위 Read**, 3. 4대 불변 원칙 (위반 시 즉시 리젝트), 4. 주요 CLI (상세는 Skill 참조), 5. 세션 학습 영속화, 6. 코드 컨벤션 → 경로 트리거 rules, 7. 구현 방법론 (Agent SOP) 바인딩, 🌌 SmartNatureWind v0204 — 공통 에이전트 가이드 (AGENTS.md) (+10 more)

### Community 55 - "C10_Config_Sch_Util_0204.cpp"
Cohesion: 0.18
Nodes (16): CL_C10_ConfigManager::addScheduleFromJson(), CL_C10_ConfigManager::updateScheduleFromJson(), CL_C10_ConfigManager::patchSchedulesFromJson(), CL_C10_ConfigManager::toJson_Schedules(), CL_C10_ConfigManager::loadSchedules(), CL_C10_ConfigManager::saveSchedules(), C10_isSchIdDuplicated(), C10_isSchNoDuplicated() (+8 more)

### Community 56 - "ST_CT10_SessionContext_t"
Cohesion: 0.08
Nodes (23): EN_CT10_session_type_t, EN_CT10_trigger_t, EN_SESSION_runtime_t, ST_CT10_SessionContext_t, activeSchId, activeSchNo, autoSelect, autoSwitchAtMs (+15 more)

### Community 57 - "CT10_Monitor_0204.h"
Cohesion: 0.14
Nodes (11): CL_MON_Monitor::_aggregateWind() [def], CL_MON_Monitor::_aggregateSensor() [def], EN_MON_EventType_t, ST_MON_ConfigEvent_t, ST_MON_Sensor5Min_t, ST_MON_SensorRaw_t, ST_MON_StateEvent_t, ST_MON_SystemEvent_t (+3 more)

### Community 58 - ".begin"
Cohesion: 0.15
Nodes (7): CL_N10_NvsManager::setLastSchedule() [def], CL_N10_NvsManager::setLastUserProfile() [def], CL_N10_NvsManager::setOverrideFixed() [def], CL_N10_NvsManager::setManualSession() [def], CL_N10_NvsManager::begin() [def], CL_N10_NvsManager::loadRuntimeFromNvs() [def], CL_CT10_ControlManager::startOverrideFixed()

### Community 59 - "W10_Web_Routes_Control_0204.cpp"
Cohesion: 0.24
Nodes (6): CL_W10_WebAPI::routeControlSummary() [def], CL_W10_WebAPI::routeSimulation() [def], CL_W10_WebAPI::routeSimState() [def], CL_W10_WebAPI::routeMotionFeed() [def], CL_W10_WebAPI::routeChartHistory() [def], CL_W10_WebAPI::routeControl() [def]

### Community 60 - "CT10_Monitor_0204.cpp"
Cohesion: 0.17
Nodes (13): CL_MON_Monitor::_nowEpoch() [def], CL_MON_Monitor::tick() [def], CL_MON_Monitor::_captureWind() [def], CL_MON_Monitor::_captureSensor() [def], CL_MON_Monitor::_captureStateChange() [def], CL_MON_Monitor::_captureConfigChanges() [def], CL_MON_Monitor::_pushSystemEvent() [def], CL_MON_Monitor::flushCold() [def] (+5 more)

### Community 61 - "ST_COLD_Aggregator"
Cohesion: 0.11
Nodes (19): ST_COLD_Aggregator, bucketStart, gustCnt, humSum, lastConfigEpochFlushed, lastStateEpochFlushed, lastSystemEpochFlushed, motionCnt (+11 more)

### Community 62 - "240.page.settings.js"
Cohesion: 0.28
Nodes (10): asBool(), _bindTabs(), _doReload(), _loadSystem(), mount(), nz(), _onFactoryReset(), _onReload() (+2 more)

### Community 63 - "CL_WF10_WiFiManager"
Cohesion: 0.07
Nodes (24): CL_WF10_WiFiManager::startAP() [def], CL_WF10_WiFiManager::startSTA() [def], CL_WF10_WiFiManager::getWifiStateJson() [def], CL_WF10_WiFiManager::scanNetworksToJson() [def], CL_WF10_WiFiManager::_encTypeToString() [def], CL_WF10_WiFiManager::applyConfig() [def], CL_WF10_WiFiManager::_wifiTask() [def], ST_A20_WifiConfig_t (+16 more)

### Community 64 - "fe_minify_0204.cjs"
Cohesion: 0.33
Nodes (4): fs, main(), parseArgs(), path

### Community 65 - "ST_A20_cfg_jsonFile_t"
Cohesion: 0.17
Nodes (10): ST_A20_cfg_jsonFile_t, motion, nvsSpec, schedules, system, userProfiles, webPage, wifi (+2 more)

### Community 66 - "check_offline_secrets_0204.py"
Cohesion: 0.29
Nodes (9): default_targets(), _is_allowed(), _is_data_file(), _is_sensitive(), _is_target_rel(), main(), scan_bytes(), scan_text() (+1 more)

### Community 67 - "🚀 주요 실행 명령"
Cohesion: 0.14
Nodes (14): 1. 프론트엔드 번들링 & 배포 스테이징, 2-1. 통합 정적 게이트 (`test_unit/`), 2. CI / 품질 검증 게이트, 3. 계약 문서 관리 (`docs/contracts/`), 4. 브라우저 UI E2E (`test_e2e/`), 5. 실기 장치 E2E (`test_device/`, 장치 연결 시), 6. 지식 그래프 (`graphify-out/`, 저장소 루트 `tools/`), 📒 Runbook — 변경 유형별 실행 순서 (+6 more)

### Community 68 - "pathlib"
Cohesion: 0.27
Nodes (4): main(), _req(), _snapshot(), _strip()

### Community 69 - ".flush"
Cohesion: 0.20
Nodes (5): CL_N10_NvsManager::tick() [def], CL_N10_NvsManager::resetRuntime() [def], CL_N10_NvsManager::flush() [def], CL_N10_NvsManager::end() [def], CL_N10_NvsManager::flushIfNeeded() [def]

### Community 70 - "ST_CT10_PausedExec"
Cohesion: 0.20
Nodes (10): ST_CT10_PausedExec, override, profileIndex, profileSegRt, runSource, triggerRt, valid, EN_CT10_run_source_t (+2 more)

### Community 71 - "999a.nowplaying.js"
Cohesion: 0.26
Nodes (18): formatTime(), getPresetStyleDisplayName(), getProfileDisplayName(), getSession(), init(), isSessionVisible(), onExpand(), onPauseOrResume() (+10 more)

### Community 72 - "CT10_Ctl_Ctl_0204.cpp"
Cohesion: 0.07
Nodes (30): CL_CT10_ControlManager::clearSessionAutoOff() [def], CL_CT10_ControlManager::getSessionAutoOffRemainSec() [def], CL_CT10_ControlManager::getTimerDurationMin() [def], CL_CT10_ControlManager::isSessionActive() [def], CL_CT10_ControlManager::isSessionPaused() [def], CL_CT10_ControlManager::applyMotionSimConfigToSim() [def], CL_CT10_ControlManager::tick() [def], CL_CT10_ControlManager::clearManual() [def] (+22 more)

### Community 73 - "CL_N10_NvsManager"
Cohesion: 0.07
Nodes (28): CL_N10_NvsManager, G_N10_KEY_AI_AUDIO_SEC, G_N10_KEY_AI_COST, G_N10_KEY_AI_RESET_DATE, G_N10_KEY_AI_TURN_COUNT, G_N10_KEY_AUTO_COMFORT, G_N10_KEY_LAST_PROFILE, G_N10_KEY_LAST_SCHEDULE (+20 more)

### Community 74 - "CL_CT10_ControlManager::exportStateJson_v02"
Cohesion: 0.14
Nodes (10): CL_CT10_ControlManager::decideRunSource() [def], EN_CT10_state_t, ST_CT10_Decision_t, CL_CT10_ControlManager::exportChartJson(), CL_CT10_ControlManager::exportStateJson_v02(), CL_CT10_ControlManager::exportSummaryJson(), CL_CT10_ControlManager::applyDecision(), CT10_reasonToString() (+2 more)

### Community 75 - "._readHeader"
Cohesion: 0.25
Nodes (4): CL_MON_Monitor::_readHeader() [def], CL_MON_Monitor::queryPastEvents() [def], CL_MON_Monitor::exportCsv() [def], ST_MON_FileHeader_t

### Community 76 - "A23_Com_ResetCfg_0204.h"
Cohesion: 0.13
Nodes (17): ST_A20_MotPirCfg_t, ST_A20_MotSimCfg_t, ST_A20_MotTiming_t, ST_A20_PIR_t, ST_A20_Step_t, , EN_A20_WIFI_MODE_AP, EN_A20_WIFI_MODE_AP_STA (+9 more)

### Community 77 - ".getDutyPercent"
Cohesion: 0.40
Nodes (3): CL_S10_Simulation::patchFromJson(), CL_S10_Simulation::toChartJson(), CL_S10_Simulation::toJson()

### Community 78 - "graphify_init.py"
Cohesion: 0.13
Nodes (13): build_parser(), cmd_build(), cmd_check(), cmd_explain(), cmd_export(), cmd_mcp(), cmd_path(), cmd_query() (+5 more)

### Community 79 - ".isManualOvrSchedule"
Cohesion: 0.22
Nodes (11): drop_cosmetic_churn(), git(), git_dir(), _graph_key(), install(), launch_background(), lock_path(), log() (+3 more)

### Community 81 - "147.ai.live.js"
Cohesion: 0.28
Nodes (13): _clearSessionTimers(), _emitState(), getTodayDateStr(), _handleClose(), _handleMessage(), _handleToolCall(), _reportUsageDelta(), _sendSetup() (+5 more)

### Community 82 - ".addAIAudioUsage"
Cohesion: 0.25
Nodes (4): CL_N10_NvsManager::saveAIDailyUsageInternal() [def], CL_N10_NvsManager::addAIAudioUsage() [def], CL_N10_NvsManager::resetAIDailyUsageIfNeeded() [def], CL_N10_NvsManager::forceResetAIDailyUsage() [def]

### Community 83 - "buildQuery"
Cohesion: 0.67
Nodes (3): buildQuery(), getMonitor(), overrideFixed()

### Community 84 - "998.offline_0204.js"
Cohesion: 0.12
Nodes (14): applyScenario(), ensureApi(), exportBackup(), importBackup(), ADR-0002, persistCache(), renderOfflineToolbar(), updateLayout() (+6 more)

### Community 85 - "CL_M10_MotionLogic"
Cohesion: 0.13
Nodes (9): CL_CT10_ControlManager::feedPIR(), CL_M10_MotionLogic, _onChange, _pir, s_stateMutex, _state, ST_M10_MotionState_t, ST_M10_PIR_rt_t (+1 more)

### Community 86 - ".routeUpload"
Cohesion: 0.31
Nodes (4): CL_W10_WebAPI::routeUpload() [def], CL_W10_WebAPI::routeUpdate() [def], CL_W10_WebAPI::getUploadPath(), extractSafeFileName()

### Community 87 - "check_js_syntax_0204.py"
Cohesion: 0.46
Nodes (5): check_dist(), check_src(), main(), _node(), _node_check()

### Community 88 - "W10_Web_Routes_Network_0204.cpp"
Cohesion: 0.47
Nodes (4): CL_W10_WebAPI::routeWifiConfig() [def], CL_W10_WebAPI::routeTimeSet() [def], CL_W10_WebAPI::routeFirmwareCheck() [def], _w10_compareSemVer()

### Community 89 - "030.util.level.js"
Cohesion: 0.70
Nodes (4): applyTo(), atLeast(), current(), set()

### Community 90 - "sys"
Cohesion: 0.19
Nodes (12): add_revision(), bump_version(), _cells(), _err(), find_repo_root(), _info(), main(), _plain() (+4 more)

### Community 92 - "WsClient"
Cohesion: 0.22
Nodes (4): closeAll(), get(), initByLevel(), WsClient

### Community 93 - "130.ui.form.js"
Cohesion: 0.19
Nodes (8): append(), _drawSpark(), _levelClass(), refresh(), render(), setItems(), setSelected(), _trim()

### Community 94 - "CT10_Monitor_0204.cpp"
Cohesion: 0.15
Nodes (10): CL_MON_Monitor::queryWind() [def], CL_MON_Monitor::queryState() [def], CL_MON_Monitor::queryConfig() [def], CL_MON_Monitor::querySensor() [def], CL_MON_Monitor::querySystem() [def], CL_MON_Monitor::queryTimeline() [def], CL_MON_Monitor::querySessionSummary() [def], CL_W10_WebAPI::routeMonitor() [def] (+2 more)

### Community 95 - "CL_P10_PWM"
Cohesion: 0.14
Nodes (10): ST_A20_FanConfig_t, CL_P10_PWM, G_P10_CURVE_SPAN1, G_P10_CURVE_SPAN2, G_P10_CURVE_SPLIT1, G_P10_CURVE_SPLIT2, G_P10_CURVE_ZERO_THRESHOLD, _state (+2 more)

### Community 96 - "270.page.network.js"
Cohesion: 0.29
Nodes (11): _loadSystemTime(), _loadWifiConfig(), _loadWifiState(), mount(), _onAddSta(), _onConnectSsid(), _onDeleteSta(), _onSaveTime() (+3 more)

### Community 97 - "290.page.ai.js"
Cohesion: 0.30
Nodes (11): _appendMessage(), _loadCostStatus(), mount(), _onClearHistory(), _onLiveToggle(), _onSend(), _onVoiceToggle(), _renderHistory() (+3 more)

### Community 98 - "W10_Web_Routes_AILive_0204.cpp"
Cohesion: 0.24
Nodes (11): convert_rule(), convert_workflow(), extract_globs(), main(), _prune_orphans(), split_frontmatter(), sync_rules(), sync_skills() (+3 more)

### Community 100 - "re"
Cohesion: 0.13
Nodes (20): allow_list(), commit_cell(), find_plan_phases(), git(), main(), parse_phases(), plan_refs_key(), read_commits() (+12 more)

### Community 101 - "135.util.preview.js"
Cohesion: 0.09
Nodes (29): _applyInitial(), _drawOverlay(), _ensurePreviewBuffer(), _exportCsv(), ADR-0005, mount(), _onWsChart(), _pushPoint() (+21 more)

### Community 102 - "C10_Config_Sys_0204.cpp"
Cohesion: 0.13
Nodes (22): C10_wsChannelFromName(), CL_C10_ConfigManager::loadMotionConfig(), CL_C10_ConfigManager::loadSystemConfig(), CL_C10_ConfigManager::loadWifiConfig(), CL_C10_ConfigManager::patchMotionFromJson(), CL_C10_ConfigManager::patchWifiFromJson(), CL_C10_ConfigManager::saveMotionConfig(), CL_C10_ConfigManager::saveWifiConfig() (+14 more)

### Community 103 - ".tick"
Cohesion: 0.19
Nodes (13): CL_S10_Simulation::tick() [def], CL_S10_Simulation::calcThermalEnvelope() [def], CL_S10_Simulation::updateGust() [def], CL_S10_Simulation::updateThermal() [def], CL_S10_Simulation::generateTarget() [def], CL_S10_Simulation::initPhaseFromBase() [def], CL_S10_Simulation::updatePhase() [def], clampVal() (+5 more)

### Community 109 - "run_unit_0204.py"
Cohesion: 0.20
Nodes (9): changed_files(), _dist_stale_warning(), _git_lines(), main(), map_changed(), _parse_list(), _py(), _run_budget() (+1 more)

### Community 113 - "CL_A40_MutexGuard_Semaphore"
Cohesion: 0.24
Nodes (4): CL_A40_MutexGuard_Semaphore, _acquired, _caller, _mutexPtr

### Community 116 - "enhance_index_links_0204.py"
Cohesion: 0.16
Nodes (7): build_anchor_map(), find_block(), github_anchor(), linkify_block(), main(), process_doc(), verify_anchors()

### Community 120 - "argparse"
Cohesion: 0.18
Nodes (6): baseline_limits(), check_bundle_budget(), _default_dist_dir(), _fmt(), main(), main()

### Community 123 - "999.app.js"
Cohesion: 0.24
Nodes (6): hide(), _remove(), _renderHeaderIndicator(), show(), start(), update()

### Community 124 - "033.util.template.js"
Cohesion: 0.32
Nodes (11): ai(), chart(), diagnostics(), firmware(), logs(), network(), sensors(), settings() (+3 more)

### Community 125 - "070.router.js"
Cohesion: 0.30
Nodes (9): capitalize(), _clearMain(), _closeSidebarOnMobile(), dispatch(), init(), parseHash(), renderNavMenu(), _showError() (+1 more)

### Community 127 - "W10_Web_Gemini_0204.cpp"
Cohesion: 0.10
Nodes (16): CL_CT10_ControlManager::getSessionSnapshot() [def], CL_W10_WebAPI::routeGeminiProxy() [def], CL_W10_WebAPI::routeAIExecuteAction() [def], appendAIFunctionDeclarations(), buildAIPromptStrict(), buildSpeechHint(), computeSessionHash(), presetCodeToKorean() (+8 more)

### Community 130 - "031.util.dom.js"
Cohesion: 0.28
Nodes (3): escape(), html(), tooltip()

### Community 132 - "293.schedule_panel.js"
Cohesion: 0.38
Nodes (8): _fmtTotal(), _load(), mount(), _onDelete(), _onToggle(), _openEditor(), _render(), _renderScheduleCard()

### Community 133 - "300.page.windprofile.js"
Cohesion: 0.36
Nodes (7): _load(), mount(), _onAdd(), _onDelete(), _onEdit(), _openEditor(), _renderList()

### Community 134 - "020.i18n.js"
Cohesion: 0.42
Nodes (9): applyTo(), hasKey(), _pickLocalizedField(), presetName(), presetStyleName(), profileName(), setLang(), styleName() (+1 more)

### Community 137 - "147b.audio.playback.js"
Cohesion: 0.33
Nodes (8): base64ToArrayBuffer(), close(), enqueueArrayBuffer(), enqueueBase64Pcm(), _ensureAudioContext(), flush(), pcm16ToFloat32(), _setPlaying()

### Community 138 - "ST_ChartEntry"
Cohesion: 0.18
Nodes (11): ST_ChartEntry, gust_active, intensity, preset_index, pwm_duty, target_wind, thermal_active, timestamp (+3 more)

### Community 142 - "package.json"
Cohesion: 0.20
Nodes (11): esbuild, playwright, description, devDependencies, esbuild@0.28.2, playwright@1.62.1, engines, node (+3 more)

### Community 148 - "117.ui.haptic.js"
Cohesion: 0.38
Nodes (9): error(), isSupported(), snap(), stepChange(), stop(), success(), toggle(), _vibrate() (+1 more)

### Community 160 - "115.ui.eq.js"
Cohesion: 0.36
Nodes (6): clear(), push(), render(), resize(), start(), tick()

### Community 161 - "120.ui.chart.js"
Cohesion: 0.39
Nodes (7): clear(), destroy(), draw(), push(), resize(), setMaxPoints(), updateHover()

### Community 162 - "src_v0204_fw_control_ct10_monitor_0204"
Cohesion: 0.22
Nodes (9): , EN_MON_EVENT_AUTOOFF, EN_MON_EVENT_MANUAL_OVERRIDE, EN_MON_EVENT_PAUSE, EN_MON_EVENT_RESUME, EN_MON_EVENT_SESSION_END, EN_MON_EVENT_SESSION_START, EN_MON_EVENT_STATE_CHANGE (+1 more)

### Community 175 - "310.page.rules.js"
Cohesion: 0.46
Nodes (5): _load(), mount(), _onEditRule(), _render(), _ruleSummary()

### Community 177 - "_rebind"
Cohesion: 0.46
Nodes (6): _calcPreview(), _nz(), _renderRuleForm(), _setPath(), showModal(), _rebind()

### Community 178 - "S10_Simul_Core_0204.cpp"
Cohesion: 0.48
Nodes (3): CL_S10_Simulation::resetDefaults() [def], CL_S10_Simulation::applyResolvedWind(), CL_S10_Simulation::begin()

### Community 182 - "e2e_phase2.py"
Cohesion: 0.09
Nodes (43): CL_CT10_ControlManager::tickAutoComfort() [def], CL_CT10_ControlManager::tickRuleComfort() [def], CL_W10_WebAPI::routeComfort() [def], CL_W10_WebAPI::routeSession() [def], CL_W10_WebAPI::routeState() [def], CL_W10_WebAPI::routeSystem() [def], CL_W10_WebAPI::routeMotion() [def], CL_W10_WebAPI::routeMetrics() [def] (+35 more)

### Community 190 - "CL_A30_LED"
Cohesion: 0.17
Nodes (6): CL_A30_LED, _lastLedMs, _ledState, _numPixels, _pin, _pixel

### Community 197 - "A20_Const_Sys_0204.h"
Cohesion: 0.06
Nodes (37): CL_C10_ConfigManager::saveWebPageConfig(), ST_A20_CommonAsset_t, isCommon, path, uri, ST_A20_PageAsset_t, path, uri (+29 more)

### Community 198 - "260.page.firmware.js"
Cohesion: 0.43
Nodes (4): _loadVersion(), mount(), _onUploadFile(), _onUploadFw()

### Community 205 - "250.page.diagnostics.js"
Cohesion: 0.47
Nodes (3): mount(), _refresh(), _showConfig()

### Community 206 - "280.page.logs.js"
Cohesion: 0.47
Nodes (3): _exportJson(), _loadInitial(), mount()

### Community 207 - "998.overlay.onboarding.js"
Cohesion: 0.60
Nodes (5): start(), _stepFirstBreeze(), _stepLang(), _stepStartNow(), _stepWifi()

### Community 211 - "110.ui.slider.js"
Cohesion: 0.53
Nodes (4): finalize(), set(), snapToNearest(), updateUI()

### Community 212 - "147a.audio.capture.js"
Cohesion: 0.53
Nodes (4): arrayBufferToBase64(), isSupported(), start(), stop()

### Community 231 - "1.3 🎵 Wind Playlist — 바람을 재생하다"
Cohesion: 0.50
Nodes (4): 규칙 준수 여부 점검 (Audit), Doc: /maintenance - 규칙 유지보수 워크플로우, 규칙 고도화 (Improvement), 코드 보완 (Refactor)

### Community 236 - "4.2 🟠 P1 — 기능 확장 · i18n · 메모리/바인딩 안전성"
Cohesion: 0.73
Nodes (5): _clamp(), getGustGuide(), getIntensityGuide(), getVariabilityGuide(), _tr()

### Community 263 - "999b.ai-sheet.js"
Cohesion: 0.31
Nodes (13): _appendBubble(), _bindEvents(), close(), init(), _loadCostBadge(), _onSend(), _onVoiceInput(), open() (+5 more)

### Community 534 - "CL_C10_ConfigManager::getDirtyStatus"
Cohesion: 0.40
Nodes (3): CL_A40_MuxGuard_Critical, _flagSpinlock, Dirty_clearAtomic()

## Knowledge Gaps
- **495 isolated node(s):** `ADR-0002`, `ADR-0005`, `ADR-0005`, `ADR-0002`, `ADR-0005` (+490 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 1010 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **21 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `` connect `src_v0204_fw_control_ct10_ctl_0204` to `CL_CT10_ControlManager`, `CT10_Ctl_Basic_0204.cpp`, `.log`, `millis`, `CT10_Ctl_IOWS_0204.cpp`, `010.config.js`, `.markDirty`, `e2e_stage8_4.py`, `A40_Com_Utils_0204.h`, `ST_CT10_SessionContext_t`, `CT10_Monitor_0204.h`, `ST_CT10_PausedExec`, `CT10_Ctl_Ctl_0204.cpp`, `CL_CT10_ControlManager::exportStateJson_v02`, `A23_Com_ResetCfg_0204.h`, `998.offline_0204.js`, `W10_Web_Gemini_0204.cpp`, `000.const.js`?**
  _High betweenness centrality (0.194) - this node is a cross-community bridge._
- **Are the 9 inferred relationships involving `CL_CT10_ControlManager` (e.g. with `.routeChartHistory()` and `.routeControl()`) actually correct?**
  _`CL_CT10_ControlManager` has 9 INFERRED edges - model-reasoned connections that need verification._
- **What connects `ADR-0002`, `ADR-0005`, `ADR-0005` to the rest of the system?**
  _495 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `C10_Config_Core_0204.cpp` be split into smaller, more focused modules?**
  _Cohesion score 0.11375661375661375 - nodes in this community are weakly interconnected._
- **Why does `CL_CT10_ControlManager` connect `CL_CT10_ControlManager` to `C10_Config_Core_0204.cpp`, `CL_S10_Simulation`, `CT10_Ctl_Basic_0204.cpp`, `CL_W10_WebAPI`, `src_v0204_fw_control_ct10_ctl_0204`, `.log`, `millis`, `Json_copyStr`, `.log`, `.getLocalTime`, `CT10_Ctl_IOWS_0204.cpp`, `N10_NvsManager_0204.cpp`, `CL_W10_WebAPI::begin`, `Dirty_setAtomic`, `.markDirty`, `ST_CT10_SessionContext_t`, `.begin`, `W10_Web_Routes_Control_0204.cpp`, `ST_CT10_PausedExec`, `CT10_Ctl_Ctl_0204.cpp`, `CL_CT10_ControlManager::exportStateJson_v02`, `CL_M10_MotionLogic`, `CL_P10_PWM`, `W10_Web_Gemini_0204.cpp`, `e2e_phase2.py`?**
  _High betweenness centrality (0.087) - this node is a cross-community bridge._
- **Are the 8 inferred relationships involving `CL_S10_Simulation` (e.g. with `.tickOverride()` and `CL_CT10_ControlManager::applyRuleComfortStyle()`) actually correct?**
  _`CL_S10_Simulation` has 8 INFERRED edges - model-reasoned connections that need verification._
- **Should `CL_C10_ConfigManager` be split into smaller, more focused modules?**
  _Cohesion score 0.03894230769230769 - nodes in this community are weakly interconnected._