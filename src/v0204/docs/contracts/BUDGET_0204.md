# 시간·시스템 자원 예산 (BUDGET_0204)

| 항목 | 값 |
|---|---|
| 계층 | L2 계약 |
| 목적 | 태스크별 WCET·스택·블로킹, 플래시·RAM·LittleFS, FE 번들·HTTP 요청 예산과 판정 기준의 정의 원천 |
| 소유 대상 | 태스크 자원 할당·WCET·스택 예산·관측 지표·메모리 실측·FE 번들 상한 ([README 정의 소유 표](../README_0204.md)) |
| 세트 버전 | [CHANGELOG](../CHANGELOG_0204.md) 첫 행 |

## AI 빠른 참조

| 이럴 때 | 볼 절 | 함께 볼 곳 |
|---|---|---|
| 태스크 코어·우선순위·주기 확인 | [§1](#1-태스크별-자원-할당-매트릭스) | [CONTRACT §1](CONTRACT_0204.md) |
| loopTask에 처리를 추가할 때 | [§2](#2-looptask-wcet-예산-a00_run) | [FLOW §2](FLOW_0204.md#2-메인-루프-파이프라인-a00_run) |
| 라우트 처리 시간(async_tcp) | [§3](#3-async_tcp-wcet) | [API_0204](../specification/API_0204.md) |
| 블로킹 호출을 넣을 때 | [§4](#4-잠재-블로킹-지점-및-완화) | — |
| 스택 여유·`/diag` `stack_hwm` 판정 | [§5](#5-freertos-스택-예산) | [API §2](../specification/API_0204.md#2-system) |
| 관측 지표 | [§6](#6-관측성-메트릭) | — |
| FE 번들 상한·판정 | [§8.5.1](#851-fe-번들-자동-판정-상한) | `lib/fe_budget_0204.py` |
| HTTP 요청 수 | [§8.4](#84-http-요청-예산-spa) | [SPEC §5](../specification/SPEC_0204.md#5-fe-자산화면-구성) |
| RAM·Flash·파티션 | [§9](#9-메모리-사용-실측-buildfs링크-결과) | — |
| 옛 Batch·Phase·Stage별 예산 영향 | `history/MILESTONES_0204.md` | — |

## 목차

1. [태스크별 자원 할당 매트릭스](#1-태스크별-자원-할당-매트릭스)
2. [loopTask WCET 예산 (`A00_run()`)](#2-looptask-wcet-예산-a00_run)
3. [async_tcp WCET](#3-async_tcp-wcet)
4. [잠재 블로킹 지점 및 완화](#4-잠재-블로킹-지점-및-완화)
5. [FreeRTOS 스택 예산](#5-freertos-스택-예산)
6. [관측성 메트릭](#6-관측성-메트릭)
7. [플래시 및 네트워크 소켓 예산](#7-플래시-및-네트워크-소켓-예산)
8. [프론트엔드 자산 예산](#8-프론트엔드-자산-예산)
   - [8.4 HTTP 요청 예산 (SPA)](#84-http-요청-예산-spa)
   - [8.5 예산 대비 실측 판정](#85-예산-대비-실측-판정)
   - [8.7 갱신 주기](#87-갱신-주기)
9. [메모리 사용 실측 (buildfs/링크 결과)](#9-메모리-사용-실측-buildfs링크-결과)

> 절 번호는 재편 전과 같다(결번 §8.1~§8.3·§8.6·§10은 `history/MILESTONES_0204.md`로 보관).

## 1. 태스크별 자원 할당 매트릭스

**대상 코드**: `A00_Main_0204.cpp` · `WF10_WiFiMgr_0204.cpp` · `CT10_Ctl_Basic_0204.cpp` · `W10_Web_Gemini_0204.cpp`

태스크 값(코어·우선순위·주기·스택)의 단일 정의다. 생성 주체와 역할은 [CONTRACT §1](CONTRACT_0204.md#1-실행-컨텍스트-freertos-task).

| 태스크 ID | 명칭 | 코어 | 우선순위 | 주기 | 스택 | WCET | 안전 마진 |
|---|---|---|---|---|---|---|---|
| **T-loop** | `loopTask` | C1/C0 | 1 | 10 ms | 8,192 B | 평상 15~25 ms / Reload 시 단일 스파이크 100~500 ms | WDT 10초 대비 5% 미만 |
| **T-async** | `async_tcp` | C1/C0 | 1 | 비동기 | 라이브러리 설정값([§5](#5-freertos-스택-예산)) | 일반 API < 5 ms | F-05/F-06 위임으로 대기 제거 |
| **T-wf** | `WF10_Reconnect` | Any | 1 | 세마포어 | 8,192 B | 재연결 실패 최대 90초 (5회) | WDT 미등록 (블로킹 허용) |
| **T-dht** | `dht_task` | C1 고정 | 1 | `tempHum.intervalSec`(2초 이상, 기본 5초) | 3,072 B | 미실측 | DHT 읽기 블로킹이 loopTask와 분리 |
| **T-ai** | `gemini_worker` | C1 고정 | 1 | 요청 시(작업 큐) | 10,240 B (`G_AI_WORKER_STACK_BYTES`) | Gemini 왕복(네트워크 대기) | 응답 버퍼는 PSRAM Job 버퍼 |
| **T-sys_evt** | `esp_event_loop` | Any | 20+ | 시스템 | 3,584 B | 이벤트당 < 10 ms | 프레임워크 기본 |
| **T-timer** | `esp_timer` | Any | 22 | SW 타이머 | - | < 1 ms | SNTP 콜백 |

---

## 2. loopTask WCET 예산 (`A00_run()`)

**대상 코드**: `A00_run()` · `CL_CT10_ControlManager::tick()`

| 실행 블록 | WCET (정적 추정) | 비고 |
|---|---|---|
| `esp_task_wdt_reset()` | < 10 μs | 레지스터 갱신 |
| **[F-05] `consumePendingReload()`** | **< 1 μs** | atomic exchange |
| **[F-05] `reloadAll()`** | **100 ~ 500 ms** | Reload 발생 주기에만 1회 스파이크 (WDT 안전) |
| `CL_CT10_ControlManager::tick()` | 1 ~ 5 ms | 40ms 스로틀, FSM + 물리 |
| **`tickAutoComfort()`** | **< 0.1 μs** (게이트 미도달) / **< 150 μs** (기동 시) | 5분 게이트, 평상 조기 반환, 만료 시 추천 산출 및 프리셋 세션 시작 |
| **`tickRuleComfort()`** | **< 1 μs** (규칙 비활성·주기 미도달 조기 반환) / **< 300 μs** (평가 시, 추정) | 실효 주기 `max(intervalMin,5)`분. 평가 시 추천 산출 + `level 2`에서 `S20_resolveWindParams` 1회(세그먼트) 또는 `startOverridePreset`(PRESET). 세그먼트 OFF 구간에서는 매 tick 스냅샷 포인터 캡처(portMUX)만 수행 |
| **[F-06] `_pendingMotionSimApply` 소비** | **< 100 μs** | atomic exchange + 파라미터 복사 |
| `CT10_WS_tick()` | 1 ~ 10 ms | **[D-1]** `consumeAllDirty` `std::atomic<bool>` lock-free (mutex 0회) |
| **[F-03] `g_M10_motionLogic->tick()`** | **< 100 μs** | PIR holdSec 감쇠 |
| `TM10::tick()` | < 100 μs | 1초 게이트, 평상 조기 반환 |
| `C10::processPendingFree()` | < 100 μs | 3초 grace 미도달 즉시 반환 |
| **[F-04] `N10::tick()`** | **< 100 μs** (게이트 미도달) | 10초 게이트, 평상 조기 반환 |
| **`N10::tick()` flush** | **~10 ms** (**[B-1] 단일 commit 전환 후 실측**) | 이전 11회 commit(~100 ms) 대비 **10배 개선** |
| `g_A00_ledController->run()` | < 100 μs | NeoPixel 1-pixel |
| `delay(G_A00_LOOP_DELAY_MS=10)` | 10 ms | **[C-5]** 상수 참조 |
| **`CT10::startSession/pause/resume/stop`** | **< 10 ms** | T-async, s_stateMutex 재귀 |
| **`CT10::tickSchedule` (profileId 탐색)** | **< 1 ms** | 프로필 탐색 O(6), ADR-3 단일 규격 |
| **`checkTriggers()`** | **< 100 μs** (게이트 내) / **< 5 μs** (게이트 밖) | **PIR 매 tick / 온도·DI 1초 게이트** |
| **`initRuleFromPayload()` (세션 시작)** | **< 50 μs** | 세션 시작 1회 (AUTO 계열) |
| **`tickAutoComfort()` AUTO 재평가** | **< 200 μs** | 5분 주기, `AUTO_FULL`/`AUTO_SELECT` 세션 한정 |
| **`tickRuleComfort()` 규칙 개입** | **< 300 μs** (추정, 실측 대상) | 최대 5분 1회, PRESET·프로필·스케줄 실행 한정 |

- **평상시 총**: 15~25 ms / 10ms 주기 → 오버런 평균화
- **차트 브로드캐스트**: +10ms
- **Reload**: +100~500ms 단일 스파이크
- **실측 기록 (`release -Os`, ESP32-S3 Zero)**: 평상시 `ctl`/`ws`/`mot`/`tm`/`nvs`/`led` 합산 `8 ~ 55 μs`, 기존 `MON::tick(getMonitorSnapshot())` 내 DHT22 동기 읽기 `~56.7 ms` 스파이크는 `dht_task` (Core 1, Stack `3,072 B`) 분리 및 `s_dhtMux` 캐시 반환(`< 1 μs`)으로 제거됨

---

## 3. async_tcp WCET

F-05(reload 위임)·F-06(motion sim 위임)·D-1(WS mutex 배치) 적용 상태의 라우트별 처리 시간이다.

**대상 코드**: `CL_W10_WebAPI` · `W10_Web_Routes_*_0204.cpp`

| 라우트 | 주요 실행 | WCET | 개선 전후 |
|---|---|---|---|
| **`POST /api/v001/reload`** | `requestReload()` CAS | **< 1 ms** | 기존 100~500 ms 블로킹 제거 |
| **`POST /api/v001/motion`** | `patchMotionFromJson` + `requestMotionSimApply` | **< 5 ms** | 기존 CT10 mutex 100ms 대기 제거 |
| **`POST /api/v001/motion/pir/feed`** | `CT10::feedPIR()` (**A-2** 위임) | **< 5 ms** | 위임 경유로 락 순서 준수 |
| **`POST /api/v001/simulation`** | `CT10::patchSimFromJson()` (**A-2**) | **< 10 ms** | 위임 경유 |
| **`GET /api/v001/simulation`** | `CT10::exportSimJson()` (**A-2**) | **< 5 ms** | 위임 경유 |
| **`GET /api/v001/state`** | `exportStateJson_v02` (`lastReloadOk` 포함) | **< 2 ms** | N-1 atomic load 지연 0 |
| **`GET /api/v001/diag`** | heap·LittleFS 조회 + `uxTaskGetStackHighWaterMark` 스택 스캔 1회 | **< 2 ms** | 스캔은 미사용 스택 크기 비례(µs 수준), 락 없음 |
| **`POST /api/v001/system`** (POST/PATCH) | **F-2 `_routeSystemPatchBody`** | **< 5 ms** | 헬퍼로 응답 동일 |
| **`POST /api/v001/wifi/config`** (POST/PATCH) | **F-3 `_routeWifiConfigPatchBody`** | **< 10 ms** | 헬퍼, `requestReconnect` 즉시 |
| `POST /api/v001/config/save` | `saveDirtyConfigs()` | 50 ~ 200 ms | 명시적 저장 요청 (동기 I/O 허용) |
| `POST /api/v001/control/factoryReset` | `factoryResetFromDefault()` + **F-1** `N10::resetRuntime()` | 100 ~ 300 ms | NVS resetRuntime 추가 (F-1) |
| **`POST /api/v001/control/ack`** | `ackEventState()` | **< 1 ms** | AUTOOFF 래치 해제 |
| **`GET /api/v001/wifi/state`** | WiFi 상태 JSON 반환 | **< 1 ms** | atomic load 기반 |
| `GET /api/v001/wifi/scan` | `WiFi.scanNetworks()` | 1 ~ 2 초 | 의도된 블로킹 |
| `POST /api/v001/ai/gemini` | PSRAM 버퍼 복사 + `T-ai` 워커 위임 (`202 Accepted`) | **< 5 ms** | `async_tcp` 블로킹 0, `T-ai` 스택 10,240B + PSRAM 버퍼 ~20KB |
| `GET /api/v001/ai/gemini?jobId=` | 비동기 AI Job 상태/결과 조회 | **< 2 ms** | `040.api.js` 적응형 폴링(700ms 후 350ms), TTL 30s |
| `POST /api/v001/ai/execute-action` | `executeAIAction()` 14도구 | **< 10 ms** | 안전 도구 직접 실행 |
| `POST /api/v001/ai/live-token` | `routeAILiveToken()` 검증 | **< 5 ms** | 30분 상한 판정 (초과 시 403) |
| `POST /api/v001/ai/live-func` | Live 툴 위임 프록시 | **< 10 ms** | Gemini Live ➔ CT10 위임 |
| `GET /api/v001/ai/live-config` | `routeAILiveConfig()` | **< 5 ms** | Aoede 보이스 / 30s 프롬프트 캐시 |
| `GET /api/v001/ai/cost-status` | `routeAICostStatus()` | **< 2 ms** | NVS 일일 사용량 스냅샷 |
| `POST /api/v001/ai/usage` | `reportAIUsage()` | **< 5 ms** | 세션 시간 및 비용 NVS 누적 |
| `POST /api/v001/ai/cost-reset` | `resetAICost()` | **< 10 ms** | 당일 비용 수동 리셋 |
| **`POST /api/v001/fileUpload`** | `routeUpload` + safeAbort | **5 ~ 20 ms / 청크** | **N-4** 즉시 close + **[C-4] stale close** |
| **`POST /api/v001/fwUpdate`** | `routeUpdate` + abort 방어 | **수십 초** | **[B-12]** 세션 abort + write 반환 검사 |
| **`GET /html_v0204/*`** | `W10_registerGzipServe` | **1 ~ 3 ms** | **D-3** 스택 버퍼 (힙 0) + **[B-5]** RFC 7231 q-value + `Vary` |
| **`GET /api/v001/windProfile`** | **`routeWindProfile` (B-9)** | **< 2 ms** | 이전 FS read(100ms) → `getRootSnapshot` |
| **`GET /api/v001/config`** | **`routeConfigDirtySave` GET (B-2)** | **< 2 ms** | `getRootSnapshot` (직접 참조 → 스냅샷) |
| **`POST /api/v001/user_profiles/patch`** | **`routeUserProfilesPatch` (B-2)** | **< 5 ms** | 스냅샷 경유 |
| **WS handshake** | **`_wsHandshakeAuth` (B-2)** | **< 1 ms** | `getRootSnapshot` + strlcpy |
| **`POST/PATCH /api/v001/motion`** | **`_routeMotionPatchBody` (B-6)** | **< 5 ms** | F-2/F-3 헬퍼 일관성 |

---

## 4. 잠재 블로킹 지점 및 완화

| 블록 | 최대 블로킹 | 영향 태스크 | 완화 |
|---|---|---|---|
| LittleFS 읽기/쓰기 | 10~200 ms | T-loop (reload) / T-async (save) | 원자적 rename + 크기 상한 |
| `WiFiMulti.run()` | 2초 × 5회 | **T-wf 전용** | 메인 루프 분리 |
| `S10::toChartJson()` | 1~3 ms | T-loop | **D-5** static 고정 배열 (힙 0) |
| WDT 초기화 | < 1 ms | A00_init | 최후단 배치 |
| `reloadAll()` | 100~500 ms | T-loop | WDT 10초 마진 |

---

## 5. FreeRTOS 스택 예산

**대상 코드**: `CL_W10_WebAPI::routeDiag()` · `A00_Main_0204.cpp`

| 태스크 | 할당 | 최대 사용 추정 | 안전 마진 | 관리 |
|---|---|---|---|---|
| `loopTask` | 8,192 B | 3,500~4,500 B | ~3.5 KB | 재귀 깊이 최소화 |
| `async_tcp` | 라이브러리 설정값(`ESP32Async/AsyncTCP`, 미확인) — 기존 기재 4,096 B는 **실측과 모순**(여유만 13.7 KB) | 부팅 후 여유 13,748 B → 부하 후 **13,396 B** | **13,396 B** (≫ 판정 819 B) | `GET /diag` `stack_hwm` 실측(T-178): 병렬 부하 20초(`/config` 158·`/user_profiles` 204·`/state` 227회 + AI 1건) — 상향 불필요. 업로드·OTA 경로는 미포함 |
| `WF10_Reconnect` | 8,192 B | 3,000~4,000 B | ~4.0 KB | HighWaterMark 로깅 |
| `esp_event_loop` | 3,584 B | 2,000~2,500 B | ~1.0 KB | 프레임워크 기본 |
| `dht_task` | 3,072 B | 미실측 | 미실측 | 관측 경로 없음 |
| `gemini_worker` | 10,240 B | 미실측 | 미실측 | 작업마다 `[AI_PROF] … stackHwm=` 로그(`W10_Web_Gemini_0204.cpp`) |

---

## 6. 관측성 메트릭

| 지표 | 수집 위치 | 정상 목표 | 이상 조치 |
|---|---|---|---|
| `dt_max` | `A00_run` 진입/이탈 | < 30 ms (Reload 제외) | WS 스로틀 강화 |
| `reload_cycle_ms` | `reloadAll()` 전후 | < 1,000 ms | LittleFS 조각화 점검 |
| `pendingReload_latency` | `requestReload`→소비 | < 50 ms | loopTask 지연 분석 |
| `stack_hwm` | 각 태스크 종료/주기 | 잔여 > 20% | 스택 증설 |
| `heap_free` | `/api/v001/diag` | > 100 KB | 메모리 누수/OTA 보류 |
| **`ws_mutex_count`** (**D-1**) | WS tick 로그 카운터 | 0회/tick (`std::atomic<bool>`) | lock-free 전환 유지 확인 |
| **`sta_connected_read`** (**D-4**) | `isStaConnected` atomic | 0ms 대기 | WiFi.status() 지연 확인 |

---

## 7. 플래시 및 네트워크 소켓 예산

현행 LittleFS·Flash 용량은 [§9](#9-메모리-사용-실측-buildfs링크-결과), 동시 정적 요청 수는 [§8.4](#84-http-요청-예산-spa)가 원천이다. 옛 절감·소켓 수치는 `history/MILESTONES_0204.md`에 보관한다.
---

## 8. 프론트엔드 자산 예산

자산 구성은 [SPEC §5](../specification/SPEC_0204.md#5-fe-자산화면-구성)가 원천이고, 이 절은 바이트·요청 수 예산과 판정만 둔다.

### 8.4 HTTP 요청 예산 (SPA)

**대상 코드**: `W10_Web_Static_0204.cpp` · `040.api.js`

> 측정 조건: 배포본 `?prod` + Mock API(`test_e2e/mock_api_0204.py --dist`), 레벨 L2. 캐시 동작은 펌웨어 `W10_Web_Static_0204.cpp`의 `Cache-Control` 정책 기준 — HTML `no-cache, must-revalidate`(ETag·Last-Modified 없음 → 304 없이 200 재전송), 번들 **`public, max-age=86400`** (등록 경로·`onNotFound` 동일).

| 시나리오 | 정적 HTTP | REST (`/api/v001/*`) | WS | 비고 |
|---|---:|---:|---:|---|
| 첫 방문 (Dashboard) | **6** (HTML 1 + CSS 2 + JS 3, 모두 gzip) | 5 (`state`, `comfort`, `comfort/auto`, `user_profiles`, `sim/chart`) | 4 | WS: `state`·`summary`·`metrics`·`chart` (L3 이상은 `log` 추가 → 5) |
| 화면 전환 (해시 라우팅) | **0** | 화면별 (예: 설정 4 — `system`·`version`·`diag`·`wifi/state`) | 0 | 기존 WS 유지 |
| 새로고침 | **1** (HTML, 200) | 현재 화면 기준 | 4 (재연결) | 번들 5종은 `max-age=86400` 동안 브라우저 캐시 사용 (`?v=` 내용 해시가 같으면 재다운로드 없음) |
| 하드 리로드 / 캐시 만료 | **6** | 현재 화면 기준 | 4 | 번들 변경 시 `?v=` 해시가 바뀌어 즉시 재다운로드 |

**판정**: 정적 자산 요청은 첫 방문 6건, 이후 화면 전환 0건으로 SPA 목표(페이지 이동 시 정적 재요청 없음)를 충족한다. 304 응답은 발생하지 않는다.
- 참고: 번들 URL에 내용 해시가 붙으므로 `immutable`·장기 `max-age`로 새로고침·재방문 비용을 더 줄일 수 있다(펌웨어 `W10_Web_Static_0204.cpp` 변경 — 별도 승인 과제).

### 8.5 예산 대비 실측 판정

**대상 코드**: `lib/fe_budget_0204.py` · `pio_gzip_0204.py`

#### 8.5.1 FE 번들 자동 판정 상한

> 아래 바이트 상한은 `src/v0204/tools/lib/fe_budget_0204.py`의 `DEFAULT_LIMITS_BYTES`가 사본으로 보유하며, `pio_gzip_0204.py` 스테이징 말미와 `test_unit/run_unit_0204.py` `budget` 단계에서 자동 판정한다. **상한 변경 시 본 표와 사본을 같은 커밋으로 갱신**한다.
> - **판정 모드 `strict`**: esbuild Minify(`lib/fe_minify_0204.cjs`, 식별자 유지) 적용 후 실측 × 1.10 올림 — 초과 시 빌드 실패(`tool_config_0204.jsonc` `budget.mode`, ENV `V0204_BUDGET_MODE`)
> - **폴백 예외 (NFR-02)**: `node`/`esbuild` 미가용·변환 오류·`V0204_NO_MINIFY`로 원문 gzip 청크가 생긴 실행은 해당 실행에 한해 `warn`으로 강등하고 경고를 출력한다. CI(`ci_1`·`ci_4`)는 `V0204_STRICT_MINIFY=1`로 폴백 자체를 실패 처리한다.
> - 단위: 바이트(B), 표기 KB = 1,024 B

| 에셋 (`fe/dist/html_v0204/`) | Minify 전 gz | Minify 후 gz | 상한 (산정 기준 × 1.10) | 사용률 | 판정 |
|---|---:|---:|---:|---:|:---:|
| `app_core_0204.js.gz` | 42,838 B | 31,973 B *(산정 기준 31,746 B)* | 34,921 B | 91.6% | ✅ |
| `app_ui_0204.js.gz` | 31,227 B | 21,148 B | 23,263 B | 90.9% | ✅ |
| `app_pages_0204.js.gz` | 86,395 B | 66,726 B | 73,399 B | 90.9% | ✅ |
| `common_base_0204.css.gz` | 11,126 B | 5,977 B | 6,575 B | 90.9% | ✅ |
| `common_pages_0204.css.gz` | 8,297 B | 6,145 B | 6,760 B | 90.9% | ✅ |
| `index.html.gz` | 2,496 B | 2,482 B | 2,731 B | 90.9% | ✅ |
| **FE 합계 gzip** | **182,379 B (178.1 KB)** | **134,567 B (131.4 KB)** *(산정 기준 134,340 B)* | **147,774 B (144.3 KB)** | 91.1% | ✅ (strict) |

> **장기 목표 대비 (Minify 후 전 항목 충족)**: JS gz 119,847 B(117.0 KB) < 125 KB ✅ · CSS gz 12,238 B(12.0 KB) < 20 KB ✅ · HTML gz 2,482 B(2.4 KB) < 3 KB ✅ · 합계 131.4 KB < 150 KB ✅. 결정적 gzip(mtime=0)과 내용 해시 캐시 버스팅(`?v=<SHA-256 10자리>`)으로 동일 입력 재스테이징 시 dist 바이트가 동일하다. `fe/dist/json/*.json` 9종(gzip 아님, 공백 제거 압축 JSON **15,139 B**)은 판정 대상 외(정보 표기).

### 8.7 갱신 주기

**대상 코드**: `lib/fe_budget_0204.py`

| 트리거 | 갱신 항목 |
|---|---|
| 번들 내용 변경(페이지·컴포넌트·i18n) | §8.5.1 실측 열 (`pio_gzip_0204.py` 출력) |
| 상한 변경 | §8.5.1 상한 열 + `lib/fe_budget_0204.py` `DEFAULT_LIMITS_BYTES` (같은 커밋) |
| 화면 REST·WS 호출 수 변경 | §8.4 |
| 예산 초과 | §8.5.1 판정 + 분할·축소 검토 |

---

## 9. 메모리 사용 실측 (buildfs/링크 결과)

**대상 코드**: `boards/partitions_4mb_ota_0204.csv` · `platformio.ini` · `pio_gzip_0204.py`

> **현행 파티션 SSOT**: `boards/partitions_4mb_ota_0204.csv` (S3/C3 공통 — `app0`/`app1` 각 **`1,900,544 B` / 1,856 KB**, `spiffs`/LittleFS **`262,144 B` / 256 KB**, `coredump` **`65,536 B` / 64 KB**).

| 자원 | 사용 | 총량 | 여유 | 판정 |
|---|---|---|---|---|
| **S3 RAM** | 104,220 B (31.8%) | 327,680 B | 223,460 B (68.2%) | ✅ BUDGET §6 >100KB 충족 |
| **S3 Flash (`firmware.bin`)** | 1,583,296 B (83.3%) *(ELF 1,539,272 B / 81.0%)* | 1,900,544 B (`app0`) | 317,248 B (16.7%) | ✅ OTA 2슬롯 확보 |
| **C3 RAM** | 95,236 B (29.1%) | 327,680 B | 232,444 B (70.9%) | ✅ BUDGET §6 >100KB 충족 |
| **C3 Flash (`firmware.bin`)** | 1,742,432 B (91.7%) *(ELF 1,643,219 B / 86.5%)* | 1,900,544 B (`app0`) | 158,112 B (8.3%) | ✅ OTA 2슬롯 확보 |
| **LittleFS payload (`fe/dist`)** | 150,931 B (57.6%, `gz` 135,792 + `json` 15,139) | 262,144 B (`spiffs`) | 111,213 B (42.4%, 메타데이터 제외) | ⚠ `littlefs.bin` 256 KB 수납. 단 실기 사용량(4 KB 블록·폴더 메타데이터 포함)은 부팅 직후 **245,760 B(60/64블록)** — 설정 저장(`.tmp`+`.bak`)에 남는 블록이 4개뿐이라 백업이 한 세대로 줄어든다. 근본 대책 `BL-052` |
| **.bss 증가 (D-5)** | +4.8 KB (`s_snapshot`) | - | - | heap 회피, RAM 여유 흡수 |
| **규칙 스마트 쾌적 증가분** | S3 RAM **+160 B** (104,380 B / 31.9%), S3 Flash ELF **+3,348 B** (1,542,620 B / 81.2%) — `triggerRt.rc*`(2×`MAX_CODE_LEN`+6 B), 비교 기준 버퍼 2×`MAX_CODE_LEN`, 신규 함수 7개. FE 번들 `_total_fe_gz` 135,611 / 147,774 B (91.8%, strict PASS). `/state` `control.session.ruleComfort` 약 150 B 증가 | - | - | ✅ 여유 내 |

> **4MB Flash 및 향후 후보 보드 정합**:
> - **ESP32-S3 Zero (기본)**: 4MB Flash / 2MB PSRAM. `app0`/`app1` 각 1,856 KB(OTA 2슬롯) + LittleFS 256 KB + coredump 64 KB.
> - **ESP32-C3 Zero (서브)**: 4MB Flash / No-PSRAM. 동일 파티션 테이블 적용 (RAM 95,236 B / 29.1%, Flash 1,742,432 B / 91.7%, `app0` 잔여 158,112 B).
> - **ESP32-S3-N16R8 (향후 후보/주석·참조용)**: 16MB Flash / 8MB OPI PSRAM (`platformio.ini` 주석 보존, `board_build.partitions = default_16MB.csv`).

---
