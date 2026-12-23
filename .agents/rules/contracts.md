---
trigger: glob
globs: "src/v0204/docs/**/*.md"
description: "스펙·계약·검증 문서(docs/) 작성·수정 규칙 — 계층·단일 정의·통합 이력·표준 양식·검사"
---

# 스펙·계약·검증 문서 규칙

## 1. 계층·폴더
| 계층 | 폴더 | 문서 |
|---|---|---|
| L0 색인·이력 | `src/v0204/docs/` | `README_0204.md`(문서 목록·정의 소유 표·변경 영향 매트릭스·모듈↔파일 지도·기능 지도·용어집), `CHANGELOG_0204.md`(통합 변경 이력) |
| L1 스펙 | `docs/specification/` | `SPEC_0204.md`·`API_0204.md`·`ADR_0204.md` |
| L2 계약 | `docs/contracts/` | `FLOW`·`STATE`·`CONTRACT`·`BUDGET` — **기존 절 번호를 다시 매기지 않는다**(결번 허용) |
| L3 검증 | `docs/verification/` | `TEST_PLAN_0204.md`(게이트·매트릭스·T-항목 카탈로그)·`TEST_MANUAL_L*_0204.md` 3종(수동·미구현 절차) |
| 보관 | `docs/history/` | 옛 문서별 개정 이력·감사 이력·마일스톤·이동 대응표(`MOVE_MAP_0204.md`)·스펙 통폐합 대응표 — 현행 아님, 그래프·형식 검사 제외 |

- 재편 전 위치(`SPEC §5.1.4`, `TEST_PLAN_L9_L11_0204.md#…`)는 `python tools/md_links.py where "<옛 위치>"`로 새 위치를 찾는다.

## 2. 단일 정의 + 링크
- 대상(엔드포인트·필드·락·태스크 값·예산·T-항목)마다 **정의는 소유 문서 한 곳**에만 둔다. 소유는 [README 정의 소유 표](../../src/v0204/docs/README_0204.md#2-정의-소유-표)가 원천이다.
- 다른 문서는 요약 한두 줄과 링크만 둔다. 값이 두 곳에 있으면 소유 문서 값을 남기고 나머지는 링크로 바꾼다(어긋나면 `BL` 등록).

## 3. 변경 절차 (AGENTS.md 원칙 4)
1. 소유 문서 절을 고친다.
2. [README §3 변경 영향 매트릭스](../../src/v0204/docs/README_0204.md#3-변경-영향-매트릭스)에서 함께 볼 문서를 확인해 해당하는 곳만 고친다.
3. 시험이 바뀌면: 자동 시험은 시험 코드 docstring 첫 줄 `T-n: 제목`, 수동·미구현은 TEST_MANUAL `### T-n 제목` 절 → `python tools/test_catalog.py --write`.
4. `CHANGELOG` 1행: `python src/v0204/tools/commit_contracts_0204.py --add-revision "요약" --targets "문서 §절" --refs "작업 ID" [--rev-ver same] --revision-only`
5. 검사: `python src/v0204/tools/test_unit/run_unit_0204.py --only docfmt,catalog,hdrchk,contracts` · `python tools/md_links.py check`
6. 문서 + 코드 + `CHANGELOG`를 **같은 커밋**으로. pre-commit이 `commit_contracts_0204.py --dry-run --strict`를 돌리고, 계약 문서만 있고 `CHANGELOG`가 없으면 막는다(exit 3).

## 4. 통합 변경 이력 (CHANGELOG)
- 문서 세트 버전 `CBD vMAJOR.MINOR`. 의미가 바뀌는 변경 1건(커밋 묶음) = MINOR +1, 문서 체계 재편 = MAJOR +1, 표기·형식 정정 = 같은 버전(`--rev-ver same`).
- 새 행은 맨 위. 문서 본문에는 버전·날짜·도입 시점을 쓰지 않는다(메타 표 `세트 버전`이 CHANGELOG 첫 행을 가리킴). 문서별 개정 이력 절은 두지 않는다.
- CHANGELOG 행 본문에도 괄호 시점 태그(`(0204_0xx)` 등)를 쓰지 않는다(`DOCFMT` `F09`).

## 5. 표준 양식
### 5.1 머리말·제목
- 순서: `# 제목`(1행, 버전·시점 태그·이모지 없음) → 메타 표(`계층`·`목적`·`소유 대상`·`세트 버전`) → `## AI 빠른 참조` → `## 목차` → `## 1. …`
- 절 번호와 제목 단계를 맞춘다: `## N.` · `### N.M` · `#### N.M.K`. H5 이상 금지.
- 시점 태그(`(v2.3)`·`(Phase 2)`·`(Stage 10)`·`(0204_0xx)`·`(신규)`)를 제목·본문에 쓰지 않는다. 관리 ID(`ADR-1`·`F-05`·`T-46`)는 쓴다.

### 5.2 항목 템플릿
| 항목 | 형식 |
|---|---|
| API 엔드포인트 | `#### <메서드> <경로>` → 목적 → `**대상 코드**:` → 요청 표 → 응답 표 → 오류 → 동시성·예산(링크만) |
| ADR | `### ADR-n <제목>` → 표 `상태`·`결정`·`근거`·`결과·영향`·`관련 코드` |
| T-항목(TEST_MANUAL) | `### T-n <제목>` → `**구분**: 수동\|미구현\|자동` · `**대상 코드**:` → 사전 조건 → 절차 → 기대 결과. 자동 항목은 자동 판정 밖의 `**보충 판정**`만 둔다 |

### 5.3 코드 참조 표기
- 파일 `` `파일명` ``, 메서드 `` `CL_X::method()` ``, 여러 파일에 있는 전역·정적 심볼 `` `모듈::이름` ``(예: `` `CT10::s_stateMutex` ``), API `` `/api/v001/…` `` 또는 짧은 경로.
- **정의 절**(표가 있는 `###` 절)에는 첫 문단 다음 줄에 `**대상 코드**: <표기> · <표기>`를 둔다(그래프 `defines` 연결). `.css` 파일은 그래프 노드가 없으므로 화면 동작을 맡은 JS·도구 참조를 함께 적는다.
- 절 참조는 `<문서 약칭> §<번호>`(예: `STATE §2`, `API §4`). 문서 사이 링크는 `docs/` 안에서 상대 경로, 앵커는 GitHub 규칙.

### 5.4 크기 상한(경고)
- 문서 40KB, `##` 절 12KB를 넘으면 `DOCFMT` 경고(`S01`·`S02`). 게이트는 통과하며, 반복되면 분할한다.

## 6. T-항목·카탈로그
- 카탈로그(TEST_PLAN §5)는 `tools/test_catalog.py --write`가 만든다 — **손으로 고치지 않는다**.
- 구분: 시험 코드에 T-ID가 있으면 `자동`, 사람이 기기·환경을 물리적으로 조작하거나 감각으로 판정해야 하면 `수동`, 그 밖은 `미구현`(`BL-038`).
- 자동 항목의 정의는 카탈로그 행(제목 = 시험 docstring 첫 줄). 문서 기대값을 일부만 판정하면 TEST_MANUAL에 `**자동 판정**`·`**보충 판정**`을 남긴다. 판정이 없는 시험에는 T-ID를 붙이지 않는다.

## 7. 검사 도구·규칙 코드
| 도구 | 명령 | 규칙 코드 |
|---|---|---|
| 문서 형식 | `python src/v0204/tools/test_unit/check_doc_format_0204.py [--paths …\|--all\|--self-test]` | `F01`~`F11`, `S01`·`S02`, `D01`(같은 문장 중복)·`D02`(README 목록 ↔ AGENTS.md §2) |
| 링크 | `python tools/md_links.py check\|rewrite\|where "<옛 위치>"` | `L01` 파일 없음 · `L02` 앵커 없음 |
| 시험 카탈로그 | `python tools/test_catalog.py --check\|--write` | `C01` 최신 아님 · `C02` 시험 T-ID 정의 없음 · `C03` 제목 정의 중복 |
| 머리 주석 | `python src/v0204/tools/test_unit/check_src_header_0204.py [--files …] [--diff-base REF]` | `H01`~`H06`, `H09` |
| 계약 커밋 | `python src/v0204/tools/commit_contracts_0204.py --dry-run --strict` | exit 0 정상 · 1 문서 누락 · 2 Git 오류 · 3 CHANGELOG 행 없음 |
| 한 번에 | `python src/v0204/tools/test_unit/run_unit_0204.py --only docfmt,catalog,hdrchk,contracts` | — |

- 출력은 모두 `[도구] <등급> <코드> <파일>:<줄> — <문제> — <고치는 법>` 한 줄 한 문제, 끝에 요약. 오류가 있을 때만 exit 1.
- CI(`ci_4_ui_e2e_001.yml`)는 `run_unit` 전체를 돌리므로 위 검사가 PR마다 적용된다.
