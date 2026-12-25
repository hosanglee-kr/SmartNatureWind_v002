/*
 * ------------------------------------------------------
 * 소스명   : A23_Com_ResetCfg_0204.h
 * 모듈 약어 : A23
 * 모듈명   : Smart Nature Wind 설정 기본값 리셋 헬퍼
 * ------------------------------------------------------
 * 기능 요약:
 *  - 하위 구조체 Reset: WebSocket·PIR·TriggerRule·SegmentOverride·SchedulePeriod/Segment·Step·UserProfileSegment·ResolvedWind·WindDict 항목·WebPage 항목
 *  - 섹션 Default Reset: A20_resetSystemDefault · Wifi · Motion · WindDict(A20_Const::DEFAULT_* 사용) · Schedules · UserProfiles · NvsSpec · WebPage
 *  - A20_resetToDefault : 루트 전체 기본값
 * 관련 문서:
 *  - SPEC §3.1 · SPEC §4.6 · SPEC §4.7
 * ------------------------------------------------------
 */

#pragma once

#include <Arduino.h>
#include <string.h>
#include <strings.h>

#include "D10_Logger_0204.h"

#include "A20_Const_Const_0204.h"
#include "A20_Const_WS_0204.h"
#include "A20_Const_Wifi_0204.h"
#include "A20_Const_Motion_0204.h"
#include "A20_Const_Sch_0204.h"
#include "A20_Const_Sys_0204.h"
#include "A40_Com_Utils_0204.h"

// ======================================================
// 3) 하위 구조체 단위 Reset
// ======================================================

// -------------------------
// WebSocketConfig
// -------------------------
static inline void A20_resetWebSocketDefault(ST_A20_WebSocketConfig_t& p_ws) {
    for (uint8_t v_i = 0; v_i < EN_A20_WS_CH_COUNT; v_i++) {
        p_ws.wsChConfig[v_i].chIntervalMs = G_A20_WS_CH_Base_Arr[v_i].chDefaultIntervalMs;
        p_ws.wsChConfig[v_i].priority     = G_A20_WS_CH_Base_Arr[v_i].defaultPriority;
    }
    p_ws.wsEtcConfig = G_A20_WS_ETC_DEFAULT_CONFIG;
}

// -------------------------
// Motion / AutoOff
// -------------------------
static inline void A20_resetPirDefault(ST_A20_PIR_t& p_pir) {
    p_pir.enabled = false;
    p_pir.holdSec = 0;
}

static inline void A20_resetTriggerRuleDefault(ST_A20_TriggerRule_t& p_rule) {
    memset(&p_rule, 0, sizeof(p_rule));

        p_rule.timer.enabled    = false;
        p_rule.timer.minutes    = 0;

        p_rule.offTime.enabled = false;
        memset(p_rule.offTime.time, 0, sizeof(p_rule.offTime.time));

    p_rule.tempLow.enabled    = false;
    p_rule.tempLow.mode       = EN_A20_RULE_MODE_PAUSE;
    p_rule.tempLow.threshold  = 22.0f;
    p_rule.tempLow.hysteresis = 0.5f;

        p_rule.diLow.enabled    = false;
        p_rule.diLow.mode       = EN_A20_RULE_MODE_PAUSE;
        p_rule.diLow.threshold  = 65.0f;
        p_rule.diLow.hysteresis = 3.0f;

        p_rule.pirPause.enabled = false;
        p_rule.pirPause.holdSec = 120;

        p_rule.smartComfort.enabled     = false;
        p_rule.smartComfort.intervalMin = 5;
        p_rule.smartComfort.level       = 2;
    }

    // -------------------------
    // SegmentOverride
    // -------------------------
    static inline void A20_resetSegmentOverrideDefault(ST_A20_SegmentOverride_t & p_ovr) {
        p_ovr.enabled         = false;
        p_ovr.windIntensity   = -1.0f;
        p_ovr.windVariability = -1.0f;
        p_ovr.gustFrequency   = -1.0f;
    }

    // -------------------------
    // SchedulePeriod
    // -------------------------
    static inline void A20_resetSchedulePeriodDefault(ST_A20_SchedulePeriod_t & p_period) {
        for (uint8_t v_d = 0; v_d < 7; v_d++) {
            p_period.days[v_d] = 1;
        }
        A40_ComFunc::copyStr2Buffer_safe(p_period.startTime, "00:00", sizeof(p_period.startTime));
        A40_ComFunc::copyStr2Buffer_safe(p_period.endTime, "23:59", sizeof(p_period.endTime));
    }

    // -------------------------
    // ScheduleSegment / UserProfileSegment
    // -------------------------
    static inline void A20_resetScheduleSegmentDefault(ST_A20_ScheduleSegment_t & p_seg) {
        memset(&p_seg, 0, sizeof(p_seg));

        p_seg.segId      = 0;
        p_seg.segNo      = 0;
        p_seg.onMinutes  = 0;
        p_seg.offMinutes = 0;

        p_seg.mode = EN_A20_SEG_MODE_PRESET;

        // 기본 프리셋/스타일 (정적 테이블 사용, B-6 대상 아님 - enum 이미 사용)
        A40_ComFunc::copyStr2Buffer_safe(p_seg.presetCode,
                                         G_A20_WindPreset_Arr[EN_A20_WINDPRESET_OCEAN].code,
                                         sizeof(p_seg.presetCode));

        A40_ComFunc::copyStr2Buffer_safe(p_seg.styleCode,
                                         G_A20_WindStyle_Arr[EN_A20_WINDSTYLE_BALANCE].code,
                                         sizeof(p_seg.styleCode));

        A20_resetSegmentOverrideDefault(p_seg.override);
        p_seg.fixedSpeed = 0.0f;
    }

    // [v0204 신규] Step 기본값 초기화
    static inline void A20_resetStepDefault(ST_A20_Step_t & p_step, uint8_t p_no = 1) {
        p_step.stepNo      = p_no;
        p_step.durationMin = 20;
        p_step.type        = EN_A20_STEP_TYPE_PRESET;
        strlcpy(p_step.presetCode, A20_Const::DEFAULT_PRESET_CODE, sizeof(p_step.presetCode));
        strlcpy(p_step.styleCode, A20_Const::DEFAULT_STYLE_CODE, sizeof(p_step.styleCode));
        p_step.fixedSpeed = 50.0f;
        A20_resetSegmentOverrideDefault(p_step.override);

        // 하위 호환 멤버 초기화
        p_step.segId      = p_no;
        p_step.segNo      = p_no;
        p_step.onMinutes  = 20;
        p_step.offMinutes = 0;
        p_step.mode       = EN_A20_SEG_MODE_PRESET;
    }

    static inline void A20_resetUserProfileSegmentDefault(ST_A20_UserProfileSegment_t & p_seg) {
        memset(&p_seg, 0, sizeof(p_seg));

        p_seg.segId      = 0;
        p_seg.segNo      = 0;
        p_seg.onMinutes  = 0;
        p_seg.offMinutes = 0;

        p_seg.mode = EN_A20_SEG_MODE_PRESET;

        memset(p_seg.presetCode, 0, sizeof(p_seg.presetCode));
        memset(p_seg.styleCode, 0, sizeof(p_seg.styleCode));

        A20_resetSegmentOverrideDefault(p_seg.override);
        p_seg.fixedSpeed = 0.0f;
    }

    // -------------------------
    // ResolvedWind
    // -------------------------
    static inline void A20_resetResolvedWindDefault(ST_A20_ResolvedWind_t & p_r) {
        memset(&p_r, 0, sizeof(p_r));

        memset(p_r.presetCode, 0, sizeof(p_r.presetCode));
        memset(p_r.styleCode, 0, sizeof(p_r.styleCode));

        p_r.valid      = false;
        p_r.fixedMode  = false;
        p_r.fixedSpeed = 0.0f;

        p_r.windIntensity            = 0.0f;
        p_r.gustFrequency            = 0.0f;
        p_r.windVariability          = 0.0f;
        p_r.fanLimit                 = 0.0f;
        p_r.minFan                   = 0.0f;
        p_r.turbulenceLengthScale    = 0.0f;
        p_r.turbulenceIntensitySigma = 0.0f;
        p_r.thermalBubbleStrength    = 0.0f;
        p_r.thermalBubbleRadius      = 0.0f;

        p_r.baseMinWind     = 0.0f;
        p_r.baseMaxWind     = 0.0f;
        p_r.gustProbBase    = 0.0f;
        p_r.gustStrengthMax = 0.0f;
        p_r.thermalFreqBase = 0.0f;
    }

    // -------------------------
    // Wind Dict entries
    // -------------------------
    static inline void A20_resetWindPresetFactorsDefault(ST_A20_WindPresetFactors_t & p_factors) {
        p_factors.windIntensity            = 70.0f;
        p_factors.gustFrequency            = 40.0f;
        p_factors.windVariability          = 50.0f;
        p_factors.fanLimit                 = 95.0f;
        p_factors.minFan                   = 10.0f;
        p_factors.turbulenceLengthScale    = 40.0f;
        p_factors.turbulenceIntensitySigma = 0.5f;
        p_factors.thermalBubbleStrength    = 2.0f;
        p_factors.thermalBubbleRadius      = 18.0f;

        p_factors.baseMinWind     = 1.8f;
        p_factors.baseMaxWind     = 5.5f;
        p_factors.gustProbBase    = 0.040f;
        p_factors.gustStrengthMax = 2.10f;
        p_factors.thermalFreqBase = 0.022f;
    }

    static inline void A20_resetPresetEntryDefault(ST_A20_PresetEntry_t & p_p) {
        memset(&p_p, 0, sizeof(p_p));
        A40_ComFunc::copyStr2Buffer_safe(p_p.code, "", sizeof(p_p.code));
        A40_ComFunc::copyStr2Buffer_safe(p_p.name, "", sizeof(p_p.name));
        A20_resetWindPresetFactorsDefault(p_p.factors);
    }

    static inline void A20_resetStyleFactorsDefault(ST_A20_StyleFactors_t & p_f) {
        p_f.intensityFactor   = 1.0f;
        p_f.variabilityFactor = 1.0f;
        p_f.gustFactor        = 1.0f;
        p_f.thermalFactor     = 1.0f;
    }

    static inline void A20_resetStyleEntryDefault(ST_A20_StyleEntry_t & p_s) {
        memset(&p_s, 0, sizeof(p_s));
        A40_ComFunc::copyStr2Buffer_safe(p_s.code, "", sizeof(p_s.code));
        A40_ComFunc::copyStr2Buffer_safe(p_s.name, "", sizeof(p_s.name));
        A20_resetStyleFactorsDefault(p_s.factors);
    }

    // -------------------------
    // WebPage entries
    // -------------------------
    static inline void A20_resetPageAssetDefault(ST_A20_PageAsset_t & p_a) {
        memset(&p_a, 0, sizeof(p_a));
        memset(p_a.uri, 0, sizeof(p_a.uri));
        memset(p_a.path, 0, sizeof(p_a.path));
    }

    static inline void A20_resetPageItemDefault(ST_A20_PageItem_t & p_p) {
        memset(&p_p, 0, sizeof(p_p));

        memset(p_p.uri, 0, sizeof(p_p.uri));
        memset(p_p.path, 0, sizeof(p_p.path));
        memset(p_p.label, 0, sizeof(p_p.label));

        p_p.enable = true;
        p_p.isMain = false;
        p_p.order  = 0;

        p_p.pageAssetCount = 0;
        for (uint8_t v_i = 0; v_i < A20_Const::MAX_PAGE_ASSETS; v_i++) {
            A20_resetPageAssetDefault(p_p.pageAssets[v_i]);
        }
    }

    static inline void A20_resetRedirectItemDefault(ST_A20_ReDirectItem_t & p_r) {
        memset(&p_r, 0, sizeof(p_r));
        memset(p_r.uriFrom, 0, sizeof(p_r.uriFrom));
        memset(p_r.uriTo, 0, sizeof(p_r.uriTo));
    }

    static inline void A20_resetCommonAssetDefault(ST_A20_CommonAsset_t & p_a) {
        memset(&p_a, 0, sizeof(p_a));
        memset(p_a.uri, 0, sizeof(p_a.uri));
        memset(p_a.path, 0, sizeof(p_a.path));
        p_a.isCommon = false;
    }

    // ======================================================
    // 4) Default Reset - 상위 Config
    // ======================================================

    // -------------------------
    // System
    // -------------------------
    inline void A20_resetSystemDefault(ST_A20_SystemConfig_t & p_cfg) {
        memset(&p_cfg, 0, sizeof(p_cfg));

        A40_ComFunc::copyStr2Buffer_safe(p_cfg.meta.version, A20_Const::FW_VERSION, sizeof(p_cfg.meta.version));
        A40_ComFunc::copyStr2Buffer_safe(p_cfg.meta.deviceName, "SmartNatureWind", sizeof(p_cfg.meta.deviceName));
        A40_ComFunc::copyStr2Buffer_safe(p_cfg.meta.lastUpdate, "", sizeof(p_cfg.meta.lastUpdate));

        A40_ComFunc::copyStr2Buffer_safe(p_cfg.system.logging.level, "INFO", sizeof(p_cfg.system.logging.level));
        p_cfg.system.logging.maxEntries = 300;

        A20_resetWebSocketDefault(p_cfg.system.webSocket);

        p_cfg.hw.fanPwm.pin     = 1;
        p_cfg.hw.fanPwm.channel = 0;
        p_cfg.hw.fanPwm.freq    = 25000;
        p_cfg.hw.fanPwm.res     = 10;

        p_cfg.hw.fanConfig.startPercentMin   = 18;
        p_cfg.hw.fanConfig.comfortPercentMin = 22;
        p_cfg.hw.fanConfig.comfortPercentMax = 65;
        p_cfg.hw.fanConfig.hardPercentMax    = 90;

        p_cfg.hw.pir.enabled     = true;
        p_cfg.hw.pir.pin         = 13;
        p_cfg.hw.pir.debounceSec = 5;
        p_cfg.hw.pir.holdSec     = 120;

        p_cfg.hw.tempHum.enabled = true;
        A40_ComFunc::copyStr2Buffer_safe(p_cfg.hw.tempHum.type, "DHT22", sizeof(p_cfg.hw.tempHum.type));
        p_cfg.hw.tempHum.pin         = 17;
        p_cfg.hw.tempHum.intervalSec = 30;

        p_cfg.hw.led.pin               = 48;
        p_cfg.hw.led.numPixels         = 1;
        p_cfg.hw.led.defaultBrightness = 20;

        A40_ComFunc::copyStr2Buffer_safe(p_cfg.security.apiKey, "", sizeof(p_cfg.security.apiKey));
        A40_ComFunc::copyStr2Buffer_safe(p_cfg.security.geminiApiKey, "", sizeof(p_cfg.security.geminiApiKey));

        A40_ComFunc::copyStr2Buffer_safe(p_cfg.timeCfg.ntpServer, A20_Const::G_TIME_DEFAULT_NTP_PRIMARY, sizeof(p_cfg.timeCfg.ntpServer));
        for (uint8_t i = 0; i < 3; i++) {
            A40_ComFunc::copyStr2Buffer_safe(p_cfg.timeCfg.ntpFallbackServers[i], A20_Const::G_TIME_NTP_FALLBACK_SERVERS[i], sizeof(p_cfg.timeCfg.ntpFallbackServers[i]));
        }
        A40_ComFunc::copyStr2Buffer_safe(p_cfg.timeCfg.timezone, A20_Const::G_TIME_DEFAULT_TZ, sizeof(p_cfg.timeCfg.timezone));
        p_cfg.timeCfg.syncIntervalMin = 60;
    }

    // -------------------------
    // WiFi
    // -------------------------
    inline void A20_resetWifiDefault(ST_A20_WifiConfig_t & p_cfg) {
        memset(&p_cfg, 0, sizeof(p_cfg));

        p_cfg.wifiMode = EN_A20_WIFI_MODE_AP_STA;
        A40_ComFunc::copyStr2Buffer_safe(p_cfg.wifiModeDesc, "0=AP,1=STA,2=AP+STA", sizeof(p_cfg.wifiModeDesc));

        A40_ComFunc::copyStr2Buffer_safe(p_cfg.ap.ssid, "NatureWind", sizeof(p_cfg.ap.ssid));
        A40_ComFunc::copyStr2Buffer_safe(p_cfg.ap.pass, "2540", sizeof(p_cfg.ap.pass));

        for (uint8_t v_i = 0; v_i < A20_Const::MAX_STA_NETWORKS; v_i++) {
            memset(&p_cfg.sta[v_i], 0, sizeof(p_cfg.sta[v_i]));
        }
        p_cfg.staCount = 0;
    }

    // -------------------------
    // Motion
    // -------------------------
    inline void A20_resetMotionDefault(ST_A20_MotionConfig_t & p_cfg) {
        memset(&p_cfg, 0, sizeof(p_cfg));

        p_cfg.pir.enabled = true;
        p_cfg.pir.holdSec = 120;

        p_cfg.timing.simIntervalMs     = 500;
        p_cfg.timing.gustIntervalMs    = 2000;
        p_cfg.timing.thermalIntervalMs = 3000;

        // sim 기본값 (B-6: A20_Const::DEFAULT_* 사용)
        A40_ComFunc::copyStr2Buffer_safe(p_cfg.sim.presetCode, A20_Const::DEFAULT_PRESET_CODE, sizeof(p_cfg.sim.presetCode));
        A40_ComFunc::copyStr2Buffer_safe(p_cfg.sim.styleCode, A20_Const::DEFAULT_STYLE_CODE, sizeof(p_cfg.sim.styleCode));

        p_cfg.sim.fanPowerEnabled = true;
        p_cfg.sim.intensity       = 70.0f;
        p_cfg.sim.variability     = 50.0f;
        p_cfg.sim.gustFreq        = 45.0f;
        p_cfg.sim.fanLimit        = 90.0f;
        p_cfg.sim.minFan          = 10.0f;
        p_cfg.sim.turbSigma       = 0.5f;
        p_cfg.sim.turbLenScale    = 40.0f;
        p_cfg.sim.thermalStrength = 2.0f;
        p_cfg.sim.thermalRadius   = 18.0f;
    }

    // -------------------------
    // WindDict
    // -------------------------
    inline void A20_resetWindDictDefault(ST_A20_WindDict_t & p_dict) {
        memset(&p_dict, 0, sizeof(p_dict));

        for (uint8_t v_i = 0; v_i < EN_A20_WINDPRESET_COUNT; v_i++) {
            A20_resetPresetEntryDefault(p_dict.presets[v_i]);
        }
        for (uint8_t v_i = 0; v_i < EN_A20_WINDSTYLE_COUNT; v_i++) {
            A20_resetStyleEntryDefault(p_dict.styles[v_i]);
        }

        // [B-6] 샘플 기본 1개 (SSOT: A20_Const::DEFAULT_*)
        p_dict.presetCount = 1;
        A40_ComFunc::copyStr2Buffer_safe(p_dict.presets[0].code,
                                         A20_Const::DEFAULT_PRESET_CODE,
                                         sizeof(p_dict.presets[0].code));
        A40_ComFunc::copyStr2Buffer_safe(p_dict.presets[0].name,
                                         A20_Const::DEFAULT_PRESET_NAME,
                                         sizeof(p_dict.presets[0].name));
        p_dict.presets[0].factors.gustFrequency = 45.0f;
        p_dict.presets[0].factors.fanLimit      = 90.0f;

        p_dict.styleCount = 1;
        A40_ComFunc::copyStr2Buffer_safe(p_dict.styles[0].code, A20_Const::DEFAULT_STYLE_CODE, sizeof(p_dict.styles[0].code));
        A40_ComFunc::copyStr2Buffer_safe(p_dict.styles[0].name, A20_Const::DEFAULT_STYLE_NAME, sizeof(p_dict.styles[0].name));
        A20_resetStyleFactorsDefault(p_dict.styles[0].factors);
    }

    // -------------------------
    // Schedules
    // -------------------------
    static inline void A20_resetScheduleItemDefault(ST_A20_ScheduleItem_t & p_s) {
        memset(&p_s, 0, sizeof(p_s));

        p_s.schId = 0;
        p_s.schNo = 0;
        A40_ComFunc::copyStr2Buffer_safe(p_s.name, "", sizeof(p_s.name));
        p_s.enabled   = true;
        p_s.profileId = 0;

        A20_resetSchedulePeriodDefault(p_s.period);
        p_s.ruleOverride = false;
        A20_resetTriggerRuleDefault(p_s.rule);
    }

    inline void A20_resetSchedulesDefault(ST_A20_SchedulesRoot_t & p_cfg) {
        memset(&p_cfg, 0, sizeof(p_cfg));
        p_cfg.count = 0;

        for (uint8_t v_i = 0; v_i < A20_Const::MAX_SCHEDULES; v_i++) {
            A20_resetScheduleItemDefault(p_cfg.items[v_i]);
        }
    }

    // -------------------------
    // UserProfiles
    // -------------------------
    static inline void A20_resetUserProfileItemDefault(ST_A20_UserProfileItem_t & p_up) {
        memset(&p_up, 0, sizeof(p_up));

        p_up.profileId = 0;
        p_up.profileNo = 0;
        A40_ComFunc::copyStr2Buffer_safe(p_up.name, "", sizeof(p_up.name));
        p_up.enabled = true;

        p_up.repeatSegments = true;
        p_up.repeatCount    = 0;

        p_up.segCount = 0;
        for (uint8_t v_i = 0; v_i < A20_Const::MAX_SEGMENTS_PER_PROFILE; v_i++) {
            A20_resetUserProfileSegmentDefault(p_up.segments[v_i]);
        }

        A20_resetTriggerRuleDefault(p_up.rule);
    }

    inline void A20_resetUserProfilesDefault(ST_A20_UserProfilesRoot_t & p_cfg) {
        memset(&p_cfg, 0, sizeof(p_cfg));
        p_cfg.count = 0;

        for (uint8_t v_i = 0; v_i < A20_Const::MAX_USER_PROFILES; v_i++) {
            A20_resetUserProfileItemDefault(p_cfg.items[v_i]);
        }
    }

    // -------------------------
    // NVS Spec
    // -------------------------
    inline void A20_resetNvsSpecDefault(ST_A20_NvsSpecConfig_t & p_cfg) {
        memset(&p_cfg, 0, sizeof(p_cfg));

        A40_ComFunc::copyStr2Buffer_safe(p_cfg.namespaceName, "SNW_RUN", sizeof(p_cfg.namespaceName));
        p_cfg.entryCount = 0;

        auto v_addEntry = [&](const char* p_key, const char* p_type, const char* p_def) {
            if (p_cfg.entryCount >= A20_Const::MAX_NVS_ENTRIES) return;

            ST_A20_NvsEntry_t& v_e = p_cfg.entries[p_cfg.entryCount];
            memset(&v_e, 0, sizeof(v_e));

            A40_ComFunc::copyStr2Buffer_safe(v_e.key, p_key, sizeof(v_e.key));
            A40_ComFunc::copyStr2Buffer_safe(v_e.type, p_type, sizeof(v_e.type));
            A40_ComFunc::copyStr2Buffer_safe(v_e.defaultValue, p_def, sizeof(v_e.defaultValue));

            p_cfg.entryCount++;
        };

        // [0204_019 BL-043 ④] SNW_RUN 실제 17키(N10_NvsManager_0204.h·cfg_nvsSpec_0204.json) 동기화
        v_addEntry("run_mode", "uint8", "0");
        v_addEntry("run_src", "uint8", "0");
        v_addEntry("sched_no", "int16", "-1");
        v_addEntry("uprofile_no", "int16", "-1");
        v_addEntry("ovr_en", "uint8", "0");
        v_addEntry("ovr_mode", "uint8", "0");
        v_addEntry("ovr_fixed", "float", "0.0");
        v_addEntry("ovr_preset", "string", "");
        v_addEntry("ovr_style", "string", "");
        v_addEntry("man_active", "uint8", "0");
        v_addEntry("man_prof", "int16", "0");
        v_addEntry("man_ovr_sch", "uint8", "0");
        v_addEntry("auto_comfort", "uint8", "0");
        v_addEntry("ai_rst_dt", "string", "");
        v_addEntry("ai_a_s", "uint32", "0");
        v_addEntry("ai_t_c", "uint16", "0");
        v_addEntry("ai_cos", "uint32", "0");
    }

    // -------------------------
    // WebPage
    // -------------------------
    inline void A20_resetWebPageDefault(ST_A20_WebPageConfig_t & p_cfg) {
        memset(&p_cfg, 0, sizeof(p_cfg));

        p_cfg.pageCount = 0;
        for (uint8_t v_i = 0; v_i < A20_Const::MAX_PAGES; v_i++) {
            A20_resetPageItemDefault(p_cfg.pages[v_i]);
        }

        p_cfg.reDirectCount = 0;
        for (uint8_t v_i = 0; v_i < A20_Const::MAX_REDIRECTS; v_i++) {
            A20_resetRedirectItemDefault(p_cfg.reDirect[v_i]);
        }

        p_cfg.assetCount = 0;
        for (uint8_t v_i = 0; v_i < A20_Const::MAX_COMMON_ASSETS; v_i++) {
            A20_resetCommonAssetDefault(p_cfg.assets[v_i]);
        }

        if (A20_Const::MAX_PAGES > 0) {
            p_cfg.pageCount = 1;

            ST_A20_PageItem_t& v_p = p_cfg.pages[0];
            A40_ComFunc::copyStr2Buffer_safe(v_p.uri, "/index.html", sizeof(v_p.uri));
            A40_ComFunc::copyStr2Buffer_safe(v_p.path, A20_Const::G_PATH_WEB_INDEX, sizeof(v_p.path));
            A40_ComFunc::copyStr2Buffer_safe(v_p.label, "Smart Nature Wind", sizeof(v_p.label));
            v_p.enable = true;
            v_p.isMain = true;
            v_p.order  = 10;

            v_p.pageAssetCount  = 0;
        }

        auto v_addRedirect = [&](const char* p_from, const char* p_to) {
            if (p_cfg.reDirectCount >= A20_Const::MAX_REDIRECTS) return;
            ST_A20_ReDirectItem_t& v_r = p_cfg.reDirect[p_cfg.reDirectCount++];
            A40_ComFunc::copyStr2Buffer_safe(v_r.uriFrom, p_from, sizeof(v_r.uriFrom));
            A40_ComFunc::copyStr2Buffer_safe(v_r.uriTo, p_to, sizeof(v_r.uriTo));
        };

        v_addRedirect("/", "/index.html");
        v_addRedirect("/home", "/index.html#/home");
        v_addRedirect("/dashboard", "/index.html#/dashboard");
        v_addRedirect("/chart", "/index.html#/chart");
        v_addRedirect("/schedule", "/index.html#/schedule");
        v_addRedirect("/profiles", "/index.html#/profiles");
        v_addRedirect("/sensors", "/index.html#/sensors");
        v_addRedirect("/simulation", "/index.html#/simulation");
        v_addRedirect("/windprofile", "/index.html#/windprofile");
        v_addRedirect("/automation", "/index.html#/automation");
        v_addRedirect("/settings", "/index.html#/settings");
        v_addRedirect("/network", "/index.html#/network");
        v_addRedirect("/logs", "/index.html#/logs");
        v_addRedirect("/diagnostics", "/index.html#/diagnostics");
        v_addRedirect("/firmware", "/index.html#/firmware");
        v_addRedirect("/ai", "/index.html#/ai");
        v_addRedirect("/info", "/index.html#/info");

        // SPA 번들에 모든 자산 통합됨 (assets[]는 빈 배열)
        p_cfg.assetCount = 0;
    }

    // ======================================================
    // 5) Default Reset - Config Root
    // ======================================================
    inline void A20_resetToDefault(ST_A20_ConfigRoot_t & p_root) {
        if (p_root.system) A20_resetSystemDefault(*p_root.system);
        if (p_root.wifi) A20_resetWifiDefault(*p_root.wifi);
        if (p_root.motion) A20_resetMotionDefault(*p_root.motion);
        if (p_root.nvsSpec) A20_resetNvsSpecDefault(*p_root.nvsSpec);
        if (p_root.windDict) A20_resetWindDictDefault(*p_root.windDict);
        if (p_root.schedules) A20_resetSchedulesDefault(*p_root.schedules);
        if (p_root.userProfiles) A20_resetUserProfilesDefault(*p_root.userProfiles);
        if (p_root.webPage) A20_resetWebPageDefault(*p_root.webPage);
    }
