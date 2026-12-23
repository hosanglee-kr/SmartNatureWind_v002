---
name: regression-run
description: "v0204 회귀 테스트 실행. TEST_PLAN L1~L11 레이어별 항목, 릴리스 차단 필수 세트, e2e_stage8_4.py·e2e_phase2.py 디바이스 자동화 및 e2e_ui_browser_check_0204.cjs 웹 UI Playwright 자동화. 사용자가 '회귀 돌려', 'T-1 검증', '릴리스 게이트', 'UI 점검' 등을 요청할 때 사용."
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
- **합격 판정 기준**: 원본 24항목·배포본 28항목·온라인 9항목 100% PASS 및 브라우저 콘솔 에러 0건(온라인은 의도 주입 오류 제외) — TEST_PLAN §6 `G-12.2~G-12.4`
- 온라인 O-6 미구현 라우트 허용 목록: `src/v0204/tools/test_e2e/fixtures/online_unmocked_allow_0204.json` (현행 빈 목록). 새 FE 호출로 실패하면 Mock에 GET 응답을 추가하거나, D-4 범위 밖이면 사유와 함께 허용 목록에 등록
- Mock 서버 단독 기동: `python src/v0204/tools/test_e2e/mock_api_0204.py --port 0 [--dist]` → `POST /api/mock/reset`, `POST /api/mock/fault {"path","status","count"}`
- 배포본 검증 전에 `python src/v0204/tools/pio_gzip_0204.py --no-zip`으로 dist를 최신화한다.

## 1-1. 통합 정적 게이트 (장치·브라우저 불필요, G-12.1)
```bash
python src/v0204/tools/test_unit/run_unit_0204.py            # 7단계: i18n·contracts·js-src·js-dist·secrets·budget·mock-reset
python src/v0204/tools/test_unit/run_unit_0204.py --changed  # 로컬 변경분만 (CI 사용 금지)
```

## 2. 하드웨어 / 디바이스 통신 E2E 회귀 테스트
실제 ESP32 보드가 네트워크에 연결되어 있을 때 실행합니다 (CI 자동 실행 대상 아님).

```bash
# Stage 8 AI 시나리오 S1~S7 + 회귀 5대 액션 (T-114·T-115·T-117 일부 판정만 대응 - 전 항목 대응 아님, 0204_019_28 §3)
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
  - docstring 첫 줄: `T-xxx` 또는 범위 `T-xxx~T-yyy`(여러 개는 `·`/`,`) + `:` 제목. T-항목과 **판정이 같은** 시험에만 붙인다(부분 대응은 붙이지 않음)
  - 둘째 줄 `대상:`(선택): 검증 대상 함수·파일을 쉼표로 나열(`CL_X::m`·`MOD::sym`·파일명)
  - `check('T-158a …')` 첫 인자의 T-ID도 인정. 시험·보조 함수 안의 `/경로` 문자열은 라우트 연결(`calls_api`)이 된다
  - 그래프에서 확인: `graphify path "T-178" "routeDiag" --undirected` (시험 연결은 시험 함수에서 나가는 방향이라 `--undirected` 필요)

## 3. CBD 계약 문서 검증 게이트
```bash
python src/v0204/tools/commit_contracts_0204.py --dry-run --strict
python src/v0204/tools/enhance_index_links_0204.py --verify
```

## 4. 회귀 항목 원문
- 레이어별 T-항목: `src/v0204/docs/contracts/TEST_PLAN_L1_L5_0204.md` / `TEST_PLAN_L6_L8_0204.md` / `TEST_PLAN_L9_L11_0204.md` (해당 L 파일만 Read)
- 릴리스 게이트·매트릭스: `TEST_PLAN_0204.md` §4, §6
