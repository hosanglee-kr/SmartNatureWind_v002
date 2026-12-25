/*
 * ------------------------------------------------------
 * 소스명   : W10_Web_Routes_Control_0204.cpp
 * 모듈 약어 : W10
 * 모듈명   : Smart Nature Wind Web API - Routes (Control & Simulation)
 * ------------------------------------------------------
 * 기능 요약:
 *  - routeControl        : POST /api/v001/control/profile/select · /profile/stop
 *  -                       POST /api/v001/control/override/fixed · /override/preset · /override/clear
 *  -                       POST /api/v001/control/reboot · /factoryReset · /ack
 *  -                       GET/POST /api/v001/control/mode
 *  -                       GET/POST/DELETE /api/v001/control/timer
 *  - routeControlSummary : GET  /api/v001/control/summary
 *  - routeSimulation     : GET/POST /api/v001/simulation
 *  - routeSimState       : GET  /api/v001/sim/state
 *  - routeMotionFeed     : POST /api/v001/motion/pir/feed
 *  - routeChartHistory   : GET  /api/v001/sim/chart
 *  - feedPIR·patchSimFromJson·exportSimJson 등은 CL_CT10_ControlManager 위임 경유(A-2)
 * 관련 문서:
 *  - API §2.3 · API §4.8 · API §4.10 · API §4.11 · API §6.2 · FLOW §8 · CONTRACT §4.2
 * 동시성: async_tcp에서 실행, 상태 변경은 CL_CT10_ControlManager 메서드 위임 경유
 * ------------------------------------------------------
 */

#include "W10_Web_0204.h"

// ======================================================
// [Stage 13 P0] Control 공통 빈 body(onRequest) + 단편화 JSON 누적(onBody) 헬퍼
// ======================================================
static void _ctlOnReqEmptyCheck(AsyncWebServerRequest* p_request) {
    if (!CL_W10_WebAPI::requireApiKey(p_request)) return;
    if (p_request->contentLength() == 0) {
        p_request->send(400, "application/json", "{\"error\":\"empty body\"}");
    }
}

static bool _ctlAccumJson(AsyncWebServerRequest* p_request,
                          uint8_t*               p_data,
                          size_t                 p_len,
                          size_t                 p_index,
                          size_t                 p_total,
                          JsonDocument&          r_doc) {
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
        p_request->send(400, "application/json", "{\"error\":\"json parse\"}");
        return false;
    }
    CL_W10_WebAPI::freeBody(p_request);
    return true;
}

// --------------------------------------------------
// 1. /api/control (프로필/오버라이드/리부트/팩토리리셋)
// --------------------------------------------------
void CL_W10_WebAPI::routeControl() {
    // profile/select
    s_server->on(
        W10_Const::HTTP_API_CTL_PROF_SEL,
        HTTP_POST,
        _ctlOnReqEmptyCheck,
        nullptr,
        [](AsyncWebServerRequest* p_request, uint8_t* p_data, size_t p_len, size_t p_index, size_t p_total) {
            JsonDocument v_doc;
            if (!_ctlAccumJson(p_request, p_data, p_len, p_index, p_total, v_doc)) return;

            int v_id = v_doc["id"] | -1;

            JsonDocument v_res;
            if (v_id > 0 && s_control && s_control->startUserProfileByNo((uint8_t)v_id)) {
                v_res["result"] = "profile_started";
                v_res["id"]     = v_id;
                sendJson(p_request, v_res, 200);
            } else {
                v_res["error"] = "invalid_profile_id";
                sendJson(p_request, v_res, 400);
            }
        });

    // reboot
    s_server->on(W10_Const::HTTP_API_CTL_REBOOT, HTTP_POST, [](AsyncWebServerRequest* p_request) {
        if (!requireApiKey(p_request)) return;
        p_request->send(200, "application/json", "{\"result\":\"rebooting\"}");
        delay(500);
        ESP.restart();
    });

    // factoryReset + reboot
    s_server->on(W10_Const::HTTP_API_CTL_FACTORY, HTTP_POST, [](AsyncWebServerRequest* p_request) {
        if (!requireApiKey(p_request)) return;
        CL_D10_Logger::log(EN_L10_LOG_WARN, "[W10] Factory Reset requested via %s", W10_Const::HTTP_API_CTL_FACTORY);
        bool v_ok = CL_C10_ConfigManager::factoryResetFromDefault();

        JsonDocument v_doc;
        v_doc["factory"] = v_ok;
        sendJson(p_request, v_doc);

        if (v_ok) {
            delay(500);
            ESP.restart();
        }
    });

    // profile/stop
    s_server->on(W10_Const::HTTP_API_CTL_PROF_STOP, HTTP_POST, [](AsyncWebServerRequest* p_request) {
        if (!requireApiKey(p_request)) return;
        if (!s_control) {
            p_request->send(500, "application/json", "{\"error\":\"control not ready\"}");
            return;
        }
        s_control->stopUserProfile();
        p_request->send(200, "application/json", "{\"result\":\"ok\"}");
    });

    // override/fixed
    s_server->on(W10_Const::HTTP_API_CTL_OVR_FIXED, HTTP_POST, [](AsyncWebServerRequest* p_request) {
        if (!requireApiKey(p_request)) return;

        if (!p_request->hasParam("percent", true)) {
            p_request->send(400, "application/json", "{\"error\":\"missing param: percent\"}");
            return;
        }

        float    v_pct = p_request->getParam("percent", true)->value().toFloat();
        uint32_t v_sec =
            p_request->hasParam("seconds", true) ? (uint32_t)p_request->getParam("seconds", true)->value().toInt() : 0;

        bool v_forever = false;
        if (p_request->hasParam("forever", true)) {
            String f = p_request->getParam("forever", true)->value();
            f.toLowerCase();
            v_forever = (f == "true" || f == "1");
        }

        if (s_control) {
            s_control->startOverrideFixed(v_pct, v_sec, v_forever);
        }
        p_request->send(200, "application/json", "{\"result\":\"ok\"}");
    });

    // override/preset (JSON Body)
    s_server->on(
        W10_Const::HTTP_API_CTL_OVR_PRESET,
        HTTP_POST,
        _ctlOnReqEmptyCheck,
        nullptr,
        [](AsyncWebServerRequest* p_request, uint8_t* p_data, size_t p_len, size_t p_index, size_t p_total) {
            JsonDocument v_doc;
            if (!_ctlAccumJson(p_request, p_data, p_len, p_index, p_total, v_doc)) return;

            const char* v_preset  = v_doc["presetCode"] | "";
            const char* v_style   = v_doc["styleCode"] | "BALANCE";
            uint32_t    v_sec     = v_doc["durationSec"] | 0;
            bool        v_forever = v_doc["forever"] | false;

            ST_A20_SegmentOverride_t v_ovr;
            memset(&v_ovr, 0, sizeof(v_ovr));
            v_ovr.windIntensity   = -1.0f;
            v_ovr.windVariability = -1.0f;
            v_ovr.gustFrequency   = -1.0f;

            if (v_doc["override"].is<JsonObject>()) {
                JsonObject v_o        = v_doc["override"];
                v_ovr.enabled         = v_o["enabled"] | true;
                v_ovr.windIntensity   = v_o["windIntensity"] | -1.0f;
                v_ovr.windVariability = v_o["windVariability"] | -1.0f;
                v_ovr.gustFrequency   = v_o["gustFrequency"] | -1.0f;
            }

            if (s_control) {
                s_control->startOverridePreset(v_preset, v_style, &v_ovr, v_sec, v_forever);
            }
            p_request->send(200, "application/json", "{\"result\":\"ok\"}");
        });

    // override/clear
    s_server->on(W10_Const::HTTP_API_CTL_OVR_CLEAR, HTTP_POST, [](AsyncWebServerRequest* p_request) {
        if (!requireApiKey(p_request)) return;
        if (s_control) {
            s_control->stopOverride();
        }
        p_request->send(200, "application/json", "{\"result\":\"ok\"}");
    });

    // [v0204] AUTOOFF_STOPPED 이벤트 ACK
    //  - 프론트엔드 "확인" 버튼 → s_control->ackEvent() (기존 CT10 API 재사용)
    //  - ackEventState()는 s_stateMutex 보유 후 _autoOffLatched=false 설정
    s_server->on(W10_Const::HTTP_API_CTL_ACK, HTTP_POST, [](AsyncWebServerRequest* p_request) {
        if (!requireApiKey(p_request)) return;
        if (s_control) {
            CL_CT10_ControlManager::ackEvent();
        }
        JsonDocument v_res;
        v_res["result"] = "ok";
        sendJson(p_request, v_res);
    });

    // [v0204] 작동 모드 조회 (GET /api/v001/control/mode)
    s_server->on(W10_Const::HTTP_API_CTL_MODE, HTTP_GET, [](AsyncWebServerRequest* p_request) {
        if (!requireApiKey(p_request)) return;
        bool         v_profMode = s_control ? s_control->useProfileMode : false;
        JsonDocument v_res;
        v_res["profileMode"] = v_profMode;
        v_res["mode"]        = v_profMode ? "PROFILE" : "SCHEDULE";
        sendJson(p_request, v_res);
    });

    // [v0204] 작동 모드 전환 (POST /api/v001/control/mode)
    s_server->on(
        W10_Const::HTTP_API_CTL_MODE,
        HTTP_POST,
        [](AsyncWebServerRequest* p_request) {
            if (!requireApiKey(p_request)) return;
            // body가 0바이트(form-urlencoded 또는 빈 요청)일 때만 onRequest에서 처리
            if (p_request->contentLength() > 0) return;

            bool v_mode   = false;
            bool v_parsed = false;
            if (p_request->hasParam("profileMode", true)) {
                String f = p_request->getParam("profileMode", true)->value();
                f.toLowerCase();
                v_mode   = (f == "true" || f == "1");
                v_parsed = true;
            } else if (p_request->hasParam("mode", true)) {
                String m = p_request->getParam("mode", true)->value();
                m.toLowerCase();
                v_mode   = (m == "profile" || m == "user_profile" || m == "true" || m == "1");
                v_parsed = true;
            }
            if (!v_parsed) {
                p_request->send(400, "application/json", "{\"error\":\"missing param: profileMode or mode\"}");
                return;
            }
            if (s_control) {
                CL_CT10_ControlManager::setMode(v_mode);
                CL_N10_NvsManager::setRunMode(v_mode ? 2 : 1, 2);
            }
            JsonDocument v_res;
            v_res["result"]      = "ok";
            v_res["profileMode"] = v_mode;
            v_res["mode"]        = v_mode ? "PROFILE" : "SCHEDULE";
            sendJson(p_request, v_res);
        },
        nullptr,
        [](AsyncWebServerRequest* p_request, uint8_t* p_data, size_t p_len, size_t p_index, size_t p_total) {
            if (p_index == 0) {
                if (!requireApiKey(p_request)) return;
                if (p_total == 0) {
                    p_request->send(400, "application/json", "{\"error\":\"empty body\"}");
                    return;
                }
                if (p_total > (1024 * 1024)) {
                    p_request->send(413, "application/json", "{\"error\":\"payload too large\"}");
                    return;
                }
                if (!beginBody(p_request, p_total)) {
                    p_request->send(500, "application/json", "{\"error\":\"oom\"}");
                    return;
                }
            }
            if (!appendBody(p_request, p_data, p_len, p_index, p_total)) return;

            size_t   v_bodyLen = 0;
            uint8_t* v_bodyBuf = takeBodyBuf(p_request, v_bodyLen);
            if (!v_bodyBuf) {
                freeBody(p_request);
                p_request->send(500, "application/json", "{\"error\":\"acc\"}");
                return;
            }

            bool v_mode   = false;
            bool v_parsed = false;

            if (v_bodyLen > 0) {
                JsonDocument v_doc;
                if (parseJsonBody(p_request, v_bodyBuf, v_bodyLen, v_doc)) {
                    if (v_doc["profileMode"].is<bool>()) {
                        v_mode   = v_doc["profileMode"].as<bool>();
                        v_parsed = true;
                    } else if (v_doc["mode"].is<const char*>()) {
                        const char* m = v_doc["mode"];
                        v_mode        = (strcasecmp(m, "profile") == 0 || strcasecmp(m, "user_profile") == 0);
                        v_parsed      = true;
                    }
                }
            }
            freeBody(p_request);

            if (!v_parsed && p_request->hasParam("profileMode", true)) {
                String f = p_request->getParam("profileMode", true)->value();
                f.toLowerCase();
                v_mode   = (f == "true" || f == "1");
                v_parsed = true;
            }

            if (!v_parsed && p_request->hasParam("mode", true)) {
                String m = p_request->getParam("mode", true)->value();
                m.toLowerCase();
                v_mode   = (m == "profile" || m == "user_profile" || m == "true" || m == "1");
                v_parsed = true;
            }

            if (!v_parsed) {
                p_request->send(400, "application/json", "{\"error\":\"missing param: profileMode or mode\"}");
                return;
            }

            if (s_control) {
                CL_CT10_ControlManager::setMode(v_mode);
                CL_N10_NvsManager::setRunMode(v_mode ? 2 : 1, 2); // 1=SCHEDULE, 2=USER_PROFILE, source=WEB
            }

            JsonDocument v_res;
            v_res["result"]      = "ok";
            v_res["profileMode"] = v_mode;
            v_res["mode"]        = v_mode ? "PROFILE" : "SCHEDULE";
            sendJson(p_request, v_res);
        });

    // [Stage 10.1 Option A] POST /api/v001/control/timer
    s_server->on(
        W10_Const::HTTP_API_CTL_TIMER,
        HTTP_POST,
        _ctlOnReqEmptyCheck,
        nullptr,
        [](AsyncWebServerRequest* p_request, uint8_t* p_data, size_t p_len, size_t p_index, size_t p_total) {
            JsonDocument v_doc;
            if (!_ctlAccumJson(p_request, p_data, p_len, p_index, p_total, v_doc)) return;
            if (!v_doc["minutes"].is<uint16_t>()) {
                p_request->send(400, "application/json", "{\"error\":\"invalid body\"}");
                return;
            }
            uint16_t v_min = v_doc["minutes"].as<uint16_t>();
            if (v_min < 1 || v_min > 480) {
                p_request->send(400, "application/json", "{\"error\":\"minutes 1-480\"}");
                return;
            }
            if (!CL_CT10_ControlManager::setSessionAutoOff(v_min)) {
                p_request->send(500, "application/json", "{\"error\":\"timer_failed\"}");
                return;
            }
            char v_buf[128];
            snprintf(v_buf, sizeof(v_buf),
                     "{\"success\":true,\"active\":true,\"remainSec\":%lu}",
                     (unsigned long)CL_CT10_ControlManager::getSessionAutoOffRemainSec());
            p_request->send(200, "application/json", v_buf);
        });

    // [Stage 10.1 Option A] DELETE /api/v001/control/timer
    s_server->on(W10_Const::HTTP_API_CTL_TIMER, HTTP_DELETE, [](AsyncWebServerRequest* p_request) {
        if (!requireApiKey(p_request)) return;
        CL_CT10_ControlManager::clearSessionAutoOff();
        p_request->send(200, "application/json", "{\"success\":true,\"active\":false}");
    });

    // [Stage 10.1 Option A] GET /api/v001/control/timer
    s_server->on(W10_Const::HTTP_API_CTL_TIMER, HTTP_GET, [](AsyncWebServerRequest* p_request) {
        if (!requireApiKey(p_request)) return;
        char v_buf[128];
        snprintf(v_buf, sizeof(v_buf),
                 "{\"active\":%s,\"remainSec\":%lu,\"durationMin\":%u}",
                 CL_CT10_ControlManager::isTimerActive() ? "true" : "false",
                 (unsigned long)CL_CT10_ControlManager::getSessionAutoOffRemainSec(),
                 CL_CT10_ControlManager::getTimerDurationMin());
        p_request->send(200, "application/json", v_buf);
    });
}

// --------------------------------------------------
// 2. /api/control/summary
// --------------------------------------------------
void CL_W10_WebAPI::routeControlSummary() {
    s_server->on(W10_Const::HTTP_API_CONTROL_SUMMARY, HTTP_GET, [](AsyncWebServerRequest* p_request) {
        if (!requireApiKey(p_request)) return;

        JsonDocument v_doc;
        if (s_control) {
            s_control->exportSummaryJson(v_doc);
            JsonDocument v_metrics;
            s_control->exportMetricsJson(v_metrics);
            for (auto kv : v_metrics.as<JsonObject>()) {
                v_doc[kv.key()] = kv.value();
            }
        }
        sendJson(p_request, v_doc);
    });
}

// --------------------------------------------------
// 3. /api/simulation (GET/POST)
// --------------------------------------------------
void CL_W10_WebAPI::routeSimulation() {
    s_server->on(W10_Const::HTTP_API_SIMULATION, HTTP_GET, [](AsyncWebServerRequest* p_request) {
        if (!requireApiKey(p_request)) return;
        JsonDocument v_doc;
        if (s_control) {
            s_control->exportSimJson(v_doc); // [A-2] 위임
        }
        sendJson(p_request, v_doc);
    });

    s_server->on(
        W10_Const::HTTP_API_SIMULATION,
        HTTP_POST,
        _ctlOnReqEmptyCheck,
        nullptr,
        [](AsyncWebServerRequest* p_request, uint8_t* p_data, size_t p_len, size_t p_index, size_t p_total) {
            JsonDocument v_doc;
            if (!_ctlAccumJson(p_request, p_data, p_len, p_index, p_total, v_doc)) return;

            bool v_changed = false;
            if (s_control) {
                v_changed = s_control->patchSimFromJson(v_doc); // [A-2] 위임
            }

            JsonDocument v_res;
            v_res["updated"] = v_changed;
            if (v_changed && s_control) {
                s_control->exportSimJson(v_res); // [Q8-A] 최종 확정값 반환
            }
            sendJson(p_request, v_res);
        });
}

// --------------------------------------------------
// 4. /api/sim/state
// --------------------------------------------------
void CL_W10_WebAPI::routeSimState() {
    s_server->on(W10_Const::HTTP_API_SIM_STATE, HTTP_GET, [](AsyncWebServerRequest* p_request) {
        if (!requireApiKey(p_request)) return;

        JsonDocument v_doc;
        if (s_control) {
            s_control->exportSimJson(v_doc); // [A-2] 위임

            JsonDocument v_summary;
            JsonDocument v_metrics;
            s_control->exportSummaryJson(v_summary);
            s_control->exportMetricsJson(v_metrics);

            for (auto kv : v_summary.as<JsonObject>()) v_doc[kv.key()] = kv.value();
            for (auto kv : v_metrics.as<JsonObject>()) v_doc[kv.key()] = kv.value();
        }
        sendJson(p_request, v_doc);
    });
}

// --------------------------------------------------
// 5. /api/motion/pir/feed
// --------------------------------------------------
void CL_W10_WebAPI::routeMotionFeed() {
    s_server->on(
        W10_Const::HTTP_API_FEED_PIR,
        HTTP_POST,
        _ctlOnReqEmptyCheck,
        nullptr,
        [](AsyncWebServerRequest* p_request, uint8_t* p_data, size_t p_len, size_t p_index, size_t p_total) {
            JsonDocument v_doc;
            if (!_ctlAccumJson(p_request, p_data, p_len, p_index, p_total, v_doc)) return;

            if (s_control) {
                bool v_pir = v_doc["pir"] | false;
                s_control->feedPIR(v_pir); // [A-2] 위임
            }

            JsonDocument v_res;
            v_res["fed"]  = true;
            v_res["type"] = "pir";
            sendJson(p_request, v_res);
        });
}

// [U-002] 차트 120초 이력 REST API
void CL_W10_WebAPI::routeChartHistory() {
    s_server->on(W10_Const::HTTP_API_CHART_HISTORY, HTTP_GET, [](AsyncWebServerRequest* p_request) {
        if (!requireApiKey(p_request)) return;
        if (!s_control) {
            p_request->send(500, "application/json", "{\"error\":\"control not ready\"}");
            return;
        }
        JsonDocument v_doc;
        s_control->exportChartJson(v_doc, /*p_diffOnly=*/false);
        sendJson(p_request, v_doc);
    });
}
