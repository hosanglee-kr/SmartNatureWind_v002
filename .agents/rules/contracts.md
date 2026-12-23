---
trigger: model_decision
description: "계약 문서(SPEC/CONTRACT/STATE/FLOW/BUDGET/TEST_PLAN/README) 수정 시 적용"
---

# 계약 문서 수정 규칙 (CBD)

## 개정 절차 (AGENTS.md 원칙 4)
인터페이스/FSM/스키마/동시성 변경 시 **반드시 6문서 동시 갱신**:

1. `SPEC_0204.md` — 사양, 스키마, 상수, 핀맵
2. `FLOW_0204.md` — 부팅/제어 파이프라인
3. `CONTRACT_0204.md` — 태스크/락/공유 자원 규약
4. `STATE_0204.md` — 단일 Writer, FSM, 플래그
5. `BUDGET_0204.md` — WCET/스택/블로킹 예산
6. `TEST_PLAN_0204.md` — 회귀 시나리오

## 개정 이력 필수
- 각 문서 §개정 이력 테이블에 **동일 날짜/버전**으로 기록
- 커밋은 문서+코드 원자적

## 커밋 전 검증
```bash
python src/v0204/tools/commit_contracts_0204.py --dry-run --strict
```

## 문서 내 상호 참조 링크 표기

- 섹션 참조: `[§N.M](상대경로#anchor)` — 프로젝트 루트 기준
- 문서 참조: `[문서명](상대경로)` — 예: `[SPEC §5.1.4](src/v0204/docs/contracts/SPEC_0204.md#514-ai-제어-...)`
- 자기 문서 내 참조: `[§N.M](#anchor)`
- 앵커 자동 생성: `python src/v0204/tools/enhance_index_links_0204.py --verify`로 검증

## TEST_PLAN 분할 규약 (Phase C)

| 레이어 | 파일 | 범위 |
|---|---|---|
| L1~L5 | `TEST_PLAN_L1_L5_0204.md` | T-1~T-45 (기본 회귀) |
| L6~L8 | `TEST_PLAN_L6_L8_0204.md` | T-46~T-113 (Batch G~I, Phase 1~6) |
| L9~L11 | `TEST_PLAN_L9_L11_0204.md` | T-114~T-178 (Stage 8/9, Phase 2, 규칙 스마트 쾌적, 진단·자원) |
| 인덱스 | `TEST_PLAN_0204.md` | 개요/매트릭스/게이트/트러블슈팅 |

- 회귀 실행 시 해당 L 파일만 Read
- 신규 T-항목 추가: 해당 분할 파일(`TEST_PLAN_L*_0204.md`)에 **직접 추가**하고, 인덱스(`TEST_PLAN_0204.md`)의 매트릭스·게이트를 함께 갱신
- 분할 도구 `split_test_plan_0204.py`는 폐기됨(0204_017) — 인덱스는 분할 전 원본이 아니므로 재분할 불가
- 편집 후 `python src/v0204/tools/enhance_index_links_0204.py --verify` 필수



## 재편 표준 (0204_019_30 진행 중 — "완성 문서"부터 적용)

> 문서 재정비(`0204_019_30`) 중에는 위 절(6문서·문서별 개정 이력·분할 규약)이 아직 유효하다. 아래 표준은 재편이 끝난 문서(`check_doc_format_0204.py`의 `DOCFMT_TARGETS`)부터 적용하며, 재편 마감(P6)에서 이 파일 전체를 새 체계로 다시 쓴다. 근거: [설계서](../../src/v0204/impl_plan/0204_019/0204_019_31_design_01.md) DS-02·DS-04·DS-08·DS-17.

### 계층·폴더
| 계층 | 폴더 | 문서 |
|---|---|---|
| L0 색인·이력 | `src/v0204/docs/` | `README_0204.md`(문서 목록·정의 소유 표·변경 영향 매트릭스·용어집), `CHANGELOG_0204.md`(통합 변경 이력) |
| L1 스펙 | `docs/specification/` | `SPEC_0204.md`·`API_0204.md`·`ADR_0204.md` |
| L2 계약 | `docs/contracts/` | `FLOW`·`STATE`·`CONTRACT`·`BUDGET` — **기존 절 번호를 다시 매기지 않는다**(결번 허용) |
| L3 검증 | `docs/verification/` | `TEST_PLAN_0204.md`(카탈로그 포함)·`TEST_MANUAL_L*_0204.md`(수동·미구현 절차) |
| 보관 | `docs/history/` | 문서별 옛 개정 이력·감사 이력·마일스톤·이동 대응표(그래프·형식 검사 제외) |

### 머리말·제목
- 순서: `# 제목`(1행, 버전·시점 태그·이모지 없음) → 메타 표(`계층`·`목적`·`소유 대상`·`세트 버전`) → `## AI 빠른 참조` → `## 목차` → `## 1. …`
- 절 번호와 제목 단계를 맞춘다: `## N.` · `### N.M` · `#### N.M.K`. H5 이상 금지. 개정 이력 절·"버전:" 안내 줄을 두지 않는다
- 시점 태그(`(v2.3)`·`(Phase 2)`·`(Stage 10)`·`(0204_0xx)`·`(신규)`)를 제목·본문에 쓰지 않는다. 관리 ID(`ADR-1`·`F-05`·`T-46`)는 쓴다

### 항목 템플릿
| 항목 | 형식 |
|---|---|
| API 엔드포인트 | `#### <메서드> <경로>` → 목적 → `**대상 코드**:` → 요청 표 → 응답 표 → 오류 → 동시성·예산(링크만) |
| ADR | `### ADR-n <제목>` → 표 `상태`·`결정`·`근거`·`결과·영향`·`관련 코드` |
| T-항목(TEST_MANUAL) | `### T-n <제목>` → `**구분**: 수동\|미구현` · `**대상 코드**:` → 사전 조건 → 절차 → 기대 결과 |

### 코드 참조 표기
- 파일 `` `파일명` ``, 메서드 `` `CL_X::method()` ``, 여러 파일에 있는 전역·정적 심볼은 `` `모듈::이름` ``(예: `` `CT10::s_stateMutex` ``), API `` `/api/v001/…` `` 또는 짧은 경로
- **정의 절**(소유 문서의 표가 있는 `###` 절)에는 첫 문단 다음 줄에 `**대상 코드**: <표기> · <표기>`를 둔다(그래프 `defines` 연결)
- 절 참조는 `<문서 약칭> §<번호>`(예: `STATE §2`, `API_0204 §4`). 문서 사이 링크는 `docs/` 안에서 상대 경로

### 크기 상한(경고)
- 문서 40KB, `##` 절 12KB를 넘으면 `DOCFMT` 경고(`S01`·`S02`). 게이트는 통과하며, 반복되면 분할한다

### 검사 도구·규칙 코드
| 도구 | 명령 | 규칙 코드 |
|---|---|---|
| 문서 형식 | `python src/v0204/tools/test_unit/check_doc_format_0204.py [--paths …\|--all\|--self-test]` | `F01`~`F11`, `S01`·`S02`, `D01`·`D02` (파일 머리 설명) |
| 링크 | `python tools/md_links.py check\|rewrite\|where "<옛 위치>"` | `L01` 파일 없음 · `L02` 앵커 없음 |
| 시험 카탈로그 | `python tools/test_catalog.py --check\|--write` | `C01` 최신 아님 · `C02` 코드 T-ID 문서 없음 · `C03` 제목 정의 중복 |
| 머리 주석 | `python src/v0204/tools/test_unit/check_src_header_0204.py [--files …] [--diff-base REF]` | `H01`~`H06`, `H09` |
| 한 번에 | `python src/v0204/tools/test_unit/run_unit_0204.py --only docfmt,catalog,hdrchk,contracts` | — |

- 출력은 모두 `[도구] <등급> <코드> <파일>:<줄> — <문제> — <고치는 법>` 한 줄 한 문제, 끝에 요약
