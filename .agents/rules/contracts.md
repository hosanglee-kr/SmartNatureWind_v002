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


