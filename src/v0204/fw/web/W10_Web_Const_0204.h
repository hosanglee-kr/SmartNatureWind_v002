/*
 * ------------------------------------------------------
 * 소스명   : W10_Web_Const_0204.h
 * 모듈 약어 : W10
 * 모듈명   : Smart Nature Wind Web API Manager (경로 상수)
 * ------------------------------------------------------
 * 기능 요약:
 *  - W10_Const: REST(/api/v001/…)·WebSocket(/ws/…) 엔드포인트 경로 constexpr 정의
 *  - LittleFS 정적 경로(/html_v0204·/index.html·/json) 정의
 *  - W10_USE_API_KEY: API 키 검사 컴파일 타임 스위치(0 = 개방 모드)
 * 관련 문서:
 *  - API §1.5 · API §9.1
 * ------------------------------------------------------
 */

#pragma once

#define W10_USE_API_KEY 0

namespace W10_Const {

// --------------------------------------------------
// 0. REST API / WebSocket 기본 Prefix
// --------------------------------------------------
#define HTTP_API_BASE "/api/v001"
#define WS_API_BASE   "/ws"

// --------------------------------------------------
// 1. 시스템 정보 및 상태 조회 (System & Status)
// --------------------------------------------------
constexpr const char* HTTP_API_VERSION = HTTP_API_BASE "/version";
constexpr const char* HTTP_API_STATE   = HTTP_API_BASE "/state";
constexpr const char* HTTP_API_SYSTEM  = HTTP_API_BASE "/system";

// constexpr const char* HTTP_API_WIFI             = HTTP_API_BASE "/wifi";
constexpr const char* HTTP_API_WIFI_SCAN   = HTTP_API_BASE "/wifi/scan";
constexpr const char* HTTP_API_WIFI_STATE  = HTTP_API_BASE "/wifi/state"; // ← 신규
constexpr const char* HTTP_API_WIFI_CONFIG = HTTP_API_BASE "/wifi/config";

constexpr const char* HTTP_API_DIAG      = HTTP_API_BASE "/diag";
constexpr const char* HTTP_API_AUTH_TEST = HTTP_API_BASE "/auth/test";

constexpr const char* HTTP_API_TIME_SET = HTTP_API_BASE "/system/time/set";
constexpr const char* HTTP_API_FW_CHECK = HTTP_API_BASE "/system/firmware/check";

// --------------------------------------------------
// 2. 설정 및 실시간 제어 (Control & Simulation)
// --------------------------------------------------
constexpr const char* HTTP_API_MOTION                  = HTTP_API_BASE "/motion";
constexpr const char* HTTP_API_SIMULATION              = HTTP_API_BASE "/simulation";
constexpr const char* HTTP_API_SIM_STATE               = HTTP_API_BASE "/sim/state";
constexpr const char* HTTP_API_CHART_HISTORY           = HTTP_API_BASE "/sim/chart";               // [U-002]
constexpr const char* HTTP_API_MONITOR                 = HTTP_API_BASE "/monitor";                 // [MON-B] Phase 1
constexpr const char* HTTP_API_MONITOR_EVENTS          = HTTP_API_BASE "/monitor/events";          // [MON-E]
constexpr const char* HTTP_API_MONITOR_EXPORT          = HTTP_API_BASE "/monitor/export";          // [MON-F]
constexpr const char* HTTP_API_MONITOR_TIMELINE        = HTTP_API_BASE "/monitor/timeline";        // [v0204 Stage 7]
constexpr const char* HTTP_API_MONITOR_SESSION_SUMMARY = HTTP_API_BASE "/monitor/session-summary"; // [v0204 Stage 7]
constexpr const char* HTTP_API_CONTROL_SUMMARY         = HTTP_API_BASE "/control/summary";

// --------------------------------------------------
// 3. 설정 관리 (Configuration Life Cycle)
// --------------------------------------------------
constexpr const char* HTTP_API_CONFIG       = HTTP_API_BASE "/config";
constexpr const char* HTTP_API_CONFIG_SAVE  = HTTP_API_BASE "/config/save";
constexpr const char* HTTP_API_CONFIG_DIRTY = HTTP_API_BASE "/config/dirty";
constexpr const char* HTTP_API_CONFIG_INIT  = HTTP_API_BASE "/config/init";
constexpr const char* HTTP_API_RELOAD       = HTTP_API_BASE "/reload";

// --------------------------------------------------
// 4. 리소스 CRUD (Profile, Schedule, User)
// --------------------------------------------------
constexpr const char* HTTP_API_WIND_PROFILE        = HTTP_API_BASE "/windProfile";
constexpr const char* HTTP_API_WIND_DICT           = HTTP_API_BASE "/windDict";
constexpr const char* HTTP_API_SCHEDULES           = HTTP_API_BASE "/schedules";
constexpr const char* HTTP_API_USER_PROFILES       = HTTP_API_BASE "/user_profiles";
constexpr const char* HTTP_API_USER_PROFILES_PATCH = HTTP_API_BASE "/user_profiles/patch";

// --------------------------------------------------
// 4-1. Session 제어 (Stage 3 신규)
// --------------------------------------------------
constexpr const char* HTTP_API_SESSION_START        = HTTP_API_BASE "/session/start";
constexpr const char* HTTP_API_SESSION_PAUSE        = HTTP_API_BASE "/session/pause";
constexpr const char* HTTP_API_SESSION_RESUME       = HTTP_API_BASE "/session/resume";
constexpr const char* HTTP_API_SESSION_STOP         = HTTP_API_BASE "/session/stop";
constexpr const char* HTTP_API_SESSION_RULE         = HTTP_API_BASE "/session/rule";
constexpr const char* HTTP_API_SESSION_CURRENT      = HTTP_API_BASE "/session/current";
constexpr const char* HTTP_API_SESSION_SCH_OVERRIDE = HTTP_API_BASE "/session/schedule-override"; // [v0204 Stage 5]
constexpr const char* HTTP_API_COMFORT              = HTTP_API_BASE "/comfort";                   // [v0204 Stage 6]
constexpr const char* HTTP_API_COMFORT_AUTO         = HTTP_API_BASE "/comfort/auto";              // [v0204 Stage 10]

// --------------------------------------------------
// 5. 하드웨어 직접 제어 (Direct HW Control)
// --------------------------------------------------
constexpr const char* HTTP_API_CTL_REBOOT     = HTTP_API_BASE "/control/reboot";
constexpr const char* HTTP_API_CTL_FACTORY    = HTTP_API_BASE "/control/factoryReset";
constexpr const char* HTTP_API_CTL_PROF_SEL   = HTTP_API_BASE "/control/profile/select";
constexpr const char* HTTP_API_CTL_PROF_STOP  = HTTP_API_BASE "/control/profile/stop";
constexpr const char* HTTP_API_CTL_OVR_FIXED  = HTTP_API_BASE "/control/override/fixed";
constexpr const char* HTTP_API_CTL_OVR_PRESET = HTTP_API_BASE "/control/override/preset";
constexpr const char* HTTP_API_CTL_OVR_CLEAR  = HTTP_API_BASE "/control/override/clear";
// [v0204] AUTOOFF_STOPPED 이벤트 ACK (프론트 "확인" 버튼 전용)
constexpr const char* HTTP_API_CTL_ACK        = HTTP_API_BASE "/control/ack";
// [v0204] 작동 모드 전환 (Schedule ↔ Profile)
constexpr const char* HTTP_API_CTL_MODE       = HTTP_API_BASE "/control/mode";
constexpr const char* HTTP_API_CTL_TIMER      = HTTP_API_BASE "/control/timer"; // [Stage 10.1 Option A]

// 6-1. AI 프록시 및 제어
constexpr const char* HTTP_API_GEMINI_PROXY   = HTTP_API_BASE "/ai/gemini";
constexpr const char* HTTP_API_GEMINI_EXECUTE = HTTP_API_BASE "/ai/execute-action";
constexpr const char* HTTP_API_AI_LIVE_TOKEN  = HTTP_API_BASE "/ai/live-token";
constexpr const char* HTTP_API_AI_LIVE_FUNC   = HTTP_API_BASE "/ai/live-function";
constexpr const char* HTTP_API_AI_LIVE_CFG    = HTTP_API_BASE "/ai/live-config";
constexpr const char* HTTP_API_AI_COST_STATUS = HTTP_API_BASE "/ai/cost-status";
constexpr const char* HTTP_API_AI_USAGE       = HTTP_API_BASE "/ai/usage";
constexpr const char* HTTP_API_AI_COST_RESET  = HTTP_API_BASE "/ai/cost-reset";

// --------------------------------------------------
// 6. 데이터 피드 및 메트릭스 (Feed & Metrics)
// --------------------------------------------------
constexpr const char* HTTP_API_FEED_PIR = HTTP_API_BASE "/motion/pir/feed";
constexpr const char* HTTP_API_METRICS  = HTTP_API_BASE "/metrics";
constexpr const char* HTTP_API_LOGS     = HTTP_API_BASE "/logs";

// --------------------------------------------------
// 7. 파일 및 업데이트 (Upload & OTA)
// --------------------------------------------------
constexpr const char* HTTP_API_FILE_UPLOAD = HTTP_API_BASE "/fileUpload";
constexpr const char* HTTP_API_FW_UPDATE   = HTTP_API_BASE "/fwUpdate";

// --------------------------------------------------
// 8. 웹 인터페이스 및 메뉴 (UI)
// --------------------------------------------------
constexpr const char* HTTP_API_MENU = HTTP_API_BASE "/menu";

// --------------------------------------------------
// 9. WebSocket 엔드포인트
// --------------------------------------------------
constexpr const char* WS_API_LOG     = WS_API_BASE "/log";
constexpr const char* WS_API_STATE   = WS_API_BASE "/state";
constexpr const char* WS_API_CHART   = WS_API_BASE "/chart";
constexpr const char* WS_API_METRICS = WS_API_BASE "/metrics";
constexpr const char* WS_API_SUMMARY = WS_API_BASE "/summary";

// --------------------------------------------------
// 10. 파일 시스템 경로 (LittleFS Path)
// --------------------------------------------------
constexpr const char* PATH_STATIC_HTML       = "/html_v0204";
constexpr const char* PATH_STATIC_INDEX_HTML = "/index.html";
constexpr const char* PATH_STATIC_JSON       = "/json";

} // namespace W10_Const
