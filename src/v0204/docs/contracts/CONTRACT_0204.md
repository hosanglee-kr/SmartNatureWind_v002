# 동시성 경계·공유 자원 계약 (CONTRACT_0204)

| 항목 | 값 |
|---|---|
| 계층 | L2 계약 |
| 목적 | 태스크 경계, 뮤텍스 획득 순서, 공유 자원 접근 규약, 위임 패턴과 활성 규약(MON·ROUTE·AI·AUDIT·PAUSE-STOP·AUTO·WEB 등)의 정의 원천. 데이터 레이스·교착 상태·UAF를 막는다 |
| 소유 대상 | 실행 컨텍스트(태스크)·락 인벤토리·락 순서·태스크별 호출 허용·위임 패턴·활성 규약 ID ([README 정의 소유 표](../README_0204.md)) |
| 세트 버전 | [CHANGELOG](../CHANGELOG_0204.md) 첫 행 |

## AI 빠른 참조

| 이럴 때 | 볼 절 | 함께 볼 곳 |
|---|---|---|
| 새 태스크·함수의 호출 컨텍스트 | [§1](#1-실행-컨텍스트-freertos-task)·[§4](#4-태스크-경계별-함수-호출-매트릭스) | [BUDGET §1](BUDGET_0204.md#1-태스크별-자원-할당-매트릭스) |
| 락 추가·중첩 | [§2](#2-뮤텍스스핀락세마포어-인벤토리)·[§5](#5-락-획득-순서-및-데드락-방지) | [STATE §1](STATE_0204.md#1-상태-변수-소유권-및-접근-매트릭스) |
| 설정 루트 접근 | [§3.1](#31-g_a20_config_root-생명주기-핵심-cbd-계약) | [SPEC §4.5](../specification/SPEC_0204.md#45-설정-재적용reload-정책) |
| T-async → T-loop 위임 | [§6](#6-비동기-위임지연-패턴) | [STATE §6](STATE_0204.md#6-위임-플래그-라이프사이클-f-05-f-06) |
| 세션 시작 락 순서 | [§5.1](#51-session-위임-락-순서-adr-1) | [ADR-1](../specification/ADR_0204.md#adr-1-session-engine--위임-모델) |
| 활성 규약 ID(MON·ROUTE·AI·AUDIT·PAUSE-STOP·AUTO·RULE-COMFORT·WEB) | [§7](#7-감사-관측-및-이슈-추적표) | 해결된 감사 이력은 `history/AUDIT_LOG_0204.md` |

## 목차

1. [실행 컨텍스트 (FreeRTOS Task)](#1-실행-컨텍스트-freertos-task)
2. [뮤텍스/스핀락/세마포어 인벤토리](#2-뮤텍스스핀락세마포어-인벤토리)
   - [2.1 `s_staConnected` lock-free (D-4)](#21-s_staconnected-lock-free-d-4)
3. [공유 전역 자원 접근 규약](#3-공유-전역-자원-접근-규약)
   - [3.1 `g_A20_config_root` 생명주기 (핵심 CBD 계약)](#31-g_a20_config_root-생명주기-핵심-cbd-계약)
4. [태스크 경계별 함수 호출 매트릭스](#4-태스크-경계별-함수-호출-매트릭스)
   - [4.1 W10 정적 웹 에셋 서빙 계약](#41-w10-정적-웹-에셋-서빙-계약)
   - [4.2 CT10 캡슐화 위임 계약 (A-2)](#42-ct10-캡슐화-위임-계약-a-2)
   - [4.3 POST/PATCH 공통 헬퍼 계약 (F-2, F-3)](#43-postpatch-공통-헬퍼-계약-f-2-f-3)
   - [4.4 E-2 분할 시 심볼 공유 계약](#44-e-2-분할-시-심볼-공유-계약)
5. [락 획득 순서 및 데드락 방지](#5-락-획득-순서-및-데드락-방지)
   - [5.1 Session 위임 락 순서 (ADR-1)](#51-session-위임-락-순서-adr-1)
6. [비동기 위임/지연 패턴](#6-비동기-위임지연-패턴)
7. [감사 관측 및 이슈 추적표](#7-감사-관측-및-이슈-추적표)
   - [7.0 이력 참조 인덱스](#70-이력-참조-인덱스)
   - [7.11 모니터링 저장·조회 계약 (MON-1~MON-3)](#711-모니터링-저장조회-계약-mon-1mon-3)
   - [7.12 모니터링 Cold 저장·CSV 계약 (MON-4~MON-5)](#712-모니터링-cold-저장csv-계약-mon-4mon-5)
   - [7.13 UX 재설계·온보딩·야간 감광 계약 (UX-1~UX-3)](#713-ux-재설계온보딩야간-감광-계약-ux-1ux-3)
   - [7.14 W10 웹 라우팅 및 역직렬화 안전 계약 (ROUTE-1~ROUTE-3)](#714-w10-웹-라우팅-및-역직렬화-안전-계약-route-1route-3)
   - [7.15 AI 제어 및 실시간 음성 안전 계약 (AI-1~AI-6)](#715-ai-제어-및-실시간-음성-안전-계약-ai-1ai-6)
   - [7.16 통합 감사 이슈 해결 규약 (AUDIT-1~AUDIT-6)](#716-통합-감사-이슈-해결-규약-audit-1audit-6)
   - [7.17 웹 UI/UX 레이아웃 및 인터랙션 계약 (UI-5~UI-8)](#717-웹-uiux-레이아웃-및-인터랙션-계약-ui-5ui-8)
   - [7.18 2차 통합 감사 이슈 해결 규약 (AUDIT2-1~AUDIT2-5)](#718-2차-통합-감사-이슈-해결-규약-audit2-1audit2-5)
   - [7.20 Comfort 자동 모드 동시성 규약](#720-comfort-자동-모드-동시성-규약)
   - [7.21 하드웨어 백엔드 타이머 신뢰성 및 안전 계약 (TIMER-1~TIMER-4)](#721-하드웨어-백엔드-타이머-신뢰성-및-안전-계약-timer-1timer-4)
   - [7.22 웹 UI/UX 인터랙션 고도화 및 컴포넌트 격리 계약 (UI-11~UI-13)](#722-웹-uiux-인터랙션-고도화-및-컴포넌트-격리-계약-ui-11ui-13)
   - [7.23 Pause/Stop 이원화 결정 규칙](#723-pausestop-이원화-결정-규칙)
   - [7.24 AUTO_FULL / AUTO_SELECT 위임 계약](#724-auto_full--auto_select-위임-계약)
   - [7.25 웹 API 보안·안정화 계약](#725-웹-api-보안안정화-계약)

## 1. 실행 컨텍스트 (FreeRTOS Task)

**대상 코드**: `A00_Main_0204.cpp` · `_ensureWifiTask()` · `_ct10_ensureDhtTask()` · `W10_ensureAiWorker()`

태스크의 코어·우선순위·주기·스택 값은 [BUDGET §1](BUDGET_0204.md#1-태스크별-자원-할당-매트릭스)·[§5](BUDGET_0204.md#5-freertos-스택-예산)가 소유한다. 이 표는 생성 주체와 역할(경계)만 둔다.

| 태스크 ID | 식별자 | 생성 주체 | 역할 |
|---|---|---|---|
| **T-loop** | `loopTask` | Arduino Core | `A00_run()` 메인 주기 루프 |
| **T-async** | `async_tcp` | ESPAsyncWebServer / AsyncTCP | HTTP/WebSocket 이벤트 |
| **T-wf** | `WF10_Reconnect` | `_ensureWifiTask` | Wi-Fi 재연결 전담 (WDT 미등록) |
| **T-dht** | `dht_task` | `_ct10_ensureDhtTask` | DHT22 온·습도 주기 폴링 |
| **T-ai** | `gemini_worker` | `W10_ensureAiWorker` | Gemini REST 비동기 프록시 전담 (PSRAM Job 버퍼) |
| **T-sys_evt** | `esp_event_loop` | ESP-IDF | Wi-Fi/IP 이벤트 콜백 |
| **T-IDLE** | `IDLE0/1` | FreeRTOS | 백그라운드 정리/전력 |
| **T-timer** | `esp_timer` | ESP-IDF | SNTP 콜백 |

---

## 2. 뮤텍스/스핀락/세마포어 인벤토리

**대상 코드**: `CL_A40_MutexGuard_Semaphore` · `CL_A40_MuxGuard_Critical`

| 심볼 | 타입 | 초기화 | 타임아웃 | 보호 대상 |
|---|---|---|---|---|
| `CT10::s_stateMutex` | Recursive Mutex | Lazy-init | 100 ms | `runCtx`, FSM, override, 런타임, AutoOff |
| `CT10_AI::s_promptCacheMutex` | Mutex | Lazy-init | 50 ms | AI 프롬프트 캐시 (`s_cachedPrompt`, `s_cachedPromptMs`, `s_cachedSessionHash`, 리프 락 — `gemini_worker`·`async_tcp` 공유) |
| `D10::s_bufMux` | portMUX | 정적 | Critical | D10 로그 순환 버퍼 (`s_buffer`, `s_head`, `s_count`, 엔트리 1건 복사) |
| `C10::s_recursiveMutex` | Recursive Mutex | `C10::begin()` | 100 ms | 파일 I/O, 설정 CRUD |
| `C10::s_rootSwapMux` | portMUX | 정적 | Critical | `g_A20_config_root` 8포인터 스냅샷/스왑 |
| `C10::s_dirtyflagSpinlock` | portMUX | 정적 | Critical | 8섹션 dirty 플래그 |
| `C10::s_pendingFreeMux` | portMUX | 정적 | Critical | `s_pendingFree` 2-슬롯 큐 (가득 차면 가장 오래된 루트를 락 밖에서 즉시 `freeAll`) |
| `M10::s_stateMutex` | Recursive Mutex | Lazy-init | 100 ms | `M10::_pir`, `M10::_state` |
| `N10::s_mutex` | Recursive Mutex | Lazy-init | 100 ms | `N10::s_state`, Flush 큐, AI 일일 사용량(`s_aiUsage`) |
| `WF10::s_wifiMutex` | Recursive Mutex | Lazy-init | 100 ms | Wi-Fi 상태, 재연결 태스크 생성 |
| `TM10::s_mutex` | Recursive Mutex | Lazy-init | 100 ms | SNTP 상태, fallback 인덱스 |
| `S10::_recursiveMutex` | Recursive Mutex | `S10::begin()` | 100 ms | 시뮬 파라미터, 120-샘플 링버퍼 |
| `WF10::s_wifiRequestSem` | Binary Sem | `_ensureWifiTask` | Blocking | 재연결 요청 (T-async give → T-wf take) |
| `CT10::s_dhtMux` | portMUX | 정적 | Critical | `s_dhtCache` (`temp`, `hum`) Core 1 워커 ↔ Reader 보호 |
| `MON::s_monitorMutex` | Recursive Mutex | Lazy-init (`CL_MON_Monitor::begin()`) | 100 ms | Warm 링버퍼·Cold flush·세션 타임라인 |
| `W10::s_aiJobMutex` | Mutex | Lazy-init | 100 ms | `ST_W10_AiJobSlot_t` (`state`, `jobId`, `finishedMs`, 버퍼 메타) 보호 |

### 2.1 `s_staConnected` lock-free (D-4)

- `isStaConnected()`는 뮤텍스를 잡지 않는다: `std::atomic<bool>` load(acquire) + `WiFi.status()` (ESP-IDF 내부 스레드 세이프)
- **효과**: `isStaConnected()` mutex 0ms, T-loop LED 폴링 지터 없음

---

## 3. 공유 전역 자원 접근 규약

**대상 코드**: `g_A20_config_root` · `CL_C10_ConfigManager::getRootSnapshot()`

| 전역 심볼 | 소유 | Reader | Writer | 보호 규약 |
|---|---|---|---|---|
| `g_A20_config_root` | C10 | 모든 태스크 | `CT10::reloadAll` swap만 | `getRootSnapshot()` 필수 |
| `g_A00_server` | A00 | 모든 태스크 | `A00_init()`만 | 라우트 등록 불변 |
| `g_P10_pwm` | A00 | CT10, S10 | `A00_init()`만 | HW 쓰레드 안전 |
| `g_A00_ledController` | A00 | T-loop | `A00_init()`만 | 루프 단일 제어 |
| `g_M10_motionLogic` | A00/M10 | CT10, A00_run, W10 | `A00_init()`만 | 내부 `M10::s_stateMutex` |
| `A00_getControl()` | A00/CT10 | 모든 태스크 | 싱글톤 내부 | `instance()` 반환 |

### 3.1 `g_A20_config_root` 생명주기 (핵심 CBD 계약)

1. **읽기**: 직접 `->` 역참조 금지. `getRootSnapshot(v_snap)` 8포인터 로컬 복사 후 사용.
2. **쓰기**: 오직 `CT10::reloadAll()` 내부. `s_rootSwapMux` 스핀락 임계 구역에서 포인터 스왑.
3. **지연 해제 (UAF)**: `v_old`는 `queuePendingFree(v_old)` 3초 grace 후 `processPendingFree()` 해제.
4. **화이트리스트 (B-2)**: T-loop 컨텍스트 직접 접근 허용 위치 명시 (A00_run, CT10_Ctl_*, M10). T-async는 `getRootSnapshot()` 필수. 위반 시 코드 리뷰 리젝트.
   - `CT10_Ctl_Ctl_0204.cpp::initRuleFromPayload` (세션 시작, T-async 경유)

---

## 4. 태스크 경계별 함수 호출 매트릭스

**대상 코드**: `CL_CT10_ControlManager` · `CL_W10_WebAPI`

| 피호출 함수 | T-loop | T-async | T-wf | T-sys_evt | 제약 |
|---|:---:|:---:|:---:|:---:|---|
| `CL_CT10_ControlManager::tick()` | ✅ | ❌ | ❌ | ❌ | T-loop 전용 |
| `CT10::requestReload()` | ❌ | ✅ | ❌ | ❌ | **F-05** CAS만 (<1μs) |
| `CT10::consumePendingReload()` | ✅ | ❌ | ❌ | ❌ | `A00_run` 최상단만 |
| `CT10::reloadAll()` | ✅ | ❌ | ❌ | ❌ | **F-05** T-loop만 |
| `CT10::isReloadPending()` | ✅ | ✅ | ❌ | ❌ | **I-1** atomic read |
| `CT10::isLastReloadOk()` | ✅ | ✅ | ❌ | ❌ | **N-1** atomic read |
| `CT10::exportStateJson_v02()` | ✅ | ✅ | ❌ | ❌ | caller-owned doc |
| `CT10::feedPIR()` | ❌ | ✅ | ❌ | ❌ | **A-2** s_stateMutex 경유 |
| `CT10::patchSimFromJson()` | ❌ | ✅ | ❌ | ❌ | **A-2** s_stateMutex 경유 |
| `CT10::exportSimJson()` | ❌ | ✅ | ❌ | ❌ | **A-2** s_stateMutex 경유 |
| `CT10::consumeAllDirty()` | ✅ | ❌ | ❌ | ❌ | **D-1** WS 배치 (`std::atomic<bool>` lock-free) |
| `CT10_WS_tick()` | ✅ | ❌ | ❌ | ❌ | T-loop 전용 |
| `S10::tick()` | 간접 | ❌ | ❌ | ❌ | `CT10::tickLoop` 내부만 |
| `S10::patchFromJson()` | ❌ | ✅ | ❌ | ❌ | HTTP, `_recursiveMutex` |
| `M10::feedPIR()` | ❌ | ✅ | ❌ | ❌ | HTTP, 내부 뮤텍스 |
| `M10::tick()` | ✅ | ❌ | ❌ | ❌ | **F-03** `A00_run` |
| `N10::tick()` | ✅ | ❌ | ❌ | ❌ | **F-04** `A00_run` |
| `WF10::requestReconnect()` | ✅ | ✅ | ❌ | ❌ | sem give, 즉시 반환 |
| `WF10::applyConfig()` | ❌ | ❌ | ✅ | ❌ | T-wf 전담 |
| `WF10::isStaConnected()` | ✅ | ✅ | ✅ | ✅ | **D-4** lock-free |
| `TM10::tick()` | ✅ | ❌ | ❌ | ❌ | T-loop 전용 |
| `TM10::onWiFiConnected()` | ❌ | ❌ | ✅ | ✅ | **F-01** 이벤트/startSTA |
| `CT10::requestMotionSimApply()` | ❌ | ✅ | ❌ | ❌ | **F-06** atomic store |
| `CT10::applyMotionSimConfigToSim()` | 내부 | ❌ | ❌ | ❌ | **I-4** private, tickLoop 소비 |
| `C10::saveDirtyConfigs()` | ❌ | ✅ | ❌ | ❌ | `/config/save` |
| `C10::factoryResetFromDefault()` | ❌ | ✅ | ❌ | ❌ | **F-1** N10::resetRuntime 호출 |
| `CT10::ackEventState()` | ❌ | ✅ | ❌ | ❌ | `/control/ack` s_stateMutex 경유 |
| `W10::W10_registerGzipServe()` | ❌ | ✅ | ❌ | ❌ | **C-G-2** `onNotFound`에서 `/html_v0204/` 접두 검사 |
| `W10::_routeSystemPatchBody()` | ❌ | ✅ | ❌ | ❌ | **F-2** POST/PATCH 헬퍼 |
| `W10::_routeWifiConfigPatchBody()` | ❌ | ✅ | ❌ | ❌ | **F-3** POST/PATCH 헬퍼 |
| `W10::_routeMotionPatchBody()` | ❌ | ✅ | ❌ | ❌ | **[B-6]** POST/PATCH 헬퍼 + getRootSnapshot |
| `W10::_wsHandshakeAuth()` | ❌ | ✅ | ❌ | ❌ | **[B-2]** getRootSnapshot + strlcpy 로컬 복사 |
| `C10::getRootSnapshot()` | ✅ | ✅ | ✅ | ✅ | **[B-2/B-9]** async_tcp 필수 경유 |
| `CT10::requestMotionSimApply()` | ❌ | ✅ | ❌ | ❌ | **F-06** (참조) |
| `N10::flush()` | ✅ | ❌ | ❌ | ❌ | **[B-1]** nvs_commit 1회 (10ms), **[B-7]** 반환값 검사 |

### 4.1 W10 정적 웹 에셋 서빙 계약

1. **Gzip 우선**: `Accept-Encoding` gzip + `.gz` 존재 시만 `Content-Encoding: gzip`. 미지원 시 raw 폴백.
2. **접두 검사 서빙**: `onNotFound` 핸들러(`W10_registerGzipServe`)가 `/html_v0204/` 접두 GET을 서빙(정규식 라우트 없음, ROUTE-2). Long path도 `.gz` 우선.
3. **단일 정적 서빙**: `PATH_STATIC_HTML` (`/html_v0204`) 단일 서빙 (레거시 경로 호환 없음).
4. **MIME 자동 판별**: `W10_guessMime` 확장자별 MIME + UTF-8.
5. **Root fallback 안전**: 메인 HTML(`index.html`) 부재 시 404 + 진단 메시지. `exists(x)` || `exists(x+".gz")`.
6. **번들링**: 54 JS → 3청크(`app_core/app_ui/app_pages_0204.js`) + 20 CSS → 2청크(`common_base/common_pages_0204.css`), 배포본은 esbuild Minify(식별자 유지) 후 결정적 gzip(`.gz`만 LittleFS 배포). `index.html`의 번들 참조 5개는 `?v=<번들 내용 SHA-256 10자리>`를 붙이며, W10은 쿼리 문자열 형식에 의존하지 않는다.

### 4.2 CT10 캡슐화 위임 계약 (A-2)

1. `CT10::motion`, `sim`은 **private 멤버**로만 유지.
2. 외부(async_tcp)는 반드시 위임 경유: `CL_CT10_ControlManager::feedPIR(bool)`, `patchSimFromJson(JsonDocument&)`, `exportSimJson(JsonDocument&)`.
3. 위임 메서드 내부에서 `CT10::s_stateMutex` 먼저 획득 (CONTRACT §5 준수).
4. 직접 접근(`s_control->sim.*`, `s_control->motion->*`) → 코드 리뷰 즉시 반려.

### 4.3 POST/PATCH 공통 헬퍼 계약 (F-2, F-3)

1. `/api/v001/system` POST/PATCH → `_routeSystemPatchBody()` 단일.
2. `/api/v001/wifi/config` POST/PATCH → `_routeWifiConfigPatchBody()` 단일.
3. 헬퍼는 파일 스코프 `static`, `checkApiKey`/`parseJsonBody`/`sendJson` public 정적만 참조.
4. 응답 body 구조(`updated`/`status`/`note`/`need_reboot`)는 POST/PATCH 완전 동일.

### 4.4 E-2 분할 시 심볼 공유 계약

1. **매크로 승격**: 다중 .cpp 참조 매크로 → `*_Internal_0204.h`. 파일 스코프 정의 금지 (예: `G_C10_SCH_ID_START`, `G_C10_PROFILE_ID_START`).
2. **자체 include**: 각 .cpp가 참조 심볼의 헤더 직접 include (예: `A22_Com_Lookup_0204.h`).
3. **정적 멤버 정의 유일성**: `CL_W10_WebAPI::s_server` 등 원본(Core) .cpp에만 정의.
4. **A40 자립성**: `A20_Const_Sch_0204.h` 자체 include (순환 없음).

---

## 5. 락 획득 순서 및 데드락 방지

**대상 코드**: `CT10::s_stateMutex` · `C10::s_rootSwapMux` · `N10::s_mutex`

```text
[계층 1] CT10::s_stateMutex (최상위, T-loop/T-async)
   ├─► [2-A] S10::_recursiveMutex (tickLoop 시뮬)
   ├─► [2-B] C10::s_rootSwapMux (portMUX 스냅샷)
   ├─► [2-C] (중첩 없음) reloadAll()은 C10::loadAll(v_new)을 s_stateMutex 밖에서 먼저 하고, 획득 뒤에는 s_rootSwapMux만 잡는다
   ├─► [2-D] N10::s_mutex (exportStateJson_v02 NVS 런타임 스냅샷 / 세션·오버라이드 NVS 기록)
   └─► [2-E] MON::s_monitorMutex (세션 시작·일시정지·재개·정지 이벤트 pushSessionEvent)

[독립 락 (상호 중첩 금지)]
- C10::s_recursiveMutex (T-async)
- WF10::s_wifiMutex (T-wf/T-loop/T-sys_evt)
- TM10::s_mutex (모든 태스크)
- N10::s_mutex (T-loop/T-async)
- M10::s_stateMutex (T-loop/T-async)
```

**절대 금지**:
- ❌ 역방향 락 획득 (S10 보유 중 CT10 획득 등)
- ❌ 콜백 내 상위 락 획득 (M10 `_onChange`, Wi-Fi 이벤트 콜백 → CT10/C10 대기)
- ❌ A-2 위임 경유 없이 `s_control->sim` 직접 접근

---

### 5.1 Session 위임 락 순서 (ADR-1)

```text
startSession(type, trigger, payload) [T-async]
  │
  └─► s_stateMutex 획득
        │
        ├─► Case PLAYLIST
        │     └─► startUserProfileByNo(profileNo)  [재귀 mutex OK]
        │           ├─► N10::setRunMode() → N10::s_mutex (순차)
        │           ├─► N10::setLastUserProfile()
        │           └─► initRuleFromProfile() (triggerRt 갱신)
        │
        ├─► Case PRESET
        │     └─► startOverridePreset(...)  [재귀 mutex OK]
        │           ├─► S20_resolveWindParams() (외부 상태 접근 없음)
        │           └─► applyManualResolved() [재귀 mutex OK]
        │                 ├─► overrideState 갱신
        │                 └─► N10::setOverridePreset() → N10::s_mutex
        │
        └─► Case FIXED
              └─► startOverrideFixed(...)  [재귀 mutex OK]
                    ├─► overrideState 갱신
                    └─► N10::setOverrideFixed() → N10::s_mutex
```

**핵심 원칙**:
- `CT10::s_stateMutex` (CT10) → `N10::s_mutex` 순서 고정 (역방향 금지).
- Session 위임 내부 호출은 모두 재귀 mutex → 데드락 없음.
- `CL_CT10_ControlManager::pauseSession`은 역순 아님: `CT10::s_stateMutex` → (백업) → `sim.stop` → (해제).

## 6. 비동기 위임/지연 패턴

**대상 코드**: `CL_CT10_ControlManager::requestReload()` · `CL_C10_ConfigManager::queuePendingFree()` · `s_wifiRequestSem`

| 패턴 | 트리거 | 실행 | 안전성 |
|---|---|---|---|
| **Pending Reload (F-05)** | T-async `requestReload()` | T-loop `consumePendingReload`→`reloadAll` | `s_pendingReload` atomic CAS |
| **Pending MotionSim (F-06)** | T-async `requestMotionSimApply()` | T-loop `tickLoop` 시작부 → `applyMotionSimConfigToSim` | `_pendingMotionSimApply` atomic |
| **Pending Free (E-1)** | `reloadAll` 완료 | T-loop `processPendingFree()` | 3초 grace + 2슬롯 spinlock |
| **Dirty Save** | REST 설정 변경 | T-async `saveDirtyConfigs()` | `s_dirtyflagSpinlock` |
| **WS Broadcast** | `CL_CT10_ControlManager::markDirty()` | T-loop `CT10_WS_tick()` | 채널별 file-static doc |
| **WS Batch (D-1)** | 4채널 dirty | T-loop `consumeAllDirty()` | `std::atomic<bool>` lock-free (mutex 0회, 4플래그) |
| **Wi-Fi Reconnect** | T-async 요청 | T-wf 전담 | `s_wifiRequestSem` (이미 대기 중이면 `EN_WF10_REQ_COALESCED` 반환, 태스크가 최신 스냅샷으로 1회 적용) |
| **NVS Flush (F-04)** | 런타임 변경 | T-loop `N10::tick()` | 10초 게이트 |

---

## 7. 감사 관측 및 이슈 추적표

### 7.0 이력 참조 인덱스

> **안내**: v0204 개발 과정에서 해결 완료된 감사 이력(§7.1~§7.10)은 컨텍스트 절감을 위해 [`AUDIT_LOG_0204.md`](../history/AUDIT_LOG_0204.md)로 이관되었습니다.
> 본 문서에는 현재 시스템에 적용 중인 **활성 규약(§7.11~§7.25)**만 유지합니다. 결번(§7.19)은 재편 전 번호를 유지한 결과다.

| 분류 | 대상 범위 | 저장 위치 | 상태 |
|---|---|---|:---:|
| **과거 감사 해결 이력** | §7.1 ~ §7.10 (F-01 ~ Phase 6 감사 46건 및 물리 파이프라인) | [`AUDIT_LOG_0204.md`](../history/AUDIT_LOG_0204.md) | ✅ 해결 완료 |
| **현재 활성 계약 규약** | §7.11 ~ §7.25 (MON, UX, ROUTE, AI, AUDIT, UI, AUDIT2, COMFORT, TIMER, PAUSE-STOP, AUTO, RULE-COMFORT, WEB) | 본 문서 하단 | 🟢 활성 준수 |

---

### 7.11 모니터링 저장·조회 계약 (MON-1~MON-3)
- **[MON-1] 스냅샷 캡처**: CT10이 1초 주기 tick에서 Monitor에 불변 스냅샷 전달.
- **[MON-2] 다운샘플링 인터페이스**: 5분(1초 원본, 최대 300점), 30분(5초 평균, 최대 360점), 1시간(30초 평균, 최대 120점).
- **[MON-3] 이벤트 캡처**: State, Config, System 변경 즉시 캡처.

### 7.12 모니터링 Cold 저장·CSV 계약 (MON-4~MON-5)
- **[MON-4] Cold LittleFS 저장**: `/lfs/monitor/` 디렉토리에 5개 바이너리 파일 영구 보관 (1시간 배치 flush).
- **[MON-5] 지난 이벤트 + CSV**: `/api/v001/monitor/events?days={1|3|7}` 및 `/api/v001/monitor/export?type=wind&range={5m|30m|1h}&all={0|1}`.

### 7.13 UX 재설계·온보딩·야간 감광 계약 (UX-1~UX-3)
- **[UX-1] 시뮬레이션 페이지 정체성**: 파라미터 덤프에서 직관적인 '바람 체험실'로 재설계.
- **[UX-2] 첫 방문 온보딩**: `localStorage['snw.onboarded']` 기반 1회 온보딩 팝업 제공.
- **[UX-3] 야간 감광 비활성화**: 기존 22:00~06:00 `body.snw-night-mode` `filter: brightness(0.75)` 규칙은 전체 화면 회색 딤 및 `position: fixed` 스태킹 컨텍스트 왜곡을 유발하여 비활성화한다.

### 7.14 W10 웹 라우팅 및 역직렬화 안전 계약 (ROUTE-1~ROUTE-3)
- **[ROUTE-1] REST API ID 매핑**: `ESPAsyncWebServer`(`BackwardCompatible` 매처)는 `/:id` 경로 파라미터를 지원하지 않으므로, CRUD 단건 엔드포인트(`wind_profile`, `schedules`, `user_profiles`)는 기본 경로(`W10_Const::HTTP_API_*`)로 등록하고 `_crudExtractTailId()`로 URL 테일 ID를 안전하게 추출한다.
- **[ROUTE-2] 정적 Gzip 호스팅**: 정규식 라우트 대신 `s_server->onNotFound` 핸들러에서 URL의 `PATH_STATIC_HTML` 접두사 일치 여부를 검사하고 `.gz` 우선 서빙을 수행하여 `ASYNCWEBSERVER_REGEX` 매크로 비활성화 환경에서도 안전하게 정적 자산을 제공한다.
- **[ROUTE-3] ArduinoJson v7 역직렬화 타입 안전성**: `containsKey` 비권장 API를 배제하고, `obj["field"].is<T>()`를 통한 타입 검사 및 `obj["field"].as<T>()` / `A40_ComFunc::Json_getNum` 헬퍼를 통해 누락 필드 및 타입 불일치 크래시를 원천 방지한다.

### 7.15 AI 제어 및 실시간 음성 안전 계약 (AI-1~AI-6)
- **[AI-1] 위험 명령 격리 및 15종 원천 차단**: AI 도구 호출 이름이 차단 목록(`reboot`·`restart`·`reset`·`factoryReset`·`factory_reset`·`format`·`clearAll`·`erase`·`shutdown`·`fwUpdate`·`firmware_update`·`ota`·`fileUpload`·`upload`·`erase_nvs`, 대소문자 무시)에 있으면 `CT10_AI::isForbiddenAIFunction()`이 거부하고 `executeAIAction()`은 `error:forbidden`을 돌려준다([API §7.3](../specification/API_0204.md#73-위험-명령-차단)).
- **[AI-2] Tool Calling 실행의 FSM 위임 원칙**: AI 액션(`start_preset`, `start_playlist`, `add_schedule` 등 14종)은 `CT10` 공개 제어 함수(`startOverridePreset`, `CL_CT10_ControlManager::startSession`, CRUD 헬퍼 등)를 경유하며, `runCtx` FSM 상태나 하드웨어 PWM을 직통 조작하지 않는다.
- **[AI-3] Live 일일 상한 및 403 차단**: 당일 누적 오디오 `audioSec`가 1,800초(`G_W10_LIVE_DAILY_CAP_SEC`) 이상이면 `POST /ai/live-token`이 `403`으로 신규 Live 토큰 발급을 차단하고, 1,500초부터 경고 단계다. 세션 1회 길이 제한은 서버에 없다.
- **[AI-4] 일일 사용량 NVS 4키 영구 누적**: 클라이언트가 보고한 누적 오디오 초·턴 수·추정 비용(USD×1000)은 NVS 키(`ai_rst_dt`, `ai_a_s`, `ai_t_c`, `ai_cos`)에 기록되며 날짜가 바뀌면 리셋된다. 비용은 기록만 하며 비용 기준 차단은 없다.
- **[AI-5] 오디오 인라인 Blob AudioWorklet 및 Barge-in Flush**: 마이크 캡처는 별도 파일 없이 인라인 Blob AudioWorklet(16kHz PCM16)으로 전송되며, Gemini 응답 음성(24kHz PCM16) 수신 중 사용자 발화(Interruption) 발생 시 오디오 버퍼 큐를 즉시 Flush하여 음성 겹침을 방지한다.
- **[AI-6] 프롬프트 캐싱 (30초 만료)을 통한 자원 보호**: 시스템 프롬프트 생성(`buildAIPromptStrict`)은 30초 파일 스코프 캐시를 유지하여 빈번한 AI 요청 중에도 I2C 센서 블로킹 및 힙 파편화를 0으로 억제한다.

### 7.16 통합 감사 이슈 해결 규약 (AUDIT-1~AUDIT-6)
- **[AUDIT-1] FactoryReset SPA 단일 스키마 (BE-P0-1)**: `A20_resetWebPageDefault`는 구버전 `/html_v3/` 및 레거시 `P000_common_0204.css`·`P010_bundle_0204.js` 등록을 전면 배제하고, 단일 `/html_v0204/index.html`(`A20_Const::G_PATH_WEB_INDEX`) SPA 스키마만 초기화하여 리셋 후 웹 서빙 불능을 차단한다.
- **[AUDIT-2] AI Action의 CRUD 헬퍼 필수 경유 (BE-P0-2, BE-P1-6)**: `executeAddProfile`과 `add_schedule`은 C10 설정을 직접 조작하지 않고 `addUserProfilesFromJson` 등 표준 CRUD 헬퍼에 위임하여 ID 자동 발급, 중복 검증, profileId 유효성 검증을 100% 강제한다.
- **[AUDIT-3] T-async 컨텍스트 getRootSnapshot 원자 캡처 (BE-P0-3)**: `startOverridePreset` 등 비동기 요청 핸들러에서 `g_A20_config_root` 접근 시 직접 참조를 금지하고 `getRootSnapshot()`을 통해 포인터 원자 스냅샷을 획득하여 Torn read 및 UAF를 방지한다.
- **[AUDIT-4] T-loop WS 브로드캐스트 가드 (BE-P1-5)**: `D10_Logger::broadcastLog`는 WS 활성 클라이언트가 0일 경우 JSON 직렬화 및 `textAll` 호출을 즉시 스킵하여 `loopTask` 지연을 방지한다.
- **[AUDIT-5] C10 부팅 실패 시 Recovery AP 폴백 (BE-P1-2, BE-P1-3)**: `CL_C10_ConfigManager::begin()` 실패 시 벽돌화를 방지하고 B-11 규약에 따라 Recovery AP로 부팅하며, 부팅 완료 시 `applySystemRuntimeFromConfig()`를 호출하여 사용자 저장 런타임 설정을 즉시 반영한다.
- **[AUDIT-6] SSOT 자동 대조 CI 게이트 (AUDIT-CI)**: `validate_contracts.py`를 통해 문서(SPEC/README/BUDGET), C++ 헤더(W10_Web_Const/W10_AI_Limits), 프론트엔드 config/offline 어댑터 간 경로/상수/FSM 상태명 정합성을 빌드 파이프라인(`pio_gzip_0204.py`)에서 자동 검증한다.

### 7.17 웹 UI/UX 레이아웃 및 인터랙션 계약 (UI-5~UI-8)

규격 원천은 [SPEC §5.5](../specification/SPEC_0204.md#55-하단-뷰포트-레이아웃-스택)·[§5.7](../specification/SPEC_0204.md#57-화면-인터랙션-규격)이다. 규약 ID만 둔다.

- **[UI-5]** 모바일 하단 뷰포트 레이아웃 스택(ADR-9) — SPEC §5.5
- **[UI-6]** 터치 타깃 44px — SPEC §5.7
- **[UI-7]** Now Playing Bar 상세 확장 모달 — SPEC §5.7
- **[UI-8]** 물리 Override `[수동 튜닝됨]` 뱃지·`[↺ 기본값 원복]` — SPEC §5.7

### 7.18 2차 통합 감사 이슈 해결 규약 (AUDIT2-1~AUDIT2-5)
- **[AUDIT2-1] AI Live 토큰 및 경로 인증 보안 강화 (BE-P0-NEW-2, BE-P0-NEW-3)**: `/api/v001/ai/live-config` 등 6대 AI 라우트에 `checkApiKey()` 인가 가드를 전면 강제하여 평문 API Key 노출을 차단하고, 요청 본문 단편화 버퍼 검사(`index + len != total`) 및 0바이트 페이로드 가드로 파싱 크래시를 원천 방어한다.
- **[AUDIT2-2] Gemini 도구 선언 단일 위임 (SSOT) 원칙 (BE-P0-NEW-2)**: `W10_Web_Routes_AILive_0204.cpp`의 하드코딩 도구 목록을 제거하고 `CT10_AI::appendAIFunctionDeclarations()` 단일 진실 공급원에 전면 위임하여 REST/Live 도구 선언 동기화 100%를 보장한다.
- **[AUDIT2-3] Gemini REST API Parts Object 스키마 준수 (BE-P0-NEW-1)**: Google Generative AI REST 스키마에 따라 `parts` 배열 항목을 원시 문자열 대신 `[{"text": "..."}]` 객체로 엄격 직렬화하여 400 Bad Request 파싱 오류를 원천 차단한다.
- **[AUDIT2-4] 프론트엔드 세션 스토어 정규화 헬퍼 규약 (R-1 / FE-P0-NEW-3, FE-P1-NEW-4)**: `060.store.js`의 `normalizeSession()` 헬퍼를 통해 백엔드 숫자형 `type`(0~3)과 문자열 `typeName`('NONE'|'PLAYLIST'|'PRESET'|'FIXED'), `triggerName`, `state`를 사전 정규화하여 렌더링 시 `undefined` 미표시 및 금지된 `'RUNNING'` 상태 오판을 차단한다.
- **[AUDIT2-5] 데스크톱 영구 사이드바 그리드 규약 (ADR-10)**: 화면 폭 1024px 이상에서는 `.snw-app`에 2열 그리드(`var(--snw-sidebar-w) 1fr`)를 적용하고 `#btn-menu`를 은닉하며 라우터 전환 시 사이드바를 상시 유지하여 대화면 탐색 편의성을 보장한다.

### 7.20 Comfort 자동 모드 동시성 규약

- **[COMFORT-1] AutoOff 래치 우선 억제 계약**: `tickAutoComfort`는 `runCtx.state == EN_CT10_STATE_AUTOOFF_STOPPED`이거나 `_autoOffLatched == true`인 경우 세션을 기동하지 않고 조기 리턴하여 AutoOff 전원 차단 안전을 최우선 보장한다.
- **[COMFORT-2] 락 획득 순서 엄수 계약**: `CL_CT10_ControlManager::setAutoComfort(bool)`는 `CT10::s_stateMutex`를 먼저 획득한 상태에서 `CL_N10_NvsManager::setAutoComfort()`(내부 `N10::s_mutex` 획득)를 호출하여 CONTRACT §5.1 순서(`CT10::s_stateMutex` → `N10::s_mutex`)를 엄격히 준수한다.
- **[UI-10] Comfort 5상태 매트릭스 및 자동 배지 계약**: `autoComfortEnabled`에 의해 기동된 세션은 Now Playing Bar에 `[🌱 자동]` 배지를 상시 동기화 표출하며, 대시보드에서는 5상태(`is-waiting`, `is-running`, `is-user-priority`, `is-suspended`, `OFF`)를 명확히 가시화하고 AutoOff 래치 시 `[재개]` 액션을 제공한다.

### 7.21 하드웨어 백엔드 타이머 신뢰성 및 안전 계약 (TIMER-1~TIMER-4)

- **[TIMER-1] 하드웨어 백엔드 타이머 신뢰성 계약**: 타이머 설정(`POST /api/v001/control/timer` 또는 AI `set_timer`) 시 백엔드 런타임 타이머(`_session.runtimeAutoOffMin`)에 동기 등록되어, 사용자가 브라우저를 닫거나 단말기 전원이 꺼진 오프라인 상태에서도 10ms 주기 메인 루프에서 기기 자체적으로 세션이 안전하게 정지(`CL_CT10_ControlManager::stopSession()`)된다.
- **[TIMER-2] Comfort 자동 모드 재기동 억제 계약**: 하드웨어 타이머 만료 시 백엔드는 세션 정지와 동시에 `CL_CT10_ControlManager::setAutoComfort(false)`를 호출하여 자동 모드를 영구 해제함으로써, 5분 후 환경 평가로 인한 원치 않는 기기 재기동을 원천 차단한다.
- **[TIMER-3] 브라우저-백엔드 동기 실패 경고 계약**: 웹 클라이언트(`TimerManager`)에서 백엔드 타이머 등록 실패 시, 사일런트 무시를 금지하고 `SNW.ToastUtil.warn`을 통해 사용자에게 브라우저 종속 타이머 위험(창 닫힘 시 유실)을 명확히 고지해야 한다.
- **[TIMER-4] 만료 시 예약 쉼**: 타이머 만료의 `stopSession()`은 활성 예약 구간 안이면 그 예약을 구간 끝까지 쉬게 한다(STATE §2 판정 표 9단계). 만료 직후 같은 예약이 다시 켜지지 않는다.

### 7.22 웹 UI/UX 인터랙션 고도화 및 컴포넌트 격리 계약 (UI-11~UI-13)

규격 원천은 [SPEC §5.7](../specification/SPEC_0204.md#57-화면-인터랙션-규격)이다. 규약 ID만 둔다.

- **[UI-11]** 모니터 히스토리 타임라인 엇갈림 배치
- **[UI-12]** 스튜디오 액션바 분리·AI FAB 은닉
- **[UI-13]** AI 어시스턴트 세그먼트 컨트롤·스마트 입력창

### 7.23 Pause/Stop 이원화 결정 규칙

- **[PAUSE-STOP-1] 온도·DI 이원화 계약**: `tempLow.mode` / `diLow.mode`가 `PAUSE`이면 `ENV_PAUSED(7)` + `pauseReason`으로 진입하며 히스테리시스 재개. `STOP`이면 `AUTOOFF_STOPPED(5)` + reason 12/13으로 래치 진입, 사용자 ACK까지 유지.
- **[PAUSE-STOP-2] PIR 고정 PAUSE**: `pirPause`는 mode 없이 **항상 PAUSE**. `pauseMask` 비트 0.
- **[PAUSE-STOP-3] 다중 Pause 래치**: `pauseMask`에 여러 비트 활성 시, **모두 해소되어야 재개** (`pauseMask == 0`). 대표 `pauseReason`은 우선순위 (PIR > TEMP > DI).
- **[PAUSE-STOP-4] 환경 센서 1초 게이트**: 온도/DI 판정은 `lastEnvCheckMs` 기준 1초 주기 (WCET 예산 25ms 준수). PIR은 게이트 없이 매 tick 판정.
- **[PAUSE-STOP-5] 세션 스냅샷 우선**: `_session.rule`에 세션 시작 시 복사된 규칙만 사용. 세션 중 `profile.rule` 수정은 다음 세션부터 반영 (정책 A 확정).
- **[PAUSE-STOP-6] AUTO 중 사용자 개입**: `AUTO_FULL`/`AUTO_SELECT` 세션 중 사용자가 **프리셋·스타일을 변경하거나 오버라이드**하면(오버라이드 API `isUserManual=true`, `POST /simulation`의 `presetCode`·`styleCode` 값 변경 — 세기·변동성 슬라이더는 제외) `_session.trigger` → `MANUAL`로 **즉시 전환**하고 `type`은 유지한다. `tickAutoComfort`는 `trigger == MANUAL`인 AUTO 세션의 재평가를 생략한다 (정책 A 확정). 구현: `CT10::markUserManualChange()` + `tickAutoComfort()` 앞 가드
- **[PAUSE-STOP-7] `nextPauseReason` 전달**: `ST_CT10_Decision_t`에 `nextPauseReason` 필드 필수. `applyDecision()`에서 `onTriggerPause(p_d.nextPauseReason)` 호출. **`runCtx.pauseReason`을 Decision에서 명시 전달** (이전 값 유지 금지).
- **[PAUSE-STOP-8] PIR 시작 유예**: `_session.startedAt > 0 && (now - _session.startedAt) < holdMs` 구간에서는 `pirPause` 부재(`absent`) 판정을 유예한다.
- **[PAUSE-STOP-9] ENV_PAUSED 수동 재개 1시간 유예**: `POST /api/v001/session/resume` 시 `triggerRt.pauseBypassUntilMs = millis() + 3600000UL`, `pauseMask = 0` 설정. 유예 중 PAUSE 갱신은 스킵하되 STOP 조건(타이머/예약시각/STOP 임계)은 정상 감시한다.
- **[RULE-LIVE-1] 가동 중 규칙 실시간 갱신**: `PATCH /api/v001/session/rule` → `updateActiveSessionRule()` (`CT10::s_stateMutex` 보호 하에 `C10_fromJson_TriggerRule` + `applyRuleToTriggerRt()`, `timerStartMs`/`pausedAccumMs` 보존). `exportStateJson_v02()`에 `_session.autoSwitchReason[64]`/`autoSwitchAtMs` 직렬화.

### 7.24 AUTO_FULL / AUTO_SELECT 위임 계약

- **[AUTO-1] trigger 강제 매핑**: `CL_CT10_ControlManager::startSession(AUTO_FULL, ...)` 호출 시 `trigger`는 **반드시** `MANUAL_AUTO_FULL(4)`. 클라이언트가 임의 trigger 지정해도 W10 라우트에서 강제 덮어씀.
- **[AUTO-2] AUTO_SELECT base 고정**: `autoSelect.baseType`(PRESET/PLAYLIST)과 `basePresetCode`/`baseProfileId`는 세션 시작 시 확정. 세션 중 변경 불가 (다음 세션에 반영).
- **[AUTO-3] AUTO_FULL 재평가 주기**: `tickAutoComfort()` 5분 주기 (`AUTO_COMFORT_INTERVAL_MS = 300000`). 환경 변화 시 프리셋 자동 전환 (S10 crossfade).
- **[AUTO-4] AUTO 중 Pause/Stop 우선**: `checkTriggers()`가 AUTO 세션에도 동일 적용. ENV_PAUSED 진입 시 `tickAutoComfort` 재평가 스킵, STOP 진입 시 세션 종료.
- **[AUTO-5] AUTO 세션의 스냅샷 rule**: `_session.rule`은 세션 시작 시 확정. AUTO_FULL 재평가 시에도 rule은 변경 안 함 (재평가는 프리셋/스타일만).
- **[AUTO-6] rule 전역 기본값**: `payload.rule` 부재 시 `A20_resetTriggerRuleDefault()` 결과 사용 (모든 트리거 disabled). **사용자 명시 rule 없으면 자동 정지 미작동**.
- **[RULE-COMFORT-1] 규칙 스마트 쾌적 평가 범위·주기**: `tickRuleComfort()`는 T-loop `tickLoop()`에서 `tickAutoComfort()` 직후 호출되며 `CT10::s_stateMutex` 보유 구간에서만 실행한다. 대상은 PRESET 세션·PLAYLIST/프로필 실행·스케줄 실행이고 `FIXED`·`AUTO_*`는 제외. 실효 주기 `max(intervalMin, 5)`분, 첫 평가는 실행 단위 시작·재개 후 1주기 뒤.
- **[RULE-COMFORT-2] 세그먼트 실행은 오버라이드 금지**: 프로필·스케줄 실행에서 `level 2` 개입은 `startOverridePreset()`을 호출하지 않고 `triggerRt.rcStyle` 치환 + `sim.applyResolvedWind()`로 반영한다. 오버라이드는 `decideRunSource()` 우선순위가 프로필·스케줄보다 높아 스텝 진행을 멈추기 때문이다. PRESET 세션만 `startOverridePreset(..., isUserManual=false)` 경로를 쓴다.
- **[RULE-COMFORT-3] 사용자 수동 변경 감지 락 컨텍스트**: `markUserManualChange()`는 `startOverrideFixed()`·`applyManualResolved()`(T-async, `isUserManual=true`, 기존 `CT10::s_stateMutex` 보유 구간), `patchSimFromJson()`(T-async `POST /simulation`, 기존 `CT10::s_stateMutex` 보유 구간 — 요청 `presetCode`·`styleCode`를 현재 `sim` 값과 비교)와 `applyMotionSimConfigToSim()`(T-loop, `POST /motion` 설정 저장 지연 반영 — 직전에 반영한 설정값과 비교, 부팅·`reloadAll()` 시 비교 기준 초기화)에서 호출된다. 신규 락 없음.
- **[RULE-COMFORT-4] NVS 기록 빈도**: PRESET 세션의 `level 2` 개입은 `applyManualResolved()` → `CL_N10_NvsManager::setOverridePreset()`으로 개입마다 NVS에 기록한다. 개입은 추천 스타일이 바뀔 때만 최대 5분에 1회이며 `AUTO_SELECT`와 같은 수준이다. 세그먼트 실행 개입은 NVS에 기록하지 않는다.

### 7.25 웹 API 보안·안정화 계약

- **[WEB-SEC-1] 비-`T-loop` 태스크 → `getRootSnapshot()` 규약 준수**: `_routeSystemPatchBody`, `_routeWifiConfigPatchBody`, `routeTimeSet` (`T-async`) 및 `WF10_WiFiMgr::attachWiFiEvents` (`T-sys_evt`) 내 `g_A20_config_root` 직접 접근 4건 제거, `getRootSnapshot()` 원자 스냅샷으로 일원화.
- **[WEB-BODY-1] 단편화 Body 누적 및 누수 차단**: 전 POST/PUT/PATCH 라우트(20건)에 `beginBody`·`appendBody`·`takeBodyBuf`·`freeBody` 적용. `p_index == 0`에서 `requireApiKey` 1회 검사 + 크기 선검사(`1MB`/`G_MAX_REQUEST_BODY`), `ST_W10_BodyAccum` 단일 블록 할당으로 연결 끊김 시 `_tempObject` 자동 해제 보장.
- **[WEB-BODY-2] 이중 `send()` 및 빈 Body Hang 방지**: `onRequest`는 `requireApiKey` + `contentLength() == 0` 분기만 처리(`/ai/cost-reset`은 기본 리셋 `200`, `/control/mode`는 form-urlencoded 지원, 기타 `400`).
- **[WEB-UP-1] 단일 업로드/OTA 소유권 (`s_uploadOwner`)**: 동시 업로드/OTA 진입 시 `G_W10_UPLOAD_BUSY_TAG` 마킹 후 완료 핸들러에서 `429` 응답, `onDisconnect` 콜백으로 파일 핸들/`Update.abort()` 자동 정리.
- **[WEB-STR-1] 정적 경로 상수 및 스레드 안전성**: `CRUD` ID 경로 3종 및 `Monitor` 경로 2종(`G_W10_PATH_MONITOR_EVENTS`/`EXPORT`) `constexpr const char*` 정적 상수화(임시 `String` dangling 방지), `W10_getGeminiApiKey()` `async_tcp` 단일 태스크 전용 문서화.
