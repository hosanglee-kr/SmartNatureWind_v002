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

> **사전 준비**: Python 3.11+, Node.js 20+ 후 `cd src/v0204/tools && npm ci && npx playwright install chromium`. 변경 유형별 실행 순서는 [Runbook](#-runbook--변경-유형별-실행-순서)을 참고하세요.
> 설계: [0204_017_11_design_001.md](../impl_plan/0204_017/0204_017_11_design_001.md)

---

## 📋 도구 카탈로그

| 파일 | 역할 | 진입점 | 주요 연동 대상 |
|---|---|:---:|---|
| [`pio_gzip_0204.py`](pio_gzip_0204.py) | FE 번들링 + esbuild Minify(dist만) + 결정적 Gzip(L9, mtime=0) + `?v=` 내용 해시 + 예산 판정 + LittleFS 스테이징 + 오프라인 ZIP (`pre:` PlatformIO 훅 겸용). 옵션 `--strict-minify`·`--no-minify`·`--offline-only`·`--budget-mode` | ✅ | `fe/src/`, `fe/dist/`, `dist/`, `check_i18n.py`, `validate_contracts.py`, `lib/fe_minify_0204.cjs` |
| [`check_i18n.py`](check_i18n.py) | JS/HTML `i18n` 키 누락 및 `ko`/`en` DICT 대칭성 검증 (CI Gate) | ✅ | `fe/src/html_v0204/js/core/020.i18n.js` |
| [`validate_contracts.py`](validate_contracts.py) | 스펙 문서(SPEC) ↔ C++ 헤더 ↔ JS/JSON 3자 SSOT 정합성 검증 | ✅ | `docs/specification/SPEC_0204.md`, `fw/`, `fe/src/` |
| [`commit_contracts_0204.py`](commit_contracts_0204.py) | 필수 문서 존재·계약 문서 변경 시 `CHANGELOG` 동반 검증(pre-commit·CI Gate), `CHANGELOG` 행 추가(`--add-revision`) | ✅ | `docs/**/*.md`, `docs/CHANGELOG_0204.md` |
| [`enhance_index_links_0204.py`](enhance_index_links_0204.py) | 문서 목차(TOC) 앵커 링크 검증 및 인덱스 보강 | ✅ | `docs/**/*.md` |
| [`tool_config_0204.jsonc`](tool_config_0204.jsonc) | 도구 공통 설정 SSOT — 우선순위 `CLI > ENV(V0204_*) > 본 파일 > 기본값` | — (설정) | `tool_common_0204.{py,cjs}` |
| [`lib/tool_common_0204.py`](lib/tool_common_0204.py) / [`.cjs`](lib/tool_common_0204.cjs) | 설정 로더(JSONC), 빈 포트 할당, `.tmp/run_<ts>_<kind>/` 생성·`latest_<kind>/` 미러링 (Python/Node 동등) | — (import) | `run_unit`, `pio_gzip`, `mock_api`, E2E |
| [`lib/fe_minify_0204.cjs`](lib/fe_minify_0204.cjs) | esbuild transform Minify (공백·구문만, 식별자 유지, treeShaking off). 종료코드 0 성공 / 1 변환 오류 / 2 사용법 / 3 esbuild 미설치 | — (`pio_gzip` 하위 호출) | `pio_gzip_0204.py` |
| [`lib/fe_budget_0204.py`](lib/fe_budget_0204.py) | FE 번들 gz 바이트 예산 판정 (`warn`/`strict`, 현행 `strict`, 상한 SSOT `BUDGET_0204.md §8.5.1`) | — (import, `__main__` 자가 진단) | `pio_gzip_0204.py`, `run_unit_0204.py` |
| [`test_unit/run_unit_0204.py`](test_unit/run_unit_0204.py) | **통합 정적 게이트 러너**: i18n · contracts · js-src · js-dist · secrets · budget · mock-reset · docfmt · catalog · hdrchk (10단계) | ✅ | 아래 `check_*`, `fe_budget_0204`, `tools/test_catalog.py` |
| [`test_unit/check_doc_format_0204.py`](test_unit/check_doc_format_0204.py) | 문서 형식 검사(DOCFMT): 머리말·메타 표·제목 단계·시점 태그·`대상 코드` 줄·크기 상한·README ↔ AGENTS.md 목록 (`--paths`·`--all`·`--self-test`) | ✅ | `docs/**/*.md`(`DOCFMT_TARGETS`), `AGENTS.md` |
| [`test_unit/check_src_header_0204.py`](test_unit/check_src_header_0204.py) | 소스 머리 주석 검사(HDRCHK, DS-13): 필드 순서·`관련 문서` 절 해석·이력 태그 금지, `--diff-base REF`로 주석 외 변경 0 확인 | ✅ | `fw/**`, `fe/src/**`, `tools/**` |
| [`test_unit/check_mock_reset_0204.py`](test_unit/check_mock_reset_0204.py) | Mock API reset 무결성: 세션·설정·fault 변경 후 `POST /api/mock/reset` → 초기 스냅샷 Deep Equal (휘발 필드 제외). **127.0.0.1 loopback으로 Mock을 기동하는 유일한 `test_unit/` 예외** | ✅ | `test_e2e/mock_api_0204.py`, `fixtures/mock_volatile_fields_0204.json` |
| [`test_unit/check_js_syntax_0204.py`](test_unit/check_js_syntax_0204.py) | 원본 `js/**/*.js` / 배포본 `*.js.gz` `node --check` (Node 필수) | ✅ | `fe/src/html_v0204/js`, `fe/dist/html_v0204` |
| [`test_unit/check_offline_secrets_0204.py`](test_unit/check_offline_secrets_0204.py) | 배포·오프라인 자산 민감 키 실값·API Key 패턴 검사 (값 마스킹, `--staged` pre-commit 지원) | ✅ | `998.offline_data`, `fe/src/json`, `fe/dist/**` |
| [`test_e2e/e2e_ui_browser_check_0204.cjs`](test_e2e/e2e_ui_browser_check_0204.cjs) | PC·안드로이드 브라우저 UI/UX 자동 점검 (Playwright): 원본 24 / `--dist` 28 / `--online` 9항목 | ✅ | `fe/src/html_v0204`, `fe/dist`, `mock_api_0204.py` |
| [`test_e2e/mock_api_0204.py`](test_e2e/mock_api_0204.py) | Mock REST/WS 서버: 정적(원본/`--dist`) + 설정류 GET(`fe/src/json` SSOT, 메모리 상태) + 런타임 GET(fixture) + **세션 FSM POST**(펌웨어 응답 규약, 비허용 전이 400) + `system` 패치·`config/save` + `/ws/*`(state 전이 브로드캐스트) + `/api/mock/{reset,fault,unmocked}` | ✅ (상주) | `fixtures/mock_defaults_0204.json` |
| [`test_e2e/fixtures/`](test_e2e/fixtures/) | `mock_defaults_0204.json`(런타임 GET 응답) · `mock_volatile_fields_0204.json`(reset 비교 제외 필드) · `online_unmocked_allow_0204.json`(`--online` 미구현 라우트 허용 목록, 현행 빈 목록) | — (데이터) | Mock·E2E·`check_mock_reset` |
| [`test_e2e/capture_manual_screenshots_0204.cjs`](test_e2e/capture_manual_screenshots_0204.cjs) | 사용자 매뉴얼용 화면 캡처 | ✅ | `docs/manual/images/` |
| [`test_e2e/run_ui_check_0204.ps1`](test_e2e/run_ui_check_0204.ps1) / [`.bat`](test_e2e/run_ui_check_0204.bat) | UI E2E Windows 래퍼 | ✅ | `e2e_ui_browser_check_0204.cjs` |
| [`test_device/e2e_stage8_4.py`](test_device/e2e_stage8_4.py) | 실기 Stage 8 AI REST/WS 회귀 (T-114~T-120), `--suite 015`(TC-05~07)·`stack`(T-178) | ✅ | 장치 IP |
| [`test_device/e2e_phase2.py`](test_device/e2e_phase2.py) | 실기 Phase 2 L12 회귀 (T-158~T-168) · 규칙 스마트 쾌적·AUTO 수동 전환 (T-169~T-177, `--suite 019`) | ✅ | 장치 IP |

**저장소 루트 `tools/`의 문서 도구** (모든 도구 출력 형식: `[도구] <등급> <코드> <파일>:<줄> — <문제> — <고치는 법>`, 오류가 있을 때만 exit 1)

| 파일 | 역할 | 규칙 코드 |
|---|---|---|
| [`tools/test_catalog.py`](../../../tools/test_catalog.py) | T-항목 카탈로그(TEST_PLAN §5) 생성·검사 — 시험 docstring `T-n: 제목` + TEST_MANUAL `### T-n` 절 → 구분(자동·수동·미구현)·위치 (`--check`·`--write`) | `C01` 최신 아님 · `C02` 시험 T-ID 정의 없음 · `C03` 제목 정의 중복 |
| [`tools/md_links.py`](../../../tools/md_links.py) | Markdown 링크 검사·재작성·옛 위치 조회 (`check [--baseline tools/md_links_baseline.json]`·`rewrite`·`where "<옛 위치>"`) | `L01` 파일 없음 · `L02` 앵커 없음 |
| `test_unit/check_doc_format_0204.py` | (위 표) | `F01`~`F11` 형식 · `S01`·`S02` 크기 경고 · `D01` 문장 중복 · `D02` README ↔ AGENTS.md §2 |
| `test_unit/check_src_header_0204.py` | (위 표) | `H01`~`H06`, `H09` |
| `commit_contracts_0204.py` | (위 표) | exit `0` 정상 · `1` 문서 누락·표 해석 실패 · `2` Git 오류 · `3` 계약 문서 변경에 `CHANGELOG` 행 없음 |

- `run_unit_0204.py`의 `docfmt`·`catalog`·`hdrchk` 단계가 위 검사를 묶어 실행하며, CI(`ci_4_ui_e2e_001.yml`)가 PR마다 `run_unit` 전체를 돌리므로 머리 주석이 없는 새 소스나 형식 위반 문서는 CI에서 실패합니다.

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
python src/v0204/tools/test_unit/run_unit_0204.py                       # 전체 10단계
python src/v0204/tools/test_unit/run_unit_0204.py --only docfmt,catalog,hdrchk,contracts   # 문서·머리 주석만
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

### 3. 스펙·계약·검증 문서 관리 (`docs/`)
```bash
python src/v0204/tools/commit_contracts_0204.py --add-revision "요약" --targets "API §4, STATE §2" --refs 0204_0xx --revision-only   # CHANGELOG 1행
python src/v0204/tools/commit_contracts_0204.py --dry-run --strict   # 계약 문서 변경에 CHANGELOG 동반 여부 (pre-commit·CI)
python tools/test_catalog.py --write                                 # T-항목 카탈로그 재생성
python tools/md_links.py check --baseline tools/md_links_baseline.json   # 기준선 밖 끊긴 링크 0
python tools/md_links.py where "SPEC §5.1.4"                        # 재편 전 위치 → 새 위치
python src/v0204/tools/enhance_index_links_0204.py --verify          # 목차 앵커 검증
```
- `--add-revision`: `CHANGELOG_0204.md` 이력 표 맨 위에 1행(날짜·세트 버전·대상 문서·절·요약·근거)을 추가합니다. 세트 버전 `CBD vX.Y`는 미지정 시 MINOR +1, `--rev-ver same`은 같은 버전(표기 정정), `--rev-ver "CBD v6.0"`은 직접 지정. 행 본문에 괄호 시점 태그(`(0204_0xx)`)를 쓰면 `DOCFMT F09`로 실패합니다.
- 문서별 개정 이력 표는 없습니다(옛 이력은 `docs/history/`). 절차 전체는 스킬 `contract-update`, 표준 양식은 `.agents/rules/contracts.md`.

### 4. 브라우저 UI E2E (`test_e2e/`)
```bash
# 원본 모드: fe/src 정적 서빙 + index.html?offline=1 (오프라인 어댑터) — 24항목
node src/v0204/tools/test_e2e/e2e_ui_browser_check_0204.cjs [--port N] [--headless|--no-headless] [--report-dir DIR]

# 배포본 모드: Mock API --dist(fe/dist 전용, 원본 폴백 없음) + index.html?prod(온라인 경로) — 24 + 배포본 4항목
node src/v0204/tools/test_e2e/e2e_ui_browser_check_0204.cjs --dist

# 온라인 모드: Mock API(세션 FSM·설정·fault·reset) + index.html?prod — 9항목 (--dist 병용 시 배포본 서빙)
node src/v0204/tools/test_e2e/e2e_ui_browser_check_0204.cjs --online [--dist]

# Windows 래퍼
src\v0204\tools\test_e2e\run_ui_check_0204.bat [--dist] [--online]
.\src\v0204\tools\test_e2e\run_ui_check_0204.ps1 [-Dist] [-Online] [-Port N] [-Headless]

# Mock API 단독 기동 (브라우저로 직접 확인 시: <URL>/index.html?prod)
python src/v0204/tools/test_e2e/mock_api_0204.py [--dist] [--port 0] [--verbose] [--exit-on-stdin-eof]
curl -X POST <URL>/api/mock/reset                                                     # 초기 상태 복원
curl -X POST <URL>/api/mock/fault -H "Content-Type: application/json" \
     -d '{"path":"/api/v001/session/pause","status":503,"count":1}'                  # 오류 주입 (400/401/403/404/409/500/503)
```
- **온라인 시나리오 (9건)**: O-1 초기 로드(REST·`/ws/state`) · O-2 세션 UI 조작 `ACTIVE→PAUSED→ACTIVE→COMPLETED` · O-2b 비허용 전이 400 · O-2c 상태 경합 회귀(늦게 도착한 `GET /state`가 WS 푸시를 덮어쓰지 않음, STATE §6.4.4) · O-3 설정 저장 후 새로고침 유지 · O-4 fault 409/503 → 오류 토스트·상태 불변·후속 조작 · O-5 reset → 복원·WS 브로드캐스트·UI 반영 · O-6 미구현 라우트 허용 목록 외 0건 · 콘솔 에러 0건(주입 오류 제외)
- Mock은 설정 변경을 **메모리에만** 반영하고 파일에 기록하지 않습니다. E2E·`check_mock_reset`은 `--exit-on-stdin-eof`로 기동해 부모가 강제 종료돼도 Mock이 스스로 종료합니다.
- 포트를 지정하지 않으면 OS가 빈 포트를 할당합니다(병렬 실행 충돌 없음).
- 배포본 전용 점검: 번들 5종 gzip 서빙, HTTP 4xx/5xx 0건, 미구현 Mock API 호출 0건(`GET /api/mock/unmocked`), 오프라인 어댑터 비활성.
- **사전 조건**: Node.js 20+ 후 `cd src/v0204/tools && npm ci && npx playwright install chromium`
- **점검 항목 (24건)**
  1. 데스크톱 (1280x800): ADR-10 영구 사이드바 2열 그리드, 햄버거·하단 내비 숨김, 대시보드 3탭([제어]/[환경]/[프리셋]) 렌더링·클릭, Comfort 자동 모드 스위치, 프리셋 그리드, ⏱️ 퀵 타이머·Now Playing Bar, 콘솔 에러 0건
  2. 모바일 (Pixel 7, 412x915): 반응형 뷰포트, 하단 내비 고정, 사이드바 오프스크린·드로어 개폐, 3탭 원터치 전환, 하단 탭 라우팅, 콘솔 에러 0건
- **산출물**: `src/v0204/tools/.tmp/run_<ts>_e2e_{src|dist|online}/` → `latest_e2e_{src|dist|online}/` (스크린샷, gitignore, kind별 최근 10회 보존)

### 5. 실기 장치 E2E (`test_device/`, 장치 연결 시)
```bash
python src/v0204/tools/test_device/e2e_stage8_4.py <ESP32_IP>   # Stage 8 AI 회귀 S1~S7 (T-114·T-115·T-117 일부 판정 대응)
python src/v0204/tools/test_device/e2e_stage8_4.py <ESP32_IP> --suite 015   # 0204_015 실기 측정 TC-05~07 (--suite all: 전체)
python src/v0204/tools/test_device/e2e_stage8_4.py <ESP32_IP> --suite stack # T-178 async_tcp 스택 여유 (/diag stack_hwm, 0204_019_23)
# e2e_stage8_4.py·e2e_phase2.py 는 표준 라이브러리만 사용 (외부 패키지 불필요). 기기 API 키: 환경 변수 SNW_API_KEY
# 기기에 API 키가 설정된 경우: SNW_API_KEY 환경 변수로 전달 (값은 출력하지 않음)
python src/v0204/tools/test_device/e2e_phase2.py <ESP32_IP>     # T-158~T-168 Phase 2 L12 회귀 (--suite base, 기본)
python src/v0204/tools/test_device/e2e_phase2.py <ESP32_IP> --suite 019   # 0204_019 T-169~T-177 (5분 주기 대기 4회, 약 30분 / --suite all: 전체)
```
- 시험 함수 docstring 규약(첫 줄 `T-xxx: 제목`, 둘째 줄 `대상: …`)은 지식 그래프 연결 근거다 — 스킬 `regression-run` §2.

### 6. 지식 그래프 (`graphify-out/`, 저장소 루트 `tools/`)
```bash
python tools/graphify_hook.py run                 # 그래프 갱신 단일 경로: 재생성(--force) → 문서 동기화 → 보고서 재생성 → 내용 불변 시 부수 변경 복원
cmd /c update_graph.bat                           # 위와 같음 (Windows 래퍼; Git Bash에서는 절대 경로로 실행)
python tools/graphify_sync_docs.py --report       # 문서 동기화만 + 문서별 지표 표 (섹션·코드 참조 없는 섹션·연결·모호·미해석)
python tools/graphify_sync_docs.py --graph <사본.json> --json <보고.json>   # 사본 대상 실행 + 기계 판독 보고(schema 1)
python tools/graph_check.py metrics --stage P5 --simulate-missing 040.api.js  # 지표·단계별 판정 (0204_019_26 GRAPH_CHK)
python tools/graph_check.py metrics --stage P7 --stage37 P6 --compare NAME   # 고아 지표(orphans: 전체·비문서·코드·분류별·검토 대상)·군집 이름·보고서 정합 + 0204_019_37 단계 판정
python tools/graph_check.py det                    # 결정성: 원순서·역순 사본 결과 동일 여부(군집 이름 표 포함)
python tools/graph_check.py queries --save NAME | --compare NAME   # 기준 질의 5종 시작 노드·표시/발견 수
```
- 동기화가 더하는 노드: 문서 파일·섹션(H1~H5, 코드 블록 제외)·운영 문서 ID 항목(`BL-`·`DEC-`·`P-`), `.cpp` 정의(`CL_X::m() [def]`), ADR 허브. 연결: `contains`(계층)·`references`(표기 해석)·`cites`(문서 링크)·`implemented_in`(선언→정의)·`verifies`/`tests`/`calls_api`(시험)·FE↔BE 브리지.
- 사용처 관계(`INFERRED`, context `usage_scan`): `uses_enum`(함수 본문 → `EN_` 열거자)·`calls`(FE JS 유일 함수 호출). 클래스 필드 `uses_field`는 구현만 있고 기본 제외(`BL-050`). 그 밖에 외부 타입 중복 병합·군집 이름 보정(ID형·범용 허브 → 주 파일명)을 한다(0204_019_37).
- `GRAPH_REPORT.md`는 문서 동기화 **후** 그래프로 다시 만든다(Summary는 전체, God Node·Surprising·질문은 코드 부분 그래프, 엣지 수는 노드 쌍 기준). 실패하면 기존 보고서 머리에 경고 블록이 붙는다. `graph.html`은 동기화 전 산출물이다.
- 연결 대상이 없으면 `[sync_docs] WARN: <코드>`를 남기고 계속한다(종료 코드 0). 산출물은 `src/v0204/tools/.tmp/graph_check/`.
- 질의 요령은 `.agents/rules/graphify.md`(ID 조회 `explain`, 방향 혼합 `path --undirected`, 잘림 `--budget`).

---

## 📒 Runbook — 변경 유형별 실행 순서

> 사전 준비(1회): Python 3.11+, Node.js 20+, `cd src/v0204/tools && npm ci && npx playwright install chromium`.
> `pio_gzip_0204.py` 로그는 cp949 호환 문자만 사용하므로 PlatformIO 출력을 파일로 리디렉션해도 됩니다. 다른 출력에서 인코딩 오류가 나면 `PYTHONIOENCODING=utf-8`을 설정합니다.

| 변경 유형 | 실행 순서 | 커밋 전 확인 |
|---|---|---|
| **FE 원본** (`fe/src/html_v0204/**`, `fe/src/json/**`) | ① `python src/v0204/tools/pio_gzip_0204.py --no-zip` ② `python src/v0204/tools/test_unit/run_unit_0204.py` ③ `node …/e2e_ui_browser_check_0204.cjs` · `--dist` · `--online` | `git diff -- src/v0204/fe`의 dist 변화분을 원본과 같은 커밋에 포함 (CI `DIST_FRESH`) |
| **BE C++** (`fw/**`) | ① 목적·기능 변화 정리 후 **사용자 승인** (AGENTS 원칙 1) ② `pio run -e esp32-s3-zero -j 12` ③ Enum·상수 변경 시 `pio_gzip_0204.py --no-zip`(000.const 동기화) + `run_unit_0204.py` ④ 실기 회귀(`test_device/`) | 인터페이스·FSM·스키마 변경이면 README §3 변경 영향 매트릭스의 소유 문서 + `CHANGELOG` 1행 (AGENTS 원칙 4) · 새 파일은 머리 주석 |
| **스펙·계약·검증 문서** (`docs/**`) | ① 소유 문서 절 수정 (+ 시험 변경 시 `tools/test_catalog.py --write`) ② `commit_contracts_0204.py --add-revision "..." --targets "..." --refs "..." --revision-only` ③ `run_unit_0204.py --only docfmt,catalog,hdrchk,contracts` ④ `tools/md_links.py check --baseline tools/md_links_baseline.json` | 문서 + 코드 + `CHANGELOG`를 같은 커밋 (없으면 pre-commit exit 3) |
| **도구** (`tools/**`) | ⓪ 새 파일은 머리 주석(`분류`·`사용` 포함, `hdrchk`) ① 수정 도구 단독 실행 ② `run_unit_0204.py`(`--changed`는 `tools/` 변경 시 전체 실행) ③ E2E 3모드 ④ 빌드 훅 변경 시 `pio run -e esp32-s3-zero --target buildfs` + node 제외 폴백 확인 | `.agents/` 수정 시 `python tools/sync-agent-configs.py` |

### 실기 장치 배포 · 롤백 체크리스트

`uploadfs`는 장치 LittleFS의 설정 JSON을 `fe/dist/json`(+ `.env` 비밀값 임시 주입)으로 **덮어씁니다**. 장치에서 바꾼 설정을 보존하려면 먼저 백업합니다.

1. **백업 (비밀값 마스킹)** — 보드 응답에 `geminiApiKey` 등이 포함될 수 있으므로 원문을 출력·저장하지 않습니다.
   ```bash
   python - <<'PY'
   import json, re, urllib.request, os, pathlib
   ip, key = os.environ["SNW_IP"], os.environ.get("SNW_API_KEY", "")
   out = pathlib.Path("src/v0204/tools/.tmp/device_backup"); out.mkdir(parents=True, exist_ok=True)
   SECRET = re.compile(r"(key|pass|token|secret)", re.I)
   def mask(o):
       if isinstance(o, dict):
           return {k: ("<masked>" if SECRET.search(k) and isinstance(v, str) and v else mask(v)) for k, v in o.items()}
       return [mask(v) for v in o] if isinstance(o, list) else o
   for ep in ("system", "wifi/config", "motion", "schedules", "user_profiles", "windDict"):
       req = urllib.request.Request(f"http://{ip}/api/v001/{ep}", headers={"X-API-Key": key})
       data = mask(json.load(urllib.request.urlopen(req, timeout=10)))
       (out / (ep.replace("/", "_") + ".json")).write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
   print("backup ->", out)
   PY
   ```
   (`.tmp/`는 gitignore. 비밀값은 `src/v0204/.env/`에서 관리하며 백업에 포함하지 않습니다.)
2. **펌웨어** `pio run -e esp32-s3-zero -j 12 --target upload` → 부팅 로그 확인
3. **파일시스템** `pio run -e esp32-s3-zero -j 12 --target uploadfs` (사전 `npm ci` — Minify 적용 확인: 로그 `raw → min → gz`, 예산 `strict PASS`). 중단 시 `git checkout -- src/v0204/fe/dist/json/`
4. **설정 복원** — 백업 JSON에서 `<masked>` 필드를 **삭제한 뒤** 필요한 항목만 `POST /api/v001/system` 등으로 패치하고 `POST /api/v001/config/save` (마스킹 값을 그대로 보내면 비밀값이 `<masked>`로 덮어써짐)
5. **실기 확인** — `GET /api/v001/version` 버전, 웹 UI 로드(`/`), 세션 시작·일시정지·정지, 설정 저장 후 재부팅 유지, TEST_PLAN 필수 회귀(T-9 번들 5청크·`?v=` 해시, T-29 정적 요청 6건)
6. **롤백** — 이전 릴리스 태그(또는 `rollback/*` 태그) 체크아웃 → 2·3단계 재실행 → 4단계 복원. FE만 문제면 3단계(uploadfs)만 되돌립니다.

## 🔗 관련 문서 및 설정
- 프로젝트 공통 가이드: [AGENTS.md](../../../AGENTS.md)
- PlatformIO 빌드 설정: [platformio.ini](../../../platformio.ini)
- CI 워크플로우: [agent-guards.yml](../../../.github/workflows/agent-guards.yml), [ci_1_build_009.yml](../../../.github/workflows/ci_1_build_009.yml), [ci_4_ui_e2e_001.yml](../../../.github/workflows/ci_4_ui_e2e_001.yml) (PR: 정적 게이트 + 원본/배포본/온라인 UI E2E)
- 회귀 계획: [TEST_PLAN_0204.md](../docs/verification/TEST_PLAN_0204.md)
