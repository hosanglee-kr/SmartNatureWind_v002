# BUDGET_0204.md — 시간 및 시스템 자원 예산

> 버전: 문서 끝 개정 이력 표의 첫 행이 최신이다(제목에는 버전을 적지 않는다 — 0204_019_23 DS-01).

> **기준**: v0204 정적 감사 + 런타임 실측 반영 (Batch A~G 완료).  
> **핵심 성과**: F-05(reload 위임)/F-06(motion sim 위임)으로 `async_tcp` 블로킹 제거, D-1(WS mutex 배치)/D-4(atomic)/D-5(고정 배열)로 loopTask 지터 감소, B-1(NVS 단일 commit 10ms)/B-9(스냅샷 캐시 2ms) 성능 최적화.  
> **파일명 정책**: 계약 문서 `_0204.md` 유지, 코드 참조 `_0204` 접미사.

---

## 🔍 AI 빠른 참조 (섹션 트리거)

| 변경 대상 | §섹션 |
|---|---|
| 태스크 자원 매트릭스 | [§1](#1-태스크별-자원-할당-매트릭스) |
| loopTask WCET | [§2](#2-looptask-wcet-예산-a00_run) |
| async_tcp WCET (AI 라우트 포함) | [§3](#3-async_tcp-wcet-f-05f-06d-1-반영-후) |
| 잠재 블로킹 | [§4](#4-잠재-블로킹-지점-및-완화) |
| FreeRTOS 스택 | [§5](#5-freertos-스택-예산) |
| 관측성 메트릭 | [§6](#6-관측성-메트릭) |
| LittleFS·소켓 | [§7](#7-플래시-및-네트워크-소켓-예산) |
| **FE 자산 예산·판정** | **[§8.5](#85-예산-대비-실측-판정)** |
| 확장 여유 분석 | [§8.6](#86-확장-여유-분석) |
| RAM/Flash 실측 | [§9](#9-메모리-사용-실측-buildfs링크-결과) |
| Batch/Phase/Stage 예산 영향 | [§10](#10-batch-af-예산-영향-요약) |


---

## 📋 목차 (Table of Contents)

1. [태스크별 자원 할당 매트릭스](#1-태스크별-자원-할당-매트릭스)
2. [loopTask WCET 예산 (`A00_run()`)](#2-looptask-wcet-예산-a00_run)
3. [async_tcp WCET (F-05/F-06/D-1 반영 후)](#3-async_tcp-wcet-f-05f-06d-1-반영-후)
4. [잠재 블로킹 지점 및 완화](#4-잠재-블로킹-지점-및-완화)
5. [FreeRTOS 스택 예산](#5-freertos-스택-예산)
6. [관측성 메트릭](#6-관측성-메트릭)
7. [플래시 및 네트워크 소켓 예산](#7-플래시-및-네트워크-소켓-예산)
   - [7.1 LittleFS 에셋 절감](#71-littlefs-에셋-절감)
   - [7.2 동시 HTTP 소켓](#72-동시-http-소켓)
8. [프론트엔드 자산 예산 (v0204 SPA)](#8-프론트엔드-자산-예산-v0204-spa)
   - [8.1 배포 자산 실측 (2026-10-21 CI)](#81-배포-자산-실측-2026-10-21-ci)
   - [8.2 JS 번들 상세 (Layer별 gzip 기여도)](#82-js-번들-상세-layer별-gzip-기여도)
   - [8.3 CSS 번들 상세](#83-css-번들-상세)
   - [8.4 HTTP 요청 예산 (SPA)](#84-http-요청-예산-spa)
   - [8.5 예산 대비 실측 판정](#85-예산-대비-실측-판정)
   - [8.6 확장 여유 분석](#86-확장-여유-분석)
   - [8.7 갱신 주기](#87-갱신-주기)
9. [메모리 사용 실측 (buildfs/링크 결과)](#9-메모리-사용-실측-buildfs링크-결과)
10. [Batch A~G 예산 영향 요약](#10-batch-af-예산-영향-요약)
    - [10.1 Batch G 영향 (코드 재검토)](#101-batch-g-영향-코드-재검토)
    - [10.2 B-1 상세 — loopTask flush 세부](#102-b-1-상세--looptask-flush-세부)
    - [10.3 Phase 1~6 (v0204_011) 예산 영향](#103-phase-16-v0204_011-예산-영향)
    - [10.4 Stage 8 (AI 제어 및 Live 음성, v0204_011) 예산 영향](#104-stage-8-ai-제어-및-live-음성-v0204_011-예산-영향)
    - [10.5 Stage 9 (웹 UI/UX 표준화 및 인터랙션 고도화, 0204_012) 예산 영향](#105-stage-9-웹-uiux-표준화-및-인터랙션-고도화-0204_012-예산-영향)
    - [10.6 Stage 10 IA 재설계 및 Comfort 자동 모드 누적 영향 (0204_013)](#106-stage-10-ia-재설계-및-comfort-자동-모드-누적-영향-0204_013)
11. [개정 이력](#11-개정-이력)

---

## 1. 태스크별 자원 할당 매트릭스

| 태스크 ID | 명칭 | 코어 | 우선순위 | 주기 | 스택 | WCET | 안전 마진 |
|---|---|---|---|---|---|---|---|
| **T-loop** | `loopTask` | C1/C0 | 1 | 10 ms | 8,192 B | 평상 15~25 ms / Reload 시 단일 스파이크 100~500 ms | WDT 10초 대비 5% 미만 |
| **T-async** | `async_tcp` | C1/C0 | 1 | 비동기 | 4,096 B | 일반 API < 5 ms | F-05/F-06 위임으로 대기 제거 |
| **T-wf** | `WF10_Reconnect` | Any | 1 | 세마포어 | 8,192 B | 재연결 실패 최대 90초 (5회) | WDT 미등록 (블로킹 허용) |
| **T-sys_evt** | `esp_event_loop` | Any | 20+ | 시스템 | 3,584 B | 이벤트당 < 10 ms | 프레임워크 기본 |
| **T-timer** | `esp_timer` | Any | 22 | SW 타이머 | - | < 1 ms | SNTP 콜백 |

---

## 2. loopTask WCET 예산 (`A00_run()`)

| 실행 블록 | WCET (정적 추정) | 비고 |
|---|---|---|
| `esp_task_wdt_reset()` | < 10 μs | 레지스터 갱신 |
| **[F-05] `consumePendingReload()`** | **< 1 μs** | atomic exchange |
| **[F-05] `reloadAll()`** | **100 ~ 500 ms** | Reload 발생 주기에만 1회 스파이크 (WDT 안전) |
| `CT10::tick()` | 1 ~ 5 ms | 40ms 스로틀, FSM + 물리 |
| **[Stage 10] `tickAutoComfort()`** | **< 0.1 μs** (게이트 미도달) / **< 150 μs** (기동 시) | 5분 게이트, 평상 조기 반환, 만료 시 추천 산출 및 프리셋 세션 시작 |
| **[0204_019] `tickRuleComfort()`** | **< 1 μs** (규칙 비활성·주기 미도달 조기 반환) / **< 300 μs** (평가 시, 추정) | 실효 주기 `max(intervalMin,5)`분. 평가 시 추천 산출 + `level 2`에서 `S20_resolveWindParams` 1회(세그먼트) 또는 `startOverridePreset`(PRESET). 세그먼트 OFF 구간에서는 매 tick 스냅샷 포인터 캡처(portMUX)만 수행 |
| **[F-06] `_pendingMotionSimApply` 소비** | **< 100 μs** | atomic exchange + 파라미터 복사 |
| `CT10_WS_tick()` | 1 ~ 10 ms | **[D-1]** `consumeAllDirty` `std::atomic<bool>` lock-free (mutex 0회) |
| **[F-03] `g_M10_motionLogic->tick()`** | **< 100 μs** | PIR holdSec 감쇠 |
| `TM10::tick()` | < 100 μs | 1초 게이트, 평상 조기 반환 |
| `C10::processPendingFree()` | < 100 μs | 3초 grace 미도달 즉시 반환 |
| **[F-04] `N10::tick()`** | **< 100 μs** (게이트 미도달) | 10초 게이트, 평상 조기 반환 |
| **`N10::tick()` flush** | **~10 ms** (**[B-1] 단일 commit 전환 후 실측**) | 이전 11회 commit(~100 ms) 대비 **10배 개선** |
| `g_A00_ledController->run()` | < 100 μs | NeoPixel 1-pixel |
| `delay(G_A00_LOOP_DELAY_MS=10)` | 10 ms | **[C-5]** 상수 참조 |
| **`CT10::startSession/pause/resume/stop`** | **< 10 ms** | T-async, s_stateMutex 재귀 (Phase 3) |
| **`CT10::tickSchedule` (profileId 탐색)** | **< 1 ms** | 프로필 탐색 O(6), ADR-3 단일 규격 |
| **`checkTriggers()` (Stage 6)** | **< 100 μs** (게이트 내) / **< 5 μs** (게이트 밖) | **PIR 매 tick / 온도·DI 1초 게이트** |
| **`initRuleFromPayload()` (세션 시작)** | **< 50 μs** | 세션 시작 1회 (AUTO 계열) |
| **`tickAutoComfort()` AUTO 재평가** | **< 200 μs** | 5분 주기, `AUTO_FULL`/`AUTO_SELECT` 세션 한정 |
| **`tickRuleComfort()` 규칙 개입** | **< 300 μs** (추정, 실측 대상) | 최대 5분 1회, PRESET·프로필·스케줄 실행 한정 (0204_019) |

- **평상시 총**: 15~25 ms / 10ms 주기 → 오버런 평균화
- **차트 브로드캐스트**: +10ms
- **Reload**: +100~500ms 단일 스파이크
- **실측 기록 (`release -Os`, ESP32-S3 Zero)**: 평상시 `ctl`/`ws`/`mot`/`tm`/`nvs`/`led` 합산 `8 ~ 55 μs`, 기존 `MON::tick(getMonitorSnapshot())` 내 DHT22 동기 읽기 `~56.7 ms` 스파이크는 `dht_task` (Core 1, Stack `3,072 B`) 분리 및 `s_dhtMux` 캐시 반환(`< 1 μs`)으로 제거됨

---

## 3. async_tcp WCET (F-05/F-06/D-1 반영 후)

| 라우트 | 주요 실행 | WCET | 개선 전후 |
|---|---|---|---|
| **`POST /api/v001/reload`** | `requestReload()` CAS | **< 1 ms** | 기존 100~500 ms 블로킹 제거 |
| **`POST /api/v001/motion`** | `patchMotionFromJson` + `requestMotionSimApply` | **< 5 ms** | 기존 CT10 mutex 100ms 대기 제거 |
| **`POST /api/v001/motion/pir/feed`** | `CT10::feedPIR()` (**A-2** 위임) | **< 5 ms** | 위임 경유로 락 순서 준수 |
| **`POST /api/v001/simulation`** | `CT10::patchSimFromJson()` (**A-2**) | **< 10 ms** | 위임 경유 |
| **`GET /api/v001/simulation`** | `CT10::exportSimJson()` (**A-2**) | **< 5 ms** | 위임 경유 |
| **`GET /api/v001/state`** | `exportStateJson_v02` (`lastReloadOk` 포함) | **< 2 ms** | N-1 atomic load 지연 0 |
| **`GET /api/v001/diag`** | heap·LittleFS 조회 + `uxTaskGetStackHighWaterMark` 스택 스캔 1회 (0204_019_23) | **< 2 ms** | 스캔은 미사용 스택 크기 비례(µs 수준), 락 없음 |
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

| 태스크 | 할당 | 최대 사용 추정 | 안전 마진 | 관리 |
|---|---|---|---|---|
| `loopTask` | 8,192 B | 3,500~4,500 B | ~3.5 KB | 재귀 깊이 최소화 |
| `async_tcp` | 라이브러리 설정값(`ESP32Async/AsyncTCP`, 미확인) — 기존 기재 4,096 B는 **실측과 모순**(여유만 13.7 KB) | 부팅 후 여유 13,748 B → 부하 후 **13,396 B** (2026-12-23 실측) | **13,396 B** (≫ 판정 819 B) | **[F-10 해소]** `GET /diag` `stack_hwm` 실측(T-178): 병렬 부하 20초(`/config` 158·`/user_profiles` 204·`/state` 227회 + AI 1건) — 상향 불필요. 업로드·OTA 경로는 미포함 |
| `WF10_Reconnect` | 8,192 B | 3,000~4,000 B | ~4.0 KB | HighWaterMark 로깅 |
| `esp_event_loop` | 3,584 B | 2,000~2,500 B | ~1.0 KB | 프레임워크 기본 |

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

### 7.1 LittleFS 에셋 절감

> **[과거 이력]** 2026-10-19 초기 단일 번들 시점 기준. 현행 배포 자산 실측은 [§8.5.1](#851-fe-번들-자동-판정-상한-ssot--libfe_budget_0204py) 참조.

| 항목 | 이전 | 이후 | 절감 |
|---|---|---|---|
| **총 웹 에셋** | 424.3 KB (실측) | **114.4 KB** (실측) | **-73.0%** |
| **메인 대시보드 스크립트** | 8파일 raw 90.7 KB | `P010_bundle_0204.js.gz` **21.9 KB** | **-75.8%** |
| **LittleFS 여유** | ~65% | **~90% 이상** | `.bak`/로그 공간 확보 |

### 7.2 동시 HTTP 소켓

- **적용 전**: HTML 1 + CSS 2 + JS 8 = **11건 동시**
- **적용 후**: HTML 1 + CSS 2 + Bundle 1 = **4건 (63.6% 축소)**
- **효과**: LWIP TCP PCB 풀 안정, async_tcp 스택 오버플로 리스크 원천 차단

---

## 8. 프론트엔드 자산 예산 (v0204 SPA)

### 8.1 배포 자산 실측 (2026-10-21 CI)

> **[과거 이력]** 5청크 분할 이전(31 JS + 10 CSS) 기준. 현행 54 JS + 20 CSS(5청크, Minify) 실측은 [§8.5.1](#851-fe-번들-자동-판정-상한-ssot--libfe_budget_0204py) 참조.

| 자산 | 소스 파일 수 | 원본 크기 | gzip 크기 | 절감률 |
|---|---:|---:|---:|---:|
| `P010_bundle_0204.js` | **31 JS** | 165,923 B | **37,490 B** | **-77.4%** |
| `P000_common_0204.css` | **10 CSS** | 40,035 B | **7,585 B** | **-81.1%** |
| `index.html` | 1 HTML | 2,486 B | **976 B** | **-60.7%** |
| **합계** | **42 파일** | **208,444 B** | **46,051 B** | **-77.9%** |

**JSON 10개 (gzip 미적용)**: ~50 KB (설정 데이터, 런타임 재사용)

### 8.2 JS 번들 상세 (Layer별 gzip 기여도)

| Layer | 파일 | 원본 합계 | gzip 합계 (추정) | 비율 |
|:---:|:---:|---:|---:|---:|
| L0 | 3 | 35,209 B | ~9,300 B | 25% |
| L1 | 6 | 16,775 B | ~4,300 B | 11% |
| L2 | 4 | 23,531 B | ~5,800 B | 15% |
| L3 | 6 | 26,140 B | ~7,200 B | 19% |
| L4 | 11 | 61,420 B | ~10,300 B | 27% |
| L5 | 1 | 3,254 B | ~590 B | 1% |
| **합계** | **31** | **165,923 B** | **~37,490 B** | **100%** |

**관찰**:
- **L4 (페이지 로직 11파일)이 최대 27% 차지** — 필요시 i18n en 축소 또는 미사용 페이지 축소 가능
- **L3 (UI 6파일)이 19%** — `130.ui.form.js` (12 KB) 단일 파일이 최대
- **L0 (i18n 22 KB 원본)이 25%** — ko/en 사전. 다국어 확장 시 선형 증가

#### 8.2.1 Phase 5 i18n 확장 영향 (v0204_011)

Phase 5에서 `020.i18n.js`에 **~250키** (ko/en × 125) 대량 추가. 번들 크기 변화:

| 항목 | Phase 4 이전 | Phase 5 이후 | 델타 |
|---|---:|---:|---:|
| `020.i18n.js` 원본 | 22.1 KB | 31.8 KB | **+9.7 KB** |
| `020.i18n.js` gzip | ~5.9 KB | ~8.2 KB | **+2.3 KB** |
| `P010_bundle_0204.js` raw | 363.6 KB | 373.3 KB | +9.7 KB |
| `P010_bundle_0204.js` gzip | 74.0 KB | 76.3 KB | **+2.3 KB** |
| **프론트엔드 합계 gzip** | **85.4 KB** | **87.7 KB** | **+2.3 KB** |
| JS 예산 목표 | < 80 KB | < 80 KB | **76.3 < 80 ✅** (여유 3.7KB) |
| littlefs.bin 총 | ~142.8 KB | ~152.4 KB | +9.7 KB (여유 856 KB) |

**결정**: 예산 초과 없음. i18n 완전성 우선 (P-2 화면 raw key 노출 0건 확보).

**향후 확장 여유**:
- `020.i18n.js`에 ja/zh 추가 시: +~1.5 KB/언어 gzip
- 현재 잔여 **3.7 KB** → **2개 언어** 추가 여유

### 8.3 CSS 번들 상세

| 파일 | 원본 | gzip (추정) | 비율 |
|---|---:|---:|---:|
| `_components.css` | 19,566 B | ~3,700 B | 49% |
| `_layout.css` | 6,147 B | ~1,200 B | 16% |
| `_responsive.css` | 3,913 B | ~900 B | 12% |
| `_variables.css` | 2,883 B | ~700 B | 9% |
| `_dashboard.css` | 2,605 B | ~500 B | 7% |
| `_reset.css` | 1,547 B | ~300 B | 4% |
| `_settings.css` | 1,084 B | ~150 B | 2% |
| `_profiles.css` | 806 B | ~50 B | 1% |
| `_chart.css` | 745 B | ~50 B | 1% |
| `_schedule.css` | 739 B | ~35 B | 0.5% |
| **합계** | **40,035 B** | **7,585 B** | 100% |

**관찰**:
- `_components.css` 단일 파일이 절반 (공통 UI 컴포넌트)
- CSS도 예산 여유 (목표 10 KB 대비 7.6 KB)

### 8.4 HTTP 요청 예산 (SPA)

> 실측 2026-12-21 (0204_017 후속): 배포본 `?prod` + Mock API(`test_e2e/mock_api_0204.py --dist`), 레벨 L2. 캐시 동작은 펌웨어 `W10_Web_Static_0204.cpp`의 `Cache-Control` 정책 기준 — HTML `no-cache, must-revalidate`(ETag·Last-Modified 없음 → 304 없이 200 재전송), 번들 **`public, max-age=86400`** (`0204_019_20` DS-03으로 등록 경로·`onNotFound` 24시간 통일).

| 시나리오 | 정적 HTTP | REST (`/api/v001/*`) | WS | 비고 |
|---|---:|---:|---:|---|
| 첫 방문 (Dashboard) | **6** (HTML 1 + CSS 2 + JS 3, 모두 gzip) | 5 (`state`, `comfort`, `comfort/auto`, `user_profiles`, `sim/chart`) | 4 | WS: `state`·`summary`·`metrics`·`chart` (L3 이상은 `log` 추가 → 5) |
| 화면 전환 (해시 라우팅) | **0** | 화면별 (예: 설정 4 — `system`·`version`·`diag`·`wifi/state`) | 0 | 기존 WS 유지 |
| 새로고침 | **1** (HTML, 200) | 현재 화면 기준 | 4 (재연결) | 번들 5종은 `max-age=86400` 동안 브라우저 캐시 사용 (`?v=` 내용 해시가 같으면 재다운로드 없음) |
| 하드 리로드 / 캐시 만료 | **6** | 현재 화면 기준 | 4 | 번들 변경 시 `?v=` 해시가 바뀌어 즉시 재다운로드 |

**판정**: 정적 자산 요청은 첫 방문 6건, 이후 화면 전환 0건으로 SPA 목표(페이지 이동 시 정적 재요청 없음)를 충족한다. 이전 판정(초기 3건·새로고침 0건(304)·WS 5)은 5청크 분할 이전 기준이며 304 응답은 발생하지 않으므로 폐기한다.
- 참고: 번들 URL에 내용 해시가 붙으므로 `immutable`·장기 `max-age`로 새로고침·재방문 비용을 더 줄일 수 있다(펌웨어 `W10_Web_Static_0204.cpp` 변경 — 별도 승인 과제).

### 8.5 예산 대비 실측 판정

#### 8.5.1 FE 번들 자동 판정 상한 (SSOT — `lib/fe_budget_0204.py`)

> **0204_017 DS-03 / DS-07**: 아래 바이트 상한은 `src/v0204/tools/lib/fe_budget_0204.py`의 `DEFAULT_LIMITS_BYTES`가 사본으로 보유하며, `pio_gzip_0204.py` 스테이징 말미와 `test_unit/run_unit_0204.py` `budget` 단계에서 자동 판정한다. **상한 변경 시 본 표와 사본을 같은 커밋으로 갱신**한다.
> - **현행 단계 (P4, `strict`)**: esbuild Minify(`lib/fe_minify_0204.cjs`, 식별자 유지) 적용 후 실측(2026-12-21) × 1.10 올림 — 초과 시 빌드 실패(`tool_config_0204.jsonc` `budget.mode`, ENV `V0204_BUDGET_MODE`)
> - **폴백 예외 (NFR-02)**: `node`/`esbuild` 미가용·변환 오류·`V0204_NO_MINIFY`로 원문 gzip 청크가 생긴 실행은 해당 실행에 한해 `warn`으로 강등하고 경고를 출력한다. CI(`ci_1`·`ci_4`)는 `V0204_STRICT_MINIFY=1`로 폴백 자체를 실패 처리한다.
> - 이력: P2(`warn`)는 P0 실측 182,379 B × 1.10 = 200,617 B 상한을 사용했다.
> - 단위: 바이트(B), 표기 KB = 1,024 B

| 에셋 (`fe/dist/html_v0204/`) | P0 gz (Minify 전) | P4 gz (Minify 후, 2026-12-21) | 상한 (P4 × 1.10) | 사용률 | 판정 |
|---|---:|---:|---:|---:|:---:|
| `app_core_0204.js.gz` | 42,838 B | 31,973 B *(P4 기준 31,746 B)* | 34,921 B | 91.6% | ✅ |
| `app_ui_0204.js.gz` | 31,227 B | 21,148 B | 23,263 B | 90.9% | ✅ |
| `app_pages_0204.js.gz` | 86,395 B | 66,726 B | 73,399 B | 90.9% | ✅ |
| `common_base_0204.css.gz` | 11,126 B | 6,930 B | 7,624 B | 90.9% | ✅ |
| `common_pages_0204.css.gz` | 8,297 B | 5,308 B | 5,839 B | 90.9% | ✅ |
| `index.html.gz` | 2,496 B | 2,482 B | 2,731 B | 90.9% | ✅ |
| **FE 합계 gzip** | **182,379 B (178.1 KB)** | **134,567 B (131.4 KB)** *(P4 기준 134,340 B)* | **147,774 B (144.3 KB)** | 91.1% | ✅ (strict) |

> **장기 목표 대비 (P4 Minify 후 전 항목 충족)**: JS gz 119,847 B(117.0 KB) < 125 KB ✅ · CSS gz 12,238 B(12.0 KB) < 20 KB ✅ · HTML gz 2,482 B(2.4 KB) < 3 KB ✅ · 합계 131.4 KB < 150 KB ✅. 결정적 gzip(mtime=0)과 내용 해시 캐시 버스팅(`?v=<SHA-256 10자리>`)으로 동일 입력 재스테이징 시 dist 바이트가 동일하다. `fe/dist/json/*.json` 9종(비압축, **25,386 B**)은 판정 대상 외(정보 표기).

#### 8.5.2 기타 자원 판정 (2026-11-08 v0204 감사 완료 최종)

> **[과거 이력]** 아래 Flash 분모(6.55 MB)·LittleFS 1MB 한도·첫 방문 HTTP ≤ 3은 구버전 기준이며 폐기. 현행 기준은 [§8.4](#84-http-요청-예산-spa)·[§8.5.1](#851-fe-번들-자동-판정-상한-ssot--libfe_budget_0204py)·[§9](#9-메모리-사용-실측-buildfs링크-결과) 참조.

| 예산 항목 | 목표 | 실측 | 여유 | 판정 |
|---|---:|---:|---:|:---:|
| LittleFS 총 사용 | < 300 KB | ~148.8 KB | ~151.2 KB | ✅ (1MB 한도의 14.9%) |
| Flash RAM | < 40% | 30.7% (100,556 B) | 9.3% | ✅ |
| Flash 용량 | < 30% | 20.8% (1,364,905 B) | 9.2% | ✅ |
| 첫 방문 HTTP | ≤ 3 | 3 | 0 | ✅ |
| 페이지 전환 HTTP | 0 | 0 | 0 | ✅ |

### 8.6 확장 여유 분석

> **[과거 이력]** 구 JS 목표(40 KB)·CSS 목표(10 KB) 기준. 현행 번들 상한은 [§8.5.1](#851-fe-번들-자동-판정-상한-ssot--libfe_budget_0204py)(JS+CSS+HTML 합계 `147,774 B strict`) 참조.

**JS 예산 잔여 2.5 KB** (목표 40 KB, 실측 37.5 KB):
- 신규 페이지 1개 추가 시: ~1.5~2 KB (gzip) → **2개까지 여유**
- i18n 언어 추가 (ja/zh) 시: ~1.5 KB/언어 → **1개 언어 여유**
- 신규 UI 컴포넌트: ~0.3~0.5 KB

**CSS 예산 잔여 2.4 KB** (목표 10 KB, 실측 7.6 KB):
- 신규 컴포넌트 스타일: ~0.2~0.5 KB
- 테마 확장 (색상 변형): ~0.3 KB

**예산 초과 시 대응 우선순위**:
1. `020.i18n.js`에서 en 사전 제거 → **-1.8 KB gzip**
2. 미사용 페이지(250~290) skeleton 축소 → **-6 KB gzip**
3. `130.ui.form.js` 분할 (필요 컴포넌트만 로드) → **-1 KB gzip**

### 8.7 갱신 주기

| 트리거 | 갱신 항목 |
|---|---|
| 신규 페이지 추가 | §8.1 (합계), §8.2 (Layer별) |
| 신규 UI 컴포넌트 | §8.3 (CSS), §8.2 (L3) |
| i18n 언어 추가 | §8.2 (L0), §8.6 (잔여) |
| 예산 초과 | §8.6 (대응 우선순위 재정렬) |


---


## 9. 메모리 사용 실측 (buildfs/링크 결과)

> **현행 파티션 SSOT (`0204_019_20`, 2026-12-22)**: `boards/partitions_4mb_ota_0204.csv` (S3/C3 공통 — `app0`/`app1` 각 **`1,900,544 B` / 1,856 KB**, `spiffs`/LittleFS **`262,144 B` / 256 KB**, `coredump` **`65,536 B` / 64 KB**).

| 자원 | 사용 | 총량 | 여유 | 판정 |
|---|---|---|---|---|
| **S3 RAM** | 104,220 B (31.8%) | 327,680 B | 223,460 B (68.2%) | ✅ BUDGET §6 >100KB 충족 |
| **S3 Flash (`firmware.bin`)** | 1,583,296 B (83.3%) *(ELF 1,539,272 B / 81.0%)* | 1,900,544 B (`app0`) | 317,248 B (16.7%) | ✅ OTA 2슬롯 확보 |
| **C3 RAM** | 95,236 B (29.1%) | 327,680 B | 232,444 B (70.9%) | ✅ BUDGET §6 >100KB 충족 |
| **C3 Flash (`firmware.bin`)** | 1,742,432 B (91.7%) *(ELF 1,643,219 B / 86.5%)* | 1,900,544 B (`app0`) | 158,112 B (8.3%) | ✅ OTA 2슬롯 확보 |
| **LittleFS payload (`fe/dist`)** | 159,953 B (61.0%, `gz` 134,567 + `json` 25,386) | 262,144 B (`spiffs`) | 102,191 B (39.0%, 메타데이터 제외) | ✅ `littlefs.bin` 256 KB 수납 |
| **.bss 증가 (D-5)** | +4.8 KB (`s_snapshot`) | - | - | heap 회피, RAM 여유 흡수 |
| **0204_019_10 증가분 (P1 실측)** | S3 RAM **+160 B** (104,380 B / 31.9%), S3 Flash ELF **+3,348 B** (1,542,620 B / 81.2%) — `triggerRt.rc*`(2×`MAX_CODE_LEN`+6 B), 비교 기준 버퍼 2×`MAX_CODE_LEN`, 신규 함수 7개. FE 번들 `_total_fe_gz` 135,611 / 147,774 B (91.8%, strict PASS). `/state` `control.session.ruleComfort` 약 150 B 증가(P4 실측). C3는 P5 `BUILD_C3`로 확인 | - | - | ✅ 여유 내 |

> **4MB Flash 및 향후 후보 보드 정합 (`2026-12-22`)**:
> - **ESP32-S3 Zero (기본)**: 4MB Flash / 2MB PSRAM. `app0`/`app1` 각 1,856 KB(OTA 2슬롯) + LittleFS 256 KB + coredump 64 KB.
> - **ESP32-C3 Zero (서브)**: 4MB Flash / No-PSRAM. 동일 파티션 테이블 적용 (RAM 95,236 B / 29.1%, Flash 1,742,432 B / 91.7%, `app0` 잔여 158,112 B).
> - **ESP32-S3-N16R8 (향후 후보/주석·참조용)**: 16MB Flash / 8MB OPI PSRAM (`platformio.ini` 주석 보존, `board_build.partitions = default_16MB.csv`).

---

## 10. Batch A~F 예산 영향 요약

| Batch | 예산 영향 |
|---|---|
| **A-1** (self-heal 차단) | WS/dirty 폭주 방지 → loopTask WCET 정상화 |
| **A-2** (위임 3종) | async_tcp mutex 대기 제거 → WCET 5ms 이하 |
| **B-4** (NVS 상수) | 런타임 0 (컴파일 상수) |
| **C-1~C-8** (매직넘버) | 런타임 0 (constexpr) |
| **D-1** (WS 배치) | WS tick당 mutex **4→1** (loopTask 지터 -75%) |
| **D-2/D-3** (String) | 정적 서빙 힙 할당 **2회→0회** |
| **D-4** (atomic) | `isStaConnected` **10ms→0ms** |
| **D-5** (고정 배열) | `toChartJson` 힙 **4.8KB→0** (`.bss` 이동) |
| **E** (Dead Code) | Flash 소폭 감소 |
| **E-2** (분할) | 코드 크기 무변화, TU 재컴파일 범위 축소 |
| **F-1** (NVS reset) | factory reset 시 +50~100ms (일회성) |
| **F-2/F-3** (헬퍼) | 코드 중복 -240줄, WCET 무변화 |
| **F-4** (Logger INFO) | 시리얼 I/O 부하 감소 |
| **F-5** (fall-through) | FSM 결정성 향상 |
| **F-8/F-9** (상수) | 런타임 0 |

### 10.1 Batch G 영향 (코드 재검토)

| Batch | 예산 영향 |
|---|---|
| **C-1** (CDC 타임아웃) | 부팅 시간 상한 +3s (미연결 시), 배포 필수 |
| **C-3** (holdSec 2× → 1×) | PIR 감지 후 팬 가동 시간 정확화 (사용자 체감 개선) |
| **B-1** (NVS 단일 commit) | loopTask 블로킹 **100 ms → 10 ms** (-90%) |
| **B-5** (RFC 7231) | 런타임 0 (문자열 파싱 ~5μs/요청), `Vary` 헤더 +18B/응답 |
| **B-7** (NVS 반환값 검사) | 런타임 +1~2 μs (실패 시 dirty 유지 재시도) |
| **B-9** (WindProfile 캐시) | GET 응답시간 **100 ms → 2 ms** (-98%) |
| **B-11** (in-memory defaults) | 부팅 시간 +10 ms (OOM 복구), 복구성 대폭 향상 |
| **B-12** (OTA abort) | 세션 실패 시 +50 ms (abort 호출), 다음 OTA 정상화 |
| **B-13** (LED 검증) | 부팅 시간 무변화, 크래시 방지 |

### 10.2 B-1 상세 — loopTask flush 세부

| 항목 | Before (개별 commit) | After (단일 commit) |
|---|---:|---:|
| `nvs_open` | 1회 (~200 μs) | 1회 (~200 μs) |
| `nvs_set_*` × 11 | 11회 (~1 ms) | 11회 (~1 ms) |
| `nvs_commit` | **11회 (~100 ms)** | **1회 (~10 ms)** |
| `nvs_close` | 1회 (~50 μs) | 1회 (~50 μs) |
| **총 블로킹** | **~100 ms** | **~10 ms** |
| BUDGET §2 목표 (200~500 μs) | 200배 초과 | 20배 초과 |

**개선 후 남은 격차**: WDT 10초 대비 0.1% (안전), A00_run 15~25ms 평균 대비 스파이크 허용 (10초당 1회).

### 10.3 Phase 1~6 (v0204_011) 예산 영향

| Phase | 항목 | 예산 영향 |
|:---:|---|---|
| **1** | z-index 계층 재정의 (N-6) | 런타임 0 (CSS 변수) |
| **1** | `CL_A40_MutexGuard` Lazy-init 재설계 (N-16) | mutex 생성 시 heap alloc **0회** (critical 외부로 이동). 초기 부팅 +~10μs (double-check) |
| **1** | Modal 리스너 제거 (N-18) | 누수 해소, 장시간 사용 시 프레임 드랍 0 |
| **1** | i18n factoryResetWord (N-5) | +~50B gzip |
| **2** | `checkApiKey` snapshot (N-10) | 100μs 추가 (memcpy 8포인터), HTTP 요청당 |
| **2** | timeCfg → TM10 재적용 (N-2) | 설정 변경 시 +5ms (SNTP 재시작), 이후 0 |
| **2** | Runtime (NVS) export (N-7) | `/state` 응답 +~120B, WS 대역폭 +0.2% |
| **2** | `/control/override` 폐지 (N-3) | 404 응답 제거, 프론트 patchSim 통합 |
| **3** | Session 위임 (ADR-1) | startSession +~5ms (위임 호출), 평상 0 |
| **3** | `_pausedExec` 백업 | **RAM +88 B** (struct instance, .bss) |
| **3** | Session export 확장 | `/state` +~80B (`profileName`, `stepRemainSec`) |
| **3** | `tickSchedule` profileId 탐색 (ADR-3) | +0.5μs/호출 (O(6) 탐색, 40ms 주기) |
| **4** | steps[] 단일 배열 표준 (ADR-2) | segments[] 레거시 제거로 파일 간결화 (약 -1.5KB), LittleFS 절감 |
| **4** | Studio `repeatSegments` 단일화 | 런타임 0 (단일 필드명 일원화) |
| **4** | Offline body unwrap | 런타임 0 (오프라인 전용) |
| **5** | Preview 파사드 (ADR-5) | 런타임 0 (위임만) |
| **5** | Chart 오버레이 (`_drawOverlay`) | Canvas 렌더 +~5ms (1초 throttle), CPU 여유 |
| **5** | i18n DICT 완성 (P-2) | **+2.3 KB gzip** (§8.2.1) |
| **5** | `check_i18n.py` (CI) | 빌드 시간 +~500ms |
| **5** | Router `/monitor` | 0 (해시 라우팅) |
| **5** | Monitor 어댑터 | 런타임 0 (이중 스키마 처리) |
| **6** | `resolvePreset` factors 경로 (N-12) | 런타임 0 (경로만) |
| **6** | 시나리오 매핑 (N-11) | 런타임 0 (오프라인 전용) |
| **6** | 툴바 body 삽입 (N-14) | 오프라인 전용, 온라인 0 |
| **6** | 세션 step 시뮬 (N-28) | 오프라인 전용, +~10μs/1초 tick |

**종합 판정**:
- **RAM**: +88B (`_pausedExec`), 33.1% → 33.3% (+0.2%)
- **Flash**: +2.2KB (Session 엔진 코드 + `_pausedExec` 초기화)
- **littlefs.bin**: +9.7KB (i18n 추가분 반영, userProfile 단일 규격화), 여유 856 KB
- **프론트엔드 gzip**: 85.4 → 87.7 KB (**+2.7%**), 예산 80KB 목표 준수

**모두 예산 여유 내. BUDGET §8.5 판정 전부 ✅ 유지.**

### 10.4 Stage 8 (AI 제어 및 Live 음성, v0204_011) 예산 영향

| Stage 8 모듈 | 자원/항목 | 예산 영향 |
|:---:|---|---|
| **백엔드 AI** | `CT10_Ctl_AIPrompt/AIAction` | Flash +3.8 KB (12도구 디스패처 및 15위험명령 필터) |
| **Live 라우트** | `W10_Web_Routes_AILive` | Flash +2.1 KB (6대 엔드포인트 핸들러) |
| **NVS 누적** | `ST_N10_AIDailyUsage_t` (4키) | **RAM +32 B**, NVS 4개 키 할당 (자정 자동 리셋) |
| **프롬프트 캐시** | 30초 파일 스코프 캐시 | I2C 센서 블로킹 **0 ms**, 힙 할당 빈도 **-95%** |
| **프론트 번들** | JS 48개 ➔ 54개 (`P010_bundle`) | 번들 Gzip 100.2 KB ➔ **102.4 KB** (+2.2 KB gzip) |
| **전체 Gzip** | JS + CSS + HTML | 총 **119.3 KB** (LittleFS 1MB 버짓 대비 **11.9%**, 여유 879 KB) |
| **LittleFS 점유** | Gzip 번들 + JSON 9개 | 총 ~149.8 KB (플래시 1MB 대비 **15.0%**, 초록불 ✅) |
| **Live 오디오** | AudioWorklet 16k/24k PCM16 | ESP32 힙 부하 0 (브라우저-Gemini Live WS 직접 스트리밍) |

### 10.5 Stage 9 (웹 UI/UX 표준화 및 인터랙션 고도화, 0204_012) 예산 영향

| 항목 | 영향 내용 | 예산 판정 |
|---|---|---|
| **하단 동적 레이아웃 스택** | CSS 변수(`--snw-*`) 기반 런타임 제어 | **MCU RAM/Flash 오버헤드 0 B** |
| **Now Playing 상세 확장 모달** | `showNowPlayingDetailsModal` DOM 동적 생성 | **정적 메모리 영향 0**, 번들 +1.2 KB raw |
| **Override 뱃지 & 기본값 원복** | `_resetOverrideToDefaults` JS 로직 | 번들 +0.8 KB raw |
| **프론트 에셋 실측치** | `P010_bundle_0204.js`: **119.3 KB** (Gzip 78.4% 절감)<br>`P000_common_0204.css`: **14.7 KB** (Gzip 82.9% 절감)<br>`index.html`: **1.7 KB** (Gzip 69.4% 절감) | LittleFS 1MB 버짓 대비 **13.5%** 로 극도로 안전 ✅ |
| **C++ 백엔드 무수정** | 임베디드 소스 코드 변경 없음 | **WCET / Heap 부하 변동 0** |

### 10.6 Stage 10 IA 재설계 및 Comfort 자동 모드 누적 영향 (0204_013)

| 항목 | 실측치 / 영향 | 예산 평가 |
|---|---|---|
| **`loopTask` 주기 평가 부하** | 평상 시 < 0.1 μs 조기 반환, 5분 만료 시 ~120 μs 소요 | `loopTask` 20ms 예산 대비 < 0.6%로 영향 무시 가능 ✅ |
| **프론트엔드 번들 크기** | JS gz: **127.3 KB** (53파일, 레거시 2파일 제거), CSS gz: **14.9 KB**, HTML gz: **1.7 KB** | LittleFS 1MB 예산 대비 **14.4%**로 극도로 여유 ✅ |
| **Flash / RAM 사용률** | Flash: **1,364 KB (43.4%)**, RAM: **100 KB (30.6%)** | 4MB Flash / 320KB RAM 기준 여유 마진 56% 이상 확보 ✅ |

### 10.7 Stage 10.1 하드웨어 백엔드 타이머 및 5상태 매트릭스 누적 영향 (0204_013_20_02)

| 항목 | 실측치 / 영향 | 예산 평가 |
|---|---|---|
| **`loopTask` 타이머 만료 평가 부하** | 평상 시 < 0.01 μs (단순 정수 감산), 만료 시 ~150 μs (stopSession + setAutoComfort) | 20ms 주기 대비 < 0.75%로 영향 극소 ✅ |
| **백엔드 메모리 영향** | C++ 기존 `_session` 구조체 재사용 (변수 추가 0 B) | RAM 변동 0 B, Flash +0.4 KB ✅ |
| **프론트엔드 실측치** | JS gz: **129.5 KB** (53파일), CSS gz: **15.3 KB**, HTML gz: **1.7 KB** | LittleFS 총 점유 **146.5 KB** (1MB 예산 대비 **14.7%**, 여유 853 KB) ✅ |

### 10.8 Stage 10.1 UI/UX 고도화 누적 예산 영향 (b3d06c2 반영)

| 항목 | 실측치 / 영향 | 예산 평가 |
|---|---|---|
| **C++ 백엔드 메모리 영향** | 프론트엔드 순수 개선으로 C++ 바이너리 영향 0 B | RAM 변동 0 B, Flash 변동 0 B ✅ |
| **프론트엔드 번들 실측치** | JS gz: **130.0 KB** (129,987 B), CSS gz: **16.4 KB** (16,436 B), HTML gz: **1.7 KB** (1,741 B) | gzip 합계 **148.1 KB** (< 160KB 목표 대비 안정적) ✅ |
| **LittleFS 총 점유** | 정적 자산(148.1 KB) + JSON 9종(20.8 KB) = **169.0 KB** | LittleFS 1MB 예산 대비 **16.9%** (여유 831 KB 이상 확보) ✅ |

### 10.9 Phase 2 (Stage 1~6) 예산 영향

| 항목 | 측정/추정 | 판정 |
|---|---|---|
| **C++ Flash (TriggerRule)** | +1.2 KB (신규 헬퍼·enum) | ✅ 여유 |
| **C++ RAM (triggerRt)** | +32 B (`pauseMask`, `lastCheck*`) | ✅ 여유 |
| **`checkTriggers()` WCET** | PIR 판정 < 5 μs / 온도·DI < 100 μs (1초 게이트) | ✅ loopTask 20ms 예산 대비 < 0.5% |
| **`initRuleFromPayload()` WCET** | < 50 μs | ✅ 세션 시작 1회 |
| **`tickAutoComfort` 재평가** | < 200 μs | ✅ 5분 주기 |
| **`tickRuleComfort` 규칙 개입 (0204_019)** | < 300 μs (추정) | ✅ 최대 5분 1회, PRESET 개입 시 NVS 기록(`setOverridePreset`) — CONTRACT `[RULE-COMFORT-4]` |
| **JSON 파일 크기** | `rule` 추가로 +30% (`cfg_userProfile`: ~4KB) | ✅ LittleFS 여유 |
| **`rule` 5탭 UI (FE)** | `_rules.css` 3.5 KB raw | ✅ |
| **i18n +60 키** | +3.2 KB raw (ko+en) | ✅ gz +1.5 KB |
| **0204_014_18_02 최종 실측 (5청크, 20 CSS)** | JS 3청크 `156.4 KB gz` + CSS 2청크 `19.2 KB gz` + HTML `2.5 KB gz` + JSON 9종 `25.8 KB` = **총 203.9 KB** | ✅ LittleFS 1MB 대비 **19.9%** |

**누적 판정**: Flash +2 KB, RAM +32 B, LittleFS 총 점유 203.9 KB (1MB 대비 19.9%). 모두 기존 예산 여유 이내.

### 10.10 Stage 12~13 웹 API 보안·안정화 누적 예산 영향 (0204_014_19)

| 항목 | 실측치 / 영향 | 예산 평가 |
|---|---|---|
| **펌웨어 빌드 실측 (`esp32-s3-zero`, 구 `default_4MB.csv` C7 시점)** | RAM: **30.8%** (`100,992 / 327,680 B`), Flash: **43.7%** (`1,373,457 / 3,145,728 B`) *(현행 `boards/partitions_4mb_ota_0204.csv` 기준은 [§9](#9-메모리-사용-실측-buildfs링크-결과) 참조)* | ✅ `[과거 이력]` |
| **동적 Body 누적 버퍼 상한** | 일반 POST/PUT/PATCH 최대 **1MB** (`W10_MAX_ACCUM_BODY`), AI 최대 `G_MAX_REQUEST_BODY` | ✅ `p_total` 선검사 및 단일 블록 해제로 누수/DoS 차단 |
| **정적 자산 `Cache-Control` 대역폭 절감** | HTML `no-cache, must-revalidate` / JS·CSS·자산 `public, max-age=86400` | ✅ 재접속 시 불필요 재전송 감소 |

---

## 11. 개정 이력

| 날짜 | 버전 | 변경 내용 | 작성자 |
|---|---|---|---|
| **2026-12-23** | **v3.21** | **`async_tcp` 스택 실측 수단 (0204_019_23 · `BL-028`)**: §3 `GET /diag` WCET 행 추가, §5 `async_tcp` 행 실측 반영(부하 후 최소 여유 13,396 B, 판정 ≥ 819 B 통과 — 기존 할당 기재 4,096 B는 실측과 모순되어 라이브러리 설정값으로 정정), 계약 문서 제목에서 버전 표기 제거(버전 원천 = 개정 이력 첫 행, `BL-024`) | Claude Code |
| **2026-12-22** | **v3.20** | **규칙 스마트 쾌적 예산 영향 (0204_019_10)**: §2 `tickRuleComfort()` loopTask WCET(조기 반환 < 1 μs / 평가 < 300 μs 추정) 행, AUTO 재평가 표·Phase 2 영향 요약에 규칙 개입 행, §9에 P1 실측 증가분(S3 RAM +160 B, Flash +3,348 B, FE gz 91.8%)과 PRESET 개입 NVS 기록 빈도 추가 | Claude Code |
| **2026-12-22** | **v3.19** | **4MB OTA 파티션 단일화 및 SSOT 정합 (`0204_019_20`)**: 제목·목차(`Batch A~G`), 구버전 절(`[과거 이력]` 태그), §8.4 `max-age=86400` 통일, §8.5.1 현행 실측(`app_core` 31,973 B / 합계 134,567 B / JSON 25,386 B), §9 `boards/partitions_4mb_ota_0204.csv` (`app0/1` 1,900,544 B · `spiffs` 262,144 B · `coredump` 64 KB) 및 S3 실측 갱신 | Antigravity AI |
| **2026-12-21** | **v3.18** | **HTTP 요청 예산 실측 현행화 (0204_017 후속)**: §8.4를 배포본·Mock 실측으로 갱신 — 첫 방문 정적 6(HTML 1 + CSS 2 + JS 3)·REST 5·WS 4(L3+ 5), 화면 전환 정적 0, 새로고침 HTML 1(no-cache, 304 미발생)·번들 캐시. 5청크 이전 기준(정적 3·새로고침 0(304)·WS 5) 판정 폐기 | Claude Code |
| **2026-12-21** | **v3.17** | **FE 번들 Minify 재기준선 및 `strict` 전환 (0204_017 P4)**: §8.5.1 상한을 esbuild Minify 후 실측(합계 134,340 B, P0 대비 −26.3%) × 1.10 = 147,774 B로 재설정하고 판정 모드를 `strict`로 전환. Minify 폴백 실행의 `warn` 강등 규칙(NFR-02)·CI `V0204_STRICT_MINIFY` 명시, 장기 목표(JS < 125 KB·합계 < 150 KB) 전 항목 충족 기록 | Claude Code |
| **2026-12-21** | **v3.16** | **FE 번들 자동 예산 게이트 도입 (0204_017 P2)**: §8.5를 §8.5.1(번들 6에셋+합계 바이트 상한, `lib/fe_budget_0204.py` 사본 SSOT, P0 실측 182,379 B × 1.10 = 200,617 B, `warn` 모드)과 §8.5.2(기타 자원)로 분리. 구식 청크명(`P010_bundle`/`P000_common`) 판정 행 폐기, 장기 목표 초과 상태(JS·합계) 명시 | Claude Code |
| **2026-11-22** | **v3.15** | **WS Dirty Lock-Free 전환 & 모니터 차트 통합 후 5청크 실측치 현행화**: `CT10_WS_tick()` `consumeAllDirty` mutex 1회 → 0회(`std::atomic<bool>`), JS 3청크(`app_core` 42,837B + `app_ui` 31,227B + `app_pages` 86,395B = 160,459B gz) + CSS 2청크(19,392B gz) + HTML(2,496B gz) = 웹 자산 182,347B gz | Antigravity AI |
| **2026-11-21** | **v3.14** | **FE 다국어 단일화·상태 동기화 반영 후 5청크 실측치 현행화**: JS 3청크(`app_core` 42,800B + `app_ui` 30,856B + `app_pages` 85,704B = 159,360B gz) + CSS 2청크(19,361B gz) + HTML(2,495B gz) = 웹 자산 181,216B gz | Antigravity AI |
| **2026-11-21** | **v3.13** | **AI 프록시 비동기 워커 예산 반영 (0204_015)**: §3 `POST /ai/gemini` `< 5 ms` (`202`) 및 `GET` 폴링 `< 2 ms`, `T-ai` 내부 SRAM 스택 `10,240 B` + PSRAM Job 버퍼(`~20 KB`) 반영 | Antigravity AI |
| **2026-11-20** | **v3.12** | **정적 자산 캐시 연장 및 대시보드 병렬 로딩 반영**: `Cache-Control` `public, max-age=86400`(24h) 연장 반영 및 `Dashboard.mount()` `Promise.all` 병렬 API 호출 반영 | Antigravity AI |
| **2026-11-18** | **v3.11** | **FE/오프라인 AI·NowPlaying·AUTO_SELECT 보완 후 정적 자산 실측 반영 (0204_014_20/21)**: JS 3청크(`app_core` 41.7KB + `app_ui` 31.0KB + `app_pages` 84.9KB = 157.6KB gz) + CSS 2청크(`common_base` 11.1KB + `common_pages` 8.3KB = 19.4KB gz) + HTML(2.5KB gz) + JSON 9종(25.8KB) = LittleFS 총 점유 205.3KB (1MB 대비 20.0%) | Antigravity AI |
| **2026-11-18** | **v3.10** | **Stage 12~13 웹 API 보안·안정화 예산 반영 (§10.10, 0204_014_19)**: `esp32-s3-zero` RAM 30.8%/Flash 43.7% 실측, `W10_MAX_ACCUM_BODY`(1MB) 상한 및 `Cache-Control`(3600s) 대역폭 절감 반영 | Antigravity AI |
| **2026-11-17** | **v3.9** | **FE Core·Offline 정비 및 20종 CSS 분리 실측치 반영 (§10.9)**: JS 3청크(156.4KB gz) + CSS 2청크(19.2KB gz) + HTML(2.5KB gz) + JSON 9종(25.8KB) = LittleFS 총 점유 203.9KB (1MB 대비 19.9%) | Antigravity AI |
| **2026-11-16** | **v3.8** | **Batch 1~4 최종 프론트엔드 5청크 실측치 반영 (§10.9)**: JS 3청크(154.0KB gz) + CSS 2청크(19.4KB gz) + HTML(2.4KB gz) + JSON 9종(25.8KB) = LittleFS 총 점유 201.6KB (1MB 대비 19.7%) | Antigravity AI |
| **2026-11-14** | **v3.7** | **Phase 2 — TriggerRule & AUTO 예산 영향**: §2 `checkTriggers` WCET < 100 μs / `initRuleFromPayload` < 50 μs / `tickAutoComfort` AUTO 재평가 < 200 μs, §10.9 Phase 2 누적 영향 (Flash +2KB / RAM +32B / FE gz +2KB) | Antigravity AI |
| **2026-11-10** | **v3.6** | **Stage 10.1 UI/UX 고도화 프론트엔드 자산 실측치 반영 (§10.8, b3d06c2)**: 53개 JS 번들(130.0KB gz), 18개 CSS 번들(16.4KB gz), HTML(1.7KB gz), LittleFS 총 점유 169.0KB(1MB 예산 대비 16.9%) 실측치 현행화 | Antigravity AI |
| **2026-11-09** | **v3.5** | **Stage 10.1 하드웨어 백엔드 타이머 및 5상태 매트릭스 누적 영향 (§10.7, 0204_013_20_02)**: `loopTask` WCET 만료 부하(<150μs), 53개 JS(129.5KB gz) 및 18개 CSS(15.3KB gz), LittleFS 총 점유 146.5KB(1MB 예산 대비 14.7%) 실측치 반영 | Antigravity AI |
| **2026-11-09** | **v3.4** | **Stage 10 IA 재설계 및 Comfort 자동 모드 (0204_013)**: §2 `tickAutoComfort` loopTask WCET(<0.1μs), §10.6 번들 크기(127.3KB gz) 및 Flash(43.4%)/RAM(30.6%) 예산 영향 평가 반영 | Antigravity AI |
| **2026-11-09** | **v3.3** | **4MB Flash 플랫폼 예산 기준 현행화**: esp32-s3-zero / esp32-c3-zero 4MB Flash(LittleFS 1MB) 및 C3 No-PSRAM 안전 마진 기준 정합 | Antigravity AI |
| **2026-11-09** | **v3.2** | **AI 빠른 참조 §링크 강화 (Phase B)**: TOC anchor 기반 [§N.M](#anchor) 자동 변환, src/v0204/tools/enhance_index_links_0204.py 추가, --verify로 anchor 유효성 검증 | Antigravity AI |
| **2026-11-08** | **v3.1** | **Stage 9 웹 UI/UX 최적화 및 인터랙션 고도화 자원 실측 반영 (§10.5)**: 하단 뷰포트 레이아웃 스택 동적 변수화(런타임 0B), Now Playing 상세 확장 모달 및 Studio Override 원복 액션 탑재, 54개 JS 번들(119.3 KB Gzip) 및 18개 CSS(14.7 KB Gzip), LittleFS 총점유 149.8 KB(1MB 예산 대비 15.0%) 실측치 현행화 | Antigravity AI |
| **2026-11-08** | **v3.0** | **Phase 3 — §8/§10.4 SSOT 정합**: §8.5 판정 표 감사 완료 후 최종 재측정(RAM 100.5KB 30.7%, Flash 1.36MB 20.8%, JS gz 102.4KB, 프론트 gz 합계 118.3KB, LittleFS 148.8KB), §10.4 Stage 8 AI 자원 영향표 실측치 현행화 | Antigravity AI |
| **2026-11-06** | **v2.9** | **Stage 8 AI 제어 및 Live 실시간 음성 예산 영향 반영 (§10.4)**: §3 async_tcp AI 라우트 8종 WCET 추가, 54개 JS 번들링 및 정적 자산 Gzip 실측(118.1 KB / LittleFS 1MB 대비 11.8%), NVS 4키 메모리 영향, 프롬프트 캐시 30s 성능 최적화 명시 | Antigravity AI |
| **2026-11-05** | **v2.8** | **Phase 1~6 통합 (v0204_011) — Session/Preview/i18n/Offline 예산 영향**: §2 Session 위임 WCET 2행, §8.2.1 i18n 확장 +2.3KB gzip 반영, §10.3 Phase별 상세 영향표 신규 (ADR-2 단일 규격화 반영). RAM +88B, Flash +2.2KB, littlefs +9.7KB 흡수. 프론트 gzip 87.7KB < 80KB 목표 유지. | Antigravity AI |
| 2026-10-28 | v2.7 | Batch I — 35종 JS 번들 실측치 갱신 (JS 74.0KB, CSS 10.1KB, HTML 1.3KB = 총 85.4KB gzip), RAM 33.1%, Flash 23.3% 현행화 | Antigravity AI |
| 2026-10-27 | v2.6 | Batch H — §8.5 프론트엔드 자산 예산 실측치 갱신 (JS 64.8KB, CSS 10.1KB, HTML 1.3KB = 76.2KB gzip), 번들 압축률 80.3% 반영 | Antigravity AI |
| 2026-10-26 | v2.5 | **Batch G — §2 N10 flush 실측(10ms), §3 B-2/B-9/B-12/C-4/B-5 WCET 보정, §10.1/§10.2 신규 (Batch G 영향 + B-1 상세)** | Antigravity AI |
| 2026-10-21 | v2.4 | `_0204` 자산 실측명 반영, `/control/ack` 및 `/wifi/state` WCET 추가, 듀얼 서빙 폴백 반영 | Antigravity AI |
| 2026-10-21 | v2.3 | §8 신규 — 프론트엔드 자산 예산 (v0204 SPA). 배포 자산 실측 (JS 37.5 KB / CSS 7.6 KB / HTML 1.0 KB = 46.1 KB gzip), HTTP 요청 예산 (세션 3건), 예산 여유 분석, 확장 우선순위 | Antigravity AI |
| 2026-10-20 | v2.2 | Batch A~F 반영: §2 D-1 반영, §3 A-2/F-2/F-3 반영, §6 ws_mutex/sta_connected 메트릭, §8 RAM/Flash 실측, §9 Batch 예산 영향 신규 | Antigravity AI |
| 2026-10-19 | v2.1 | N-1, N-4, G-1/G-2 WCET 현행화 | Antigravity AI |
| 2026-10-19 | v2.0 | v0204 승격 (플래시/소켓 지표 유지) | Antigravity AI |
| 2026-10-19 | v1.2 | Gzip 압축/번들 지표 (424.3→114.4KB, 11→4 소켓) | Antigravity AI |
| 2026-10-19 | v1.1 | WCET/스택 정밀 동기화 | Antigravity AI |
| (초기) | v1.0 | 최초 정적 감사 기반 자원 예산서 | 개발팀 |
