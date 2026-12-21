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
├── tool_config_0204.jsonc       # 도구 공통 설정 SSOT (경로·포트·타임아웃·예산 모드·.tmp 보존)
├── package.json / package-lock.json  # Node 의존성 고정 (esbuild·playwright) → `npm ci`, node_modules/ 는 gitignore
├── lib/                         # 2개 이상 도구가 공유하는 import 전용 모듈
├── test_unit/                   # 장치·브라우저 불필요한 정적·단위 검사 + 통합 러너
├── test_e2e/                    # 로컬 브라우저 UI E2E (Playwright)
├── test_device/                 # 실기 ESP32 대상 REST/WS E2E (장치 필요, CI 자동 실행 안 함)
└── .tmp/                        # 실행 산출물 (gitignore) — 로그·스크린샷
```

> **사전 준비**: Python 3.11+, Node.js 20+ 후 `cd src/v0204/tools && npm ci && npx playwright install chromium`.
> 0204_017 P5에서 Mock API 확장(세션 FSM·fault·reset)과 `--online` E2E가 추가될 예정입니다.
> 설계: [0204_017_11_design_001.md](../impl_plan/0204_017/0204_017_11_design_001.md)

---

## 📋 도구 카탈로그

| 파일 | 역할 | 진입점 | 주요 연동 대상 |
|---|---|:---:|---|
| [`pio_gzip_0204.py`](pio_gzip_0204.py) | FE 번들링 + esbuild Minify(dist만) + 결정적 Gzip(L9, mtime=0) + `?v=` 내용 해시 + 예산 판정 + LittleFS 스테이징 + 오프라인 ZIP (`pre:` PlatformIO 훅 겸용). 옵션 `--strict-minify`·`--no-minify`·`--offline-only`·`--budget-mode` | ✅ | `fe/src/`, `fe/dist/`, `dist/`, `check_i18n.py`, `validate_contracts.py`, `lib/fe_minify_0204.cjs` |
| [`check_i18n.py`](check_i18n.py) | JS/HTML `i18n` 키 누락 및 `ko`/`en` DICT 대칭성 검증 (CI Gate) | ✅ | `fe/src/html_v0204/js/core/020.i18n.js` |
| [`validate_contracts.py`](validate_contracts.py) | 계약 문서(SPEC) ↔ C++ 헤더 ↔ JS/JSON 3자 SSOT 정합성 검증 | ✅ | `docs/contracts/SPEC_0204.md`, `fw/`, `fe/src/` |
| [`commit_contracts_0204.py`](commit_contracts_0204.py) | 필수 계약 문서 검증 및 일괄 Git 커밋 (CI Gate 겸용) | ✅ | `docs/contracts/*.md` |
| [`enhance_index_links_0204.py`](enhance_index_links_0204.py) | 계약 문서 목차(TOC) 앵커 링크 검증 및 인덱스 보강 | ✅ | `docs/contracts/*.md` |
| [`tool_config_0204.jsonc`](tool_config_0204.jsonc) | 도구 공통 설정 SSOT — 우선순위 `CLI > ENV(V0204_*) > 본 파일 > 기본값` | — (설정) | `tool_common_0204.{py,cjs}` |
| [`lib/tool_common_0204.py`](lib/tool_common_0204.py) / [`.cjs`](lib/tool_common_0204.cjs) | 설정 로더(JSONC), 빈 포트 할당, `.tmp/run_<ts>_<kind>/` 생성·`latest_<kind>/` 미러링 (Python/Node 동등) | — (import) | `run_unit`, `pio_gzip`, `mock_api`, E2E |
| [`lib/fe_minify_0204.cjs`](lib/fe_minify_0204.cjs) | esbuild transform Minify (공백·구문만, 식별자 유지, treeShaking off). 종료코드 0 성공 / 1 변환 오류 / 2 사용법 / 3 esbuild 미설치 | — (`pio_gzip` 하위 호출) | `pio_gzip_0204.py` |
| [`lib/fe_budget_0204.py`](lib/fe_budget_0204.py) | FE 번들 gz 바이트 예산 판정 (`warn`/`strict`, 현행 `strict`, 상한 SSOT `BUDGET_0204.md §8.5.1`) | — (import, `__main__` 자가 진단) | `pio_gzip_0204.py`, `run_unit_0204.py` |
| [`test_unit/run_unit_0204.py`](test_unit/run_unit_0204.py) | **통합 정적 게이트 러너**: i18n · contracts · js-src · js-dist · secrets · budget | ✅ | 아래 `check_*`, `fe_budget_0204` |
| [`test_unit/check_js_syntax_0204.py`](test_unit/check_js_syntax_0204.py) | 원본 `js/**/*.js` / 배포본 `*.js.gz` `node --check` (Node 필수) | ✅ | `fe/src/html_v0204/js`, `fe/dist/html_v0204` |
| [`test_unit/check_offline_secrets_0204.py`](test_unit/check_offline_secrets_0204.py) | 배포·오프라인 자산 민감 키 실값·API Key 패턴 검사 (값 마스킹, `--staged` pre-commit 지원) | ✅ | `998.offline_data`, `fe/src/json`, `fe/dist/**` |
| [`test_e2e/e2e_ui_browser_check_0204.cjs`](test_e2e/e2e_ui_browser_check_0204.cjs) | PC·안드로이드 브라우저 UI/UX 자동 점검 (Playwright, 24항목) | ✅ | `fe/src/html_v0204`, `fe/src/json` |
| [`test_e2e/mock_api_0204.py`](test_e2e/mock_api_0204.py) | Mock REST/WS 서버 (P3 코어): 정적(원본/`--dist`) + 설정류 GET(`fe/src/json` SSOT) + 런타임 GET(fixture) + `/ws/*` + 미구현 경로 기록 | ✅ (상주) | `fixtures/mock_defaults_0204.json` |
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
python src/v0204/tools/pio_gzip_0204.py --budget-mode warn    # 예산 초과를 경고로만 (기본은 tool_config 의 strict)
python src/v0204/tools/pio_gzip_0204.py --strict-minify  # Minify 폴백 금지 (CI, ENV V0204_STRICT_MINIFY=1)
python src/v0204/tools/pio_gzip_0204.py --no-minify      # Minify 생략 긴급 우회 (ENV V0204_NO_MINIFY=1)
python src/v0204/tools/pio_gzip_0204.py --offline-only   # JSON → 998.offline_data_0204.js 주입만
```
- 원본 트리 번들(`fe/src/html_v0204/<청크>`)은 concat 원문, 배포본 `.gz`만 esbuild Minify 결과입니다. `node`/esbuild가 없거나 변환 오류가 나면 해당 청크만 원문으로 gzip하고 `[WARN]`을 남기며, 그 실행의 예산 판정은 `warn`으로 강등됩니다.
- 모든 `.gz`는 결정적 gzip(mtime=0)이고 `index.html`의 `?v=`는 번들 5종 내용 SHA-256 10자리이므로, 입력이 같으면 `fe/dist` 바이트가 같습니다(CI `DIST_FRESH`).
- 스테이징 말미에 번들 예산을 판정합니다(현행 `strict`, 상한 BUDGET §8.5.1). 오프라인 ZIP은 `dist/`에 최신 5개만 보존하고, ZIP 안의 `cfg_system_0204.json`(`geminiApiKey`)·`cfg_wifi_0204.json`(`pass`)은 비밀값을 마스킹해 기록합니다.
- **비밀값 주입 (`buildfs`/`uploadfs` 한정)**: `src/v0204/.env/.gemini_key`, `src/v0204/.env/.wifi_secrets.json`(형식: [`.wifi_secrets.json.example`](../.env/.wifi_secrets.json.example))을 스테이징 사본에만 주입하고 빌드 후 원본으로 복원합니다. 원본 JSON에는 비밀값을 넣지 않습니다.
- `platformio.ini`의 `extra_scripts = pre:src/v0204/tools/pio_gzip_0204.py`로 등록되어 `pio run --target buildfs` / `uploadfs` 실행 시 자동 호출됩니다.

### 2. CI / 품질 검증 게이트
```bash
python src/v0204/tools/check_i18n.py --strict                 # i18n 키 완전성·ko/en 대칭
python src/v0204/tools/validate_contracts.py --strict         # SSOT 3자 정합성
python src/v0204/tools/commit_contracts_0204.py --dry-run --strict   # 계약 문서 무결성
```

### 2-1. 통합 정적 게이트 (`test_unit/`)
```bash
python src/v0204/tools/test_unit/run_unit_0204.py                       # 전체 6단계
python src/v0204/tools/test_unit/run_unit_0204.py --only i18n,js-src    # 일부만
python src/v0204/tools/test_unit/run_unit_0204.py --skip js-dist --budget-mode strict
python src/v0204/tools/test_unit/run_unit_0204.py --changed [origin/main]   # 변경 파일 기반 선택 실행 (로컬 전용)
python src/v0204/tools/lib/fe_budget_0204.py [--mode strict] [--json]    # 예산만 단독 판정
```
- 앞 단계가 실패해도 나머지를 계속 실행하고 요약(단계별 PASS/FAIL·소요 ms)을 출력합니다. 종료 코드 0 전체 PASS / 1 일부 FAIL / 2 사용법 오류.
- 스테이징은 하지 않습니다. `js-dist`·`budget`은 현재 `fe/dist` 기준이며 원본이 더 새로우면 경고합니다.
- 로그: `src/v0204/tools/.tmp/latest_unit/<step>.log`, `summary.json`
- 예산 모드 우선순위: `--budget-mode` > ENV `V0204_BUDGET_MODE` > `tool_config_0204.jsonc` `budget.mode` > `warn`
- `--changed` 매핑: FE 원본 → i18n·js-src·secrets(+`000.const`/`010.config`/`fe/src/json` → contracts), `fe/dist` → js-dist·budget·secrets, 계약 문서·`fw/**/*.h` → contracts, `tools/` 또는 매핑 불명 → 전체 실행. CI에서는 사용하지 않습니다.

### 3. 계약 문서 관리 (`docs/contracts/`)
```bash
python src/v0204/tools/commit_contracts_0204.py -m "docs(contracts): 계약 문서 갱신"
python src/v0204/tools/enhance_index_links_0204.py --verify   # TEST_PLAN 등 앵커 검증
```
- TEST_PLAN 인덱스·분할 파일(`TEST_PLAN_L*_0204.md`)은 **직접 편집** 후 위 `--verify`로 검증합니다.

### 4. 브라우저 UI E2E (`test_e2e/`)
```bash
# 원본 모드: fe/src 정적 서빙 + index.html?offline=1 (오프라인 어댑터) — 24항목
node src/v0204/tools/test_e2e/e2e_ui_browser_check_0204.cjs [--port N] [--headless|--no-headless] [--report-dir DIR]

# 배포본 모드: Mock API --dist(fe/dist 전용, 원본 폴백 없음) + index.html?prod(온라인 경로) — 24 + 배포본 4항목
node src/v0204/tools/test_e2e/e2e_ui_browser_check_0204.cjs --dist

# Windows 래퍼
src\v0204\tools\test_e2e\run_ui_check_0204.bat [--dist]
.\src\v0204\tools\test_e2e\run_ui_check_0204.ps1 [-Dist] [-Port N] [-Headless]

# Mock API 단독 기동 (브라우저로 직접 확인 시: <URL>/index.html?prod)
python src/v0204/tools/test_e2e/mock_api_0204.py [--dist] [--port 0] [--verbose]
```
- 포트를 지정하지 않으면 OS가 빈 포트를 할당합니다(병렬 실행 충돌 없음).
- 배포본 전용 점검: 번들 5종 gzip 서빙, HTTP 4xx/5xx 0건, 미구현 Mock API 호출 0건(`GET /api/mock/unmocked`), 오프라인 어댑터 비활성.
- **사전 조건**: Node.js + Playwright Chromium (`npm i -g playwright` → `npx playwright install chromium`)
- **점검 항목 (24건)**
  1. 데스크톱 (1280x800): ADR-10 영구 사이드바 2열 그리드, 햄버거·하단 내비 숨김, 대시보드 3탭([제어]/[환경]/[프리셋]) 렌더링·클릭, Comfort 자동 모드 스위치, 프리셋 그리드, ⏱️ 퀵 타이머·Now Playing Bar, 콘솔 에러 0건
  2. 모바일 (Pixel 7, 412x915): 반응형 뷰포트, 하단 내비 고정, 사이드바 오프스크린·드로어 개폐, 3탭 원터치 전환, 하단 탭 라우팅, 콘솔 에러 0건
- **산출물**: `src/v0204/tools/.tmp/run_<ts>_e2e_{src|dist}/` → `latest_e2e_{src|dist}/` (스크린샷 2종, gitignore, kind별 최근 10회 보존)

### 5. 실기 장치 E2E (`test_device/`, 장치 연결 시)
```bash
python src/v0204/tools/test_device/e2e_stage8_4.py <ESP32_IP>   # T-114~T-120 Stage 8 AI 회귀
python src/v0204/tools/test_device/e2e_phase2.py <ESP32_IP>     # T-158~T-168 Phase 2 L12 회귀
```

---

## 🔗 관련 문서 및 설정
- 프로젝트 공통 가이드: [AGENTS.md](../../../AGENTS.md)
- PlatformIO 빌드 설정: [platformio.ini](../../../platformio.ini)
- CI 워크플로우: [agent-guards.yml](../../../.github/workflows/agent-guards.yml), [ci_1_build_009.yml](../../../.github/workflows/ci_1_build_009.yml), [ci_4_ui_e2e_001.yml](../../../.github/workflows/ci_4_ui_e2e_001.yml) (PR: 정적 게이트 + 원본/배포본 UI E2E)
- 회귀 계획: [TEST_PLAN_0204.md](../docs/contracts/TEST_PLAN_0204.md)
