# 잔여 백로그 정리 (`0204_020`·`080`·`090` 무관 항목) — 진행 계획 및 체크리스트

| 항목 | 값 |
|---|---|
| 문서 ID / 파일 리비전 / 리비전 ID | `0204_019_25_plan_checklist` / `_01` / R03 |
| 최초 작성일 / 최종 수정일 | 2026-12-22 / 2026-12-23 |
| 상태 | ✅ 완료 (2026-12-23, `done/0204_019_23` · `feat/0203_014` 병합) |
| Refs 키 | `0204_019_23` (사용자 지정 파일명 — 커밋 trailer `Refs` 값) |
| 근거 | [0204_019_23_prd_01.md](0204_019_23_prd_01.md) R03 · [0204_019_24_design_01.md](0204_019_24_design_01.md) R02 |
| 브랜치 / 롤백 태그 | `chore/0204_019-backlog-cleanup` / `rollback/0204_019_23_p0_baseline` (P0에서 생성) |
| 방법론 | [Agent SOP 적용본 `0204-R007-r06`](../Impl_method/0204_Impl_method_R007.md) |

범례: 📝 작성 중 · 📌 확정 · ⏳ 착수 대기 · 🔄 진행 · ✅ 구현 완료 · ⏸ 이연

---

## §0. 진행 현황

> **재개 정보** — **작업 단위 완료(2026-12-23).** 커밋 `6ada5a3`·`5cc6321`·`25ee85c`·`090f848` + 마감 커밋, 태그 `done/0204_019_23`, `feat/0203_014` `--no-ff` 병합.

| 단계 | 내용 | 설계(DS) | 요구사항 | 상태 | 커밋 |
|---|---|---|---|:-:|---|
| P0 | 롤백 태그, 기준선 게이트 | — | — | ✅ | — |
| P1 | 문서 정리: 운영 루틴 체크박스, 실기 옵션 안내(스킬·`AGENTS.md`) | DS-02·06 | REQ-02·06 | ✅ | `090f848` (1건) |
| P2 | 실기 도구: `e2e_stage8_4.py` `urllib` 전환·S5 정정·`--suite stack` | DS-03·04·05(도구) | REQ-03·04, NFR-01 | ✅ | `5cc6321` (1건) |
| P3 | `/diag` 계측(C++)·FE 진단 표시·계약 7종(제목·`/diag`·T-178·안내·이력) + 실기 측정 | DS-01·02·05 | REQ-01·02·05, NFR-02·04 | ✅ | `25ee85c` (1건) |
| P4 | SOP 지원 도구 2종·CI 단계·적용본 `r07` | DS-07 | REQ-07 | ✅ | `090f848` (1건) |
| P5 (Pn) | `BUILD_C3`, 최종 게이트, 백로그·진행 현황 마감(도구 사용), 병합 | DS-08 | REQ-08 | ✅ | — |

---

## §1. 게이트

| 게이트 ID | 명령 | 통과 기준 | 적용 시점 |
|---|---|---|---|
| `BUILD_S3` | `pio run -e esp32-s3-zero -j 12` | exit 0, RAM/Flash 증가 기록 | P0, P3, P5 |
| `BUILD_C3` | `pio run -e esp32-c3-zero -j 12` | exit 0 | P5 (1회) |
| `UNIT` | `python src/v0204/tools/test_unit/run_unit_0204.py` | 7/7 | P0, P2, P3, P5 |
| `STAGING` | `python src/v0204/tools/pio_gzip_0204.py --no-zip` | exit 0, 번들 예산 strict | P3, P5 |
| `E2E_SRC` / `E2E_DIST` | `node src/v0204/tools/test_e2e/e2e_ui_browser_check_0204.cjs [--dist]` | 실패 0 | P3 / P5 |
| `DIST_FRESH` | 커밋 후 `pio_gzip_0204.py --no-zip` → `git diff --exit-code -- src/v0204/fe` | exit 0 | P5 |
| `CONTRACTS` | `python src/v0204/tools/commit_contracts_0204.py --dry-run --strict` | exit 0 | P0, P3, P5 |
| `LINKS` | `python src/v0204/tools/enhance_index_links_0204.py --verify` | exit 0 | P0, P1, P3, P5 |
| `SYNC` | `python tools/sync-agent-configs.py --check` | exit 0 | P0, P1, P4, P5 |
| `PYCOMPILE` | `python -m py_compile <변경 .py>` | exit 0 | P2, P4 |
| `DOCCHK` | `grep -c -- "- \[ \]" src/v0204/impl_plan/0204_012/0204_012_40_agent_01.md` → 0 · 4곳 `--suite` 안내 · 6종 제목 `(v` 0건 | 기준 충족 | P1, P3 |
| `SECRETS` | `python src/v0204/tools/test_unit/check_offline_secrets_0204.py --staged` | 위반 0 | 커밋 전 |
| `DEVICE` | `e2e_stage8_4.py <IP>`(시스템 Python, 키 있음·없음), `--suite stack`, `e2e_phase2.py --suite base` | 7/7, 측정값 기록, 10/10 | P2, P3 |
| `LINT` | `python tools/plan_sync.py --lint-range main..HEAD` (시작점 `trailer_since`=`1710cf3`, 예외 `tools/trailer_lint_allow.txt`) | 오류 0 | P4, P5 |

---

## §2. 단계별 체크리스트

### P0 — 기준선
- [x] `rollback/0204_019_23_p0_baseline` 태그
- [x] `BUILD_S3`(RAM/Flash 기준선), `UNIT`, `CONTRACTS`, `LINKS`, `SYNC`

### P1 — 문서 정리 (DS-02·06)
- [x] `0204_012_40_agent_01.md` §5 체크박스 8건 → 일반 목록 + 주석
- [x] 스킬 `regression-run` §2 옵션·`SNW_API_KEY` 안내 → `sync-agent-configs.py`
- [x] `AGENTS.md` §4 회귀 실행 행 `[--suite …]`
- [x] `DOCCHK`(체크박스 0), `LINKS`, `SYNC`

### P2 — 실기 도구 (DS-03·04·05 도구)
- [x] `requests` → `urllib` 응답 래퍼(`_Resp`·`_http`), 8곳 교체, stdout UTF-8 재설정
- [x] S5: 202 직후 즉시 2차 `POST`, `429` + 본문 `rate limited` 판정(`ai_busy` 구분), 판정 후 첫 job 폴링 정리, 경과 ms 출력
- [x] `--suite stack`: 부하 전후 `/diag` 비교(펌웨어 반영 전에는 `stack_hwm` 없음 → SKIP 출력), `/config` 부하 응답 본문 미출력
- [x] `tools/README.md` 의존성·옵션 갱신
- [x] `PYCOMPILE`, `UNIT`
- [x] `DEVICE`: 시스템 Python(cp949 콘솔)으로 7/7, S5 연속 3회 PASS

### P3 — `/diag` 계측·FE·계약·실측 (DS-01·02·05)
- [x] C++ `routeDiag()` `stack_hwm`·`stack_task` 추가 → `BUILD_S3`
- [x] FE 진단 화면 1행, 오프라인 모의 2곳 → `STAGING`, `E2E_SRC`
- [x] 계약: 6종 제목 버전 제거, SPEC §5.1.7 `/diag`, BUDGET §3 `/diag` 1행·§5 `async_tcp` 실측, TEST_PLAN_L9_L11 §3.10 T-178·L3 범위·요약 표·§3.5 L23 `--suite` 안내, TEST_PLAN 인덱스 L16·L38 범위·L41·L76 명령, 6종+L9_L11 개정 이력
- [x] 낡은 범위 표기 정정: `AGENTS.md` L36, `.agents/rules/contracts.md` L40 → T-114~T-178 (`SYNC`)
- [x] 업로드(`upload`) → `/diag` `stack_task == "async_tcp"` 확인
- [x] `e2e_stage8_4.py --suite stack` 측정 → 판정(`stack_hwm` ≥ 819 B 유지 / 미만 신규 `BL`), 총 스택 크기 출처 확인(F-10)
- [x] `DEVICE` 회귀: `e2e_stage8_4.py` 7/7, `e2e_phase2.py --suite base` 10/10
- [x] `CONTRACTS`, `LINKS`, `DOCCHK`(제목 `(v` 0건, `--suite` 4곳), `UNIT`

### P4 — SOP 지원 도구 (DS-07)
- [x] `tools/plan_sync.py` (기본·`--write`·`--check`·`--lint-range`, trailer 파서: 복수 `Refs`·`Phase` 범위·`—`)
- [x] `tools/progress_audit.py` (그룹 누락·체크박스·ID 참조·집계·`--run-checks`·`--check`)
- [x] `tools/trailer_lint_allow.txt` (초기 `ce61bf3`), 검사 시작점 `trailer_since`=`1710cf3`
- [x] `agent-guards.yml`: `fetch-depth: 0`, trailer lint(PR)·audit(경고) 단계
- [x] 적용본 `0204-R007-r07`(§0 `plan_sync`·`audit_tool`·`trailer_since`, §5.2 `LINT`, §P P-09·P-12) + `AGENTS.md` §7·`.agents/rules/impl_method.md` 인용 리비전 → `SYNC`
- [x] `PYCOMPILE`, `LINT`(`main..HEAD` 오류 0 — 도입 이후 42건 통과, `ce61bf3` 예외), `progress_audit.py` 현재 문서 대상 실행 결과 확인

### P5 (Pn) — 마감 (DS-08)
- [x] `BUILD_C3`, `STAGING`, `E2E_DIST`, `CONTRACTS`, `LINKS`, `UNIT`, `SYNC`, `LINT`
- [x] 백로그 해소 이동(7건, 판정 명령 결과) — `progress_audit.py --run-checks`로 재판정(`BL-030` 자동, 나머지 6건 근거 수동 판정)
- [x] 진행 현황 대시보드 재집계(`progress_audit.py` 출력 기준) — P1 0·P2 1·P3 2·DEC 3, 경고 0
- [x] `plan_sync.py --write`로 §0 커밋 열 생성 — 도구 첫 실사용(P1~P4 자동 기입, P5는 마감 커밋 자신이라 `—`), PRD·설계·계획 `✅`
- [x] 커밋 → `DIST_FRESH` → `done/0204_019_23` 태그 → `feat/0203_014` `--no-ff` 병합 — 2026-12-23 사용자 요청, 본 마감 커밋 직후 수행(결과는 진행 현황 점검 이력)

---

## §3. 게이트 기록표

| 일시 | 단계 | 게이트 | 결과 | 비고 |
|---|---|---|---|---|
| 2026-12-23 | P0 | 롤백 태그 | ✅ | `rollback/0204_019_23_p0_baseline` → `599dd1b` |
| 2026-12-23 | P0 | `BUILD_S3` | ✅ exit 0, 경고 0 | RAM 104,380 B (31.9%) · Flash 1,544,324 B (81.3%) |
| 2026-12-23 | P0 | `UNIT`·`CONTRACTS`·`LINKS`·`SYNC` | ✅ | UNIT 7/7 |
| 2026-12-23 | P1 | `DOCCHK`·`SYNC` | ✅ | `0204_012_40_agent_01.md` `- [ ]` 0건, 스킬·`AGENTS.md` §4 안내 |
| 2026-12-23 | P2 | `PYCOMPILE` | ✅ | `e2e_stage8_4.py` (`requests` 0건, `urllib` 래퍼) |
| 2026-12-23 | P2 | `DEVICE` (구 펌웨어) | ✅ 7/7 | 시스템 Python(Git Bash 콘솔)로 실행 성공, S5 2차 요청 81 ms → `429 rate limited`, S5 연속 3/3 PASS(24~28 ms), `--suite stack` SKIP(필드 없음) |
| 2026-12-23 | P3 | `BUILD_S3` | ✅ exit 0, 경고 0 | RAM 104,380 B (변화 0) · Flash 1,544,464 B (**+140 B**) |
| 2026-12-23 | P3 | `STAGING`·`E2E_SRC` | ✅ | 번들 예산 strict PASS, E2E 24/24 |
| 2026-12-23 | P3 | 업로드 | ✅ | COM5 펌웨어만(LittleFS 미업로드 — 설정 초기화 방지, FE는 E2E로 확인) |
| 2026-12-23 | P3 | `/diag` 실기 | ✅ | `{"stack_hwm":13780,"stack_task":"async_tcp"}` — F-8 가정 확인. 기존 BUDGET 할당 기재 4,096 B는 실측과 모순 → 라이브러리 설정값으로 정정 |
| 2026-12-23 | P3 | T-178 (`--suite stack`) | ✅ | 부하 전 13,748 B → 부하 20초 후 **13,396 B** (`/config` 158·`/user_profiles` 204·`/state` 227회 + AI 202, 오류 0) ≥ 819 B → 상향 불필요, `BL-028` 해소 근거 |
| 2026-12-23 | P3 | `DEVICE` 회귀 | ✅ | `e2e_stage8_4.py` 1차 6/7(회귀 "바다 바람" 502 — Gemini 업스트림 일시 오류) → 재실행 7/7, `e2e_phase2.py --suite base` 10/10 |
| 2026-12-23 | P3 | `CONTRACTS`·`LINKS`·`UNIT`·`SYNC`·`DOCCHK` | ✅ | 6종 제목 `(v` 0건, `--suite` 안내 L9_L11 6·TEST_PLAN 6·스킬 3·AGENTS 1, 이력 SPEC v2.36·FLOW v3.17·STATE v3.20·CONTRACT v3.19·BUDGET v3.21·TEST_PLAN v4.16·L9_L11 v1.10 |
| 2026-12-23 | P4 | `PYCOMPILE` | ✅ | `tools/plan_sync.py`, `tools/progress_audit.py` |
| 2026-12-23 | P4 | `LINT` 1차 | ❌ 오류 5 | 과거 커밋 `Phase: prd`·`design`·`method` → 설계 F-23, 파서에 문서 단계값 허용·`Refs: none` Phase 비검사 반영(P-12) |
| 2026-12-23 | P4 | `LINT` | ✅ 오류 0·경고 0 | `main..HEAD` — 시작점 `1710cf3`(적용본 `trailer_since` 자동 판독) 이후 42건 검사, 예외 1건(`ce61bf3`) |
| 2026-12-23 | P4 | `plan_sync` 실사용 | ✅ | `0204_018` plan: 실제 커밋 판독(P3 `db83429`·P4 `23ec84e` 등), `0204_019_12` plan: 수기 표기와 형식 차이 6행 보고(범위 일치) |
| 2026-12-23 | P4 | `progress_audit --run-checks` | ✅ 경고 0 | 그룹 12/12, 대시보드 집계 일치(P1 0·P2 1·P3 9·DEC 3), `BL-030` 해소 조건 충족, `BL-020` 미해소. 1차 결함 2건 수정(인라인 ``` 펜스 오판·빈 출력 −1) |
| 2026-12-23 | P4 | CI·적용본 | ✅ | `agent-guards.yml` `fetch-depth: 0`·trailer lint(PR)·audit(경고) — YAML 문법 검사 통과. 적용본 `0204-R007-r07`(§0 `plan_sync`·`audit_tool`·`trailer_since`, §5.2 `LINT`, §P P-09·P-12), `AGENTS.md`·규칙 인용 갱신 |
| 2026-12-23 | P4 | `UNIT`·`LINKS`·`SYNC` | ✅ | UNIT 7/7 |
| 2026-12-23 | P5 | `BUILD_C3` | ✅ exit 0 | RAM 95,396 B (29.1%) · Flash 1,648,881 B (86.8%, 1x 마감 대비 +172 B), `W10_Web_Routes_System` 경고 0 |
| 2026-12-23 | P5 | `STAGING`·`E2E_DIST` | ✅ | 번들 예산 strict PASS, E2E_DIST 28/28 |
| 2026-12-23 | P5 | `CONTRACTS`·`LINKS`·`UNIT`·`SYNC`·`LINT` | ✅ | UNIT 7/7, LINT 오류 0·경고 0 |
| 2026-12-23 | P5 | 백로그·대시보드 | ✅ | 7건 해소 이동, `progress_audit` 집계 = 대시보드(P1 0·P2 1·P3 2·DEC 3), 경고 0 |

---

## 개정 이력

| 리비전 | 날짜 | 구분 | 내용 |
|---|---|---|---|
| R01 | 2026-12-22 | 최초 작성 | 설계 R01 기반 P0~P5, 게이트(`LINT` 신설), 체크리스트 |
| R02 | 2026-12-23 | 영향도 반영 | 설계 R02 기준: S5 판정(`rate limited`)·연속 3회, `--suite stack` 출력 보안·판정 819 B, 계약 위치(§3.10 T-178·L23·L41·BUDGET §3), 낡은 범위 정정, `LINT` 시작점·예외 목록, 적용본 `trailer_since`·`LINT`·P-12 |
| R03 | 2026-12-23 | P5 마감 | P0~P5 실측 기록, 백로그 7건 해소, 상태 `✅`. 남은 항목: 커밋 후 `plan_sync --write`·태그·병합 |
