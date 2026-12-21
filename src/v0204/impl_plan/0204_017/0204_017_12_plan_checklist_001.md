# SmartNatureWind v0204 — 빌드·검증·테스트 도구 체계 고도화 진행 계획 및 체크리스트 (0204_017)

| 항목 | 내용 |
|---|---|
| **문서 ID** | `0204_017_12_plan_checklist_001` |
| **리비전 ID** | `R21` |
| **작성일** | 2026-12-21 |
| **상태** | ✅ 구현 완료 — P0~P6 전 단계 완료, 최종 게이트 13종 통과 (2026-12-21) |
| **근거** | [0204_017_10_req_001.md](0204_017_10_req_001.md) (R03) · [0204_017_11_design_001.md](0204_017_11_design_001.md) (R06, §3 영향도·§8 정리·통폐합) |

> **상태 범례**: ✅ 완료 · 🔄 진행 · ⏳ 대기 · ⏸ 이연

---

## §0. 진행 현황

| 단계 | 내용 | 설계 (DS) | 상태 | 커밋 |
|---|---|---|:---:|---|
| **P0** | 기준선 측정 (빌드 RAM/Flash 바이트, 번들 6종 gz 바이트, 현행 E2E/계약/i18n) | — | ✅ 완료 (2026-12-21) | 롤백 태그 `rollback/0204_017_p0_baseline` → `38831ad` |
| **P1** | 레거시(`[env:native]`) 제거 · 헤더 가드 원복 · `test/`→`tools/` 통폐합 · 경로 연동 | DS-01, DS-02 | ✅ 완료 (2026-12-21) | `58076d1`~`6ae0659` (계획 문서 `10fcfb0`~`76dfa69`) |
| **P2** | 번들 용량 예산 게이트(`warn`, 바이트 단위) · 통합 단위 러너 `run_unit_0204.py` | DS-03, DS-04 | ✅ 완료 (2026-12-21) | `b983373`~`f477b90` |
| **P3** | 공통 설정(`tool_config`) · **Mock API 코어** · E2E `--dist`/`--changed` · PR CI 워크플로 | DS-05, DS-06, DS-08(코어) | ✅ 완료 (2026-12-21) · CI 통과 | `17f955c`~`90a187d` |
| **P4** | `esbuild` Minify(dist만) · 결정적 gzip + 해시 캐시 버스팅 · `--offline-only` · 예산 `strict` 재기준선 · **CBD 6문서 개정** | DS-07, DS-03(2차) | ✅ 완료 (2026-12-21) · CI 통과 | `1c53ab2`~`bc309b4` |
| **P5** | Mock API 확장(FSM·reset·fault) · `--online` E2E · 개정 이력 자동화 · Runbook | DS-08(확장), DS-09 | ✅ 완료 (2026-12-21) · CI 통과 | `22865bb`~`502ec72` |
| **P6** | 전체 게이트 최종 통과 + 문서 3종 완료 동기화 + `graphify` 갱신 | 전체 | ✅ 완료 (2026-12-21) · CI 통과 | `9324a33`~`406768b` |

---

## §1. 게이트

| 게이트 ID | 검증 명령 | 통과 기준 |
|---|---|---|
| **BUILD_S3** | `pio run -e esp32-s3-zero -j 12` | exit 0, P0 대비 `RAM`/`Flash` used 바이트 동일 — **매 단계(P1~P6) 실행** |
| **BUILD_C3** | `pio run -e esp32-c3-zero -j 12` | exit 0, P0 대비 `RAM`/`Flash` used 바이트 동일 — **P0·P1(실시 완료)·P6 최종에서만 실행** |
| **RESIDUAL** | `git grep -n -E "SNW_INLINE_CONSTEXPR\|SNW_MOCK_D10_LOGGER\|pio_native_env\|env:native\|v0204/test/\|reports_ui"` | `src_backup/`, `graphify-out/`, `src/v0204/impl_plan/` 외 0건 |
| **STAGING** | `python src/v0204/tools/pio_gzip_0204.py --no-zip` | exit 0, 번들 6종 `.gz` 생성, 예산 로그 출력 |
| **CONTRACTS** | `python src/v0204/tools/commit_contracts_0204.py --dry-run --strict` | exit 0 (6종 계약 문서 정상) |
| **LINKS** | `python src/v0204/tools/enhance_index_links_0204.py --verify` | exit 0 (TEST_PLAN 앵커 정상) |
| **UNIT** | `python src/v0204/tools/test_unit/run_unit_0204.py` | exit 0 (전 단계 PASS) |
| **E2E_SRC** | `node src/v0204/tools/test_e2e/e2e_ui_browser_check_0204.cjs` | exit 0 (24/24 PASS, 콘솔 에러 0) |
| **E2E_DIST** | `node src/v0204/tools/test_e2e/e2e_ui_browser_check_0204.cjs --dist` | exit 0 (`?prod` + dist 전용 서빙 + Mock 코어, 번들 5종 gzip 200, 404 0건, 콘솔 에러 0) |
| **E2E_ONLINE** | `node src/v0204/tools/test_e2e/e2e_ui_browser_check_0204.cjs --online` | exit 0 (세션 `ACTIVE→PAUSED→ACTIVE→COMPLETED`/설정/오류/reset PASS, `unmocked_routes` 허용 목록 내) |
| **FALLBACK** | `PATH`에서 `node` 제외 후 `pio run -e esp32-s3-zero -j 12 --target buildfs` | exit 0 + `[WARN] esbuild 미가용` 로그 (NFR-02) |
| **DIST_FRESH** | `pio_gzip_0204.py --no-zip` 재실행 후 `git diff --exit-code -- src/v0204/fe` | exit 0 (결정적 gzip, P4 이후) |
| **SYNC** | `python tools/sync-agent-configs.py --check` | exit 0 (`.agents/` ↔ `.claude/` 일치) |

> **빌드 게이트 운영 규칙 (2026-12-21 사용자 지정)**: 단계 진행 중에는 `BUILD_S3`만 실행한다. `BUILD_C3`는 클린 빌드 약 20분·증분 약 8분이 소요되므로 **마지막 단계(P6)에서 1회만** 실행해 P0 바이트와 대조한다. (P0·P1에서는 이미 실시)

---

## §2. 단계별 체크리스트

### P0 — 기준선 측정
- [x] (사전) 잔존 v0203 백엔드 승인 마커 회수 — `approve_backend.py --revoke` 완료
- [x] `BUILD_S3`, `BUILD_C3` 실행 및 `RAM`/`Flash` used **바이트**·빌드 시간 기록
- [x] `pio_gzip_0204.py --no-zip` 실행 및 번들 6종 `.gz` **바이트** 기록 → `ceil(×1.10)`으로 P2 상한 확정 (설계서 §2.3.1 잠정값과 동일 → **확정**)
- [x] 현행 `check_i18n.py --strict`, `validate_contracts.py --strict`, `commit_contracts_0204.py --dry-run --strict` 통과 확인
- [x] 현행 `e2e_ui_browser_check_0204.cjs` 실행 (24/24 PASS) 확인
- [x] 실측 결과를 §3 게이트 기록표에 기록

#### P0 실측 상세 (2026-12-21, `feat/0203_014` @ `38831ad`)

| 항목 | 실측 | 비고 |
|---|---|---|
| BUILD_S3 | RAM **104,220 B** (31.8% / 327,680) · Flash **1,539,292 B** (48.9% / 3,145,728) | 증분 빌드 8.2 s |
| BUILD_C3 | RAM **95,236 B** (29.1% / 327,680) · Flash **1,643,243 B** (83.6% / 1,966,080, `min_spiffs.csv`) | 클린 빌드 1,170.8 s (19분 31초) |
| 번들 gz | `app_core` 42,838 · `app_ui` 31,227 · `app_pages` 86,395 · `common_base` 11,126 · `common_pages` 8,297 · `index.html` 2,496 → **합계 182,379 B** | raw: 170,654 / 132,583 / 428,441 / 55,311 / 46,885 / 8,867 B |
| dist JSON | 9종 합계 25,418 B | 예산 판정 대상 외 |
| P2 상한 (`ceil(×1.10)`) | 47,122 / 34,350 / 95,035 / 12,239 / 9,127 / 2,746 B, 합계 200,617 B | 설계서 §2.3.1 표 확정 |
| i18n / SSOT | 151개 키 ko/en 대칭 / SSOT 정합 | — |
| E2E_SRC | 24/24 PASS, 콘솔 에러 0 (데스크톱·모바일) | 약 10 s, Node v26.13.0 |
| D-9 근거 실측 | 재스테이징 시 `.gz` 6종 전부 바이트 변경. 번들 5종은 **해제 내용 동일**(gzip 헤더 mtime 차이), `index.html`은 `?v=20261221103126` → `?v=20261221190408`만 상이 | 측정 후 `git restore src/v0204/fe`로 커밋 상태 복원 |

> **참고**: C3 Flash 사용률 83.6%는 `min_spiffs.csv` 앱 파티션(1.875 MB) 기준이다. P1 바이트 동일성 검증 대상일 뿐 본 작업 범위의 변경 사항은 아니다.

### P1 — 레거시 제거 · 폴더 통폐합 · 경로 연동 (DS-01, DS-02)
- [x] `platformio.ini`에서 L15 `test_dir`, L153~169 `[env:native]`(섹션 주석 포함), L67 `-<v0204/test/>` 제거
- [x] `tools/pio_native_env.py`, `src/v0204/test/mocks/`(10파일), `src/v0204/test/test_wind_solver/`, `src/v0204/test/reports_ui/` 삭제
- [x] `.gitignore`·`.graphifyignore`·`.aiignore`·`.cursorignore`·`.geminiignore`에 `src/v0204/tools/.tmp/`, `src/v0204/tools/node_modules/` 추가 (**`npm install` 이전 선반영**)
- [x] **잔존 v0203 승인 마커 회수**: `python tools/approve_backend.py --revoke` (설계 §8.5)
- [x] `python tools/approve_backend.py --purpose "0204_017 헤더 전처리 가드 원복(기능 무변화)" --files "<4개 헤더>"`로 승인 마커 생성
- [x] C++ 4개 헤더 전처리 가드 원복 — **단독 커밋으로 분리**(커밋 시) (`D10_Logger_0204.h` L2-4·L233, `A20_Const_Const_0204.h` L6-10, `A20_Const_Sch_0204.h` 5곳, `A20_Const_WS_0204.h` 2곳) → 완료 후 `approve_backend.py --revoke`
- [x] `src/v0204/test/e2e_ui/*` → `src/v0204/tools/test_e2e/`, `e2e_hw/*` → `test_device/` `git mv`
- [x] 이동 파일 헤더/사용법 주석 경로 갱신 (`e2e_ui_browser_check_0204.cjs` L4·L10, `REPORT_DIR` → `.tmp/latest_e2e_src`, `run_ui_check_0204.{ps1,bat}`, `e2e_stage8_4.py`·`e2e_phase2.py` L4)
- [x] `test/README.md` → `tools/README.md` 병합 후 `src/v0204/test/` 삭제
- [x] `.gitignore`(L46-47 교체, L44-45 유지), `ci_1_build_009.yml` L57, `agent-guards.yml` L15·L29 갱신
- [x] `TEST_PLAN_L9_L11_0204.md` L6·L23·L328·L412, `TEST_PLAN_0204.md` L41·L76·L86 **직접 편집** + 두 문서 개정 이력 행 추가 → `LINKS` 게이트
- [x] `AGENTS.md` §4, `.agents/skills/regression-run/SKILL.md`, `.agents/rules/tools-pipeline.md`(globs·명명·배치 규칙) 갱신
- [x] `.agents/rules/contracts.md` TEST_PLAN 분할 규약 정정 (`split --force` → 직접 편집 + `enhance_index_links_0204.py --verify`)
- [x] **정리·통폐합 (설계 §8.1·§8.2)**:
  - [x] `.github/workflows_backup/` 7파일 삭제 + `.graphifyignore` L61 삭제
  - [x] 루트 `update_graph.ps1` 삭제, `update_graph.bat` 기본 `--force` 제거(필요 시 `update_graph.bat --force`로 명시 실행) — `python -m graphify update` 직접 호출 구조는 유지
  - [x] `.agents/workflows/{build,bundle,contract,regression}.md` → 스킬 포인터로 축소 (`contract.md` "자주 놓치는 항목"은 `contract-update` 스킬로 이관)
  - [x] `tools/sync-agent-configs.py` 고아 미러 감지(`--check` FAIL)·삭제 추가 → `.claude/.../v0203_queries.md` 정리 확인
  - [x] (D-12) `src/v0204/tools/split_test_plan_0204.py` 삭제, `contracts.md`·`tools/README.md` 참조 정리 (`README_0204.md`는 참조 없음 확인), 분할 파일 3종 머리말 문구 현행화
  - [x] (D-11) `src/v0204/tools/lm_spec_gen.py` 삭제, 레거시 명칭 예외 목록 4종으로 갱신 (`tools/README.md`)
  - [x] (D-10 B) `fe/src/html_v0204/` concat 번들 5종은 **Git 추적 유지**, `.graphifyignore`·`.aiignore`·`.cursorignore`·`.geminiignore`에만 등록
- [x] `python tools/sync-agent-configs.py` → `SYNC` 게이트
- [x] `BUILD_S3`, `BUILD_C3`, `RESIDUAL`, `CONTRACTS`, `LINKS`, `E2E_SRC` 통과 확인 및 §3 기록

#### P1 실측 결과 (2026-12-21, 미커밋 작업 트리)

| 게이트 | 결과 | P0 대비 |
|---|---|---|
| BUILD_S3 | ✅ RAM **104,220 B** / Flash **1,539,292 B** (515 s) | **동일** |
| BUILD_C3 | ✅ RAM **95,236 B** / Flash **1,643,243 B** (462 s) | **동일** |
| RESIDUAL | ✅ 잔존 참조는 의도된 항목만 (`src_backup` ignore 2행, 과거 개정 이력 행, 폐기 안내 문구) | — |
| CONTRACTS / LINKS | ✅ / ✅ | — |
| E2E_SRC | ✅ 24/24, 콘솔 에러 0 — 스크린샷 `tools/.tmp/latest_e2e_src/` (gitignore 확인) | 동일 |
| SYNC | ✅ drift 0, 고아 미러 1건(`v0203_queries.md`) 삭제 | — |
| 승인 마커 | 헤더 4종 대상 발급 → 원복·빌드 검증 후 회수 완료 | — |

**계획 대비 변경**: `bundle-frontend` 스킬 본문 복원을 P4에서 P1로 앞당김(워크플로 포인터화 시 빈 스킬을 가리키는 공백 방지). `TEST_PLAN_L1_L5`·`L6_L8` 머리말 문구 정정에 따라 두 문서에도 개정 이력 행(v1.1) 추가.

### P2 — 번들 용량 예산 게이트 · 통합 단위 러너 (DS-03, DS-04)
- [x] `src/v0204/tools/lib/fe_budget_0204.py` 작성 (바이트 단위, `warn`/`strict`, 필수 에셋 누락 시 exit 1)
- [x] `BUDGET_0204.md §8.5` L282-283 청크명 현행화(6종 + 합계) + P0 실측 `ceil(×1.10)` 상한 반영 + 개정 이력 행
- [x] `pio_gzip_0204.py` `run_staging()`에 예산 판정 연동 (`copy_json_assets()` 이후, `--budget-mode` 옵션, `--zip-only`에서 생략)
- [x] `test_unit/check_js_syntax_0204.py` (`--src`/`--dist`, 해제본 `.js` 확장자), `check_offline_secrets_0204.py` (4개 대상, `AIza` 패턴, 값 마스킹 출력, `.env/` 제외) 작성
- [x] `test_unit/run_unit_0204.py` 작성 (`--only`/`--skip`/`--budget-mode`/`--json`, 실패 후 계속 실행 + 요약표, dist 오래됨 경고)
- [x] **보안 대응(설계 §2.4.4)**: `tools/pre-commit.sh`에 staged `fe/dist/**`·`fe/src/json/**` 대상 `check_offline_secrets_0204.py --staged` 추가, `build_offline_zip()` `geminiApiKey` 마스킹 사본 기록, `.agents/rules/security.md` 규칙 4항 추가
- [x] `check_i18n.py` L41·L99, `pio_gzip_0204.py` docstring L20-21의 `P010_bundle`/`P000_common` stale 참조 정리
- [x] ~~`validate_contracts.py --no-i18n` 옵션 추가~~ → **불필요 판명**: `validate_contracts.py`는 i18n을 실제로 위임하지 않음(docstring만 존재) → docstring 정정으로 대체 (설계 §8.2 #3 정정)
- [x] `build_offline_zip()` 최신 5개 보존 규칙 추가 (대상: `smart_nature_wind_offline_v0204_*.zip`)
- [x] 로컬 산출물 삭제 (사용자 승인): `compile_commands.json`(8.9 MB), `dist/` v0202 오프라인 ZIP **28개** — ⚠️ 승인 요청 시 "7개"로 잘못 보고(목록 일부만 집계)했으나 실제 v0202 ZIP은 28개였음. 잔여: v0203 ZIP 100개 + v0204 1개(21 MB, 미삭제)
- [x] `bundle-frontend` 스킬에 `run_unit_0204.py` 단계 추가 (워크플로는 P1에서 포인터화) → `sync-agent-configs.py`
- [x] **(D-13) Wi‑Fi 자격 증명 분리**: 원본 `cfg_wifi_0204.json` `pass` 4건 비움 → 로컬 `src/v0204/.env/.wifi_secrets.json`(Git·AI ignore)로 이전, `.wifi_secrets.json.example` 추가, `pio_gzip` buildfs 한정 주입·`AddPostAction` 복원·ZIP 마스킹, dist 사본·오프라인 캐시 재생성, `SPEC §5.4.3`(v2.31)·`security.md` 갱신
- [x] **pre-commit 훅 설치** (사용자 승인): `.git/hooks/pre-commit` → `tools/pre-commit.sh` 위임
- [x] `BUILD_S3`, `STAGING`, `UNIT`, `CONTRACTS`, `SYNC` 통과 확인 및 §3 기록

#### P2 실측 결과 (2026-12-21, 미커밋 작업 트리)

| 게이트 | 결과 |
|---|---|
| BUILD_S3 | ✅ RAM **104,220 B** / Flash **1,539,292 B** (P0와 동일) |
| STAGING | ✅ exit 0, `[fe_budget_0204] mode=warn` 7행 전부 OK(사용률 90.9%). `V0204_BUDGET_MODE=strict`도 PASS. 측정 후 `git restore src/v0204/fe` |
| UNIT | ✅ **6/6 PASS** — `secrets`는 D-13 처리 전 FAIL(Wi‑Fi 비밀번호 12건) → 처리 후 PASS(대상 25개 파일) |
| CONTRACTS / LINKS / SYNC | ✅ / ✅ / ✅ drift 0 |
| ZIP 마스킹·보존 (임시 폴더 시험) | ✅ 가짜 키 → ZIP 내 `""`, 스테이징 원본 불변, 기존 7개 → 5개 보존 |
| 민감 키 검사기 자가 시험 | ✅ `apiKey`·`apPassword` 실값·API Key 형식 검출, `tokenLimit`(숫자)·`YOUR_*`·`****` 허용 |

**사용자 결정 반영 (2026-12-21)**
1. **D-13 Wi‑Fi 자격 증명 → 분리**: 위 체크 항목 참조. 펌웨어(`C10_Config_Sys_0204.cpp` L312-336)는 AP `pass`가 비면 기본값 유지, STA는 빈 값 허용이므로 C++ 변경 없음. ⚠️ **기존 비밀번호는 Git 원격 이력에 남아 있으므로 해당 Wi‑Fi 비밀번호 변경(교체)을 권장**한다(이력 재작성은 수행하지 않음).
2. **pre-commit 훅 → 설치**: 이후 커밋마다 sync drift·계약(strict)·i18n·민감 키(staged) 검사 실행.
3. **로컬 산출물 → 삭제**: 위 체크 항목 참조 (개수 정정 포함).

**계획 대비 변경**: ① `--no-i18n` 불필요 판명(위). ② 민감 키 키-값 검사는 데이터 파일(`*.json`, `998.offline_data_0204.js`)에만 적용하고, 코드 번들(`*.js.gz`)은 API Key 형식 검사만 적용 — 코드 문자열(`aiLiveToken: '/api/...'` 등) 오탐 9건 제거. ③ `BUDGET §8.5`를 §8.5.1(자동 판정 상한)/§8.5.2(기타 자원)로 분리(앵커 유지). ④ AGENTS.md §4에 통합 정적 게이트 행 추가.

### P3 — 공통 설정 · Mock API 코어 · E2E `--dist` / `--changed` · PR CI (DS-05, DS-06, DS-08 코어)
- [x] `tool_config_0204.jsonc`, `lib/tool_common_0204.py`, `lib/tool_common_0204.cjs` 작성 (`listen(0)` 우선, `.tmp/run_*` + `latest_*`, `keep_runs`, 예산 상한 `budget.limits_bytes` 이전)
- [x] `test_e2e/fixtures/mock_defaults_0204.json` 및 `test_e2e/mock_api_0204.py` **코어** 작성 (정적 서빙 원본/`--dist`, 부팅 필수 GET, `/ws/*` 5채널 핸드셰이크 + `/ws/state` 초기 푸시, `MOCK_READY`, 미구현 경로 기록 → `unmocked_routes.json` 파일 대신 **`GET /api/mock/unmocked` 엔드포인트**로 제공)
- [x] `?prod` 부팅 1회로 부팅 필수 라우트 실측 → 코어 GET 목록 확정
- [x] `e2e_ui_browser_check_0204.cjs`에 `tool_common_0204.cjs` 연동, `--dist`(`?prod` + Mock 코어, 원본 폴백 0) 추가, 하드코딩 Playwright 경로 제거
- [x] `run_unit_0204.py`에 `--changed` 매핑 및 전체 실행 폴백 추가
- [x] `.github/workflows/ci_4_ui_e2e_001.yml` 작성 (`run_unit` + `E2E_SRC` + `E2E_DIST` + 아티팩트 업로드, `DIST_FRESH` step은 주석 처리 상태)
- [x] `BUILD_S3`, `UNIT`, `E2E_SRC`, `E2E_DIST` 로컬 통과 및 §3 기록
- [x] `ci_4_ui_e2e_001.yml` 실제 실행 확인 — PR #16, `90a187d`: PR UI E2E run `50788511822` ✅ (전 step success) · PR Build run `50788511724` ✅ · Agent Guards ✅

#### P3 실측 결과 (2026-12-21, 미커밋 작업 트리)

| 게이트 | 결과 |
|---|---|
| BUILD_S3 | ✅ RAM 104,220 B / Flash 1,539,292 B (P0와 동일) |
| UNIT | ✅ 6/6 PASS |
| E2E_SRC | ✅ 24/24 (`?offline=1`, 빈 포트 자동 할당, 산출물 `.tmp/run_*_e2e_src` → `latest_e2e_src`) |
| E2E_DIST | ✅ **28/28** (`mock_api --dist` + `?prod`): 24항목 + 번들 5종 gzip·HTTP 4xx/5xx 0건·미구현 API 0건·오프라인 어댑터 비활성 |
| CONTRACTS / LINKS / SYNC | ✅ / ✅ / ✅ drift 0 |
| CI (`ci_4_ui_e2e_001.yml`) | ✅ PR #16 run `50788511822` 통과 (Unit·E2E 원본·E2E `--dist`·아티팩트 업로드) / PR Build `50788511724` 통과 |

**부팅 필수 라우트 실측 (`?prod`, 14개 화면 순회, 원본·배포본 동일)**
- 1차: `GET /api/v001/sim/chart` 미구현 → 결정적 차트 20점 fixture 추가
- 2차: `GET /api/v001/windProfile` 미구현 → `cfg_windDict_0204.json` SSOT 응답(오프라인 `listWindProfiles`와 동일)
- 3차: 미구현 0건·HTTP 실패 0건·콘솔 에러 0건 → **코어 GET 24종 확정** (SSOT 7종: system·wifi/config·motion·schedules·user_profiles·windDict·windProfile + `/config` 집계, fixture 17종: state·version·diag·metrics·control/summary·session/current·wifi/state·config/dirty·comfort·comfort/auto·sim/state·simulation·sim/chart·logs·firmware/check·ai/cost-status·ai/live-config)
- fixture 출처: `998.offline_0204.js` 어댑터 GET 응답을 Node 샌드박스에서 추출(시각 필드 0 고정). SSOT 6종은 파일 내용과 응답이 동일함을 대조 확인
- Mock 음성 시험: `--dist`에서 원본 JS 요청 404(폴백 없음), 경로 이탈(`/../platformio.ini`) 403, 미구현 API 404 + 기록

**계획 대비 변경**: ① 미구현 경로 기록을 파일 대신 `GET /api/mock/unmocked`로 제공(E2E가 직접 조회). ② E2E Windows 래퍼에 `-Dist`·자동 포트 지원. ③ P4 전까지 CI는 Playwright를 버전 고정(`1.62.1`, 로컬과 동일)으로 직접 설치. ④ 예산 모드·상한 우선순위에 `tool_config_0204.jsonc` 반영(`pio_gzip`·`run_unit` 공통).

### P4 — `esbuild` Minify · 결정적 gzip · `--offline-only` · 예산 `strict` (DS-07, DS-03 2차)
- [x] `src/v0204/tools/package.json`(`private`, `esbuild 0.28.2`·`playwright 1.62.1` **정확 버전 고정**, `engines.node >=20`) 생성 및 `npm install` → `package-lock.json` 커밋 (`npm ci` 재현 확인, Linux용 `@esbuild/*` 항목 포함)
- [x] `lib/fe_minify_0204.cjs` 작성 (`minifyIdentifiers:false`, `treeShaking:false`, `format`/`target` 미지정, 종료코드 0/1/2/3)
- [x] `pio_gzip_0204.py` 연동: **dist `.gz`만 Minify, 원본 트리 `<chunk>.js/.css`는 concat 유지**(D-8), 청크 단위 폴백 + `--strict-minify`/`V0204_STRICT_MINIFY`, `--no-minify`/`V0204_NO_MINIFY` 긴급 우회, 로그 `raw → min → gz`
- [x] 결정적 gzip 헬퍼 `_write_gz_deterministic()`(`mtime=0`) 4곳 적용(D-9) + **캐시 버스팅 `?v=`를 번들 내용 SHA-256 10자리로 변경** → `DIST_FRESH` 확인 후 CI step 활성화
- [x] `pio_gzip_0204.py --offline-only` 옵션 추가 (`--zip-only`와 상호 배타 — 동시 지정 시 사용법 오류)
- [x] Minify 적용 후 번들 `.gz` 실측 → `BUDGET_0204.md §8.5.1` 재기준선 확정 + `tool_config_0204.jsonc` `budget.mode = "strict"` 전환
- [x] `ci_1_build_009.yml`·`release_v2.yml`의 `buildfs` 이전에 `setup-node@v4` + `npm ci`(`src/v0204/tools`) 추가 (`ci_1` buildfs는 `V0204_STRICT_MINIFY=1`), `ci_4`는 `npm ci` 전환 + `V0204_STRICT_MINIFY=1` + `DIST_FRESH` 단계 활성화
- [x] **CBD 6문서 동시 개정** (설계 §3.2, 동일 날짜 2026-12-21 개정 이력):
  - [x] `SPEC_0204.md` v2.32 — §5.4.1 실측(raw/min/gz), §5.4.3 5항 캐시 버스팅 해시·결정적 gzip, §5.4.4 `pageAssets[]` 5개 정정, §5.4.6 BUDGET §8.5.1 참조로 정합화
  - [x] `FLOW_0204.md` v3.15 — §11.1 다이어그램 (게이트·Minify·폴백·결정적 gzip·해시·예산, JSON 원천 `fe/src/json` 정정, "75 KB" 삭제)
  - [x] `CONTRACT_0204.md` v3.17 — §4.1 6항 청크 구성 정정
  - [x] `STATE_0204.md` v3.15 — 개정 이력 행 ("상태 계약 변경 없음")
  - [x] `BUDGET_0204.md` v3.17 — §8.5.1 strict 재기준선
  - [x] `TEST_PLAN_0204.md` v4.13 — §3.3 도구 준비 (Python 3.11·Node ≥ 20·`npm ci`·Playwright·`run_unit`·UI E2E)
  - [x] 분할 파일: `TEST_PLAN_L1_L5` v1.2 (T-9·T-11·T-29), `TEST_PLAN_L6_L8` v1.2 (T-61 URL), `TEST_PLAN_L9_L11` v1.8 (T-121 `pageAssets[]`) → 5청크 정정
  - [x] `README_0204.md` v2.19 — §5.2 `run_unit` 추가, §5.3 curl 예시 정정
  - [x] `commit_contracts_0204.py --dry-run --strict` + `LINKS`
- [x] 에이전트 설정: `AGENTS.md` §1·§3·§4 (Minify·예산·`npm ci`), `tools-pipeline.md` Minify·결정적 gzip·예산 규칙 절 신설, `bundle-frontend/SKILL.md` **전면 재작성**, `build-and-flash/SKILL.md` 예산·Minify 폴백·인코딩·비밀값 복원 안내, `graphify/examples/v0204_queries.md` L48 → `sync-agent-configs.py`
- [x] `BUILD_S3`, `STAGING`, `UNIT`, `E2E_SRC`, `E2E_DIST`, `FALLBACK`, `DIST_FRESH`, `CONTRACTS`, `LINKS`, `SYNC` 통과 확인 및 §3 기록
- [x] CI 실행 확인 — PR #16, `bc309b4`: PR UI E2E run `50792457199` ✅ (`npm ci`·**DIST_FRESH**·Unit·E2E 원본/배포본 전 step success — Linux 재생성 dist가 Windows 커밋본과 바이트 동일) · PR Build run `50792457305` ✅ (buildfs에서 5청크 Minify, 청크별 raw/min/gz 로컬과 동일, `mode=strict` 134,340/147,774 B PASS) · Agent Guards `50792457246` ✅

#### P4 실측 결과 (2026-12-21, 미커밋 작업 트리)

| 게이트 | 결과 |
|---|---|
| BUILD_S3 | ✅ RAM 104,220 B / Flash 1,539,292 B (P0와 동일 — 펌웨어 무변경) |
| STAGING | ✅ `mode=strict` PASS, 합계 **134,340 B** / 상한 147,774 B (90.9%) |
| UNIT | ✅ 6/6 PASS (`budget-mode=strict`) |
| E2E_SRC / E2E_DIST | ✅ 24/24 / ✅ **28/28** (Minify 배포본 + Mock API, 콘솔 에러 0) |
| FALLBACK | ✅ `PATH`에서 `node` 제외 후 `pio run -e esp32-s3-zero --target buildfs` exit 0, 5청크 `[WARN] esbuild 미가용` + 예산 `strict→warn` 강등, 비밀값 복원 로그 확인 |
| DIST_FRESH | ✅ 재스테이징 2회 `fe/` 전 파일 SHA-256 동일, `?v=` 내용 해시, 원본 트리 concat 번들 무변경 |
| buildfs (node 있음) | ✅ SCons 훅 경로에서 Minify 적용·`strict` PASS |
| CONTRACTS / LINKS / SYNC / RESIDUAL | ✅ / ✅ / ✅ 0 drift / ✅ (P1과 동일한 허용 잔존만) |
| 음성 시험 | ✅ 구문 오류 청크 → `fallback-error`+WARN, `--strict-minify`+node 없음 → exit 1(첫 실패에서 중단, dist 부분 갱신 없음), `--offline-only --zip-only` → 사용법 오류, `fe_minify` 잘못된 인자 → exit 2 |

**청크별 실측 (raw → min → gz, B)**

| 청크 | raw (concat) | Minify | gz P4 | gz P0 | 증감 |
|---|---:|---:|---:|---:|---:|
| `app_core_0204.js` | 171,304 | 105,177 | 31,746 | 42,838 | −25.9% |
| `app_ui_0204.js` | 133,471 | 77,486 | 21,148 | 31,227 | −32.3% |
| `app_pages_0204.js` | 429,569 | 292,858 | 66,726 | 86,395 | −22.8% |
| `common_base_0204.css` | 55,582 | 33,450 | 6,930 | 11,126 | −37.7% |
| `common_pages_0204.css` | 47,502 | 30,467 | 5,308 | 8,297 | −36.0% |
| `index.html` | 8,847 | — | 2,482 | 2,496 | −0.6% |
| **합계** | **846,275** | — | **134,340** | **182,379** | **−26.3%** |

**계획 대비 변경**: ① 버전은 설계의 `esbuild ~0.25`/`playwright ~1.50` 대신 착수 시점 최신 `esbuild 0.28.2`와 로컬·CI 검증 완료된 `playwright 1.62.1`을 **정확 버전**으로 고정. ② **예산 강등 규칙 신설**: `strict` 상한이 Minify 결과 기준이므로, 폴백·우회로 원문 gzip 청크가 생긴 실행은 해당 실행만 `warn`으로 강등(그렇지 않으면 `FALLBACK` 게이트와 NFR-02가 충돌). CI는 `V0204_STRICT_MINIFY=1`로 폴백을 실패 처리하므로 예산 우회 경로가 되지 않음. ③ 스테이징 단계를 **첫 실패에서 중단**하도록 변경(기존 `rc |=` 누적 실행은 strict Minify 실패 후에도 CSS·HTML 단계가 dist를 부분 갱신). ④ **FALLBACK 게이트가 결함 발견**: SCons 훅에서는 `__file__`이 정의되지 않아 Minify 도구 경로 계산이 실패 → `project_root` 기준으로 수정. ⑤ 운영 주의: Windows에서 `pio` 출력을 파일로 리디렉션하면 cp949 인코딩 오류로 PlatformIO 출력 스레드가 중단(기존 로그의 `—` 문자)되어 빌드가 멈춤 → `PYTHONIOENCODING=utf-8` 필요(스킬 문서에 명시). 이 과정에서 중단된 `buildfs`가 비밀값 주입 사본을 남겨 즉시 `git checkout -- src/v0204/fe/dist/json/`으로 복원하고 `check_offline_secrets` PASS 확인. ⑥ SPEC §5.4.6의 stale LittleFS/Flash 용량 행은 근거 실측이 없어 삭제(RAM 행은 S3 실측으로 갱신). ⑦ 범위 밖 발견: SPEC §5.4.7·BUDGET §8.4의 HTTP 요청 수(3건)는 5청크 이전 기준으로 stale(실제 정적 6건) → 후속 과제로 등록.

### P5 — Mock API 확장 · `--online` E2E · 문서 자동화 (DS-08 확장, DS-09)
- [x] `mock_api_0204.py` 확장: 세션 FSM POST(`ACTIVE`/`PAUSED`/`COMPLETED`, 비허용 전이 **400 `ok:false`** — 펌웨어 `W10_Web_Routes_Session_0204.cpp` 규약), `POST|PATCH /system` 딥 머지 + `config/save`(dirty 반영), `/ws/state` 전이 브로드캐스트, `/api/mock/reset`, `/api/mock/fault`(GET 잔여 조회), `POST /reload`(queued), `--exit-on-stdin-eof`
- [x] `test_unit/check_mock_reset_0204.py` 작성 (휘발 필드 제거 목록 `fixtures/mock_volatile_fields_0204.json`) 및 `run_unit_0204.py` `mock-reset` 단계 편입 (`--changed`: `fe/src/json` → mock-reset)
- [x] `e2e_ui_browser_check_0204.cjs --online` 시나리오 6종(+O-2b·콘솔 에러 = 8항목) 추가, 미구현 라우트 허용 목록 `fixtures/online_unmocked_allow_0204.json` 확정(**빈 목록** — 실측 미구현 호출 0건), `ci_4_ui_e2e_001.yml`에 연동, 래퍼 `.ps1 -Online`/`.bat --online`
- [x] `commit_contracts_0204.py --add-revision`(헤더 이름 열 매핑, 문서별 마지막 자리 +1 또는 `--rev-ver`, `--author`/`--date`/`--revision-only`, 원자적 교체, `--dry-run` 미리보기) 구현 및 `CONTRACTS` 회귀 확인
- [x] `src/v0204/docs/contracts/README_0204.md` v2.20 — §4.2·§5.1에 `--add-revision` 기재, `.agents/skills/contract-update/SKILL.md`에 `--add-revision` 절차 추가
- [x] `TEST_PLAN_0204.md` v4.14 — §6 릴리스 게이트에 `G-12.1 UNIT`~`G-12.4 E2E_ONLINE` 추가 + §9.2 승인 조건 범위 갱신 (개정 이력 행)
- [x] `.agents/skills/regression-run/SKILL.md`에 `--online`·`run_unit`·Mock 단독 기동 절차 추가 → `sync-agent-configs.py`
- [x] `src/v0204/tools/README.md` 도구 카탈로그·설치·**Runbook**(변경 유형 4종별 실행 순서)·**실기 배포/롤백 체크리스트**(비밀값 마스킹 백업 스크립트 — Mock으로 실행 검증, 마스킹 필드 삭제 후 복원 주의) 완성
- [x] `BUILD_S3`, `UNIT`, `E2E_SRC`, `E2E_DIST`, `E2E_ONLINE`, `CONTRACTS` 통과 확인 및 §3 기록
- [x] CI 1차(`e0e7eb4`, run `50795390432`): `run_unit` 7/7·E2E 원본/배포본 통과, **온라인 6/8 실패(O-2·O-5)** → 실패 시 진단 출력 추가(`fb6d979`) 후 2차(run `50796268444`)에서 원인 확정 — **FE 상태 경합 버그**(아래 ⑦)
- [x] **FE 수정** `060.store.js` `StoreBridge.refreshNow()` 오래된 응답 폐기 + 회귀 시나리오 O-2c 추가(수정 전 번들 FAIL / 수정 후 PASS 확인) + `STATE_0204.md` v3.16 §6.4.4 + CI 산출물 업로드 누락 수정(`include-hidden-files`)
- [x] CI 3차(`502ec72`): PR UI E2E run `50797482385` ✅ (`run_unit` 7/7·DIST_FRESH·E2E 원본 24/24·배포본 28/28·**온라인 9/9**, 산출물 `ui-e2e-50797482385` 1.6 MB 업로드 확인) · PR Build `50797482454` ✅ · Agent Guards `50797482368` ✅

#### P5 실측 결과 (2026-12-21, 미커밋 작업 트리)

| 게이트 | 결과 |
|---|---|
| BUILD_S3 | ✅ RAM 104,220 B / Flash 1,539,292 B (P0와 동일 — 펌웨어 무변경) |
| UNIT | ✅ **7/7** PASS (`mock-reset` 신규: FSM 전이·비허용 400·dirty·fault 소진·reset 후 6개 엔드포인트 Deep Equal·미구현 0건) |
| E2E_SRC / E2E_DIST | ✅ 24/24 / ✅ 28/28 (회귀 없음) |
| E2E_ONLINE | ✅ **9/9** (O-2c 경합 회귀 추가 후 원본 서빙 headless 3회·배포본 서빙 1회 통과. 최초 8항목은 로컬 통과·CI 실패 → ⑦) |
| CONTRACTS / LINKS / SYNC | ✅ / ✅ / ✅ 0 drift |
| 고아 프로세스 | ✅ E2E 부모를 강제 종료(TerminateProcess)해도 Mock 자동 종료 (전 1 → 후 0), 게이트 실행 후 잔존 0 |
| `--add-revision` | ✅ 임시 복사본에서 6문서 기록(최신 행 위 삽입, 버전 v2.32→v2.33 등), `--rev-ver` 동일 값, 1개 문서 헤더 손상 시 exit 1·전 문서 무수정·임시 파일 잔존 0 |

**온라인 시나리오 (O-1~O-6)**: O-1 초기 로드(GET `/state` 200·`/ws/state` 수신·오프라인 어댑터 비활성) · O-2 Now Playing 카드 버튼으로 `ACTIVE→PAUSED→ACTIVE→COMPLETED` · O-2b COMPLETED에서 resume → 400 · O-3 설정 화면 `#log-maxEntries` 저장(`POST /system` → `/config/save`) 후 새로고침 유지 · O-4 `session/pause`에 409·503 주입 → 오류 토스트·상태 불변·후속 조작 정상 · O-5 reset → 초기 세션·설정 복원 + `/ws/state` 브로드캐스트 + UI 반영 · O-6 미구현 라우트 0건 · 콘솔 에러 0(주입 2건 제외)

**계획 대비 변경**: ① **비허용 전이 응답 409 → 400**: 설계(§2.8.1)는 409였으나 펌웨어 실제 응답이 `400 {"ok":false,"error":"not_active_or_already_paused"|"not_paused"}`이므로 Mock을 펌웨어에 맞춤(`stop`은 항상 200, 비활성 시 `ok:false`). fault 주입으로 409는 별도 검증. ② 미구현 기록은 P3와 같이 파일 대신 `GET /api/mock/unmocked`, 허용 목록은 fixture 파일로 분리. ③ stdin EOF 종료는 수동 실행 시 오동작을 피하려 **옵트인 `--exit-on-stdin-eof`**로 구현(E2E·`check_mock_reset`이 사용) — 이 과정에서 이전 실행이 남긴 고아 Mock 1개(PID 27104, `--dist`) 발견·종료. ④ `--online`은 기본 원본 서빙(빠른 디버깅), `--dist` 병용 시 배포본 서빙. ⑤ 세션 조작 시작은 `SNW.Api.startFixed()`(FE API 경유), 일시정지·재개·정지는 UI 버튼 클릭 — 대시보드와 전역 미니 플레이어에 `[data-action="pause"]`가 2개 있어 `.snw-card--nowplaying`으로 범위 한정. ⑥ `--add-revision` 대상은 CBD 6문서로 한정(분할 TEST_PLAN·README는 수동). ⑦ **FE 상태 경합 버그 발견·수정 (사용자 승인)**: CI 진단 타임라인 `GET /state 요청 → POST stop → WS COMPLETED → GET 응답 FIXED/ACTIVE` — `refreshNow()`가 요청 시점 스냅샷을 늦게 받아 더 새로운 WS 상태를 덮어써 화면이 '재생 중'으로 남음(O-5 reset도 동일). 실기(응답이 느린 ESP32)에서도 발생 가능. 수정: 요청 시각(단조 시계) 이후 `/ws/state`를 수신했으면 GET 응답 폐기(app_core gz +129 B, 합계 134,469 B strict PASS). 로컬은 순서가 엇갈리지 않아 자연 재현 불가 → `getState` 지연 주입 + 실제 WS 푸시로 결정적 회귀 O-2c 작성. ⑧ CI 산출물 업로드가 그동안 비어 있었음(upload-artifact v4.4+ 숨김 경로 제외) → `include-hidden-files: true`.

### P6 — 마감 동기화
- [x] 전체 게이트(`BUILD_S3`, `BUILD_C3`, `RESIDUAL`, `STAGING`, `CONTRACTS`, `LINKS`, `UNIT`, `E2E_SRC`, `E2E_DIST`, `E2E_ONLINE`, `FALLBACK`, `DIST_FRESH`, `SYNC`) 최종 실행 및 §3 최종 행 기록
- [x] 루트 `README_v0.0.6.kr.md` L42 경로(`test_device/`·G-12.x·도구 README 링크), L86-87 번들 설명(5청크·Minify·131.2 KB gz·예산 `strict`), uploadfs 훅 설명 갱신
- [x] `AUDIT_LOG_0204.md` §7.12에 0204_017 도구 체계 감사 10건 추가(SEC-WIFI-1·SEC-KEY-1·FE-RACE-1·TOOL-SCONS-1 등, 비밀값 미기재) + 목차 (과거 `P010_bundle` 기록 보존)
- [x] `graphify update . ; python tools/graphify_sync_docs.py` 실행
- [x] 문서 3종(`0204_017_10_req_001.md` R04, `0204_017_11_design_001.md` R11, 본 문서 R18) 상태 `✅ 구현 완료`, 체크리스트(`[x]`), 개정 이력 동기화 (요구사항서 메타의 구 경로 링크 `test/e2e_ui/` → `tools/test_e2e/` 정정)

#### P6 최종 게이트 (2026-12-21)

| 게이트 | 결과 |
|---|---|
| BUILD_S3 / BUILD_C3 | ✅ S3 RAM 104,220 B · Flash 1,539,292 B / ✅ C3 RAM 95,236 B · Flash 1,643,243 B — **P0 기준선과 바이트 동일** (C3는 P1 이후 펌웨어 무변경으로 증분 12초) |
| RESIDUAL | ✅ 허용 잔존(`.gitignore` 백업 경로 2행, 도구 README 이관 안내 1행, 계약 문서 개정 이력) 외 0건 |
| STAGING | ✅ 합계 134,567 B / 상한 147,774 B (91.1%, strict PASS — FE 경합 보완 반영 후) |
| FALLBACK | ✅ node 제외 `buildfs` exit 0, `[WARN] esbuild 미가용` 5청크, 예산 `strict→warn` 강등, 비밀값 복원 2건 |
| DIST_FRESH | ✅ FALLBACK 후 재스테이징 결과가 커밋본과 바이트 동일, 민감 키 검사 PASS |
| CONTRACTS / LINKS / SYNC | ✅ / ✅ / ✅ 0 drift |
| UNIT | ✅ 7/7 |
| E2E_SRC / E2E_DIST / E2E_ONLINE | ✅ 24/24 / ✅ 28/28 / ✅ 9/9, 잔존 Mock 프로세스 0 |

#### 0204_017 성과 요약 (P0 → P6)

| 항목 | P0 | P6 |
|---|---|---|
| 펌웨어 RAM/Flash (S3·C3) | 기준선 | 바이트 동일 (도구 개편이 펌웨어에 영향 없음) |
| FE 배포 gzip 합계 | 182,379 B | 134,567 B (−26.2%, esbuild Minify) |
| 번들 예산 | 판정 없음 | `strict` 자동 판정 (BUDGET §8.5.1 SSOT) |
| dist 결정성 | 매 빌드 바이트 변경 | 동일 입력 → 바이트 동일 (Linux/Windows), CI `DIST_FRESH` |
| 정적 게이트 | 개별 실행 | `run_unit_0204.py` 7단계 통합 |
| UI E2E | 원본 24항목 | 원본 24 + 배포본 28 + 온라인 9 (PR CI 자동) |
| 비밀값 | Wi‑Fi 비밀번호 Git 추적 | `.env` 분리 + pre-commit 검사 + ZIP 마스킹 |
| 발견·수정 결함 | — | FE 상태 경합(FE-RACE-1), SCons 경로(TOOL-SCONS-1) 등 AUDIT_LOG §7.12 10건 |

**P6 중 추가 발견 (푸시 후 CI `4591570`, run `50798849859`)**: 온라인 O-2가 1회 재발 — 1차 FE 수정(요청 시각 판정)이 `_fetch` GET dedupe로 **조작 이전에 보낸 요청이 재사용되는 경우**를 놓침(새 `refreshNow` 호출 시각이 실제 요청 시각보다 늦어 오래된 응답 반영). 보완: `refreshNow()` 자체 진행 상태 + 진행 중 재호출 시 종료 후 새 GET 1회 재조회(STATE v3.17 §6.4.4, AUDIT FE-RACE-1 갱신). O-2c를 dedupe 재현형으로 강화 → 수정 전·1차 수정본 FAIL / 2차 수정본 PASS(3회 연속) 확인. app_core gz +98 B. **최종 CI (`406768b`)**: PR UI E2E run `50799868591` ✅(`run_unit` 7/7·원본 24/24·배포본 28/28·온라인 9/9) · PR Build `50799868554` ✅ · Agent Guards `50799868581` ✅. 롤백 태그 `rollback/0204_017_p0_baseline`(→ `38831ad`) 원격 푸시 완료.

### 후속 과제 (본 범위 외, 설계서 §5.2) — ✅ 2026-12-21 처리 완료 (사용자 승인)
- [x] `agent-guards.yml` i18n/SSOT 개별 실행 → `run_unit_0204.py --only i18n,contracts`로 일원화 (SSOT 검사 `continue-on-error` 선택 → **필수**로 강화, 현행 통과 확인)
- [x] `docs/spec/0204-v001/W10_Web_Static_0204.cpp.md` L5 `P010_bundle`·`P000_common` → 5청크·Minify·`?v=` 내용 해시 + SPEC §5.4 링크
- [x] `build-and-flash` 스킬: 폐지 env `esp32-s3-n16r8` 명령 삭제·CI 역할 분담 명시, **검증 grep 3종 경로 정정**(`src/v0204/*.cpp` → `src/v0204/fw/**` — 기존에는 대상 파일이 없어 항상 0건으로 통과하던 무효 검사), 잔존 검사 패턴 `_0204\.` → 이전 버전 `_0203\.|v0203/`, B-2 주석 행 오탐 제외 (정정 후 실측: 잔존 0·B-2 0·A-2 0)
- [x] `ci_1_build_009.yml` 폐지 env `PREFERRED` 제거 — **PR CI는 `default_envs`(S3)만 빌드, C3 포함 전 env는 `release_v2.yml` 담당(사용자 결정)**. `ci_2_report_008.yml` 재현 명령을 실패 env 기준으로, SSOT 링크 `agent.md`(부재) → `AGENTS.md` 정정
- [x] `SPEC_0204.md` v2.33 §5.4.7·`BUDGET_0204.md` v3.18 §8.4 HTTP 요청 수 실측 현행화 — 첫 방문 정적 6·REST 5·WS 4(L3+ 5), 화면 전환 정적 0, 새로고침 HTML 1(`no-cache`, **304 미발생**)·번들 `max-age=3600` 캐시. 펌웨어 캐시 정책 개선(`immutable`)은 C++ 변경이라 별도 승인 과제로 기록
- [x] `pio_gzip_0204.py` 로그의 `—`(U+2014) 6곳 → `-` 치환, `tools-pipeline.md`에 "PlatformIO 훅 로그는 cp949 호환 문자만" 규칙 추가. **검증: `PYTHONIOENCODING` 없이 `buildfs` 출력을 파일로 리디렉션해도 정상 완료**(P4에서는 정지), 비밀값 복원·키 검사 PASS

**후속 처리 게이트 (2026-12-21)**: BUILD_S3 P0와 동일 · STAGING/DIST_FRESH ✅ · UNIT 7/7 · E2E 24/24·28/28·9/9 · CONTRACTS·LINKS·SSOT(`validate_contracts --strict`)·SYNC ✅

---

## §3. 게이트 기록표

| 시점 | BUILD (S3/C3) | RESIDUAL | STAGING / 번들 합계 | CONTRACTS / LINKS | UNIT | E2E_SRC | E2E_DIST | E2E_ONLINE | FALLBACK / DIST_FRESH | SYNC | 비고 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **P0 기준선** | ✅ S3 104,220/1,539,292 · C3 95,236/1,643,243 B | — | ✅ 182,379 B | ✅ / ✅ | — | ✅ 24/24 | — | — | — | ✅ 0 drift | 2026-12-21 실측 (상세: §2 P0) |
| **P1 완료** | ✅ 동일 (S3/C3) | ✅ | — | ✅ / ✅ | — | ✅ 24/24 | — | — | — | ✅ 0 drift | Native 제거·통폐합 (상세: §2 P1) |
| **P2 완료** | ✅ S3 동일 | — | ✅ 182,379 B (warn PASS) | ✅ / ✅ | ✅ 6/6 | — | — | — | — | ✅ 0 drift | 단위 러너·예산·D-13 (상세: §2 P2) |
| **P3 완료** | ✅ S3 동일 | — | — | ✅ / ✅ | ✅ 6/6 | ✅ 24/24 | ✅ 28/28 | — | — | ✅ 0 drift | 공통설정·Mock 코어·이중 E2E·CI (CI 실행은 푸시 후) |
| **P4 완료** | ✅ S3 동일 | ✅ | ✅ 134,340 B (strict PASS) | ✅ / ✅ | ✅ 6/6 | ✅ 24/24 | ✅ 28/28 | — | ✅ / ✅ | ✅ 0 drift | Minify·결정적 gzip·재기준선 (상세: §2 P4) |
| **P5 완료** | ✅ S3 동일 | — | — | ✅ / ✅ | ✅ 7/7 | ✅ 24/24 | ✅ 28/28 | ✅ 9/9 | — | ✅ 0 drift | Mock FSM·reset·fault·`--add-revision`·Runbook (상세: §2 P5) |
| **P6 최종** | ✅ S3 104,220/1,539,292 · C3 95,236/1,643,243 B (**P0와 바이트 동일**) | ✅ 0건 | ✅ 134,567 B (strict PASS) | ✅ / ✅ | ✅ 7/7 | ✅ 24/24 | ✅ 28/28 | ✅ 9/9 | ✅ / ✅ | ✅ 0 drift | 최종 회귀 (상세: §2 P6) |

---

## 개정 이력 (Revision History)

| 리비전 | 날짜 | 변경 범위 | 내용 |
|---|---|---|---|
| R21 | 2026-12-21 | 후속 과제 | 후속 과제 6건 처리(사용자 승인): agent-guards 일원화, 스킬 무효 검사 정정, CI env 정리(C3는 릴리스 담당), HTTP 요청 수 실측 현행화(SPEC v2.33·BUDGET v3.18), cp949 로그 문자 정리, W10 스펙 초안 |
| R20 | 2026-12-21 | §0, §2 P6 | P6 커밋 범위 기입, 최종 CI 통과·롤백 태그 원격 푸시 기록 |
| R19 | 2026-12-21 | §2 P6, §3 | P6 푸시 후 CI에서 FE 경합 재발 → `refreshNow` 진행 중 재호출 보완(STATE v3.17), O-2c dedupe 재현형 강화, 최종 수치 갱신(134,567 B) |
| R18 | 2026-12-21 | 메타, §0, §2 P6, §3 | **P6 완료 — 0204_017 구현 완료**: 최종 게이트 13종 통과(S3·C3 P0 바이트 동일), 루트 README·AUDIT_LOG §7.12 갱신, 성과 요약, P1 커밋 범위 기입, 문서 3종 상태 동기화 |
| R17 | 2026-12-21 | §0, §2 P5 | P5 커밋 범위 기입, CI 3차 통과 기록(온라인 9/9, 산출물 업로드 정상화 확인) |
| R16 | 2026-12-21 | §2 P5, §3 | P5 CI 1·2차 결과 기록, FE 상태 경합 버그(`refreshNow` 오래된 응답 덮어쓰기) 발견·수정(사용자 승인)·회귀 O-2c(온라인 9항목), STATE v3.16 §6.4.4, CI 산출물 업로드 누락 수정 |
| R15 | 2026-12-21 | §0, §2 P5, §3 | P5 완료 기록: Mock 세션 FSM(펌웨어 400 규약)·설정 저장·reset·fault·WS 브로드캐스트, `check_mock_reset`(UNIT 7/7), `--online` 8/8, `--add-revision`, TEST_PLAN G-12.1~12.4, Runbook·배포/롤백 체크리스트, 계획 대비 변경 6건(409→400, 옵트인 stdin EOF 종료·고아 프로세스 1건 정리 등) |
| R14 | 2026-12-21 | §0, §2 P4 | P4 커밋 해시 기입, PR #16 CI 결과 기록(DIST_FRESH 크로스 플랫폼 바이트 동일 확인, PR Build buildfs Minify·strict PASS) |
| R13 | 2026-12-21 | §0, §2 P4, §3, 후속 과제 | P4 완료 기록: esbuild Minify(합계 gz 182,379 → 134,340 B, −26.3%)·결정적 gzip·내용 해시 `?v=`·`--offline-only`·예산 `strict` 재기준선(147,774 B)·CI `npm ci`/`DIST_FRESH`/`V0204_STRICT_MINIFY`·CBD 6문서+분할 3종+README 개정·에이전트 설정, 게이트 전 항목 통과, 계획 대비 변경 7건(예산 강등 규칙, 첫 실패 중단, SCons `__file__` 결함 수정 등). R12 행 정렬 정정 |
| R12 | 2026-12-21 | §0, §2 P3, §3 | P2·P3 커밋 해시 기입, PR #16 CI 실행 결과 기록(PR UI E2E `50788511822`·PR Build `50788511724` 통과) |
| R11 | 2026-12-21 | §0, §2 P3, §3 | P3 완료 기록: 공통 설정·유틸, Mock API 코어(GET 24종 실측 확정), E2E `--dist` 28/28, `--changed`, `ci_4_ui_e2e_001.yml`(실행 확인은 푸시 후), 계획 대비 변경 4건 |
| R10 | 2026-12-21 | §0, §2 P2, §3 | 사용자 결정 반영: D-13 Wi‑Fi 자격 증명 분리 완료(UNIT 6/6), pre-commit 훅 설치, 로컬 산출물 삭제(v0202 ZIP 28개 — 승인 요청 시 7개로 오보고한 사실 기록), P2 완료 |
| R09 | 2026-12-21 | §0, §2 P2, §3 | P2 구현 결과 기록: 예산 모듈·통합 러너·구문/민감 키 검사기·`pio_gzip` 연동·ZIP 마스킹/보존·pre-commit 단계·문서 갱신 완료, 게이트 결과, `--no-i18n` 불필요 판명, 결정 대기 3건(D-13 Wi‑Fi 자격 증명, pre-commit 훅 미설치, 로컬 산출물 삭제) |
| R08 | 2026-12-21 | §1, §2 P2~P5, §3 | 빌드 게이트 운영 규칙 반영(사용자 지정): 단계 진행 중 `BUILD_S3`만 실행(P2~P5 게이트 항목 추가), `BUILD_C3`는 P6 최종 1회 |
| R07 | 2026-12-21 | §0, §2 P1, §3 | P1 완료 기록: 전 항목 체크, S3/C3 RAM·Flash 바이트 P0와 동일, RESIDUAL·CONTRACTS·LINKS·E2E_SRC·SYNC 통과, 계획 대비 변경 2건(`bundle-frontend` 복원 선행, L1_L5·L6_L8 개정 이력 추가) |
| R06 | 2026-12-21 | §0, §2 P0, §3 | P0 기준선 측정 완료 기록: S3/C3 RAM·Flash 바이트, 번들 6종 gz(합계 182,379 B)·P2 상한 확정, 정적 게이트·E2E 24/24, D-9 근거 실측, 잔존 승인 마커 회수 |
| R05 | 2026-12-21 | 메타, P1 | D-10 (B)·D-11·D-12 확정 반영: 조건부 항목을 확정 항목으로 전환(src 번들 추적 유지 + ignore 4종만 등록, `lm_spec_gen.py`·`split_test_plan_0204.py` 삭제), `split_test_plan` 문구 갱신 항목 제거 |
| R04 | 2026-12-21 | 메타, P1, P2 | 설계서 R05 §8 반영: P1 잔존 승인 마커 회수, 정리·통폐합 하위 항목(워크플로 백업 삭제, `update_graph` 정리, 워크플로 포인터화, sync 고아 정리, D-10~D-12 조건부 항목), P2 `validate_contracts --no-i18n`·오프라인 ZIP 보존 규칙·로컬 산출물 정리 |
| R03 | 2026-12-21 | 메타, §2 P1~P6, 후속 과제 | 설계서 R04 §3 영향도 반영: P1 ignore 5종 선반영·`approve_backend` 승인 마커·`contracts.md` 규약 정정·`regression` 워크플로 복원, P2 보안 대응(pre-commit·ZIP 마스킹·`security.md`)·stale 참조 정리, P4 캐시 버스팅 해시·`ci_1`/`release_v2` `npm ci`·**CBD 6문서 동시 개정 세부 항목**·실기 회귀 URL 정정·에이전트 설정 갱신, P5 TEST_PLAN §6 `G-12.x` 게이트·`contract-update` 스킬, P6 루트 README·AUDIT_LOG, 후속 과제 재편 |
| R02 | 2026-12-21 | 메타, §0~§3 | 설계서 R03(D-7~D-9 확정) 반영: Mock API 코어를 P3로 이동·P5는 확장만, P4에 결정적 gzip·스킬 갱신 추가, 게이트 `RESIDUAL`·`LINKS`·`FALLBACK`·`DIST_FRESH` 신설, P1 TEST_PLAN 절차를 직접 편집 + `--verify`로 교체(인덱스 L41/76/86·L9_L11 L412 추가), 라인 단위 작업 항목 구체화, 후속 과제 3건 분리 |
| R01 | 2026-12-21 | 신규 | `0204_017_10_req_001.md` (R02) 및 `0204_017_11_design_001.md` (R01) 기반 P0~P6 진행 계획·게이트·체크리스트 작성 |
