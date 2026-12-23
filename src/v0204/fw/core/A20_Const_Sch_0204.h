/*
 * ------------------------------------------------------
 * 소스명   : A20_Const_Sch_0204.h
 * 모듈 약어 : A20
 * 모듈명   : Smart Nature Wind 스케줄/프로필/바람 사전 타입
 * ------------------------------------------------------
 * 기능 요약:
 *  - 제어 실행 모드·바람 위상·프리셋·스타일·Step 유형·세그먼트 모드 enum과 정적 매핑 배열(G_A20_*_Arr)
 *  - WindDict 구조체 (프리셋·스타일 계수)
 *  - TriggerRule (PIR·스마트 쾌적)·PIR·세그먼트 물리 오버라이드 구조체
 *  - Step·SchedulePeriod·ScheduleSegment·ScheduleItem·SchedulesRoot, UserProfileItem·UserProfilesRoot
 *  - ST_A20_ResolvedWind_t : 해석된 바람 파라미터
 * 관련 문서:
 *  - SPEC §4.2 · SPEC §4.3 · SPEC §4.8 · SPEC §4.11
 * ------------------------------------------------------
 */
#pragma once
#include <Arduino.h>

#include "A20_Const_Const_0204.h"

/* ======================================================
 * Control Run Mode
 *  - 0=Continuous / 1=Schedule
 * ====================================================== */
typedef enum : uint8_t {
    EN_A20_CONTROL_RUN_CONTINUE = 0,
    EN_A20_CONTROL_RUN_SCHEDULE = 1,
} EN_A20_control_runMode_t;

/* ======================================================
 * Wind Phase (참고용)
 * ====================================================== */
typedef enum : uint8_t {
    EN_A20_WIND_PHASE_CALM = 0,
    EN_A20_WIND_PHASE_NORMAL,
    EN_A20_WIND_PHASE_STRONG,
    EN_A20_WIND_PHASE_COUNT,
} EN_A20_WindPhase_t;

typedef struct {
    const EN_A20_WindPhase_t idx;
    const char*              code;
    const char*              name;
} ST_A20_WindPhase_t;

inline constexpr ST_A20_WindPhase_t G_A20_WindPhase_Arr[EN_A20_WIND_PHASE_COUNT] = {
    {  EN_A20_WIND_PHASE_CALM,   "CALM",   "Calm"},
    {EN_A20_WIND_PHASE_NORMAL, "NORMAL", "Normal"},
    {EN_A20_WIND_PHASE_STRONG, "STRONG", "Strong"},
};

/* ======================================================
 * Wind Preset (레거시/참고용)
 *  - 신규 sim은 문자열 preset 사용
 * ====================================================== */
typedef enum : uint8_t {
    EN_A20_WINDPRESET_OCEAN          = 0,
    EN_A20_WINDPRESET_COUNTRY_BREEZE = 1,
    EN_A20_WINDPRESET_MEDITERRANEAN  = 2,
    EN_A20_WINDPRESET_MOUNTAIN       = 3,
    EN_A20_WINDPRESET_PLAINS         = 4,
    EN_A20_WINDPRESET_HARBOR_BREEZE  = 5,
    EN_A20_WINDPRESET_FOREST_CANOPY  = 6,
    EN_A20_WINDPRESET_URBAN_SUNSET   = 7,
    EN_A20_WINDPRESET_TROPICAL_RAIN  = 8,
    EN_A20_WINDPRESET_DESERT_NIGHT   = 9,
    EN_A20_WINDPRESET_COUNT
} EN_A20_WindPreset_t;

typedef struct {
    EN_A20_WindPreset_t idx;
    const char*         code;
    const char*         name;
} ST_A20_WindPreset_t;

inline constexpr ST_A20_WindPreset_t G_A20_WindPreset_Arr[EN_A20_WINDPRESET_COUNT] = {
    {         EN_A20_WINDPRESET_OCEAN,          "OCEAN",          "Ocean"},
    {EN_A20_WINDPRESET_COUNTRY_BREEZE, "COUNTRY_BREEZE", "Country Breeze"},
    { EN_A20_WINDPRESET_MEDITERRANEAN,  "MEDITERRANEAN",  "Mediterranean"},
    {      EN_A20_WINDPRESET_MOUNTAIN,       "MOUNTAIN",       "Mountain"},
    {        EN_A20_WINDPRESET_PLAINS,         "PLAINS",         "Plains"},
    { EN_A20_WINDPRESET_HARBOR_BREEZE,  "HARBOR_BREEZE",  "Harbor Breeze"},
    { EN_A20_WINDPRESET_FOREST_CANOPY,  "FOREST_CANOPY",  "Forest Canopy"},
    {  EN_A20_WINDPRESET_URBAN_SUNSET,   "URBAN_SUNSET",   "Urban Sunset"},
    { EN_A20_WINDPRESET_TROPICAL_RAIN,  "TROPICAL_RAIN",  "Tropical Rain"},
    {  EN_A20_WINDPRESET_DESERT_NIGHT,   "DESERT_NIGHT",   "Desert Night"},
};

/* ======================================================
 * Wind Style
 * ====================================================== */
typedef enum : uint8_t {
    EN_A20_WINDSTYLE_BALANCE = 0,
    EN_A20_WINDSTYLE_ACTIVE  = 1,
    EN_A20_WINDSTYLE_FOCUS   = 2,
    EN_A20_WINDSTYLE_RELAX   = 3,
    EN_A20_WINDSTYLE_SLEEP   = 4,
    EN_A20_WINDSTYLE_COUNT
} EN_A20_WindStyle_t;

typedef struct {
    const EN_A20_WindStyle_t idx;
    const char*              code;
    const char*              name;
} ST_A20_WindStyles_t;

inline constexpr ST_A20_WindStyles_t G_A20_WindStyle_Arr[EN_A20_WINDSTYLE_COUNT] = {
    {EN_A20_WINDSTYLE_BALANCE, "BALANCE", "Balance"},
    { EN_A20_WINDSTYLE_ACTIVE,  "ACTIVE",  "Active"},
    {  EN_A20_WINDSTYLE_FOCUS,   "FOCUS",   "Focus"},
    {  EN_A20_WINDSTYLE_RELAX,   "RELAX",   "Relax"},
    {  EN_A20_WINDSTYLE_SLEEP,   "SLEEP",   "Sleep"},
};

/* ======================================================
 * Wind Dict (cfg_windDict_xxx.json) : camelCase 정합
 * ====================================================== */
typedef struct {
    float windIntensity;
    float gustFrequency;
    float windVariability;
    float fanLimit;
    float minFan;
    float turbulenceLengthScale;
    float turbulenceIntensitySigma;
    float thermalBubbleStrength;
    float thermalBubbleRadius;

    float baseMinWind;
    float baseMaxWind;
    float gustProbBase;
    float gustStrengthMax;
    float thermalFreqBase;
} ST_A20_WindPresetFactors_t;

typedef struct {
    char                       code[A20_Const::MAX_CODE_LEN];
    char                       name[A20_Const::MAX_NAME_LEN];
    ST_A20_WindPresetFactors_t factors;
} ST_A20_PresetEntry_t;

typedef struct {
    float intensityFactor;
    float variabilityFactor;
    float gustFactor;
    float thermalFactor;
} ST_A20_StyleFactors_t;

typedef struct {
    char                  code[A20_Const::MAX_CODE_LEN];
    char                  name[A20_Const::MAX_NAME_LEN];
    ST_A20_StyleFactors_t factors;
} ST_A20_StyleEntry_t;

typedef struct {
    uint8_t              presetCount = 0;
    uint8_t              styleCount  = 0;
    ST_A20_PresetEntry_t presets[EN_A20_WINDPRESET_COUNT];
    ST_A20_StyleEntry_t  styles[EN_A20_WINDSTYLE_COUNT];
} ST_A20_WindDict_t;

/* ======================================================
 * Step Type (v0204 신규)
 * ====================================================== */
typedef enum : uint8_t {
    EN_A20_STEP_TYPE_PRESET = 0, // 프리셋+스타일 재생
    EN_A20_STEP_TYPE_FIXED  = 1, // PWM 고정
    EN_A20_STEP_TYPE_REST   = 2, // 팬 정지 (휴지)
    EN_A20_STEP_TYPE_COUNT
} EN_A20_step_type_t;

typedef struct {
    const EN_A20_step_type_t idx;
    const char*              code;
    const char*              name;
} ST_A20_StepType_t;

inline constexpr ST_A20_StepType_t G_A20_StepType_Arr[EN_A20_STEP_TYPE_COUNT] = {
    {EN_A20_STEP_TYPE_PRESET, "PRESET", "Preset"},
    { EN_A20_STEP_TYPE_FIXED,  "FIXED",  "Fixed"},
    {  EN_A20_STEP_TYPE_REST,   "REST",   "Rest"},
};

/* ======================================================
 * Enum/Code: Segment Mode
 * ====================================================== */
typedef enum : uint8_t {
    EN_A20_SEG_MODE_PRESET = 0,
    EN_A20_SEG_MODE_FIXED  = 1,
    EN_A20_SEG_MODE_COUNT
} EN_A20_segment_mode_t;

typedef struct {
    const EN_A20_segment_mode_t idx;
    const char*                 code;
    const char*                 name;
} ST_A20_SegmentMode_t;

inline constexpr ST_A20_SegmentMode_t G_A20_SegmentMode_Arr[EN_A20_SEG_MODE_COUNT] = {
    {EN_A20_SEG_MODE_PRESET, "PRESET", "Preset"},
    { EN_A20_SEG_MODE_FIXED,  "FIXED",  "Fixed"},
};

/* ======================================================
 * [Phase 2] TriggerRule 공통 스키마 (신규, Clean Break)
 *  - profile.rule / schedule.rule / session.rule 공통 사용
 * ====================================================== */
typedef enum : uint8_t {
    EN_A20_RULE_MODE_PAUSE = 0, // 자동 재개 (편의)
    EN_A20_RULE_MODE_STOP  = 1, // 완전 종료 (안전, ACK 필요)
} EN_A20_ruleMode_t;

typedef struct {
bool              enabled    = false;
EN_A20_ruleMode_t mode       = EN_A20_RULE_MODE_PAUSE;
float             threshold  = 0.0f;
float             hysteresis = 0.0f;
}
ST_A20_ThresholdRule_t;

typedef struct {
    bool     enabled = false;
    uint16_t holdSec = 120;
} ST_A20_TriggerPir_t;

typedef struct {
    bool     enabled     = false;
    uint16_t intervalMin = 5;
    uint8_t  level       = 2;
} ST_A20_TriggerSmartComfort_t;

typedef struct {
    struct {
        bool     enabled = false;
        uint32_t minutes = 0;
    } timer;
    struct {
        bool enabled = false;
        char time[6] = {0};
    } offTime;
    ST_A20_ThresholdRule_t       tempLow{false, EN_A20_RULE_MODE_PAUSE, 22.0f, 0.5f};
    ST_A20_ThresholdRule_t       diLow{false, EN_A20_RULE_MODE_PAUSE, 65.0f, 3.0f};
    ST_A20_TriggerPir_t          pirPause;
    ST_A20_TriggerSmartComfort_t smartComfort;
} ST_A20_TriggerRule_t;

/* ======================================================
 * Motion (시스템 설정 공용 PIR)
 * ====================================================== */
typedef struct {
    bool     enabled = false;
    uint16_t holdSec = 0;
} ST_A20_PIR_t;

/* ======================================================
 * Segment Override (세그먼트 개별 물리 파라미터 덮어쓰기)
 *  - enabled == false : 프리셋 기본 물리값 사용
 *  - enabled == true  : 설정된 절대값(0~100%)으로 직접 덮어쓰기
 *  - 음수(-1.0f)     : 해당 항목만 프리셋 값 유지
 * ====================================================== */
typedef struct {
    bool  enabled         = false; // Override 활성화 여부
    float windIntensity   = -1.0f; // 풍속 강도 (0.0f ~ 100.0f)
    float windVariability = -1.0f; // 변동성   (0.0f ~ 100.0f)
    float gustFrequency   = -1.0f; // 돌풍 빈도 (0.0f ~ 100.0f)
} ST_A20_SegmentOverride_t;

/* ======================================================
 * Step (원자 블록, v0204 신규)
 * ====================================================== */
typedef struct {
    uint8_t            stepNo      = 1;
    uint16_t           durationMin = 20;
    EN_A20_step_type_t type        = EN_A20_STEP_TYPE_PRESET;

    // type=PRESET
    char presetCode[A20_Const::MAX_CODE_LEN] = {0};
    char styleCode[A20_Const::MAX_CODE_LEN]  = {0};

    // type=FIXED
    float fixedSpeed = 0.0f;

    // 공통
    ST_A20_SegmentOverride_t override;

    // [BE-P2-2 / ADR-2 Legacy Bridge] 내부 tickSegmentSequence FSM 호환 미러 필드
    // (외부 JSON/API는 stepNo/durationMin/type 100% 단일 사용, FSM 내부 전용)
    uint8_t               segId      = 0;
    uint16_t              segNo      = 0;
    uint16_t              onMinutes  = 0;
    uint16_t              offMinutes = 0;
    EN_A20_segment_mode_t mode       = EN_A20_SEG_MODE_PRESET;
} ST_A20_Step_t;

typedef ST_A20_SegmentOverride_t ST_A20_StepOverride_t;

/* ======================================================
 * Schedule JSON 구조
 * ====================================================== */
typedef struct {
    bool    enabled      = true;
    uint8_t days[7]      = {1, 1, 1, 1, 1, 1, 1};
    char    startTime[6] = {0};
    char    endTime[6]   = {0};
} ST_A20_SchedulePeriod_t;

typedef struct {
    uint8_t  segId      = 0;
    uint16_t segNo      = 0;
    uint16_t onMinutes  = 0;
    uint16_t offMinutes = 0;

    EN_A20_segment_mode_t mode = EN_A20_SEG_MODE_PRESET;

    char                     presetCode[A20_Const::MAX_CODE_LEN] = {0};
    char                     styleCode[A20_Const::MAX_CODE_LEN]  = {0};
    ST_A20_SegmentOverride_t override;

    float fixedSpeed = 0.0f;
} ST_A20_ScheduleSegment_t;

typedef struct {
    uint8_t  schId                         = 0;
    uint16_t schNo                         = 0;
    char     name[A20_Const::MAX_NAME_LEN] = {0};
    bool     enabled                       = true;

    ST_A20_SchedulePeriod_t period;
    // [v0204 단일 규격] Schedule -> Profile 참조 ID (트리거만 유지)
    uint8_t                 profileId    = 0;
    bool                    ruleOverride = false;
    ST_A20_TriggerRule_t    rule;
} ST_A20_ScheduleItem_t;

typedef struct {
    uint8_t               count = 0;
    ST_A20_ScheduleItem_t items[A20_Const::MAX_SCHEDULES];
} ST_A20_SchedulesRoot_t;

/* ======================================================
 * UserProfiles JSON 구조 (Step 모델과 통합)
 * ====================================================== */
typedef ST_A20_Step_t ST_A20_UserProfileSegment_t;

typedef struct {
    uint8_t  profileId                     = 0;
    uint16_t profileNo                     = 0;
    char     name[A20_Const::MAX_NAME_LEN] = {0};
    bool     enabled                       = true;

    bool    repeatSegments = true;
    uint8_t repeatCount    = 0;

    uint8_t                     segCount = 0;
    ST_A20_UserProfileSegment_t segments[A20_Const::MAX_SEGMENTS_PER_PROFILE];

    ST_A20_TriggerRule_t rule;
} ST_A20_UserProfileItem_t;

typedef struct {
    uint8_t                  count = 0;
    ST_A20_UserProfileItem_t items[A20_Const::MAX_USER_PROFILES];
} ST_A20_UserProfilesRoot_t;

/* ======================================================
 * 시뮬레이션에 전달할 해석된 파라미터
 * ====================================================== */
typedef struct {
    char presetCode[A20_Const::MAX_CODE_LEN] = {0};
    char styleCode[A20_Const::MAX_CODE_LEN]  = {0};

    bool  valid      = false;
    bool  fixedMode  = false;
    float fixedSpeed = 0.0f;

    float windIntensity            = 0.0f;
    float gustFrequency            = 0.0f;
    float windVariability          = 0.0f;
    float fanLimit                 = 0.0f;
    float minFan                   = 0.0f;
    float turbulenceLengthScale    = 0.0f;
    float turbulenceIntensitySigma = 0.0f;
    float thermalBubbleStrength    = 0.0f;
    float thermalBubbleRadius      = 0.0f;

    float baseMinWind     = 0.0f;
    float baseMaxWind     = 0.0f;
    float gustProbBase    = 0.0f;
    float gustStrengthMax = 0.0f;
    float thermalFreqBase = 0.0f;
} ST_A20_ResolvedWind_t;

/* ======================================================
 * Compile-time consistency checks
 * ====================================================== */
static_assert((sizeof(G_A20_WindPhase_Arr) / sizeof(G_A20_WindPhase_Arr[0])) == EN_A20_WIND_PHASE_COUNT,
              "G_A20_WindPhase_Arr size mismatch with EN_A20_WIND_PHASE_COUNT");

static_assert((sizeof(G_A20_WindPreset_Arr) / sizeof(G_A20_WindPreset_Arr[0])) == EN_A20_WINDPRESET_COUNT,
              "G_A20_WindPreset_Arr size mismatch with EN_A20_WINDPRESET_COUNT");

static_assert((sizeof(G_A20_WindStyle_Arr) / sizeof(G_A20_WindStyle_Arr[0])) == EN_A20_WINDSTYLE_COUNT,
              "G_A20_WindStyle_Arr size mismatch with EN_A20_WINDSTYLE_COUNT");

static_assert((sizeof(G_A20_SegmentMode_Arr) / sizeof(G_A20_SegmentMode_Arr[0])) == EN_A20_SEG_MODE_COUNT,
              "G_A20_SegmentMode_Arr size mismatch with EN_A20_SEG_MODE_COUNT");
