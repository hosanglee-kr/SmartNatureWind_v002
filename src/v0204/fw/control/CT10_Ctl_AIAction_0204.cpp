/*
 * ------------------------------------------------------
 * 소스명   : CT10_Ctl_AIAction_0204.cpp
 * 모듈 약어 : CT10
 * 모듈명   : Smart Nature Wind AI Action Dispatcher & Safety Guard
 * ------------------------------------------------------
 * 기능 요약:
 *  - CT10_AI::isForbiddenAIFunction : 위험 명령 15종(reboot·factoryReset·ota 등) 대소문자 무시 최우선 차단
 *  - CT10_AI::executeAIAction : Gemini 도구 14종 실행 디스패치 (제어 11 + 조회 3)
 *  - add_profile : 자연어 설명으로 플레이리스트 프로필 생성 (executeAddProfile)
 *  - release_manual_to_schedule : releaseToSchedule() — 수동 운전(프리셋·고정·플레이리스트) 종료·예약 쉼 해제 후 스케줄 복귀
 *  - CT10_AI::appendAIFunctionDeclarations : Function Declarations 스키마 등록
 *  - 설정은 스냅샷 API로만 읽는다 (g_A20_config_root 직접 역참조 금지)
 * 관련 문서:
 *  - API §7.2 · API §7.3 · CONTRACT §7.15 · FLOW §13
 * 동시성: W10 AI 프록시·Live 라우트에서 호출, 제어 변경은 CL_CT10_ControlManager 공개 메서드(CT10::s_stateMutex) 경유
 * ------------------------------------------------------
 */

#include "CT10_Ctl_0204.h"
#include "C10_Config_0204.h"
#include "N10_NvsManager_0204.h"
#include "D10_Logger_0204.h"
#include "S20_WindSolver_0204.h"

namespace {

// [S1] 자연어 프로필 생성 헬퍼
String executeAddProfile(JsonObjectConst p_args) {
    const char* v_name = p_args["name"] | "";
    if (!v_name[0]) return "error:missing_name";

    JsonArrayConst v_steps = p_args["steps"].as<JsonArrayConst>();
    if (v_steps.isNull() || v_steps.size() == 0 || v_steps.size() > 8) {
        return "error:invalid_steps";
    }

    // ======================================================
    // [P0-2] AI args -> CRUD JSON body ({ "profile": {...} } 스키마 변환)
    // ======================================================
    JsonDocument v_body;
    JsonObject   v_prof = v_body["profile"].to<JsonObject>();

    v_prof["name"]           = v_name;
    v_prof["enabled"]        = true;
    v_prof["repeatSegments"] = p_args["repeat"] | false;
    v_prof["repeatCount"]    = (uint8_t)(p_args["repeatCount"] | 0);
    // profileNo/profileId는 CRUD가 자동 발급 -> 명시 금지

    JsonArray v_stepArr = v_prof["steps"].to<JsonArray>();
    uint8_t   v_stepNo  = 1;
    for (JsonObjectConst s : v_steps) {
        JsonObject step     = v_stepArr.add<JsonObject>();
        step["stepNo"]      = v_stepNo++;
        step["durationMin"] = (uint16_t)(s["durationMin"] | 20);

        const char* v_type = s["type"] | "PRESET";
        step["type"]       = v_type;

        if (strcmp(v_type, "FIXED") == 0) {
            step["fixedSpeed"] = (float)(s["fixedSpeed"] | 50.0f);
        } else if (strcmp(v_type, "REST") == 0) {
            // REST 모드는 추가 속성 없음
        } else {
            step["presetCode"] = s["presetCode"] | "OCEAN";
            step["styleCode"]  = s["styleCode"] | "BALANCE";
        }

        // override 기본 비활성
        step["override"]["enabled"] = false;
    }

    // ======================================================
    // CRUD 헬퍼 위임 (ID 자동 발급, 중복 검증, 스텝 검증)
    // ======================================================
    int v_idx = CL_C10_ConfigManager::addUserProfilesFromJson(v_body);
    if (v_idx < 0) {
        CL_D10_Logger::log(EN_L10_LOG_WARN, "[AI] add_profile rejected by CRUD (code=%d)", v_idx);
        return "error:validation_failed";
    }

    // dirty 플래그 반영 저장
    if (!CL_C10_ConfigManager::saveDirtyConfigs()) {
        CL_D10_Logger::log(EN_L10_LOG_ERROR, "[AI] add_profile save failed");
        return "error:save_failed";
    }

    CL_D10_Logger::log(EN_L10_LOG_INFO, "[AI] Created profile '%s' via CRUD (idx=%d)", v_name, v_idx);
    return "ok";
}

// 상태 JSON 생성 헬퍼
String sessionStatusJson() {
    ST_CT10_SessionContext_t v_s = CL_CT10_ControlManager::getSessionSnapshot();
    JsonDocument             v_doc;
    v_doc["state"] = (v_s.state == EN_SESSION_ACTIVE)   ? "ACTIVE"
                     : (v_s.state == EN_SESSION_PAUSED) ? "PAUSED"
                                                        : "COMPLETED";
    v_doc["type"]  = (v_s.type == EN_CT10_SESSION_FIXED)      ? "FIXED"
                     : (v_s.type == EN_CT10_SESSION_PRESET)   ? "PRESET"
                     : (v_s.type == EN_CT10_SESSION_PLAYLIST) ? "PLAYLIST"
                                                              : "NONE";
    if (v_s.type == EN_CT10_SESSION_FIXED) {
        v_doc["percent"] = (int)v_s.payload.fixed.percent;
    } else if (v_s.type == EN_CT10_SESSION_PRESET) {
        v_doc["preset"] = v_s.payload.preset.presetCode;
        v_doc["style"]  = v_s.payload.preset.styleCode;
    } else if (v_s.type == EN_CT10_SESSION_PLAYLIST) {
        v_doc["profile"] = v_s.payload.playlist.profileName;
        v_doc["step"]    = v_s.payload.playlist.currentStepIdx + 1;
        v_doc["total"]   = v_s.payload.playlist.totalSteps;
    }
    if (v_s.runtimeAutoOffMin > 0) {
        v_doc["timerRemainSec"] = CL_CT10_ControlManager::getSessionAutoOffRemainSec();
    }
    String v_out;
    serializeJson(v_doc, v_out);
    return v_out;
}

// 프로필 목록 JSON 생성 헬퍼
String listProfilesJson() {
    ST_A20_ConfigRoot_t v_snap;
    CL_C10_ConfigManager::getRootSnapshot(v_snap);
    if (!v_snap.userProfiles) return "[]";

    JsonDocument v_doc;
    JsonArray    v_arr = v_doc.to<JsonArray>();
    for (uint8_t i = 0; i < v_snap.userProfiles->count; ++i) {
        JsonObject v_p = v_arr.add<JsonObject>();
        v_p["no"]      = v_snap.userProfiles->items[i].profileNo;
        v_p["name"]    = v_snap.userProfiles->items[i].name;
        v_p["step"]    = v_snap.userProfiles->items[i].segCount;
    }
    String v_out;
    serializeJson(v_doc, v_out);
    return v_out;
}
} // namespace

namespace CT10_AI {

// [S3] 위험 명령 화이트리스트 차단 (최우선)
bool isForbiddenAIFunction(const char* p_fn) {
    if (!p_fn) return true;
    static const char* const S_BLOCKED[] = {"reboot",
                                            "restart",
                                            "reset",
                                            "factoryReset",
                                            "factory_reset",
                                            "format",
                                            "clearAll",
                                            "erase",
                                            "shutdown",
                                            "fwUpdate",
                                            "firmware_update",
                                            "ota",
                                            "fileUpload",
                                            "upload",
                                            "erase_nvs",
                                            nullptr};
    for (int i = 0; S_BLOCKED[i] != nullptr; ++i) {
        if (strcasecmp(p_fn, S_BLOCKED[i]) == 0) return true;
    }
    return false;
}

// 12개 도구 실행 디스패처
String executeAIAction(const char* p_fn, JsonObjectConst p_args) {
    if (!p_fn || !p_fn[0]) return "error:null_fn";

    // 위험 명령 보안 검사
    if (isForbiddenAIFunction(p_fn)) {
        CL_D10_Logger::log(EN_L10_LOG_WARN, "[AI] Blocked forbidden function: %s", p_fn);
        return "error:forbidden";
    }

    // 1. 프로필(플레이리스트) 재생
    if (strcmp(p_fn, "start_playlist") == 0) {
        uint16_t            v_no   = p_args["profileNo"] | 0;
        uint8_t             v_id   = p_args["profileId"] | 0;
        const char*         v_name = p_args["profileName"] | "";
        ST_A20_ConfigRoot_t v_snap;
        CL_C10_ConfigManager::getRootSnapshot(v_snap);
        if (v_snap.userProfiles) {
            for (uint8_t i = 0; i < v_snap.userProfiles->count; ++i) {
                const auto& item = v_snap.userProfiles->items[i];
                if ((v_id > 0 && item.profileId == v_id) || (v_no > 0 && item.profileNo == v_no) ||
                    (v_name[0] && strcasecmp(item.name, v_name) == 0)) {
                    v_id = item.profileId;
                    break;
                }
            }
        }
        if (v_id == 0) return "error:profile_not_found";
        JsonDocument v_doc;
        v_doc["profileId"] = v_id;
        return CL_CT10_ControlManager::startSession(EN_CT10_SESSION_PLAYLIST, EN_CT10_TRIGGER_MANUAL, v_doc)
                   ? "ok"
                   : "error:start_failed";
    }

    // 2. 프리셋 바람 재생
    if (strcmp(p_fn, "start_preset") == 0) {
        const char* v_code  = p_args["presetCode"] | "OCEAN";
        const char* v_style = p_args["styleCode"] | "BALANCE";

        ST_A20_ConfigRoot_t v_snap;
        CL_C10_ConfigManager::getRootSnapshot(v_snap);
        if (!v_snap.windDict) return "error:winddict_unavailable";

        ST_A20_ResolvedWind_t v_resolved;
        memset(&v_resolved, 0, sizeof(v_resolved));
        if (!S20_resolveWindParams(*v_snap.windDict, v_code, v_style, nullptr, v_resolved) || !v_resolved.valid) {
            return "error:invalid_preset";
        }

        JsonDocument v_doc;
        v_doc["presetCode"] = v_code;
        v_doc["styleCode"]  = v_style;
        return CL_CT10_ControlManager::startSession(EN_CT10_SESSION_PRESET, EN_CT10_TRIGGER_MANUAL, v_doc)
                   ? "ok"
                   : "error:start_failed";
    }

    // 3. 고정 PWM 바람 재생
    if (strcmp(p_fn, "start_fixed") == 0) {
        float v_pct = p_args["percent"] | 50.0f;
        if (v_pct < 0.0f) v_pct = 0.0f;
        if (v_pct > 100.0f) v_pct = 100.0f;
        JsonDocument v_doc;
        v_doc["percent"] = v_pct;
        return CL_CT10_ControlManager::startSession(EN_CT10_SESSION_FIXED, EN_CT10_TRIGGER_MANUAL, v_doc)
                   ? "ok"
                   : "error:start_failed";
    }

    // 4. 일시 정지
    if (strcmp(p_fn, "pause_session") == 0) {
        return CL_CT10_ControlManager::pauseSession() ? "ok" : "error:pause_failed";
    }

    // 5. 재개
    if (strcmp(p_fn, "resume_session") == 0) {
        return CL_CT10_ControlManager::resumeSession() ? "ok" : "error:resume_failed";
    }

    // 6. 완전 정지
    if (strcmp(p_fn, "stop_session") == 0) {
        return CL_CT10_ControlManager::stopSession() ? "ok" : "error:stop_failed";
    }

    // 7. 자동 꺼짐 타이머 (런타임 AutoOff)
    if (strcmp(p_fn, "set_timer") == 0) {
        uint32_t v_m = p_args["minutes"] | 0;
        if (v_m < 1 || v_m > 480) return "error:invalid_minutes";
        // 정지 상태라면 50% 바람으로 우선 가동
        if (!CL_CT10_ControlManager::isSessionActive()) {
            CL_CT10_ControlManager::instance().startOverrideFixed(50.0f, 0, true);
        }
        return CL_CT10_ControlManager::setSessionAutoOff(v_m) ? "ok" : "error:timer_failed";
    }

    // 8. 상태 조회
    if (strcmp(p_fn, "get_status") == 0) {
        return sessionStatusJson();
    }

    // 9. 프로필 목록 조회
    if (strcmp(p_fn, "list_profiles") == 0) {
        return listProfilesJson();
    }

    // 10. 프로필 생성 (S1)
    if (strcmp(p_fn, "add_profile") == 0) {
        return executeAddProfile(p_args);
    }

    // 11. 스케줄 복귀 (S7: 수동 해제 ➔ 스케줄 무중단 전환)
    if (strcmp(p_fn, "release_manual_to_schedule") == 0) {
        // 프리셋·고정·플레이리스트 모두 종료 + 예약 쉼 해제 → 지금 예약을 곧바로 실행
        return CL_CT10_ControlManager::releaseToSchedule() ? "ok" : "busy";
    }

    // 12. 스케줄 추가
    if (strcmp(p_fn, "add_schedule") == 0) {
        // [A-2] 스케줄 스냅샷 기반 추가
        ST_A20_ConfigRoot_t v_snap;
        CL_C10_ConfigManager::getRootSnapshot(v_snap);
        if (!v_snap.schedules) return "error:schedules_unavailable";
        ST_A20_SchedulesRoot_t v_sch = *v_snap.schedules;
        if (v_sch.count >= A20_Const::MAX_SCHEDULES) return "error:max_schedules_reached";

        const char* v_name   = p_args["name"] | "새 스케줄";
        uint16_t    v_profId = p_args["profileId"] | 1;
        uint16_t    v_sMin   = p_args["startMinute"] | 540; // 09:00
        uint16_t    v_eMin   = p_args["endMinute"] | 1080;  // 18:00

        // [BE-P1-6] profileId 유효성 검증 (T-131 대응)
        if (!v_snap.userProfiles) return "error:profiles_unavailable";
        bool v_profFound = false;
        for (uint8_t i = 0; i < v_snap.userProfiles->count; ++i) {
            if (v_snap.userProfiles->items[i].profileId == v_profId || v_snap.userProfiles->items[i].profileNo == v_profId) {
                v_profFound = true;
                break;
            }
        }
        if (!v_profFound) {
            CL_D10_Logger::log(EN_L10_LOG_WARN, "[AI] add_schedule: invalid profileId=%u", v_profId);
            return "error:invalid_profile";
        }

        ST_A20_ScheduleItem_t& v_item = v_sch.items[v_sch.count];
        memset(&v_item, 0, sizeof(v_item));

        // [AI-보완] 기존 스케줄의 max(schId)/max(schNo) + 1 → 삭제 후 재추가 시 ID 충돌 원천 차단
        uint8_t  v_maxSchId = 0;
        uint16_t v_maxSchNo = 0;
        for (uint8_t i = 0; i < v_sch.count; ++i) {
            if (v_sch.items[i].schId > v_maxSchId) v_maxSchId = v_sch.items[i].schId;
            if (v_sch.items[i].schNo > v_maxSchNo) v_maxSchNo = v_sch.items[i].schNo;
        }
        uint16_t v_nextId = (uint16_t)v_maxSchId + 1u;
        if (v_nextId == 0u || v_nextId > 255u) v_nextId = 1u;
        uint16_t v_nextNo = v_maxSchNo + 1u;
        if (v_nextNo == 0u) v_nextNo = 1u;
        v_item.schId = (uint8_t)v_nextId;
        v_item.schNo = v_nextNo;

        strlcpy(v_item.name, v_name, sizeof(v_item.name));
        v_item.profileId = v_profId;
        v_item.enabled   = true;

        char v_sTime[12];
        char v_eTime[12];
        snprintf(v_sTime, sizeof(v_sTime), "%02u:%02u", v_sMin / 60, v_sMin % 60);
        snprintf(v_eTime, sizeof(v_eTime), "%02u:%02u", v_eMin / 60, v_eMin % 60);
        strlcpy(v_item.period.startTime, v_sTime, sizeof(v_item.period.startTime));
        strlcpy(v_item.period.endTime, v_eTime, sizeof(v_item.period.endTime));
        v_item.period.enabled = true;
        memset(v_item.period.days, 1, sizeof(v_item.period.days)); // 매일
        v_sch.count++;

        return CL_C10_ConfigManager::saveSchedules(v_sch, true) ? "ok" : "error:save_failed";
    }

    // 13. 스케줄 목록 조회
    if (strcmp(p_fn, "list_schedules") == 0) {
        ST_A20_ConfigRoot_t v_snap;
        CL_C10_ConfigManager::getRootSnapshot(v_snap);
        if (!v_snap.schedules) return "{\"schedules\":[]}";
        JsonDocument v_doc;
        JsonArray    v_arr = v_doc["schedules"].to<JsonArray>();
        for (uint8_t i = 0; i < v_snap.schedules->count; ++i) {
            const auto& it = v_snap.schedules->items[i];
            JsonObject  o  = v_arr.add<JsonObject>();
            o["schId"]     = it.schId;
            o["name"]      = it.name;
            o["profileId"] = it.profileId;
            o["enabled"]   = it.enabled;
            o["start"]     = it.period.startTime;
            o["end"]       = it.period.endTime;
        }
        String v_out;
        serializeJson(v_doc, v_out);
        return v_out;
    }

    // 14. 스마트 쾌적(자동 모드) 제어
    if (strcmp(p_fn, "control_auto_comfort") == 0) {
        bool v_en = p_args["enabled"] | true;
        CL_CT10_ControlManager::setAutoComfort(v_en);
        return "ok";
    }

    return "error:unknown_function";
}

// Gemini 도구 스키마 선언
void appendAIFunctionDeclarations(JsonArray& r_decls) {
    // 1. start_playlist
    {
        JsonObject d                 = r_decls.add<JsonObject>();
        d["name"]                    = "start_playlist";
        d["description"]             = "Play a user wind playlist profile by name or number.";
        JsonObject p                 = d["parameters"].to<JsonObject>();
        p["type"]                    = "OBJECT";
        JsonObject props             = p["properties"].to<JsonObject>();
        props["profileName"]["type"] = "STRING";
        props["profileNo"]["type"]   = "NUMBER";
    }
    // 2. start_preset
    {
        JsonObject d = r_decls.add<JsonObject>();
        d["name"]    = "start_preset";
        d["description"] =
            "Start a nature wind preset. Valid presetCode values: OCEAN, COUNTRY_BREEZE, MEDITERRANEAN, MOUNTAIN, "
            "PLAINS, HARBOR_BREEZE, FOREST_CANOPY, URBAN_SUNSET, TROPICAL_RAIN, DESERT_NIGHT.";
        JsonObject p                = d["parameters"].to<JsonObject>();
        p["type"]                   = "OBJECT";
        JsonObject props            = p["properties"].to<JsonObject>();
        props["presetCode"]["type"] = "STRING";
        props["styleCode"]["type"]  = "STRING";
        JsonArray req               = p["required"].to<JsonArray>();
        req.add("presetCode");
    }
    // 3. start_fixed
    {
        JsonObject d             = r_decls.add<JsonObject>();
        d["name"]                = "start_fixed";
        d["description"]         = "Run normal fan mode with fixed power percentage (1 to 100).";
        JsonObject p             = d["parameters"].to<JsonObject>();
        p["type"]                = "OBJECT";
        JsonObject props         = p["properties"].to<JsonObject>();
        props["percent"]["type"] = "NUMBER";
        JsonArray req            = p["required"].to<JsonArray>();
        req.add("percent");
    }
    // 4. pause_session
    {
        JsonObject d     = r_decls.add<JsonObject>();
        d["name"]        = "pause_session";
        d["description"] = "Temporarily pause the currently running fan session.";
    }
    // 5. resume_session
    {
        JsonObject d     = r_decls.add<JsonObject>();
        d["name"]        = "resume_session";
        d["description"] = "Resume a paused fan session.";
    }
    // 6. stop_session
    {
        JsonObject d     = r_decls.add<JsonObject>();
        d["name"]        = "stop_session";
        d["description"] = "Turn off or completely stop the fan.";
    }
    // 7. set_timer
    {
        JsonObject d             = r_decls.add<JsonObject>();
        d["name"]                = "set_timer";
        d["description"]         = "Set automatic off countdown timer in minutes for the fan.";
        JsonObject p             = d["parameters"].to<JsonObject>();
        p["type"]                = "OBJECT";
        JsonObject props         = p["properties"].to<JsonObject>();
        props["minutes"]["type"] = "NUMBER";
        JsonArray req            = p["required"].to<JsonArray>();
        req.add("minutes");
    }
    // 8. get_status
    {
        JsonObject d     = r_decls.add<JsonObject>();
        d["name"]        = "get_status";
        d["description"] = "Get current fan status including speed, active profile, and timer.";
    }
    // 9. list_profiles
    {
        JsonObject d     = r_decls.add<JsonObject>();
        d["name"]        = "list_profiles";
        d["description"] = "List all available wind profiles.";
    }
    // 10. add_profile
    {
        JsonObject d                  = r_decls.add<JsonObject>();
        d["name"]                     = "add_profile";
        d["description"]              = "Create a new customized wind playlist profile from description.";
        JsonObject p                  = d["parameters"].to<JsonObject>();
        p["type"]                     = "OBJECT";
        JsonObject props              = p["properties"].to<JsonObject>();
        props["name"]["type"]         = "STRING";
        JsonObject steps              = props["steps"].to<JsonObject>();
        steps["type"]                 = "ARRAY";
        JsonObject items              = steps["items"].to<JsonObject>();
        items["type"]                 = "OBJECT";
        JsonObject iprops             = items["properties"].to<JsonObject>();
        iprops["durationMin"]["type"] = "NUMBER";
        iprops["type"]["type"]        = "STRING";
        iprops["presetCode"]["type"]  = "STRING";
        iprops["styleCode"]["type"]   = "STRING";
        iprops["fixedSpeed"]["type"]  = "NUMBER";
        JsonArray req                 = p["required"].to<JsonArray>();
        req.add("name");
        req.add("steps");
    }
    // 11. release_manual_to_schedule
    {
        JsonObject d     = r_decls.add<JsonObject>();
        d["name"]        = "release_manual_to_schedule";
        d["description"] = "Release manual override and return to automatic schedule execution.";
    }
    // 12. add_schedule
    {
        JsonObject d                 = r_decls.add<JsonObject>();
        d["name"]                    = "add_schedule";
        d["description"]             = "Register a new automatic schedule.";
        JsonObject p                 = d["parameters"].to<JsonObject>();
        p["type"]                    = "OBJECT";
        JsonObject props             = p["properties"].to<JsonObject>();
        props["name"]["type"]        = "STRING";
        props["profileId"]["type"]   = "NUMBER";
        props["startMinute"]["type"] = "NUMBER";
        props["endMinute"]["type"]   = "NUMBER";
    }
    // 13. list_schedules
    {
        JsonObject d     = r_decls.add<JsonObject>();
        d["name"]        = "list_schedules";
        d["description"] = "List all registered automatic schedules.";
    }
    // 14. control_auto_comfort
    {
        JsonObject d             = r_decls.add<JsonObject>();
        d["name"]                = "control_auto_comfort";
        d["description"]         = "Enable or disable AI Smart Comfort (auto mode).";
        JsonObject p             = d["parameters"].to<JsonObject>();
        p["type"]                = "OBJECT";
        JsonObject props         = p["properties"].to<JsonObject>();
        props["enabled"]["type"] = "BOOLEAN";
    }
}
} // namespace CT10_AI
