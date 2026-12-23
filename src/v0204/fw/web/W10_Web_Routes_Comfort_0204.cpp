/*
 * ------------------------------------------------------
 * 소스명   : W10_Web_Routes_Comfort_0204.cpp
 * 모듈 약어 : W10
 * 모듈명   : Smart Nature Wind Web API - Routes (Comfort & Recommendation)
 * ------------------------------------------------------
 * 기능 요약:
 *  - routeComfort : GET  /api/v001/comfort      (불쾌지수 DI·4단계 쾌적도·온습도·추천 Profile/Preset/Style)
 *  -                GET  /api/v001/comfort/auto (Comfort 자동 모드 상태·다음 평가 잔여 초)
 *  -                POST /api/v001/comfort/auto (Comfort 자동 모드 On/Off)
 * 관련 문서:
 *  - API §4.7 · FLOW §7.1 · CONTRACT §7.20
 * 동시성: async_tcp에서 실행, CL_CT10_ControlManager 정적 접근자 경유
 * ------------------------------------------------------
 */

#include "W10_Web_0204.h"
#include <math.h>

void CL_W10_WebAPI::routeComfort() {
    if (!s_server) return;

    // ======================================================
    // GET /api/v001/comfort
    // ======================================================
    s_server->on(W10_Const::HTTP_API_COMFORT, HTTP_GET, [](AsyncWebServerRequest* p_request) {
        if (!requireApiKey(p_request)) return;

        float   v_di    = CL_CT10_ControlManager::getDiscomfortIndex();
        uint8_t v_level = CL_CT10_ControlManager::getComfortLevel();
        float   v_tempC = CL_CT10_ControlManager::getCurrentTemperatureMock();
        float   v_hum   = CL_CT10_ControlManager::getCurrentHumidityMock();

        JsonDocument v_doc;
        v_doc["di"]       = roundf(v_di * 10.0f) / 10.0f;
        v_doc["level"]    = v_level;
        v_doc["tempC"]    = roundf(v_tempC * 10.0f) / 10.0f;
        v_doc["humidity"] = roundf(v_hum * 10.0f) / 10.0f;

        const char* v_levelText = "쾌적";
        switch (v_level) {
            case 0:
                v_levelText = "쾌적";
                break;
            case 1:
                v_levelText = "약간 덥네요";
                break;
            case 2:
                v_levelText = "끈적이는 날씨";
                break;
            case 3:
                v_levelText = "숨이 막혀요";
                break;
            default:
                v_levelText = "쾌적";
                break;
        }
        v_doc["levelText"] = v_levelText;

        JsonObject v_rec    = v_doc["recommend"].to<JsonObject>();
        v_rec["profileId"]  = CL_CT10_ControlManager::getRecommendedProfileId();
        v_rec["presetCode"] = CL_CT10_ControlManager::getRecommendedPresetCode();
        v_rec["styleCode"]  = CL_CT10_ControlManager::getRecommendedStyleCode();

        sendJson(p_request, v_doc, 200);
    }).setFilter(W10_exactUri(W10_Const::HTTP_API_COMFORT));

    // ======================================================
    // POST /api/v001/comfort/auto — Comfort 자동 모드 On/Off 설정
    // ======================================================
            s_server->on(
                W10_Const::HTTP_API_COMFORT_AUTO,
                HTTP_POST,
                [](AsyncWebServerRequest* p_request) {
                    if (!requireApiKey(p_request)) return;
                    if (p_request->contentLength() == 0) {
                        p_request->send(400, "application/json", "{\"error\":\"BAD_REQUEST\"}");
                    }
                },
                NULL,
                [](AsyncWebServerRequest* p_request, uint8_t* p_data, size_t p_len, size_t p_index, size_t p_total) {
                    if (p_index == 0) {
                        if (!requireApiKey(p_request)) return;
                        if (p_total == 0) {
                            p_request->send(400, "application/json", "{\"error\":\"BAD_REQUEST\"}");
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

                    JsonDocument v_doc;
                    bool         v_parsed = parseJsonBody(p_request, v_bodyBuf, v_bodyLen, v_doc);
                    freeBody(p_request);
                    if (!v_parsed || !v_doc["enabled"].is<bool>()) {
                        p_request->send(400, "application/json", "{\"error\":\"BAD_REQUEST\"}");
                        return;
                    }

                    bool v_en             = v_doc["enabled"].as<bool>();
                    CL_CT10_ControlManager::setAutoComfort(v_en);

            JsonDocument v_resp;
            v_resp["success"]     = true;
            v_resp["autoComfort"] = v_en;
            v_resp["remainSec"]   = CL_CT10_ControlManager::getAutoComfortRemainSec();

            sendJson(p_request, v_resp, 200);
        });

    // ======================================================
    // GET /api/v001/comfort/auto — Comfort 자동 모드 상태 조회
    // ======================================================
    s_server->on(W10_Const::HTTP_API_COMFORT_AUTO, HTTP_GET, [](AsyncWebServerRequest* p_request) {
        if (!requireApiKey(p_request)) return;

        JsonDocument v_resp;
        v_resp["autoComfort"] = CL_CT10_ControlManager::isAutoComfortEnabled();
        v_resp["remainSec"]   = CL_CT10_ControlManager::getAutoComfortRemainSec();

        sendJson(p_request, v_resp, 200);
    });
}
