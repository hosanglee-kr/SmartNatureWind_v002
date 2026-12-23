# 마일스톤 (MILESTONES_0204)

| 항목 | 값 |
|---|---|
| 성격 | 보관 — 문서 재정비(`0204_019_30`) 때 현행 문서에서 옮긴 이력성 절. 현행 사양이 아님 |
| 경로 기준 | `src/v0204/docs/` |

## SPEC §1.1 리팩토링 이력

### 1.1 리팩토링 이력 (Batch A~G & Stage 1~7)

- **A** (P0): FIXED self-heal 무한 재호출 차단, CT10 캡슐화 위임, checkApiKey null 방어
- **B** (SSOT): 버전 상수, 화이트리스트, SemVer, NVS 키 상수화, preset 기본값
- **C** (매직넘버): S10 물리 상수, A00 WDT/loop, WF10 백오프, 시간 sanity
- **D** (성능): WS mutex 배치, String 할당 최소화, atomic 전환, 고정 배열
- **E** (Dead Code): 미사용 include, 주석 레거시, saveToFile 제거
- **E-2** (분할): 29파일 (W10 Routes 6분할, TM10 .cpp, Sch/UzProf/WindDc 5분할, CT10_Ctl 4분할, A40 IO)
- **F** (로직): Factory reset NVS 초기화, POST/PATCH 헬퍼, Logger INFO, profile fall-through 차단
- **G** (P0/P1): USB CDC 타임아웃(C-1), 프리셋 마운트 순서(C-2), PIR holdSec 단일 판정(C-3), 업로드 stale 핸들(C-4), 라우터 재진입 가드(C-5), NVS 단일 커밋(B-1/B-7), async_tcp getRootSnapshot(B-2/B-9), RFC 7231 q-value(B-5), in-memory 복구(B-11), OTA abort(B-12), LED 범위 검증(B-13), 프론트 0값 보존/XSS/API Key 보안(NEW-C1~U4)
- **H** (Stage 1~7 / 0204_010): Step 작곡 데이터 모델(`ST_A20_Step_t`), Session FSM 엔진(`IDLE`/`PLAYING`/`PAUSED`) 및 5분/30분 스마트 Resume, Now Playing Bar, Wind Studio 8스텝 작곡기, Profile 스케줄러 & 충돌 감지, 일본 기상청 표준 DI Comfort 기상 추천, 20바 Canvas EQ & Haptic 피드백, 5축 감성 레이더 & A/B 시뮬레이션 모달, 64-링버퍼 세션 회고 타임라인, 첫 방문 4단계 온보딩, ko/en 완전 다국어화, 48 JS + 18 CSS 번들링 및 세션 자동종료 TimerPanel 구현
- **I** (Stage 8 / 0204_011): AI 제어 체계 확립 (REST 2-turn 프록시 `/api/v001/ai/gemini`, Gemini Live 실시간 양방향 음성 웹소켓 프록시 및 도구 위임 브리지 `/api/v001/ai/live-*`, 12대 안전 Tool Calling 디스패처, 15종 위험 시스템 명령 원천 차단, 세션당 30분 상한(403) 및 일일 비용($0.50) 가드레일 NVS 4키 누적, AudioWorklet 16kHz PCM16 송신 & 24kHz 저지연 재생 Barge-in 큐, Web Speech STT/TTS 및 웨이크워드 감지, 전역 플로팅 AI 바텀시트 `999b.ai-sheet.js`, AI Studio `290.page.ai.js`, 54 JS 번들링)
- **J** (Stage 9 / 0204_012): 웹 UI/UX 전면 레이아웃 표준화 및 인터랙션 고도화 (하단 뷰포트 레이아웃 스택 CSS 변수화, Now Playing 연동 AI FAB/Toast 동적 부상 76px➔124px 및 본문 하단 스크롤 가림 해소 80px➔128px, Z-index 계층 재정립, 바람 스타일 5종 탭 44px 모바일 터치 접근성 규격화, Now Playing Bar 상세 확장 모달 `showNowPlayingDetailsModal` 구현, Studio 3대 물리 슬라이더 Override `[수동 튜닝됨]` 뱃지 및 `[기본값 원복]` 리셋 액션 탑재, AI 페이지 인라인 스타일 제거 및 정규 CSS 클래스화, 54 JS 번들 119.3 KB / 18 CSS 번들 14.7 KB 실측 유지)
- **K** (Stage 9.1 / 0204_012 2차 감사 19대 이슈 해결 및 데스크톱 내비게이션 ADR-10 확립): P0 6건, P1 8건, P2 5건 결함 패치 (Live 도구 선언 CT10_AI SSOT 위임, 6대 AI 라우트 checkApiKey 보안 인가 가드, 단편화/빈본문 가드, Gemini REST parts object 스키마 준수, Session Snapshot Lock 순서 정합, TimerPanel stopSession 위임 및 set_timer 백엔드 동기화, Store 세션 정규화 `normalizeSession`, 모니터/나우플레잉/차트/스튜디오/스케줄러 결함 해소, 데스크톱 1024px 영구 사이드바 2열 그리드 레이아웃 `ADR-10` 탑재)

## BUDGET 이력성 절 (§7.1·§7.2·§8.1~§8.3·§8.5.2·§8.6·§10)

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

## STATE 이력성 내용 (§3.1 옛 버그 타임라인·§7.4.3 autoOffRt → triggerRt 이관)

**타임라인 (이전 버그)**:
```
t=120s  : pirActive=false, lastChange=120s
t=120s+ : isActive()==true (lastChange 기준 120s 미경과) ← 2×버그
t=240s  : isActive()==false
```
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

## README 재편 전 §3~§7 (마일스톤·옛 CBD 워크플로·커밋 도구 설명·Batch G 커밋 전략·실측 자원 — 워크플로·도구 설명은 P6에서 규칙·스킬로 재작성)

## 3. 감사 및 계약 마일스톤 요약 (Audit & Contract Milestones)

> 💡 **감사 이력 및 해결 규약 SSOT**: 각 배치별 상세 감사 이슈(F-01~I-6, B-1~B-13, C-1~C-5, NEW-C1~U4, OVR-1~4, SYNC-1~3) 및 동시성 해결 코드는 **[CONTRACT_0204.md §7 (감사 이력 및 계약 해결 내역)](contracts/CONTRACT_0204.md#7-감사-이력-및-계약-해결-내역)**에 전량 단일 보관(SSOT)되어 있습니다.

| 배치 (Batch) | 식별 코드 | 핵심 해결 내용 및 계약 규약 | 상세 참조 |
|---|---|---|:---:|
| **초기 감사** | F-01 ~ I-6 | WF10 IP 누락, N10 flush 누락, async_tcp reload CAS 위임(F-05), JS 번들링/Gzip(I-6) | [CONTRACT §7.1](contracts/CONTRACT_0204.md#71-기존-10대-이슈-해결-내역-f-01--f-10) |
| **N/G 시리즈** | N-1~N-4, G-1~G-3 | reload 상태 노출, 404 차단, Gzip 라우트 regex 파서, 번들 누락 fail-fast | [CONTRACT §7.2](contracts/CONTRACT_0204.md#72-ng-시리즈) |
| **Batch A~F** | A-1~F-10 | FIXED self-heal 무한루프 차단, WS mutex 배치(4→1), 29개 소스 모듈 단일책임 분할(E-2) | [CONTRACT §7.3](contracts/CONTRACT_0204.md#73-batch-af-통합-신규-항목-a-1--f-10) |
| **Batch G** | C-1~C-5, B-1~B-13, NEW | USB CDC 타임아웃, PIR holdSec 단일판정, NVS 단일 commit, async_tcp getRootSnapshot | [CONTRACT §7.4](contracts/CONTRACT_0204.md#74-batch-g-신규-감사-항목-27건) |
| **Batch H** | UI-1~4, LOAD-1~3 | 모달 Header/Footer 고정, 세그먼트 2열 그리드, Undo 복원, 오프라인 어댑터 선행 로드 | [CONTRACT §7.6](contracts/CONTRACT_0204.md#76-batch-h-프론트엔드-오프라인-로딩-계약-load-1load-2) |
| **Batch I** | OVR-1~4 | 바람 물리 0~100% 절대값 `override` 모델 도입, 3대 슬라이더 연동, 한/영 완전 다국어 | [CONTRACT §7.7](contracts/CONTRACT_0204.md#77-batch-i-바람-물리-파라미터-직접-지정-override-계약-ovr-1ovr-4) |
| **0204_008** | OFFLINE, SYNC-1~3 | C++ Enum ➔ `000.const.js` 동기화, 오프라인 모듈 2분할, 대시보드 슬라이더 연동 | [CONTRACT §7.8~7.9](contracts/CONTRACT_0204.md#79-프론트엔드-백엔드-데이터-동기화-및-오프라인-모듈-분리-계약-sync-1sync-3) |
| **0204_010** | STAGE-1~7 | 8스텝 작곡기, Session FSM(스마트 Resume), Wind Studio/Playlist, Comfort DI 추천, 20바 Canvas EQ, 64-event 타임라인 회고, 4단계 온보딩 | [SPEC §5.4](specification/SPEC_0204.md#54-프론트엔드-자산-규격-v24-신규) |
| **v0204_011** | **Phase 1~6** | **Session 위임 엔진 + Preview 파사드 + i18n 100% + 오프라인 정합**: ADR-1(위임 모델), ADR-2(steps[] 단일 규격), ADR-3(Schedule profileId 단일 참조), ADR-5(Preview 파사드), 46건 이슈 해결 | [CONTRACT §7.10](contracts/CONTRACT_0204.md#710-v0204_011--phase-16-감사-이력-46건) |
| **0204_012** | **v0204_AUDIT** | **통합 감사 28대 이슈 전 항목 해소 (P0 5건, P1 10건, P2 13건)**: SPA 리셋 스키마 복구, AI CRUD 위임, getRootSnapshot 원자 캡처, TTS 한글 매핑, B-11 AP 폴백, 로그 런타임 적용, Strict aliasing 해소, T-loop WS 가드, profileId 검증, getLang() 통일, 오프라인 FSM 정합, EQ RAF 가드, 오프라인 브로드캐스트 방지, `validate_contracts.py` SSOT CI 신설 | [CONTRACT §7.11](contracts/CONTRACT_0204.md) |
| **0204_012** | **Stage 9 (UI/UX)** | **웹 UI/UX 전면 레이아웃 표준화 및 인터랙션 고도화 (Phase 1~4 완료)**: 하단 뷰포트 레이아웃 스택 표준화(`--snw-fab-bottom: 76px➔124px`, `--snw-content-pb: 80px➔128px`), Z-index 계층 재정립(fab: 990, modal: 1100), 바람 스타일 탭 44px 모바일 터치 접근성 규격화, Now Playing Bar 상세 확장 모달(`showNowPlayingDetailsModal`), Studio 3대 물리 슬라이더 Override `[수동 튜닝됨]` 뱃지 및 `[기본값 원복]` 리셋 액션, 54 JS 번들(119.3 KB Gzip) 실측 유지 | [SPEC §5.4.2.1](specification/SPEC_0204.md#5421-모바일-하단-뷰포트-레이아웃-스택-표준화-0204_012) |

---

## 4. CBD 워크플로

### 4.1 신규 기능 추가 / 사양 변경 순서

1. `SPEC_0204.md` — 기능 사양, 상수, JSON 스키마, 핀맵
2. `FLOW_0204.md` — 제어/부팅 파이프라인 배치
3. `CONTRACT_0204.md` — 태스크 컨텍스트, 뮤텍스, 공유 자원 규약
4. `STATE_0204.md` — 단일 Writer, FSM 천이, 위임 플래그
5. `BUDGET_0204.md` — WCET, 스택, 블로킹 예산
6. `TEST_PLAN_0204.md` — 회귀 시나리오 및 합격 기준
7. **커밋 스크립트 실행** — 문서+코드 원자적 커밋

### 4.2 코드 변경 필수 원칙

- 계약 내용(뮤텍스, 태스크 경계, 전역 포인터 접근 등) 변경 시 **반드시 계약 문서와 코드를 하나의 커밋으로 동시 반영**.
- 각 문서 §개정이력 테이블에 동일 날짜/버전으로 기록. 6문서 동시 개정 시 `commit_contracts_0204.py --add-revision`으로 일괄 추가할 수 있다([§5.1](#51-계약-문서-커밋-commit_contracts_0204py)).

### 4.3 E-2 파일 분할 원칙 (Batch E-2)

- **R-1**: 외부 `#include` 경로(`*_0204.h`) 100% 보존, public API 무변경
- **R-2**: 정적 멤버 정의는 원본 .cpp에 유일 유지
- **R-3**: 다중 .cpp 참조 helper/매크로는 `*_Internal_0204.h`로 승격
- **R-4**: `platformio.ini`의 `+<*>` 규칙으로 신규 파일 자동 포함
- **R-5**: 파일당 1커밋 (Batch G에서 통합 커밋)

---

## 5. 커밋 및 검증 스크립트

### 5.1 계약 문서 커밋 (`commit_contracts_0204.py`)

저장소 루트에서 실행 (Python 3.7+).

```bash
# 검증 모드 (커밋 없이)
python src/v0204/tools/commit_contracts_0204.py --dry-run

# 기본 메시지로 커밋
python src/v0204/tools/commit_contracts_0204.py

# 커스텀 메시지
python src/v0204/tools/commit_contracts_0204.py -m "docs(contracts): F-05 위임 동기화"

# [0204_017] CBD 6문서 개정 이력 행 일괄 추가
python src/v0204/tools/commit_contracts_0204.py --add-revision "**제목 (작업 ID)**: 변경 요지" --dry-run   # 미리보기
python src/v0204/tools/commit_contracts_0204.py --add-revision "..." --author "Claude Code" --revision-only # 기록만
python src/v0204/tools/commit_contracts_0204.py --add-revision "..." -m "docs(contracts): ..."            # 기록 + 커밋
```

**`--add-revision` 규칙**:
- 대상: `SPEC`·`FLOW`·`CONTRACT`·`STATE`·`BUDGET`·`TEST_PLAN` 6문서의 마지막 `개정 이력` 표 (분할 `TEST_PLAN_L*`·본 README는 대상 외 — 수동 기록)
- 위치: 표 구분선 바로 아래(최신 행이 위). 열 위치는 헤더 이름(`날짜`·`버전`·`변경 내용`/`내용`·`작성자`)으로 매핑
- 버전: `--rev-ver` 지정 시 6문서 동일 값, 미지정 시 문서별 최신 행 버전의 마지막 자리 +1 (예: `v3.17 → v3.18`)
- 기본값: `--date` 오늘, `--author` `git config user.name`. 내용의 `|`는 `\|`로 이스케이프
- 원자성: 6문서 모두 해석에 성공해야 기록하며, 하나라도 실패하면 전 문서 무수정 + exit 1

**동작**:
1. `git rev-parse --show-toplevel`로 저장소 루트 감지
2. `docs/contracts/` 필수 7문서 존재 검증
3. (`--add-revision` 지정 시) 6문서 개정 이력 행 추가 — `--dry-run`이면 미리보기만, `--revision-only`이면 여기서 종료
4. `git add src/v0204/docs/contracts/` 자동 스테이징
5. 변경 없으면 커밋 생략 (exit 0)
6. 커밋 후 요약 + push 안내

**종료 코드**: `0` 정상 / `1` 문서 누락·개정 이력 해석 실패 / `2` Git 오류 / `130` 사용자 중단

### 5.2 연계 검증 도구

```bash
# 계약 문서 무결성 사전 검증 (CI Gate)
python src/v0204/tools/commit_contracts_0204.py --dry-run --strict

# 웹 리소스 번들 빌드 (concat → esbuild Minify → 결정적 gzip → 예산 strict 판정)
python src/v0204/tools/pio_gzip_0204.py

# 통합 정적 게이트 (i18n·SSOT·JS 구문·민감 키·번들 예산) — 사전 준비: cd src/v0204/tools && npm ci
python src/v0204/tools/test_unit/run_unit_0204.py
```

### 5.3 웹 자산 변경 시 재빌드 필수

```bash
pio run --target uploadfs
```

**이유**:
- `pio_gzip_0204.py`가 `buildfs`/`uploadfs`에서 자동 실행됨
- `pio run --target upload` (펌웨어만) 실행 시 번들/Gzip 미재생성
- 웹 자산 소스(`fe/src/`) 변경이 `fe/dist/`에 반영 안 됨

**정상 동작 확인**:
```bash
curl -I -H "Accept-Encoding: gzip" http://<IP>/html_v0204/app_core_0204.js
# → Content-Encoding: gzip 헤더 포함
curl -I http://<IP>/index.html
# → raw 파일 (Accept-Encoding 미보유 시)
```

---

## 6. Batch G 커밋 전략 (v0204 릴리스)

### 6.1 배치별 원자 커밋 (권장)

```bash
# 1. 리네임만 (E-3)
git add -A && git commit -m "refactor(v0204): E-3 - 0200→0201 접미사 마이그레이션"

# 2. Batch별 커밋
git add -A && git commit -m "refactor(v0204): A - P0 이슈 3건 (self-heal, 캡슐화, null 방어)"
git add -A && git commit -m "refactor(v0204): B - SSOT 정규화 (버전/NVS 키/기본 preset)"
git add -A && git commit -m "refactor(v0204): C - 매직넘버 상수화 (S10/A00/WF10/TM10)"
git add -A && git commit -m "refactor(v0204): D - 성능 최적화 (WS mutex/atomic/고정배열)"
git add -A && git commit -m "refactor(v0204): E - Dead Code 정리"
git add -A && git commit -m "refactor(v0204): E-2 - 파일 분할 (29파일)"
git add -A && git commit -m "refactor(v0204): F - 로직 정합성 (NVS reset, PATCH 헬퍼)"

# 3. 문서 최종 커밋
python src/v0204/tools/commit_contracts_0204.py -m "docs(contracts): v0204 계약 문서 동기화 (Batch G 반영)"
# (또는 v0204 스크립트: python src/v0204/tools/commit_contracts_0204.py)
```

### 6.2 최종 검증 게이트

```bash
# 1. 전체 빌드
pio run --environment esp32-s3-zero    # 기본 타깃 (SUCCESS 필수)
pio run --environment esp32-c3-zero    # 서브 타깃 (SUCCESS 필수)
# pio run --environment esp32-s3-n16r8 # 참조 타깃 (필요 시 주석 해제)
pio run --target buildfs               # Gzip 재빌드 필수

# 2. 링크 무결성
pio run --environment esp32-s3-zero 2>&1 | grep -iE "undefined|multiple"
# 기대: 0건

# 3. 잔존 참조
grep -rn "_0204\." src/v0204/*.h src/v0204/*.cpp | grep -v "\.md\|fe/dist\|data_src_v0204"
# 기대: 0건

# 4. root 직접 접근 화이트리스트 (B-2)
grep -rn "g_A20_config_root\." src/v0204/W10_Web_Routes_*_0204.cpp
# 위반 시 리뷰 반려

# 5. 회귀 (T-1~T-67)
# 릴리스 차단 필수 26건 (TEST_PLAN §7 참조)
```

### 6.3 릴리스 태그

```bash
git tag -a v0204-release-2026-10-26 -m "v0204 Release (Batch G 완료)"
git push origin v0204-release-2026-10-26
```

---

## 7. 실측 자원 사용량 (현행 `boards/partitions_4mb_ota_0204.csv` 기준 — 2026-12-22)

| 자원 | 사용 | 총량 | 여유 | 판정 |
|---|---|---|---|---|
| **S3 RAM** | 104,220 B (31.8%) | 327,680 B | 223,460 B (68.2%) | ✅ BUDGET §6 >100KB 통과 |
| **S3 Flash (`firmware.bin`)** | 1,583,296 B (83.3%) | 1,900,544 B (`app0`) | 317,248 B (16.7%) | ✅ OTA 2슬롯 확보 |
| **LittleFS payload (`fe/dist`)** | 159,953 B (61.0%, `gz` 134,567 + `json` 25,386) | 262,144 B (`spiffs`) | 102,191 B (39.0%, 메타데이터 제외) | ✅ `littlefs.bin` 256 KB 수납 |
