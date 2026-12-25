/*
 * ------------------------------------------------------
 * 소스명   : CT10_Ctl_Comfort_0204.cpp
 * 모듈 약어 : CT10
 * 모듈명   : Smart Nature Wind Control Manager - Comfort & Recommendation
 * ------------------------------------------------------
 * 기능 요약:
 *  - getDiscomfortIndex : 일본 기상청 표준 DI(불쾌지수) 실시간 산출, getComfortLevel 4단계 판정
 *  - getRecommendedPresetCode / StyleCode / ProfileId : 쾌적도 기반 추천
 *  - Comfort 자동 모드 : setAutoComfort / isAutoComfortEnabled / getAutoComfortRemainSec / tickAutoComfort(5분 주기, 예약 쉼 중 기동 안 함)
 *  - 규칙 스마트 쾌적 : tickRuleComfort / applyRuleComfortStyle / getRuleComfortUnit·PeriodMs·Segment
 *  - markUserManualChange : 사용자 수동 변경 시 실행 단위 종료까지 일시 중지
 * 관련 문서:
 *  - API §4.7 · SPEC §4.11 · CONTRACT §7.20 · FLOW §7.1 · FLOW §7.2
 * 동시성: tick* 는 loopTask(tickLoop, CT10::s_stateMutex 보유), setAutoComfort는 CT10::s_stateMutex → N10::s_mutex 순서
 * ------------------------------------------------------
 */

#include "CT10_Ctl_0204.h"
#include "A20_Const_0204.h"
#include "A40_Com_Utils_0204.h"
#include "N10_NvsManager_0204.h"
#include "D10_Logger_0204.h"
#include <math.h>
#include <strings.h>

// =========================================================
// DI (Discomfort Index) - 일본 기상청 표준 수식
// DI = 0.81T + 0.01H(0.99T - 14.3) + 46.3
// =========================================================
float CL_CT10_ControlManager::getDiscomfortIndex() {
    float v_t = getCurrentTemperatureMock();
    float v_h = getCurrentHumidityMock();

    // 센서 이상치 방어 클램프
    if (isnan(v_t) || v_t < -20.0f) v_t = 24.0f; // 기본 안전값 24도
    if (v_t > 60.0f) v_t = 60.0f;
    if (isnan(v_h) || v_h < 0.0f) v_h = 50.0f; // 기본 안전값 50%
    if (v_h > 100.0f) v_h = 100.0f;

    float v_di = 0.81f * v_t + 0.01f * v_h * (0.99f * v_t - 14.3f) + 46.3f;

    // 0~100 클램프
    if (v_di < 0.0f) v_di = 0.0f;
    if (v_di > 100.0f) v_di = 100.0f;

    return v_di;
}

// =========================================================
// Comfort Level
// 0=쾌적 (<68) 1=약간 (68~75) 2=불쾌 (75~80) 3=매우 (>80)
// =========================================================
uint8_t CL_CT10_ControlManager::getComfortLevel() {
    float v_di = getDiscomfortIndex();
    if (v_di < 68.0f) return 0;
    if (v_di < 75.0f) return 1;
    if (v_di < 80.0f) return 2;
    return 3;
}

// =========================================================
// 추천 Preset/Style (프로필이 없거나 직접 프리셋 구동 시 폴백)
// =========================================================
const char* CL_CT10_ControlManager::getRecommendedPresetCode() {
    switch (getComfortLevel()) {
        case 0:
            return "FOREST_CANOPY"; // 쾌적: 부드러운 숲속
        case 1:
            return "COUNTRY_BREEZE"; // 약간 더움: 표준 산들바람
        case 2:
            return "OCEAN"; // 불쾌: 시원한 바닷바람
        default:
            return "MOUNTAIN"; // 매우 불쾌: 강력한 계곡풍
    }
}

const char* CL_CT10_ControlManager::getRecommendedStyleCode() {
    switch (getComfortLevel()) {
        case 0:
            return "RELAX";
        case 1:
            return "BALANCE";
        case 2:
            return "ACTIVE";
        default:
            return "ACTIVE";
    }
}

// =========================================================
// 추천 Profile ID (기존 사용자 프로필 중 조건에 부합하는 프로필 검색)
// - 프로필의 Step 중 하나라도 추천 preset+style과 매칭되면 그 프로필 추천
// - 없으면 0 반환 (프론트엔드에서 PRESET Session으로 직접 재생)
// =========================================================
uint8_t CL_CT10_ControlManager::getRecommendedProfileId() {
    // [B-2] T-async 컨텍스트: 원자 스냅샷 경유 필수
    ST_A20_ConfigRoot_t v_snap;
    CL_C10_ConfigManager::getRootSnapshot(v_snap);
    if (!v_snap.userProfiles) return 0;

    const char* v_targetPreset = getRecommendedPresetCode();
    const char* v_targetStyle  = getRecommendedStyleCode();

    for (uint8_t v_i = 0; v_i < v_snap.userProfiles->count && v_i < A20_Const::MAX_USER_PROFILES; v_i++) {
        const auto& v_prof = v_snap.userProfiles->items[v_i];
        
        if (!v_prof.enabled) continue;

        for (uint8_t v_s = 0; v_s < v_prof.segCount && v_s < A20_Const::MAX_STEPS_PER_PROFILE; v_s++) {
            const auto& v_step = v_prof.segments[v_s];
            if (v_step.type != EN_A20_STEP_TYPE_PRESET) continue;

            if (strcasecmp(v_step.presetCode, v_targetPreset) == 0 && strcasecmp(v_step.styleCode, v_targetStyle) == 0) {
                return v_prof.profileId;
            }
        }
    }
    return 0; // 매칭 프로필 없음
}

// =========================================================
// [Stage 10 Phase 3] Comfort 자동 모드 상태 변수 및 구현
// =========================================================
bool     CL_CT10_ControlManager::s_autoComfortEnabled    = false;
uint32_t CL_CT10_ControlManager::s_autoComfortLastEvalMs = 0;

void CL_CT10_ControlManager::setAutoComfort(bool p_enabled) {
    CL_A40_MutexGuard_Semaphore v_guard(s_stateMutex, G_A40_MUTEX_TIMEOUT_100, __func__);
    if (!v_guard.isAcquired()) return;

    if (s_autoComfortEnabled == p_enabled) return;
    s_autoComfortEnabled    = p_enabled;
    s_autoComfortLastEvalMs = 0; // 활성화 시 즉시 평가 준비

    // NVS 영구 저장 (CONTRACT §5.1 순서: s_stateMutex -> N10::s_mutex)
    CL_N10_NvsManager::setAutoComfort(p_enabled);
    CL_D10_Logger::log(EN_L10_LOG_INFO, "[CT10] AutoComfort set to: %s", p_enabled ? "ON" : "OFF");
}

bool CL_CT10_ControlManager::isAutoComfortEnabled() {
    return s_autoComfortEnabled;
}

uint32_t CL_CT10_ControlManager::getAutoComfortRemainSec() {
    if (!s_autoComfortEnabled) return 0;
    uint32_t v_elapsed = millis() - s_autoComfortLastEvalMs;
    if (v_elapsed >= AUTO_COMFORT_INTERVAL_MS) return 0;
    return (AUTO_COMFORT_INTERVAL_MS - v_elapsed) / 1000;
}

void CL_CT10_ControlManager::tickAutoComfort() {
    const uint32_t v_now = millis();
    if (v_now - s_autoComfortLastEvalMs < AUTO_COMFORT_INTERVAL_MS) return;
    s_autoComfortLastEvalMs = v_now;

    auto& self = instance();

    // [0204_019 DS-10] 사용자 조작으로 수동 전환된 AUTO 세션은 재평가 생략 (CONTRACT [PAUSE-STOP-6])
    if ((self._session.type == EN_CT10_SESSION_AUTO_FULL || self._session.type == EN_CT10_SESSION_AUTO_SELECT) &&
        self._session.trigger == EN_CT10_TRIGGER_MANUAL) {
        CL_D10_Logger::log(EN_L10_LOG_DEBUG, "[CT10] AUTO re-eval skipped (manual takeover)");
        return;
    }

    // ─── 1) AUTO_FULL 세션 재평가 (s_autoComfortEnabled와 독립 동작) ───
    if (self._session.type  == EN_CT10_SESSION_AUTO_FULL &&
        self._session.state == EN_SESSION_ACTIVE) {
        const char* recPreset = getRecommendedPresetCode();
        const char* recStyle  = getRecommendedStyleCode();

        if (recPreset && strcasecmp(self._session.payload.preset.presetCode, recPreset) != 0) {
            CL_D10_Logger::log(EN_L10_LOG_INFO,
                "[CT10] AUTO_FULL switch: %s → %s",
                self._session.payload.preset.presetCode, recPreset);
            snprintf(self._session.autoSwitchReason, sizeof(self._session.autoSwitchReason),
                     "comfort:%s->%s", self._session.payload.preset.presetCode, recPreset);
            self._session.autoSwitchAtMs = millis();
            self.applyPresetToSession(recPreset, recStyle);
        }
        return;
    }

    // ─── 2) AUTO_SELECT 세션 재평가 (styleCode만 자동) ───
    if (self._session.type  == EN_CT10_SESSION_AUTO_SELECT &&
        self._session.state == EN_SESSION_ACTIVE) {
        const char* newStyle = getRecommendedStyleCode();

        // ─── [M3] PRESET base: presetCode 고정 + styleCode 자동 ───
        if (self._session.autoSelect.baseType == EN_CT10_SESSION_PRESET) {
            if (newStyle && strcasecmp(self._session.payload.preset.styleCode, newStyle) != 0) {
                CL_D10_Logger::log(EN_L10_LOG_INFO,
                    "[CT10] AUTO_SELECT(PRESET) style: %s → %s",
                    self._session.payload.preset.styleCode, newStyle);
                snprintf(self._session.autoSwitchReason, sizeof(self._session.autoSwitchReason),
                         "comfort_style:%s->%s", self._session.payload.preset.styleCode, newStyle);
                self._session.autoSwitchAtMs = millis();
                self.startOverridePreset(
                    self._session.autoSelect.basePresetCode,
                    newStyle, nullptr, 0, true, false);
            }
            return;
        }

        // ─── [M3] PLAYLIST base: 각 step presetCode 유지 + styleCode만 자동 ───
        if (self._session.autoSelect.baseType == EN_CT10_SESSION_PLAYLIST) {
            ST_A20_ConfigRoot_t v_snap;
            CL_C10_ConfigManager::getRootSnapshot(v_snap);
            if (!v_snap.userProfiles) return;

            const auto& profs = *v_snap.userProfiles;
            const uint16_t targetProfileNo = self._session.payload.playlist.profileNo;

            for (uint8_t i = 0; i < profs.count; ++i) {
                if (profs.items[i].profileNo != targetProfileNo) continue;

                const ST_A20_UserProfileItem_t& prof = profs.items[i];
                const uint8_t stepIdx = self._session.payload.playlist.currentStepIdx;

                if (stepIdx >= prof.segCount) break;

                const ST_A20_UserProfileSegment_t& step = prof.segments[stepIdx];

                // PRESET 타입 step만 대상 (FIXED/REST는 스타일 무관)
                if (step.type != EN_A20_STEP_TYPE_PRESET) break;

                if (newStyle && strcasecmp(step.styleCode, newStyle) != 0) {
                    CL_D10_Logger::log(EN_L10_LOG_INFO,
                        "[CT10] AUTO_SELECT(PLAYLIST step %u/%u) style: %s → %s",
                        (unsigned)(stepIdx + 1),
                        (unsigned)prof.segCount,
                        step.styleCode, newStyle);

                    snprintf(self._session.autoSwitchReason, sizeof(self._session.autoSwitchReason),
                             "comfort_style_step%u:%s->%s", (unsigned)(stepIdx + 1), step.styleCode, newStyle);
                    self._session.autoSwitchAtMs = millis();

                    // 현재 세션 payload에 반영 (다음 tick에서 사용)
                    A40_ComFunc::copyStr2Buffer_safe(
                        self._session.payload.preset.styleCode,
                        newStyle,
                        sizeof(self._session.payload.preset.styleCode));

                    // step presetCode는 고정 유지
                    self.startOverridePreset(
                        step.presetCode,
                        newStyle, nullptr, 0, true, false);
                }
                break;
            }
        }
        return;
    }

    // ─── 3) 기존 IDLE Auto Comfort (전역 스위치 적용 지점) ───
    if (!s_autoComfortEnabled) return;
    if (self.isSessionActive()) return;
    if (self.runCtx.state == EN_CT10_STATE_AUTOOFF_STOPPED || self._autoOffLatched) return;
    if (self.isScheduleHeld(self._schHold.schId)) return; // 예약 쉼 중에는 기동하지 않는다(STATE §2 판정 9단계)

    const char* recPreset = getRecommendedPresetCode();
    if (recPreset && strlen(recPreset) > 0) {
        self.startPresetManual(recPreset, getRecommendedStyleCode());
        self._session.trigger = EN_CT10_TRIGGER_AUTO_COMFORT;
    }
}

// =========================================================
// [0204_019] 규칙 스마트 쾌적(rule.smartComfort) 제어 반영
//  - 실행 단위: PRESET 세션 / PLAYLIST·프로필 실행 / 스케줄 실행 (설계 DS-01)
//  - level 2 = 스타일만 조정, level 1 = 추천 알림, level 0 = 없음 (DEC-019-01 ③)
//  - 실효 주기 = max(intervalMin, 5)분, 첫 평가는 실행 시작 후 1주기 (DEC-019-02 ①, 08 ①)
//  - 모든 함수는 s_stateMutex 보유 컨텍스트(tickLoop / 위임 경로)에서 호출
// =========================================================
EN_CT10_rc_unit_t CL_CT10_ControlManager::getRuleComfortUnit() const {
    // AUTO 세션은 기존 tickAutoComfort 로직이 담당 (규칙 개입 제외)
    if (_session.type == EN_CT10_SESSION_AUTO_FULL || _session.type == EN_CT10_SESSION_AUTO_SELECT) {
        return EN_CT10_RC_UNIT_NONE;
    }
    if (_session.type == EN_CT10_SESSION_FIXED) return EN_CT10_RC_UNIT_NONE;
    if (_session.type != EN_CT10_SESSION_NONE && _session.state != EN_SESSION_ACTIVE) return EN_CT10_RC_UNIT_NONE;

    if (_session.type == EN_CT10_SESSION_PRESET) {
        if (overrideState.active && !overrideState.useFixed) return EN_CT10_RC_UNIT_PRESET;
        return EN_CT10_RC_UNIT_NONE;
    }

    // 세그먼트 실행 중 사용자 오버라이드가 우선 적용 중이면 개입하지 않음
    if (overrideState.active) return EN_CT10_RC_UNIT_NONE;

    if (runSource == EN_CT10_RUN_USER_PROFILE && curProfileIndex >= 0) return EN_CT10_RC_UNIT_PROFILE;
    if (runSource == EN_CT10_RUN_SCHEDULE && curScheduleIndex >= 0) return EN_CT10_RC_UNIT_SCHEDULE;
    return EN_CT10_RC_UNIT_NONE;
}

bool CL_CT10_ControlManager::isRuleComfortActive() const {
    const ST_A20_TriggerSmartComfort_t& v_sc = _session.rule.smartComfort;
    if (!v_sc.enabled || v_sc.level == 0) return false;
    return getRuleComfortUnit() != EN_CT10_RC_UNIT_NONE;
}

uint32_t CL_CT10_ControlManager::getRuleComfortPeriodMs() const {
    uint16_t v_min = _session.rule.smartComfort.intervalMin;
    if (v_min < RULE_COMFORT_MIN_PERIOD_MIN) v_min = RULE_COMFORT_MIN_PERIOD_MIN;
    return (uint32_t)v_min * 60000UL;
}

// 현재 ON 구간의 PRESET 세그먼트 (OFF 구간·REST·FIXED 스텝이면 nullptr)
const ST_A20_UserProfileSegment_t* CL_CT10_ControlManager::getRuleComfortSegment() const {
    ST_A20_ConfigRoot_t v_snap;
    CL_C10_ConfigManager::getRootSnapshot(v_snap);
    if (!v_snap.userProfiles) return nullptr;

    const ST_A20_UserProfileItem_t* v_prof = nullptr;
    const ST_CT10_SegmentRuntime_t* v_rt   = nullptr;

    if (runSource == EN_CT10_RUN_USER_PROFILE) {
        if (curProfileIndex < 0 || (uint8_t)curProfileIndex >= v_snap.userProfiles->count) return nullptr;
        v_prof = &v_snap.userProfiles->items[(uint8_t)curProfileIndex];
        v_rt   = &profileSegRt;
    } else if (runSource == EN_CT10_RUN_SCHEDULE) {
        if (!v_snap.schedules || curScheduleIndex < 0 || (uint8_t)curScheduleIndex >= v_snap.schedules->count) return nullptr;
        const uint8_t v_pid = v_snap.schedules->items[(uint8_t)curScheduleIndex].profileId;
        for (uint8_t v_i = 0; v_i < v_snap.userProfiles->count; v_i++) {
            if (v_snap.userProfiles->items[v_i].profileId == v_pid) {
                v_prof = &v_snap.userProfiles->items[v_i];
                break;
            }
        }
        v_rt = &scheduleSegRt;
    }
    if (!v_prof || !v_rt) return nullptr;
    if (v_rt->index < 0 || (uint8_t)v_rt->index >= v_prof->segCount || !v_rt->onPhase) return nullptr;

    const ST_A20_UserProfileSegment_t& v_seg = v_prof->segments[(uint8_t)v_rt->index];
    if (v_seg.type != EN_A20_STEP_TYPE_PRESET || v_seg.mode != EN_A20_SEG_MODE_PRESET) return nullptr;
    return &v_seg;
}

bool CL_CT10_ControlManager::applyRuleComfortStyle(EN_CT10_rc_unit_t                  p_unit,
                                                   const ST_A20_UserProfileSegment_t* p_seg,
                                                   const char*                        p_style) {
    if (!p_style || !p_style[0]) return false;

    if (p_unit == EN_CT10_RC_UNIT_PRESET) {
        // 프리셋 코드 유지 + 스타일만 교체 (applyPresetToSession과 동일 경로, isUserManual=false)
        char v_preset[A20_Const::MAX_CODE_LEN];
        memset(v_preset, 0, sizeof(v_preset));
        strlcpy(v_preset, _session.payload.preset.presetCode, sizeof(v_preset));
        const ST_A20_SegmentOverride_t v_ovr = _session.payload.preset.override;

        startOverridePreset(v_preset, p_style, &v_ovr, 0, true, false);
        if (!overrideState.active) return false;

        A40_ComFunc::copyStr2Buffer_safe(_session.payload.preset.styleCode, p_style,
                                         sizeof(_session.payload.preset.styleCode));
        return true;
    }

    // 세그먼트 실행: override 없이 현재 세그먼트를 추천 스타일로 재해석 (스텝 진행 유지, 설계 F-2)
    if (!p_seg) return false;
    ST_A20_ConfigRoot_t v_snap;
    CL_C10_ConfigManager::getRootSnapshot(v_snap);
    if (!v_snap.windDict) return false;

    ST_A20_ResolvedWind_t v_resolved;
    memset(&v_resolved, 0, sizeof(v_resolved));
    const bool v_ok = S20_resolveWindParams(*v_snap.windDict, p_seg->presetCode, p_style, &p_seg->override, v_resolved);
    if (!v_ok || !v_resolved.valid) {
        CL_D10_Logger::log(EN_L10_LOG_WARN, "[CT10] RuleComfort resolve failed preset=%s style=%s",
                           p_seg->presetCode, p_style);
        triggerRt.rcStyle[0] = '\0';
        return false;
    }

    memset(triggerRt.rcStyle, 0, sizeof(triggerRt.rcStyle));
    strlcpy(triggerRt.rcStyle, p_style, sizeof(triggerRt.rcStyle));
    sim.applyResolvedWind(v_resolved);
    markDirty("chart");
    return true;
}

void CL_CT10_ControlManager::tickRuleComfort() {
    const ST_A20_TriggerSmartComfort_t& v_sc = _session.rule.smartComfort;
    if (!v_sc.enabled || v_sc.level == 0) return;

    const EN_CT10_rc_unit_t v_unit = getRuleComfortUnit();
    if (v_unit == EN_CT10_RC_UNIT_NONE) return;

    // 금지 조건 (REQ-05): AutoOff 래치·정지, 환경 일시정지
    if (_autoOffLatched || runCtx.state == EN_CT10_STATE_AUTOOFF_STOPPED || runCtx.state == EN_CT10_STATE_ENV_PAUSED) return;
    if (triggerRt.pauseMask != 0) return;

    const uint32_t v_now = millis();
    if (v_now - triggerRt.rcLastEvalMs < getRuleComfortPeriodMs()) return;

    // 세그먼트 실행은 ON 구간의 PRESET 스텝에서만 평가 (OFF·REST·FIXED는 주기를 소모하지 않음)
    const ST_A20_UserProfileSegment_t* v_seg = nullptr;
    if (v_unit != EN_CT10_RC_UNIT_PRESET) {
        v_seg = getRuleComfortSegment();
        if (!v_seg) return;
    }

    triggerRt.rcLastEvalMs = v_now;

    if (triggerRt.rcPaused) {
        CL_D10_Logger::log(EN_L10_LOG_DEBUG, "[CT10] RuleComfort skipped (paused by user)");
        return;
    }

    const char* v_rec = getRecommendedStyleCode();
    if (!v_rec || !v_rec[0]) return;

    const char* v_cur = (v_unit == EN_CT10_RC_UNIT_PRESET)
                            ? _session.payload.preset.styleCode
                            : (triggerRt.rcStyle[0] ? triggerRt.rcStyle : v_seg->styleCode);

    memset(triggerRt.rcRecStyle, 0, sizeof(triggerRt.rcRecStyle));
    strlcpy(triggerRt.rcRecStyle, v_rec, sizeof(triggerRt.rcRecStyle));

    if (strcasecmp(v_cur, v_rec) == 0) {
        if (triggerRt.rcLastAction != EN_CT10_RC_ACTION_NONE) markDirty("state");
        triggerRt.rcLastAction = EN_CT10_RC_ACTION_NONE;
        return;
    }

    if (v_sc.level == 1) {
        triggerRt.rcLastAction = EN_CT10_RC_ACTION_HINT;
        markDirty("state");
        CL_D10_Logger::log(EN_L10_LOG_INFO, "[CT10] RuleComfort hint: %s -> %s (level 1)", v_cur, v_rec);
        return;
    }

    // level >= 2 (스키마 범위 밖 값은 2로 취급)
    char v_prev[A20_Const::MAX_CODE_LEN];
    memset(v_prev, 0, sizeof(v_prev));
    strlcpy(v_prev, v_cur, sizeof(v_prev));

    if (!applyRuleComfortStyle(v_unit, v_seg, v_rec)) return;

    triggerRt.rcLastAction = EN_CT10_RC_ACTION_ADJUSTED;
    snprintf(_session.autoSwitchReason, sizeof(_session.autoSwitchReason), "rule_comfort_style:%s->%s", v_prev, v_rec);
    _session.autoSwitchAtMs = v_now;
    markDirty("state");
    CL_D10_Logger::log(EN_L10_LOG_INFO, "[CT10] RuleComfort style: %s -> %s (unit=%u)", v_prev, v_rec, (unsigned)v_unit);
}

// 사용자 수동 변경 감지 (DS-04 / DS-10): 감지 지점에서 기존 상태를 바꾸기 전에 호출
void CL_CT10_ControlManager::markUserManualChange(const char* p_src) {
    // 1) 규칙 자동 개입 일시 중지 (실행 단위 종료까지, DEC-019-04 ②)
    if (isRuleComfortActive() && !triggerRt.rcPaused) {
        triggerRt.rcPaused     = true;
        triggerRt.rcStyle[0]   = '\0';
        triggerRt.rcLastAction = EN_CT10_RC_ACTION_NONE;
        markDirty("state");
        CL_D10_Logger::log(EN_L10_LOG_INFO, "[CT10] RuleComfort paused by user (%s)", p_src ? p_src : "-");
    }

    // 2) AUTO 세션 수동 전환 (CONTRACT [PAUSE-STOP-6], DEC-019-10 ①)
    if ((_session.type == EN_CT10_SESSION_AUTO_FULL || _session.type == EN_CT10_SESSION_AUTO_SELECT) &&
        _session.state == EN_SESSION_ACTIVE && _session.trigger != EN_CT10_TRIGGER_MANUAL) {
        _session.trigger = EN_CT10_TRIGGER_MANUAL;
        markDirty("state");
        CL_D10_Logger::log(EN_L10_LOG_INFO, "[CT10] AUTO manual takeover (type=%u, %s)",
                           (unsigned)_session.type, p_src ? p_src : "-");
    }
}
