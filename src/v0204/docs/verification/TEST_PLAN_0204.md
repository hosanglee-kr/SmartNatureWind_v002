# 회귀 시험 색인·카탈로그 (TEST_PLAN_0204)

| 항목 | 값 |
|---|---|
| 계층 | L3 검증 |
| 목적 | 검증 계층·환경·릴리스 게이트·회귀 매트릭스와 T-항목 카탈로그(구분·실행 위치·대상 코드·절차 링크)의 색인 |
| 소유 대상 | T-ID 카탈로그·릴리스 게이트(`G-x.y`)·회귀 매트릭스·장애 진단표 ([README 정의 소유 표](../README_0204.md)) |
| 세트 버전 | [CHANGELOG](../CHANGELOG_0204.md) 첫 행 |

**펌웨어·화면**: Smart Nature Wind v0204 펌웨어와 SPA 프론트엔드. T-항목 절차는 [TEST_MANUAL 3종](#12-절차-문서)에, 자동 시험의 절차·판정은 시험 코드에 있다.

## AI 빠른 참조

| 알고 싶은 것 | 볼 곳 |
|---|---|
| T-항목이 자동인지, 어디서 실행하는지, 무엇을 검증하는지 | [§5 카탈로그](#5-t-항목-카탈로그) — 한 행 = 한 T-ID |
| 수동·미구현 항목의 절차 | 카탈로그 "절차" 링크 → [TEST_MANUAL 3종](#12-절차-문서) |
| 자동 시험 실행 명령 | [§1.3](#13-자동화-스크립트) |
| 릴리스 전 통과 조건 | [§3](#3-게이트릴리스-게이트) |
| 실패 증상별 원인 | [§6](#6-장애-진단) |
| 새 T-항목 추가 | 해당 계층의 TEST_MANUAL에 `### T-n 제목` 절(또는 시험 코드 docstring 첫 줄 `T-n: 제목`) → `python tools/test_catalog.py --write` |

## 목차

1. [검증 계층](#1-검증-계층)
2. [환경·사전 준비](#2-환경사전-준비)
3. [게이트·릴리스 게이트](#3-게이트릴리스-게이트)
4. [회귀 매트릭스](#4-회귀-매트릭스)
5. [T-항목 카탈로그](#5-t-항목-카탈로그)
6. [장애 진단](#6-장애-진단)

---

## 1. 검증 계층

### 1.1 계층 구조

```text
L1 필수 회귀 (8건)  ─── 릴리스 차단 조건
    T-1, T-3, T-5, T-14, T-16, T-27, [+T-46, T-48]

L2 필수 프론트엔드 (9건) ─── 릴리스 차단 조건
    T-29, T-30, T-31, T-32, T-33, T-34, T-35, [+T-47, T-51]

L3 정적 감사 (5건) ─── CI 자동 + 수동 grep
    T-36 ~ T-40

L4 확장 회귀 (22건) ─── 릴리스 후 병행 권장
    T-2, T-4, T-6~T-13, T-15, T-17~T-26, T-28

L5 부하/안정성 (5건) ─── 양산 승인 조건
    T-41 ~ T-45

L6 코드 재검토 (22건) ─── P0 필수 5건 / P1 필수 8건
    P0: T-46, T-47, T-48, T-49, T-50
    P1: T-51~T-56, T-57~T-67 (B-1~B-13)

L7 바람 물리 Override·UI (3건) ─── 릴리스 차단 조건
    T-70 (물리 Override 절대값 직접 지정), T-71 (대시보드 3슬라이더/SLEEP), T-72 (순서이동/다국어)

L8 통합 회귀 (24건) ─── 릴리스 차단 필수 10건 (T-90, T-91, T-94, T-97, T-98, T-99, T-101, T-103, T-105, T-106)
    T-90 ~ T-113

L9 AI 제어 및 Live 실시간 음성 (7건) ─── 릴리스 차단 필수 7건
    T-114 ~ T-120

L10 통합 감사 (28건) ─── 릴리스 차단 필수 15건
    T-121 ~ T-148 (P0: T-121~T-125 / P1: T-126~T-135 / P2: T-136~T-148)

L11 UI/UX 레이아웃 표준화·IA (8건) ─── 릴리스 차단 필수
    T-149 ~ T-152 (모바일 뷰포트 스택, 스크롤 하단 여백, 44px 터치, NowPlaying/Studio)
    T-153 ~ T-156, T-154-FE (Dashboard 3탭, Comfort 자동 모드, 백엔드 타이머, 인터랙션)

L12 Pause/Stop·AUTO (11건) + 규칙 스마트 쾌적·AUTO 수동 전환 (9건)
    T-158 ~ T-168, T-169 ~ T-177

L13 진단·자원 계측 (1건)
    T-178
```

### 1.2 절차 문서

수동·미구현 T-항목의 절차. 항목마다 `### T-n 제목` 절에 `**구분**`·`**대상 코드**` 줄이 있다. 자동 항목의 절차는 시험 코드에 있으므로 여기에 두지 않는다(자동 판정 밖의 보충 판정만 남김).

| 문서 | 범위 | 계층 |
|---|---|---|
| [TEST_MANUAL_L1_L5_0204.md](TEST_MANUAL_L1_L5_0204.md) | T-1 ~ T-45 | L1~L5 |
| [TEST_MANUAL_L6_L8_0204.md](TEST_MANUAL_L6_L8_0204.md) | T-46 ~ T-113 | L6~L8 |
| [TEST_MANUAL_L9_L11_0204.md](TEST_MANUAL_L9_L11_0204.md) | T-114 ~ T-178 | L9~L13 |

### 1.3 자동화 스크립트

| 스크립트 | 범위 | 명령 |
|---|---|---|
| `e2e_phase2.py` | T-158, T-163~T-177 (기기) | `python src/v0204/tools/test_device/e2e_phase2.py <IP> [--suite base\|019\|all]` — `019`는 5분 대기 4회(약 30분) |
| `e2e_stage8_4.py` | AI S1~S7·TC-05~07, T-178 (기기) | `python src/v0204/tools/test_device/e2e_stage8_4.py <IP> [--suite base\|015\|all\|stack]` |
| `e2e_ui_browser_check_0204.cjs` | UI E2E (로컬, 기기 불필요) | `node src/v0204/tools/test_e2e/e2e_ui_browser_check_0204.cjs [--dist\|--online]` |
| `run_unit_0204.py` | 정적 게이트 (로컬) | `python src/v0204/tools/test_unit/run_unit_0204.py` |

기기 API 키는 환경 변수 `SNW_API_KEY`로 넘기며 값은 출력하지 않는다.

---

## 2. 환경·사전 준비

### 2.1 검증 환경

| 항목 | 값 |
|---|---|
| MCU | ESP32-S3 Zero (기본, 4MB Flash / 2MB PSRAM) · ESP32-C3 Zero (서브, 4MB / No PSRAM) |
| 펌웨어 | `FW_VERSION` (`A20_Const_Const_0204.h`) |
| 프론트엔드 | SPA 번들 5청크(JS 3·CSS 2) + `index.html` — 크기는 [BUDGET §8.5.1](../contracts/BUDGET_0204.md#851-fe-번들-자동-판정-상한) |
| 계약 문서 | [CHANGELOG](../CHANGELOG_0204.md) 첫 행의 세트 버전 |
| CI 환경 | GitHub Actions (ubuntu-latest) |
| 브라우저 | Chrome/Edge/Safari/Firefox 최신 |
| 로그 레벨 | `EN_L10_LOG_DEBUG` (검증 기간 한정) |

### 2.2 사전 준비

```bash
# 1. 저장소 클론 (최신 커밋)
git clone https://github.com/hosanglee-kr/SmartNatureWind_v002.git
cd SmartNatureWind_v002

# 2. 환경 확인
pio --version              # PlatformIO 6.x+
python3 --version          # 3.11+

# 3. 펌웨어 + 파일시스템 업로드
pio run -e esp32-s3-zero -j 12 --target upload      # 펌웨어
pio run -e esp32-s3-zero -j 12 --target uploadfs    # LittleFS (번들 + gzip 자동)

# 4. 시리얼 모니터 연결
pio device monitor           # 115200 bps, exception_decoder 필터

# 5. IP 확인 (시리얼 로그에서 확인)
# [WF10] STA got IP: 192.168.0.XX
IP=192.168.0.XX
```

### 2.3 도구 준비

```bash
# curl, jq 필수
which curl jq || sudo apt install curl jq

# 브라우저 DevTools (F12)
# - Network (HTTP/WS)
# - Console (JavaScript)
# - Application → Local Storage (snw.* 키)
```

정적 게이트·UI E2E·FE Minify 공통 준비:

```bash
# Python 3.11+, Node.js 20+ (src/v0204/tools/package.json engines)
python --version && node --version

# esbuild(Minify)·playwright 고정 버전 설치 (package-lock.json)
cd src/v0204/tools && npm ci && npx playwright install chromium && cd -

# 통합 정적 게이트: i18n·SSOT·JS 구문(원본/배포본)·민감 키·번들 예산(strict)·문서 형식·카탈로그
python src/v0204/tools/test_unit/run_unit_0204.py

# UI E2E: 원본(오프라인 어댑터) / 배포본(fe/dist 전용 + Mock API, ?prod)
node src/v0204/tools/test_e2e/e2e_ui_browser_check_0204.cjs
node src/v0204/tools/test_e2e/e2e_ui_browser_check_0204.cjs --dist
```

> `npm ci`를 생략하면 `pio_gzip_0204.py`가 Minify 없이 concat 원문으로 gzip(경고 출력)하므로 배포본 크기가 실측과 달라진다. CI는 `V0204_STRICT_MINIFY=1`로 이 폴백을 실패 처리한다.

---

## 3. 게이트·릴리스 게이트

### 3.1 게이트 체크리스트

| Gate | 조건 | 판정 |
|:---:|---|:---:|
| **G-7.0** | JSON + W10 경로 확장 + buildfs/upload/uploadfs 성공 | ⬜ |
| **G-7.1** | 정적 감사 5건 통과 (T-36~T-40) | ⬜ |
| **G-7.2** | 백엔드 필수 회귀 6/6 (T-1, T-3, T-5, T-14, T-16, T-27) | ⬜ |
| **G-7.3** | 프론트엔드 필수 7/7 (T-29~T-35) | ⬜ |
| **G-7.4** | 부하 안정성 (T-41 heap 5분) | ⬜ |
| **G-7.5** | CI 재실행 그린 | ⬜ |
| **G-7.6** | 릴리스 태그 push | ⬜ |
| **G-8.1** | **코드 재검토 P0 필수 5/5 (T-46~T-50)** | ⬜ |
| **G-8.2** | **코드 재검토 P1 필수 8/8 (T-51, T-52, T-53, T-54, T-57, T-58, T-61, T-65)** | ⬜ |
| **G-8.3** | **정적 회귀 grep: B-2 위반 0건 / A-2 위반 0건 / 하드코딩 0건** | ⬜ |
| **G-9.1** | **바람 물리 Override 필수 3/3 (T-70, T-71, T-72)** | ⬜ |
| **G-9.2** | **웹 오프라인 및 다국어 검증 (T-73)** | ⬜ |
| **G-10.1** | **L10 P0 필수 5/5 (T-121~T-125)** | ✅ |
| **G-10.2** | **L10 P1 필수 10/10 (T-126~T-135)** | ✅ |
| **G-10.3** | **L10 P2 정합성 13/13 (T-136~T-148)** | ✅ |
| **G-10.4** | **SSOT 자동 대조 CI exit 0 (`validate_contracts.py`)** | ✅ |
| **G-11.1** | **UI/UX 레이아웃 표준화 필수 4/4 (T-149~T-152)** | ✅ |
| **G-12.1** | **UNIT — 통합 정적 게이트 전체 PASS** (`run_unit_0204.py`: i18n·contracts·JS 구문(원본/배포본)·민감 키·번들 예산 `strict`·mock-reset·문서 형식·카탈로그·머리 주석) | ⬜ |
| **G-12.2** | **E2E_SRC — UI E2E 원본 24/24** (`e2e_ui_browser_check_0204.cjs`, 오프라인 어댑터, 콘솔 에러 0) | ⬜ |
| **G-12.3** | **E2E_DIST — UI E2E 배포본 28/28** (`--dist`: `fe/dist` 전용 + Mock API, `?prod`, gzip 5종·4xx/5xx 0·미구현 API 0) | ⬜ |
| **G-12.4** | **E2E_ONLINE — 온라인 시나리오 9/9** (`--online`: 세션 `ACTIVE→PAUSED→ACTIVE→COMPLETED`·상태 경합 회귀(STATE §6.4.4)·설정 저장 유지·fault 409/503·reset·미구현 라우트 허용 목록 내) | ⬜ |

### 3.2 릴리스 승인 조건

**모든 게이트 (G-7.0 ~ G-12.4) 통과 시 → 릴리스 승인**. G-12.x는 장치 없이 로컬·CI(`ci_4_ui_e2e_001.yml`)에서 자동 판정하며, 실기 회귀(G-7~G-11)를 대체하지 않는다.

**미통과 시**:
- 각 게이트 재실행
- 실패 원인 분석 ([§6 장애 진단](#6-장애-진단))
- 수정 후 재검증

### 3.3 릴리스 태그

```bash
git tag -a v0204-release-<YYYY-MM-DD> -m "v0204 Release (<요약>)

## 백엔드 / 프론트엔드 / 검증 / CI
- <변경 요약 — CHANGELOG 세트 버전 범위>"

git push origin v0204-release-<YYYY-MM-DD>
```

---

## 4. 회귀 매트릭스

### 4.1 그룹별 매트릭스

| 그룹 | 테스트 | 소요 | 필수 |
|---|---|:---:|:---:|
| L1 백엔드 기존 | T-1 ~ T-13 (13건) | 60분 | T-1, T-3, T-5, T-10, T-16 필수, 나머지 권장 |
| L2 백엔드 확장 | T-14 ~ T-28 (15건) | 60분 | T-14, T-16, T-27 필수 |
| L3 프론트엔드 | T-29 ~ T-35 (7건) | 30분 | **7/7 필수** |
| L4 정적 감사 | T-36 ~ T-40 (5건) | 10분 | **5/5 필수 (CI 자동)** |
| L5 부하/안정성 | T-41 ~ T-45 (5건) | 24h+ | 릴리스 후 병행 |
| **L6 코드 재검토 P0** | **T-46 ~ T-50 (5건)** | **40분** | **5/5 필수** |
| **L6 코드 재검토 P1** | **T-51 ~ T-67 (17건)** | **120분** | **8건 필수** (T-51, T-52, T-53, T-54, T-57, T-58, T-61, T-65) |
| **L7 바람 물리 Override** | **T-70 ~ T-72 (3건)** | **30분** | **3/3 필수** (T-70, T-71, T-72) |
| **L8 통합 회귀** | **T-90 ~ T-113 (24건)** | **4시간** | **10건 필수** (T-90, T-91, T-94, T-97, T-98, T-99, T-101, T-103, T-105, T-106) |
| **L9 AI/Live** | **T-114 ~ T-120 (7건)** | **60분** | **7/7 필수** (REST 2-turn, 위험 명령 차단, 일일 오디오 상한, NVS 누적 등) |
| **L10 통합 감사** | **T-121 ~ T-148 (28건)** | **220분** | **15건 필수** (P0 5건 + P1 10건) |
| **L11 UI/UX** | **T-149 ~ T-152 (4건)** | **30분** | **4/4 필수** (T-149, T-150, T-151, T-152) |
| **L12 Pause/Stop·AUTO · 규칙 스마트 쾌적** | **T-158 ~ T-177 (20건)** | **45분** | T-163~T-166·T-169·T-171·T-174·T-176 권장 (`e2e_phase2.py --suite all`) |
| **L13 진단·자원 계측** | **T-178 (1건)** | **5분** | 권장 (`e2e_stage8_4.py --suite stack`, `stack_hwm` ≥ 819 B) |

### 4.2 릴리스 차단 필수 세트

| # | 테스트 | 그룹 | 관리 ID |
|:---:|---|---|:---:|
| 1 | T-1 (M10 tick) | L1 | F-03 |
| 2 | T-3 (Reload 위임) | L1 | F-05 |
| 3 | T-5 (Motion 위임) | L1 | F-06 |
| 4 | T-10 (lastReloadOk) | L1 | N-1 |
| 5 | T-14 (FIXED self-heal) | L2 | A-1 |
| 6 | T-16 (버전 SSOT) | L2 | B-1 |
| 7 | T-27 (NVS reset) | L2 | F-1 |
| 8 | T-29 (SPA 3자산) | L3 | - |
| 9 | T-30 (12 페이지) | L3 | - |
| 10 | T-31 (4 레벨) | L3 | - |
| 11 | T-32 (언어 토글) | L3 | - |
| 12 | T-36 (계약 문서) | L4 | - |
| 13 | T-40 (프론트 하드코딩) | L4 | - |
| **14** | **T-46 (C-1 USB 부팅)** | **L6** | **C-1** |
| **15** | **T-47 (C-2 프리셋 그리드)** | **L6** | **C-2** |
| **16** | **T-48 (C-3 holdSec 정확)** | **L6** | **C-3** |
| **17** | **T-49 (C-4 업로드 핸들)** | **L6** | **C-4** |
| **18** | **T-50 (C-5 라우터 재진입)** | **L6** | **C-5** |
| **19** | **T-51 (NEW-C1 0값 보존)** | **L6** | **NEW-C1** |
| **20** | **T-52 (NEW-C2 dht.type XSS)** | **L6** | **NEW-C2** |
| **21** | **T-53 (NEW-U1 API Key 노출)** | **L6** | **NEW-U1** |
| **22** | **T-54 (B-4 clearApiKey)** | **L6** | **B-4/NEW-U2** |
| **23** | **T-57 (B-1 NVS 단일 커밋)** | **L6** | **B-1/B-7** |
| **24** | **T-58 (B-2 root 스냅샷)** | **L6** | **B-2/B-9** |
| **25** | **T-61 (B-5 q=0)** | **L6** | **B-5** |
| **26** | **T-65 (B-11 config 복구)** | **L6** | **B-11** |
| **27** | **T-70 (OVR-1 세그먼트 물리 Override)** | **L7** | **OVR-1** |
| **28** | **T-71 (OVR-2 대시보드 3슬라이더/SLEEP)** | **L7** | **OVR-2** |
| **29** | **T-72 (OVR-3/4 순서이동/다국어)** | **L7** | **OVR-3/4** |
| 30 | T-90 (i18n factoryReset 확인어) | L8 | N-5 |
| 31 | T-91 (모달 z-index) | L8 | N-6 |
| 32 | T-94 (timeCfg→TM10) | L8 | N-2 |
| 33 | T-97 (B-2 준수) | L8 | N-10 |
| 34 | T-98 (Dashboard 재생) | L8 | N-1/ADR-1 |
| 35 | T-99 (Smart Resume) | L8 | N-1 |
| 36 | T-101 (Schedule profileId) | L8 | ADR-3 |
| 37 | T-103 (steps 단일 표준) | L8 | ADR-2 |
| 38 | T-105 (Preview 파사드) | L8 | ADR-5 |
| 39 | T-106 (i18n 완전성) | L8 | P-2 |
| **40** | **T-114 (REST 2-turn 제어)** | **L9** | **AI-1** |
| **41** | **T-115 (15종 위험명령 차단)** | **L9** | **AI-1** |
| **42** | **T-116 (Gemini Live 토큰·일일 오디오 상한)** | **L9** | **AI-2** |
| **43** | **T-117 (Gemini Live Tool Calling)** | **L9** | **AI-3** |
| **44** | **T-118 (일일 사용량 NVS 4키 누적)** | **L9** | **AI-4** |
| **45** | **T-119 (AudioWorklet & Barge-in)** | **L9** | **AI-5** |
| **46** | **T-120 (오프라인 시뮬레이터 Mock)** | **L9** | **AI-6** |
| **47** | **T-149 (모바일 뷰포트 스택/동적 부상)** | **L11** | **UI-5/ADR-9** |
| **48** | **T-150 (본문 스크롤 하단 여백 연동)** | **L11** | **UI-6** |
| **49** | **T-151 (바람 스타일 5종 탭 44px 터치)** | **L11** | **UI-7** |
| **50** | **T-152 (NowPlaying 모달 & Studio 원복)** | **L11** | **UI-8** |
| **51** | **T-153 (Dashboard 3탭 전환)** | **L11** | **SPEC §5.6** |
| **52** | **T-154 (Comfort 자동모드 백엔드)** | **L11** | **COMFORT-1/2** |
| **53** | **T-154-FE (Comfort 5상태 매트릭스)** | **L11** | **UI-10** |
| **54** | **T-155 (하드웨어 백엔드 타이머 신뢰성)** | **L11** | **TIMER-1~3** |

---

## 5. T-항목 카탈로그

`python tools/test_catalog.py --write`가 시험 코드(docstring 첫 줄 T-ID·`check()` 이름·`대상:` 줄)와 TEST_MANUAL 3종(T-항목 제목·`**구분**`·`**대상 코드**` 줄)에서 아래 구간을 만든다. 손으로 고치지 않는다. `--check`(`run_unit` `catalog`)는 구간이 최신인지, 시험 코드의 T-ID가 문서에 있는지, 같은 T-ID가 두 제목에서 정의되지 않았는지 검사한다.

| 열 | 뜻 |
|---|---|
| 구분 | `자동` 시험 코드에 T-ID가 있음 · `수동` 사람이 기기·환경을 물리적으로 조작하거나 감각으로 판정해야 함 · `미구현` 시험 코드로 옮길 수 있으나 아직 없음(`BL-038`) |
| 실행 위치 | `스크립트::시험 함수` |
| 대상 코드 | 시험 함수 `대상:` 줄 또는 TEST_MANUAL `**대상 코드**:` 줄 |
| 절차 | `—` 시험 코드가 절차 · `[보충]` 자동 판정 밖의 보충 판정 절 · `[절차]` TEST_MANUAL 절 · `없음` 절차 문서 없음 |

자동 항목의 판정 대조 기록은 [0204_019_33 대조표](../../impl_plan/0204_019/0204_019_33_crosscheck_01.md)에 있다.

<!-- CATALOG:BEGIN -->
<!-- CATALOG:END -->

---

## 6. 장애 진단

| 실패 증상 | 원인 후보 | 해결 |
|---|---|---|
| T-1 `motionActive` 영구 true | `A00_run` 내 `g_M10_motionLogic->tick()` 누락 | F-03 확인 |
| T-2 `lastUserProfileNo=-1` 초기값 | `N10::tick()` 누락 | F-04 확인 |
| T-3 응답 > 500ms | `routeReload` 동기 `reloadAll` | `requestReload()` 위임 확인 |
| T-4 둘 다 202 | `requestReload` CAS 미사용 | atomic CAS 확인 |
| T-5 > 100ms | `s_control->sim` 직접 호출 | A-2 위임 확인 |
| T-14 로그 폭주 | `mode==PRESET` 조건 누락 | A-1 확인 |
| T-16 버전 불일치 | `FW_Ver_1.0.0` 잔재 | B-1 확인 |
| T-27 override 유지 | `N10::resetRuntime` 누락 | F-1 확인 |
| T-29 초기 로드 > 3건 | 번들 미적용 / 캐시 미스 | `pio run --target uploadfs` 재실행 |
| T-30 특정 페이지 빈 화면 | `SNW.Page.*` 미정의 | 999.app.js PAGE_INIT 확인 |
| T-31 L1에서 settings 접근 | `LevelUtil.atLeast` 미호출 | Router.dispatch 내 레벨 검사 |
| T-32 언어 토글 무반응 | `data-i18n` 미부여 | 템플릿 확인 |
| T-33 전원 토글 실패 | API 경로 오류 | `SNW.Api.overrideFixed` 확인 |
| T-34 save/reload 순서 뒤바뀜 | `_onSave` 구현 오류 | Settings 페이지 확인 |
| T-35 WS 재연결 폭주 | backoff 상한 30초 미적용 | `CFG.WS_RECONNECT.BACKOFF_MS` 확인 |
| T-36 계약 문서 gate 실패 | 필수 문서 누락 / CHANGELOG 행 누락(exit 3) | 파일 위치 확인 · `commit_contracts_0204.py --add-revision "요약" --targets … --refs …` |
| T-40 하드코딩 발견 | `fetch('/api/` 직접 호출 | `SNW.Api` 경유로 교체 |
| 404 `/html_v0204/*` | W10 경로 라우트 미확장 | `W10_registerGzipServe()` 수정 |
| CSS/JS 404 | staging 경로 불일치 | `pio_gzip_0204.py` 재확인 |
| **T-46 부팅 정지 (USB 미연결)** | **`while(!Serial)` 무한 루프** | **`main.cpp` 타임아웃 조건 확인** |
| **T-47 프리셋 그리드 비어있음** | **`_applyPresetList` mount 순서** | **`_mountComponents` 선행 확인** |
| **T-48 holdSec 2배** | **`isActive` lastChange 재계산** | **`_state.pirActive` 단일 판정** |
| **T-49 업로드 실패 (재시도)** | **stale handle 잔존** | **`if (s_upFile)` 즉시 close** |
| **T-50 watcher 누수** | **`_dispatching` 가드 미작동** | **router `finally` 블록 확인** |
| **T-51 pin/brightness 0 손실** | **`\|\|` 폴백** | **`nz()` 헬퍼 적용** |
| **T-52 dht.type XSS** | **미이스케이프 렌더** | **`esc()` 래핑 확인** |
| **T-53 API Key 노출** | **`value="..."` 프리필** | **placeholder 패턴 확인** |
| **T-54 키 삭제 실패** | **빈 문자열 무시** | **`clearApiKey` 플래그 확인** |
| **T-55 WS 채널 미표시** | **빈 배열 미복구** | **baseline fallback 확인** |
| **T-57 NVS flush 100ms** | **개별 put\*** | **`nvs_commit` 1회화** |
| **T-58 torn read** | **root 직접 참조** | **`getRootSnapshot` 경유** |
| **T-61 gzip;q=0 미준수** | **`indexOf("gzip")`** | **`W10_acceptsGzip()` 파서** |
| **T-65 config 손상 먹통** | **`return` 조기 종료** | **in-memory defaults + Recovery AP** |
| **T-66 OTA 재시도 실패** | **stale Update 세션** | **`Update.abort()` 확인** |
| **T-67 LED pin 크래시** | **uint8 암묵 캐스팅** | **유효 범위 검증 (0~48)** |
| **T-68 모달 스크롤/세그먼트 겹침** | **인라인 스타일 충돌** | **Flexbox 레이아웃 + 2열 그리드 + Undo 복원 검증** |
| **T-69 로컬 오프라인 통신 실패** | **스크립트 순서/레이스** | **선행 감지(document.write) + `SNW.Offline.ready` 대기 가드** |
| **T-70 Override 물리 미반영** | **`override.enabled` false 판정** | **`S20_resolveWindParams` 우선 치환 분기 확인** |
| **T-71 슬라이더 렉/네트워크 폭주** | **debounce 미적용** | **100ms 디바운스 타이머 로직 확인** |
| **T-72 세그먼트 order 불일치** | **삭제/이동 후 재인덱싱 누락** | **`_reindexSegments` 자동 호출 확인** |
| **T-73 오프라인 다국어 미반영** | **`preset.<CODE>` 키 미조회 / 병기 누락** | **`300.page.windprofile.js` i18n 래핑 및 `998.offline_0204.js` 병기 명칭 확인** |
| **T-90 확인어 raw key** | `settings.factoryResetWord` 미정의 | DICT 추가 확인 |
| **T-91 모달 하단탭 위 노출** | `--snw-z-modal` 하향 | `_variables.css` 확인 |
| **T-92 부팅 크래시** | critical 내 `xSemaphoreCreate*` | `_internalInitAndTake` 확인 |
| **T-93 리스너 누적** | 익명 `addEventListener` | `_onOverlayClick` 참조 확인 |
| **T-94 timeCfg 미반영** | TM10 재적용 누락 | `_routeSystemPatchBody` 확인 |
| **T-95 404 잔존** | `overrideParams` 경로 | `CFG.API.simulation` 매핑 확인 |
| **T-96 Runtime 빈 값** | `runtime` export 누락 | `exportStateJson_v02` 확인 |
| **T-97 B-2 위반** | `g_A20_config_root.` 직접 | `getRootSnapshot` 경유 |
| **T-98 Dashboard 무반응** | `startSession` 위임 누락 | ADR-1 위임 경로 확인 |
| **T-99 resume 컨텍스트 유실** | `_pausedExec` 백업 누락 | pauseSession 백업 확인 |
| **T-101 profileId 스케줄 무반영** | `tickSchedule` profileId 참조 오류 | ADR-3 단일 규격 확인 |
| **T-103 steps[] 데이터 유실** | 스키마 불일치 | steps[] 단일 표준 확인 |
| **T-104 repeat 무시** | 프론트 `repeat` vs C++ `repeatSegments` | 필드명 통일 확인 |
| **T-105 Studio 🎬 TypeError** | `SNW.Preview.showModal` 미정의 | ADR-5 파사드 확인 |
| **T-106 raw key 노출** | DICT 키 누락 | `check_i18n.py --strict` |
| **T-107 /monitor 진입 안 됨** | ROUTES 미등재 | `070.router.js` 확인 |
| **T-108 오버레이 미표시** | `_drawOverlay` 미구현 | `210.page.chart.js` 확인 |
| **T-109 Offline 강도 동일** | `params` 경로 | `factors` 경로 확인 |
| **T-110 Offline 레이아웃 붕괴** | `#app` 삽입 | `document.body.firstChild` 확인 |
| **T-111 Offline step 고정** | 시뮬 미구현 | `startSimulator` step 로직 확인 |
