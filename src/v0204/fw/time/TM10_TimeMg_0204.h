/*
 * ------------------------------------------------------
 * 소스명   : TM10_TimeMg_0204.h
 * 모듈 약어 : TM10
 * 모듈명   : Smart Nature Wind Time Manager (Interface)
 * ------------------------------------------------------
 * 기능 요약:
 *  - CL_TM10_TimeManager 선언 (구현은 TM10_TimeMg_0204.cpp, inline static 멤버만 헤더 정의)
 *  - system.timeCfg(TZ/NTP/주기) 런타임 반영, SNTP 콜백 기반 동기화(긴 블로킹 폴링 없음)
 *  - NTP 실패 시 fallback 서버 자동 전환, 시간 유효성 검증(localtime_r NULL 방어 + sanity)
 *  - Wi-Fi 연결/끊김 이벤트 기반 동기화 재요청·상태 리셋
 * 관련 문서:
 *  - STATE §5 · FLOW §6 · API §2.6
 * 동시성: TM10::s_mutex (재귀, Lazy-init)
 * ------------------------------------------------------
 */

#pragma once

#include <Arduino.h>
#include <freertos/FreeRTOS.h>
#include <freertos/semphr.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

#include "A20_Const_0204.h"
#include "D10_Logger_0204.h"
#include "A40_Com_Utils_0204.h"

// ------------------------------------------------------
// 운영급 튜닝 상수
// ------------------------------------------------------
#ifndef G_TM10_SYNC_TIMEOUT_MS
# define G_TM10_SYNC_TIMEOUT_MS (15000UL)
#endif

#ifndef G_TM10_RETRY_BACKOFF_MS
# define G_TM10_RETRY_BACKOFF_MS (2000UL)
#endif

#ifndef G_TM10_MIN_SYNC_INTERVAL_MS
# define G_TM10_MIN_SYNC_INTERVAL_MS (5UL * 60UL * 1000UL)
#endif

#ifndef G_TM10_MAX_SYNC_INTERVAL_MS
# define G_TM10_MAX_SYNC_INTERVAL_MS (24UL * 60UL * 60UL * 1000UL)
#endif

// ------------------------------------------------------
// TM10 Time Manager (선언 전용)
// ------------------------------------------------------
class CL_TM10_TimeManager {
  public:
    // 상태 (외부 조회용, inline static = C++17 자동 정의)
    inline static bool     s_timeValid       = false;
    inline static bool     s_wifiUp          = false;
    inline static uint32_t s_lastSyncMs      = 0;
    inline static uint32_t s_lastRequestMs   = 0;
    inline static uint8_t  s_activeServerIdx = 0;

  public:
    // --------------------------------------------------
    // 공개 API (구현은 .cpp)
    // --------------------------------------------------
    static void begin();
    static void onWiFiConnected(const ST_A20_SystemConfig_t& p_sys);
    static void onWiFiDisconnected();
    static void requestTimeSync();
    static void applyTimeConfig(const ST_A20_SystemConfig_t& p_sys);
    static void tick(const ST_A20_SystemConfig_t* p_sysOrNull);
    static void toJson(JsonDocument& p_doc);

    // 외부 조회 API
    static bool isTimeValid();
    static bool isTimeSyncedRecently(uint32_t p_windowMs = 0);
    static bool getLocalTime(struct tm& p_outTm);
    static void requestTimeSync(bool p_force);

  private:
#ifndef G_TM10_SYNC_RECENT_WINDOW_MS
# define G_TM10_SYNC_RECENT_WINDOW_MS (10UL * 60UL * 1000UL)
#endif

    // 내부 상태 (inline static)
    inline static bool              s_timeSyncedRecently = false;
    inline static SemaphoreHandle_t s_mutex              = nullptr;

    // 설정 캐시 (inline static)
    inline static char     s_tz[64]         = {0};
    inline static char     s_primary[64]    = {0};
    inline static uint32_t s_syncIntervalMs = (6UL * 60UL * 60UL * 1000UL);

    // fallback 서버 풀 (inline static, A20_Const SSOT 참조)
    inline static const char* const (&s_fallbackServers)[3] = A20_Const::G_TIME_NTP_FALLBACK_SERVERS;
    inline static char s_serverList[4][64]                  = {{0}};

    // 내부 상태 (inline static)
    inline static bool     s_running         = false;
    inline static bool     s_waitingCallback = false;
    inline static uint32_t s_waitStartMs     = 0;
    inline static uint32_t s_nextActionMs    = 0;

    // --------------------------------------------------
    // 내부 유틸 (구현은 .cpp)
    // --------------------------------------------------
    static void _setDefaults();
    static void _copySysTime(const ST_A20_SystemConfig_t& p_sys);
    static void _startSntpWithServer(uint8_t p_idx);
    static void _stopSntp();
    static bool _isTimeSane();
    static void _onSntpTimeSync(struct timeval* p_tv);
    static void _requestSync();
    static void _switchToNextServer();
    static void _updateSyncedRecently(uint32_t p_nowMs);
};
