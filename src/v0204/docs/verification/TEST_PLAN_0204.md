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
| T-ID | 제목 | 구분 | 실행 위치 | 대상 코드 | 절차 |
|---|---|---|---|---|---|
| T-1 | F-03 (M10 tick) — PIR holdSec 정상 만료 | 미구현 | — | `A00_run()` · `CL_M10_MotionLogic::tick()` · `/api/v001/motion/pir/feed` | [절차](TEST_MANUAL_L1_L5_0204.md#t-1-f-03-m10-tick--pir-holdsec-정상-만료) |
| T-2 | F-04 (N10 tick) — NVS 런타임 저장/복구 | 미구현 | — | `CL_N10_NvsManager::tick()` · `CL_N10_NvsManager::flushIfNeeded()` · `/api/v001/control/reboot` | [절차](TEST_MANUAL_L1_L5_0204.md#t-2-f-04-n10-tick--nvs-런타임-저장복구) |
| T-3 | F-05 (Reload 위임) — 비동기 202 + pendingReload 폴링 | 미구현 | — | `CL_W10_WebAPI::routeReload()` · `CL_CT10_ControlManager::requestReload()` · `A00_run()` | [절차](TEST_MANUAL_L1_L5_0204.md#t-3-f-05-reload-위임--비동기-202--pendingreload-폴링) |
| T-4 | F-05 (중복 방지) — 409 Conflict | 미구현 | — | `CL_CT10_ControlManager::requestReload()` · `CL_W10_WebAPI::routeReload()` | [절차](TEST_MANUAL_L1_L5_0204.md#t-4-f-05-중복-방지--409-conflict) |
| T-5 | F-06 (Motion Sim 위임) — 비동기 패치 + S10 반영 | 미구현 | — | `CL_W10_WebAPI::routeMotion()` · `CL_CT10_ControlManager::requestMotionSimApply()` · `CL_CT10_ControlManager::applyMotionSimConfigToSim()` | [절차](TEST_MANUAL_L1_L5_0204.md#t-5-f-06-motion-sim-위임--비동기-패치--s10-반영) |
| T-6 | I-2 정책 — 메모리 패치 후 save 없는 reload 시 소실 | 미구현 | — | `CL_W10_WebAPI::routeMotion()` · `CL_W10_WebAPI::routeConfigDirtySave()` · `CL_CT10_ControlManager::reloadAll()` | [절차](TEST_MANUAL_L1_L5_0204.md#t-6-i-2-정책--메모리-패치-후-save-없는-reload-시-소실) |
| T-7 | I-3 (`_pendingMotionSimApply` 리셋) — 초기화 시 잔재 소거 | 미구현 | — | `CL_CT10_ControlManager::begin()` · `CL_CT10_ControlManager::reloadAll()` | [절차](TEST_MANUAL_L1_L5_0204.md#t-7-i-3-_pendingmotionsimapply-리셋--초기화-시-잔재-소거) |
| T-8 | I-4 (Private 캡슐화) — 컴파일 검증 | 미구현 | — | `CL_CT10_ControlManager::applyMotionSimConfigToSim()` · `CT10_Ctl_0204.h` | [절차](TEST_MANUAL_L1_L5_0204.md#t-8-i-4-private-캡슐화--컴파일-검증) |
| T-9 | I-6 (번들/Gzip) — 웹 에셋 무결성 | 미구현 | — | `CL_W10_WebAPI::W10_registerStaticRoute()` · `CL_W10_WebAPI::W10_registerGzipServe()` · `pio_gzip_0204.py` | [절차](TEST_MANUAL_L1_L5_0204.md#t-9-i-6-번들gzip--웹-에셋-무결성) |
| T-10 | N-1 (`lastReloadOk`) — 상태 노출 | 미구현 | — | `CL_CT10_ControlManager::isLastReloadOk()` · `CL_CT10_ControlManager::reloadAll()` | [절차](TEST_MANUAL_L1_L5_0204.md#t-10-n-1-lastreloadok--상태-노출) |
| T-11 | G-1 (Accept-Encoding) — gzip/raw 분기 | 미구현 | — | `W10_acceptsGzip()` · `CL_W10_WebAPI::W10_registerStaticRoute()` | [절차](TEST_MANUAL_L1_L5_0204.md#t-11-g-1-accept-encoding--gzipraw-분기) |
| T-12 | G-2/G-4 (Long Path) — regex gzip | 미구현 | — | `CL_W10_WebAPI::W10_registerGzipServe()` · `W10_acceptsGzip()` | [절차](TEST_MANUAL_L1_L5_0204.md#t-12-g-2g-4-long-path--regex-gzip) |
| T-13 | N-3 (Root Fallback) — 무한 루프 차단 | 미구현 | — | `CL_W10_WebAPI::routeStaticAssets()` | [절차](TEST_MANUAL_L1_L5_0204.md#t-13-n-3-root-fallback--무한-루프-차단) |
| T-14 | A-1 — FIXED self-heal 폭주 방지 | 미구현 | — | `CL_CT10_ControlManager::tickSegmentSequence()` · `CL_CT10_ControlManager::applySegmentOn()` | [절차](TEST_MANUAL_L1_L5_0204.md#t-14-a-1--fixed-self-heal-폭주-방지) |
| T-15 | A-2 — 캡슐화 위임 | 미구현 | — | `CL_W10_WebAPI::routeMotion()` · `CL_CT10_ControlManager::requestMotionSimApply()` · `CT10_Ctl_0204.h` | [절차](TEST_MANUAL_L1_L5_0204.md#t-15-a-2--캡슐화-위임) |
| T-16 | B-1 — 버전 SSOT | 미구현 | — | `CL_W10_WebAPI::routeVersion()` · `A20_Const_Const_0204.h` | [절차](TEST_MANUAL_L1_L5_0204.md#t-16-b-1--버전-ssot) |
| T-17 | C — 매직넘버 상수화 물리 출력 무변동 | 미구현 | — | `S10_Simul_Physic_0204.cpp` · `S10_Simul_Const_0204.h` · `CL_S10_Simulation::tick()` | [절차](TEST_MANUAL_L1_L5_0204.md#t-17-c--매직넘버-상수화-물리-출력-무변동) |
| T-18 | D-1 — WS 배치 mutex | 미구현 | — | `CL_CT10_ControlManager::consumeAllDirty()` · `CT10_WS_collectPending()` · `CL_W10_WebAPI::_broadcast()` | [절차](TEST_MANUAL_L1_L5_0204.md#t-18-d-1--ws-배치-mutex) |
| T-19 | D-2/3/5 — heap 안정성 | 미구현 | — | `CL_W10_WebAPI::routeDiag()` · `CL_W10_WebAPI::W10_registerStaticRoute()` · `CL_S10_Simulation::toChartJson()` | [절차](TEST_MANUAL_L1_L5_0204.md#t-19-d-235--heap-안정성) |
| T-20 | E — 링크 무결성 | 미구현 | — | `D10_Logger_0204.h` | [절차](TEST_MANUAL_L1_L5_0204.md#t-20-e--링크-무결성) |
| T-21 | E-2.1 — TM10 분리 SNTP 재동기화 | 미구현 | — | `CL_TM10_TimeManager::_onSntpTimeSync()` · `CL_TM10_TimeManager::_switchToNextServer()` · `CL_TM10_TimeManager::isTimeValid()` | [절차](TEST_MANUAL_L1_L5_0204.md#t-21-e-21--tm10-분리-sntp-재동기화) |
| T-22 | E-2.2 — W10 6분할 27 엔드포인트 | 미구현 | — | `CL_W10_WebAPI::begin()` · `W10_Web_Const_0204.h` | [절차](TEST_MANUAL_L1_L5_0204.md#t-22-e-22--w10-6분할-27-엔드포인트) |
| T-23 | E-2.3 — C10_Sch 분할 + CRUD | 미구현 | — | `CL_W10_WebAPI::routeSchedules()` · `CL_C10_ConfigManager::addScheduleFromJson()` · `C10_validateNoOverlapByDay()` | [절차](TEST_MANUAL_L1_L5_0204.md#t-23-e-23--c10_sch-분할--crud) |
| T-24 | E-2.4 — CT10_Ctl 4분할 | 미구현 | — | `CL_CT10_ControlManager::tickSegmentSequence()` · `CL_CT10_ControlManager::startOverrideFixed()` · `CL_CT10_ControlManager::startUserProfileByNo()` | [절차](TEST_MANUAL_L1_L5_0204.md#t-24-e-24--ct10_ctl-4분할) |
| T-25 | E-2.6 — UzProf 5분할 | 미구현 | — | `CL_W10_WebAPI::routeUserProfiles()` · `CL_C10_ConfigManager::addUserProfilesFromJson()` · `CL_C10_ConfigManager::deleteUserProfiles()` | [절차](TEST_MANUAL_L1_L5_0204.md#t-25-e-26--uzprof-5분할) |
| T-26 | E-2.7 — WindDc 5분할 | 미구현 | — | `CL_W10_WebAPI::routeWindProfile()` · `CL_C10_ConfigManager::addWindProfileFromJson()` · `CL_C10_ConfigManager::deleteWindProfile()` | [절차](TEST_MANUAL_L1_L5_0204.md#t-26-e-27--winddc-5분할) |
| T-27 | F-1 — Factory reset NVS 초기화 | 미구현 | — | `CL_C10_ConfigManager::factoryResetFromDefault()` · `CL_N10_NvsManager::resetRuntime()` · `/api/v001/control/factoryReset` | [절차](TEST_MANUAL_L1_L5_0204.md#t-27-f-1--factory-reset-nvs-초기화) |
| T-28 | F-2/F-3 — POST/PATCH 응답 동일성 | 미구현 | — | `CL_W10_WebAPI::routeSystem()` · `CL_W10_WebAPI::routeWifiConfig()` | [절차](TEST_MANUAL_L1_L5_0204.md#t-28-f-2f-3--postpatch-응답-동일성) |
| T-29 | 초기 로드 — SPA Shell 3자산 | 미구현 | — | `index.html` · `CL_W10_WebAPI::W10_registerGzipServe()` · `pio_gzip_0204.py` | [절차](TEST_MANUAL_L1_L5_0204.md#t-29-초기-로드--spa-shell-3자산) |
| T-30 | 해시 라우팅 — 12페이지 마운트 | 미구현 | — | `070.router.js` | [절차](TEST_MANUAL_L1_L5_0204.md#t-30-해시-라우팅--12페이지-마운트) |
| T-31 | 레벨 접근 제어 — L1~L4 | 미구현 | — | `030.util.level.js` · `070.router.js` | [절차](TEST_MANUAL_L1_L5_0204.md#t-31-레벨-접근-제어--l1l4) |
| T-32 | 언어 토글 — ko/en | 미구현 | — | `020.i18n.js` | [절차](TEST_MANUAL_L1_L5_0204.md#t-32-언어-토글--koen) |
| T-33 | 대시보드 핵심 동작 | 미구현 | — | `200.page.dashboard.js` · `040.api.js` | [절차](TEST_MANUAL_L1_L5_0204.md#t-33-대시보드-핵심-동작) |
| T-34 | 설정 Save→Reload 순서 | 미구현 | — | `240.page.settings.js` · `040.api.js` | [절차](TEST_MANUAL_L1_L5_0204.md#t-34-설정-savereload-순서) |
| T-35 | WS 5채널 + 자동 재연결 | 미구현 | — | `050.ws.js` · `010.config.js` | [절차](TEST_MANUAL_L1_L5_0204.md#t-35-ws-5채널--자동-재연결) |
| T-36 | 계약 문서 gate (CI) | 미구현 | — | `commit_contracts_0204.py` | [절차](TEST_MANUAL_L1_L5_0204.md#t-36-계약-문서-gate-ci) |
| T-37 | 잔존 참조 grep | 미구현 | — | `CL_C10_ConfigManager::getRootSnapshot()` · `CL_W10_WebAPI::routeMotion()` | [절차](TEST_MANUAL_L1_L5_0204.md#t-37-잔존-참조-grep) |
| T-38 | F-10 매크로 승격 | 미구현 | — | `C10_Config_Sch_Internal_0204.h` · `C10_Config_UzProf_Internal_0204.h` | [절차](TEST_MANUAL_L1_L5_0204.md#t-38-f-10-매크로-승격) |
| T-39 | F-4 Logger 초기 INFO | 미구현 | — | `main.cpp` · `CL_D10_Logger::setLevel()` | [절차](TEST_MANUAL_L1_L5_0204.md#t-39-f-4-logger-초기-info) |
| T-40 | 프론트엔드 하드코딩 감사 | 미구현 | — | `010.config.js` · `000.const.js` · `040.api.js` | [절차](TEST_MANUAL_L1_L5_0204.md#t-40-프론트엔드-하드코딩-감사) |
| T-41 | Heap 안정성 (5분) | 미구현 | — | `CL_W10_WebAPI::routeDiag()` | [절차](TEST_MANUAL_L1_L5_0204.md#t-41-heap-안정성-5분) |
| T-42 | 24시간 장기 안정성 | 미구현 | — | `CL_W10_WebAPI::routeDiag()` · `CL_TM10_TimeManager::isTimeValid()` | [절차](TEST_MANUAL_L1_L5_0204.md#t-42-24시간-장기-안정성) |
| T-43 | OTA 업데이트 | 미구현 | — | `CL_W10_WebAPI::routeUpdate()` · `260.page.firmware.js` | [절차](TEST_MANUAL_L1_L5_0204.md#t-43-ota-업데이트) |
| T-44 | Factory reset 반복 3회 | 미구현 | — | `CL_C10_ConfigManager::factoryResetFromDefault()` · `/api/v001/control/factoryReset` | [절차](TEST_MANUAL_L1_L5_0204.md#t-44-factory-reset-반복-3회) |
| T-45 | 브라우저 크로스 확인 | 미구현 | — | `070.router.js` · `200.page.dashboard.js` | [절차](TEST_MANUAL_L1_L5_0204.md#t-45-브라우저-크로스-확인) |
| T-46 | [C-1] USB 미연결 부팅 — 3초 타임아웃 | 수동 | — | `G_A00_USB_CDC_TIMEOUT_MS` · `A00_init()` | [절차](TEST_MANUAL_L6_L8_0204.md#t-46-c-1-usb-미연결-부팅--3초-타임아웃) |
| T-47 | [C-2] 대시보드 프리셋 그리드 — 10개 카드 표시 | 미구현 | — | `200.page.dashboard.js` · `_renderPresetGrid()` | [절차](TEST_MANUAL_L6_L8_0204.md#t-47-c-2-대시보드-프리셋-그리드--10개-카드-표시) |
| T-48 | [C-3] PIR holdSec 정확도 — 2× 버그 방지 | 미구현 | — | `CL_M10_MotionLogic::isActive()` · `CL_W10_WebAPI::routeMotionFeed()` | [절차](TEST_MANUAL_L6_L8_0204.md#t-48-c-3-pir-holdsec-정확도--2-버그-방지) |
| T-49 | [C-4] 업로드 핸들 누수 — 강제 종료 후 재시도 | 미구현 | — | `CL_W10_WebAPI::routeUpload()` · `W10_Web_Upload_0204.cpp` | [절차](TEST_MANUAL_L6_L8_0204.md#t-49-c-4-업로드-핸들-누수--강제-종료-후-재시도) |
| T-50 | [C-5] 라우터 재진입 — Watcher 누수 | 미구현 | — | `070.router.js` · `060.store.js` | [절차](TEST_MANUAL_L6_L8_0204.md#t-50-c-5-라우터-재진입--watcher-누수) |
| T-51 | [NEW-C1] 0값 보존 — pin/brightness/holdSec | 미구현 | — | `240.page.settings.js` · `C10_Config_Sys_0204.cpp` | [절차](TEST_MANUAL_L6_L8_0204.md#t-51-new-c1-0값-보존--pinbrightnessholdsec) |
| T-52 | [NEW-C2] XSS — dht.type 이스케이프 | 미구현 | — | `240.page.settings.js` | [절차](TEST_MANUAL_L6_L8_0204.md#t-52-new-c2-xss--dhttype-이스케이프) |
| T-53 | [NEW-U1] API Key DOM 노출 방지 | 미구현 | — | `240.page.settings.js` | [절차](TEST_MANUAL_L6_L8_0204.md#t-53-new-u1-api-key-dom-노출-방지) |
| T-54 | [NEW-U2] + [B-4] API Key 삭제 — clearApiKey | 미구현 | — | `CL_C10_ConfigManager::patchSystemFromJson()` · `240.page.settings.js` | [절차](TEST_MANUAL_L6_L8_0204.md#t-54-new-u2--b-4-api-key-삭제--clearapikey) |
| T-55 | [NEW-U3] wsChConfig 손상 복구 | 미구현 | — | `240.page.settings.js` | [절차](TEST_MANUAL_L6_L8_0204.md#t-55-new-u3-wschconfig-손상-복구) |
| T-56 | [NEW-U4] 문자열 "false" 방어 | 미구현 | — | `240.page.settings.js` · `CL_C10_ConfigManager::patchSystemFromJson()` | [절차](TEST_MANUAL_L6_L8_0204.md#t-56-new-u4-문자열-false-방어) |
| T-57 | [B-1] + [B-7] NVS flush — 단일 커밋 + 반환값 검사 | 미구현 | — | `CL_N10_NvsManager::flush()` | [절차](TEST_MANUAL_L6_L8_0204.md#t-57-b-1--b-7-nvs-flush--단일-커밋--반환값-검사) |
| T-58 | [B-2] + [B-9] async_tcp root 스냅샷 | 미구현 | — | `CL_C10_ConfigManager::getRootSnapshot()` · `CL_W10_WebAPI::routeWindProfile()` | [절차](TEST_MANUAL_L6_L8_0204.md#t-58-b-2--b-9-async_tcp-root-스냅샷) |
| T-59 | [B-3] XSS — deviceName/SSID/hostname | 미구현 | — | `240.page.settings.js` · `270.page.network.js` | [절차](TEST_MANUAL_L6_L8_0204.md#t-59-b-3-xss--devicenamessidhostname) |
| T-60 | [B-4] API Key clear flag (백엔드) | 미구현 | — | `CL_C10_ConfigManager::patchSystemFromJson()` | [절차](TEST_MANUAL_L6_L8_0204.md#t-60-b-4-api-key-clear-flag-백엔드) |
| T-61 | [B-5] Accept-Encoding q=0 파서 | 미구현 | — | `W10_acceptsGzip()` · `W10_Web_Static_0204.cpp` | [절차](TEST_MANUAL_L6_L8_0204.md#t-61-b-5-accept-encoding-q0-파서) |
| T-62 | [B-6] routeMotion POST/PATCH 응답 동일 | 미구현 | — | `CL_W10_WebAPI::routeMotion()` · `_routeMotionPatchBody()` | [절차](TEST_MANUAL_L6_L8_0204.md#t-62-b-6-routemotion-postpatch-응답-동일) |
| T-63 | [B-8] 로그 필터 — 레벨 셀 정확 매칭 | 미구현 | — | `130.ui.form.js` · `280.page.logs.js` | [절차](TEST_MANUAL_L6_L8_0204.md#t-63-b-8-로그-필터--레벨-셀-정확-매칭) |
| T-64 | [B-9] WindProfile GET 캐시 성능 | 미구현 | — | `CL_W10_WebAPI::routeWindProfile()` | [절차](TEST_MANUAL_L6_L8_0204.md#t-64-b-9-windprofile-get-캐시-성능) |
| T-65 | [B-11] Config 손상 부팅 복구 | 미구현 | — | `A00_init()` · `/api/v001/config/init` | [절차](TEST_MANUAL_L6_L8_0204.md#t-65-b-11-config-손상-부팅-복구) |
| T-66 | [B-12] OTA 세션 중단 재시도 | 미구현 | — | `CL_W10_WebAPI::routeUpdate()` | [절차](TEST_MANUAL_L6_L8_0204.md#t-66-b-12-ota-세션-중단-재시도) |
| T-67 | [B-13] LED pin 유효성 검증 | 미구현 | — | `A00_init()` | [절차](TEST_MANUAL_L6_L8_0204.md#t-67-b-13-led-pin-유효성-검증) |
| T-68 | 모달 스크롤/세그먼트 겹침 | 미구현 | — | — | 없음 |
| T-69 | 로컬 오프라인 통신 실패 | 미구현 | — | — | 없음 |
| T-70 | [OVR-1] 세그먼트 물리 파라미터 절대값 직접 지정 (Override) 검증 | 미구현 | — | `S20_resolveWindParams()` · `/api/v001/schedules` | [절차](TEST_MANUAL_L6_L8_0204.md#t-70-ovr-1-세그먼트-물리-파라미터-절대값-직접-지정-override-검증) |
| T-71 | [OVR-2] 대시보드 3대 물리 슬라이더 및 SLEEP 모드 실시간 제어 검증 | 미구현 | — | `200.page.dashboard.js` · `patchSim()` · `035.util.feedback.js` | [절차](TEST_MANUAL_L6_L8_0204.md#t-71-ovr-2-대시보드-3대-물리-슬라이더-및-sleep-모드-실시간-제어-검증) |
| T-72 | [OVR-3 OVR-4] 세그먼트 순서 이동(▲/▼) 및 다국어 지원 검증 | 미구현 | — | `SNW.Studio._onMoveStep()` · `291.studio.js` | [절차](TEST_MANUAL_L6_L8_0204.md#t-72-ovr-3-ovr-4-세그먼트-순서-이동-및-다국어-지원-검증) |
| T-73 | [OFFLINE-1~3] 웹 오프라인 어댑터 및 한/영 다국어 연동 검증 | 미구현 | — | `998.offline_0204.js` · `998.offline_data_0204.js` · `300.page.windprofile.js` | [절차](TEST_MANUAL_L6_L8_0204.md#t-73-offline-13-웹-오프라인-어댑터-및-한영-다국어-연동-검증) |
| T-90 | [N-5] Factory Reset 확인어 | 미구현 | — | `_onFactoryReset()` · `240.page.settings.js` · `020.i18n.js` | [절차](TEST_MANUAL_L6_L8_0204.md#t-90-n-5-factory-reset-확인어) |
| T-91 | [N-6] 모달 z-index 계층 | 미구현 | — | `_variables.css` · `999.app.js`(모달 오버레이 `snw-modal-overlay`) | [절차](TEST_MANUAL_L6_L8_0204.md#t-91-n-6-모달-z-index-계층) |
| T-92 | [N-16] Mutex Lazy-init 크래시 없음 | 수동 | — | `CL_A40_MutexGuard_Semaphore::_internalInitAndTake()` | [절차](TEST_MANUAL_L6_L8_0204.md#t-92-n-16-mutex-lazy-init-크래시-없음) |
| T-93 | [N-18] Modal 리스너 누수 | 미구현 | — | `_onOverlayClick()` · `999.app.js` | [절차](TEST_MANUAL_L6_L8_0204.md#t-93-n-18-modal-리스너-누수) |
| T-94 | [N-2] Settings timeCfg → TM10 즉시 반영 | 미구현 | — | `_routeSystemPatchBody()` · `CL_TM10_TimeManager::applyTimeConfig()` | [절차](TEST_MANUAL_L6_L8_0204.md#t-94-n-2-settings-timecfg--tm10-즉시-반영) |
| T-95 | [N-3] /control/override 404 소멸 | 미구현 | — | `patchSim()` · `/api/v001/simulation` | [절차](TEST_MANUAL_L6_L8_0204.md#t-95-n-3-controloverride-404-소멸) |
| T-96 | [N-7] Runtime (NVS) 노출 | 미구현 | — | `CL_CT10_ControlManager::exportStateJson_v02()` · `250.page.diagnostics.js` | [절차](TEST_MANUAL_L6_L8_0204.md#t-96-n-7-runtime-nvs-노출) |
| T-97 | [N-10] B-2 규약 준수 재검증 | 미구현 | — | `CL_W10_WebAPI::checkApiKey()` · `W10_getGeminiApiKey()` · `CL_C10_ConfigManager::getRootSnapshot()` | [절차](TEST_MANUAL_L6_L8_0204.md#t-97-n-10-b-2-규약-준수-재검증) |
| T-98 | [N-1] Dashboard 플레이리스트 재생 (핵심) | 미구현 | — | `CL_CT10_ControlManager::startSession()` · `CL_W10_WebAPI::routeSession()` · `292.playlist.js` | [절차](TEST_MANUAL_L6_L8_0204.md#t-98-n-1-dashboard-플레이리스트-재생-핵심) |
| T-99 | [N-1] Session pause/resume (Smart Resume) | 미구현 | — | `CL_CT10_ControlManager::pauseSession()` · `CL_CT10_ControlManager::resumeSession()` | [절차](TEST_MANUAL_L6_L8_0204.md#t-99-n-1-session-pauseresume-smart-resume) |
| T-100 | [N-1] Session stop 멱등성 | 미구현 | — | `CL_CT10_ControlManager::stopSession()` · `CL_W10_WebAPI::routeSession()` | [절차](TEST_MANUAL_L6_L8_0204.md#t-100-n-1-session-stop-멱등성) |
| T-101 | [ADR-3] Schedule profileId 단일 실행 | 미구현 | — | `CL_CT10_ControlManager::tickSchedule()` · `/api/v001/schedules` | [절차](TEST_MANUAL_L6_L8_0204.md#t-101-adr-3-schedule-profileid-단일-실행) |
| T-102 | [S-4] NowPlaying Bar 정상 표시 | 미구현 | — | `999a.nowplaying.js` | [절차](TEST_MANUAL_L6_L8_0204.md#t-102-s-4-nowplaying-bar-정상-표시) |
| T-103 | [ADR-2] steps[] 단일 배열 표준 (하위 호환 배제) | 미구현 | — | `CL_W10_WebAPI::routeUserProfiles()` · `C10_Config_UzProf_JSON_0204.cpp` · `291.studio.js` | [절차](TEST_MANUAL_L6_L8_0204.md#t-103-adr-2-steps-단일-배열-표준-하위-호환-배제) |
| T-104 | [N-4] repeatSegments 필드 통일 | 미구현 | — | `291.studio.js` · `292.playlist.js` · `C10_Config_UzProf_Util_0204.cpp` | [절차](TEST_MANUAL_L6_L8_0204.md#t-104-n-4-repeatsegments-필드-통일) |
| T-105 | [ADR-5] Studio 🎬 미리보기 | 미구현 | — | `135.util.preview.js` · `140.ui.simulation.js` · `291.studio.js` | [절차](TEST_MANUAL_L6_L8_0204.md#t-105-adr-5-studio--미리보기) |
| T-106 | [P-2] i18n 완전성 | 미구현 | — | `check_i18n.py` · `020.i18n.js` | [절차](TEST_MANUAL_L6_L8_0204.md#t-106-p-2-i18n-완전성) |
| T-107 | [P-3] /monitor 라우트 | 미구현 | — | `070.router.js` · `260.page.monitor.js` | [절차](TEST_MANUAL_L6_L8_0204.md#t-107-p-3-monitor-라우트) |
| T-108 | [P-4] Chart 예상 오버레이 | 미구현 | — | `210.page.chart.js` | [절차](TEST_MANUAL_L6_L8_0204.md#t-108-p-4-chart-예상-오버레이) |
| T-109 | [N-12] Offline resolvePreset 정확성 | 미구현 | — | `resolvePreset()` · `998.offline_0204.js` | [절차](TEST_MANUAL_L6_L8_0204.md#t-109-n-12-offline-resolvepreset-정확성) |
| T-110 | [N-14] Offline 툴바 레이아웃 | 미구현 | — | `998.offline_0204.js` | [절차](TEST_MANUAL_L6_L8_0204.md#t-110-n-14-offline-툴바-레이아웃) |
| T-111 | [N-28] Offline 세션 진행 | 미구현 | — | `startSimulator()` · `998.offline_0204.js` | [절차](TEST_MANUAL_L6_L8_0204.md#t-111-n-28-offline-세션-진행) |
| T-112 | 전체 회귀 스모크 | 수동 | — | `A00_init()` · `999.app.js` · `998.offline_0204.js` | [절차](TEST_MANUAL_L6_L8_0204.md#t-112-전체-회귀-스모크) |
| T-113 | 세션 타이머 (SNW.TimerPanel) 동작 및 NowPlaying 연동 | 미구현 | — | `294.timer_panel.js` · `999a.nowplaying.js` | [절차](TEST_MANUAL_L6_L8_0204.md#t-113-세션-타이머-snwtimerpanel-동작-및-nowplaying-연동) |
| T-114 | REST 비동기 워커 대화 및 폴링 (`/api/v001/ai/gemini`) | 미구현 | — | `CL_W10_WebAPI::routeGeminiProxy()` · `W10_processSingleAiJob()` · `/api/v001/ai/gemini` | [절차](TEST_MANUAL_L9_L11_0204.md#t-114-rest-비동기-워커-대화-및-폴링-apiv001aigemini) |
| T-115 | 15종 위험 시스템 제어 명령 원천 차단 | 미구현 | — | `CT10_AI::isForbiddenAIFunction()` · `CL_W10_WebAPI::routeAIExecuteAction()` | [절차](TEST_MANUAL_L9_L11_0204.md#t-115-15종-위험-시스템-제어-명령-원천-차단) |
| T-116 | Live 임시 토큰 발급 및 30분 상한(403) 가드레일 | 미구현 | — | `CL_W10_WebAPI::routeAILive()` · `/api/v001/ai/live-token` | [절차](TEST_MANUAL_L9_L11_0204.md#t-116-live-임시-토큰-발급-및-30분-상한403-가드레일) |
| T-117 | 12대 안전 Tool Calling 위임 브리지 및 FSM 반영 | 미구현 | — | `CT10_AI::executeAIAction()` · `/api/v001/ai/execute-action` | [절차](TEST_MANUAL_L9_L11_0204.md#t-117-12대-안전-tool-calling-위임-브리지-및-fsm-반영) |
| T-118 | NVS 4키 일일 사용량 누적 및 자정 자동 리셋 | 미구현 | — | `CL_N10_NvsManager::addAIAudioUsage()` · `CL_N10_NvsManager::resetAIDailyUsageIfNeeded()` · `/api/v001/ai/cost-status` | [절차](TEST_MANUAL_L9_L11_0204.md#t-118-nvs-4키-일일-사용량-누적-및-자정-자동-리셋) |
| T-119 | AudioWorklet 16k 송신 / 24k PCM16 저지연 재생 및 Barge-in Flush | 수동 | — | `147a.audio.capture.js` · `147b.audio.playback.js` · `147.ai.live.js` | [절차](TEST_MANUAL_L9_L11_0204.md#t-119-audioworklet-16k-송신--24k-pcm16-저지연-재생-및-barge-in-flush) |
| T-120 | 오프라인 모드 AI Mock 인터셉터 동작 | 미구현 | — | `998.offline_0204.js` | [절차](TEST_MANUAL_L9_L11_0204.md#t-120-오프라인-모드-ai-mock-인터셉터-동작) |
| T-121 | [BE-P0-1] factoryReset 후 SPA 자산 서빙 정상화 | 미구현 | — | `A20_resetWebPageDefault()` · `cfg_pages_0204.json` | [절차](TEST_MANUAL_L9_L11_0204.md#t-121-be-p0-1-factoryreset-후-spa-자산-서빙-정상화) |
| T-122 | [BE-P0-2] AI `add_profile` CRUD 검증 우회 차단 | 미구현 | — | `executeAddProfile()` · `CT10_AI::executeAIAction()` | [절차](TEST_MANUAL_L9_L11_0204.md#t-122-be-p0-2-ai-add_profile-crud-검증-우회-차단) |
| T-123 | [BE-P0-3] T-async `startOverridePreset` mutex 보호 | 미구현 | — | `CL_CT10_ControlManager::startOverridePreset()` · `CT10_Ctl_Ctl_Ovr_0204.cpp` | [절차](TEST_MANUAL_L9_L11_0204.md#t-123-be-p0-3-t-async-startoverridepreset-mutex-보호) |
| T-124 | [FE-P0-1] AI 비용 배지 표시 정상화 | 미구현 | — | `290.page.ai.js` · `999b.ai-sheet.js` | [절차](TEST_MANUAL_L9_L11_0204.md#t-124-fe-p0-1-ai-비용-배지-표시-정상화) |
| T-125 | [FE-P0-2] AI Live 함수 경로 정합성 | 미구현 | — | `/api/v001/ai/live-function` · `CL_W10_WebAPI::routeAILive()` · `010.config.js` | [절차](TEST_MANUAL_L9_L11_0204.md#t-125-fe-p0-2-ai-live-함수-경로-정합성) |
| T-126 | [BE-P1-1] TTS 매핑 8/10 오매핑 | 미구현 | — | `presetCodeToKorean()` · `CT10_Ctl_AIPrompt_0204.cpp` | [절차](TEST_MANUAL_L9_L11_0204.md#t-126-be-p1-1-tts-매핑-810-오매핑) |
| T-127 | [BE-P1-2] begin 실패 시 조기 return | 미구현 | — | `A00_init()` · `G_WIFI_RECOVERY_AP_SSID` | [절차](TEST_MANUAL_L9_L11_0204.md#t-127-be-p1-2-begin-실패-시-조기-return) |
| T-128 | [BE-P1-3] 부팅 시 로그 레벨 무시 | 미구현 | — | `A00_init()` · `CL_W10_WebAPI::applySystemRuntimeFromConfig()` | [절차](TEST_MANUAL_L9_L11_0204.md#t-128-be-p1-3-부팅-시-로그-레벨-무시) |
| T-129 | [BE-P1-4] Monitor strict aliasing UB | 미구현 | — | `CL_MON_Monitor::_appendFile()` · `CT10_Monitor_0204.cpp` | [절차](TEST_MANUAL_L9_L11_0204.md#t-129-be-p1-4-monitor-strict-aliasing-ub) |
| T-130 | [BE-P1-5] T-loop WS send 블로킹 | 미구현 | — | `CL_D10_Logger::broadcastLog()` · `D10_Logger_0204.h` | [절차](TEST_MANUAL_L9_L11_0204.md#t-130-be-p1-5-t-loop-ws-send-블로킹) |
| T-131 | [BE-P1-6] add_schedule profileId 미검증 | 미구현 | — | `CT10_AI::executeAIAction()` · `/api/v001/ai/execute-action` | [절차](TEST_MANUAL_L9_L11_0204.md#t-131-be-p1-6-add_schedule-profileid-미검증) |
| T-132 | [FE-P1-1] i18n currentLang undefined | 미구현 | — | `020.i18n.js` · `147c.ai.chat.core.js` | [절차](TEST_MANUAL_L9_L11_0204.md#t-132-fe-p1-1-i18n-currentlang-undefined) |
| T-133 | [FE-P1-2] 오프라인 FSM 명칭 오류 | 미구현 | — | `998.offline_0204.js` | [절차](TEST_MANUAL_L9_L11_0204.md#t-133-fe-p1-2-오프라인-fsm-명칭-오류) |
| T-134 | [FE-P1-3] NowPlaying EQ RAF 재개 | 미구현 | — | `stopEq()` · `999a.nowplaying.js` · `115.ui.eq.js` | [절차](TEST_MANUAL_L9_L11_0204.md#t-134-fe-p1-3-nowplaying-eq-raf-재개) |
| T-135 | [FE-P1-4] 오프라인 브로드캐스트 중지 | 미구현 | — | `startSimulator()`(세션 비활성 시 tick 조기 반환) · `998.offline_0204.js` | [절차](TEST_MANUAL_L9_L11_0204.md#t-135-fe-p1-4-오프라인-브로드캐스트-중지) |
| T-136 | main.cpp 매직넘버 | 미구현 | — | `A00_Main_0204.cpp` · `A20_Const::G_A00_WDT_TIMEOUT_SEC` · `A20_Const::G_A00_LOOP_DELAY_MS` | [절차](TEST_MANUAL_L9_L11_0204.md#t-136-maincpp-매직넘버) |
| T-137 | ADR-2 레거시 필드 격리 | 미구현 | — | `ST_A20_Step_t` · `A20_Const_Sch_0204.h` | [절차](TEST_MANUAL_L9_L11_0204.md#t-137-adr-2-레거시-필드-격리) |
| T-138 | dead code no-op 정리 | 미구현 | — | `C10_Config_Sch_Internal_0204.h` · `C10_Config_Sch_CRUD_0204.cpp` · `C10_Config_Sch_JSON_0204.cpp` | [절차](TEST_MANUAL_L9_L11_0204.md#t-138-dead-code-no-op-정리) |
| T-139 | ST_A20_ScheduleSegment_t 오버로드 | 미구현 | — | `ST_A20_ScheduleSegment_t` · `A20_Const_Sch_0204.h` | [절차](TEST_MANUAL_L9_L11_0204.md#t-139-st_a20_schedulesegment_t-오버로드) |
| T-140 | initAutoOffFromSchedule 서식 | 미구현 | — | `CL_CT10_ControlManager::applyRuleToTriggerRt()` · `CL_CT10_ControlManager::initRuleFromSchedule()` | [절차](TEST_MANUAL_L9_L11_0204.md#t-140-initautoofffromschedule-서식) |
| T-141 | check_i18n.py dead code | 미구현 | — | `check_i18n.py` | [절차](TEST_MANUAL_L9_L11_0204.md#t-141-check_i18npy-dead-code) |
| T-142 | G_MAX_REQUEST_BODY 3자 표류 | 미구현 | — | `W10_AI_Limits::G_MAX_REQUEST_BODY` · `W10_Web_0204.h` | [절차](TEST_MANUAL_L9_L11_0204.md#t-142-g_max_request_body-3자-표류) |
| T-143 | AI Rate Limit 정의 표류 | 미구현 | — | `W10_AI_Limits::G_RATE_LIMIT_MS` · `W10_Web_Gemini_0204.cpp` | [절차](TEST_MANUAL_L9_L11_0204.md#t-143-ai-rate-limit-정의-표류) |
| T-144 | NowPlaying 4px 겹침 | 미구현 | — | `_variables.css` · `_nowplaying.css` · `999a.nowplaying.js` | [절차](TEST_MANUAL_L9_L11_0204.md#t-144-nowplaying-4px-겹침) |
| T-145 | _components.css 모듈 가이드 | 미구현 | — | `_comp_ui.css` · `_comp_form.css` · `pio_gzip_0204.py`(CSS 청크 묶음) | [절차](TEST_MANUAL_L9_L11_0204.md#t-145-_componentscss-모듈-가이드) |
| T-146 | i18n gate 정책 확인 | 미구현 | — | `check_i18n.py` · `pio_gzip_0204.py` | [절차](TEST_MANUAL_L9_L11_0204.md#t-146-i18n-gate-정책-확인) |
| T-147 | AISheet 웨이크워드 프라이버시 | 미구현 | — | `999b.ai-sheet.js` · `146.ai.voice.js` | [절차](TEST_MANUAL_L9_L11_0204.md#t-147-aisheet-웨이크워드-프라이버시) |
| T-148 | addWindProfile unwrap 누락 | 미구현 | — | `998.offline_0204.js` · `040.api.js` | [절차](TEST_MANUAL_L9_L11_0204.md#t-148-addwindprofile-unwrap-누락) |
| T-149 | [UI-5 ADR-9] 모바일 하단 뷰포트 레이아웃 스택 및 FAB/Toast 동적 부상 검증 | 미구현 | — | `999a.nowplaying.js` · `_variables.css` · `999b.ai-sheet.js` | [절차](TEST_MANUAL_L9_L11_0204.md#t-149-ui-5-adr-9-모바일-하단-뷰포트-레이아웃-스택-및-fabtoast-동적-부상-검증) |
| T-150 | [UI-6] 메인 콘텐츠 스크롤 하단 여백 연동 및 UI 가림 해소 검증 | 미구현 | — | `_layout.css` · `_variables.css` · `999a.nowplaying.js`(`has-nowplaying` 클래스) | [절차](TEST_MANUAL_L9_L11_0204.md#t-150-ui-6-메인-콘텐츠-스크롤-하단-여백-연동-및-ui-가림-해소-검증) |
| T-151 | [UI-7] 바람 스타일 5종 탭 44px 모바일 터치 접근성 및 래핑 검증 | 미구현 | — | `_renderStyleSelector()` · `200.page.dashboard.js` · `_comp_form.css` | [절차](TEST_MANUAL_L9_L11_0204.md#t-151-ui-7-바람-스타일-5종-탭-44px-모바일-터치-접근성-및-래핑-검증) |
| T-152 | [UI-8] Now Playing Bar 상세 확장 모달 및 Studio Override 원복 액션 검증 | 미구현 | — | `showNowPlayingDetailsModal()` · `999a.nowplaying.js` · `291.studio.js` | [절차](TEST_MANUAL_L9_L11_0204.md#t-152-ui-8-now-playing-bar-상세-확장-모달-및-studio-override-원복-액션-검증) |
| T-153 | Dashboard 3탭 전환 및 퀵 타이머 검증 | 미구현 | — | `_switchDashTab()` · `_onQuickTimer()` · `200.page.dashboard.js` | [절차](TEST_MANUAL_L9_L11_0204.md#t-153-dashboard-3탭-전환-및-퀵-타이머-검증) |
| T-154 | Comfort 자동 모드 백엔드 주기 평가 및 AutoOff 가드 검증 | 미구현 | — | `CL_CT10_ControlManager::tickAutoComfort()` · `CL_W10_WebAPI::routeComfort()` · `/api/v001/comfort/auto` | [절차](TEST_MANUAL_L9_L11_0204.md#t-154-comfort-자동-모드-백엔드-주기-평가-및-autooff-가드-검증) |
| T-154-FE | Comfort 자동 모드 UI 5상태 매트릭스 및 Now Playing 배지 표출 검증 | 미구현 | — | `_renderAutoComfortStatus()` · `200.page.dashboard.js` · `999a.nowplaying.js` | [절차](TEST_MANUAL_L9_L11_0204.md#t-154-fe-comfort-자동-모드-ui-5상태-매트릭스-및-now-playing-배지-표출-검증) |
| T-155 | 하드웨어 백엔드 타이머 신뢰성 및 브라우저 종료 후 단독 만료 검증 | 미구현 | — | `CL_CT10_ControlManager::tickLoop()` · `/api/v001/control/timer` | [절차](TEST_MANUAL_L9_L11_0204.md#t-155-하드웨어-백엔드-타이머-신뢰성-및-브라우저-종료-후-단독-만료-검증) |
| T-156 | 웹 UI/UX 인터랙션 고도화 및 컴포넌트 렌더링 무결성 검증 | 미구현 | — | `260.page.monitor.js` · `_studio.css` · `290.page.ai.js` | [절차](TEST_MANUAL_L9_L11_0204.md#t-156-웹-uiux-인터랙션-고도화-및-컴포넌트-렌더링-무결성-검증) |
| T-158 | ENV_PAUSED 진입/해제 (PIR) | 자동 | `e2e_phase2.py::test_t158_pir_pause_resume` | `CL_CT10_ControlManager::checkTriggers()` · `CL_CT10_ControlManager::feedPIR()` | — |
| T-159 | TempLow PAUSE 히스테리시스 | 미구현 | — | `CL_CT10_ControlManager::evalLowPauseHysteresis()` · `CL_CT10_ControlManager::checkTriggers()` | [절차](TEST_MANUAL_L9_L11_0204.md#t-159-templow-pause-히스테리시스) |
| T-160 | TempLow STOP 래치 | 미구현 | — | `CL_CT10_ControlManager::checkTriggers()` · `CL_CT10_ControlManager::ackEventState()` · `/api/v001/control/ack` | [절차](TEST_MANUAL_L9_L11_0204.md#t-160-templow-stop-래치) |
| T-161 | DiLow PAUSE | 미구현 | — | `CL_CT10_ControlManager::evalLowPauseHysteresis()` · `CL_CT10_ControlManager::getDiscomfortIndex()` | [절차](TEST_MANUAL_L9_L11_0204.md#t-161-dilow-pause) |
| T-162 | DiLow STOP 래치 | 미구현 | — | `CL_CT10_ControlManager::checkTriggers()` · `CL_CT10_ControlManager::ackEventState()` · `/api/v001/control/ack` | [절차](TEST_MANUAL_L9_L11_0204.md#t-162-dilow-stop-래치) |
| T-163 | `AUTO_FULL` 세션 + 5분 재평가 | 자동 | `e2e_phase2.py::test_t163_auto_full` | `CL_CT10_ControlManager::startAutoFullManual()` · `CL_CT10_ControlManager::tickAutoComfort()` | [보충](TEST_MANUAL_L9_L11_0204.md#t-163-auto_full-세션--5분-재평가) |
| T-164 | `AUTO_SELECT` (PRESET base) | 자동 | `e2e_phase2.py::test_t164_auto_select_preset` | `CL_CT10_ControlManager::startAutoSelectManual()` · `CL_CT10_ControlManager::tickAutoComfort()` | [보충](TEST_MANUAL_L9_L11_0204.md#t-164-auto_select-preset-base) |
| T-165 | `AUTO_SELECT` (PLAYLIST base) | 자동 | `e2e_phase2.py::test_t165_auto_select_playlist` | `CL_CT10_ControlManager::startAutoSelectManual()` · `CL_CT10_ControlManager::tickAutoComfort()` | [보충](TEST_MANUAL_L9_L11_0204.md#t-165-auto_select-playlist-base) |
| T-166 | AUTO 중 사용자 개입 | 자동 | `e2e_phase2.py::test_t166_auto_manual_override` | `CL_CT10_ControlManager::markUserManualChange()` | [보충](TEST_MANUAL_L9_L11_0204.md#t-166-auto-중-사용자-개입) |
| T-167 | PIR 시작 직후 유예 (`graceActive`) & 수동 재개 1시간 유예 | 자동 | `e2e_phase2.py::test_t167_pir_grace_and_resume_bypass` | `CL_CT10_ControlManager::checkTriggers()` · `CL_CT10_ControlManager::resumeSession()` | [보충](TEST_MANUAL_L9_L11_0204.md#t-167-pir-시작-직후-유예-graceactive--수동-재개-1시간-유예) |
| T-168 | PATCH /api/v001/session/rule 실시간 규칙 갱신 | 자동 | `e2e_phase2.py::test_t168_patch_session_rule` | `CL_CT10_ControlManager::updateActiveSessionRule()` | — |
| T-169 | PRESET + level 2 → 1주기 후 스타일 = 추천, 프리셋 유지 | 자동 | `e2e_phase2.py::test_t169_preset_level2` | `CL_CT10_ControlManager::tickRuleComfort()` · `CL_CT10_ControlManager::applyRuleComfortStyle()` | — |
| T-170 | PRESET + level 1 → 스타일 불변, HINT | 자동 | `e2e_phase2.py::test_t170_preset_level1` | `CL_CT10_ControlManager::tickRuleComfort()` | — |
| T-171 | level 2 중 /simulation 스타일 변경 → paused, 1주기 후 개입 없음 | 자동 | `e2e_phase2.py::test_t171_manual_pause` | `CL_CT10_ControlManager::markUserManualChange()` · `CL_CT10_ControlManager::tickRuleComfort()` | — |
| T-172 | intervalMin=1 → periodMin 5, nextEvalSec 240~300 | 자동 | `e2e_phase2.py::test_t172_period_floor` | `CL_CT10_ControlManager::getRuleComfortPeriodMs()` | — |
| T-173 | level 0 / enabled false / FIXED → active false | 자동 | `e2e_phase2.py::test_t173_inactive_targets` | `CL_CT10_ControlManager::isRuleComfortActive()` | — |
| T-174 | PLAYLIST(프로필 1: OCEAN/SLEEP) + level 2 → 오버라이드 없이 스타일 조정, 스텝 유지 | 자동 | `e2e_phase2.py::test_t174_playlist_level2` | `CL_CT10_ControlManager::tickRuleComfort()` · `CL_CT10_ControlManager::applyRuleComfortStyle()` | — |
| T-175 | ruleComfortPaused 재시작 → 규칙 승계 + paused | 자동 | `e2e_phase2.py::test_t175_restart_keep_rule` | `CL_CT10_ControlManager::startSession()` | — |
| T-176 | AUTO_SELECT 중 /simulation 스타일 변경 → trigger 1, type 5 유지, 스타일 유지 | 자동 | `e2e_phase2.py::test_t176_auto_select_manual` | `CL_CT10_ControlManager::markUserManualChange()` · `CL_CT10_ControlManager::tickAutoComfort()` | — |
| T-177 | AUTO_FULL 중 세기만 변경 → trigger 4 유지 | 자동 | `e2e_phase2.py::test_t177_intensity_not_manual` | `CL_CT10_ControlManager::patchSimFromJson()` · `CL_CT10_ControlManager::markUserManualChange()` | — |
| T-178 | 부하 전후 /diag stack_hwm (async_tcp 최소 여유) 판정 | 자동 | `e2e_stage8_4.py::test_stack_hwm` | `CL_W10_WebAPI::routeDiag()` | — |
| T-179 | 프로필 단계 진행·휴식 단계·단계 표시 — 1분 PRESET → REST → FIXED | 자동 | `e2e_phase2.py::test_t179_step_progress` | `CL_CT10_ControlManager::tickSegmentSequence()` · `CL_CT10_ControlManager::tickUserProfile()` | — |
| T-180 | 반복 없는 프로필 완료 → 세션 종료·IDLE | 자동 | `e2e_phase2.py::test_t180_profile_complete` | `CL_CT10_ControlManager::tickUserProfile()` · `CL_CT10_ControlManager::stopSession()` | — |
| T-181 | 예약 구간 안 플레이리스트 정지 → 그 구간 쉼(자동 쾌적도 켜지지 않음) → 다음 예약 실행 | 자동 | `e2e_phase2.py::test_t181_schedule_hold` | `CL_CT10_ControlManager::decideRunSource()` · `CL_CT10_ControlManager::stopSession()` · `CL_CT10_ControlManager::tickAutoComfort()` | — |
| T-182 | 규칙 타이머 정지 + 확인 → 쉼 → '예약으로 돌아가기' 즉시 재개, 플레이리스트 실행 중 돌아가기 | 자동 | `e2e_phase2.py::test_t182_release_to_schedule` | `CL_CT10_ControlManager::onTriggerStop()` · `CL_CT10_ControlManager::releaseToSchedule()` · `CL_CT10_ControlManager::ackEventState()` | — |
| T-183 | 프로필 상한까지 추가·초과 거절 | 자동 | `e2e_phase2.py::test_t183_profile_cap` | `CL_C10_ConfigManager::addUserProfilesFromJson()` | — |
| T-184 | 프리셋 순번 0 수정 200, 예약 순번 0 거절 유지, 기본 프리셋 삭제 거절 | 자동 | `e2e_phase2.py::test_t184_preset_index0` | `CL_W10_WebAPI::routeWindProfileID()` · `CL_W10_WebAPI::routeSchedulesID()` | — |
| T-185 | 예약·프로필 추가 응답 id = 새 항목의 실제 ID(schId·profileId) | 자동 | `e2e_phase2.py::test_t185_create_id` | `CL_W10_WebAPI::routeSchedules()` · `CL_W10_WebAPI::routeUserProfiles()` | — |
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
