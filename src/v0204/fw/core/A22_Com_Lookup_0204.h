/*
 * ------------------------------------------------------
 * 소스명   : A22_Com_Lookup_0204.h
 * 모듈 약어 : A22
 * 모듈명   : Smart Nature Wind 공용 코드↔enum 룩업 헬퍼
 * ------------------------------------------------------
 * 기능 요약:
 *  - Step 유형·세그먼트 모드 문자열 변환 (A20_stepTypeFromString/ToString, A20_modeFromString/ToString)
 *  - 정적 프리셋 인덱스·이름 조회 (A20_getStaticPresetIndexByCode, A20_getPresetNameByCode)
 *  - WindDict 프리셋/스타일 인덱스 검색 (A20_findPresetIndexByCode, A20_findStyleIndexByCode)
 *  - 정적 배열 포인터 검색 (A20_findPresetByCode, A20_findStyleByCode, A20_findSegModeByCode)
 * 관련 문서:
 *  - SPEC §3.1 · SPEC §4.8 · SPEC §4.9
 * ------------------------------------------------------
 */

#pragma once

#include <Arduino.h>
#include <string.h>
#include <strings.h>

#include "D10_Logger_0204.h"

// [o] self-sufficient: A20_Const_070.h 경유 없이도 단독 include 가능
//  - ST_A20_WindDict_t / ST_A20_WindPreset_t / ST_A20_WindStyles_t
//  - EN_A20_segment_mode_t / G_A20_SegmentMode_Arr / G_A20_WindPreset_Arr / G_A20_WindStyle_Arr
#include "A20_Const_Sch_0204.h"

// NOTE:
// - 본 헤더는 A20_Const_070.h에서 include하여 사용합니다.
// - A20_Const_070.h에 정의된 타입/상수/전역(예: A20_Const::*, ST_A20_*, EN_A20_*)에 의존합니다.


// ======================================================
// 1-1) [v0204 신규] Step Type <-> String 매핑 유틸
// ======================================================

inline EN_A20_step_type_t A20_stepTypeFromString(const char* p_str) {
    if (!p_str || !p_str[0]) return EN_A20_STEP_TYPE_PRESET;

    for (uint8_t v_i = 0; v_i < EN_A20_STEP_TYPE_COUNT; v_i++) {
        if (strcasecmp(p_str, G_A20_StepType_Arr[v_i].code) == 0) {
            return G_A20_StepType_Arr[v_i].idx;
        }
    }
    return EN_A20_STEP_TYPE_PRESET;
}

inline const char* A20_stepTypeToString(EN_A20_step_type_t p_type) {
    if (p_type >= EN_A20_STEP_TYPE_COUNT) return G_A20_StepType_Arr[EN_A20_STEP_TYPE_PRESET].code;
    return G_A20_StepType_Arr[p_type].code;
}

// ======================================================
// 2) Segment Mode <-> String 매핑 유틸
// ======================================================

// [A20_modeFromString] segment mode code(string) -> enum 변환
inline EN_A20_segment_mode_t A20_modeFromString(const char* p_str) {
    if (!p_str || !p_str[0]) return EN_A20_SEG_MODE_PRESET;

    for (uint8_t v_i = 0; v_i < EN_A20_SEG_MODE_COUNT; v_i++) {
        if (strcasecmp(p_str, G_A20_SegmentMode_Arr[v_i].code) == 0) {
            return G_A20_SegmentMode_Arr[v_i].idx;
        }
    }
    return EN_A20_SEG_MODE_PRESET;
}

// [A20_modeToString] enum -> segment mode code(string) 변환
inline const char* A20_modeToString(EN_A20_segment_mode_t p_mode) {
    if (p_mode >= EN_A20_SEG_MODE_COUNT) return G_A20_SegmentMode_Arr[EN_A20_SEG_MODE_PRESET].code;
    return G_A20_SegmentMode_Arr[p_mode].code;
}



// ======================================================
// 6) WindDict 검색 유틸 (Static Dict / Runtime Dict)
// ======================================================

// [A20_getStaticPresetIndexByCode] 정적 프리셋(code) -> 정적 인덱스 반환(없으면 -1)
inline int8_t A20_getStaticPresetIndexByCode(const char* p_code) {
    if (!p_code || !p_code[0]) return -1;

    for (uint8_t v_i = 0; v_i < EN_A20_WINDPRESET_COUNT; v_i++) {
        if (strcasecmp(p_code, G_A20_WindPreset_Arr[v_i].code) == 0) return (int8_t)v_i;
    }
    return -1;
}

// [A20_getPresetNameByCode] 프리셋(code) -> 표시용 name 반환(없으면 "Unknown")
inline const char* A20_getPresetNameByCode(const char* p_code) {
    int8_t v_idx = A20_getStaticPresetIndexByCode(p_code);
    if (v_idx >= 0) return G_A20_WindPreset_Arr[(uint8_t)v_idx].name;
    return "Unknown";
}

// [A20_findPresetIndexByCode] 런타임 dict에서 preset(code) 인덱스 검색(없으면 -1)
inline int16_t A20_findPresetIndexByCode(const ST_A20_WindDict_t& p_dict, const char* p_code) {
    if (!p_code || !p_code[0]) return -1;

    for (uint8_t v_i = 0; v_i < p_dict.presetCount; v_i++) {
        if (strcasecmp(p_dict.presets[v_i].code, p_code) == 0) return (int16_t)v_i;
    }
    return -1;
}

// [A20_findStyleIndexByCode] 런타임 dict에서 style(code) 인덱스 검색(없으면 -1)
inline int16_t A20_findStyleIndexByCode(const ST_A20_WindDict_t& p_dict, const char* p_code) {
    if (!p_code || !p_code[0]) return -1;

    for (uint8_t v_i = 0; v_i < p_dict.styleCount; v_i++) {
        if (strcasecmp(p_dict.styles[v_i].code, p_code) == 0) return (int16_t)v_i;
    }
    return -1;
}



// ======================================================
// Lookup Utils (운영급 공용 유틸) - Static Table 기반
// ======================================================

// [A20_findPresetByCode] 정적 프리셋 테이블에서 preset(code) 포인터 반환(없으면 nullptr)
inline const ST_A20_WindPreset_t* A20_findPresetByCode(const char* p_code) {
    if (!p_code || !p_code[0]) return nullptr;

    for (uint8_t v_i = 0; v_i < EN_A20_WINDPRESET_COUNT; v_i++) {
        const char* v_code = G_A20_WindPreset_Arr[v_i].code;
        if (v_code && (strcasecmp(p_code, v_code) == 0)) return &G_A20_WindPreset_Arr[v_i];
    }
    return nullptr;
}

// [A20_findStyleByCode] 정적 스타일 테이블에서 style(code) 포인터 반환(없으면 nullptr)
inline const ST_A20_WindStyles_t* A20_findStyleByCode(const char* p_code) {
    if (!p_code || !p_code[0]) return nullptr;

    for (uint8_t v_i = 0; v_i < EN_A20_WINDSTYLE_COUNT; v_i++) {
        const char* v_code = G_A20_WindStyle_Arr[v_i].code;
        if (v_code && (strcasecmp(p_code, v_code) == 0)) return &G_A20_WindStyle_Arr[v_i];
    }
    return nullptr;
}

// [A20_findSegModeByCode] 정적 세그먼트 모드 테이블에서 segMode(code) 포인터 반환(없으면 nullptr)
inline const ST_A20_SegmentMode_t* A20_findSegModeByCode(const char* p_code) {
    if (!p_code || !p_code[0]) return nullptr;

    for (uint8_t v_i = 0; v_i < EN_A20_SEG_MODE_COUNT; v_i++) {
        const char* v_code = G_A20_SegmentMode_Arr[v_i].code;
        if (v_code && (strcasecmp(p_code, v_code) == 0)) return &G_A20_SegmentMode_Arr[v_i];
    }
    return nullptr;
}
