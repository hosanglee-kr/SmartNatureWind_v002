/*
 * ------------------------------------------------------
 * 소스명   : A00_Main_0204.h
 * 모듈 약어 : A00
 * 모듈명   : Smart Nature Wind Main Entrypoint (Interface)
 * ------------------------------------------------------
 * 기능 요약:
 *  - A00_init / A00_run 프로토타입 (선언 전용, 구현은 A00_Main_0204.cpp)
 *  - 전역 인스턴스 extern 선언: g_A00_server · g_P10_pwm · g_A00_ledController
 *  - A00_getControl : CL_CT10_ControlManager 참조 접근자
 * 관련 문서:
 *  - FLOW §1 · FLOW §2
 * ------------------------------------------------------
 */

#pragma once

#include <Arduino.h>
#include <ESPAsyncWebServer.h>

// ─────────────────────────────────────────────
// 타입 노출용 include (extern/prototype에 필요)
// ─────────────────────────────────────────────
#include "A20_Const_0204.h"    // g_M10_motionLogic extern 선언
#include "CT10_Ctl_0204.h"     // CL_CT10_ControlManager (접근자 반환형)
#include "P10_PWM_ctrl_0204.h" // CL_P10_PWM
#include "A30_LED_0204.h"      // CL_A30_LED

// ======================================================
// 전역 인스턴스 (extern 선언)
//  - 실제 정의는 A00_Main_0204.cpp에서 단 한 번만 수행
//  - g_M10_motionLogic은 A20_Const_0204.h에 extern이 이미 존재
// ======================================================
extern AsyncWebServer g_A00_server;
extern CL_P10_PWM     g_P10_pwm;
extern CL_A30_LED*    g_A00_ledController;

// ======================================================
// CT10 접근자
//  - reference 변수는 extern 선언 불가 + static init order fiasco 회피
//  - 사용: A00_getControl().xxx()
// ======================================================
CL_CT10_ControlManager& A00_getControl();

// ======================================================
// 메인 엔트리포인트 (프로토타입)
//  - 구현은 A00_Main_0204.cpp
// ======================================================
void A00_init();
void A00_run();
