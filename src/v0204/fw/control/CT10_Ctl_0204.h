/*
 * ------------------------------------------------------
 * 소스명   : CT10_Ctl_0204.h
 * 모듈 약어 : CT10
 * 모듈명   : Smart Nature Wind 제어 통합 Manager (선언)
 * ------------------------------------------------------
 * 기능 요약:
 *  - CL_CT10_ControlManager : 제어 FSM·세션·트리거·쾌적·WS Export 싱글턴 선언
 *  - 세션·실행 컨텍스트 타입 (ST_CT10_SessionContext_t, ST_CT10_RunContext_t, EN_CT10_state_t/reason_t/pause_t)
 *  - WS 브로드캐스트 진입점 (CT10_WS_begin/tick/setBrokers, CT10_markDirtyFromSim)
 *  - CT10_AI 네임스페이스 : 위험 명령 차단·도구 실행·프롬프트·음성 힌트 선언
 *  - motion/sim은 private — feedPIR / patchSimFromJson / exportSimJson 위임 메서드로만 접근
 *  - consumeAllDirty() : dirty 플래그 4종을 락 1회로 배치 소비
 * 관련 문서:
 *  - SPEC §3.3 · STATE §2 · CONTRACT §4.2 · CONTRACT §5
 * 동시성: 상태 변경은 CT10::s_stateMutex(재귀, 100 ms) 보유 하에서만
 * ------------------------------------------------------
 */

#pragma once

#include <Arduino.h>
#include <ArduinoJson.h>
#include <string.h>
#include <time.h>
#include <atomic>
#include <freertos/FreeRTOS.h>
#include <freertos/semphr.h>

#include "A20_Const_0204.h"
#include "A23_Com_ResetCfg_0204.h"
#include "CT10_Monitor_0204.h"
#include "C10_Config_0204.h"
#include "D10_Logger_0204.h"
#include "M10_MotionLogic_0204.h"
#include "P10_PWM_ctrl_0204.h"
#include "S10_Simul_0204.h"
#include "S20_WindSolver_0204.h"
#include "TM10_TimeMg_0204.h"

// ------------------------------------------------------
// 런타임 상태 구조체
// ------------------------------------------------------
/* ======================================================
 * [v0204 신규] Session Type / Trigger / Runtime State
 * ====================================================== */
enum EN_CT10_session_type_t : uint8_t {
    EN_CT10_SESSION_NONE        = 0,
    EN_CT10_SESSION_PLAYLIST    = 1, // Profile 재생 (Step 시퀀스)
    EN_CT10_SESSION_PRESET      = 2, // 프리셋 1개 즉시 실행
    EN_CT10_SESSION_FIXED       = 3, // PWM 고정 (일반 선풍기)
    EN_CT10_SESSION_AUTO_FULL   = 4, // [Phase 2] 완전 자동 (5분 주기 프리셋 자동 선택)
    EN_CT10_SESSION_AUTO_SELECT = 5, // [Phase 2] 선택 자동 (기본 유지 + 환경 보정)
};

enum EN_CT10_trigger_t : uint8_t {
    EN_CT10_TRIGGER_NONE               = 0,
    EN_CT10_TRIGGER_MANUAL             = 1, // 사용자 "▶ 재생" / 1~5단
    EN_CT10_TRIGGER_SCHEDULE           = 2, // 시간 윈도우 진입
    EN_CT10_TRIGGER_AUTO_COMFORT       = 3, // [Stage 10.1 갭 3-A] Comfort 자동 모드
    EN_CT10_TRIGGER_MANUAL_AUTO_FULL   = 4, // [Phase 2] 완전 자동 수동 트리거
    EN_CT10_TRIGGER_MANUAL_AUTO_SELECT = 5, // [Phase 2] 선택 자동 수동 트리거
};

enum EN_SESSION_runtime_t : uint8_t {
    EN_SESSION_ACTIVE    = 0,
    EN_SESSION_PAUSED    = 1,
    EN_SESSION_COMPLETED = 2,
};

/* ======================================================
 * [v0204 신규] Session Context (Manual + Schedule 통합)
 * ====================================================== */
typedef struct ST_CT10_SessionContext_t {
    EN_CT10_session_type_t type;
    EN_CT10_trigger_t      trigger;
    EN_SESSION_runtime_t   state;

    struct {
        struct {
            uint8_t  profileId;
            uint16_t profileNo;
            // ======================================================
            // [Phase3 N-1] NowPlaying Bar / Session export 표시용 확장
            // ======================================================
            char     profileName[32];
            uint8_t  currentStepIdx;
            uint8_t  totalSteps;
            uint32_t currentStepDurationMs;
            uint32_t currentStepStartMs;
            uint8_t  loopCount;
        } playlist;
        struct {
            char                     presetCode[A20_Const::MAX_CODE_LEN];
            char                     styleCode[A20_Const::MAX_CODE_LEN];
            ST_A20_SegmentOverride_t override;
        } preset;
        struct {
            float percent;
        } fixed;
    } payload;

    uint32_t startedAt;
    uint32_t pausedAtMs;
    uint32_t pausedAccumMs;
    uint32_t currentStepStartMs;
    uint32_t endsAt;

    uint8_t  activeSchId;
    uint16_t activeSchNo;

    // [Stage 8 신규] AI set_timer 연동 런타임 AutoOff (세션 종료/전환 시 자동 소멸)
    uint32_t runtimeAutoOffStartMs;
    uint32_t runtimeAutoOffMin;

    // [Phase 2] TriggerRule 세션 스냅샷 및 AUTO_SELECT/AUTO_FULL 확장
    ST_A20_TriggerRule_t rule;
    struct {
        EN_CT10_session_type_t baseType;
        char                   basePresetCode[24];
        uint8_t                baseProfileId;
    } autoSelect;
    char     autoSwitchReason[64];
    uint32_t autoSwitchAtMs;

    ST_CT10_SessionContext_t() { memset(this, 0, sizeof(*this)); }
} ST_CT10_SessionContext_t;

enum EN_CT10_run_source_t : uint8_t {
    EN_CT10_RUN_NONE         = 0,
    EN_CT10_RUN_SCHEDULE     = 1,
    EN_CT10_RUN_USER_PROFILE = 2
};

enum EN_CT10_state_t : uint8_t {
    EN_CT10_STATE_IDLE            = 0,
    EN_CT10_STATE_OVERRIDE        = 1,
    EN_CT10_STATE_PROFILE_RUN     = 2,
    EN_CT10_STATE_SCHEDULE_RUN    = 3,
    EN_CT10_STATE_AUTOOFF_STOPPED = 5,
    EN_CT10_STATE_TIME_INVALID    = 6,
    EN_CT10_STATE_ENV_PAUSED      = 7,
};

enum EN_CT10_pause_t : uint8_t {
    EN_CT10_PAUSE_NONE     = 0,
    EN_CT10_PAUSE_MOTION   = 1,
    EN_CT10_PAUSE_TEMP_LOW = 2,
    EN_CT10_PAUSE_DI_LOW   = 3,
};

enum EN_CT10_reason_t : uint8_t {
    EN_CT10_REASON_NONE                = 0,
    EN_CT10_REASON_OVERRIDE_ACTIVE     = 1,
    EN_CT10_REASON_PROFILE_MODE        = 2,
    EN_CT10_REASON_USER_PROFILE_ACTIVE = 3,
    EN_CT10_REASON_SCHEDULE_ACTIVE     = 4,
    EN_CT10_REASON_NO_ACTIVE_SCHEDULE  = 5,
    EN_CT10_REASON_NO_SCHEDULES        = 6,
    EN_CT10_REASON_TIME_NOT_VALID      = 7,
    EN_CT10_REASON_MOTION_NO_PRESENCE  = 8,
    EN_CT10_REASON_AUTOOFF_TIMER       = 9,
    EN_CT10_REASON_AUTOOFF_TIME        = 10,
    EN_CT10_REASON_USER_STOP           = 11,
    EN_CT10_REASON_TEMP_LOW_STOP       = 12,
    EN_CT10_REASON_DI_LOW_STOP         = 13,
};

typedef struct {
    EN_CT10_state_t      nextState;
    EN_CT10_reason_t     reason;
    EN_CT10_pause_t      nextPauseReason;
    EN_CT10_run_source_t nextRunSource;
    int8_t               nextScheduleIndex;
    int8_t               nextProfileIndex;
    bool                 wantSimStop;
} ST_CT10_Decision_t;

typedef struct {
    EN_CT10_state_t  state;
    EN_CT10_reason_t reason;
    EN_CT10_pause_t  pauseReason;
    uint32_t         pauseSinceMs;
    uint32_t         lastDecisionMs;
    uint32_t         lastStateChangeMs;
    uint32_t         stateHoldUntilMs;
    bool             stateAckRequired;
    uint8_t          activeSchId;
    uint16_t         activeSchNo;
    uint8_t          activeSegId;
    uint16_t         activeSegNo;
    uint16_t         activeProfileNo;
    // [Stage 5 신규] Pending Schedule (수동 재생 중 스케줄 대기 상태)
    bool             pendingScheduleActive;
    uint8_t          pendingSchId;
    uint16_t         pendingSchNo;
    char             pendingSchName[32];
    char             pendingSchStart[8];
    uint8_t          pendingProfileNo;
    uint16_t         pendingRemainMin;
    bool             manualOverrideSchedule;
} ST_CT10_RunContext_t;

typedef struct {
    bool                  active;
    bool                  useFixed;
    bool                  resolvedApplied;
    unsigned long         endMs;
    float                 fixedPercent;
    ST_A20_ResolvedWind_t resolved;
} ST_CT10_Override_t;

typedef struct {
    int8_t        index;
    bool          onPhase;
    unsigned long phaseStartMs;
    uint8_t       loopCount;
} ST_CT10_SegmentRuntime_t;

#define CT10_PAUSE_MASK_MOTION (1 << 0)
#define CT10_PAUSE_MASK_TEMP   (1 << 1)
#define CT10_PAUSE_MASK_DI     (1 << 2)

typedef struct {
    bool          timerArmed;
    unsigned long timerStartMs;
    uint32_t      timerMinutes;
    bool          offTimeEnabled;
    uint16_t      offTimeMinutes;
    int16_t       offTimeLastYday;
    int16_t       offTimeLastMin;
int16_t  startYday;
int16_t  startMin;
bool     offTimeCrossMidnight;
float    lastCheckTempC;
float    lastCheckDI;
bool     tempPaused;
bool     diPaused;
uint8_t  pauseMask;
uint32_t pausedAccumMs;
uint32_t pauseStartedMs;
uint32_t pauseBypassUntilMs;
uint32_t lastEnvCheckMs;

// [0204_019 DS-01] 규칙 스마트 쾌적(rule.smartComfort) 런타임
//  - applyRuleToTriggerRt()의 triggerRt = {} 로 실행 단위 교체 시 자동 리셋
uint32_t rcLastEvalMs;                     // 마지막 평가 시각 (규칙 초기화·재개 시 now)
bool     rcPaused;                         // 사용자 수동 변경으로 실행 단위 종료까지 일시 중지 (DEC-019-04 ②)
uint8_t  rcLastAction;                     // EN_CT10_RC_ACTION_* (마지막 평가 결과)
char     rcStyle[A20_Const::MAX_CODE_LEN];    // 세그먼트 실행 시 치환 스타일 ("" = 치환 없음)
char     rcRecStyle[A20_Const::MAX_CODE_LEN]; // 마지막 평가의 추천 스타일 (level 1 알림용)
}
ST_CT10_TriggerRuntime_t;

// [0204_019] 규칙 스마트 쾌적 실행 단위 / 평가 결과
enum EN_CT10_rc_unit_t : uint8_t {
    EN_CT10_RC_UNIT_NONE     = 0,
    EN_CT10_RC_UNIT_PRESET   = 1, // PRESET 세션 (override 경로)
    EN_CT10_RC_UNIT_PROFILE  = 2, // PLAYLIST 세션 · 프로필 실행 (세그먼트 경로)
    EN_CT10_RC_UNIT_SCHEDULE = 3, // 스케줄 실행 (세그먼트 경로)
};

enum EN_CT10_rc_action_t : uint8_t {
    EN_CT10_RC_ACTION_NONE     = 0,
    EN_CT10_RC_ACTION_ADJUSTED = 1, // level 2: 스타일 조정
    EN_CT10_RC_ACTION_HINT     = 2, // level 1: 추천 알림만
};

const char* CT10_stateToString(EN_CT10_state_t p_s);
const char* CT10_reasonToString(EN_CT10_reason_t p_r);

void CT10_WS_begin();
void CT10_WS_tick();
void CT10_markDirtyFromSim(const char* p_key);

void CT10_WS_setBrokers(void (*p_state)(JsonDocument&, bool),
                        void (*p_metrics)(JsonDocument&, bool),
                        void (*p_chart)(JsonDocument&, bool),
                        void (*p_summary)(JsonDocument&, bool),
                        void (*p_cleanup)());

// ======================================================
// CL_CT10_ControlManager
// ======================================================
class CL_CT10_ControlManager {
  public:
    static CL_CT10_ControlManager& instance();
    static bool                    begin();
    static void                    tick();

    static void setMode(bool p_profileMode);
    static bool setActiveUserProfile(uint16_t p_profileNo);

    // ======================================================
    // [v0204 신규] Session API
    // ======================================================
    static bool startSession(EN_CT10_session_type_t p_type, EN_CT10_trigger_t p_trigger, const JsonDocument& p_payloadDoc);
    static bool startPlaylistManual(uint8_t p_profileId);
    static bool startPresetManual(const char* p_presetCode, const char* p_styleCode);
    static bool startFixedManual(float p_percent);
    static bool startAutoFullManual();
    static bool startAutoSelectManual(EN_CT10_session_type_t baseType = EN_CT10_SESSION_PRESET,
                                      const char* presetCode = nullptr,
                                      uint8_t profileId = 0);

    static bool pauseSession();
    static bool resumeSession();
    static bool stopSession();
    static bool releaseToSchedule(); // 수동 운전 종료 + 예약 쉼 해제 + manualOvrSchedule false → 지금 예약을 곧바로 실행
    static bool updateActiveSessionRule(const JsonDocument& p_ruleDoc);

    // [Stage 8 신규] AI set_timer 연동 런타임 AutoOff 제어
    static bool     setSessionAutoOff(uint32_t p_minutes);
    static void     clearSessionAutoOff();
    static uint32_t getSessionAutoOffRemainSec();

    // [Stage 10.1 Option A] 타이머 편의 정적 메서드
    static bool     setTimer(uint16_t p_minutes) { return setSessionAutoOff(p_minutes); }
    static void     cancelTimer() { clearSessionAutoOff(); }
    static bool     isTimerActive() { return getSessionAutoOffRemainSec() > 0; }
    static uint32_t getTimerRemainSec() { return getSessionAutoOffRemainSec(); }
    static uint16_t getTimerDurationMin();

    static bool                     isSessionActive();
    static bool                     isSessionPaused();
    static ST_CT10_SessionContext_t getSessionSnapshot();

    static void applyManual(const ST_A20_ResolvedWind_t& p_wind);
    static void clearManual();

    static bool reloadAll();

    // ======================================================
    // [Stage 6] Comfort API
    // ======================================================
    static float       getDiscomfortIndex();
    static uint8_t     getComfortLevel();          // 0~3
    static uint8_t     getRecommendedProfileId();  // 0이면 없음
    static const char* getRecommendedPresetCode(); // "OCEAN" 등
    static const char* getRecommendedStyleCode();  // "ACTIVE" 등
    // [0204_019 BL-046 ④] 함수명은 Mock이나 실제로는 DHT 워커 캐시 값을 반환 (호출처 호환 유지)
    static float       getCurrentTemperatureMock();
    static float       getCurrentHumidityMock();

    // ======================================================
    // [Stage 10] Comfort 자동 모드 API
    // ======================================================
    static void     setAutoComfort(bool p_enabled);
    static bool     isAutoComfortEnabled();
    static uint32_t getAutoComfortRemainSec();
    static void     tickAutoComfort();

    // ======================================================
    // [0204_019] 규칙 스마트 쾌적(rule.smartComfort) · 사용자 수동 변경 감지
    // ======================================================
    static constexpr uint16_t RULE_COMFORT_MIN_PERIOD_MIN = 5; // 실효 주기 하한 (DEC-019-02 ①)

    // ======================================================
    // [F-05] Pending reload (atomic CAS)
    // ======================================================
    static bool requestReload() {
        bool v_expected = false;
        return s_pendingReload.compare_exchange_strong(v_expected, true, std::memory_order_acq_rel, std::memory_order_acquire);
    }
    static bool consumePendingReload() { return s_pendingReload.exchange(false, std::memory_order_acq_rel); }

    // [I-1] pending reload 상태 조회
    static bool isReloadPending() { return s_pendingReload.load(std::memory_order_acquire); }

    // [B-N-1] 마지막 reloadAll 결과
    static bool isLastReloadOk() { return s_lastReloadOk.load(std::memory_order_acquire); }

    // [F-06] Motion.sim 재적용 위임
    void requestMotionSimApply() {
        _pendingMotionSimApply.store(true, std::memory_order_release);
        CL_D10_Logger::log(EN_L10_LOG_DEBUG, "[CT10] MotionSim apply requested (deferred)");
    }

    // ======================================================
    // [A-2] 캡슐화 위임 메서드 (W10 async_tcp 전용)
    //  - s_stateMutex 경유 → 내부 M10/S10 mutex 순차 획득
    //  - CONTRACT_0204.md §5 락 순서 준수 (CT10 → M10/S10)
    // ======================================================
    bool feedPIR(bool p_detected);
    bool patchSimFromJson(const JsonDocument& p_doc);
    void exportSimJson(JsonDocument& p_doc);

    static inline void ackEvent() { instance().ackEventState(); }

  public:
    void begin(CL_P10_PWM& p_pwm);
    void setMotion(CL_M10_MotionLogic* p_motion);

    void              exportStateJson_v02(JsonDocument& p_doc);
    void              exportChartJson(JsonDocument& p_doc, bool p_diffOnly);
    void              exportSummaryJson(JsonDocument& p_doc);
    ST_MON_Snapshot_t getMonitorSnapshot();
    void              exportMetricsJson(JsonDocument& p_doc);

    void setProfileMode(bool p_profileMode);
    bool startUserProfileByNo(uint16_t p_profileNo);
    void stopUserProfile();

    void startOverrideFixed(float p_percent, uint32_t p_seconds, bool p_forever = false, bool p_isUserManual = true);
    void startOverridePreset(const char*                     p_presetCode,
                             const char*                     p_styleCode,
                             const ST_A20_SegmentOverride_t* p_override,
                             uint32_t                        p_seconds,
                             bool                            p_forever = false,
                             bool                            p_isUserManual = true);
    void applyManualResolved(const ST_A20_ResolvedWind_t& p_wind, uint32_t p_seconds, bool p_forever = false, bool p_isUserManual = true);
    bool applyPresetToSession(const char* p_preset, const char* p_style);
    void stopOverride();

    void tickLoop();

    // [0204_019] 규칙 스마트 쾌적 (s_stateMutex 보유 컨텍스트에서 호출)
    void              tickRuleComfort();
    EN_CT10_rc_unit_t getRuleComfortUnit() const;
    bool              isRuleComfortActive() const;
    uint32_t          getRuleComfortPeriodMs() const;
    const ST_A20_UserProfileSegment_t* getRuleComfortSegment() const;
    bool              applyRuleComfortStyle(EN_CT10_rc_unit_t p_unit, const ST_A20_UserProfileSegment_t* p_seg, const char* p_style);
    void              markUserManualChange(const char* p_src);

    // Dirty 플래그
    void markDirty(const char* p_key);
    bool consumeDirtyState();
    bool consumeDirtyMetrics();
    bool consumeDirtyChart();
    bool consumeDirtySummary();

    // ======================================================
    // [Batch D-1] 배치 소비 (WS 스케줄러 전용)
    //  - 4개 dirty 플래그를 mutex 1회로 원자 소비
    //  - bit0=state, bit1=metrics, bit2=chart, bit3=summary
    // ======================================================
    uint8_t consumeAllDirty();

  public:
    // --------------------------------------------------
    // 런타임 상태 (public 멤버, 기존 호환성 유지)
    // --------------------------------------------------
    bool active         = false;
    bool useProfileMode = false;

    EN_CT10_run_source_t runSource = EN_CT10_RUN_NONE;

    int8_t curScheduleIndex = -1;
    int8_t curProfileIndex  = -1;

    ST_CT10_SegmentRuntime_t scheduleSegRt;
    ST_CT10_SegmentRuntime_t profileSegRt;

    ST_CT10_Override_t       overrideState;
    ST_CT10_TriggerRuntime_t triggerRt;

    CL_P10_PWM* pwm = nullptr;

    unsigned long lastTickMs        = 0;
    unsigned long lastMetricsPushMs = 0;

  private:
    // ======================================================
    // [Batch A-2] 내부 상태 캡슐화
    //  - 외부(async_tcp)는 feedPIR / patchSimFromJson / exportSimJson 위임 필수
    // ======================================================
    CL_M10_MotionLogic* motion = nullptr;
    CL_S10_Simulation   sim;

    // --------------------------------------------------
    // 내부 상수
    // --------------------------------------------------
    static constexpr uint32_t S_TICK_MIN_INTERVAL_MS     = 40UL;
    static constexpr uint32_t S_METRICS_PUSH_INTERVAL_MS = 1500UL;
    static constexpr uint32_t S_EVENT_HOLD_MS            = 3000UL;
    static constexpr uint32_t S_OVERRIDE_DEFAULT_SEC     = 1200UL;
    static constexpr uint32_t S_PAUSE_CONTINUE_MS        = 300000UL;  // 5분 (스마트 Resume)
    static constexpr uint32_t S_PAUSE_STEP_RESET_MS      = 1800000UL; // 30분 (스텝 1 리셋)

    // [F-05] pending reload flag
    inline static std::atomic<bool> s_pendingReload{false};

    // [B-N-1] 마지막 reloadAll 결과
    inline static std::atomic<bool> s_lastReloadOk{true};

    // [F-06] pending motion.sim apply flag
    std::atomic<bool> _pendingMotionSimApply{false};

    // [0204_019 DS-04] 마지막으로 반영한 motion.sim 프리셋·스타일 (사용자 변경 감지용 비교값)
    char _rcSeenSimPreset[A20_Const::MAX_CODE_LEN] = {0};
    char _rcSeenSimStyle[A20_Const::MAX_CODE_LEN]  = {0};

    // [B-1b] 상태 일관성 보호용 재귀 뮤텍스
    static SemaphoreHandle_t s_stateMutex;

    // [Stage 10] Comfort 자동 모드 런타임 상태
    static bool               s_autoComfortEnabled;
    static uint32_t           s_autoComfortLastEvalMs;
    static constexpr uint32_t AUTO_COMFORT_INTERVAL_MS = 300000; // 5분 (300,000 ms)

  private:
    std::atomic<bool> _dirtyState{false};
    std::atomic<bool> _dirtyMetrics{false};
    std::atomic<bool> _dirtyChart{false};
    std::atomic<bool> _dirtySummary{false};

    // ======================================================
    // [Phase3 N-1] Session pause 시 실행 컨텍스트 백업
    // ======================================================
    struct ST_CT10_PausedExec {
        bool                     valid        = false;
        EN_CT10_run_source_t     runSource    = EN_CT10_RUN_NONE;
        int8_t                   profileIndex = -1;
        ST_CT10_Override_t       override     = {};
        ST_CT10_SegmentRuntime_t profileSegRt = {-1, true, 0, 0};
        ST_CT10_TriggerRuntime_t triggerRt    = {};
    };
    ST_CT10_PausedExec _pausedExec;

    ST_CT10_RunContext_t     runCtx;
    ST_CT10_SessionContext_t _session; // [Stage 2] 세션 FSM 컨텍스트

    // [A-2] offTime 재트리거 방지
    int16_t _persistOffTimeLastYday = -1;

    // [B-2] AutoOff 래치
    bool _autoOffLatched = false;

    // 예약 쉼(STATE §2 판정 9단계): 활성 예약 구간 안에서 운전이 끝나면 그 예약은 이번 구간 끝까지 재시작하지 않는다.
    // RAM 전용(재부팅 시 해제), s_stateMutex 안에서만 읽고 쓴다.
    // 만료는 millis() 기준 — SNTP 재동기화로 벽시계가 보정돼도 쉼이 일찍 풀리지 않게 한다.
    struct ST_CT10_ScheduleHold_t {
        bool     active;
        uint8_t  schId;
        uint32_t untilMs;
    };
    ST_CT10_ScheduleHold_t _schHold = {false, 0, 0};

  private:
    uint32_t calcOverrideRemainSec() const;

    bool tickOverride();
    bool tickUserProfile();
    bool tickSchedule();

    bool tickSegmentSequence(bool                      p_repeat,
                             uint8_t                   p_repeatCount,
                             ST_A20_ScheduleSegment_t* p_segs,
                             uint8_t                   p_count,
                             ST_CT10_SegmentRuntime_t& p_rt);
    bool tickSegmentSequence(bool                         p_repeat,
                             uint8_t                      p_repeatCount,
                             ST_A20_UserProfileSegment_t* p_segs,
                             uint8_t                      p_count,
                             ST_CT10_SegmentRuntime_t&    p_rt);

    void applySegmentOn(const ST_A20_ScheduleSegment_t& p_seg);
    void applySegmentOn(const ST_A20_UserProfileSegment_t& p_seg);
    void applySegmentOff();

    void applyRuleToTriggerRt(const ST_A20_TriggerRule_t& p_rule);
    void initRuleFromProfile(const ST_A20_UserProfileItem_t& p_up);
    void initRuleFromSchedule(const ST_A20_ScheduleItem_t& p_s);
    void initRuleFromPayload(const ST_A20_TriggerRule_t& p_rule);

    void ackEventState();
    bool checkTriggers(EN_CT10_pause_t* p_pauseOut, EN_CT10_reason_t* p_stopOut);
    bool isPauseResumed();
    void evalLowPauseHysteresis(const ST_A20_ThresholdRule_t& p_rule,
                                float                         p_val,
                                float&                        r_lastVal,
                                bool&                         r_paused,
                                uint8_t&                      r_mask,
                                uint8_t                       p_bit);
    void onTriggerStop(EN_CT10_reason_t p_reason);
    void onTriggerPause(EN_CT10_pause_t p_pause);

    int findActiveScheduleIndex(const ST_A20_SchedulesRoot_t& p_cfg, bool p_allowOverlap = true);

    // 예약 쉼: 지금 활성 예약이 있으면 그 schId와 이번 구간 끝 시각을 기록 / 쉼 대상인지 판정(끝 시각이 지나면 해제)
    void armScheduleHold();
    bool isScheduleHeld(uint8_t p_schId);

    bool shouldHoldEventState() const;

    void maybePushMetricsDirty();

    // [I-4] private 캡슐화
    void applyMotionSimConfigToSim();

    const char* findPresetNameByCode(const char* p_code) const;
    const char* findStyleNameByCode(const char* p_code) const;

    void updateRunCtxOnSegmentOn_Schedule(const ST_A20_ScheduleItem_t& p_s, const ST_A20_ScheduleSegment_t& p_seg);
    void updateRunCtxOnSegmentOn_Profile(const ST_A20_UserProfileItem_t& p_p, const ST_A20_UserProfileSegment_t& p_seg);
    void updateRunCtxOnSegmentOff();
    void updatePendingScheduleInfo(); // [Stage 5 신규]

  private:
    ST_CT10_Decision_t decideRunSource();
    void               applyDecision(const ST_CT10_Decision_t& p_d);

  private:
    CL_CT10_ControlManager() = default;
};

// ======================================================
// [Stage 8 신규] AI 제어 헬퍼 네임스페이스
// ======================================================
namespace CT10_AI {
bool   isForbiddenAIFunction(const char* p_fn);
String buildSpeechHint(const char* p_fn, JsonObjectConst p_args, bool p_ok);
String buildAIPromptStrict(const char* p_lang, bool p_voiceMode);
String executeAIAction(const char* p_fn, JsonObjectConst p_args);
void   appendAIFunctionDeclarations(JsonArray& r_decls);
} // namespace CT10_AI
