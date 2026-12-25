// =========================================================
// 소스명   : 000.const.js
// 레이어   : Layer 0 (기반) — 어떤 모듈도 참조하지 않음
// 모듈명   : SNW.C (프론트엔드 불변 상수)
// ---------------------------------------------------------
// 기능 요약:
//  - AUTO_CONST(FSM_STATE·FSM_REASON·WIND_PHASE): pio_gzip_0204.py가 C++ 헤더에서 자동 동기화
//  - FSM 상태·사유 메타(아이콘·색·i18n 키), 바람 위상 메타
//  - 사용자 레벨(L1~L4), 프리셋 10종·스타일 5종 코드, 세그먼트 모드, Wi-Fi 모드, 로그 레벨
//  - WS 채널 목록, HTTP 상태, 재적용·디바운스 상수, 프리셋 표시 순서, AutoOff 사유 매핑
// 관련 문서:
//  - STATE §2.1 · STATE §2.2 · API §4.5 · FLOW §11.1
// =========================================================
window.SNW = window.SNW || {};
(function (SNW) {
    'use strict';

    /* __AUTO_SYNC_CONST_START__ */
    // [주의] 아래 AUTO_CONST 블록은 pio_gzip_0204.py에 의해 C++ 헤더에서 자동 동기화됩니다.
    const AUTO_CONST = {
        FSM_STATE: {
            IDLE: 0,
            OVERRIDE: 1,
            PROFILE_RUN: 2,
            SCHEDULE_RUN: 3,
            AUTOOFF_STOPPED: 5,
            TIME_INVALID: 6,
            ENV_PAUSED: 7
        },
        FSM_REASON: {
            NONE: 0,
            OVERRIDE_ACTIVE: 1,
            PROFILE_MODE: 2,
            USER_PROFILE_ACTIVE: 3,
            SCHEDULE_ACTIVE: 4,
            NO_ACTIVE_SCHEDULE: 5,
            NO_SCHEDULES: 6,
            TIME_NOT_VALID: 7,
            MOTION_NO_PRESENCE: 8,
            AUTOOFF_TIMER: 9,
            AUTOOFF_TIME: 10,
            USER_STOP: 11,
            TEMP_LOW_STOP: 12,
            DI_LOW_STOP: 13
        },
        WIND_PHASE: { CALM: 'CALM', NORMAL: 'NORMAL', STRONG: 'STRONG' }
    };
    /* __AUTO_SYNC_CONST_END__ */

    SNW.C = {
        // =====================================================
        // 사용자 레벨 (L1~L4)
        // =====================================================
        LEVEL: {
            L1: 'L1', L2: 'L2', L3: 'L3', L4: 'L4',
            ORDER: ['L1', 'L2', 'L3', 'L4']
        },

        // =====================================================
        // CT10 7-State FSM (STATE §2.1) - 자동 동기화 연동
        // =====================================================
        FSM_STATE: AUTO_CONST.FSM_STATE,
        FSM_STATE_META: {
            0: { code: 'IDLE', icon: '⏸', color: 'gray', labelKey: 'fsm.idle', l1: true },
            1: { code: 'OVERRIDE', icon: '✋', color: 'blue', labelKey: 'fsm.override', l1: true },
            2: { code: 'PROFILE_RUN', icon: '👤', color: 'green', labelKey: 'fsm.profileRun', l1: false },
            3: { code: 'SCHEDULE_RUN', icon: '📅', color: 'cyan', labelKey: 'fsm.scheduleRun', l1: false },
            4: { code: 'RESERVED_4', icon: '⏸', color: 'gray', labelKey: 'fsm.reserved', l1: false },
            5: { code: 'AUTOOFF_STOPPED', icon: '⏹', color: 'orange', labelKey: 'fsm.autoOffStopped', l1: true },
            6: { code: 'TIME_INVALID', icon: '🕐', color: 'red', labelKey: 'fsm.timeInvalid', l1: false },
            7: { code: 'ENV_PAUSED', icon: '⏸', color: 'orange', labelKey: 'fsm.envPaused', l1: true }
        },

        // =====================================================
        // CT10 Reason Code (STATE §2.2 · STATE §7.4.2) - 자동 동기화 연동
        // =====================================================
        FSM_REASON: AUTO_CONST.FSM_REASON,
        // [수정 1] FSM_REASON_META 교체 (라인 67~80 부근)
        FSM_REASON_META: {
            0: { code: 'NONE', labelKey: 'reason.none' },
            1: { code: 'OVERRIDE_ACTIVE', labelKey: 'reason.overrideActive' },
            2: { code: 'PROFILE_MODE', labelKey: 'reason.profileMode' },
            3: { code: 'USER_PROFILE_ACTIVE', labelKey: 'reason.userProfileActive' },
            4: { code: 'SCHEDULE_ACTIVE', labelKey: 'reason.scheduleActive' },
            5: { code: 'NO_ACTIVE_SCHEDULE', labelKey: 'reason.noActiveSchedule' },
            6: { code: 'NO_SCHEDULES', labelKey: 'reason.noSchedules' },
            7: { code: 'TIME_NOT_VALID', labelKey: 'reason.timeNotValid' },
            8: { code: 'MOTION_NO_PRESENCE', labelKey: 'reason.motionNoPresence' },
            9: { code: 'AUTOOFF_TIMER', labelKey: 'reason.autoOffTimer' },
            10: { code: 'AUTOOFF_TIME', labelKey: 'reason.autoOffTime' },
            11: { code: 'USER_STOP', labelKey: 'reason.userStop' },
            12: { code: 'TEMP_LOW_STOP', labelKey: 'reason.tempLowStop' },
            13: { code: 'DI_LOW_STOP', labelKey: 'reason.diLowStop' }
        },

        // =====================================================
        // S10 Wind Phase - 자동 동기화 연동
        // =====================================================
        WIND_PHASE: AUTO_CONST.WIND_PHASE,
        WIND_PHASE_META: {
            CALM: { icon: '🍃', color: 'gray', labelKey: 'phase.calm' },
            NORMAL: { icon: '🟢', color: 'green', labelKey: 'phase.normal' },
            STRONG: { icon: '🌪', color: 'orange', labelKey: 'phase.strong' }
        },

        // =====================================================
        // Preset 코드 (10종, SPEC §4.9 windDict)
        // =====================================================
        PRESET_CODE: {
            OCEAN: 'OCEAN', COUNTRY_BREEZE: 'COUNTRY_BREEZE',
            MEDITERRANEAN: 'MEDITERRANEAN', MOUNTAIN: 'MOUNTAIN',
            PLAINS: 'PLAINS', HARBOR_BREEZE: 'HARBOR_BREEZE',
            FOREST_CANOPY: 'FOREST_CANOPY', URBAN_SUNSET: 'URBAN_SUNSET',
            TROPICAL_RAIN: 'TROPICAL_RAIN', DESERT_NIGHT: 'DESERT_NIGHT'
        },

        // =====================================================
        // Style 코드 (5종, SPEC §4.9 windDict)
        // =====================================================
        STYLE_CODE: {
            BALANCE: 'BALANCE', ACTIVE: 'ACTIVE', FOCUS: 'FOCUS',
            RELAX: 'RELAX', SLEEP: 'SLEEP'
        },

        // =====================================================
        // Segment Mode
        // =====================================================
        SEG_MODE: { PRESET: 'PRESET', FIXED: 'FIXED' },

        // =====================================================
        // Wi-Fi 모드
        // =====================================================
        WIFI_MODE: { AP: 0, STA: 1, AP_STA: 2 },
        WIFI_MODE_LABEL: { 0: 'AP', 1: 'STA', 2: 'AP+STA' },

        // =====================================================
        // 로그 레벨 (D10_Logger 매핑)
        // =====================================================
        LOG_LEVEL: { NONE: 0, ERROR: 1, WARN: 2, INFO: 3, DEBUG: 4 },
        LOG_LEVEL_META: {
            0: { code: 'NONE', color: 'gray', labelKey: 'log.none' },
            1: { code: 'ERROR', color: 'red', labelKey: 'log.error' },
            2: { code: 'WARN', color: 'yellow', labelKey: 'log.warn' },
            3: { code: 'INFO', color: 'green', labelKey: 'log.info' },
            4: { code: 'DEBUG', color: 'cyan', labelKey: 'log.debug' }
        },

        // =====================================================
        // WS 채널 (5종, SPEC §5)
        // =====================================================
        WS_CHANNEL: ['state', 'metrics', 'chart', 'summary', 'log'],

        // =====================================================
        // HTTP 상태 코드
        // =====================================================
        HTTP: {
            OK: 200, CREATED: 201, ACCEPTED: 202, NO_CONTENT: 204,
            BAD_REQUEST: 400, UNAUTHORIZED: 401, FORBIDDEN: 403,
            NOT_FOUND: 404, CONFLICT: 409, TOO_LARGE: 413,
            TIMEOUT: 408, SERVER_ERROR: 500, BAD_GATEWAY: 502,
            UNAVAILABLE: 503, GATEWAY_TIMEOUT: 504
        },

        // =====================================================
        // Reload 폴링 상수
        // =====================================================
        RELOAD: {
            POLL_INTERVAL_MS: 300,
            POLL_TIMEOUT_MS: 5000
        },

        // =====================================================
        // 디바운스 기본
        // =====================================================
        DEBOUNCE_MS: {
            SLIDER: 300,
            SEARCH: 250,
            RESIZE: 150
        },

        // =====================================================
        // 프리셋 그리드 순서 (매뉴얼 §7 정합)
        // =====================================================
        PRESET_DISPLAY_ORDER: [
            'COUNTRY_BREEZE', 'MEDITERRANEAN', 'OCEAN', 'MOUNTAIN', 'PLAINS',
            'HARBOR_BREEZE', 'FOREST_CANOPY', 'URBAN_SUNSET', 'TROPICAL_RAIN', 'DESERT_NIGHT'
        ],

        // =====================================================
        // AutoOff reason 라벨 매핑 (11=USER_STOP은 정상 사용자 정지이므로 의도적 제외)
        // =====================================================
        AUTOOFF_REASON_MAP: {
            9: 'autoOff.timer',
            10: 'autoOff.time',
            12: 'autoOff.temp',
            13: 'autoOff.di'
        }

    };

})(window.SNW);
