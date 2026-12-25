/*
 * ------------------------------------------------------
 * 소스명   : W10_Web_Routes_WindDict_0204.cpp
 * 모듈 약어 : W10
 * 모듈명   : Smart Nature Wind Web API - Routes (WindDict)
 * ------------------------------------------------------
 * 기능 요약:
 *  - routeWindDict : GET /api/v001/windDict
 *  -   - 자연풍 프리셋·스타일 factors 조회(Studio UI)
 *  -   - ConfigManager 메모리 스냅샷 우선 직렬화, 없으면 LittleFS 파일 폴백
 * 관련 문서:
 *  - API §5.4
 * 동시성: async_tcp에서 실행, CL_C10_ConfigManager::getRootSnapshot() 경유
 * ------------------------------------------------------
 */

#include "W10_Web_0204.h"

void CL_W10_WebAPI::routeWindDict() {
    if (!s_server) return;

    // ======================================================
    // GET /api/v001/windDict
    // ======================================================
    s_server->on(W10_Const::HTTP_API_WIND_DICT, HTTP_GET, [](AsyncWebServerRequest* p_request) {
        if (!requireApiKey(p_request)) return;

        // 1) 메모리 캐시 스냅샷 확인
        ST_A20_ConfigRoot_t v_snap;
        CL_C10_ConfigManager::getRootSnapshot(v_snap);

        if (v_snap.windDict) {
            JsonDocument v_doc;
            CL_C10_ConfigManager::toJson_WindDict(*v_snap.windDict, v_doc);
            sendJson(p_request, v_doc, 200);
            return;
        }

        // 2) Fallback: LittleFS 직접 파일 서빙
        if (LittleFS.exists(A20_Const::G_PATH_CFG_WIND_DICT)) {
            File f = LittleFS.open(A20_Const::G_PATH_CFG_WIND_DICT, "r");
            if (f) {
                String content = f.readString();
                f.close();
                p_request->send(200, "application/json", content);
                return;
            }
        }

        p_request->send(404, "application/json", "{\"error\":\"windDict_not_found\"}");
    });

    CL_D10_Logger::log(EN_L10_LOG_INFO, "[W10] WindDict routes registered");
}

