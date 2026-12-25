/*
 * ------------------------------------------------------
 * 소스명   : W10_Web_Routes_Session_0204.cpp
 * 모듈 약어 : W10
 * 모듈명   : Smart Nature Wind Web API - Routes (Session)
 * ------------------------------------------------------
 * 기능 요약:
 *  - routeSession : POST  /api/v001/session/start
 *  -                POST  /api/v001/session/pause · /resume · /stop
 *  -                PATCH /api/v001/session/rule
 *  -                GET   /api/v001/session/current
 *  -                POST  /api/v001/session/schedule-override (false → releaseToSchedule, true → 표시 플래그만)
 *  - CL_CT10_ControlManager 세션 생명주기 인터페이스 연동(세션 유형·트리거 문자열 파싱)
 * 관련 문서:
 *  - API §4.2 · API §4.3 · API §4.9 · FLOW §4.1 · CONTRACT §5.1
 * 동시성: async_tcp에서 실행, 세션 변경은 CL_CT10_ControlManager 위임(ADR-1 락 순서)
 * ------------------------------------------------------
 */

#include "W10_Web_0204.h"

// ======================================================
// [Stage 13 P0] Session 공통 빈 body(onRequest) + 단편화 JSON 누적(onBody) 헬퍼
// ======================================================
static void _sessOnReqEmptyCheck(AsyncWebServerRequest* p_request) {
    if (!CL_W10_WebAPI::requireApiKey(p_request)) return;
    if (p_request->contentLength() == 0) {
        p_request->send(400, "application/json", "{\"error\":\"empty body\"}");
    }
}

static bool _sessAccumJson(
    AsyncWebServerRequest* p_request, uint8_t* p_data, size_t p_len, size_t p_index, size_t p_total, JsonDocument& r_doc) {
    if (p_index == 0) {
        if (!CL_W10_WebAPI::requireApiKey(p_request)) return false;
        if (p_total == 0) {
            p_request->send(400, "application/json", "{\"error\":\"empty body\"}");
            return false;
        }
        if (p_total > (1024 * 1024)) {
            p_request->send(413, "application/json", "{\"error\":\"payload too large\"}");
            return false;
        }
        if (!CL_W10_WebAPI::beginBody(p_request, p_total)) {
            p_request->send(500, "application/json", "{\"error\":\"oom\"}");
            return false;
        }
    }
    if (!CL_W10_WebAPI::appendBody(p_request, p_data, p_len, p_index, p_total)) return false;

    size_t   v_bodyLen = 0;
    uint8_t* v_bodyBuf = CL_W10_WebAPI::takeBodyBuf(p_request, v_bodyLen);
    if (!v_bodyBuf) {
        CL_W10_WebAPI::freeBody(p_request);
        p_request->send(500, "application/json", "{\"error\":\"acc\"}");
        return false;
    }

    if (!CL_W10_WebAPI::parseJsonBody(p_request, v_bodyBuf, v_bodyLen, r_doc)) {
        CL_W10_WebAPI::freeBody(p_request);
        p_request->send(400, "application/json", "{\"error\":\"json parse error\"}");
        return false;
    }
    CL_W10_WebAPI::freeBody(p_request);
    return true;
}

// ═══════════════════════════════════════════════════════════
// [Phase 2] Session Type / Trigger 파서
// ═══════════════════════════════════════════════════════════
static EN_CT10_session_type_t W10_parseSessionType(const char* p_str) {
    if (!p_str) return EN_CT10_SESSION_NONE;
    if (strcasecmp(p_str, "PLAYLIST") == 0) return EN_CT10_SESSION_PLAYLIST;
    if (strcasecmp(p_str, "PRESET") == 0) return EN_CT10_SESSION_PRESET;
    if (strcasecmp(p_str, "FIXED") == 0) return EN_CT10_SESSION_FIXED;
    if (strcasecmp(p_str, "AUTO_FULL") == 0) return EN_CT10_SESSION_AUTO_FULL;
    if (strcasecmp(p_str, "AUTO_SELECT") == 0) return EN_CT10_SESSION_AUTO_SELECT;
    return EN_CT10_SESSION_NONE;
}

static EN_CT10_trigger_t W10_parseTrigger(const char* p_str) {
    if (!p_str) return EN_CT10_TRIGGER_MANUAL;
    if (strcasecmp(p_str, "MANUAL") == 0) return EN_CT10_TRIGGER_MANUAL;
    if (strcasecmp(p_str, "SCHEDULE") == 0) return EN_CT10_TRIGGER_SCHEDULE;
    if (strcasecmp(p_str, "AUTO_COMFORT") == 0) return EN_CT10_TRIGGER_AUTO_COMFORT;
    if (strcasecmp(p_str, "MANUAL_AUTO_FULL") == 0) return EN_CT10_TRIGGER_MANUAL_AUTO_FULL;
    if (strcasecmp(p_str, "MANUAL_AUTO_SELECT") == 0) return EN_CT10_TRIGGER_MANUAL_AUTO_SELECT;
    return EN_CT10_TRIGGER_MANUAL;
}

void CL_W10_WebAPI::routeSession() {
    if (!s_server) return;

    // ======================================================
    // 1. POST /api/v001/session/start
    // Body: { "type": "PLAYLIST"|"PRESET"|"FIXED"|"AUTO_FULL"|"AUTO_SELECT", "trigger": "MANUAL", "payload": {...} }
    // ======================================================
    s_server->on(W10_Const::HTTP_API_SESSION_START,
                 HTTP_POST,
                 _sessOnReqEmptyCheck,
                 nullptr,
                 [](AsyncWebServerRequest* p_request, uint8_t* p_data, size_t p_len, size_t p_index, size_t p_total) {
                     JsonDocument v_doc;
                     if (!_sessAccumJson(p_request, p_data, p_len, p_index, p_total, v_doc)) return;

                     const char*            v_typeStr = v_doc["type"] | "PRESET";
                     EN_CT10_session_type_t v_type    = W10_parseSessionType(v_typeStr);

                     if (v_type == EN_CT10_SESSION_NONE) {
                         JsonDocument v_err;
                         v_err["error"] = "invalid_session_type";
                         sendJson(p_request, v_err, 400);
                         return;
                     }

                     EN_CT10_trigger_t v_trigger;
                     switch (v_type) {
                         case EN_CT10_SESSION_AUTO_FULL:
                             v_trigger = EN_CT10_TRIGGER_MANUAL_AUTO_FULL;
                             break;
                         case EN_CT10_SESSION_AUTO_SELECT:
                             v_trigger = EN_CT10_TRIGGER_MANUAL_AUTO_SELECT;
                             break;
                         default:
                             v_trigger = W10_parseTrigger(v_doc["trigger"] | "MANUAL");
                             break;
                     }

                     JsonObjectConst v_payload = v_doc["payload"].as<JsonObjectConst>();
                     JsonDocument    v_payloadDoc;
                     if (!v_payload.isNull()) {
                         v_payloadDoc.set(v_payload);
                     }

                     bool v_ok = CL_CT10_ControlManager::startSession(v_type, v_trigger, v_payloadDoc);

                     JsonDocument v_res;
                     v_res["ok"] = v_ok;
                     if (v_ok) {
                         v_res["result"] = "session_started";
                         v_res["type"]   = v_typeStr;
                         sendJson(p_request, v_res, 200);
                         CL_D10_Logger::log(EN_L10_LOG_INFO,
                                            "[W10] Session started: type=%s, trigger=%u",
                                            v_typeStr,
                                            (unsigned)v_trigger);
                     } else {
                         v_res["error"] = "start_failed";
                         sendJson(p_request, v_res, 400);
                         CL_D10_Logger::log(EN_L10_LOG_WARN, "[W10] Session start failed for type=%s", v_typeStr);
                     }
                 });

    // ======================================================
    // 2. POST /api/v001/session/pause
    // ======================================================
    s_server->on(W10_Const::HTTP_API_SESSION_PAUSE, HTTP_POST, [](AsyncWebServerRequest* p_request) {
        if (!requireApiKey(p_request)) return;

        bool         v_ok = CL_CT10_ControlManager::pauseSession();
        JsonDocument v_res;
        v_res["ok"] = v_ok;
        if (v_ok) {
            v_res["result"] = "session_paused";
            sendJson(p_request, v_res, 200);
            CL_D10_Logger::log(EN_L10_LOG_INFO, "[W10] Session paused");
        } else {
            v_res["error"] = "not_active_or_already_paused";
            sendJson(p_request, v_res, 400);
        }
    });

    // ======================================================
    // 3. POST /api/v001/session/resume
    // ======================================================
    s_server->on(W10_Const::HTTP_API_SESSION_RESUME, HTTP_POST, [](AsyncWebServerRequest* p_request) {
        if (!requireApiKey(p_request)) return;

        bool         v_ok = CL_CT10_ControlManager::resumeSession();
        JsonDocument v_res;
        v_res["ok"] = v_ok;
        if (v_ok) {
            v_res["result"] = "session_resumed";
            sendJson(p_request, v_res, 200);
            CL_D10_Logger::log(EN_L10_LOG_INFO, "[W10] Session resumed");
        } else {
            v_res["error"] = "not_paused";
            sendJson(p_request, v_res, 400);
        }
    });

    // ======================================================
    // 4. POST /api/v001/session/stop
    // ======================================================
    s_server->on(W10_Const::HTTP_API_SESSION_STOP, HTTP_POST, [](AsyncWebServerRequest* p_request) {
        if (!requireApiKey(p_request)) return;

        bool         v_ok = CL_CT10_ControlManager::stopSession();
        JsonDocument v_res;
        v_res["ok"]     = v_ok;
        v_res["result"] = "session_stopped";
        sendJson(p_request, v_res, 200);
        CL_D10_Logger::log(EN_L10_LOG_INFO, "[W10] Session stopped");
    });

    // ======================================================
    // 4-1. PATCH /api/v001/session/rule [Stage 2 신규]
    // ======================================================
    s_server->on(W10_Const::HTTP_API_SESSION_RULE,
                 HTTP_PATCH,
                 _sessOnReqEmptyCheck,
                 nullptr,
                 [](AsyncWebServerRequest* p_request, uint8_t* p_data, size_t p_len, size_t p_index, size_t p_total) {
                     JsonDocument v_doc;
                     if (!_sessAccumJson(p_request, p_data, p_len, p_index, p_total, v_doc)) return;

                     bool         v_ok = CL_CT10_ControlManager::updateActiveSessionRule(v_doc);
                     JsonDocument v_res;
                     v_res["ok"] = v_ok;
                     if (v_ok) {
                         v_res["result"] = "session_rule_updated";
                         sendJson(p_request, v_res, 200);
                         CL_D10_Logger::log(EN_L10_LOG_INFO, "[W10] Session rule updated");
                     } else {
                         v_res["error"] = "session_not_active_or_invalid_rule";
                         sendJson(p_request, v_res, 400);
                     }
                 });

    // ======================================================
    // 5. GET /api/v001/session/current
    // ======================================================
    s_server->on(W10_Const::HTTP_API_SESSION_CURRENT, HTTP_GET, [](AsyncWebServerRequest* p_request) {
        if (!requireApiKey(p_request)) return;

        auto         s = CL_CT10_ControlManager::getSessionSnapshot();
        JsonDocument v_res;

        v_res["active"]        = (s.state == EN_SESSION_ACTIVE || s.state == EN_SESSION_PAUSED);
        v_res["type"]          = (uint8_t)s.type;
        v_res["trigger"]       = (uint8_t)s.trigger;
        v_res["state"]         = (s.state == EN_SESSION_ACTIVE)   ? "ACTIVE"
                                 : (s.state == EN_SESSION_PAUSED) ? "PAUSED"
                                                                  : "COMPLETED";
        v_res["pausedAccumMs"] = s.pausedAccumMs;

        if (s.type == EN_CT10_SESSION_PLAYLIST) {
            v_res["typeName"]    = "PLAYLIST";
            v_res["profileId"]   = s.payload.playlist.profileId;
            v_res["profileNo"]   = s.payload.playlist.profileNo;
            v_res["currentStep"] = s.payload.playlist.currentStepIdx + 1;
            v_res["totalSteps"]  = s.payload.playlist.totalSteps;
            v_res["loopCount"]   = s.payload.playlist.loopCount;
        } else if (s.type == EN_CT10_SESSION_PRESET) {
            v_res["typeName"]   = "PRESET";
            v_res["presetCode"] = s.payload.preset.presetCode;
            v_res["styleCode"]  = s.payload.preset.styleCode;
        } else if (s.type == EN_CT10_SESSION_FIXED) {
            v_res["typeName"] = "FIXED";
            v_res["percent"]  = s.payload.fixed.percent;
        } else {
            v_res["typeName"] = "NONE";
        }

        sendJson(p_request, v_res, 200);
    });

    // ======================================================
    // 6. POST /api/v001/session/schedule-override [Stage 5 신규]
    // ======================================================
    s_server->on(W10_Const::HTTP_API_SESSION_SCH_OVERRIDE,
                 HTTP_POST,
                 _sessOnReqEmptyCheck,
                 nullptr,
                 [](AsyncWebServerRequest* p_request, uint8_t* p_data, size_t p_len, size_t p_index, size_t p_total) {
                     JsonDocument v_in;
                     if (!_sessAccumJson(p_request, p_data, p_len, p_index, p_total, v_in)) return;

                     bool v_override = v_in["override"] | false;
                     if (v_override) {
                         CL_N10_NvsManager::setManualOvrSchedule(true); // 표시 플래그만
                     } else {
                         CL_CT10_ControlManager::releaseToSchedule(); // 수동 운전 종료 + 예약 쉼 해제
                     }

                     JsonDocument v_out;
                     v_out["ok"]       = true;
                     v_out["override"] = v_override;
                     sendJson(p_request, v_out, 200);
                     CL_D10_Logger::log(EN_L10_LOG_INFO, "[W10] Schedule override set: %d", v_override);
                 });

    CL_D10_Logger::log(EN_L10_LOG_INFO, "[W10] Session routes registered");
}
