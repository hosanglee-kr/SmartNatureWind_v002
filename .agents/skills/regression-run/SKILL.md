---
name: regression-run
description: "v0204 회귀 테스트 실행. TEST_PLAN §5 T-항목 카탈로그(자동·수동·미구현)·TEST_MANUAL 절차, 릴리스 차단 필수 세트, e2e_stage8_4.py·e2e_phase2.py 디바이스 자동화 및 e2e_ui_browser_check_0204.cjs 웹 UI Playwright 자동화. 사용자가 '회귀 돌려', 'T-1 검증', '릴리스 게이트', 'UI 점검' 등을 요청할 때 사용."
---

# 회귀 테스트 실행

> 도구 위치: `src/v0204/tools/test_e2e/`(브라우저 UI), `src/v0204/tools/test_device/`(실기 장치). 카탈로그: `src/v0204/tools/README.md`

## 1. 프론트엔드 / 웹 UI Playwright E2E 점검
PC 데스크톱(1280x800) 및 안드로이드 모바일(412x915) 환경에서 반응형 레이아웃, 3탭 전환, 드로어 인터랙션, 터치 타깃, 콘솔 에러를 점검합니다.

```bash
# Node.js 직접 실행 (권장)
node src/v0204/tools/test_e2e/e2e_ui_browser_check_0204.cjs

# 배포본(fe/dist) 검증: Mock API + index.html?prod (온라인 경로)
node src/v0204/tools/test_e2e/e2e_ui_browser_check_0204.cjs --dist

# 온라인 시나리오: Mock 세션 FSM(ACTIVE→PAUSED→ACTIVE→COMPLETED)·상태 경합 회귀·설정 저장 유지·fault 409/503·reset (9항목)
node src/v0204/tools/test_e2e/e2e_ui_browser_check_0204.cjs --online          # 원본 서빙
node src/v0204/tools/test_e2e/e2e_ui_browser_check_0204.cjs --online --dist   # 배포본 서빙

# 또는 윈도우 원클릭 스크립트
src\v0204\tools\test_e2e\run_ui_check_0204.bat [--dist]
```
- **결과 산출물**: `src/v0204/tools/.tmp/latest_e2e_src/`, `latest_e2e_dist/`, `latest_e2e_online/` (스크린샷, gitignore)
- **합격 판정 기준**: 원본 24항목·배포본 28항목·온라인 9항목 100% PASS 및 브라우저 콘솔 에러 0건(온라인은 의도 주입 오류 제외) — TEST_PLAN §3 `G-12.2~G-12.4`
- 온라인 O-6 미구현 라우트 허용 목록: `src/v0204/tools/test_e2e/fixtures/online_unmocked_allow_0204.json` (현행 빈 목록). 새 FE 호출로 실패하면 Mock에 GET 응답을 추가하거나, D-4 범위 밖이면 사유와 함께 허용 목록에 등록
- Mock 서버 단독 기동: `python src/v0204/tools/test_e2e/mock_api_0204.py --port 0 [--dist]` → `POST /api/mock/reset`, `POST /api/mock/fault {"path","status","count"}`
- 배포본 검증 전에 `python src/v0204/tools/pio_gzip_0204.py --no-zip`으로 dist를 최신화한다.

## 1-1. 통합 정적 게이트 (장치·브라우저 불필요, G-12.1)
```bash
python src/v0204/tools/test_unit/run_unit_0204.py            # 10단계: i18n·contracts·js-src·js-dist·secrets·budget·mock-reset·docfmt·catalog·hdrchk
python src/v0204/tools/test_unit/run_unit_0204.py --changed  # 로컬 변경분만 (CI 사용 금지)
```

## 2. 하드웨어 / 디바이스 통신 E2E 회귀 테스트
실제 ESP32 보드가 네트워크에 연결되어 있을 때 실행합니다 (CI 자동 실행 대상 아님).

```bash
# Stage 8 AI 시나리오 S1~S7 + 회귀 5대 액션 (T-114·T-115·T-117은 일부만 자동 판정 — 나머지는 TEST_MANUAL `**보충 판정**`)
# --suite 015: TC-05~07 실기 측정 / --suite stack: T-178 async_tcp 스택 여유
python src/v0204/tools/test_device/e2e_stage8_4.py <DEVICE_IP> [--suite base|015|all|stack] [--soak N] [--state-max-ms MS]

# T-158 ~ T-168 (Phase 2 L12 회귀) / T-169 ~ T-177 (규칙 스마트 쾌적, --suite 019 약 30분)
python src/v0204/tools/test_device/e2e_phase2.py <DEVICE_IP> [--suite base|019|all] [--period-wait SEC]
```
- 기기에 REST API 키가 설정된 경우 환경 변수 `SNW_API_KEY`로 전달한다(값은 출력·기록하지 않음).
- 보드 REST 응답에 `geminiApiKey`가 포함될 수 있으므로 전체 JSON을 그대로 출력하지 않는다 (`security.md`).
- **시험 함수 표기 규약 (0204_019_26 DS-10)** — 지식 그래프가 시험 ↔ T-항목 ↔ 코드를 연결하는 근거:
  ```python
  def test_t158_pir_pause_resume():
      """T-158: ENV_PAUSED 진입/해제 (PIR)
      대상: CL_CT10_ControlManager::checkTriggers, CL_CT10_ControlManager::feedPIR
      """
  ```
  - docstring 첫 줄: `T-xxx` 또는 범위 `T-xxx~T-yyy`(여러 개는 `·`/`,`) + `:` 제목. T-항목 기대값을 **판정하는** 시험에만 붙인다. 일부만 판정하면 T-ID를 붙이고 나머지는 TEST_MANUAL 해당 절에 `**자동 판정**`·`**보충 판정**`으로 남긴다(카탈로그 절차 열 `[보충]`). 판정이 없는 시험(환경 노출 확인 등)에는 T-ID를 붙이지 않는다
  - 둘째 줄 `대상:`(선택): 검증 대상 함수·파일을 쉼표로 나열(`CL_X::m`·`MOD::sym`·파일명)
  - `check('T-158a …')` 첫 인자의 T-ID도 인정. 시험·보조 함수 안의 `/경로` 문자열은 라우트 연결(`calls_api`)이 된다
  - 시험을 추가·변경하면 `python tools/test_catalog.py --write`로 카탈로그(TEST_PLAN §5)를 다시 만든다
  - 그래프에서 확인: `graphify path "T-178" "routeDiag" --undirected` (시험 연결은 시험 함수에서 나가는 방향이라 `--undirected` 필요)

## 3. CBD 계약 문서 검증 게이트
```bash
python src/v0204/tools/commit_contracts_0204.py --dry-run --strict
python src/v0204/tools/enhance_index_links_0204.py --verify
python src/v0204/tools/test_unit/run_unit_0204.py --only docfmt,catalog,contracts
```

## 4. 회귀 항목 원문
- 항목 목록·구분: [TEST_PLAN §5 카탈로그](../../../src/v0204/docs/verification/TEST_PLAN_0204.md#5-t-항목-카탈로그) — T-ID·제목·구분(자동·수동·미구현)·시험 위치·절차 링크
- 자동 항목: 카탈로그의 시험 함수(docstring)가 정의. `[보충]` 표시가 있으면 TEST_MANUAL 해당 절의 보충 판정도 수행
- 수동·미구현 절차: `src/v0204/docs/verification/TEST_MANUAL_L1_L5_0204.md`(T-1~T-45) / `TEST_MANUAL_L6_L8_0204.md`(T-46~T-113) / `TEST_MANUAL_L9_L11_0204.md`(T-114~T-178) — 해당 절만 Read
- 게이트·릴리스 조건: TEST_PLAN §3 · 매트릭스·릴리스 차단 필수 세트: TEST_PLAN §4
- 옛 위치(`TEST_PLAN_L9_L11_0204.md#…`)는 `python tools/md_links.py where "<옛 위치>"`
