# 🛠️ SmartNatureWind v0204 — 빌드·검증·테스트 도구 (`src/v0204/tools/`)

`src/v0204` 프론트엔드 번들링, i18n/SSOT 계약 검증, 계약 문서 관리, 브라우저 UI E2E 및 실기 장치 E2E를 담당하는 도구 모음입니다.
(구 `src/v0204/test/` 폴더는 0204_017 P1에서 본 폴더로 통폐합되었습니다.)

---

## 📁 폴더 구조

```text
src/v0204/tools/
├── README.md                    # 본 문서 (도구 카탈로그 + 사용법)
├── pio_gzip_0204.py             # 공개 진입점 (루트 = AGENTS.md·CI·platformio.ini가 직접 호출)
├── check_i18n.py                #   〃
├── validate_contracts.py        #   〃
├── commit_contracts_0204.py     #   〃
├── enhance_index_links_0204.py  #   〃
├── test_e2e/                    # 로컬 브라우저 UI E2E (Playwright)
├── test_device/                 # 실기 ESP32 대상 REST/WS E2E (장치 필요, CI 자동 실행 안 함)
└── .tmp/                        # 실행 산출물 (gitignore) — 로그·스크린샷
```

> 0204_017 후속 단계에서 `lib/`(공통 모듈), `test_unit/`(통합 단위 러너), `tool_config_0204.jsonc`, `package.json`이 추가될 예정입니다.
> 설계: [0204_017_11_design_001.md](../impl_plan/0204_017/0204_017_11_design_001.md)

---

## 📋 도구 카탈로그

| 파일 | 역할 | 진입점 | 주요 연동 대상 |
|---|---|:---:|---|
| [`pio_gzip_0204.py`](pio_gzip_0204.py) | FE 번들링 + Gzip(L9) + LittleFS 스테이징 + 오프라인 ZIP (`pre:` PlatformIO 훅 겸용) | ✅ | `fe/src/`, `fe/dist/`, `dist/`, `check_i18n.py`, `validate_contracts.py` |
| [`check_i18n.py`](check_i18n.py) | JS/HTML `i18n` 키 누락 및 `ko`/`en` DICT 대칭성 검증 (CI Gate) | ✅ | `fe/src/html_v0204/js/core/020.i18n.js` |
| [`validate_contracts.py`](validate_contracts.py) | 계약 문서(SPEC) ↔ C++ 헤더 ↔ JS/JSON 3자 SSOT 정합성 검증 | ✅ | `docs/contracts/SPEC_0204.md`, `fw/`, `fe/src/` |
| [`commit_contracts_0204.py`](commit_contracts_0204.py) | 필수 계약 문서 검증 및 일괄 Git 커밋 (CI Gate 겸용) | ✅ | `docs/contracts/*.md` |
| [`enhance_index_links_0204.py`](enhance_index_links_0204.py) | 계약 문서 목차(TOC) 앵커 링크 검증 및 인덱스 보강 | ✅ | `docs/contracts/*.md` |
| [`test_e2e/e2e_ui_browser_check_0204.cjs`](test_e2e/e2e_ui_browser_check_0204.cjs) | PC·안드로이드 브라우저 UI/UX 자동 점검 (Playwright, 24항목) | ✅ | `fe/src/html_v0204`, `fe/src/json` |
| [`test_e2e/capture_manual_screenshots_0204.cjs`](test_e2e/capture_manual_screenshots_0204.cjs) | 사용자 매뉴얼용 화면 캡처 | ✅ | `docs/manual/images/` |
| [`test_e2e/run_ui_check_0204.ps1`](test_e2e/run_ui_check_0204.ps1) / [`.bat`](test_e2e/run_ui_check_0204.bat) | UI E2E Windows 래퍼 | ✅ | `e2e_ui_browser_check_0204.cjs` |
| [`test_device/e2e_stage8_4.py`](test_device/e2e_stage8_4.py) | 실기 Stage 8 AI REST/WS 회귀 (T-114~T-120) | ✅ | 장치 IP |
| [`test_device/e2e_phase2.py`](test_device/e2e_phase2.py) | 실기 Phase 2 L12 회귀 (T-158~T-168) | ✅ | 장치 IP |

**레거시 명칭 예외 (4종)**: `check_i18n.py`, `validate_contracts.py`, `e2e_stage8_4.py`, `e2e_phase2.py` — 외부 참조(TEST_PLAN·CI·스킬) 보호를 위해 `_0204` 접미사 규칙의 예외로 유지합니다. 신규 파일은 `<역할접두>_<대상>_0204.<ext>` 규칙을 따릅니다.

**폐기 도구 (0204_017 P1)**: `split_test_plan_0204.py`(분할 완료 후 실행 불가한 1회성 도구), `lm_spec_gen.py`(사용 중단) — Git 이력으로 복원 가능.

---

## 🚀 주요 실행 명령

> 프로젝트 루트(`SmartNatureWind_v002/`)에서 실행하는 것을 기준으로 합니다.

### 1. 프론트엔드 번들링 & 배포 스테이징
```bash
# 전체 파이프라인 (SSOT 검증 + i18n 검증 + JS/CSS 번들 + Gzip + JSON 복사 + 오프라인 ZIP)
python src/v0204/tools/pio_gzip_0204.py

# 주요 옵션
python src/v0204/tools/pio_gzip_0204.py --no-zip         # 스테이징만 수행 (ZIP 생략)
python src/v0204/tools/pio_gzip_0204.py --no-gz          # ZIP에서 .gz 제외
python src/v0204/tools/pio_gzip_0204.py --zip-only       # 스테이징 스킵, ZIP만 생성
python src/v0204/tools/pio_gzip_0204.py --no-i18n-check  # i18n 게이트 긴급 스킵
```
- `platformio.ini`의 `extra_scripts = pre:src/v0204/tools/pio_gzip_0204.py`로 등록되어 `pio run --target buildfs` / `uploadfs` 실행 시 자동 호출됩니다.

### 2. CI / 품질 검증 게이트
```bash
python src/v0204/tools/check_i18n.py --strict                 # i18n 키 완전성·ko/en 대칭
python src/v0204/tools/validate_contracts.py --strict         # SSOT 3자 정합성
python src/v0204/tools/commit_contracts_0204.py --dry-run --strict   # 계약 문서 무결성
```

### 3. 계약 문서 관리 (`docs/contracts/`)
```bash
python src/v0204/tools/commit_contracts_0204.py -m "docs(contracts): 계약 문서 갱신"
python src/v0204/tools/enhance_index_links_0204.py --verify   # TEST_PLAN 등 앵커 검증
```
- TEST_PLAN 인덱스·분할 파일(`TEST_PLAN_L*_0204.md`)은 **직접 편집** 후 위 `--verify`로 검증합니다.

### 4. 브라우저 UI E2E (`test_e2e/`)
```bash
# Node.js 직접 실행 (권장)
node src/v0204/tools/test_e2e/e2e_ui_browser_check_0204.cjs [--port 8899] [--headless]

# Windows 래퍼
src\v0204\tools\test_e2e\run_ui_check_0204.bat
.\src\v0204\tools\test_e2e\run_ui_check_0204.ps1 [-Port 8899] [-Headless]
```
- **사전 조건**: Node.js + Playwright Chromium (`npm i -g playwright` → `npx playwright install chromium`)
- **점검 항목 (24건)**
  1. 데스크톱 (1280x800): ADR-10 영구 사이드바 2열 그리드, 햄버거·하단 내비 숨김, 대시보드 3탭([제어]/[환경]/[프리셋]) 렌더링·클릭, Comfort 자동 모드 스위치, 프리셋 그리드, ⏱️ 퀵 타이머·Now Playing Bar, 콘솔 에러 0건
  2. 모바일 (Pixel 7, 412x915): 반응형 뷰포트, 하단 내비 고정, 사이드바 오프스크린·드로어 개폐, 3탭 원터치 전환, 하단 탭 라우팅, 콘솔 에러 0건
- **산출물**: `src/v0204/tools/.tmp/latest_e2e_src/screenshot_desktop.png`, `screenshot_mobile.png` (gitignore)

### 5. 실기 장치 E2E (`test_device/`, 장치 연결 시)
```bash
python src/v0204/tools/test_device/e2e_stage8_4.py <ESP32_IP>   # T-114~T-120 Stage 8 AI 회귀
python src/v0204/tools/test_device/e2e_phase2.py <ESP32_IP>     # T-158~T-168 Phase 2 L12 회귀
```

---

## 🔗 관련 문서 및 설정
- 프로젝트 공통 가이드: [AGENTS.md](../../../AGENTS.md)
- PlatformIO 빌드 설정: [platformio.ini](../../../platformio.ini)
- CI 워크플로우: [agent-guards.yml](../../../.github/workflows/agent-guards.yml), [ci_1_build_009.yml](../../../.github/workflows/ci_1_build_009.yml)
- 회귀 계획: [TEST_PLAN_0204.md](../docs/contracts/TEST_PLAN_0204.md)
