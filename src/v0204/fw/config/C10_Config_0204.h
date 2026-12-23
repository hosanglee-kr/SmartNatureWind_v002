/*
 * ------------------------------------------------------
 * 소스명   : C10_Config_0204.h
 * 모듈 약어 : C10
 * 모듈명   : Smart Nature Wind Configuration Manager
 * ------------------------------------------------------
 * 기능 요약:
 *  - CL_C10_ConfigManager : 설정 섹션 8종(system·wifi·motion·schedules·userProfiles·windDict·nvsSpec·webPage) 관리 선언
 *  - 섹션별 load/save/patch/toJson, 스케줄·프로필·windDict CRUD, factoryResetFromDefault
 *  - getRootSnapshot() : g_A20_config_root 8포인터를 s_rootSwapMux 임계 구역에서 원자 캡처
 *  - queuePendingFree()/processPendingFree() : CT10::reloadAll 교체 후 옛 루트를 3초 유예 뒤 해제(슬롯 2개, 넘치면 가장 오래된 것 즉시 해제)
 *  - Dirty 플래그(s_dirtyflagSpinlock) 원자 읽기·해제, saveDirtyConfigs()는 dirty 섹션만 저장
 * 관련 문서:
 *  - SPEC §3.2 · SPEC §4.6 · CONTRACT §2 · CONTRACT §3.1
 * 동시성: load/save/free/patch는 s_recursiveMutex(재귀), 루트 교체는 s_rootSwapMux, dirty는 s_dirtyflagSpinlock, 지연 해제 큐는 s_pendingFreeMux
 * 참고:
 *  - ArduinoJson v7 JsonDocument만 사용(createNestedArray/Object·containsKey 금지), memset+strlcpy 초기화
 * ------------------------------------------------------
 */
#pragma once

#include <ArduinoJson.h>
#include <freertos/FreeRTOS.h>
#include <freertos/semphr.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#include "A20_Const_0204.h"  // ST_A20_ConfigRoot_t, ST_A20_* 구조체, 상수 정의
#include "D10_Logger_0204.h" // CL_D10_Logger, EN_L10_LOG_*

// ------------------------------------------------------
// [C10] NoOverlap 검증 정책 플래그
//  - FAIL_ON_OVERLAP : 겹치면 실패 반환(save 중단)
//  - WARN_ONLY       : 겹쳐도 계속 진행(로그만)
//  - SKIP_DISABLED   : disabled schedule은 검사 제외(기본 on 권장)
// ------------------------------------------------------
typedef enum : uint8_t {
    EN_C10_OVL_FAIL_ON_OVERLAP = 0,
    EN_C10_OVL_WARN_ONLY       = 1,
    EN_C10_OVL_SKIP_DISABLED   = 2,
} EN_C10_NoOverlapPolicy_t;

// ------------------------------------------------------
// [C10] 검증 결과 (운영 점검/로그용)
// ------------------------------------------------------
typedef struct {
    bool     ok;           // FAIL 정책이면 overlap 발견 시 false
    uint16_t overlapCount; // 발견된 overlap 개수(대략)
    uint16_t checkedCount; // 검사한 schedule count
} ST_C10_NoOverlapResult_t;

// 전역 Config Root (Core cpp에서 정의)
extern ST_A20_ConfigRoot_t g_A20_config_root;

// ------------------------------------------------------
// C10 Config Manager Class
// ------------------------------------------------------
class CL_C10_ConfigManager {
  public:
    static bool begin();

    // =====================================================
    // 1. 전체 관리 (Load/Free/Save)
    // =====================================================
    static const ST_A20_cfg_jsonFile_t& getCfgJsonFileMap() { return s_cfgJsonFileMap; }

    static bool loadAll(ST_A20_ConfigRoot_t& p_root);
    static void freeAll(ST_A20_ConfigRoot_t& p_root);
    
    // [E-1] 지연 free (W10 reader UAF 방지)
    //  - reloadAll의 즉시 free 대신 큐에 등록
    //  - processPendingFree()가 grace(3초) 경과 후 실제 free
    //  - 대상: W10 GET이 v_snap 캡처 후 toJson 실행 중 reloadAll로 인한 dangling
    //  - 부팅 복원 없으므로 재부팅 시 잔존 큐 소실 (leak 무해)
    // --------------------------------------------------
    static void queuePendingFree(const ST_A20_ConfigRoot_t& p_old);
    static void processPendingFree();
    

    static bool factoryResetFromDefault();

    // =====================================================
    // 2. 목적물별 Load/Save
    // =====================================================
    static bool loadSystemConfig(ST_A20_SystemConfig_t& p_cfg);
    static bool loadWifiConfig(ST_A20_WifiConfig_t& p_cfg);
    static bool loadMotionConfig(ST_A20_MotionConfig_t& p_cfg);

    static bool loadSchedules(ST_A20_SchedulesRoot_t& p_cfg);
    static bool loadUserProfiles(ST_A20_UserProfilesRoot_t& p_cfg);
    static bool loadWindDict(ST_A20_WindDict_t& p_cfg);

    static bool loadNvsSpecConfig(ST_A20_NvsSpecConfig_t& p_cfg);
    static bool loadWebPageConfig(ST_A20_WebPageConfig_t& p_cfg);

    static bool saveSystemConfig(const ST_A20_SystemConfig_t& p_cfg);
    static bool saveWifiConfig(const ST_A20_WifiConfig_t& p_cfg);
    static bool saveMotionConfig(const ST_A20_MotionConfig_t& p_cfg);

    static bool saveSchedules(const ST_A20_SchedulesRoot_t& p_cfg, bool p_failOnOverlap = true);
    static bool saveUserProfiles(const ST_A20_UserProfilesRoot_t& p_cfg);
    static bool saveWindDict(const ST_A20_WindDict_t& p_cfg);

    static bool saveNvsSpecConfig(const ST_A20_NvsSpecConfig_t& p_cfg);
    static bool saveWebPageConfig(const ST_A20_WebPageConfig_t& p_cfg);

    static bool saveDirtyConfigs();
    static void getDirtyStatus(JsonDocument& p_doc);
    static bool saveAll(const ST_A20_ConfigRoot_t& p_root);

    // =====================================================
    // 3. JSON Export
    // =====================================================
    static void toJson_All(const ST_A20_ConfigRoot_t& p,
                           JsonDocument&              p_doc,
                           bool                       p_includeSystem       = true,
                           bool                       p_includeWifi         = true,
                           bool                       p_includeMotion       = true,
                           bool                       p_includeNvsSpec      = true,
                           bool                       p_includeSchedules    = true,
                           bool                       p_includeUserProfiles = true,
                           bool                       p_includeWindDict     = true,
                           bool                       p_includeWebPage      = true);

    static void toJson_System(const ST_A20_SystemConfig_t& p_cfg, JsonDocument& p_doc);
    static void toJson_Wifi(const ST_A20_WifiConfig_t& p_cfg, JsonDocument& p_doc);
    static void toJson_Motion(const ST_A20_MotionConfig_t& p_cfg, JsonDocument& p_doc);

    static void toJson_Schedules(const ST_A20_SchedulesRoot_t& p_cfg, JsonDocument& p_doc);
    static void toJson_UserProfiles(const ST_A20_UserProfilesRoot_t& p_cfg, JsonDocument& p_doc);
    static void toJson_WindDict(const ST_A20_WindDict_t& p_cfg, JsonDocument& p_doc);

    static void toJson_NvsSpec(const ST_A20_NvsSpecConfig_t& p_cfg, JsonDocument& p_doc);
    static void toJson_WebPage(const ST_A20_WebPageConfig_t& p_cfg, JsonDocument& p_doc);

    // =====================================================
    // 4. JSON Patch (System/Wifi/Motion/Schedules/UserProfiles/WindDict/NvsSpec/WebPage)
    // =====================================================
    static bool patchSystemFromJson(ST_A20_SystemConfig_t& p_config, const JsonDocument& p_patch);
    static bool patchWifiFromJson(ST_A20_WifiConfig_t& p_config, const JsonDocument& p_patch);
    static bool patchMotionFromJson(ST_A20_MotionConfig_t& p_config, const JsonDocument& p_patch);

    static bool patchSchedulesFromJson(ST_A20_SchedulesRoot_t& p_cfg, const JsonDocument& p_patch);
    static bool patchUserProfilesFromJson(ST_A20_UserProfilesRoot_t& p_cfg, const JsonDocument& p_patch);
    static bool patchWindDictFromJson(ST_A20_WindDict_t& p_cfg, const JsonDocument& p_patch);

    static bool patchNvsSpecFromJson(ST_A20_NvsSpecConfig_t& p_cfg, const JsonDocument& p_patch);
    static bool patchWebPageFromJson(ST_A20_WebPageConfig_t& p_cfg, const JsonDocument& p_patch);

    // =====================================================
    // 5. CRUD - Schedules, UserProfiles, windDict
    //    (전역 g_A20_config_root를 대상으로 동작)
    // =====================================================
    static int  addScheduleFromJson(const JsonDocument& p_doc);
    static bool updateScheduleFromJson(uint16_t p_id, const JsonDocument& p_patch);
    static bool deleteSchedule(uint16_t p_id);

    static int  addUserProfilesFromJson(const JsonDocument& p_doc);
    static bool updateUserProfilesFromJson(uint16_t p_id, const JsonDocument& p_patch);
    static bool deleteUserProfiles(uint16_t p_id);

    static int  addWindProfileFromJson(const JsonDocument& p_doc);
    static bool updateWindProfileFromJson(uint16_t p_id, const JsonDocument& p_patch);
    static bool deleteWindProfile(uint16_t p_id);
    
    // [A-mid] g_A20_config_root 원자 스냅샷
    //  - 8개 포인터를 portMUX critical section으로 원자 캡처
    //  - reloadAll의 swap과 상호 배타
    //  - W10 read 경로에서 사용 (dangling은 별도)
    static void getRootSnapshot(ST_A20_ConfigRoot_t& p_out);
    static portMUX_TYPE s_rootSwapMux;

  private:
    // Dirty Flag
    static bool _dirty_system;
    static bool _dirty_wifi;
    static bool _dirty_motion;
    static bool _dirty_schedules;
    static bool _dirty_userProfiles;
    static bool _dirty_windDict;
    static bool _dirty_nvsSpec;
    static bool _dirty_webPage;

    // Dirty 보호용 mux (클래스 소유)
    static portMUX_TYPE s_dirtyflagSpinlock; // 	s_dirtyMux --> s_dirtyflagSpinlock

    // Mutex
    static SemaphoreHandle_t s_recursiveMutex; // s_configMutex_v2 --> s_recursiveMutex

    // cfg_jsonFile.json 매핑
    static ST_A20_cfg_jsonFile_t s_cfgJsonFileMap;
    
    // [E-1] pending free 큐 (2슬롯, 연속 reload 대비)
    static constexpr uint8_t  PENDING_FREE_SLOTS    = 2;
    static constexpr uint32_t PENDING_FREE_GRACE_MS = 3000;   // 3초 유예
    static ST_A20_ConfigRoot_t s_pendingFree[PENDING_FREE_SLOTS];
    static uint32_t            s_pendingFreeMs[PENDING_FREE_SLOTS];
    static uint8_t             s_pendingFreeCount;
    
    // [F-1] pending 큐 보호용 portMUX (recursive mutex 실패 시 leak 방지)
    //  - freeAll은 critical section 밖에서 실행 (오래 걸림)
    //  - 8-byte 포인터 배열 + 카운터 + timestamp만 critical 보호
    static portMUX_TYPE s_pendingFreeMux;

    // cfg_jsonFile.json 로더
    static bool _loadCfgJsonFile();
};

// [0204_019 BL-046 ②] TriggerRule JSON 파서 공개 선언 (CT10 외부 extern 제거)
void C10_fromJson_TriggerRule(const JsonObjectConst& p_js,
                              ST_A20_TriggerRule_t& p_out,
                              const char* p_caller);
