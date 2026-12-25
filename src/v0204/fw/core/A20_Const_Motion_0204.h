/*
 * ------------------------------------------------------
 * 소스명   : A20_Const_Motion_0204.h
 * 모듈 약어 : A20
 * 모듈명   : Smart Nature Wind Motion 설정 구조체
 * ------------------------------------------------------
 * 기능 요약:
 *  - cfg_motion JSON 대응 구조체: ST_A20_MotPirCfg_t · ST_A20_MotTiming_t · ST_A20_MotSimCfg_t (영구 저장 시뮬 파라미터) · ST_A20_MotionConfig_t
 * 관련 문서:
 *  - SPEC §4.1 · STATE §6.2
 * ------------------------------------------------------
 */

#pragma once

#include "A20_Const_Const_0204.h"

// ------------------------------------------------------
// MOTION 설정 (cfg_motion_xxx.json) : camelCase 정합
// ------------------------------------------------------

typedef struct {
    bool     enabled;
    uint16_t holdSec;
} ST_A20_MotPirCfg_t;

typedef struct {
    uint16_t simIntervalMs;
    uint16_t gustIntervalMs;
    uint16_t thermalIntervalMs;
} ST_A20_MotTiming_t;

// [NEW] 시뮬레이션 파라미터 (영구 저장 대상)
//  - 이전에는 S10 런타임 메모리만 → 재부팅 시 소실
//  - 이제 config 파일에 저장 + 부팅 시 복원
typedef struct {
    char  presetCode[A20_Const::MAX_CODE_LEN];
    char  styleCode[A20_Const::MAX_CODE_LEN];
    bool  fanPowerEnabled;
    float intensity;
    float variability;
    float gustFreq;
    float fanLimit;
    float minFan;
    float turbSigma;
    float turbLenScale;
    float thermalStrength;
    float thermalRadius;
} ST_A20_MotSimCfg_t;

typedef struct {
    ST_A20_MotPirCfg_t  pir;
    ST_A20_MotTiming_t  timing;
    ST_A20_MotSimCfg_t  sim;     
} ST_A20_MotionConfig_t;

