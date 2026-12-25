/*
 * ------------------------------------------------------
 * 소스명   : CT10_Ctl_Ctl_Ovr_0204.cpp
 * 모듈 약어 : CT10
 * 모듈명   : Smart Nature Wind 제어 Manager (Override)
 * ------------------------------------------------------
 * 기능 요약:
 *  - startOverrideFixed / startOverridePreset : 고정·프리셋 오버라이드 시작
 *  - applyManualResolved : 해석된 바람 파라미터 수동 적용
 *  - stopOverride : 오버라이드 해제
 * 관련 문서:
 *  - API §4.10 · STATE §2
 * 동시성: CT10::s_stateMutex 경유
 * ------------------------------------------------------
 */

#include "CT10_Ctl_0204.h"

#include "A40_Com_Utils_0204.h"
#include "N10_NvsManager_0204.h"

// --------------------------------------------------
// override: fixed (PWM 고정 %)
// --------------------------------------------------
void CL_CT10_ControlManager::startOverrideFixed(float p_percent, uint32_t p_seconds, bool p_forever, bool p_isUserManual) {
    CL_A40_MutexGuard_Semaphore v_guard(s_stateMutex, G_A40_MUTEX_TIMEOUT_100, __func__);
    if (!v_guard.isAcquired()) return;

    if (p_isUserManual) {
        markUserManualChange(__func__); // [0204_019 DS-04/DS-10] 규칙 자동 개입 일시 중지 · AUTO 수동 전환
        _autoOffLatched     = false;
        triggerRt.pauseMask = 0;
        runCtx.pauseReason  = EN_CT10_PAUSE_NONE;
        runCtx.pauseSinceMs = 0;
    }

    memset(&overrideState, 0, sizeof(overrideState));
    overrideState.active       = true;
    overrideState.useFixed     = true;
    overrideState.fixedPercent = constrain(p_percent, 0.0f, 100.0f);

    if (p_forever) {
        overrideState.endMs = 0;
    } else {
        uint32_t v_sec      = (p_seconds > 0) ? p_seconds : S_OVERRIDE_DEFAULT_SEC;
        overrideState.endMs = millis() + (v_sec * 1000UL);
    }

    markDirty("state");
    markDirty("metrics");

    CL_D10_Logger::log(EN_L10_LOG_INFO,
                       "[CT10] Override FIXED %.1f%% (%s)",
                       overrideState.fixedPercent,
                       p_forever ? "forever" : "timed");

    CL_N10_NvsManager::setOverrideFixed(true, overrideState.fixedPercent);
}

// --------------------------------------------------
// override: preset (resolved WindDict)
// --------------------------------------------------
void CL_CT10_ControlManager::startOverridePreset(const char*                     p_presetCode,
                                                 const char*                     p_styleCode,
                                                 const ST_A20_SegmentOverride_t* p_override,
                                                 uint32_t                        p_seconds,
                                                 bool                            p_forever,
                                                 bool                            p_isUserManual) {
    // [B-2] T-async 컨텍스트: 원자 스냅샷 경유 필수
    ST_A20_ConfigRoot_t v_snap;
    CL_C10_ConfigManager::getRootSnapshot(v_snap);
    if (!v_snap.windDict) return;

    ST_A20_ResolvedWind_t v_resolved;
    memset(&v_resolved, 0, sizeof(v_resolved));

    bool v_ok = S20_resolveWindParams(*v_snap.windDict, p_presetCode, p_styleCode, p_override, v_resolved);

    if (!v_ok || !v_resolved.valid) {
        CL_D10_Logger::log(EN_L10_LOG_WARN,
                           "[CT10] startOverridePreset resolve failed (%s,%s)",
                           p_presetCode ? p_presetCode : "",
                           p_styleCode ? p_styleCode : "");
        return;
    }

    applyManualResolved(v_resolved, p_seconds, p_forever, p_isUserManual);
}

// --------------------------------------------------
// override: resolved manual
// --------------------------------------------------
void CL_CT10_ControlManager::applyManualResolved(const ST_A20_ResolvedWind_t& p_wind,
                                                 uint32_t                     p_seconds,
                                                 bool                         p_forever,
                                                 bool                         p_isUserManual) {
    CL_A40_MutexGuard_Semaphore v_guard(s_stateMutex, G_A40_MUTEX_TIMEOUT_100, __func__);
    if (!v_guard.isAcquired()) return;

    if (!p_wind.valid) {
        CL_D10_Logger::log(EN_L10_LOG_WARN, "[CT10] applyManual: invalid ResolvedWind");
        return;
    }

    if (p_wind.fixedMode) {
        startOverrideFixed(p_wind.fixedSpeed, p_seconds, p_forever, p_isUserManual);
        return;
    }

    if (p_isUserManual) {
        markUserManualChange(__func__); // [0204_019 DS-04/DS-10] 규칙 자동 개입 일시 중지 · AUTO 수동 전환
        _autoOffLatched     = false;
        triggerRt.pauseMask = 0;
        runCtx.pauseReason  = EN_CT10_PAUSE_NONE;
        runCtx.pauseSinceMs = 0;
    }

    memset(&overrideState, 0, sizeof(overrideState));
    overrideState.active          = true;
    overrideState.useFixed        = false;
    overrideState.resolvedApplied = false;
    overrideState.fixedPercent    = 0.0f;
    overrideState.resolved        = p_wind;

    if (p_forever) {
        overrideState.endMs = 0;
    } else {
        uint32_t v_sec      = (p_seconds > 0) ? p_seconds : S_OVERRIDE_DEFAULT_SEC;
        overrideState.endMs = millis() + (v_sec * 1000UL);
    }

    markDirty("state");
    markDirty("metrics");
    markDirty("chart");

    CL_D10_Logger::log(EN_L10_LOG_INFO,
                       "[CT10] applyManual: preset=%s style=%s (%s)",
                       p_wind.presetCode,
                       p_wind.styleCode,
                       p_forever ? "forever" : "timed");

    CL_N10_NvsManager::setOverridePreset(true, p_wind.presetCode, p_wind.styleCode);
}

// --------------------------------------------------
// override: stop
// --------------------------------------------------
void CL_CT10_ControlManager::stopOverride() {
    CL_A40_MutexGuard_Semaphore v_guard(s_stateMutex, G_A40_MUTEX_TIMEOUT_100, __func__);
    if (!v_guard.isAcquired()) return;

    if (!overrideState.active) return;

    memset(&overrideState, 0, sizeof(overrideState));

    CL_N10_NvsManager::clearOverride();

    markDirty("state");
    markDirty("metrics");

    CL_D10_Logger::log(EN_L10_LOG_INFO, "[CT10] Override cleared");
}
