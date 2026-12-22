# STATE_0204.md — 상태 소유권 및 FSM 명세

> 버전: 문서 끝 개정 이력 표의 첫 행이 최신이다(제목에는 버전을 적지 않는다 — 0204_019_23 DS-01).

> **단일 기록자 원칙**: 각 런타임 상태 변수는 원칙적으로 단 하나의 태스크만 쓰기 권한을 가진다. 다중 태스크 쓰기 시 전용 뮤텍스 또는 `std::atomic`으로 격리.  
> F-01~F-10, I-1~I-6, N-1~N-4, A-1~A-3, B-1~B-6, C-1~C-8, D-1~D-5, E-1~E-10, E-2.1~E-2.7, F-1~F-10, Batch G 반영.  
> **파일명 정책**: 계약 문서 `_0204.md` 유지, 코드 참조 `_0204` 접미사.

---

## 🔍 AI 빠른 참조 (섹션 트리거)

| 변경 대상 | §섹션 |
|---|---|
| 상태 변수 소유권 매트릭스 | [§1](#1-상태-변수-소유권-및-접근-매트릭스) |
| runCtx FSM (7-State) | [§2.1](#21-상태-정의)~[§2.4](#24-batch-f-5-profile-fall-through-차단) |
| Session ↔ runCtx FSM 관계 (ADR-1) | [§2.5](#25-session-fsm--runctx-fsm-관계-adr-1-확정) |
| S10 물리 엔진 | [§3](#3-s10-시뮬레이션-물리-엔진-상태) |
| M10 PIR 단일 판정 (C-3) | [§3.1](#31-m10-모션-감지-상태-c-3-반영) |
| WF10 Wi-Fi / TM10 SNTP | [§4](#4-wf10-wi-fi-상태머신), [§5](#5-tm10-시간-동기화-상태) |
| W10 AI 프록시 Job 슬롯 (0204_015) | [§5.1](#51-w10-ai-프록시-job-슬롯-상태머신-0204_015) |
| 위임 플래그 라이프사이클 (F-05/F-06/D-1) | [§6.1](#61-f-05-pending-reload)~[§6.3](#63-batch-d-1-dirty-배치-소비) |
| Session Pause/Resume/Stop | [§6.4](#64-session-pauseresumestop-위임-라이프사이클) |
| AutoOff 래치·이벤트 ACK | [§7](#7-autooff-래치-및-이벤트-상태) |
| E-2 분할 파일 소유권 | [§8](#8-e-2-분할-파일-상태-소유권-신규) |


---

## 📋 목차 (Table of Contents)

1. [상태 변수 소유권 및 접근 매트릭스](#1-상태-변수-소유권-및-접근-매트릭스)
2. [CT10 메인 제어 상태머신 (7-State FSM)](#2-ct10-메인-제어-상태머신-7-state-fsm)
   - [2.1 상태 정의](#21-상태-정의)
   - [2.2 상태 전이 우선순위 (`decideRunSource`)](#22-상태-전이-우선순위-deciderunsource)
   - [2.3 상태 전이표](#23-상태-전이표)
   - [2.4 Batch F-5: profile fall-through 차단](#24-batch-f-5-profile-fall-through-차단)
   - [2.5 Session FSM ↔ runCtx FSM 관계 (ADR-1 확정)](#25-session-fsm--runctx-fsm-관계-adr-1-확정)
     - [2.5.1 이중 상태의 명확한 분리](#251-이중-상태의-명확한-분리)
     - [2.5.2 핵심 계약](#252-핵심-계약)
     - [2.5.3 세션 전이 매트릭스](#253-세션-전이-매트릭스)
     - [2.5.4 타임라인 예시 (PLAYLIST)](#254-타임라인-예시-playlist)
     - [2.5.5 금지 패턴](#255-금지-패턴)
3. [S10 시뮬레이션 물리 엔진 상태](#3-s10-시뮬레이션-물리-엔진-상태)
   - [3.1 M10 모션 감지 상태 (C-3 반영)](#31-m10-모션-감지-상태-c-3-반영)
4. [WF10 Wi-Fi 상태머신](#4-wf10-wi-fi-상태머신)
5. [TM10 시간 동기화 상태](#5-tm10-시간-동기화-상태)
   - [5.1 W10 AI 프록시 Job 슬롯 상태머신 (0204_015)](#51-w10-ai-프록시-job-슬롯-상태머신-0204_015)
6. [위임 플래그 라이프사이클 (F-05, F-06)](#6-위임-플래그-라이프사이클-f-05-f-06)
   - [6.1 F-05 Pending Reload](#61-f-05-pending-reload)
   - [6.2 F-06 Pending Motion.Sim Apply](#62-f-06-pending-motionsim-apply)
   - [6.3 Batch D-1 Dirty 배치 소비](#63-batch-d-1-dirty-배치-소비)
   - [6.4 Session Pause/Resume/Stop 위임 라이프사이클](#64-session-pauseresumestop-위임-라이프사이클)
7. [AutoOff 래치 및 이벤트 상태](#7-autooff-래치-및-이벤트-상태)
   - [7.1 래치 해제 경로](#71-래치-해제-경로)
   - [7.2 AutoOff offTime 재트리거 방지](#72-autooff-offtime-재트리거-방지)
   - [7.3 이벤트 상태 hold/ACK](#73-이벤트-상태-holdack)
8. [E-2 분할 파일 상태 소유권 (신규)](#8-e-2-분할-파일-상태-소유권-신규)
9. [개정 이력](#9-개정-이력)

---

## 1. 상태 변수 소유권 및 접근 매트릭스

| 상태 변수 | 단독 Writer | 허용 Reader | 보호 기제 | 비고 |
|---|---|---|---|---|
| `runCtx` | T-loop (`CT10::tickLoop`) | T-async (`exportStateJson_v02`), T-loop | `CT10::s_stateMutex` (100ms) | FSM 상태/이유/홀드 |
| `overrideState` | T-loop, T-async (`startOverride*`) | T-loop (`tickOverride`, `decideRunSource`) | `CT10::s_stateMutex` | 수동/오버라이드 |
| `autoOffRt` | T-loop (`tickLoop`) | T-loop | `CT10::s_stateMutex` | AutoOff 런타임 |
| `scheduleSegRt` / `profileSegRt` | T-loop (`tickSegmentSequence`) | T-loop | `CT10::s_stateMutex` | 세그먼트 스텝/경과 |
| `_persistOffTimeLastYday` | T-loop (`reloadAll` 리셋) | T-loop (`checkAutoOff`) | `CT10::s_stateMutex` | offTime 재트리거 방지 |
| `_autoOffLatched` | T-loop (발동 시 `true`), T-async (`POST /api/v001/control/ack` 해제 시 `false`) | T-loop (`decideRunSource`) | `CT10::s_stateMutex` | 사용자 확인 전 재진입 차단 |
| `_pendingMotionSimApply` | T-async (`requestMotionSimApply`) | T-loop (`tickLoop` 최상단) | `std::atomic<bool>` | **F-06** 위임 |
| `s_pendingReload` | T-async (`requestReload` CAS) | T-loop (`consumePendingReload`), 모든 태스크 (`isReloadPending`) | `std::atomic<bool>` | **F-05, I-1** |
| `s_lastReloadOk` | T-loop (`reloadAll`) | T-async, 모든 태스크 | `std::atomic<bool>` | **N-1** 성공/실패 |
| `sim.*` | T-loop (`tickLoop`), T-loop (`patchSimFromJson` 경유) | T-async (`exportSimJson` 경유) | `S10::_recursiveMutex` (100ms) | **A-2** 위임 필수 |
| `_pir`, `_state` (M10) | T-async (`notifyPIRDetected`), T-loop (`tick`) | T-loop (`isActive`, `toJson`) | `M10::s_stateMutex` (100ms) | **A-2** 위임 필수. **[C-3]** `isActive()` 판정은 `_state.pirActive` 단일 — `lastChange_ms` 재계산 금지 (2×hold 버그) |
| `s_state` (N10) | T-loop (CT10 setter / `tick` flush) | T-async (`getState`, `toJson`) | `N10::s_mutex` (100ms) | NVS 런타임 |
| `s_dirty.runtime` (N10) | T-loop (setter 호출 시 `true`) | T-loop (`tick` flush 시 `false`) | `N10::s_mutex` | **F-04** 게이트 |
| `s_staConnected` (WF10) | T-sys_evt (이벤트), T-wf (`startSTA`) | T-loop (LED), T-async | `std::atomic<bool>` (**D-4**) | Wi-Fi 연결 |
| `s_timeValid`, `s_wifiUp` (TM10) | T-sys_evt, T-wf, T-loop (`tick`) | 모든 태스크 | `TM10::s_mutex` | **F-01** NTP |
| `g_A20_config_root` | T-loop (`reloadAll` 스왑) | 모든 태스크 (`getRootSnapshot`) | `s_rootSwapMux` | LittleFS 루트 |
| `_dirtyState/Metrics/Chart/Summary` (CT10) | T-loop/T-async (`markDirty`), T-loop (`consumeAllDirty` 소비) | T-loop (`CT10_WS_tick`) | `std::atomic<bool>` (lock-free, `tickLoop` 재귀 데드락 방지) | WS 채널 dirty |
| `_session` | T-async (start/pause/resume/stop) | T-async (`exportStateJson_v02`), T-loop | `CT10::s_stateMutex` | **mirror 전용** — FSM 결정 미참여 (ADR-1) |
| `_pausedExec` | T-async (`pauseSession`) | T-async (`resumeSession`) | `CT10::s_stateMutex` | Pause 시 실행 컨텍스트 백업 |
| `_session.payload.playlist.profileName` | T-async (`startSession` PLAYLIST) | T-async (`exportStateJson_v02`) | `CT10::s_stateMutex` | NowPlaying Bar 제목 (Phase 3) |
| `_session.payload.playlist.currentStepStartMs` | T-loop (startSession), T-async (pause/resume 시 시프트) | T-async (`exportStateJson_v02`) | `CT10::s_stateMutex` | stepRemainSec 계산 기준점 |
| `runCtx.state` | T-loop (`applyDecision`) | T-async (`exportStateJson_v02`), T-loop | `CT10::s_stateMutex` | FSM 실제 상태 (session과 별개) |
| `s_aiDailyUsage` (N10) | T-async (`reportAIUsage`, `resetAICost`) | T-async (`getAIDailyUsage`) | `N10::s_mutex` | 당일 비용 누적 및 자정 자동 리셋 (NVS 4키 영구화) |
| `s_promptCache` (CT10_AI) | T-async (`buildAIPromptStrict`) | T-async | 30초 유효 타임스탬프 | I2C 센서 블로킹 및 힙 파편화 방지 |
| `runtimeAutoOff` (CT10 `_session.runtimeAutoOffMin`, `runtimeAutoOffStartMs`) | T-async (`setSessionAutoOff`, `POST /control/timer`, `AI set_timer`), T-loop (`tickLoop` 만료) | T-async (`getTimerDurationMin`, `getSessionAutoOffRemainSec`), T-loop | `CT10::s_stateMutex` | 하드웨어 백엔드 타이머 런타임 상태 (만료 시 stopSession + setAutoComfort(false)) |
| `s_autoComfortEnabled` (CT10) | T-async (`POST /comfort/auto`), T-loop (`begin()`) | T-loop (`tickAutoComfort`), T-async (`GET /comfort/auto`) | `CT10::s_stateMutex` + NVS | Comfort 자동 모드 활성 플래그 |
| `runCtx.pauseReason` | T-loop (`applyDecision`) | T-async (`exportStateJson_v02`) | `CT10::s_stateMutex` | **ENV_PAUSED 상태에서만 유효** |
| `triggerRt.pauseMask` | T-loop (`checkTriggers`) | T-loop | `CT10::s_stateMutex` | **다중 Pause 비트마스크 (MOTION=1, TEMP=2, DI=4)** |
| `_session.rule` | T-async (`initRuleFrom*`) | T-loop (`checkTriggers`), T-async (`exportStateJson_v02`) | `CT10::s_stateMutex` | **세션 스냅샷 (세션 중 불변)** |
| `triggerRt.pauseBypassUntilMs` | T-async (`resumeSession`) | T-loop (`checkTriggers`) | `CT10::s_stateMutex` | **수동 재개 1시간 유예 만료 시각** |
| `_session.autoSwitchReason` | T-loop (`tickAutoComfort`, `tickRuleComfort`) | T-async (`exportStateJson_v02`) | `CT10::s_stateMutex` | **AUTO 프리셋/스타일 전환 사유**, 규칙 스마트 쾌적 개입 시 `rule_comfort_style:<이전>-><추천>` (0204_019) |
| `_session.trigger` | T-async (`startSession`), T-loop (`tickAutoComfort` 상시 감시 기동 → 3), T-async·T-loop (`markUserManualChange` → 1) | T-async (`exportStateJson_v02`, 모니터 이벤트), T-loop (`tickAutoComfort`, 예약 표시 계산) | `CT10::s_stateMutex` | **AUTO 세션(4·5) 중 사용자 프리셋·스타일 변경·오버라이드 시 1(MANUAL)로 전환, `type` 유지** — 이후 AUTO 재평가 생략 (CONTRACT `[PAUSE-STOP-6]`, 0204_019) |
| `triggerRt.rc*` (`rcLastEvalMs`, `rcPaused`, `rcLastAction`, `rcStyle`, `rcRecStyle`) | T-loop (`tickRuleComfort`, `applySegmentOn` 읽기), T-async·T-loop (`applyRuleToTriggerRt` 초기화, `resumeSession` 평가 시각 재설정, `markUserManualChange` → `rcPaused`, `startSession` PRESET `ruleComfortPaused`) | T-async (`exportStateJson_v02` → `control.session.ruleComfort`), T-loop | `CT10::s_stateMutex` | **규칙 스마트 쾌적 런타임** — 실행 단위(PRESET 세션·프로필·스케줄 실행) 수명. `triggerRt` 초기화 시 함께 리셋 (0204_019) |
| `s_uploadOwner` (W10) | T-async (`routeUpload`, `routeUpdate`, `onDisconnect`) | T-async (`routeUpload`, `routeUpdate`) | T-async 단일 태스크 | **업로드/OTA 단일 세션 점유 포인터 (`429` busy 및 비정상 종료 시 자동 해제)** |
| `s_aiJob` (W10 `ST_W10_AiJobSlot_t`: `state`, `jobId`, `enqueuedMs`, `finishedMs`, `httpStatus`, 요청·응답 버퍼) | T-async (`POST /ai/gemini` 접수 → `RUNNING`, `GET ?jobId=` TTL 만료 → `IDLE`), T-ai (`gemini_worker` 처리 완료 → `DONE`/`ERROR`) | T-async (`GET ?jobId=` 폴링) | `W10::s_aiJobMutex` (100ms) | 단일 슬롯. 전이 규칙 [§5.1](#51-w10-ai-프록시-job-슬롯-상태머신-0204_015) (0204_015) |

---

## 2. CT10 메인 제어 상태머신 (7-State FSM)

### 2.1 상태 정의

1. **`EN_CT10_STATE_IDLE`**: 대기 (팬 정지)
2. **`EN_CT10_STATE_OVERRIDE`**: 수동/강제 풍속 실행
3. **`EN_CT10_STATE_PROFILE_RUN`**: 사용자 프로파일 시퀀스 실행
4. **`EN_CT10_STATE_SCHEDULE_RUN`**: 요일/시간 스케줄 세그먼트 실행
5. **`EN_CT10_STATE_AUTOOFF_STOPPED`**: Stop 래치 (사용자 ACK 필요)
6. **`EN_CT10_STATE_TIME_INVALID`**: NTP 미동기로 스케줄 판정 불가
7. **`EN_CT10_STATE_ENV_PAUSED`**: 환경 일시정지 (P1/P2/P3 통합, 자동 재개) — **v3.7 신규**

> **`EN_CT10_STATE_MOTION_BLOCKED = 4`**: **v3.7에서 제거/예약** — `ENV_PAUSED(7) + pauseReason=MOTION`으로 통합.

### 2.2 상태 전이 우선순위 (`decideRunSource`)

```text
[1] overrideState.active                → OVERRIDE
[2] _autoOffLatched                     → AUTOOFF_STOPPED (Stop 래치)
[3] checkTriggers() == STOP             → AUTOOFF_STOPPED (TEMP_LOW_STOP / DI_LOW_STOP)
[4] checkTriggers() == PAUSE            → ENV_PAUSED (pauseMask != 0)
[5] ENV_PAUSED 상태 + 모든 조건 해소     → 재개 (계속 진행)
[6] useProfileMode + profile 유효         → PROFILE_RUN
[7] useProfileMode + profile 미선택       → IDLE (F-5)
[8] !TM10::isTimeValid()                → TIME_INVALID
[9] findActiveScheduleIndex() >= 0       → SCHEDULE_RUN
[10] else                               → IDLE
```

### 2.3 상태 전이표

| From | To | 조건 | 부수효과 | 이탈 |
|---|---|---|---|---|
| Any | OVERRIDE | 수동 API 호출 | 세그먼트 런타임 클리어, 팬 즉시 구동 | 시간 만료/명시 정지 |
| Any | AUTOOFF_STOPPED | 타이머/offTime/offTemp | `sim.stop()`, `_autoOffLatched=true` | `ackEvent`/`setMode`/`startOverride` |
| Any | MOTION_BLOCKED | `isMotionBlocked()` | `sim.stop()` | 재실 감지 회복 |
| Any | TIME_INVALID | NTP 미동기 + 스케줄 진입 | `sim.stop()`, 3초 홀드 | `s_timeValid=true` |
| Any | SCHEDULE_RUN | 활성 시간대 + 재실 | 세그먼트 시퀀스, PWM | 스케줄 종료/모션 차단 |
| Any | PROFILE_RUN | 프로파일 모드 + 재실 | 프로파일 시퀀스 | 종료/수동 정지 |
| Any | IDLE | 모든 활성 조건 부재 | `sim.stop()` | 이벤트 발생 |

> **부수효과 분리**: `applyDecision()`만 `runCtx.state` 갱신. 각 `tickOverride/tickSchedule`은 결정 상태에 따른 연산만.

### 2.4 Batch F-5: profile fall-through 차단

- **이전**: `useProfileMode=true` + `curProfileIndex<0` 시 schedule 블록으로 fall-through
- **이후**: profile mode + 미선택 시 명시적 IDLE 반환
- **근거**: 사용자가 profile 모드를 선택했다면 schedule 실행은 UX 위반

---


## 2.5 Session FSM ↔ runCtx FSM 관계 (ADR-1 확정)

### 2.5.1 이중 상태의 명확한 분리

| 계층 | 상태 | 소유 | 목적 |
|---|---|---|---|
| **`runCtx.state`** | `EN_CT10_STATE_*` (7종) | T-loop (`applyDecision`) | **제어 로직 판단** — 팬 on/off, override/schedule 결정 |
| **`_session.state`** | `EN_SESSION_runtime_t` (3종) | T-async (`start/pause/resume/stop`) | **API 응답 계층** — 프론트 NowPlaying Bar |

### 2.5.2 핵심 계약
1. `decideRunSource()`는 **절대 `_session`을 참조하지 않음**.
2. `_session`은 `startSession`에서 위임된 실행 컨텍스트(`runSource`/`overrideState`/`curProfileIndex`)의 "사용자 명시 세션 여부"만 미러링.
3. `_session.trigger`: 1=MANUAL, 2=SCHEDULE, 3=AUTO_COMFORT (Comfort 자동 모드에 의한 세션 기동 식별), 4=MANUAL_AUTO_FULL, 5=MANUAL_AUTO_SELECT. AUTO 세션(4·5)은 사용자 프리셋·스타일 변경·오버라이드 시 1로 전환된다(§1, 0204_019).
4. **하드웨어 타이머 만료 (Stage 10.1)**: `runtimeAutoOffMin` 경과 시 `runCtx.reason = EN_CT10_REASON_AUTOOFF_TIMER` (9) 설정 후 `stopSession()` 및 `setAutoComfort(false)`를 호출하여 Comfort 자동 모드를 영구 해제한다.
5. 따라서 **FSM이 IDLE이어도 `_session.state=PAUSED`일 수 있음** (pause 시 실행 상태 해제 → FSM IDLE, 하지만 _session은 PAUSED 유지).
6. **resume 시**:
   - `_pausedExec.valid == true` → 실행 컨텍스트 복원 → 다음 tick에서 FSM이 OVERRIDE/PROFILE_RUN 진입
   - `_session.state = ACTIVE`

### 2.5.3 세션 전이 매트릭스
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

### 2.5.4 타임라인 예시 (PLAYLIST)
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

### 2.5.5 금지 패턴
- ❌ `decideRunSource`에서 `_session.state` 조건 분기
- ❌ `_session.state == ACTIVE`일 때 `overrideState.active` 자동 설정 (이미 위임 시점에 설정됨)
- ❌ `_session` 직접 쓰기 (반드시 startSession/pauseSession 경유)

## 3. S10 시뮬레이션 물리 엔진 상태

| 상태 필드 | Writer | 전이 조건 |
|---|---|---|
| `active` | CT10 (`applyResolvedWind`/`stop`) | 상위 FSM 종속 |
| `fanPowerEnabled` | CT10/Web API | 전원 토글 |
| `phase` (CALM/NORMAL/STRONG) | `updatePhase()` | `_tickNowSec - phaseStartSec ≥ phaseDurationSec` |
| `gustActive` | `updateGust()` | rate 기반 확률 판정 |
| `thermalActive` | `updateThermal()` | rate 기반 확률 판정 |
| `s_chartBuffer[120]` | `tick()` (`_recursiveMutex` 내) | 1Hz/2Hz 샘플 |
| `s_chartHead`, `s_chartCount` | `tick()`, `toChartJson` | 링버퍼 삽입/상한 120 |

**불변식 (Invariants)**:
- `currentWindSpeed ∈ [G_S10_WIND_MIN_MS, G_S10_WIND_MAX_MS]` = `[0.2, 11.0]` m/s (**Batch C 상수**)
- `s_chartCount ≤ CHART_CAPACITY (= 120)`
- **Batch D-5**: `toChartJson` static `s_snapshot[120]`은 `_recursiveMutex` 보유 중 채우고, 락 해제 후 읽음

---

## 3.1 M10 모션 감지 상태 (C-3 반영)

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

**타임라인 (이전 버그)**:
```
t=120s  : pirActive=false, lastChange=120s
t=120s+ : isActive()==true (lastChange 기준 120s 미경과) ← 2×버그
t=240s  : isActive()==false
```

---

## 4. WF10 Wi-Fi 상태머신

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
- 재연결 백오프: `G_WF10_BACKOFF_INIT_MS=500` × `G_WF10_BACKOFF_MUL=2` → `G_WF10_BACKOFF_MAX_MS=4000` 상한 (**C-8**)

---

## 5. TM10 시간 동기화 상태

- `s_timeValid`: 유효 시간 (2023-11-15 이후) 여부
- `s_timeSyncedRecently`: 최근 10분 (`G_TM10_SYNC_RECENT_WINDOW_MS`) 내 동기화 성공
- `s_waitingCallback`: SNTP 응답 대기 (15초 초과 시 다음 fallback 서버)
- `s_wifiUp == false` 시 SNTP 실행 안 함
- **Batch C**: `_isTimeSane()`이 `A20_Const::G_TIME_EPOCH_SANE_MIN` / `G_TIME_YEAR_MIN/MAX` 사용

## 5.1 W10 AI 프록시 Job 슬롯 상태머신 (0204_015)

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

#### 6.4.1 Pause (T-async, `s_stateMutex` 보유)
```text
pauseSession()
  ├─ ① 검증: _session.type != NONE, _session.state == ACTIVE
  ├─ ② 백업 (_pausedExec):
  │     valid=true, runSource, profileIndex, override, profileSegRt, autoOffRt
  ├─ ③ 물리 정지: sim.stop() + pwm 0%
  ├─ ④ 실행 상태 해제:
  │     overrideState = 0, runSource = NONE, curProfileIndex = -1, profileSegRt.index = -1
  │     (→ 다음 tick에서 decideRunSource = IDLE)
  ├─ ⑤ 세션 상태: _session.state = PAUSED, pausedAtMs = millis()
  └─ ⑥ Dirty: state/metrics
```

#### 6.4.2 Resume (T-async, `s_stateMutex` 보유)
```text
resumeSession()
  ├─ ① 검증: _session.state == PAUSED, _pausedExec.valid == true
  ├─ ② 일시정지 시간 계산: pauseDuration = millis() - pausedAtMs
  ├─ ③ 백업 복원: runSource, curProfileIndex, overrideState, profileSegRt, autoOffRt
  ├─ ④ Smart Resume (PLAYLIST만):
  │     ├─ > 30분 (S_PAUSE_STEP_RESET_MS):  step=1, phaseStart=millis()
  │     ├─ 5~30분 (S_PAUSE_CONTINUE_MS):    phaseStart=millis() (step 유지)
  │     └─ < 5분:                            phaseStart += pauseDuration (연속 재개)
  ├─ ⑤ 세션 상태: _session.state = ACTIVE, _pausedExec.valid = false
  └─ ⑥ Dirty: state
```

#### 6.4.3 Stop (T-async, `s_stateMutex` 보유)
```text
stopSession()
  ├─ ① 멱등 확인: 이미 모든 상태가 NONE/IDLE이면 return false (no-op)
  ├─ ② 물리 정지: sim.stop() + pwm 0%
  ├─ ③ 위임 경로 정리 (재귀 mutex):
  │     ├─ overrideState.active → stopOverride()
  │     └─ runSource == USER_PROFILE → stopUserProfile()
  ├─ ④ 실행 상태 전체 리셋
  ├─ ⑤ 세션 리셋: _session = 0, _session.type = NONE
  ├─ ⑥ NVS 해제: setManualSession(0, false) + setManualOvrSchedule(false)
  └─ ⑦ Monitor 로그 + Dirty: state/metrics/summary
```

**Safe Resume 정책 (S-2)**:

| 일시정지 시간 | 정책 | 재개 시점 |
|---|---|---|
| `< 5분` | 연속 재개 | phaseStart 시프트 (일시정지 시간만큼) |
| `5~30분` | Step 유지, phase 재시작 | Step은 유지, 현재 Step 처음부터 |
| `> 30분` | Step 1 리셋 | Step 1 처음부터 |

#### 6.4.4 FE 세션 상태 반영 순서 (`060.store.js` `StoreBridge`, 0204_017 P5)

- FE `SNW.Store.session`의 Writer는 `/ws/state` 수신 핸들러와 `StoreBridge.refreshNow()`(`GET /api/v001/state`) 두 경로다. 세션 제어 API(`startSession`/`pause`/`resume`/`stop`) 응답 후 `refreshNow()`가 호출된다.
- **오래된 응답 폐기 규칙**: `refreshNow()`는 요청 시각(단조 시계)을 기록하고, 응답 도착 전에 `/ws/state` 메시지를 수신했다면 그 GET 응답을 Store에 반영하지 않는다. 요청 시점 스냅샷이 늦게 도착해 이후의 정지·전이 결과를 되돌리는 경합을 막는다(Mock 온라인 E2E O-2/O-5에서 실측: `GET` 요청 → `stop` → WS `COMPLETED` → `GET` 응답 `ACTIVE` 순으로 도착해 화면이 재생 중으로 남음).
- **진행 중 재호출 규칙**: `refreshNow()`는 자체 진행 상태를 두고, 조회 중에 다시 호출되면 기존 요청에 합치지 않고 현재 조회가 끝난 뒤 **새 GET을 1회 더** 보낸다. `_fetch`의 GET dedupe로 조작 이전에 보낸 요청을 재사용하면 요청 시각 판정이 틀어져 오래된 응답이 반영되기 때문이다(CI 온라인 E2E O-2 재실측, 회귀 O-2c가 dedupe 상황을 재현).
- WS 미연결(폴백 폴링) 상태에서는 WS 수신이 없으므로 `refreshNow()` 응답을 그대로 반영한다. 폐기된 응답 이후 상태는 다음 WS 푸시가 갱신한다.

---

## 7. AutoOff 래치 및 이벤트 상태

### 7.4 Pause Reason 및 Stop Reason (v3.7 Phase 2)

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
| 9 | `AUTOOFF_TIMER` | `timerArmed && elapsedMin >= timerMinutes` | ✅ |
| 10 | `AUTOOFF_TIME` | `offTime` 도달 (yday 1회) | ✅ |
| 11 | `USER_STOP` | `stopSession()` 명시 호출 | ✅ |
| 12 | `TEMP_LOW_STOP` | `tempLow.mode==STOP && tempC < threshold` | ✅ |
| 13 | `DI_LOW_STOP` | `diLow.mode==STOP && DI < threshold` | ✅ |

#### 7.4.3 `autoOffRt` → `triggerRt` 이관

| 기존 `autoOffRt` | 신규 `triggerRt` | 비고 |
|---|---|---|
| `timerArmed`/`timerStartMs`/`timerMinutes` | 동일 | - |
| `offTimeEnabled`/`offTimeMinutes` | 동일 | - |
| `offTimeLastYday`/`offTimeLastMin` | 동일 | 참고용 (실 트리거 방지는 `_persistOffTimeLastYday`) |
| `offTempEnabled`/`offTemp` | 제거 | `rule.tempLow`로 이관 |
| (없음) | `pauseMask` (uint8) | 신규 비트마스크 |
| (없음) | `lastCheckTempC` (float) | 신규 |
| (없음) | `lastCheckDI` (float) | 신규 |
| (없음) | `lastEnvCheckMs` (uint32) | 신규 1초 게이트 |

### 7.1 래치 해제 경로

`_autoOffLatched = false` 설정 위치 (모두 `s_stateMutex` 하):
1. `ackEventState()` — 사용자 ACK (`POST /api/v001/control/ack`, UI 모달 확인 버튼)
2. `setProfileMode()` — 모드 변경 (`POST /api/v001/control/mode`)
3. `startOverrideFixed()` / `applyManualResolved()` — 수동 개입

### 7.2 AutoOff offTime 재트리거 방지

- `_persistOffTimeLastYday` (CT10 멤버) — **yday 기반 1일 1회**
- 리셋 시점: 오직 `reloadAll()` (설정 재적용)
- **A-2**: 이전 `autoOffRt.offTimeLastYday`는 source 재진입 시 매번 리셋되어 3초 주기 무한 루프 위험 → 영속 필드로 승격

### 7.3 이벤트 상태 hold/ACK

| 상태 | hold | ACK 필수 | 해제 조건 |
|---|---|---|---|
| `AUTOOFF_STOPPED` | 3초 (`S_EVENT_HOLD_MS`) | 선택 | `ackEvent` / 사용자 재개 |
| `TIME_INVALID` | 3초 | ❌ | NTP 회복 |
| `MOTION_BLOCKED` | 없음 | ❌ | 재실 감지 |

---

## 8. E-2 분할 파일 상태 소유권 (신규)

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
| `CT10_Ctl_AIPrompt_0204.cpp` | `s_promptCache`, `s_promptCacheValidUntil` (30초 캐시) | - |
| `CT10_Ctl_AIAction_0204.cpp` | 13개 안전 도구 디스패처 (set_timer 포함, CT10 공개 함수 위임) | - |
| `W10_Web_Routes_AILive_0204.cpp` | Live 토큰 / 30분 상한 판정 및 일일 비용 라우팅 핸들러 | - |
| `W10_Web_Gemini_0204.cpp` | AI 프록시 비동기 Job 슬롯 (`IDLE/RUNNING/DONE/ERROR`, 30s TTL, 전이 규칙 [§5.1](#51-w10-ai-프록시-job-슬롯-상태머신-0204_015)) | `s_aiJobMutex` |

> **F-10 계약**: 분할 .cpp 간 공유 매크로는 `*_Internal_0204.h` 승격 필수. 파일 스코프 정의 금지.

---

## 9. 개정 이력

| 날짜 | 버전 | 변경 내용 | 작성자 |
|---|---|---|---|
| **2026-12-23** | **v3.20** | **제목 정리 (0204_019_23)**: 계약 문서 제목에서 버전 표기 제거(버전 원천 = 개정 이력 첫 행, `BL-024`). 상태·Writer 변경 없음(`/diag` `stack_hwm`은 저장 상태가 아닌 요청 시 계산값) | Claude Code |
| **2026-12-22** | **v3.19** | **규칙 스마트 쾌적 런타임 · AUTO 수동 전환 소유권 (0204_019_10)**: §1에 `_session.trigger`(수동 전환 Writer `markUserManualChange`)·`triggerRt.rc*`(규칙 스마트 쾌적 런타임, 실행 단위 수명) 행 추가, `_session.autoSwitchReason` Writer에 `tickRuleComfort` 추가. §2.5.2 `trigger` 열거값 4·5 보완(기존 누락) | Claude Code |
| **2026-12-22** | **v3.18** | **AI 프록시 Job 슬롯 상태 명세 보완 (0204_018) — 동작 변경 없음**: §1 `s_aiJob` 소유권 행, §5.1 상태 전이표·조회 응답·불변식 신설(0204_015 구현 기준 문서화). 타 계약 문서 변경 없음 | Claude Code |
| **2026-12-21** | **v3.17** | **FE 세션 상태 경합 수정 보완 (0204_017 P6)**: §6.4.4에 진행 중 재호출 규칙 추가 — `refreshNow()`가 진행 중 재호출을 기존 요청에 합치지 않고 종료 후 새 GET 1회 재조회(`_fetch` GET dedupe로 조작 이전 요청이 재사용돼 v3.16 판정이 우회되던 경우, CI에서 재발 실측) | Claude Code |
| **2026-12-21** | **v3.16** | **FE 세션 상태 경합 수정 (0204_017 P5)**: §6.4.4 신설 — `StoreBridge.refreshNow()`가 요청 이후 `/ws/state`를 수신하면 늦게 도착한 `GET /state` 응답을 폐기(정지·reset 결과가 오래된 스냅샷으로 되돌아가는 경합, CI 온라인 E2E에서 실측). 펌웨어 FSM·단일 Writer 무변경 | Claude Code |
| **2026-12-21** | **v3.15** | **도구 체계 개정 (0204_017 P4) — 상태 계약 변경 없음**: FE 빌드 파이프라인(esbuild Minify·결정적 gzip·내용 해시 캐시 버스팅·번들 예산 `strict`) 개정에 따른 CBD 6문서 동시 개정 기록. RunCtx FSM·단일 Writer·위임 플래그·AutoOff 래치 무변경 | Claude Code |
| **2026-11-22** | **v3.14** | **`_dirty*` 4플래그 Lock-Free(`std::atomic<bool>`) 전환 반영**: §1/§6.3 `markDirty()`·`consumeAllDirty()`의 `s_stateMutex` 의존 제거(`acquire`/`release`/`acq_rel`, `tickLoop` 내 재귀 데드락 해소) | Antigravity AI |
| **2026-11-21** | **v3.13** | **FE 세션 정규화·초기 상태 동기화 규약 반영**: `060.store.js` `normalizeSession()` `active` 추론 규약(`s.active !== undefined ? Boolean(s.active) : true`), `StoreBridge.start()` 초기 `refreshNow()`, `999a.nowplaying.js` 초기 `render()` 보장 명시 | Antigravity AI |
| **2026-11-21** | **v3.12** | **AI 프록시 비동기 Job 상태 소유권 반영 (0204_015)**: §8 `W10_Web_Gemini_0204.cpp` Job 슬롯(`IDLE`/`RUNNING`/`DONE`/`ERROR`, 30s TTL) 및 `s_aiJobMutex` 소유권 추가 | Antigravity AI |
| **2026-11-20** | **v3.11** | **시간·네트워크 상수 SSOT 및 하위 호환 정리 확인**: `TM10` 기본 서버 `kr.pool.ntp.org`·TZ `Asia/Seoul` `A20_Const` 상수 일원화 및 `TM10_*` 전역 호환 함수 제거 확인 (FSM 상태/전이 변경 없음) | Antigravity AI |
| **2026-11-18** | **v3.10** | **FE/오프라인 AI·NowPlaying·AUTO_SELECT 상태 규약 현행화 (0204_014_20/21)**: `AUTO_SELECT` `PLAYLIST` 실행 시 프로필 고유 `rule` 보존(`hasExplicitRule` 없을 때 덮어쓰기 방지), `#/ai` 뷰 상태 `body.is-ai-page` 추가, `998.offline_0204.js` `AUTO_SELECT` 센서 기반 스타일 상태 전이 반영 | Antigravity AI |
| **2026-11-18** | **v3.9** | **Stage 12~13 웹 API 상태 소유권 현행화 (0204_014_19)**: §1 `s_uploadOwner` 단일 업로드/OTA 점유 상태(`onDisconnect` 자동 해제) 추가, `/ai/execute-action` 응답 `session.type`(숫자)+`typeName`(문자열) 계약 통일 | Antigravity AI |
| **2026-11-17** | **v3.8** | **FE Core·Offline 클라이언트 상태 정합성 반영 (0204_014_18_02)**: `SNW.Offline.active`/`setActive()` 단일 진실 소스, `runtime.control.profileMode` 통합, `runtime.timer` 만료 시 `AUTOOFF_STOPPED(5)`/`AUTOOFF_TIMER(9)` 전이, `snw:levelchange` 상태 동기화 | Antigravity AI |
| **2026-11-14** | **v3.7** | **Phase 2 — Pause/Stop 이원화 + ENV_PAUSED 통합**: §1 `runCtx.pauseReason`/`triggerRt.pauseMask`/`_session.rule`/`pauseBypassUntilMs`/`autoSwitchReason` 필드 추가, §2.1 `ENV_PAUSED(7)` 신규 & `MOTION_BLOCKED` 제거, §2.2 `checkTriggers` 우선순위 재정의, §7.4 신규 (Pause/Stop reason enum, `pauseMask` 래치, `autoOffRt`→`triggerRt` 이관) | Antigravity AI |
| **2026-11-10** | **v3.6** | **웹 UI/UX 클라이언트 상태 관리 및 히스토리/스튜디오 격리 규정 (b3d06c2)**: 모니터 '히스토리' 탭의 타임라인 레인 분기(lane 0/1) 순수 뷰 상태 격리, Wind Studio 진입 시 바텀바 뷰 상태와 AI FAB 토글 상태 무결성 확인, `SNW.CFG.LS_KEY` 내 AI 키 통합에 따른 단일 클라이언트 상태 소유권 보장 | Antigravity AI |
| **2026-11-09** | **v3.5** | **Stage 10.1 결함 패치 및 하드웨어 백엔드 타이머 구현 (0204_013_20_02)**: `runtimeAutoOff` 백엔드 소유권 확장, `EN_CT10_TRIGGER_AUTO_COMFORT=3` 세션 트리거 추가, 타이머 만료 시 정지 사유 9번(AUTOOFF_TIMER) 및 `setAutoComfort(false)` 부수효과 명세, 13개 안전 도구 현행화 | Antigravity AI |
| **2026-11-09** | **v3.4** | **Stage 10 IA 재설계 및 Comfort 자동 모드 (0204_013)**: §1 `s_autoComfortEnabled` NVS 소유권 및 접근 매트릭스 명세 반영 | Antigravity AI |
| **2026-11-09** | **v3.3** | **AI 빠른 참조 §링크 강화 (Phase B)**: TOC anchor 기반 [§N.M](#anchor) 자동 변환, src/v0204/tools/enhance_index_links_0204.py 추가, --verify로 anchor 유효성 검증 | Antigravity AI |
| **2026-11-08** | **v3.2** | **통합 감사 28대 이슈 해결 상태 정합성 반영 (0204_012)**: 오프라인 FSM 종료 이유 'POWER_OFF' ➔ 'NONE' C++ SSOT 일치, `ST_A20_ScheduleSegment_t` 독립 구조체 유지로 오버로드 충돌 방지, `_persistOffTimeLastYday` 리셋 무결성 보장, `C10_Config_Sch_Internal_0204.h` 안전 인라인 브릿지 명세 | Antigravity AI |
| **2026-11-06** | **v3.1** | **Stage 8 AI 제어 및 Live 음성 상태 소유권 반영**: §1 3행 확장(`s_aiDailyUsage`, `s_promptCache`, `runtimeAutoOff`), §8 분할 소유권에 AI 프롬프트/액션/라우트 모듈 3종 추가, 자정 리셋 및 30분 상한 상태 수명주기 명시 | Antigravity AI |
| **2026-11-05** | **v3.0** | **Phase 1~6 통합 (v0204_011) — Session 위임 엔진 반영**: §1 5행 확장 (`_session`, `_pausedExec`, `profileName`, `currentStepStartMs`, `runCtx.state` vs `_session.state`), §2.5 신규 (Session FSM ↔ runCtx FSM 관계, ADR-1), §6.4 신규 (Pause/Resume/Stop 위임 라이프사이클, Smart Resume). | Antigravity AI |
| 2026-10-27 | v2.5 | Batch H 웹 UI 고도화/오프라인 로더 동기화 상태 무결성 확인 (C++ FSM 변경 없음) | Antigravity AI |
| 2026-10-26 | v2.4 | **Batch G — §1 M10 `_state.pirActive` 판정 규약 명시, §3.1 신규 (C-3 타임라인)** | Antigravity AI |
| 2026-10-21 | v2.3 | AutoOff 래치 해제 엔드포인트 `/control/ack` (`HTTP_API_CTL_ACK`) 명시 및 현행화 | Antigravity AI |
| 2026-10-20 | v2.2 | Batch A~F 반영: §1 `_dirty*`/`s_staConnected` atomic 명시, §2.4 F-5 profile fall-through, §3 S10 상수, §4 WF10 C-7/C-8/D-4, §6.3 D-1 배치, §7 AutoOff, §8 E-2 분할 상태 소유권 신규 | Antigravity AI |
| 2026-10-19 | v2.1 | N-1, G-2/G-4, N-3 현행화 | Antigravity AI |
| 2026-10-19 | v2.0 | v0204 승격 + (v1.2의 번들 상태 규격 유지) | Antigravity AI |
| 2026-10-19 | v1.2 | `_0204` 상태 규격 동기화 | Antigravity AI |
| 2026-10-19 | v1.1 | Enum/변수명 동기화, `_persistOffTimeLastYday` 추가 | Antigravity AI |
| (초기) | v1.0 | 최초 정적 감사 기반 상태 명세 | 개발팀 |
