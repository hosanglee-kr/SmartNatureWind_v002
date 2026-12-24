# 상태 소유권·FSM 명세 (STATE_0204)

| 항목 | 값 |
|---|---|
| 계층 | L2 계약 |
| 목적 | 런타임 상태 변수의 단일 Writer·보호 기제, 제어·세션·Wi-Fi·시간·AI Job 상태머신과 위임 플래그 수명의 정의 원천 |
| 소유 대상 | 상태 변수 소유권 표·FSM 상태·전이 우선순위·세션 전이·Pause/Stop Reason·래치·위임 플래그 ([README 정의 소유 표](../README_0204.md)) |
| 세트 버전 | [CHANGELOG](../CHANGELOG_0204.md) 첫 행 |

**단일 기록자 원칙**: 각 런타임 상태 변수는 원칙적으로 단 하나의 태스크만 쓰기 권한을 가진다. 다중 태스크 쓰기 시 전용 뮤텍스 또는 `std::atomic`으로 격리한다. 표의 관리 ID(F-01·A-2·C-3·D-4 등)는 감사 항목 번호다.

## AI 빠른 참조

| 이럴 때 | 볼 절 | 함께 볼 곳 |
|---|---|---|
| 새 상태 변수·Writer 추가 | [§1](#1-상태-변수-소유권-및-접근-매트릭스) | [CONTRACT §2](CONTRACT_0204.md#2-뮤텍스스핀락세마포어-인벤토리) |
| 제어 FSM 상태·우선순위 | [§2.1](#21-상태-정의)~[§2.4](#24-profile-모드-미선택-시-idle) | [FLOW §2](FLOW_0204.md#2-메인-루프-파이프라인-a00_run) |
| 세션 상태와 제어 상태의 관계 | [§2.5](#25-session-fsm--runctx-fsm-관계-adr-1) | [ADR-1](../specification/ADR_0204.md#adr-1-session-engine--위임-모델) |
| 시뮬레이션·PIR | [§3](#3-s10-시뮬레이션-물리-엔진-상태)·[§3.1](#31-m10-모션-감지-상태) | — |
| Wi-Fi·시간 동기화 | [§4](#4-wf10-wi-fi-상태머신)·[§5](#5-tm10-시간-동기화-상태) | — |
| AI 프록시 Job 슬롯 | [§5.1](#51-w10-ai-프록시-job-슬롯-상태머신) | [API §7](../specification/API_0204.md#7-ai) |
| Reload·Motion 위임 플래그 | [§6.1](#61-f-05-pending-reload)~[§6.3](#63-batch-d-1-dirty-배치-소비) | [FLOW §3](FLOW_0204.md#3-설정-재로드reload-위임-시퀀스-f-05) |
| 세션 일시정지·재개·정지 | [§6.4](#64-session-pauseresumestop-위임-라이프사이클) | [API §4](../specification/API_0204.md#4-statesessioncontrol) |
| AutoOff 래치·Pause/Stop Reason | [§7](#7-autooff-래치-및-이벤트-상태) | [API §4.5](../specification/API_0204.md#45-정지-사유-코드) |
| 분할 파일별 상태 소유 | [§8](#8-e-2-분할-파일-상태-소유권) | [SPEC §3](../specification/SPEC_0204.md#3-모듈-구성) |

## 목차

1. [상태 변수 소유권 및 접근 매트릭스](#1-상태-변수-소유권-및-접근-매트릭스)
2. [CT10 메인 제어 상태머신 (7-State FSM)](#2-ct10-메인-제어-상태머신-7-state-fsm)
   - [2.1 상태 정의](#21-상태-정의)
   - [2.2 상태 전이 우선순위 (`decideRunSource`)](#22-상태-전이-우선순위-deciderunsource)
   - [2.3 상태 전이표](#23-상태-전이표)
   - [2.4 profile 모드 미선택 시 IDLE](#24-profile-모드-미선택-시-idle)
   - [2.5 Session FSM ↔ runCtx FSM 관계 (ADR-1)](#25-session-fsm--runctx-fsm-관계-adr-1)
3. [S10 시뮬레이션 물리 엔진 상태](#3-s10-시뮬레이션-물리-엔진-상태)
   - [3.1 M10 모션 감지 상태](#31-m10-모션-감지-상태)
4. [WF10 Wi-Fi 상태머신](#4-wf10-wi-fi-상태머신)
5. [TM10 시간 동기화 상태](#5-tm10-시간-동기화-상태)
   - [5.1 W10 AI 프록시 Job 슬롯 상태머신](#51-w10-ai-프록시-job-슬롯-상태머신)
6. [위임 플래그 라이프사이클 (F-05, F-06)](#6-위임-플래그-라이프사이클-f-05-f-06)
   - [6.1 F-05 Pending Reload](#61-f-05-pending-reload)
   - [6.2 F-06 Pending Motion.Sim Apply](#62-f-06-pending-motionsim-apply)
   - [6.3 Batch D-1 Dirty 배치 소비](#63-batch-d-1-dirty-배치-소비)
   - [6.4 Session Pause/Resume/Stop 위임 라이프사이클](#64-session-pauseresumestop-위임-라이프사이클)
7. [AutoOff 래치 및 이벤트 상태](#7-autooff-래치-및-이벤트-상태)
   - [7.1 래치 해제 경로](#71-래치-해제-경로)
   - [7.2 AutoOff offTime 재트리거 방지](#72-autooff-offtime-재트리거-방지)
   - [7.3 이벤트 상태 hold/ACK](#73-이벤트-상태-holdack)
   - [7.4 Pause Reason 및 Stop Reason](#74-pause-reason-및-stop-reason)
8. [E-2 분할 파일 상태 소유권](#8-e-2-분할-파일-상태-소유권)

## 1. 상태 변수 소유권 및 접근 매트릭스

**대상 코드**: `CL_CT10_ControlManager` · `CT10_Ctl_0204.h` · `N10_NvsManager_0204.h` · `M10_MotionLogic_0204.h`

| 상태 변수 | 단독 Writer | 허용 Reader | 보호 기제 | 비고 |
|---|---|---|---|---|
| `runCtx` | T-loop (`CT10::tickLoop`) | T-async (`exportStateJson_v02`), T-loop | `CT10::s_stateMutex` (100ms) | FSM 상태/이유/홀드 |
| `overrideState` | T-loop, T-async (`startOverride*`) | T-loop (`tickOverride`, `decideRunSource`) | `CT10::s_stateMutex` | 수동/오버라이드 |
| `triggerRt` (`ST_CT10_TriggerRuntime_t`) | T-loop (`tickLoop`·`checkTriggers`), T-async (`applyRuleToTriggerRt`·`CL_CT10_ControlManager::resumeSession`) | T-loop, T-async (`exportStateJson_v02`) | `CT10::s_stateMutex` | 규칙 타이머·offTime·Pause 누적 런타임. 실행 단위 교체 시 `triggerRt = {}` |
| `scheduleSegRt` / `profileSegRt` | T-loop (`tickSegmentSequence`) | T-loop | `CT10::s_stateMutex` | 세그먼트 스텝/경과 |
| `_persistOffTimeLastYday` | T-loop (`reloadAll` 리셋) | T-loop (`checkAutoOff`) | `CT10::s_stateMutex` | offTime 재트리거 방지 |
| `_autoOffLatched` | T-loop (발동 시 `true`), T-async (`POST /api/v001/control/ack` 해제 시 `false`) | T-loop (`decideRunSource`) | `CT10::s_stateMutex` | 사용자 확인 전 재진입 차단 |
| `_pendingMotionSimApply` | T-async (`requestMotionSimApply`) | T-loop (`tickLoop` 최상단) | `std::atomic<bool>` | **F-06** 위임 |
| `s_pendingReload` | T-async (`requestReload` CAS) | T-loop (`consumePendingReload`), 모든 태스크 (`isReloadPending`) | `std::atomic<bool>` | **F-05, I-1** |
| `s_lastReloadOk` | T-loop (`reloadAll`) | T-async, 모든 태스크 | `std::atomic<bool>` | **N-1** 성공/실패 |
| `sim.*` | T-loop (`tickLoop`), T-loop (`patchSimFromJson` 경유) | T-async (`exportSimJson` 경유) | `S10::_recursiveMutex` (100ms) | **A-2** 위임 필수 |
| `M10::_pir`, `M10::_state` | T-async (`notifyPIRDetected`), T-loop (`tick`) | T-loop (`isActive`, `M10::toJson()`) | `M10::s_stateMutex` (100ms) | **A-2** 위임 필수. **[C-3]** `isActive()` 판정은 `_state.pirActive` 단일 — `lastChange_ms` 재계산 금지 (2×hold 버그) |
| `N10::s_state` | T-loop (CT10 setter / `tick` flush) | T-async (`N10::getState()`) | `N10::s_mutex` (100ms) | NVS 런타임 |
| `s_dirty.runtime` (N10) | T-loop (setter 호출 시 `true`) | T-loop (`tick` flush 시 `false`) | `N10::s_mutex` | **F-04** 게이트 |
| `s_staConnected` (WF10) | T-sys_evt (이벤트), T-wf (`startSTA`) | T-loop (LED), T-async | `std::atomic<bool>` (**D-4**) | Wi-Fi 연결 |
| `s_timeValid`, `s_wifiUp` (TM10) | T-sys_evt, T-wf, T-loop (`tick`) | 모든 태스크 | `TM10::s_mutex` | **F-01** NTP |
| `g_A20_config_root` | T-loop (`reloadAll` 스왑) | 모든 태스크 (`getRootSnapshot`) | `s_rootSwapMux` | LittleFS 루트 |
| `_dirtyState/Metrics/Chart/Summary` (CT10) | T-loop/T-async (`CL_CT10_ControlManager::markDirty`), T-loop (`consumeAllDirty` 소비) | T-loop (`CT10_WS_tick`) | `std::atomic<bool>` (lock-free, `tickLoop` 재귀 데드락 방지) | WS 채널 dirty |
| `_session` | T-async (start/pause/resume/stop) | T-async (`exportStateJson_v02`), T-loop | `CT10::s_stateMutex` | **mirror 전용** — FSM 결정 미참여 (ADR-1) |
| `_pausedExec` | T-async (`CL_CT10_ControlManager::pauseSession`) | T-async (`CL_CT10_ControlManager::resumeSession`) | `CT10::s_stateMutex` | Pause 시 실행 컨텍스트 백업 |
| `_session.payload.playlist.profileName` | T-async (`CL_CT10_ControlManager::startSession` PLAYLIST) | T-async (`exportStateJson_v02`) | `CT10::s_stateMutex` | NowPlaying Bar 제목 |
| `_session.payload.playlist.currentStepStartMs` | T-loop (startSession), T-async (pause/resume 시 시프트) | T-async (`exportStateJson_v02`) | `CT10::s_stateMutex` | stepRemainSec 계산 기준점 |
| `_session.payload.playlist.currentStepIdx`·`loopCount`·`currentStepStartMs`·`currentStepDurationMs` (단계 미러) | T-async (startSession), **T-loop (`tickUserProfile` 단계 전환 — PLAYLIST·AUTO_SELECT)** | T-async (`exportStateJson_v02`) | `CT10::s_stateMutex` | 표시 전용(ADR-1). 단계가 바뀌면 갱신 + 모니터 `STEP_CHANGE` 기록 |
| `_schHold` (`active`·`schId`·`untilMs`) | T-async·T-loop (`armScheduleHold` — `stopSession`·`onTriggerStop` 경유), T-async (`releaseToSchedule` 해제), T-loop (`isScheduleHeld` 만료 해제) | T-loop (`decideRunSource` 9단계, `tickAutoComfort`) | `CT10::s_stateMutex` | 예약 쉼, RAM 전용(재부팅 시 해제). 만료는 `millis()` 기준(SNTP 보정 무관) |
| `runCtx.state` | T-loop (`applyDecision`) | T-async (`exportStateJson_v02`), T-loop | `CT10::s_stateMutex` | FSM 실제 상태 (session과 별개) |
| `s_aiUsage` (N10, `ST_N10_AIDailyUsage_t`) | T-async (`reportAIUsage`, `resetAICost`) | T-async (`getAIDailyUsage`) | `N10::s_mutex` | 당일 비용 누적 및 자정 자동 리셋 (NVS 4키 영구화) |
| `s_dhtCache` (`CT10_Ctl_Basic_0204.cpp` 파일 범위: `temp`·`hum`·`lastReadMs`) | T-dht (`_ct10_readDhtOnce`) | T-loop·T-async (`getCurrentTemperatureMock`·`getCurrentHumidityMock`) | `s_dhtMux` (portMUX) | 초기값 24.0 °C / 55 % |
| `s_cachedPrompt` (CT10_AI) | T-async·T-ai (`buildAIPromptStrict`) | T-async·T-ai | `CT10_AI::s_promptCacheMutex` (리프 락) | 30초 캐시 (I2C 블로킹·힙 파편화 방지, `computeSessionHash`는 락 밖 호출) |
| `runtimeAutoOff` (CT10 `_session.runtimeAutoOffMin`, `runtimeAutoOffStartMs`) | T-async (`setSessionAutoOff`, `POST /control/timer`, `AI set_timer`, `resumeSession` 일시정지 경과 보정), T-loop (`tickLoop` 만료) | T-async (`getTimerDurationMin`, `getSessionAutoOffRemainSec`), T-loop | `CT10::s_stateMutex` | 하드웨어 백엔드 타이머 런타임 상태 (일시정지 시간 차감, 만료 시 stopSession + setAutoComfort(false)) |
| `s_autoComfortEnabled` (CT10) | T-async (`POST /comfort/auto`), T-loop (`begin()`) | T-loop (`tickAutoComfort`), T-async (`GET /comfort/auto`) | `CT10::s_stateMutex` + NVS | Comfort 자동 모드 활성 플래그 |
| `runCtx.pauseReason` | T-loop (`applyDecision`) | T-async (`exportStateJson_v02`) | `CT10::s_stateMutex` | **ENV_PAUSED 상태에서만 유효** |
| `triggerRt.pauseMask` | T-loop (`checkTriggers`) | T-loop | `CT10::s_stateMutex` | **다중 Pause 비트마스크 (MOTION=1, TEMP=2, DI=4)** |
| `_session.rule` | T-async (`initRuleFrom*`) | T-loop (`checkTriggers`), T-async (`exportStateJson_v02`) | `CT10::s_stateMutex` | **세션 스냅샷 (세션 중 불변)** |
| `triggerRt.pauseBypassUntilMs` | T-async (`CL_CT10_ControlManager::resumeSession`) | T-loop (`checkTriggers`) | `CT10::s_stateMutex` | **수동 재개 1시간 유예 만료 시각** |
| `_session.autoSwitchReason` | T-loop (`tickAutoComfort`, `tickRuleComfort`) | T-async (`exportStateJson_v02`) | `CT10::s_stateMutex` | **AUTO 프리셋/스타일 전환 사유**, 규칙 스마트 쾌적 개입 시 `rule_comfort_style:<이전>-><추천>` |
| `_session.trigger` | T-async (`CL_CT10_ControlManager::startSession`), T-loop (`tickAutoComfort` 상시 감시 기동 → 3), T-async·T-loop (`markUserManualChange` → 1) | T-async (`exportStateJson_v02`, 모니터 이벤트), T-loop (`tickAutoComfort`, 예약 표시 계산) | `CT10::s_stateMutex` | **AUTO 세션(4·5) 중 사용자 프리셋·스타일 변경·오버라이드 시 1(MANUAL)로 전환, `type` 유지** — 이후 AUTO 재평가 생략 (CONTRACT `[PAUSE-STOP-6]`) |
| `triggerRt.rc*` (`rcLastEvalMs`, `rcPaused`, `rcLastAction`, `rcStyle`, `rcRecStyle`) | T-loop (`tickRuleComfort`, `applySegmentOn` 읽기), T-async·T-loop (`applyRuleToTriggerRt` 초기화, `CL_CT10_ControlManager::resumeSession` 평가 시각 재설정, `markUserManualChange` → `rcPaused`, `CL_CT10_ControlManager::startSession` PRESET `ruleComfortPaused`) | T-async (`exportStateJson_v02` → `control.session.ruleComfort`), T-loop | `CT10::s_stateMutex` | **규칙 스마트 쾌적 런타임** — 실행 단위(PRESET 세션·프로필·스케줄 실행) 수명. `triggerRt` 초기화 시 함께 리셋 |
| `s_uploadOwner` (W10) | T-async (`routeUpload`, `routeUpdate`, `onDisconnect`) | T-async (`routeUpload`, `routeUpdate`) | T-async 단일 태스크 | **업로드/OTA 단일 세션 점유 포인터 (`429` busy 및 비정상 종료 시 자동 해제)** |
| `s_aiJob` (W10 `ST_W10_AiJobSlot_t`: `state`, `jobId`, `enqueuedMs`, `finishedMs`, `httpStatus`, 요청·응답 버퍼) | T-async (`POST /ai/gemini` 접수 → `RUNNING`, `GET ?jobId=` TTL 만료 → `IDLE`), T-ai (`gemini_worker` 처리 완료 → `DONE`/`ERROR`) | T-async (`GET ?jobId=` 폴링) | `W10::s_aiJobMutex` (100ms) | 단일 슬롯. 전이 규칙 [§5.1](#51-w10-ai-프록시-job-슬롯-상태머신) |

---

## 2. CT10 메인 제어 상태머신 (7-State FSM)

**대상 코드**: `CL_CT10_ControlManager::decideRunSource()` · `CL_CT10_ControlManager::applyDecision()` · `EN_CT10_state_t`

### 2.1 상태 정의

1. **`EN_CT10_STATE_IDLE`**: 대기 (팬 정지)
2. **`EN_CT10_STATE_OVERRIDE`**: 수동/강제 풍속 실행
3. **`EN_CT10_STATE_PROFILE_RUN`**: 사용자 프로파일 시퀀스 실행
4. **`EN_CT10_STATE_SCHEDULE_RUN`**: 요일/시간 스케줄 세그먼트 실행
5. **`EN_CT10_STATE_AUTOOFF_STOPPED`**: Stop 래치 (사용자 ACK 필요)
6. **`EN_CT10_STATE_TIME_INVALID`**: NTP 미동기로 스케줄 판정 불가
7. **`EN_CT10_STATE_ENV_PAUSED`**: 환경 일시정지 (P1/P2/P3 통합, 자동 재개)

> **`EN_CT10_STATE_MOTION_BLOCKED = 4`**: 예약 값(사용하지 않음) — 재실 미감지는 `ENV_PAUSED(7) + pauseReason=MOTION`으로 표현한다.

### 2.2 상태 전이 우선순위 (`decideRunSource`)

위에서부터 처음 맞는 조건이 다음 상태를 정한다.

**대상 코드**: `CL_CT10_ControlManager::decideRunSource()` · `CT10_Ctl_StMG_0204.cpp` 실행 문맥 = `ENV_PAUSED` 상태이거나 오버라이드·프로필·스케줄 실행 중.

| 순서 | 조건 | 다음 상태 | reason | sim 정지 |
|---|---|---|---|---|
| 1 | `_autoOffLatched` | AUTOOFF_STOPPED | 기존 유지 | 예 |
| 2 | 실행 문맥 + `checkTriggers()` STOP | AUTOOFF_STOPPED | `AUTOOFF_TIMER`/`AUTOOFF_TIME`/`TEMP_LOW_STOP`/`DI_LOW_STOP` | 예 |
| 3 | 실행 문맥 + `checkTriggers()` PAUSE | ENV_PAUSED | 기존 유지, `pauseReason` 설정 | 예 |
| 4 | `overrideState.active` (Pause 해소 후 자동 복귀 포함) | OVERRIDE | `OVERRIDE_ACTIVE` | 아니오 |
| 5 | `useProfileMode` + 프로필 선택됨 | PROFILE_RUN | `PROFILE_MODE` | 아니오 |
| 6 | `useProfileMode` + 미선택 (F-5) | IDLE | `PROFILE_MODE` | 예 |
| 7 | `runSource=USER_PROFILE` + 프로필 선택됨 | PROFILE_RUN | `USER_PROFILE_ACTIVE` | 아니오 |
| 8 | `!TM10::isTimeValid()` | TIME_INVALID | `TIME_NOT_VALID` | 예 |
| 9 | 스케줄 없음 / 활성 스케줄이 예약 쉼 대상(`_schHold`) / 활성 스케줄 있음 | IDLE / IDLE / SCHEDULE_RUN | `NO_SCHEDULES` / `USER_STOP` / `SCHEDULE_ACTIVE` | — / 예 / — |
| 10 | 그 밖 | IDLE | `NO_ACTIVE_SCHEDULE` | — |

**예약 쉼(`_schHold`, RAM 전용)**: 활성 예약 구간 안에서 운전이 끝나면(`stopSession()` — 사용자·AI 정지, 끄기 타이머 만료, 수동 프로그램 완료, 세션 교체 / `onTriggerStop()` — 규칙 정지) 그때 활성인 예약의 `schId`와 이번 구간 끝 시각을 기록한다. 그 예약은 구간 끝까지 9단계에서 IDLE·`USER_STOP`이고, IDLE 자동 쾌적도 기동하지 않는다. 다른 예약·다음 구간은 정상 실행. 끝 시각이 지나면 판정 때 풀리고, `releaseToSchedule()`(화면 `schedule-override` `false`·AI `release_manual_to_schedule`)과 재부팅으로도 풀린다.

### 2.3 상태 전이표

**대상 코드**: `CL_CT10_ControlManager::applyDecision()` · `CT10_Ctl_StMG_0204.cpp`

| From | To | 조건 | 부수효과 | 이탈 |
|---|---|---|---|---|
| Any | OVERRIDE | 수동 API 호출 | 세그먼트 런타임 클리어, 팬 즉시 구동 | 시간 만료/명시 정지 |
| Any | AUTOOFF_STOPPED | 타이머/offTime/offTemp | `sim.stop()`, `_autoOffLatched=true` | `CL_CT10_ControlManager::ackEventState()`/`CL_CT10_ControlManager::setProfileMode()`/`startOverride*` |
| 실행 문맥 | ENV_PAUSED | `checkTriggers()` PAUSE (재실 미감지·저온·저DI) | `sim.stop()`, `pauseReason`·`pauseMask` 설정 | `pauseMask == 0` 시 이전 실행 복귀 |
| Any | TIME_INVALID | NTP 미동기 + 스케줄 진입 | `sim.stop()`, 3초 홀드 | `s_timeValid=true` |
| Any | SCHEDULE_RUN | 활성 시간대 + 재실 | 세그먼트 시퀀스, PWM | 스케줄 종료/모션 차단 |
| Any | PROFILE_RUN | 프로파일 모드 + 재실 | 프로파일 시퀀스 | 종료/수동 정지 |
| Any | IDLE | 모든 활성 조건 부재 | `sim.stop()` | 이벤트 발생 |

> **부수효과 분리**: `applyDecision()`만 `runCtx.state` 갱신. 각 `tickOverride/tickSchedule`은 결정 상태에 따른 연산만.

### 2.4 profile 모드 미선택 시 IDLE

- `useProfileMode=true`이고 프로필이 선택되지 않았으면(`curProfileIndex<0`) 스케줄로 넘어가지 않고 IDLE을 반환한다(F-5).
- **근거**: 사용자가 profile 모드를 선택했다면 schedule 실행은 UX 위반
- **해제 시점**: `useProfileMode`는 `stopSession()`·`onTriggerStop()`(규칙 정지)·`stopUserProfile()`에서 `false`로 되돌린다. 정지 뒤에는 9단계(예약) 판정이 다시 이루어지며, 활성 예약 구간 안이면 예약 쉼(§2 판정 표 9단계)이 적용된다

---

### 2.5 Session FSM ↔ runCtx FSM 관계 (ADR-1)

**대상 코드**: `_session` · `CL_CT10_ControlManager::startSession()` · `CL_CT10_ControlManager::pauseSession()` · `CL_CT10_ControlManager::resumeSession()`

#### 2.5.1 이중 상태의 명확한 분리

| 계층 | 상태 | 소유 | 목적 |
|---|---|---|---|
| **`runCtx.state`** | `EN_CT10_STATE_*` (7종) | T-loop (`applyDecision`) | **제어 로직 판단** — 팬 on/off, override/schedule 결정 |
| **`_session.state`** | `EN_SESSION_runtime_t` (3종) | T-async (`start/pause/resume/stop`) | **API 응답 계층** — 프론트 NowPlaying Bar |

#### 2.5.2 핵심 계약
1. `decideRunSource()`는 **절대 `_session`을 참조하지 않음**.
2. `_session`은 `CL_CT10_ControlManager::startSession`에서 위임된 실행 컨텍스트(`runSource`/`overrideState`/`curProfileIndex`)의 "사용자 명시 세션 여부"만 미러링.
3. `_session.trigger`: 1=MANUAL, 2=SCHEDULE, 3=AUTO_COMFORT (Comfort 자동 모드에 의한 세션 기동 식별), 4=MANUAL_AUTO_FULL, 5=MANUAL_AUTO_SELECT. AUTO 세션(4·5)은 사용자 프리셋·스타일 변경·오버라이드 시 1로 전환된다(§1).
4. **하드웨어 타이머 만료**: `runtimeAutoOffMin` 경과 시 `runCtx.reason = EN_CT10_REASON_AUTOOFF_TIMER` (9) 설정 후 `CL_CT10_ControlManager::stopSession()` 및 `CL_CT10_ControlManager::setAutoComfort(false)`를 호출하여 Comfort 자동 모드를 영구 해제한다.
5. 따라서 **FSM이 IDLE이어도 `_session.state=PAUSED`일 수 있음** (pause 시 실행 상태 해제 → FSM IDLE, 하지만 _session은 PAUSED 유지).
6. **resume 시**:
   - `_pausedExec.valid == true` → 실행 컨텍스트 복원 → 다음 tick에서 FSM이 OVERRIDE/PROFILE_RUN 진입
   - `_session.state = ACTIVE`

#### 2.5.3 세션 전이 매트릭스
```text
[IDLE/COMPLETED] ── startSession() ──► [ACTIVE]
                       │                  ▲
                 pauseSession()      resumeSession()
                 (물리정지+백업)     (백업복원+Smart Resume)
                       ▼                  │
                   [PAUSED] ──────────────┘
                       │
                  stopSession()
                  (물리정지+초기화)
                       ▼
               [IDLE/COMPLETED]
```

#### 2.5.4 타임라인 예시 (PLAYLIST)
```text
t=0    : startSession(PLAYLIST) → startUserProfileByNo 위임
         _session.state=ACTIVE, runCtx.state=IDLE (다음 tick에서 PROFILE_RUN)
t=10ms : tickLoop → decideRunSource → PROFILE_RUN
         runCtx.state=PROFILE_RUN, sim.active=true
t=60s  : pauseSession() → 백업(_pausedExec) + sim.stop + overrideState 해제
         _session.state=PAUSED, runCtx.state=IDLE (다음 tick)
t=65s  : resumeSession() → 백업 복원 + Smart Resume (<5min: phaseStart 시프트)
         _session.state=ACTIVE, runCtx.state=IDLE (다음 tick)
t=65ms : tickLoop → decideRunSource → PROFILE_RUN
         runCtx.state=PROFILE_RUN, sim.active=true, phaseStart 재개
```

#### 2.5.5 금지 패턴
- ❌ `decideRunSource`에서 `_session.state` 조건 분기
- ❌ `_session.state == ACTIVE`일 때 `overrideState.active` 자동 설정 (이미 위임 시점에 설정됨)
- ❌ `_session` 직접 쓰기 (반드시 startSession/pauseSession 경유)

## 3. S10 시뮬레이션 물리 엔진 상태

**대상 코드**: `CL_S10_Simulation` · `S10_Simul_Physic_0204.cpp`

| 상태 필드 | Writer | 전이 조건 |
|---|---|---|
| `active` | CT10 (`applyResolvedWind`/`stop`) | 상위 FSM 종속 |
| `fanPowerEnabled` | CT10/Web API | 전원 토글 |
| `phase` (CALM/NORMAL/STRONG) | `updatePhase()` | `_tickNowSec - phaseStartSec ≥ phaseDurationSec` |
| `gustActive` | `updateGust()` | rate 기반 확률 판정 |
| `thermalActive` | `updateThermal()` | rate 기반 확률 판정 |
| `s_chartBuffer[120]` | `tick()` (`_recursiveMutex` 내) | 1Hz/2Hz 샘플 |
| `s_chartHead`, `s_chartCount` | `tick()`, `toChartJson` | 링버퍼 삽입/상한 120 |

**바람 위상 전이** (`updatePhase()`, `phaseDurationSec` 만료 때만 전이, 풍속 하한 0.2 m/s):

| 현재 위상 | 다음 위상 확률 | 진입 후 지속(s) | 풍속 구간 (Δ = max(base 스팬, 0.5)) |
|---|---|---|---|
| CALM | NORMAL 70 % / STRONG 30 % | 90~210 | baseMin ~ baseMin+0.60Δ |
| NORMAL | CALM 40 % / NORMAL 40 % / STRONG 20 % | 120~300 | baseMin+0.15Δ ~ baseMin+0.85Δ |
| STRONG | NORMAL 70 % / CALM 30 % | 60~150 | baseMin+0.40Δ ~ baseMax |

**불변식 (Invariants)**:
- `currentWindSpeed ∈ [G_S10_WIND_MIN_MS, G_S10_WIND_MAX_MS]` = `[0.2, 11.0]` m/s (**Batch C 상수**)
- `s_chartCount ≤ CHART_CAPACITY (= 120)`
- **Batch D-5**: `toChartJson` static `s_snapshot[120]`은 `_recursiveMutex` 보유 중 채우고, 락 해제 후 읽음

---

### 3.1 M10 모션 감지 상태

**대상 코드**: `CL_M10_MotionLogic::isActive()` · `CL_M10_MotionLogic::tick()`

| 필드 | Writer | 판정 규약 |
|---|---|---|
| `_pir.lastDetected_ms` | `notifyPIRDetected()` (감지 시점) | - |
| `_pir.active` | `notifyPIRDetected()` (true), `tick()` (holdSec 경과 시 false) | - |
| `_state.pirActive` | `tick()` (상태 변경 시) | - |
| `_state.lastChange_ms` | `tick()` (상태 변경 시) | - |

**`isActive()` 판정 규약 (C-3)**:
- **단일 조건**: `return _state.pirActive;`
- **금지**: `_state.lastChange_ms` 기준 `holdSec` 재계산 (2×hold 버그)
- **근거**: `tick()`이 이미 `holdSec` 경과 시 `pirActive=false` 전환. `isActive()`는 상태 조회만.

**타임라인 (holdSec=120, 정상)**:
```
t=0     : PIR 감지 → pirActive=true,  lastDetected=0
t=120s  : tick() → pirActive=false,   lastChange=120s
t=120s+ : isActive()==false (단일 판정) ✓
```

---

## 4. WF10 Wi-Fi 상태머신

**대상 코드**: `CL_WF10_WiFiManager` · `WF10_WiFiMgr_0204.cpp`

```text
[IDLE]
  │
  ├─► (init) ──► [AP / STA / AP_STA]
  │
  ├─► (연결 시도) ──► [CONNECTED (GOT_IP)] ──► TM10 통지 (F-01)
  │                                              │
  │                                              └─► s_staConnected.store(true) (D-4)
  │
  └─► (5회 실패) ──► [AP Fallback] ──► 복구 대기
```

- `s_staConnected`: `std::atomic<bool>` (**D-4**). GOT_IP 시 `store(true)`, DISCONNECTED 시 `store(false)`.
- `s_reconnectAttempts`: 연속 실패 (최대 `G_WF10_RECONNECT_MAX=5`, **C-7**)
- **모드** `wifiMode`: 0=AP 전용, 1=STA 전용(연결 실패 시 `WIFI_AP_STA`로 바꿔 SoftAP 폴백), 2=AP+STA(기본, 둘 중 하나라도 성공하면 성공)
- SoftAP 비밀번호가 8자 미만이면 비워서 개방형 AP로 띄운다(WPA2 거부 방지). 호스트 이름은 `NatureWind-%04X`(난수)
- 재연결 백오프: `G_WF10_BACKOFF_INIT_MS=500` × `G_WF10_BACKOFF_MUL=2` → `G_WF10_BACKOFF_MAX_MS=4000` 상한 (**C-8**)

---

## 5. TM10 시간 동기화 상태

**대상 코드**: `CL_TM10_TimeManager` · `TM10_TimeMg_0204.cpp`

- `s_timeValid`: 유효 시간 (2023-11-15 이후) 여부
- `s_timeSyncedRecently`: 최근 10분 (`G_TM10_SYNC_RECENT_WINDOW_MS`) 내 동기화 성공
- `s_waitingCallback`: SNTP 응답 대기 (15초 초과 시 다음 fallback 서버)
- `s_wifiUp == false` 시 SNTP 실행 안 함
- **서버 풀 4개**: `[0]` `timeCfg.ntpServer`(기본 `kr.pool.ntp.org`), `[1..3]` `ntpFallbackServers`(빈 값이면 `time.google.com`·`pool.ntp.org`·`time.cloudflare.com`). 15초 무응답이면 2초(`G_TM10_RETRY_BACKOFF_MS`) 뒤 다음 서버
- **동기 주기**: `syncIntervalMin`(0이면 6시간)을 5분~24시간으로 클램프해 `esp_sntp_set_sync_interval()`에 넣는다
- 유효 상태에서 `_isTimeSane()`이 깨지면 `s_timeValid=false` 후 재동기. Wi-Fi 끊김 시 SNTP만 멈추고 `s_timeValid`는 `_isTimeSane()` 결과로 유지
- `_isTimeSane()`이 `A20_Const::G_TIME_EPOCH_SANE_MIN` / `G_TIME_YEAR_MIN/MAX` 사용

### 5.1 W10 AI 프록시 Job 슬롯 상태머신

**대상 코드**: `s_aiJob` · `s_aiJobMutex` · `W10_Web_Gemini_0204.cpp`

`POST /api/v001/ai/gemini`는 요청을 **단일 Job 슬롯**(`s_aiJob`, `W10_Web_Gemini_0204.cpp`)에 등록하고 `202`로 즉시 응답한다. 실제 Gemini 호출은 전용 워커 `T-ai`(`gemini_worker`, 10,240 B, Core 1)가 처리하며, 클라이언트는 `GET ?jobId=`로 결과를 폴링한다. 상태는 `IDLE` / `RUNNING` / `DONE` / `ERROR` 4종이며, 완료 결과 보존 TTL은 `W10_AI_Limits::G_AI_JOB_TTL_MS = 30000`(`W10_Web_0204.h`)이다. 모든 상태 읽기·쓰기는 `s_aiJobMutex`(100 ms) 안에서 수행한다.

**상태 전이표**

| 현재 상태 | 이벤트 (실행 태스크) | 조건 | 다음 상태 | HTTP 응답 |
|---|---|---|---|---|
| `IDLE`·`DONE`·`ERROR` | `POST /ai/gemini` (T-async) | 인증·크기(12KB)·레이트 리밋 통과 | `RUNNING` (새 `jobId` 발급) | `202 {ok:true, jobId, status:"pending"}` |
| `RUNNING` | `POST /ai/gemini` (T-async) | — | `RUNNING` (변화 없음) | `429 {"error":"ai_busy"}` |
| `RUNNING` | 워커 처리 완료 (T-ai) | 최종 HTTP 200 | `DONE` | — |
| `RUNNING` | 워커 처리 완료 (T-ai) | 최종 HTTP ≠ 200 (400 잘못된 JSON, 502 업스트림 실패·응답 초과) | `ERROR` | — |
| `DONE`·`ERROR` | `GET ?jobId=` (T-async) | `jobId` 일치, 완료 후 TTL 이내 | 유지 | 저장된 `httpStatus` + 결과 본문 |
| `DONE`·`ERROR` | `GET ?jobId=` (T-async) | `jobId` 일치, 완료 후 TTL 초과 | `IDLE` (`jobId` 초기화) | `404 {"error":"job_expired"}` |

**조회 전용 응답** (상태 변화 없음): `RUNNING` 중 `GET` → `202 pending` / `IDLE`이거나 `jobId` 불일치 → `404 {"error":"job_not_found"}` / 뮤텍스 획득 실패 → `503 busy` / `jobId` 파라미터 누락 → `400`.

**불변식**
- 슬롯은 1개이며 `RUNNING`은 동시에 1건만 존재한다(동시 요청은 `429 ai_busy`).
- `DONE`·`ERROR` 결과는 다음 `POST`가 즉시 덮어쓴다. 클라이언트가 결과를 회수하지 않아도 슬롯이 고착되지 않는다.
- TTL 만료는 **`GET` 시점에만** 판정한다(별도 타이머 없음). 만료된 결과를 아무도 조회하지 않으면 다음 `POST`까지 `DONE`·`ERROR`로 남는다.
- 레이트 리밋(5초)은 상태 전이와 별도로 `POST` 접수 단계에서 먼저 판정한다(`429 rate limited`).

---

## 6. 위임 플래그 라이프사이클 (F-05, F-06)

**대상 코드**: `CL_CT10_ControlManager::requestReload()` · `CL_CT10_ControlManager::consumePendingReload()` · `CL_CT10_ControlManager::requestMotionSimApply()`

### 6.1 F-05 Pending Reload

```text
T-async (async_tcp)                          T-loop (loopTask)
─────────────────────────────────────────────────────────────────
[HTTP POST /api/v001/reload]
  requestReload()
    compare_exchange_strong(false, true)
    ├─ 실패(이미 true) ──► 409 Conflict
    └─ 성공 ──────────► 202 Accepted (< 1ms)
                                             (다음 루프)
                                             consumePendingReload()
                                               exchange(false) == true
                                               ├──► reloadAll()
                                               └──► applySystemRuntimeFromConfig()

isReloadPending() (상태 폴링)
  load(acquire) ──► true/false
```

### 6.2 F-06 Pending Motion.Sim Apply

```text
T-async (async_tcp)                          T-loop (CT10::tickLoop)
─────────────────────────────────────────────────────────────────
[HTTP POST /api/v001/motion]
  patchMotionFromJson() (메모리만)
  requestMotionSimApply()
    _pendingMotionSimApply.store(true)
  ──► 200 OK (< 5ms)
                                             (다음 제어 주기 ≤ 40ms)
                                             exchange(false) == true
                                               └──► applyMotionSimConfigToSim()
                                                    (s_stateMutex 보유 상태)
```

### 6.3 Batch D-1 Dirty 배치 소비

```text
markDirty("state")   ──┐
markDirty("metrics") ──┤  (각각 mutex 1회 = 4회)
markDirty("chart")   ──┤       ↓
markDirty("summary") ──┘  [D-1] 개선

CT10_WS_tick (T-loop)
  consumeAllDirty() 1회 = std::atomic<bool> exchange (mutex 0회)
    bit0=state, bit1=metrics, bit2=chart, bit3=summary
    각 pending 채널 true로 적립
```

### 6.4 Session Pause/Resume/Stop 위임 라이프사이클

**대상 코드**: `CL_CT10_ControlManager::pauseSession()` · `CL_CT10_ControlManager::resumeSession()` · `CL_CT10_ControlManager::stopSession()` · `060.store.js`

#### 6.4.1 Pause (T-async, `CT10::s_stateMutex` 보유)
```text
pauseSession()
  ├─ ① 검증: _session.type != NONE, _session.state == ACTIVE
  ├─ ② 백업 (_pausedExec):
  │     valid=true, runSource, profileIndex, override, profileSegRt, triggerRt
  ├─ ③ 물리 정지: sim.stop() + pwm 0%
  ├─ ④ 실행 상태 해제:
  │     overrideState = 0, runSource = NONE, curProfileIndex = -1, profileSegRt.index = -1
  │     (→ 다음 tick에서 decideRunSource = IDLE)
  ├─ ⑤ 세션 상태: _session.state = PAUSED, pausedAtMs = millis()
  └─ ⑥ Dirty: state/metrics
```

#### 6.4.2 Resume (T-async, `CT10::s_stateMutex` 보유)
```text
resumeSession()
  ├─ ① 검증: _session.state == PAUSED, _pausedExec.valid == true
  ├─ ② 일시정지 시간 계산: pauseDuration = millis() - pausedAtMs
  ├─ ③ 백업 복원: runSource, curProfileIndex, overrideState, profileSegRt, triggerRt
  ├─ ④ Smart Resume (PLAYLIST만):
  │     ├─ > 30분 (S_PAUSE_STEP_RESET_MS):  step=1, phaseStart=millis()
  │     ├─ 5~30분 (S_PAUSE_CONTINUE_MS):    phaseStart=millis() (step 유지)
  │     └─ < 5분:                            phaseStart += pauseDuration (연속 재개)
  ├─ ⑤ 세션 상태: _session.state = ACTIVE, _pausedExec.valid = false
  └─ ⑥ Dirty: state
```

#### 6.4.3 Stop (T-async, `CT10::s_stateMutex` 보유)
```text
stopSession()
  ├─ ① 멱등 확인: 이미 모든 상태가 NONE/IDLE이면 return false (no-op)
  ├─ ①' 예약 쉼 걸기: armScheduleHold() — 활성 예약 구간 안이면 그 schId를 구간 끝까지 쉼(§2 판정 표 9단계)
  ├─ ② 물리 정지: sim.stop() + pwm 0%
  ├─ ③ 위임 경로 정리 (재귀 mutex):
  │     ├─ overrideState.active → stopOverride()
  │     └─ runSource == USER_PROFILE → stopUserProfile()
  ├─ ④ 실행 상태 전체 리셋 (useProfileMode = false 포함, §2.4)
  ├─ ⑤ 세션 리셋: _session = 0, _session.type = NONE
  ├─ ⑥ NVS 해제: setManualSession(0, false) + setManualOvrSchedule(false)
  └─ ⑦ Monitor 로그 + Dirty: state/metrics/summary
```

- **호출 경로**: 사용자·AI 정지, 끄기 타이머 만료(`tickLoop`), 수동 프로그램 완료(`tickUserProfile` — 반복까지 끝나면), 세션 교체(`startSession` ①), `releaseToSchedule()`(정지 뒤 쉼 해제).
- **규칙 정지**(`onTriggerStop`, AUTOOFF_STOPPED)는 이 경로를 쓰지 않지만 같은 정리를 한다: `useProfileMode=false`, 예약 쉼 걸기, 세션 미러 종료(`SESSION_END` "규칙 정지"). 정지 표시·확인 절차는 그대로.

**Safe Resume 정책 (S-2)**:

| 일시정지 시간 | 정책 | 재개 시점 |
|---|---|---|
| `< 5분` | 연속 재개 | phaseStart 시프트 (일시정지 시간만큼) |
| `5~30분` | Step 유지, phase 재시작 | Step은 유지, 현재 Step 처음부터 |
| `> 30분` | Step 1 리셋 | Step 1 처음부터 |

#### 6.4.4 FE 세션 상태 반영 순서 (`060.store.js` `StoreBridge`)

- FE `SNW.Store.session`의 Writer는 `/ws/state` 수신 핸들러와 `StoreBridge.refreshNow()`(`GET /api/v001/state`) 두 경로다. 세션 제어 API(`CL_CT10_ControlManager::startSession`/`pause`/`resume`/`stop`) 응답 후 `refreshNow()`가 호출된다.
- **오래된 응답 폐기 규칙**: `refreshNow()`는 요청 시각(단조 시계)을 기록하고, 응답 도착 전에 `/ws/state` 메시지를 수신했다면 그 GET 응답을 Store에 반영하지 않는다. 요청 시점 스냅샷이 늦게 도착해 이후의 정지·전이 결과를 되돌리는 경합을 막는다(Mock 온라인 E2E O-2/O-5에서 실측: `GET` 요청 → `stop` → WS `COMPLETED` → `GET` 응답 `ACTIVE` 순으로 도착해 화면이 재생 중으로 남음).
- **진행 중 재호출 규칙**: `refreshNow()`는 자체 진행 상태를 두고, 조회 중에 다시 호출되면 기존 요청에 합치지 않고 현재 조회가 끝난 뒤 **새 GET을 1회 더** 보낸다. `_fetch`의 GET dedupe로 조작 이전에 보낸 요청을 재사용하면 요청 시각 판정이 틀어져 오래된 응답이 반영되기 때문이다(CI 온라인 E2E O-2 재실측, 회귀 O-2c가 dedupe 상황을 재현).
- WS 미연결(폴백 폴링) 상태에서는 WS 수신이 없으므로 `refreshNow()` 응답을 그대로 반영한다. 폐기된 응답 이후 상태는 다음 WS 푸시가 갱신한다.

---

## 7. AutoOff 래치 및 이벤트 상태

**대상 코드**: `_autoOffLatched` · `CL_CT10_ControlManager::ackEventState()` · `CL_CT10_ControlManager::checkTriggers()`

### 7.1 래치 해제 경로

`_autoOffLatched = false` 설정 위치 (모두 `CT10::s_stateMutex` 하):
1. `ackEventState()` — 사용자 ACK (`POST /api/v001/control/ack`, UI 모달 확인 버튼)
2. `setProfileMode()` — 모드 변경 (`POST /api/v001/control/mode`)
3. `startOverrideFixed()` / `applyManualResolved()` — 수동 개입

### 7.2 AutoOff offTime 재트리거 방지

- `_persistOffTimeLastYday` (CT10 멤버) — **yday 기반 1일 1회**
- 리셋 시점: 오직 `reloadAll()` (설정 재적용)
- **A-2**: 실행 소스가 다시 들어와도 리셋되지 않는 영속 필드로 두어, offTime 3초 주기 재트리거 루프를 막는다

### 7.3 이벤트 상태 hold/ACK

**대상 코드**: `S_EVENT_HOLD_MS` · `CL_CT10_ControlManager::ackEventState()`

| 상태 | hold | ACK 필수 | 해제 조건 |
|---|---|---|---|
| `AUTOOFF_STOPPED` | 3초 (`S_EVENT_HOLD_MS`) | 선택 | `CL_CT10_ControlManager::ackEventState()` / 사용자 재개 |
| `TIME_INVALID` | 3초 | ❌ | NTP 회복 |
| `ENV_PAUSED` | 없음 | ❌ | Pause 조건 모두 해소(자동 재개) |

### 7.4 Pause Reason 및 Stop Reason

**대상 코드**: `EN_CT10_pause_t` · `EN_CT10_reason_t` · `triggerRt.pauseMask`

#### 7.4.1 Pause Reason (`EN_CT10_pause_t`, `runCtx.pauseReason`)

| 값 | 이름 | 조건 | 해소 |
|:---:|---|---|---|
| 0 | `PAUSE_NONE` | - | - |
| 1 | `PAUSE_MOTION` | `pirPause.enabled && !isActive()` | 재실 감지 |
| 2 | `PAUSE_TEMP_LOW` | `tempLow.mode==PAUSE && tempC < threshold` | `tempC >= threshold + hysteresis` |
| 3 | `PAUSE_DI_LOW` | `diLow.mode==PAUSE && DI < threshold` | `DI >= threshold + hysteresis` |

**다중 Pause 래치** (`triggerRt.pauseMask`):
```text
MOTION = bit0, TEMP = bit1, DI = bit2
pauseMask == 0 일 때만 ENV_PAUSED 해소 (완전 재개)
대표 pauseReason 우선순위: MOTION > TEMP > DI
```

#### 7.4.2 Stop Reason (`EN_CT10_reason_t`, `runCtx.reason`)

| 값 | 이름 | 조건 | ACK |
|:---:|---|---|:---:|
| 9 | `AUTOOFF_TIMER` | `timerArmed && 순수 가동 분 >= timerMinutes` (아래 식) | ✅ |
| 10 | `AUTOOFF_TIME` | `offTime` 도달 (yday 1회) | ✅ |
| 11 | `USER_STOP` | 예약 쉼 — 활성 예약이 쉼 대상이라 IDLE(판정 9단계). 상태는 IDLE이며 AUTOOFF 래치가 아니다 | — (확인 불필요) |
| 12 | `TEMP_LOW_STOP` | `tempLow.mode==STOP && tempC < threshold` | ✅ |
| 13 | `DI_LOW_STOP` | `diLow.mode==STOP && DI < threshold` | ✅ |

- **규칙 타이머 순수 가동 시간**: `net = now − timerStartMs − (pausedAccumMs + 진행 중 pause 경과)`, `net/60000 ≥ timerMinutes`이면 `AUTOOFF_TIMER`. 남은 시간 표시(`getSessionAutoOffRemainSec`)도 같은 식을 쓴다.

---

## 8. E-2 분할 파일 상태 소유권

| 파일 | 소유 상태 | 공유 심볼 |
|---|---|---|
| `CT10_Ctl_Ctl_0204.cpp` | `_pendingMotionSimApply`, static wrapper | - |
| `CT10_Ctl_Ctl_Seg_0204.cpp` | `scheduleSegRt`, `profileSegRt`, `runCtx.activeSeg*` | - |
| `CT10_Ctl_Ctl_Ovr_0204.cpp` | `overrideState` | - |
| `CT10_Ctl_Ctl_Mode_0204.cpp` | `useProfileMode`, `curProfileIndex` | - |
| `CT10_Ctl_StMG_0204.cpp` | `runCtx` (decide/apply) | - |
| `CT10_Ctl_IOWS_0204.cpp` | `_dirty*`, `s_lastReloadOk`, WS static doc | - |
| `C10_Config_Sch_*` | 스케줄 CRUD | `G_C10_SCH_*` (Internal 헤더, **F-10**) |
| `C10_Config_UzProf_*` | 프로파일 CRUD | `G_C10_PROFILE_*` (Internal 헤더, **F-10**) |
| `C10_Config_WindDc_*` | 프리셋 CRUD | - |
| `TM10_TimeMg_0204.cpp` | SNTP 상태 | (모두 헤더 inline static) |
| `CT10_AI` (`CT10_Ctl_AIPrompt_0204.cpp`) | `s_cachedPrompt`, `s_cachedPromptMs`, `s_cachedSessionHash` (30초 캐시, `gemini_worker`·`async_tcp` 공유) | `s_promptCacheMutex` |
| `CT10_Ctl_AIAction_0204.cpp` | 14개 안전 도구 디스패처 (set_timer 포함, CT10 공개 함수 위임) | - |
| `W10_Web_Routes_AILive_0204.cpp` | Live 토큰 발급(일일 누적 오디오 1,800초 한도 판정)·사용량 기록 라우팅 핸들러 | - |
| `W10_Web_Gemini_0204.cpp` | AI 프록시 비동기 Job 슬롯 (`IDLE/RUNNING/DONE/ERROR`, 30s TTL, 전이 규칙 [§5.1](#51-w10-ai-프록시-job-슬롯-상태머신)) | `s_aiJobMutex` |

> **F-10 계약**: 분할 .cpp 간 공유 매크로는 `*_Internal_0204.h` 승격 필수. 파일 스코프 정의 금지.
