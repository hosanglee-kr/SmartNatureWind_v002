/*
 * ------------------------------------------------------
 * 소스명   : C10_Config_Sch_LoadSave_0204.cpp
 * 모듈 약어 : C10
 * 모듈명   : Smart Nature Wind Config Manager - Schedule (LoadSave)
 * ------------------------------------------------------
 * 기능 요약:
 *  - loadSchedules / saveSchedules : 스케줄 파일 로드·검증·저장
 * 관련 문서:
 *  - SPEC §4.6 · SPEC §4.8
 * 동시성: s_recursiveMutex(재귀) 경유
 * ------------------------------------------------------
 */

#include "C10_Config_0204.h"
#include "C10_Config_Sch_Internal_0204.h"
#include "C10_Config_UzProf_Internal_0204.h"   // [Phase 2] C10_toJson_TriggerRule

#include "A40_Com_Utils_0204.h"
#include "A22_Com_Lookup_0204.h" // [FIX] A20_modeToString
#include "A23_Com_ResetCfg_0204.h"

#include <string.h>

// =====================================================
// Load
// =====================================================
bool CL_C10_ConfigManager::loadSchedules(ST_A20_SchedulesRoot_t& p_cfg) {
    CL_A40_MutexGuard_Semaphore v_MutxGuard(s_recursiveMutex, G_A40_MUTEX_TIMEOUT_100, __func__);
    if (!v_MutxGuard.isAcquired()) {
        CL_D10_Logger::log(EN_L10_LOG_ERROR, "[C10] %s: Mutex timeout", __func__);
        return false;
    }

    JsonDocument d;
    const char*  v_cfgJsonPath = nullptr;
    if (s_cfgJsonFileMap.schedules[0] != '\0') v_cfgJsonPath = s_cfgJsonFileMap.schedules;

    if (!v_cfgJsonPath) {
        CL_D10_Logger::log(EN_L10_LOG_ERROR, "[C10] %s: s_cfgJsonFileMap.schedules empty", __func__);
        return false;
    }

    A20_resetSchedulesDefault(p_cfg);

    if (!A40_IO::Load_File2JsonDoc_V21(v_cfgJsonPath, d, true, __func__)) {
        CL_D10_Logger::log(EN_L10_LOG_ERROR, "[C10] %s: Load_File2JsonDoc_V21 failed (%s)", __func__, v_cfgJsonPath);
        return false;
    }

    JsonArrayConst arr = d["schedules"].as<JsonArrayConst>();
    p_cfg.count        = 0;

    if (arr.isNull()) {
        CL_D10_Logger::log(EN_L10_LOG_WARN, "[C10] %s: missing 'schedules' array (keep defaults)", __func__);
        return true;
    }

    for (JsonObjectConst js : arr) {
        if (p_cfg.count >= A20_Const::MAX_SCHEDULES) break;

        ST_A20_ScheduleItem_t& s = p_cfg.items[p_cfg.count];
        memset(&s, 0, sizeof(s));

        if (!C10_fromJson_ScheduleItem(js, s, true, false, false, __func__)) {
            CL_D10_Logger::log(EN_L10_LOG_ERROR,
                               "[C10] %s: schedule decode failed (idx=%u). Load rejected.",
                               __func__,
                               (unsigned)p_cfg.count);
            A20_resetSchedulesDefault(p_cfg);
            return false;
        }
        p_cfg.count++;
    }

    if (!C10_validateSchedulesLoaded(p_cfg, __func__)) {
        CL_D10_Logger::log(EN_L10_LOG_ERROR, "[C10] %s: validation failed. Load rejected.", __func__);
        A20_resetSchedulesDefault(p_cfg);
        return false;
    }
    return true;
}

// =====================================================
// Save
// =====================================================
bool CL_C10_ConfigManager::saveSchedules(const ST_A20_SchedulesRoot_t& p_cfg, bool p_failOnOverlap) {
    CL_A40_MutexGuard_Semaphore v_guard(s_recursiveMutex, G_A40_MUTEX_TIMEOUT_100, __func__);
    if (!v_guard.isAcquired()) {
        CL_D10_Logger::log(EN_L10_LOG_ERROR, "[C10] %s: Mutex timeout", __func__);
        return false;
    }

    if (s_cfgJsonFileMap.schedules[0] == '\0') {
        CL_D10_Logger::log(EN_L10_LOG_ERROR, "[C10] %s: path empty (cfg map not loaded?)", __func__);
        return false;
    }

    if (!C10_validateSchedulesBeforeSave(p_cfg, __func__)) {
        CL_D10_Logger::log(EN_L10_LOG_ERROR, "[C10] %s: validation failed. Save aborted.", __func__);
        return false;
    }

    if (!C10_validateNoOverlapByDay(p_cfg, p_failOnOverlap, __func__)) {
        CL_D10_Logger::log(EN_L10_LOG_ERROR, "[C10] %s: overlap validation failed. Save aborted.", __func__);
        return false;
    }

    static ST_A20_SchedulesRoot_t v_sorted;
    memcpy(&v_sorted, &p_cfg, sizeof(ST_A20_SchedulesRoot_t));
    C10_sortSchedulesBySchNoDesc(v_sorted);

    JsonDocument d;
    JsonObject   v_root = d.to<JsonObject>();
    // ======================================================
    // [P3] version/jsonFile 하드코딩 제거
    // - 10_cfg_jsonFile.json에서 유도된 s_cfgJsonFileMap.schedules를 사용
    // - version: A20_Const::G_JSON_VERSION 상수 참조
    // - jsonFile: s_cfgJsonFileMap.schedules의 basename 추출
    //   (예: "/json/cfg_schedules_0200.json" → "cfg_schedules_0200.json")
    // - 효과: 파일명 변경 시 10_cfg_jsonFile.json만 수정하면 자동 반영
    // ======================================================
    v_root["version"]   = A20_Const::G_JSON_VERSION;

    const char* v_path  = s_cfgJsonFileMap.schedules;
    const char* v_slash = strrchr(v_path, '/');
    v_root["jsonFile"]  = (v_slash ? (v_slash + 1) : v_path);

    JsonArray     v_jsSchedules = v_root["schedules"].to<JsonArray>();
    const uint8_t v_maxSch = (v_sorted.count < A20_Const::MAX_SCHEDULES) ? v_sorted.count : A20_Const::MAX_SCHEDULES;

    for (uint8_t v_i = 0; v_i < v_maxSch; v_i++) {
        const ST_A20_ScheduleItem_t& s  = v_sorted.items[v_i];
        JsonObject                   js = v_jsSchedules.add<JsonObject>();

        js["schId"]          = s.schId;
        js["schNo"]          = s.schNo;
        js["name"]           = s.name;
        js["enabled"]        = s.enabled;
        js["profileId"]      = s.profileId;

        JsonObject jp = js["period"].to<JsonObject>();
        JsonArray  jd = jp["days"].to<JsonArray>();
        for (uint8_t v_d = 0; v_d < 7; v_d++) {
            jd.add((uint8_t)(s.period.days[v_d] ? 1 : 0));
        }
        jp["startTime"] = s.period.startTime;
        jp["endTime"]   = s.period.endTime;

        // [Phase 2] ruleOverride + rule 직렬화
        js["ruleOverride"] = s.ruleOverride;
        C10_toJson_TriggerRule(js["rule"].to<JsonObject>(), s.rule);
    }

    return A40_IO::Save_JsonDoc2File_V21(s_cfgJsonFileMap.schedules, d, true, true, __func__);
}
