<!-- tool_inv_scaffold_0204.py 생성 — 기준 2955cc5 -->

## 라우트

| 경로 | 페이지 | 탭 | 레벨 | 사이드바 | 하단 탭 |
|---|---|---|---|:-:|:-:|
| `/home` | Dashboard | control | L1 | ● | ● |
| `/home/control` | Dashboard | control | L1 |  |  |
| `/home/env` | Dashboard | env | L1 |  |  |
| `/home/preset` | Dashboard | preset | L1 |  |  |
| `/wind` | Automation | studio | L2 | ● | ● |
| `/wind/studio` | Automation | studio | L2 |  |  |
| `/wind/simulation` | Automation | simulation | L2 |  |  |
| `/wind/playlist` | Automation | playlist | L2 |  |  |
| `/wind/presets` | Windprofile | — | L3 |  |  |
| `/automation` | Automation | schedule | L2 | ● | ● |
| `/automation/schedule` | Automation | schedule | L2 |  |  |
| `/automation/timer` | Automation | timer | L2 |  |  |
| `/automation/rules` | Automation | rules | L2 |  |  |
| `/ai` | AI | — | L2 | ● |  |
| `/monitor` | Monitor | — | L2 | ● | ● |
| `/monitor/chart` | Chart | — | L2 | ● |  |
| `/monitor/sensors` | Sensors | — | L2 |  |  |
| `/monitor/history` | Monitor | — | L2 |  |  |
| `/monitor/logs` | Logs | — | L3 | ● |  |
| `/settings` | Settings | general | L2 | ● | ● |
| `/settings/general` | Settings | general | L2 |  |  |
| `/settings/network` | Network | network | L3 | ● |  |
| `/settings/hardware` | Settings | hardware | L2 |  |  |
| `/settings/firmware` | Firmware | — | L4 | ● |  |
| `/settings/diagnostics` | Diagnostics | — | L4 | ● |  |

## API (72개 경로)

| ID | 메서드 | 경로 | API 문서 절 | 화면 클라이언트(사용 화면 수, ✕=미사용) | 같은 효과 묶음 | 사용자 과업 | 목표 대응 |
|---|---|---|---|---|---|---|---|
| AP-001 | GET | `/version` | API §2 | `version`(3) |  |  |  |
| AP-002 | GET | `/system/firmware/check` | API §2 | `checkFw`(1) |  |  |  |
| AP-003 | GET·POST·PATCH | `/system` | API §2 | `getSystem`(2), `patchSystem`(2) |  |  |  |
| AP-004 | POST | `/control/reboot` | API §2 | — |  |  |  |
| AP-005 | POST | `/control/factoryReset` | API §2 | — |  |  |  |
| AP-006 | GET | `/diag` | API §2 | `diag`(3) |  |  |  |
| AP-007 | GET | `/metrics` | API §2 | `getMetrics`(1) |  |  |  |
| AP-008 | GET | `/logs` | API §2 | `getLogs`(1) |  |  |  |
| AP-009 | GET | `/auth/test` | API §2 | — |  |  |  |
| AP-010 | POST | `/system/time/set` | API §2 | `setTime`(✕) |  |  |  |
| AP-011 | GET | `/menu` | API §2 | — |  |  |  |
| AP-012 | GET | `/wifi/scan` | API §3 | `scanWifi`(2) |  |  |  |
| AP-013 | GET | `/wifi/state` | API §3 | `getWifiState`(2) |  |  |  |
| AP-014 | GET·POST·PATCH | `/wifi/config` | API §3 | `getWifiConfig`(1), `patchWifi`(1) |  |  |  |
| AP-015 | GET | `/state` | API §4 | `getState`(5) |  |  |  |
| AP-016 | POST | `/session/start` | API §4 | `startSession`(4), `startPlaylist`(3), `startPreset`(3), `startFixed`(1) |  |  |  |
| AP-017 | POST | `/session/pause` | API §4 | `pauseSession`(2) |  |  |  |
| AP-018 | POST | `/session/resume` | API §4 | `resumeSession`(2) |  |  |  |
| AP-019 | POST | `/session/stop` | API §4 | `stopSession`(6) |  |  |  |
| AP-020 | PATCH | `/session/rule` | API §4 | `patchSessionRule`(1) |  |  |  |
| AP-021 | GET | `/session/current` | API §4 | `getCurrentSession`(✕) |  |  |  |
| AP-022 | POST | `/session/schedule-override` | API §4 | `setScheduleOverride`(✕) |  |  |  |
| AP-023 | POST | `/control/profile/select` | API §4 | — |  |  |  |
| AP-024 | POST | `/control/profile/stop` | API §4 | — |  |  |  |
| AP-025 | POST | `/control/override/fixed` | API §4 | `overrideFixed`(✕) |  |  |  |
| AP-026 | POST | `/control/override/preset` | API §4 | `overridePreset`(1) |  |  |  |
| AP-027 | POST | `/control/override/clear` | API §4 | `overrideClear`(✕) |  |  |  |
| AP-028 | POST | `/control/ack` | API §4 | `ackEvent`(1) |  |  |  |
| AP-029 | GET·POST | `/control/mode` | API §4 | `setMode`(✕), `getMode`(✕) |  |  |  |
| AP-030 | GET·POST·DELETE | `/control/timer` | API §4 | `setControlTimer`(1), `cancelControlTimer`(1), `getControlTimer`(✕) |  |  |  |
| AP-031 | GET·POST | `/simulation` | API §4 | `patchSim`(2), `getSim`(✕) |  |  |  |
| AP-032 | GET | `/sim/state` | API §4 | `getSimState`(1) |  |  |  |
| AP-033 | GET·POST·PATCH | `/motion` | API §4 | `getMotion`(1), `patchMotion`(1) |  |  |  |
| AP-034 | POST | `/motion/pir/feed` | API §4 | `feedPir`(3) |  |  |  |
| AP-035 | GET | `/comfort` | API §4 | `getComfort`(1) |  |  |  |
| AP-036 | GET·POST | `/comfort/auto` | API §4 | `setAutoComfort`(3), `getAutoComfortStatus`(2) |  |  |  |
| AP-037 | GET | `/config` | API §5 | `getConfigAll`(1) |  |  |  |
| AP-038 | POST | `/config/save` | API §5 | `saveConfig`(8) |  |  |  |
| AP-039 | GET | `/config/dirty` | API §5 | `getConfigDirty`(2) |  |  |  |
| AP-040 | POST | `/config/init` | API §5 | `factoryReset`(2) |  |  |  |
| AP-041 | POST | `/reload` | API §5 | `reload`(3) |  |  |  |
| AP-042 | GET | `/windDict` | API §5 | `getWindDict`(2) |  |  |  |
| AP-043 | GET·POST | `/windProfile` | API §5 | `listWindProfiles`(2), `addWindProfile`(1), `updateWindProfile`(1), `deleteWindProfile`(1) |  |  |  |
| AP-044 | PUT·DELETE | `/windProfile/{id}` | API §5 | — |  |  |  |
| AP-045 | GET·POST | `/schedules` | API §5 | `listSchedules`(3), `addSchedule`(1), `updateSchedule`(2), `deleteSchedule`(1) |  |  |  |
| AP-046 | PUT·DELETE | `/schedules/{id}` | API §5 | — |  |  |  |
| AP-047 | GET·POST | `/user_profiles` | API §5 | `listProfiles`(5), `addProfile`(2), `updateProfile`(4), `deleteProfile`(1) |  |  |  |
| AP-048 | PUT·DELETE | `/user_profiles/{id}` | API §5 | — |  |  |  |
| AP-049 | POST | `/user_profiles/patch` | API §5 | `patchProfiles`(✕) |  |  |  |
| AP-050 | GET | `/monitor` | API §6 | `getMonitor`(1) |  |  |  |
| AP-051 | GET | `/monitor/events` | API §6 | — |  |  |  |
| AP-052 | GET | `/monitor/export` | API §6 | — |  |  |  |
| AP-053 | GET | `/monitor/timeline` | API §6 | `getMonitorTimeline`(1), `getTimeline`(1) |  |  |  |
| AP-054 | GET | `/monitor/session-summary` | API §6 | `getSessionSummary`(1) |  |  |  |
| AP-055 | GET | `/control/summary` | API §6 | `getSummary`(✕) |  |  |  |
| AP-056 | GET | `/sim/chart` | API §6 | `getChartHistory`(3) |  |  |  |
| AP-057 | GET·POST | `/ai/gemini` | API §7 | `gemini`(3) |  |  |  |
| AP-058 | POST | `/ai/execute-action` | API §7 | `executeAiAction`(1) |  |  |  |
| AP-059 | POST | `/ai/live-token` | API §7 | `getAiLiveToken`(1) |  |  |  |
| AP-060 | POST | `/ai/live-function` | API §7 | `callAiLiveFunction`(1) |  |  |  |
| AP-061 | GET | `/ai/live-config` | API §7 | `getAiLiveConfig`(1) |  |  |  |
| AP-062 | GET | `/ai/cost-status` | API §7 | `getAiCostStatus`(2) |  |  |  |
| AP-063 | POST | `/ai/usage` | API §7 | `reportAiUsage`(1) |  |  |  |
| AP-064 | POST | `/ai/cost-reset` | API §7 | `resetAiCost`(✕) |  |  |  |
| AP-065 | POST | `/fileUpload` | API §8 | `uploadFile`(✕) |  |  |  |
| AP-066 | POST | `/fwUpdate` | API §8 | `uploadFirmware`(✕) |  |  |  |
| AP-067 | GET | `/index.html` | API §8 | — |  |  |  |
| AP-068 | WS | `/ws/state` | API §9 | — |  |  |  |
| AP-069 | WS | `/ws/metrics` | API §9 | — |  |  |  |
| AP-070 | WS | `/ws/chart` | API §9 | — |  |  |  |
| AP-071 | WS | `/ws/summary` | API §9 | — |  |  |  |
| AP-072 | WS | `/ws/log` | API §9 | — |  |  |  |

### API 문서에 없는 클라이언트 경로

(없음)

## 설정 JSON 키 묶음 (33)

| ID | 파일 | 키 묶음 | 하위 키 | 용도 | 편집 화면 | 사용자 과업 | 목표 대응 |
|---|---|---|---|---|---|---|---|
| CF-001 | `10_cfg_jsonFile.json` | `configJsonFile` | `motion`, `nvsSpec`, `schedules`, `system`, `userProfiles`, `webPage`, `wifi`, `windDict` |  |  |  |  |
| CF-002 | `cfg_motion_0204.json` | `motion` | `jsonFile` |  |  |  |  |
| CF-003 | `cfg_motion_0204.json` | `motion.pir` | `enabled`, `holdSec` |  |  |  |  |
| CF-004 | `cfg_motion_0204.json` | `motion.sim` | `fanLimit`, `fanPowerEnabled`, `gustFreq`, `intensity`, `minFan`, `presetCode`, `styleCode`, `thermalRadius`, `thermalStrength`, `turbLenScale`, `turbSigma`, `variability` |  |  |  |  |
| CF-005 | `cfg_motion_0204.json` | `motion.timing` | `gustIntervalMs`, `simIntervalMs`, `thermalIntervalMs` |  |  |  |  |
| CF-006 | `cfg_nvsSpec_0204.json` | `nvsSpec` | `jsonFile`, `namespace`, `version` |  |  |  |  |
| CF-007 | `cfg_nvsSpec_0204.json` | `nvsSpec.entries[]` | `defaultValue`, `key`, `type` |  |  |  |  |
| CF-008 | `cfg_pages_0204.json` | `(최상위)` | `assets` |  |  |  |  |
| CF-009 | `cfg_pages_0204.json` | `pages[]` | `enable`, `isMain`, `label`, `order`, `path`, `uri` |  |  |  |  |
| CF-010 | `cfg_pages_0204.json` | `pages[].pageAssets[]` | `path`, `uri` |  |  |  |  |
| CF-011 | `cfg_pages_0204.json` | `reDirect[]` | `uriFrom`, `uriTo` |  |  |  |  |
| CF-012 | `cfg_schedules_0204.json` | `(최상위)` | `jsonFile`, `version` |  |  |  |  |
| CF-013 | `cfg_schedules_0204.json` | `schedules[]` | `enabled`, `name`, `profileId`, `ruleOverride`, `schId`, `schNo` |  |  |  |  |
| CF-014 | `cfg_schedules_0204.json` | `schedules[].period` | `days`, `enabled`, `endTime`, `startTime` |  |  |  |  |
| CF-015 | `cfg_schedules_0204.json` | `schedules[].rule` | `diLow`, `diLow.enabled`, `diLow.hysteresis`, `diLow.mode`, `diLow.threshold`, `offTime`, `offTime.enabled`, `offTime.time`, `pirPause`, `pirPause.enabled`, `pirPause.holdSec`, `smartComfort`, `smartComfort.enabled`, `smartComfort.intervalMin`, `smartComfort.level`, `tempLow`, `tempLow.enabled`, `tempLow.hysteresis`, `tempLow.mode`, `tempLow.threshold`, `timer`, `timer.enabled`, `timer.minutes` |  |  |  |  |
| CF-016 | `cfg_system_0204.json` | `hw.fanConfig` | `comfortPercentMax`, `comfortPercentMin`, `hardPercentMax`, `startPercentMin` |  |  |  |  |
| CF-017 | `cfg_system_0204.json` | `hw.fanPwm` | `channel`, `freq`, `pin`, `res` |  |  |  |  |
| CF-018 | `cfg_system_0204.json` | `hw.led` | `defaultBrightness`, `numPixels`, `pin` |  |  |  |  |
| CF-019 | `cfg_system_0204.json` | `hw.pir` | `debounceSec`, `enabled`, `holdSec`, `pin` |  |  |  |  |
| CF-020 | `cfg_system_0204.json` | `hw.tempHum` | `enabled`, `intervalSec`, `pin`, `type` |  |  |  |  |
| CF-021 | `cfg_system_0204.json` | `meta` | `deviceName`, `lastUpdate`, `version` |  |  |  |  |
| CF-022 | `cfg_system_0204.json` | `security` | `apiKey`, `geminiApiKey` |  |  |  |  |
| CF-023 | `cfg_system_0204.json` | `system.logging` | `level`, `maxEntries` |  |  |  |  |
| CF-024 | `cfg_system_0204.json` | `system.webSocket` | `wsChConfig`, `wsChConfig[].chIdx`, `wsChConfig[].chIntervalMs`, `wsChConfig[].chName`, `wsChConfig[].priority`, `wsEtcConfig`, `wsEtcConfig.chartLargeBytes`, `wsEtcConfig.chartThrottleMul`, `wsEtcConfig.wsCleanupMs` |  |  |  |  |
| CF-025 | `cfg_system_0204.json` | `timeCfg` | `ntpFallbackServers`, `ntpServer`, `syncIntervalMin`, `timezone` |  |  |  |  |
| CF-026 | `cfg_userProfile_0204.json` | `userProfiles` | `jsonFile`, `version` |  |  |  |  |
| CF-027 | `cfg_userProfile_0204.json` | `userProfiles.profiles[]` | `enabled`, `name`, `profileId`, `profileNo`, `repeatCount`, `repeatSegments`, `rule`, `rule.diLow`, `rule.diLow.enabled`, `rule.diLow.hysteresis`, `rule.diLow.mode`, `rule.diLow.threshold`, `rule.offTime`, `rule.offTime.enabled`, `rule.offTime.time`, `rule.pirPause`, `rule.pirPause.enabled`, `rule.pirPause.holdSec`, `rule.smartComfort`, `rule.smartComfort.enabled`, `rule.smartComfort.intervalMin`, `rule.smartComfort.level`, `rule.tempLow`, `rule.tempLow.enabled`, `rule.tempLow.hysteresis`, `rule.tempLow.mode`, `rule.tempLow.threshold`, `rule.timer`, `rule.timer.enabled`, `rule.timer.minutes`, `steps`, `steps[].durationMin`, `steps[].fixedSpeed`, `steps[].override`, `steps[].override.enabled`, `steps[].override.gustFrequency`, `steps[].override.windIntensity`, `steps[].override.windVariability`, `steps[].presetCode`, `steps[].stepNo`, `steps[].styleCode`, `steps[].type` |  |  |  |  |
| CF-028 | `cfg_wifi_0204.json` | `wifi` | `wifiMode`, `wifiModeDesc` |  |  |  |  |
| CF-029 | `cfg_wifi_0204.json` | `wifi.ap` | `pass`, `ssid` |  |  |  |  |
| CF-030 | `cfg_wifi_0204.json` | `wifi.sta[]` | `pass`, `ssid` |  |  |  |  |
| CF-031 | `cfg_windDict_0204.json` | `windDict` | `jsonFile`, `version` |  |  |  |  |
| CF-032 | `cfg_windDict_0204.json` | `windDict.presets[]` | `code`, `factors`, `factors.baseMaxWind`, `factors.baseMinWind`, `factors.fanLimit`, `factors.gustFrequency`, `factors.gustProbBase`, `factors.gustStrengthMax`, `factors.minFan`, `factors.thermalBubbleRadius`, `factors.thermalBubbleStrength`, `factors.thermalFreqBase`, `factors.turbulenceIntensitySigma`, `factors.turbulenceLengthScale`, `factors.windIntensity`, `factors.windVariability`, `idx`, `name` |  |  |  |  |
| CF-033 | `cfg_windDict_0204.json` | `windDict.styles[]` | `code`, `factors`, `factors.gustFactor`, `factors.intensityFactor`, `factors.thermalFactor`, `factors.variabilityFactor`, `idx`, `name` |  |  |  |  |

## NVS 키

| 키 | 상수 | 근거 |
|---|---|---|
| `run_mode` | `G_N10_KEY_RUN_MODE` | `src/v0204/fw/storage/N10_NvsManager_0204.h:76` |
| `run_src` | `G_N10_KEY_RUN_SOURCE` | `src/v0204/fw/storage/N10_NvsManager_0204.h:77` |
| `sched_no` | `G_N10_KEY_LAST_SCHEDULE` | `src/v0204/fw/storage/N10_NvsManager_0204.h:78` |
| `uprofile_no` | `G_N10_KEY_LAST_PROFILE` | `src/v0204/fw/storage/N10_NvsManager_0204.h:79` |
| `ovr_en` | `G_N10_KEY_OVERRIDE_ENABLED` | `src/v0204/fw/storage/N10_NvsManager_0204.h:80` |
| `ovr_mode` | `G_N10_KEY_OVERRIDE_MODE` | `src/v0204/fw/storage/N10_NvsManager_0204.h:81` |
| `ovr_fixed` | `G_N10_KEY_OVERRIDE_FIXED` | `src/v0204/fw/storage/N10_NvsManager_0204.h:82` |
| `ovr_preset` | `G_N10_KEY_OVERRIDE_PRESET` | `src/v0204/fw/storage/N10_NvsManager_0204.h:83` |
| `ovr_style` | `G_N10_KEY_OVERRIDE_STYLE` | `src/v0204/fw/storage/N10_NvsManager_0204.h:84` |
| `man_active` | `G_N10_KEY_MANUAL_ACTIVE` | `src/v0204/fw/storage/N10_NvsManager_0204.h:86` |
| `man_prof` | `G_N10_KEY_MANUAL_PROFILE` | `src/v0204/fw/storage/N10_NvsManager_0204.h:87` |
| `man_ovr_sch` | `G_N10_KEY_MANUAL_OVR_SCH` | `src/v0204/fw/storage/N10_NvsManager_0204.h:88` |
| `auto_comfort` | `G_N10_KEY_AUTO_COMFORT` | `src/v0204/fw/storage/N10_NvsManager_0204.h:89` |
| `ai_rst_dt` | `G_N10_KEY_AI_RESET_DATE` | `src/v0204/fw/storage/N10_NvsManager_0204.h:92` |
| `ai_a_s` | `G_N10_KEY_AI_AUDIO_SEC` | `src/v0204/fw/storage/N10_NvsManager_0204.h:93` |
| `ai_t_c` | `G_N10_KEY_AI_TURN_COUNT` | `src/v0204/fw/storage/N10_NvsManager_0204.h:94` |
| `ai_cos` | `G_N10_KEY_AI_COST` | `src/v0204/fw/storage/N10_NvsManager_0204.h:95` |

## 제어 엔진 열거자

| 열거형 | 값 |
|---|---|
| `EN_CT10_session_type_t` | EN_CT10_SESSION_NONE=0, EN_CT10_SESSION_PLAYLIST=1, EN_CT10_SESSION_PRESET=2, EN_CT10_SESSION_FIXED=3, EN_CT10_SESSION_AUTO_FULL=4, EN_CT10_SESSION_AUTO_SELECT=5 |
| `EN_CT10_trigger_t` | EN_CT10_TRIGGER_NONE=0, EN_CT10_TRIGGER_MANUAL=1, EN_CT10_TRIGGER_SCHEDULE=2, EN_CT10_TRIGGER_AUTO_COMFORT=3, EN_CT10_TRIGGER_MANUAL_AUTO_FULL=4, EN_CT10_TRIGGER_MANUAL_AUTO_SELECT=5 |
| `EN_SESSION_runtime_t` | EN_SESSION_ACTIVE=0, EN_SESSION_PAUSED=1, EN_SESSION_COMPLETED=2 |
| `EN_CT10_run_source_t` | EN_CT10_RUN_NONE=0, EN_CT10_RUN_SCHEDULE=1, EN_CT10_RUN_USER_PROFILE=2 |
| `EN_CT10_state_t` | EN_CT10_STATE_IDLE=0, EN_CT10_STATE_OVERRIDE=1, EN_CT10_STATE_PROFILE_RUN=2, EN_CT10_STATE_SCHEDULE_RUN=3, EN_CT10_STATE_AUTOOFF_STOPPED=5, EN_CT10_STATE_TIME_INVALID=6, EN_CT10_STATE_ENV_PAUSED=7 |
| `EN_CT10_pause_t` | EN_CT10_PAUSE_NONE=0, EN_CT10_PAUSE_MOTION=1, EN_CT10_PAUSE_TEMP_LOW=2, EN_CT10_PAUSE_DI_LOW=3 |
| `EN_CT10_reason_t` | EN_CT10_REASON_NONE=0, EN_CT10_REASON_OVERRIDE_ACTIVE=1, EN_CT10_REASON_PROFILE_MODE=2, EN_CT10_REASON_USER_PROFILE_ACTIVE=3, EN_CT10_REASON_SCHEDULE_ACTIVE=4, EN_CT10_REASON_NO_ACTIVE_SCHEDULE=5, EN_CT10_REASON_NO_SCHEDULES=6, EN_CT10_REASON_TIME_NOT_VALID=7, EN_CT10_REASON_MOTION_NO_PRESENCE=8, EN_CT10_REASON_AUTOOFF_TIMER=9, EN_CT10_REASON_AUTOOFF_TIME=10, EN_CT10_REASON_USER_STOP=11, EN_CT10_REASON_TEMP_LOW_STOP=12, EN_CT10_REASON_DI_LOW_STOP=13 |
| `EN_CT10_rc_unit_t` | EN_CT10_RC_UNIT_NONE=0, EN_CT10_RC_UNIT_PRESET=1, EN_CT10_RC_UNIT_PROFILE=2, EN_CT10_RC_UNIT_SCHEDULE=3 |
| `EN_CT10_rc_action_t` | EN_CT10_RC_ACTION_NONE=0, EN_CT10_RC_ACTION_ADJUSTED=1, EN_CT10_RC_ACTION_HINT=2 |

## AI 도구

`start_playlist`, `start_preset`, `start_fixed`, `pause_session`, `resume_session`, `stop_session`, `set_timer`, `get_status`, `list_profiles`, `add_profile`, `release_manual_to_schedule`, `add_schedule`, `list_schedules`, `control_auto_comfort`
