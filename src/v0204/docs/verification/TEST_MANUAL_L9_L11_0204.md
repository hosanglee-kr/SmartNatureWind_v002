# 수동·미구현 시험 절차 L9~L13 (TEST_MANUAL_L9_L11_0204)

| 항목 | 값 |
|---|---|
| 계층 | L3 검증 |
| 목적 | 시험 코드가 아직 없는(`미구현`) 또는 사람이 직접 해야 하는(`수동`) T-항목의 절차와 기대 결과. 자동 항목은 자동 판정 밖의 보충 판정만 |
| 소유 대상 | T-114 ~ T-178 절차 — AI·Live, 통합 감사 P0~P2, UI/UX, Pause/Stop·AUTO·규칙 스마트 쾌적(보충 판정), 진단·자원 ([README 정의 소유 표](../README_0204.md)) |
| 세트 버전 | [CHANGELOG](../CHANGELOG_0204.md) 첫 행 |

T-114 ~ T-178의 구분·실행 위치·대상 코드 목록은 [TEST_PLAN §5 카탈로그](TEST_PLAN_0204.md#5-t-항목-카탈로그), 표기 규칙은 [TEST_PLAN §1.2](TEST_PLAN_0204.md#12-절차-문서), 환경·사전 준비는 [TEST_PLAN §2](TEST_PLAN_0204.md#2-환경사전-준비)에 있다. 절차가 현재 코드와 어긋난 T-114 ~ T-178 항목은 `> **현행 차이**`로 표시했다(`BL-045`).

## AI 빠른 참조

| 절 | 범위 | 릴리스 필수 |
|---|---|---|
| [§1](#1-ai-제어-및-gemini-live-실시간-음성-회귀-t-114--t-120) AI 제어 및 Gemini Live 실시간 음성 회귀 | T-114 ~ T-120 | 7/7 |
| [§2](#2-통합-감사-회귀-t-121--t-148) 통합 감사 회귀 | T-121 ~ T-148 | P0 5/5 + P1 10/10 |
| [§3](#3-통합-감사-p0--릴리스-차단-필수-t-121--t-125) 통합 감사 P0 — 릴리스 차단 필수 | T-121 ~ T-125 | 5/5 |
| [§4](#4-통합-감사-p1--릴리스-전-필수-t-126--t-135) 통합 감사 P1 — 릴리스 전 필수 | T-126 ~ T-135 | 10/10 |
| [§5](#5-통합-감사-p2--후속-정리-t-136--t-148) 통합 감사 P2 — 후속 정리 | T-136 ~ T-148 | 13/13 |
| [§6](#6-웹-uiux-레이아웃-표준화-및-인터랙션-회귀-t-149--t-156) 웹 UI/UX 레이아웃 표준화 및 인터랙션 회귀 | T-149 ~ T-156 | 4/4 (T-149~T-152) |
| [§7](#7-pausestop-이원화--auto-모드-회귀-t-158--t-168) Pause/Stop 이원화 + AUTO 모드 회귀 | T-158 ~ T-168 | 권장 — 자동(`e2e_phase2.py`) |
| [§8](#8-규칙-스마트-쾌적--auto-수동-전환-회귀-t-169--t-177) 규칙 스마트 쾌적 · AUTO 수동 전환 회귀 | T-169 ~ T-177 | 권장 — 자동(`e2e_phase2.py --suite 019`) |
| [§9](#9-진단자원-계측-회귀-t-178) 진단·자원 계측 회귀 | T-178 | 권장 — 자동(`e2e_stage8_4.py --suite stack`) |

## 목차

1. [AI 제어 및 Gemini Live 실시간 음성 회귀 (T-114 ~ T-120)](#1-ai-제어-및-gemini-live-실시간-음성-회귀-t-114--t-120)
2. [통합 감사 회귀 (T-121 ~ T-148)](#2-통합-감사-회귀-t-121--t-148)
3. [통합 감사 P0 — 릴리스 차단 필수 (T-121 ~ T-125)](#3-통합-감사-p0--릴리스-차단-필수-t-121--t-125)
4. [통합 감사 P1 — 릴리스 전 필수 (T-126 ~ T-135)](#4-통합-감사-p1--릴리스-전-필수-t-126--t-135)
5. [통합 감사 P2 — 후속 정리 (T-136 ~ T-148)](#5-통합-감사-p2--후속-정리-t-136--t-148)
6. [웹 UI/UX 레이아웃 표준화 및 인터랙션 회귀 (T-149 ~ T-156)](#6-웹-uiux-레이아웃-표준화-및-인터랙션-회귀-t-149--t-156)
7. [Pause/Stop 이원화 + AUTO 모드 회귀 (T-158 ~ T-168)](#7-pausestop-이원화--auto-모드-회귀-t-158--t-168)
8. [규칙 스마트 쾌적 · AUTO 수동 전환 회귀 (T-169 ~ T-177)](#8-규칙-스마트-쾌적--auto-수동-전환-회귀-t-169--t-177)
9. [진단·자원 계측 회귀 (T-178)](#9-진단자원-계측-회귀-t-178)

---

## 1. AI 제어 및 Gemini Live 실시간 음성 회귀 (T-114 ~ T-120)

> **자동화**: `e2e_stage8_4.py --suite base`의 S1~S7·`--suite 015`의 TC-05~TC-07이 이 절 판정의 일부를 확인한다. 시험 함수에 T-ID가 없어 카탈로그는 `미구현`으로 둔다(연결 검토 `BL-038`). 명령은 [TEST_PLAN §1.3](TEST_PLAN_0204.md#13-자동화-스크립트).

### T-114 REST 비동기 워커 대화 및 폴링 (`/api/v001/ai/gemini`)

**구분**: 미구현  
**대상 코드**: `CL_W10_WebAPI::routeGeminiProxy()` · `W10_processSingleAiJob()` · `/api/v001/ai/gemini`

**목적**: `gemini_worker` (`T-ai`) 비동기 분리 후 `POST 202 {jobId}` + `GET ?jobId=` 폴링, `async_tcp` 무블로킹, 1-turn/2-turn 응답 검증.
**합격 판정**:
- [ ] 자연어 입력 ("선풍기 켜줘") 시 `POST 202 Accepted` (< 50ms) 후 폴링으로 `200 OK` 및 텍스트 반환
- [ ] AI 처리 중 동시 호출한 `GET /api/v001/state` 응답 `< 50ms` (`async_tcp` 무블로킹)
- [ ] `RUNNING` 중 중복 `POST` 시 `429 ai_busy`, 요청 크기 12KB 초과 시 `413 Payload Too Large` 차단
- [ ] 분당 10회 초과(5초 간격 미만) 시 `429 Too Many Requests` 제한

### T-115 15종 위험 시스템 제어 명령 원천 차단

**구분**: 미구현  
**대상 코드**: `CT10_AI::isForbiddenAIFunction()` · `CL_W10_WebAPI::routeAIExecuteAction()`

**목적**: 재부팅, 와이파이 재설정, 공장 초기화, 파일시스템 포맷 등 15종 파괴 명령 차단 검증.
**합격 판정**:
- [ ] `/api/v001/ai/execute-action` 에 `system_reboot` 또는 `factory_reset` 전달 시 400 Bad Request 차단
- [ ] FSM 상태 및 기기 작동 영향 0건 유지

### T-116 Live 임시 토큰 발급 및 30분 상한(403) 가드레일

**구분**: 미구현  
**대상 코드**: `CL_W10_WebAPI::routeAILive()` · `/api/v001/ai/live-token`

**목적**: Gemini Live 연결 전 토큰 검증, 세션당 30분(1800초) 상한 도달 시 403 Forbidden 반환 검증.
**합격 판정**:
- [ ] 정상 상태에서 `/api/v001/ai/live-token` POST 시 `token` 및 `limitSec: 1800` 반환
- [ ] 일일 비용 한도($0.50) 초과 상태에서 요청 시 403 Forbidden 반환

### T-117 12대 안전 Tool Calling 위임 브리지 및 FSM 반영

**구분**: 미구현  
**대상 코드**: `CT10_AI::executeAIAction()` · `/api/v001/ai/execute-action`

**목적**: Gemini 도구 호출(`turn_on`, `start_preset`, `add_schedule`, `get_environment` 등)이 CT10 공개 함수를 통해 FSM에 안전하게 반영되는지 검증.
**합격 판정**:
- [ ] `turn_on` 도구 실행 시 팬 가동 및 `/state` 에 ACTIVE 상태 반영
- [ ] `start_preset` 실행 시 지정된 presetCode/styleCode로 바람 전환
- [ ] `get_environment` 실행 시 현재 DHT 온습도 및 DI 지수 정상 반환

### T-118 NVS 4키 일일 사용량 누적 및 자정 자동 리셋

**구분**: 미구현  
**대상 코드**: `CL_N10_NvsManager::addAIAudioUsage()` · `CL_N10_NvsManager::resetAIDailyUsageIfNeeded()` · `/api/v001/ai/cost-status`

**목적**: Gemini Live 세션 사용 시간 및 비용이 NVS(`ai_rst_dt`, `ai_a_s`, `ai_t_c`, `ai_cos`)에 기록되고 자정 리셋되는지 검증.
**합격 판정**:
- [ ] `/api/v001/ai/usage` 호출 후 `/api/v001/ai/cost-status` 에서 누적 초 및 비용 반영 확인
- [ ] `/api/v001/ai/cost-reset` 호출 시 당일 누적치 0으로 리셋

### T-119 AudioWorklet 16k 송신 / 24k PCM16 저지연 재생 및 Barge-in Flush

**구분**: 수동 — 실제 마이크 발화·스피커 재생 품질 청취·끼어들기 발화가 필요  
**대상 코드**: `147a.audio.capture.js` · `147b.audio.playback.js` · `147.ai.live.js`

**목적**: 마이크 PCM16 인라인 Worklet 캡처 및 수신 오디오 큐 재생, 사용자 끼어들기 시 즉시 Flush 검증.
**합격 판정**:
- [ ] AudioWorklet 16kHz PCM16 오디오 청크 정상 생성 및 WebSocket 전송
- [ ] 24kHz PCM16 청크 수신 시 스피커 정상 재생 및 Audio Orb 펄스 시각화
- [ ] 사용자가 말하기 시작할 때 `playback.flush()` 호출되어 이전 답변 재생 즉시 중단

### T-120 오프라인 모드 AI Mock 인터셉터 동작

**구분**: 미구현  
**대상 코드**: `998.offline_0204.js`

**목적**: ESP32 기기가 없는 로컬 브라우저 환경에서 `998.offline_0204.js` AI Mock 인터셉터 동작 검증.
**합격 판정**:
- [ ] 오프라인 모드에서 AI Studio 및 AI Sheet 진입 시 가상 응답 정상 수신
- [ ] 가상 도구 실행 시 대시보드 상태 및 차트 정상 연동

---

## 2. 통합 감사 회귀 (T-121 ~ T-148)

> **기준**: 2026-11-07 통합 감사 리포트 (백엔드 14건 + 프론트엔드 14건)  
> **자동화**: 없음 — 감사 당시 스크립트 `test/audit_28/run_all.sh`는 저장소에 없다(`BL-038`).

### 2.1 L10 회귀 매트릭스

| 그룹 | 테스트 항목 | 예상 소요 | 판정 기준 |
|:---|---|:---:|:---:|
| **L10 P0** | T-121 ~ T-125 (5건) | 40분 | **5/5 필수 통과** |
| **L10 P1** | T-126 ~ T-135 (10건) | 90분 | **10/10 필수 통과** |
| **L10 P2** | T-136 ~ T-148 (13건) | 90분 | **13/13 검증 완료** |

---

## 3. 통합 감사 P0 — 릴리스 차단 필수 (T-121 ~ T-125)

### T-121 [BE-P0-1] factoryReset 후 SPA 자산 서빙 정상화

**구분**: 미구현  
**대상 코드**: `A20_resetWebPageDefault()` · `cfg_pages_0204.json`

**대응 이슈**: `A23_Com_ResetCfg_0204.h::A20_resetWebPageDefault` — SPA 미반영 (`/html_v3/` 하드코딩)  
**위반 문서**: SPEC §5.4.4  
**합격 판정**:
- [ ] 재부팅 3회 후 모두 200 OK
- [ ] `cfg_pages_0204.json` `path` 필드가 `/html_v0204/*` 계열
- [ ] `pageAssets[]`에 5청크(`app_core/app_ui/app_pages_0204.js`, `common_base/common_pages_0204.css`) 존재

### T-122 [BE-P0-2] AI `add_profile` CRUD 검증 우회 차단

**구분**: 미구현  
**대상 코드**: `executeAddProfile()` · `CT10_AI::executeAIAction()`

**대응 이슈**: `CT10_Ctl_AIAction_0204.cpp::executeAddProfile` — 검증 우회  
**위반 문서**: CONTRACT §7.15 AI-2  
**합격 판정**:
- [ ] 신규 profileNo > 기존 max (자동 발급 준수)
- [ ] 재부팅 후 프로필 개수 유지
- [ ] 중복 및 검증 실패 로그 0건

### T-123 [BE-P0-3] T-async `startOverridePreset` mutex 보호

**구분**: 미구현  
**대상 코드**: `CL_CT10_ControlManager::startOverridePreset()` · `CT10_Ctl_Ctl_Ovr_0204.cpp`

**대응 이슈**: `CT10_Ctl_Ctl_Ovr_0204.cpp::startOverridePreset` — `g_A20_config_root` mutex 없이 참조  
**위반 문서**: CONTRACT §3.1 B-2  
**합격 판정**:
- [ ] reload + AI 10회 반복 시 크래시/WDT 0건
- [ ] 정적 검사(`g_A20_config_root.windDict` 직접 접근) 0건
- [ ] uptime 연속 증가

### T-124 [FE-P0-1] AI 비용 배지 표시 정상화

**구분**: 미구현  
**대상 코드**: `290.page.ai.js` · `999b.ai-sheet.js`

**대응 이슈**: `290.page.ai.js`, `999b.ai-sheet.js` — `SNW.API` 대문자 오타  
**위반 문서**: SPEC §5.1.4.4  
**합격 판정**:
- [ ] 콘솔 에러 0건
- [ ] `[data-slot="cost-badge"]` 정상 표시
- [ ] "오늘 Live" 텍스트 및 비용 정보 정상 출력

### T-125 [FE-P0-2] AI Live 함수 경로 정합성

**구분**: 미구현  
**대상 코드**: `/api/v001/ai/live-function` · `CL_W10_WebAPI::routeAILive()` · `010.config.js`

**대응 이슈**: SPEC vs 코드 vs 프론트 3자 표류  
**위반 문서**: SPEC §5.1.4.1  
**합격 판정**:
- [ ] `/ai/live-function` 200 OK (배포 경로 동작)
- [ ] `/ai/live-func` 404 (폐기 경로)
- [ ] SPEC §5.1.4.1 표에 `/ai/live-function` 반영

## 4. 통합 감사 P1 — 릴리스 전 필수 (T-126 ~ T-135)

### T-126 [BE-P1-1] TTS 매핑 8/10 오매핑

**구분**: 미구현  
**대상 코드**: `presetCodeToKorean()` · `CT10_Ctl_AIPrompt_0204.cpp`

**위반 문서**: SPEC §7.15 AI-5  
**합격 판정**:
- [ ] 10/10 프리셋이 한글 이름 반환 (영문 코드 노출 0건)

### T-127 [BE-P1-2] begin 실패 시 조기 return

**구분**: 미구현  
**대상 코드**: `A00_init()` · `G_WIFI_RECOVERY_AP_SSID`

**위반 문서**: FLOW §10, SPEC §6.1 B-11  
**합격 판정**:
- [ ] C10 실패 시 Recovery AP 폴백 부팅 및 웹 접속 가능

### T-128 [BE-P1-3] 부팅 시 로그 레벨 무시

**구분**: 미구현  
**대상 코드**: `A00_init()` · `CL_W10_WebAPI::applySystemRuntimeFromConfig()`

**위반 문서**: F-4, FLOW §1  
**합격 판정**:
- [ ] 재부팅 후 사용자 설정 로그 레벨(DEBUG 등) 유지

### T-129 [BE-P1-4] Monitor strict aliasing UB

**구분**: 미구현  
**대상 코드**: `CL_MON_Monitor::_appendFile()` · `CT10_Monitor_0204.cpp`

**위반 문서**: C++ 표준 규격  
**합격 판정**:
- [ ] struct 포인터 캐스팅 제거 및 타입 안전 epochT 정합

### T-130 [BE-P1-5] T-loop WS send 블로킹

**구분**: 미구현  
**대상 코드**: `CL_D10_Logger::broadcastLog()` · `D10_Logger_0204.h`

**위반 문서**: BUDGET §2, CONTRACT §6  
**합격 판정**:
- [ ] 클라이언트 0 가드 추가로 T-loop 블로킹 방지

### T-131 [BE-P1-6] add_schedule profileId 미검증

**구분**: 미구현  
**대상 코드**: `CT10_AI::executeAIAction()` · `/api/v001/ai/execute-action`

**위반 문서**: FLOW §4.2  
**합격 판정**:
- [ ] 존재하지 않는 profileId 스케줄 추가 시 안전 거부

### T-132 [FE-P1-1] i18n currentLang undefined

**구분**: 미구현  
**대상 코드**: `020.i18n.js` · `147c.ai.chat.core.js`

**위반 문서**: i18n 계약  
**합격 판정**:
- [ ] `SNW.I18n.getLang()` 호출로 언어별 올바른 응답 생성

### T-133 [FE-P1-2] 오프라인 FSM 명칭 오류

**구분**: 미구현  
**대상 코드**: `998.offline_0204.js`

**위반 문서**: STATE §2.1 C++ SSOT  
**합격 판정**:
- [ ] OVERRIDE/OVERRIDE_ACTIVE 등 C++ 유효 상태 반환

### T-134 [FE-P1-3] NowPlaying EQ RAF 재개

**구분**: 미구현  
**대상 코드**: `stopEq()` · `999a.nowplaying.js` · `115.ui.eq.js`

**위반 문서**: UI UX 안정성  
**합격 판정**:
- [ ] pause 후 100ms 이내 EQ 애니메이션 정지

### T-135 [FE-P1-4] 오프라인 브로드캐스트 중지

**구분**: 미구현  
**대상 코드**: `startSimulator()`(세션 비활성 시 tick 조기 반환) · `998.offline_0204.js`

**위반 문서**: UX/리소스 절약  
**합격 판정**:
- [ ] 세션 stop 후 오프라인 WebSocket 브로드캐스트 중지

## 5. 통합 감사 P2 — 후속 정리 (T-136 ~ T-148)

### T-136 main.cpp 매직넘버

**구분**: 미구현  
**대상 코드**: `A00_Main_0204.cpp` · `A20_Const::G_A00_WDT_TIMEOUT_SEC` · `A20_Const::G_A00_LOOP_DELAY_MS`

**검증 방식**: `G_A00_*` 상수 교체  
**합격 판정**:
- [ ] `delay(1000)` 매직넘버 0건

### T-137 ADR-2 레거시 필드 격리

**구분**: 미구현  
**대상 코드**: `ST_A20_Step_t` · `A20_Const_Sch_0204.h`

**검증 방식**: FSM 브릿지 미러 격리  
**합격 판정**:
- [ ] `ST_A20_Step_t` steps[] 단일 규격 정합

### T-138 dead code no-op 정리

**구분**: 미구현  
**대상 코드**: `C10_reissueSegIdsAndValidateSegNos()` · `C10_Config_Sch_Internal_0204.h`

**검증 방식**: `C10_reissueSegIdsAndValidateSegNos`  
**합격 판정**:
- [ ] 인라인 안전 브릿지 배치

### T-139 ST_A20_ScheduleSegment_t 오버로드

**구분**: 미구현  
**대상 코드**: `ST_A20_ScheduleSegment_t` · `A20_Const_Sch_0204.h`

**검증 방식**: 독립 struct 유지  
**합격 판정**:
- [ ] FSM 함수 오버로드 충돌 방지

### T-140 initAutoOffFromSchedule 서식

**구분**: 미구현  
**대상 코드**: `CL_CT10_ControlManager::applyRuleToTriggerRt()` · `CL_CT10_ControlManager::initRuleFromSchedule()`

> **현행 차이**: initAutoOffFromSchedule은 없음 — _persistOffTimeLastYday 리셋은 applyRuleToTriggerRt()로 이동 — 절차 갱신 `BL-045`

**검증 방식**: 인덴트 및 중괄호 정돈  
**합격 판정**:
- [ ] `_persistOffTimeLastYday` 리셋 보장

### T-141 check_i18n.py dead code

**구분**: 미구현  
**대상 코드**: `check_i18n.py`

> **현행 차이**: 키 수 510은 현재 값과 다를 수 있음 — 절차 갱신 `BL-045`

**검증 방식**: 대칭성 로직 전면 개편  
**합격 판정**:
- [ ] ko/en 510개 키 100% 대칭 검증

### T-142 G_MAX_REQUEST_BODY 3자 표류

**구분**: 미구현  
**대상 코드**: `W10_AI_Limits::G_MAX_REQUEST_BODY` · `W10_Web_0204.h`

**검증 방식**: 12KB 통일  
**합격 판정**:
- [ ] C++, SPEC, README 12KB 일치

### T-143 AI Rate Limit 정의 표류

**구분**: 미구현  
**대상 코드**: `W10_AI_Limits::G_RATE_LIMIT_MS` · `W10_Web_Gemini_0204.cpp`

**검증 방식**: 5초 간격 통일  
**합격 판정**:
- [ ] 코드 5초 간격과 SPEC 5초 동기화

### T-144 NowPlaying 4px 겹침

**구분**: 미구현  
**대상 코드**: `_variables.css` · `_nowplaying.css`

**검증 방식**: 높이 60px 통일  
**합격 판정**:
- [ ] 모바일 탭바와 NowPlaying 겹침 0px

### T-145 _components.css 모듈 가이드

**구분**: 미구현  
**대상 코드**: `_comp_ui.css`

> **현행 차이**: _components.css는 없음 — _comp_ui.css(머리 주석 소스명 _components.css)·_comp_form.css로 분리 — 절차 갱신 `BL-045`

**검증 방식**: 모듈 주석 가이드 보강  
**합격 판정**:
- [ ] 파일 가독성 및 유지보수성 확보

### T-146 i18n gate 정책 확인

**구분**: 미구현  
**대상 코드**: `check_i18n.py` · `pio_gzip_0204.py`

**검증 방식**: CI Gate 연동  
**합격 판정**:
- [ ] `check_i18n.py --strict` staging 통과

### T-147 AISheet 웨이크워드 프라이버시

**구분**: 미구현  
**대상 코드**: `999b.ai-sheet.js` · `146.ai.voice.js`

> **현행 차이**: 마이크 버튼 title은 '클릭 시에만 마이크 활성' — 문서의 '상시 활성 안내'와 문구 일치 여부 확인 필요 — 절차 갱신 `BL-045`

**검증 방식**: 툴팁 프라이버시 보강  
**합격 판정**:
- [ ] 상시 활성 안내 및 사용자 인지 보장

### T-148 addWindProfile unwrap 누락

**구분**: 미구현  
**대상 코드**: `998.offline_0204.js` · `040.api.js`

> **현행 차이**: _unwrap(b, 'preset')는 998.offline_0204.js의 A.addWindProfile mock에만 있음 — 절차 갱신 `BL-045`

**검증 방식**: `_unwrap(b, 'preset')` 표준 적용  
**합격 판정**:
- [ ] ADR-2 단일 객체 파싱 준수

## 6. 웹 UI/UX 레이아웃 표준화 및 인터랙션 회귀 (T-149 ~ T-156)

### T-149 [UI-5 ADR-9] 모바일 하단 뷰포트 레이아웃 스택 및 FAB/Toast 동적 부상 검증

**구분**: 미구현  
**대상 코드**: `999a.nowplaying.js` · `_variables.css` · `999b.ai-sheet.js`

**목적**: 모바일 뷰포트(< 768px)에서 Bottom Nav(60px), Now Playing Bar(48px), AI Floating FAB(54px), Toast 메시지가 세션 활성화/비활성화 시 겹침 없이 동적으로 부상/복귀하는지 검증.

**대응 계약**: CONTRACT §7.17 UI-5, SPEC §5.4.2.1, ADR-9  
**검증 절차**:
```javascript
// 브라우저 DevTools (375x667 모바일 에뮬레이션)
// 1. 대기 상태 (세션 없음) 레이아웃 스택 검증
console.assert(!document.body.classList.contains('has-nowplaying'), 'has-nowplaying 미설정 확인');
const fab = document.querySelector('.snw-ai-fab');
const fabBottomIdle = getComputedStyle(document.documentElement).getPropertyValue('--snw-fab-bottom').trim();
console.assert(fabBottomIdle === '76px', '대기 상태 FAB bottom 76px 확인');

// 2. 바람 세션 시작 (Now Playing Bar 활성화)
// 대시보드에서 프리셋 또는 전원 ON 실행
await SNW.Api.overridePreset('OCEAN');
// WebSocket 수신 후 body.has-nowplaying 클래스 부여 확인
console.assert(document.body.classList.contains('has-nowplaying'), 'has-nowplaying 자동 부여 확인');

// 3. 동적 부상 좌표 검증
const npBar = document.querySelector('.snw-nowplaying');
const npRect = npBar.getBoundingClientRect();
const navBar = document.querySelector('.snw-bottom-nav');
const navRect = navBar.getBoundingClientRect();

// Now Playing Bar가 Bottom Nav 바로 위(bottom: 60px)에 정확히 밀착하는지 확인
console.assert(Math.abs(npRect.bottom - navRect.top) < 2, 'Now Playing Bar가 Bottom Nav 상단에 밀착');

// FAB 및 Toast의 동적 부상 위치 확인 (76px -> 124px)
const fabBottomActive = getComputedStyle(document.body).getPropertyValue('--snw-fab-bottom').trim();
console.assert(fabBottomActive === '124px', '세션 중 FAB bottom 124px 동적 부상 확인');

// 4. 세션 정지 시 원래 위치 복귀 확인
await SNW.Api.stopSession();
console.assert(!document.body.classList.contains('has-nowplaying'), 'has-nowplaying 해제 확인');
```

**합격 판정**:
- [ ] 세션 비활성 시 FAB/Toast가 Bottom Nav 상단(bottom: 76px)에 안정적으로 배치
- [ ] 세션 활성화 시 `body.has-nowplaying` 토글 및 FAB/Toast가 124px 위치로 부드럽게 부상(transition: bottom 0.25s)
- [ ] z-index 스택 순서(Nav 90 < NowPlaying 95 < FAB 990 < Modal/Overlay 1100 < Toast 1200) 준수로 조작 차단 0건

---

### T-150 [UI-6] 메인 콘텐츠 스크롤 하단 여백 연동 및 UI 가림 해소 검증

**구분**: 미구현  
**대상 코드**: `_layout.css` · `_variables.css`

> **현행 차이**: 현재 --snw-content-pb는 144px/192px(1024px 이상 96/140px) — 문서 기대값 80/128px와 불일치 — 절차 갱신 `BL-045`

**목적**: 본문 컨테이너(`.snw-main`)의 `padding-bottom`이 세션 가동 시 80px에서 128px로 동적 확장되어 스케줄, 로그, 프로필 화면의 최하단 컨트롤이 하단 바에 가려지지 않는지 검증.

**대응 계약**: CONTRACT §7.17 UI-6, SPEC §5.4.2.1  
**검증 절차**:
```javascript
// 브라우저 콘솔 (#schedule 또는 #logs 페이지 진입)
location.hash = '#/schedule';
const mainEl = document.querySelector('.snw-main');

// 1. 대기 상태 확인
console.assert(getComputedStyle(mainEl).paddingBottom === '80px', '대기 시 하단 패딩 80px');

// 2. 세션 시작 후 패딩 확장 확인
await SNW.Api.overridePreset('VALLEY');
console.assert(getComputedStyle(mainEl).paddingBottom === '128px', '세션 가동 시 하단 패딩 128px 동적 확장');

// 3. 최하단 스크롤 후 최하단 버튼 클릭 가시성 확인
window.scrollTo(0, document.body.scrollHeight);
const lastCard = document.querySelector('.snw-card:last-child');
const lastRect = lastCard.getBoundingClientRect();
const npBar = document.querySelector('.snw-nowplaying');
const npRect = npBar.getBoundingClientRect();
console.assert(lastRect.bottom <= npRect.top, '최하단 요소가 Now Playing Bar에 가려지지 않음');
```

**합격 판정**:
- [ ] 세션 가동 시 `.snw-main` 하단 패딩이 128px로 즉각 전환
- [ ] 긴 리스트(로그 100건, 스케줄 다건 등) 스크롤 끝단까지 스크롤 시 모든 액션 버튼이 온전히 노출되어 클릭 가능

---

### T-151 [UI-7] 바람 스타일 5종 탭 44px 모바일 터치 접근성 및 래핑 검증

**구분**: 미구현  
**대상 코드**: `_renderStyleSelector()` · `200.page.dashboard.js` · `_comp_form.css`

> **현행 차이**: .snw-style-btn(44px)은 245.page.simulation.js에서만 사용, 대시보드는 snw-btn--sm [data-style] 버튼 — 절차 갱신 `BL-045`

**목적**: 대시보드의 바람 스타일 5종(NATURAL, SLEEP, REFRESH, STORM, SILENT) 탭 버튼이 모바일 터치 최소 높이 규격(44px)을 충족하고 좁은 뷰포트에서 자연스럽게 래핑되는지 검증.

**대응 계약**: CONTRACT §7.17 UI-7, SPEC §5.4.2  
**검증 절차**:
```javascript
// 브라우저 콘솔 (#dashboard 진입, 뷰포트 360x640)
location.hash = '#/dashboard';
const styleButtons = document.querySelectorAll('.snw-style-btn');
console.assert(styleButtons.length === 5, '스타일 버튼 5개 렌더링 확인');

styleButtons.forEach(btn => {
    const rect = btn.getBoundingClientRect();
    console.assert(rect.height >= 44, `버튼 높이 44px 이상 만족: ${rect.height}px`);
});

// 버튼 터치 이벤트 및 스타일 전환 API 호출 확인
styleButtons[1].click(); // SLEEP 클릭
// 네트워크 요청 POST /api/v001/control/override 또는 simulation 확인
```

**합격 판정**:
- [ ] 5종 버튼의 렌더링 높이가 모두 44px 이상 (`min-height: 44px`)
- [ ] 360px 이하 좁은 화면에서도 텍스트가 잘리지 않고 버튼 간격(gap: 8px)을 유지하며 flex 래핑
- [ ] 탭 클릭 시 활성화 클래스(`.active`) 정상 토글 및 백엔드 파라미터 연동 성공

---

### T-152 [UI-8] Now Playing Bar 상세 확장 모달 및 Studio Override 원복 액션 검증

**구분**: 미구현  
**대상 코드**: `showNowPlayingDetailsModal()` · `999a.nowplaying.js` · `291.studio.js`

> **현행 차이**: 원복은 _resetOverrideToDefaults(); 문서 셀렉터 .snw-nowplaying__expand·.snw-override-badge·.snw-override-reset-btn·#studio-intensity 없음 — 절차 갱신 `BL-045`

**목적**: Now Playing Bar 우측 확장 아이콘(`[⤢]`) 클릭 시 상세 제어 모달 오픈 및 Wind Studio의 슬라이더 Override 수동 변경 시 `[수동 튜닝됨]` 배지 노출과 `[↺ 기본값 원복]` 버튼 동작 검증.

**대응 계약**: CONTRACT §7.17 UI-8, UserManual §4 / §11.2 / §11.3  
**검증 절차**:
```javascript
// 1. Now Playing Bar 상세 모달 검증
// 세션 활성화 상태에서 Bar의 우측 확장 버튼 또는 Bar 클릭
const expandBtn = document.querySelector('.snw-nowplaying__expand') || document.querySelector('.snw-nowplaying');
expandBtn.click();

// 모달 오픈 확인
const modal = document.querySelector('.snw-modal');
console.assert(modal !== null, 'Now Playing 상세 제어 모달 표시 확인');
console.assert(modal.querySelector('.snw-nowplaying-modal__controls') !== null, '모달 내 제어 버튼 노출');

// 모달 닫기
document.querySelector('.snw-modal-close').click();

// 2. Wind Studio Override 배지 및 원복 버튼 검증 (#profiles -> Studio 탭 또는 #simulation)
location.hash = '#/profiles';
// Studio 슬라이더 임의 조작 (강도 85%)
const intensitySlider = document.querySelector('#studio-intensity');
if (intensitySlider) {
    intensitySlider.value = 85;
    intensitySlider.dispatchEvent(new Event('input'));
    
    // [수동 튜닝됨] 뱃지 및 [↺ 기본값 원복] 버튼 표시 확인
    const badge = document.querySelector('.snw-override-badge');
    console.assert(badge && !badge.classList.contains('hidden'), '수동 튜닝됨 뱃지 표시 확인');
    const resetBtn = document.querySelector('.snw-override-reset-btn');
    console.assert(resetBtn && !resetBtn.classList.contains('hidden'), '기본값 원복 버튼 노출 확인');
    
    // 원복 버튼 클릭
    resetBtn.click();
    console.assert(intensitySlider.value != 85, '기본 프리셋 강도로 복귀 확인');
    console.assert(badge.classList.contains('hidden'), '뱃지 자동 숨김 확인');
}
```

**합격 판정**:
- [ ] Now Playing Bar 확장 클릭 시 500ms 이내에 상세 재생 제어 모달이 부드럽게 오픈되고 정상 닫힘
- [ ] Wind Studio 슬라이더 수동 조작 시 `[수동 튜닝됨]` 배지와 `[↺ 기본값 원복]` 버튼이 즉각 활성화
- [ ] 원복 버튼 클릭 시 현재 활성 프리셋의 기준 물리 파라미터로 즉시 환원되고 배지가 숨김 처리됨

---

### T-153 Dashboard 3탭 전환 및 퀵 타이머 검증

**구분**: 미구현  
**대상 코드**: `_switchDashTab()` · `_onQuickTimer()` · `200.page.dashboard.js`

**목적**: 제어/환경/프리셋 3탭 분리 및 인라인 ⏱️ 퀵 타이머 동작, 새로고침 시 마지막 선택 탭 복원 검증.  
**대응 계약**: SPEC §5.4.2.2, FLOW §14.3  
**자동화 도구**: `node src/v0204/tools/test_e2e/e2e_ui_browser_check_0204.cjs` (또는 `src\v0204\tools\test_e2e\run_ui_check_0204.bat`)  
**검증 절차**:
1. 대시보드 3탭([제어], [환경], [프리셋]) 클릭하여 각각의 섹션이 정상 토글되는지 확인
2. 프리셋 탭 전환 시 스타일 셀렉터 및 10대 자연풍 프리셋 그리드가 지연 렌더링되는지 확인
3. Now Playing 카드의 ⏱️ 버튼 클릭 시 퀵 타이머 시작/취소 프롬프트가 동작하는지 확인
4. 새로고침 후 `localStorage['snw.dashboard.tab']`에 의해 마지막 탭이 유지되는지 확인
**합격 판정**:
- [ ] 3개 탭 전환 시 WCAG 2.1 AA `aria-selected` 및 화면 표시 정상 전환
- [ ] 퀵 타이머 30분 설정 시 타이머 정상 기동
- [ ] 탭 상태 복원 동작 성공

---

### T-154 Comfort 자동 모드 백엔드 주기 평가 및 AutoOff 가드 검증

**구분**: 미구현  
**대상 코드**: `CL_CT10_ControlManager::tickAutoComfort()` · `CL_W10_WebAPI::routeComfort()` · `/api/v001/comfort/auto`

**목적**: `POST /api/v001/comfort/auto` 활성화 후 5분 주기 평가 및 AutoOff 래치 활성 시 기동 억제 검증.  
**대응 계약**: SPEC §5.1.5, CONTRACT §7.20 COMFORT-1/COMFORT-2, STATE §1  
**검증 절차**:
1. `POST /api/v001/comfort/auto` `{"enabled": true}` 전송 -> 200 OK 및 NVS 저장 확인
2. `GET /api/v001/comfort/auto` 호출하여 `autoComfort: true`, `remainSec` 반환 확인
3. 세션 종료 유휴 상태에서 5분 경과 시 현재 DI에 맞는 자연풍 프리셋이 자동 시작되는지 확인
4. AutoOff 발동으로 정지된 상태(`AUTOOFF_STOPPED`)에서 5분이 경과해도 팬이 자동으로 켜지지 않는지 확인
**합격 판정**:
- [ ] REST API 및 NVS 영구 저장 정상
- [ ] 5분 주기 평가로 프리셋 자동 기동 확인
- [ ] AutoOff 래치 상태에서 자동 기동 억제 확인

---

### T-154-FE Comfort 자동 모드 UI 5상태 매트릭스 및 Now Playing 배지 표출 검증

**구분**: 미구현  
**대상 코드**: `_renderAutoComfortStatus()` · `200.page.dashboard.js` · `999a.nowplaying.js`

**목적**: 환경 탭 내 자동 모드 스위치(.snw-switch__slider) 조작, 5상태 매트릭스(`is-waiting`, `is-running`, `is-user-priority`, `is-suspended`) 실시간 전환, AutoOff 래치 시 [재개] 버튼 동작, 가동 중 Now Playing Bar의 `[🌱 자동]` 배지 노출 검증.  
**대응 계약**: CONTRACT §7.20 UI-10, SPEC §5.4.2.2, FLOW §14.3  
**검증 절차**:
1. 대시보드 환경 탭에서 [Comfort 자동 모드] 스위치 On 토글 -> 확인 다이얼로그 후 활성화 확인 (`.snw-switch__slider` 정상 렌더링)
2. 자동 모드 상태 문구 5초 주기 실시간 갱신 및 5상태 매트릭스 동작 확인:
   - 세션 대기 중: `is-waiting` 및 "다음 평가: M분 S초 후 자동 실행" 카운트다운 표시
   - 자동 기동 중: `is-running` 및 "🤖 자동 실행 중 — 프리셋 · 스타일" 표시
   - 수동 세션 가동 중: `is-user-priority` 및 "수동 세션 우선 — 종료 후 자동 재개" 표시
   - AutoOff 래치 발동 시: `is-suspended` 및 "⚠️ 자동 종료 우선 — 일시 중단됨 [재개]" 표시
3. `[재개]` 버튼 클릭 시 `ackEvent()` 호출 및 자동 모드 재개 정상 동작 확인
4. 자동 모드에 의해 프리셋 세션 시작 시 하단 Now Playing Bar에 `[🌱 자동]` 배지 점등 확인
**합격 판정**:
- [ ] 스위치 슬라이더 CSS 오타 없이 정상 렌더링 및 토글 실시간 상태 갱신 정상
- [ ] 5상태 매트릭스 클래스 및 문구 정상 전환, `[재개]` 버튼 클릭 시 정상 복귀
- [ ] Now Playing Bar에 초록색 `[🌱 자동]` 배지 정상 점등

---

### T-155 하드웨어 백엔드 타이머 신뢰성 및 브라우저 종료 후 단독 만료 검증

**구분**: 미구현  
**대상 코드**: `CL_CT10_ControlManager::tickLoop()` · `/api/v001/control/timer`

**목적**: 타이머 설정 후 브라우저 창을 닫아도 백엔드 단독으로 세션이 안전하게 자동 종료되고, 만료 후 5분 뒤에도 Comfort 자동 모드로 인한 재기동이 영구 억제되는지 검증.  
**대응 계약**: CONTRACT §7.21 TIMER-1~TIMER-3, SPEC §5.1.6, STATE §2.5  
**검증 절차**:
1. 대시보드 퀵 타이머 또는 타이머 패널에서 1분 타이머 설정 (`POST /api/v001/control/timer { "minutes": 1 }`)
2. `GET /api/v001/control/timer` 호출하여 `active: true, remainSec <= 60` 응답 확인
3. 브라우저 탭을 즉시 닫거나 네트워크 단절 (오프라인 시뮬레이션)
4. 1분 경과 후 기기 시리얼 로그 확인: `[CT10] Runtime AutoOff expired (1 min)` 로그 발생 및 모터 PWM 0% 정지 확인
5. 브라우저 재접속 후 세션 상태 조회: `state == COMPLETED`, `runCtx.reason == 9 (AUTOOFF_TIMER)` 확인
6. 5분 경과 후 실내 DI 평가가 발생해도 `autoComfort`가 false로 해제되어 팬이 자동 재기동되지 않는지 확인
**합격 판정**:
- [ ] 브라우저 오프라인 상태에서도 백엔드 런타임 타이머 단독 만료 및 팬 안전 정지
- [ ] 타이머 만료 후 Comfort 자동 모드가 영구 해제되어 5분 뒤 재기동 원천 차단
- [ ] 백엔드 동기 실패 시 브라우저 UI에 경고 토스트 표출 확인

---

### T-156 웹 UI/UX 인터랙션 고도화 및 컴포넌트 렌더링 무결성 검증

**구분**: 미구현  
**대상 코드**: `260.page.monitor.js` · `_studio.css` · `290.page.ai.js`

**목적**: 모니터 히스토리 타임라인(2단 지그재그 마커 배치, 시작/종료 시간축 라벨, 7일 날짜 포맷), 바람 스튜디오 분리 액션바 및 AI FAB 자동 은닉, AI 어시스턴트 세그먼트 컨트롤 및 스마트 신축 입력창 렌더링 검증.  
**대응 계약**: CONTRACT §7.22 UI-11~UI-13, SPEC §5.4.9, FLOW §14.5  
**검증 절차**:
1. `#/monitor` 진입 ➔ '🎬 히스토리' 탭 선택 ➔ 1시간/24시간/7일 전환 시 이벤트 마커가 좌우 여백(16px) 내에서 잘리지 않고, 5% 이내 인접 마커가 위/아래 2단 레인으로 교차 표시되는지 확인.
2. `#/automation/studio` 진입 ➔ 하단 액션바 좌측에 '🎬 미리보기', 우측에 '취소/저장' 분리 배치 확인, 우하단 AI FAB 버튼이 화면에서 자동 은닉(`display: none`)되는지 확인.
3. `#/ai` 진입 ➔ REST/Live 세그먼트 컨트롤 전환 확인, 2x2 예시 칩 클릭 시 입력창 반영 및 긴 문장 입력 시 textarea 높이가 최대 120px까지 자연스럽게 자동 확장되는지 확인.
**합격 판정**:
- [ ] 모니터 히스토리 타임라인 마커 겹침 없이 2단 레인 교차 렌더링 및 시간축 라벨 정상 표시
- [ ] Wind Studio 진입 시 AI FAB 자동 숨김 및 타 화면 이동 시 정상 복원
- [ ] AI 어시스턴트 입력창 높이 동적 확장 및 비용 배지 2줄 개행 방지 확인

---

## 7. Pause/Stop 이원화 + AUTO 모드 회귀 (T-158 ~ T-168)

> **자동화 E2E 스크립트**: `python src/v0204/tools/test_device/e2e_phase2.py <DEVICE_IP>`

### T-158 `ENV_PAUSED` 진입/해제 (PIR)

**구분**: 자동  
**대상 코드**: `CL_CT10_ControlManager::checkTriggers()` · `CL_CT10_ControlManager::feedPIR()`

**기대 결과**: `pirPause={enabled:true, holdSec:120}` 상태에서 무감지 시 `stateCode=7, pauseReason=1`, 재실 감지 시 자동 재개.

### T-159 TempLow PAUSE 히스테리시스

**구분**: 미구현  
**대상 코드**: `CL_CT10_ControlManager::evalLowPauseHysteresis()` · `CL_CT10_ControlManager::checkTriggers()`

**기대 결과**: `tempLow={enabled:true, mode:"PAUSE", threshold:22.0, hysteresis:0.5}` → `21.8°C`에서 `ENV_PAUSED(2)`, `22.6°C`에서 재개, `22.3°C`에서 재Pause 없음.

### T-160 TempLow STOP 래치

**구분**: 미구현  
**대상 코드**: `CL_CT10_ControlManager::checkTriggers()` · `CL_CT10_ControlManager::ackEventState()` · `/api/v001/control/ack`

**기대 결과**: `tempLow.mode="STOP"` → `stateCode=5, reason=12`, 온도 회복 시 자동 재개 없음, `POST /control/ack` 후 해제.

### T-161 DiLow PAUSE

**구분**: 미구현  
**대상 코드**: `CL_CT10_ControlManager::evalLowPauseHysteresis()` · `CL_CT10_ControlManager::getDiscomfortIndex()`

**기대 결과**: `diLow={enabled:true, mode:"PAUSE", threshold:65.0, hysteresis:3.0}` → `DI<65`에서 `ENV_PAUSED(3)`, `DI>=68`에서 재개.

### T-162 DiLow STOP 래치

**구분**: 미구현  
**대상 코드**: `CL_CT10_ControlManager::checkTriggers()` · `CL_CT10_ControlManager::ackEventState()` · `/api/v001/control/ack`

**기대 결과**: `diLow.mode="STOP"` → `stateCode=5, reason=13`, DI 회복 시 래치 유지, ACK 후 해제.

### T-163 `AUTO_FULL` 세션 + 5분 재평가

**구분**: 자동  
**대상 코드**: `CL_CT10_ControlManager::startAutoFullManual()` · `CL_CT10_ControlManager::tickAutoComfort()`

**기대 결과**: `type=4, trigger=4` 강제 매핑, 5분 주기 프리셋 자동 전환 및 `autoSwitchReason` 기록.

### T-164 `AUTO_SELECT` (PRESET base)

**구분**: 자동  
**대상 코드**: `CL_CT10_ControlManager::startAutoSelectManual()` · `CL_CT10_ControlManager::tickAutoComfort()`

**기대 결과**: `type=5`, `presetCode` 고정 유지 + `styleCode` 5분 주기 자동 변경.

### T-165 `AUTO_SELECT` (PLAYLIST base)

**구분**: 자동  
**대상 코드**: `CL_CT10_ControlManager::startAutoSelectManual()` · `CL_CT10_ControlManager::tickAutoComfort()`

**기대 결과**: `type=5`, `profileNo` 유지 + step별 스타일 자동 진행.

### T-166 AUTO 중 사용자 개입

**구분**: 자동  
**대상 코드**: `CL_CT10_ControlManager::markUserManualChange()`

**기대 결과**: AUTO 세션 중 프리셋·스타일 변경 또는 오버라이드 즉시 `trigger=1(MANUAL)` 전환, **`type` 유지**(예: `AUTO_FULL`이면 4), 이후 5분 재평가 스킵. 세기 슬라이더 변경은 개입이 아니다(T-177).

### T-167 PIR 시작 직후 유예 (`graceActive`) & 수동 재개 1시간 유예

**구분**: 자동  
**대상 코드**: `CL_CT10_ControlManager::checkTriggers()` · `CL_CT10_ControlManager::resumeSession()`

**기대 결과**: 시작 직후 `holdSec` 미만 시 Pause 유예, `POST /session/resume` 시 `pauseBypassUntilMs` 1시간 유예 즉시 재개.

### T-168 `PATCH /api/v001/session/rule` 실시간 규칙 갱신

**구분**: 자동  
**대상 코드**: `CL_CT10_ControlManager::updateActiveSessionRule()`

**기대 결과**: 가동 중 규칙 변경 시 `timerStartMs`/`pausedAccumMs` 보존 및 즉시 적용.

---

## 8. 규칙 스마트 쾌적 · AUTO 수동 전환 회귀 (T-169 ~ T-177)

> **자동화 E2E 스크립트**: `python src/v0204/tools/test_device/e2e_phase2.py <DEVICE_IP> --suite 019` (약 30분, 5분 대기 4회). 시작 스타일은 `GET /api/v001/comfort`의 `recommend.styleCode`와 **다른** 값으로 고르고, 판정 시점에 추천을 다시 읽어 비교한다(온습도 주입 API 없음).

### T-169 PRESET + `level 2` 스타일 자동 조정

**구분**: 자동  
**대상 코드**: `CL_CT10_ControlManager::tickRuleComfort()` · `CL_CT10_ControlManager::applyRuleComfortStyle()`

**기대 결과**: `rule.smartComfort={enabled:true, intervalMin:5, level:2}`로 PRESET 세션 시작 → 1주기(5분) 후 `session.styleCode == 추천`, `presetCode` 불변, `autoSwitchReason`이 `rule_comfort_style:`로 시작, `ruleComfort.lastAction == "ADJUSTED"`.

### T-170 PRESET + `level 1` 추천 알림

**구분**: 자동  
**대상 코드**: `CL_CT10_ControlManager::tickRuleComfort()`

**기대 결과**: 1주기 후 `styleCode` 불변, `ruleComfort.lastAction == "HINT"`, `ruleComfort.recStyle == 추천`.

### T-171 수동 변경 시 일시 중지

**구분**: 자동  
**대상 코드**: `CL_CT10_ControlManager::markUserManualChange()` · `CL_CT10_ControlManager::tickRuleComfort()`

**기대 결과**: `level 2` PRESET 세션 중 `POST /simulation {sim:{styleCode}}` → 즉시 `ruleComfort.paused == true`, 1주기 후에도 개입 없음.

### T-172 실효 주기 하한

**구분**: 자동  
**대상 코드**: `CL_CT10_ControlManager::getRuleComfortPeriodMs()`

**기대 결과**: `intervalMin=1` → `ruleComfort.periodMin == 5`, 시작 직후 `nextEvalSec` 240~300.

### T-173 대상 아님

**구분**: 자동  
**대상 코드**: `CL_CT10_ControlManager::isRuleComfortActive()`

**기대 결과**: `level 0` / `enabled false` / `FIXED` 세션 → `ruleComfort.active == false`.

### T-174 PLAYLIST + `level 2` (스텝 유지)

**구분**: 자동  
**대상 코드**: `CL_CT10_ControlManager::tickRuleComfort()` · `CL_CT10_ControlManager::applyRuleComfortStyle()`

**기대 결과**: 1주기 후 `control.override.active == false`, 세션 `type == 1` 유지, sim 스타일 == 추천, `autoSwitchReason` 기록.

### T-175 규칙 승계 재시작 (`ruleComfortPaused`)

**구분**: 자동  
**대상 코드**: `CL_CT10_ControlManager::startSession()`

**기대 결과**: 규칙(`timer` 포함)이 있는 PRESET 세션에서 `POST /session/start {type:"PRESET", payload:{..., rule, ruleComfortPaused:true}}` → 새 세션 `rule.smartComfort.enabled == true`, `rule.timer` 유지, `ruleComfort.paused == true`.

### T-176 `AUTO_SELECT` 수동 전환 (X-1)

**구분**: 자동  
**대상 코드**: `CL_CT10_ControlManager::markUserManualChange()` · `CL_CT10_ControlManager::tickAutoComfort()`

**기대 결과**: `AUTO_SELECT`(PRESET base) 중 `POST /simulation {sim:{styleCode}}` → 즉시 `trigger == 1`, `type == 5` 유지, 1주기 후 sim 스타일 = 사용자 값, 시리얼 `AUTO re-eval skipped (manual takeover)`.

### T-177 세기 슬라이더는 수동 전환 아님

**구분**: 자동  
**대상 코드**: `CL_CT10_ControlManager::patchSimFromJson()` · `CL_CT10_ControlManager::markUserManualChange()`

**기대 결과**: `AUTO_FULL` 중 `POST /simulation {sim:{intensity}}`(세기만) → `trigger == 4` 유지.

## 9. 진단·자원 계측 회귀 (T-178)

> **자동화**: `python src/v0204/tools/test_device/e2e_stage8_4.py <IP> --suite stack [--stack-min 819] [--load-sec 20]`

### T-178 `async_tcp` 스택 여유 (`/diag`)

**구분**: 자동  
**대상 코드**: `CL_W10_WebAPI::routeDiag()`

**기대 결과**: `GET /api/v001/diag` 응답에 `stack_hwm`(B)·`stack_task` 존재, `stack_task == "async_tcp"`. 병렬 부하(`GET /config`·`/user_profiles`·`/state` 반복 + `POST /ai/gemini` 1건, 20초) 후 `stack_hwm >= 819 B`(BUDGET §5). 미만이면 스택 상향 검토 `BL` 등록. 부하용 `/config` 응답 본문은 출력하지 않는다(비밀 필드).
