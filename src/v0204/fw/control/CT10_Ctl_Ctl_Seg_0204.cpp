/*
 * ------------------------------------------------------
 * 소스명   : CT10_Ctl_Ctl_Seg_0204.cpp
 * 모듈 약어 : CT10
 * 모듈명   : Smart Nature Wind 제어 Manager (Segment Execution)
 * ------------------------------------------------------
 * 기능 요약:
 *  - tickOverride / tickUserProfile / tickSchedule : 실행 소스별 틱
 *  - tickUserProfile : 수동 프로필 틱, 반복까지 끝나면 stopSession, 세션 미러 단계 동기화·단계 전환 모니터 기록
 *  - tickSegmentSequence(스케줄·프로필) : 세그먼트 on/off 순차 진행(꺼짐 0분이면 곧바로 다음 단계),
 *    PRESET 모드에서만 시뮬 self-heal(REST 단계 제외)
 *  - applySegmentOn(스케줄·프로필) / applySegmentOff
 *  - updateRunCtxOnSegmentOn_Schedule / _Profile / updateRunCtxOnSegmentOff : runCtx 스냅샷 갱신
 * 관련 문서:
 *  - STATE §2 · STATE §8 · FLOW §4.2 · SPEC §4.3
 * 동시성: loopTask(tickLoop, CT10::s_stateMutex 보유)에서 실행
 * ------------------------------------------------------
 */

#include "CT10_Ctl_0204.h"

#include "A40_Com_Utils_0204.h"
#include "CT10_Monitor_0204.h"

// --------------------------------------------------
// runCtx snapshot helper (이 파일 전용)
// --------------------------------------------------
static inline void CT10_resetActiveSegSnapshot(ST_CT10_RunContext_t& p_ctx) {
    p_ctx.activeSegId = 0;
    p_ctx.activeSegNo = 0;
}

// --------------------------------------------------
// override tick
//  [Policy] Override 중 AutoOff/Motion 우회 (사용자 명시 개입 우선)
// --------------------------------------------------
bool CL_CT10_ControlManager::tickOverride() {
    if (!overrideState.active) return false;

    unsigned long v_nowMs = millis();

    // timeout
    if (overrideState.endMs != 0 && v_nowMs >= overrideState.endMs) {
        CL_D10_Logger::log(EN_L10_LOG_INFO, "[CT10] Override timeout");
        memset(&overrideState, 0, sizeof(overrideState));
        markDirty("state");
        markDirty("metrics");
        return false;
    }

    // fixed
    if (overrideState.useFixed) {
        sim.stop();
        if (pwm) {
            pwm->setDutyPercent(overrideState.fixedPercent);
        }
        return true;
    }

    // resolved
    if (!overrideState.resolved.valid) {
        CL_D10_Logger::log(EN_L10_LOG_WARN, "[CT10] Override resolved invalid, clear");
        memset(&overrideState, 0, sizeof(overrideState));
        markDirty("state");
        markDirty("metrics");
        return false;
    }

    if (!overrideState.resolvedApplied) {
        sim.applyResolvedWind(overrideState.resolved);
        overrideState.resolvedApplied = true;
        markDirty("chart");
    }
    return true;
}

// --------------------------------------------------
// profile tick
// --------------------------------------------------
bool CL_CT10_ControlManager::tickUserProfile() {
    if (runSource != EN_CT10_RUN_USER_PROFILE) return false;
    if (!g_A20_config_root.userProfiles) return false;
    if (curProfileIndex < 0) return false;

    ST_A20_UserProfilesRoot_t& v_cfg = *g_A20_config_root.userProfiles;
    if ((uint8_t)curProfileIndex >= v_cfg.count) return false;

    ST_A20_UserProfileItem_t& v_profile = v_cfg.items[(uint8_t)curProfileIndex];
    if (!v_profile.enabled || v_profile.segCount == 0) return false;

    bool v_ret = tickSegmentSequence(
        v_profile.repeatSegments,
        v_profile.repeatCount,
        v_profile.segments,
        v_profile.segCount,
        profileSegRt);

    // 반복까지 끝난 수동 프로그램: 세션 정상 종료(사용자 정지와 같은 정리, 예약 구간이면 예약 쉼)
    //  - 재귀 mutex 보유 컨텍스트라 stopSession() 호출 안전(런타임 타이머 만료와 같은 방식)
    if (profileSegRt.index >= (int)v_profile.segCount) {
        CL_D10_Logger::log(EN_L10_LOG_INFO, "[CT10] UserProfile completed (no=%u) -> stopSession",
                           (unsigned)v_profile.profileNo);
        stopSession();
        return false;
    }

    // 세션 미러 단계 동기화(ADR-1 표시 전용, 판정 미참여) + 단계 전환 모니터 기록
    if ((_session.type == EN_CT10_SESSION_PLAYLIST || _session.type == EN_CT10_SESSION_AUTO_SELECT) &&
        profileSegRt.index >= 0) {
        auto& v_pl = _session.payload.playlist;
        if (v_pl.currentStepIdx != (uint8_t)profileSegRt.index || v_pl.loopCount != profileSegRt.loopCount) {
            v_pl.currentStepIdx        = (uint8_t)profileSegRt.index;
            v_pl.loopCount             = profileSegRt.loopCount;
            v_pl.currentStepStartMs    = profileSegRt.phaseStartMs;
            v_pl.currentStepDurationMs = (uint32_t)v_profile.segments[(uint8_t)profileSegRt.index].durationMin * 60000UL;
            markDirty("state");
            CL_MON_Monitor::pushSessionEvent(EN_MON_EVENT_STEP_CHANGE,
                                             "단계 전환",
                                             (uint8_t)_session.type,
                                             (uint8_t)_session.trigger,
                                             v_pl.currentStepIdx,
                                             v_pl.totalSteps,
                                             v_pl.profileNo,
                                             0);
        }
    }
    return v_ret;
}

// --------------------------------------------------
// schedule tick
// --------------------------------------------------
// ======================================================
// [Phase3 N-1] tickSchedule (ADR-3 profileId 단일 실행, 하위 호환성 제외)
// ======================================================
bool CL_CT10_ControlManager::tickSchedule() {
    if (runSource != EN_CT10_RUN_SCHEDULE) return false;
    if (!g_A20_config_root.schedules) return false;
    if (curScheduleIndex < 0) return false;

    ST_A20_SchedulesRoot_t& v_cfg = *g_A20_config_root.schedules;
    if ((uint8_t)curScheduleIndex >= v_cfg.count) return false;

    ST_A20_ScheduleItem_t& v_schedule = v_cfg.items[(uint8_t)curScheduleIndex];
    if (!v_schedule.enabled) return false;

    // [단일 규격] profileId 참조 실행 (하위 호환 fallback 제외)
    if (v_schedule.profileId > 0 && g_A20_config_root.userProfiles) {
        auto& v_profiles = *g_A20_config_root.userProfiles;
        for (uint8_t v_i = 0; v_i < v_profiles.count; v_i++) {
            if (v_profiles.items[v_i].profileId == v_schedule.profileId) {
                ST_A20_UserProfileItem_t& v_prof = v_profiles.items[v_i];
                if (!v_prof.enabled || v_prof.segCount == 0) {
                    CL_D10_Logger::log(EN_L10_LOG_WARN,
                                       "[CT10] tickSchedule: profile invalid (id=%u)",
                                       (unsigned)v_schedule.profileId);
                    return false;
                }
                return tickSegmentSequence(
                    v_prof.repeatSegments,
                    v_prof.repeatCount,
                    v_prof.segments,
                    v_prof.segCount,
                    scheduleSegRt);
            }
        }
        CL_D10_Logger::log(EN_L10_LOG_WARN,
                           "[CT10] tickSchedule: profile not found (id=%u)",
                           (unsigned)v_schedule.profileId);
    }

    return false;
}

// --------------------------------------------------
// segment sequence (schedule)
// --------------------------------------------------
bool CL_CT10_ControlManager::tickSegmentSequence(bool p_repeat,
                                                 uint8_t p_repeatCount,
                                                 ST_A20_ScheduleSegment_t* p_segs,
                                                 uint8_t p_count,
                                                 ST_CT10_SegmentRuntime_t& p_rt) {
    unsigned long v_nowMs = millis();

    if (p_count == 0 || !p_segs) {
        sim.stop();
        return false;
    }

    if (p_rt.index < 0) {
        p_rt.index         = 0;
        p_rt.onPhase       = true;
        p_rt.phaseStartMs  = v_nowMs;
        p_rt.loopCount     = 0;
        applySegmentOn(p_segs[0]);
        return true;
    }

    if ((uint8_t)p_rt.index >= p_count) {
        sim.stop();
        return false;
    }

    ST_A20_ScheduleSegment_t& v_seg = p_segs[(uint8_t)p_rt.index];

    // [A-1] self-heal: PRESET 모드 전용 (FIXED는 sim 미사용 → 무한 재호출 차단)
    if (p_rt.onPhase && !sim.active && v_seg.mode == EN_A20_SEG_MODE_PRESET) {
        applySegmentOn(v_seg);
        return true;
    }

    uint32_t v_onMs  = (uint32_t)v_seg.onMinutes  * 60000UL;
    uint32_t v_offMs = (uint32_t)v_seg.offMinutes * 60000UL;

    if (p_rt.onPhase && v_onMs > 0 && (v_nowMs - p_rt.phaseStartMs) >= v_onMs) {
        p_rt.onPhase      = false;
        p_rt.phaseStartMs = v_nowMs;
        applySegmentOff();
    } else if (!p_rt.onPhase && v_offMs > 0 && (v_nowMs - p_rt.phaseStartMs) >= v_offMs) {
        p_rt.index++;

        if ((uint8_t)p_rt.index >= p_count) {
            if (!p_repeat) {
                sim.stop();
                return true;
            }

            if (p_repeatCount > 0) {
                if (p_rt.loopCount + 1 >= p_repeatCount) {
                    sim.stop();
                    return true;
                }
                p_rt.loopCount++;
            }
            p_rt.index = 0;
        }

        p_rt.onPhase      = true;
        p_rt.phaseStartMs = v_nowMs;
        applySegmentOn(p_segs[(uint8_t)p_rt.index]);
    }
    return true;
}

// --------------------------------------------------
// segment sequence (profile)
// --------------------------------------------------
bool CL_CT10_ControlManager::tickSegmentSequence(bool p_repeat,
                                                 uint8_t p_repeatCount,
                                                 ST_A20_UserProfileSegment_t* p_segs,
                                                 uint8_t p_count,
                                                 ST_CT10_SegmentRuntime_t& p_rt) {
    unsigned long v_nowMs = millis();

    if (p_count == 0 || !p_segs) {
        sim.stop();
        return false;
    }

    if (p_rt.index < 0) {
        p_rt.index         = 0;
        p_rt.onPhase       = true;
        p_rt.phaseStartMs  = v_nowMs;
        p_rt.loopCount     = 0;
        applySegmentOn(p_segs[0]);
        return true;
    }

    if ((uint8_t)p_rt.index >= p_count) {
        sim.stop();
        return false;
    }

    ST_A20_UserProfileSegment_t& v_seg = p_segs[(uint8_t)p_rt.index];

    // [A-1] self-heal: PRESET 모드 전용. REST 단계는 켜질 때 출력을 끄므로 제외(재적용 반복 방지)
    if (p_rt.onPhase && !sim.active && v_seg.mode == EN_A20_SEG_MODE_PRESET &&
        v_seg.type != EN_A20_STEP_TYPE_REST) {
        applySegmentOn(v_seg);
        return true;
    }

    uint32_t v_onMs  = (uint32_t)v_seg.onMinutes  * 60000UL;
    uint32_t v_offMs = (uint32_t)v_seg.offMinutes * 60000UL;

    // 다음 단계로: 순번 증가 → 끝이면 반복·종료 판단 → 다음 단계 켜짐 적용
    //  - 끝(반복 소진)이면 index == p_count로 남는다(tickUserProfile이 완료로 판단)
    auto v_advance = [&]() {
        p_rt.index++;

        if ((uint8_t)p_rt.index >= p_count) {
            if (!p_repeat) {
                sim.stop();
                return;
            }

            if (p_repeatCount > 0) {
                if (p_rt.loopCount + 1 >= p_repeatCount) {
                    sim.stop();
                    return;
                }
                p_rt.loopCount++;
            }
            p_rt.index = 0;
        }

        p_rt.onPhase      = true;
        p_rt.phaseStartMs = v_nowMs;
        applySegmentOn(p_segs[(uint8_t)p_rt.index]);
    };

    if (p_rt.onPhase && v_onMs > 0 && (v_nowMs - p_rt.phaseStartMs) >= v_onMs) {
        if (v_offMs == 0) {
            // 꺼짐 0분(프로필 스텝 기본): 출력을 끄지 않고 곧바로 다음 단계
            v_advance();
        } else {
            p_rt.onPhase      = false;
            p_rt.phaseStartMs = v_nowMs;
            applySegmentOff();
        }
    } else if (!p_rt.onPhase && v_offMs > 0 && (v_nowMs - p_rt.phaseStartMs) >= v_offMs) {
        v_advance();
    }
    return true;
}

// --------------------------------------------------
// runCtx snapshot helpers
// --------------------------------------------------
void CL_CT10_ControlManager::updateRunCtxOnSegmentOn_Schedule(const ST_A20_ScheduleItem_t& p_s,
                                                             const ST_A20_ScheduleSegment_t& p_seg) {
    runCtx.activeSchId = p_s.schId;
    runCtx.activeSchNo = p_s.schNo;
    runCtx.activeProfileNo = 0;
    runCtx.activeSegId = p_seg.segId;
    runCtx.activeSegNo = p_seg.segNo;
}

void CL_CT10_ControlManager::updateRunCtxOnSegmentOn_Profile(const ST_A20_UserProfileItem_t& p_p,
                                                            const ST_A20_UserProfileSegment_t& p_seg) {
    runCtx.activeProfileNo = p_p.profileNo;
    runCtx.activeSchId = 0;
    runCtx.activeSchNo = 0;
    runCtx.activeSegId = p_seg.segId;
    runCtx.activeSegNo = p_seg.segNo;
}

void CL_CT10_ControlManager::updateRunCtxOnSegmentOff() {
    CT10_resetActiveSegSnapshot(runCtx);
    runCtx.lastDecisionMs = (uint32_t)millis();
}

// --------------------------------------------------
// apply segment on/off
// --------------------------------------------------
void CL_CT10_ControlManager::applySegmentOn(const ST_A20_ScheduleSegment_t& p_seg) {
    if (g_A20_config_root.schedules && curScheduleIndex >= 0) {
        ST_A20_SchedulesRoot_t& v_root = *g_A20_config_root.schedules;
        if ((uint8_t)curScheduleIndex < v_root.count) {
            updateRunCtxOnSegmentOn_Schedule(v_root.items[(uint8_t)curScheduleIndex], p_seg);
        }
    }

    if (!g_A20_config_root.windDict) return;

    if (p_seg.mode == EN_A20_SEG_MODE_FIXED) {
        sim.stop();
        if (pwm) {
            pwm->setDutyPercent(p_seg.fixedSpeed);
        }
        markDirty("state");
        markDirty("chart");
        CL_D10_Logger::log(EN_L10_LOG_INFO, "[CT10] SegmentOn(SCH) FIXED duty=%.1f%%", p_seg.fixedSpeed);
        return;
    }

    ST_A20_ResolvedWind_t v_resolved;
    memset(&v_resolved, 0, sizeof(v_resolved));

    // [0204_019 DS-03] 규칙 스마트 쾌적: 스타일만 치환 (프리셋·override·스텝 진행 유지)
    const char* v_style = (triggerRt.rcStyle[0] != '\0') ? triggerRt.rcStyle : p_seg.styleCode;

    bool v_ok = S20_resolveWindParams(*g_A20_config_root.windDict,
                                     p_seg.presetCode,
                                     v_style,
                                     &p_seg.override,
                                     v_resolved);

    if (v_ok && v_resolved.valid) {
        sim.applyResolvedWind(v_resolved);
        markDirty("state");
        markDirty("chart");

        const char* v_presetName = findPresetNameByCode(p_seg.presetCode);
        const char* v_styleName  = findStyleNameByCode(v_style);

        CL_D10_Logger::log(EN_L10_LOG_INFO,
                           "[CT10] SegmentOn(SCH) PRESET=%s(%s) STYLE=%s(%s) on=%u off=%u",
                           p_seg.presetCode, v_presetName,
                           v_style,          v_styleName,
                           (unsigned)p_seg.onMinutes,
                           (unsigned)p_seg.offMinutes);
    } else {
        CL_D10_Logger::log(EN_L10_LOG_WARN,
                           "[CT10] SegmentOn(SCH) resolve failed preset=%s style=%s",
                           p_seg.presetCode, v_style);
    }
}

void CL_CT10_ControlManager::applySegmentOn(const ST_A20_UserProfileSegment_t& p_seg) {
    if (g_A20_config_root.userProfiles && curProfileIndex >= 0) {
        ST_A20_UserProfilesRoot_t& v_root = *g_A20_config_root.userProfiles;
        if ((uint8_t)curProfileIndex < v_root.count) {
            updateRunCtxOnSegmentOn_Profile(v_root.items[(uint8_t)curProfileIndex], p_seg);
        }
    }

    if (p_seg.type == EN_A20_STEP_TYPE_REST) {
        applySegmentOff();
        CL_D10_Logger::log(EN_L10_LOG_INFO, "[CT10] SegmentOn(PROFILE) REST step=%u", (unsigned)p_seg.stepNo);
        return;
    }

    if (!g_A20_config_root.windDict) return;

    if (p_seg.mode == EN_A20_SEG_MODE_FIXED) {
        sim.stop();
        if (pwm) {
            pwm->setDutyPercent(p_seg.fixedSpeed);
        }
        markDirty("state");
        markDirty("chart");
        CL_D10_Logger::log(EN_L10_LOG_INFO, "[CT10] SegmentOn(PROFILE) FIXED duty=%.1f%%", p_seg.fixedSpeed);
        return;
    }

    ST_A20_ResolvedWind_t v_resolved;
    memset(&v_resolved, 0, sizeof(v_resolved));

    // [0204_019 DS-03] 규칙 스마트 쾌적: 스타일만 치환 (프리셋·override·스텝 진행 유지)
    const char* v_style = (triggerRt.rcStyle[0] != '\0') ? triggerRt.rcStyle : p_seg.styleCode;

    bool v_ok = S20_resolveWindParams(*g_A20_config_root.windDict,
                                     p_seg.presetCode,
                                     v_style,
                                     &p_seg.override,
                                     v_resolved);

    if (v_ok && v_resolved.valid) {
        sim.applyResolvedWind(v_resolved);
        markDirty("state");
        markDirty("chart");

        const char* v_presetName = findPresetNameByCode(p_seg.presetCode);
        const char* v_styleName  = findStyleNameByCode(v_style);

        CL_D10_Logger::log(EN_L10_LOG_INFO,
                           "[CT10] SegmentOn(PROFILE) PRESET=%s(%s) STYLE=%s(%s) on=%u off=%u",
                           p_seg.presetCode, v_presetName,
                           v_style,          v_styleName,
                           (unsigned)p_seg.onMinutes,
                           (unsigned)p_seg.offMinutes);
    } else {
        CL_D10_Logger::log(EN_L10_LOG_WARN,
                           "[CT10] SegmentOn(PROFILE) resolve failed preset=%s style=%s",
                           p_seg.presetCode, v_style);
    }
}

void CL_CT10_ControlManager::applySegmentOff() {
    updateRunCtxOnSegmentOff();
    sim.stop();
    markDirty("state");
    markDirty("chart");
}
