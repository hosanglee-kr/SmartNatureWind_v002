/*
 * ------------------------------------------------------
 * 소스명   : A20_Const_0204.h
 * 모듈 약어 : A20
 * 모듈명   : Smart Nature Wind 공용 상수/타입 통합 헤더
 * ------------------------------------------------------
 * 기능 요약:
 *  - 하위 상수 헤더 일괄 include: A20_Const_Const · WS · Wifi · Motion · Sch · Sys
 *  - ST_A20_ConfigRoot_t : 설정 8섹션 포인터 루트 (system/wifi/motion/nvsSpec/windDict/schedules/userProfiles/webPage)
 *  - extern g_A20_config_root (T-async는 C10 getRootSnapshot 경유) · extern g_M10_motionLogic
 * 관련 문서:
 *  - SPEC §4 · SPEC §4.6 · CONTRACT §3.1
 * ------------------------------------------------------
 */

#pragma once

#include <Arduino.h>
#include <ArduinoJson.h>
#include <string.h>
#include <strings.h>

#include "A20_Const_Const_0204.h"
#include "A20_Const_WS_0204.h"
#include "A20_Const_Wifi_0204.h"
#include "A20_Const_Motion_0204.h"
#include "A20_Const_Sch_0204.h"
#include "A20_Const_Sys_0204.h"

/* ======================================================
 * Config Root (전역 보관)
 * ====================================================== */
typedef struct {
    ST_A20_SystemConfig_t*     system       = nullptr;
    ST_A20_WifiConfig_t*       wifi         = nullptr;
    ST_A20_MotionConfig_t*     motion       = nullptr;
    ST_A20_NvsSpecConfig_t*    nvsSpec      = nullptr;
    ST_A20_WindDict_t*         windDict     = nullptr;
    ST_A20_SchedulesRoot_t*    schedules    = nullptr;
    ST_A20_UserProfilesRoot_t* userProfiles = nullptr;
    ST_A20_WebPageConfig_t*    webPage      = nullptr;
} ST_A20_ConfigRoot_t;

// ======================================================
// [B-2] g_A20_config_root 접근 규약 (화이트리스트)
//
// ※ 원칙 (CONTRACT_0204.md §3.1):
//    - async_tcp(T-async) → 반드시 CL_C10_ConfigManager::getRootSnapshot()
//    - loopTask(T-loop)   → 직접 접근 허용 (F-08 저위험 수용)
//    - WF10_Reconnect     → 부팅 경로만 직접 접근 허용 (init/applyConfig)
//
// ※ 화이트리스트 (직접 역참조 허용 위치):
//    [T-loop]
//      - A00_Main_0204.cpp : A00_run (system 설정 tick 인자)
//      - CT10_Ctl_Ctl_0204.cpp / CT10_Ctl_StMG_0204.cpp /
//        CT10_Ctl_IOWS_0204.cpp / CT10_Ctl_Ctl_Seg_0204.cpp
//        · schedule/userProfiles/windDict/motion 접근 (s_stateMutex 보유)
//      - M10_MotionLogic_0204.h (tick/notifyPIRDetected)
//      - W10_Web_Routes_*_0204.cpp (getRootSnapshot 사용 → 위반 시 리뷰 반려)
//
//    [T-sys_evt] WF10_WiFiMgr_0204.cpp (이벤트 콜백 → 스냅샷 사용)
//    [T-wf]      WF10_WiFiMgr_0204.cpp (applyConfig → 스냅샷 사용)
//
// ※ 신규 코드는 반드시 getRootSnapshot 사용. 위 화이트리스트 외 직접 접근 발견 시
//    코드 리뷰에서 리젝트.
// ======================================================
extern ST_A20_ConfigRoot_t g_A20_config_root;

class CL_M10_MotionLogic; // 전방 선언
extern CL_M10_MotionLogic* g_M10_motionLogic;
