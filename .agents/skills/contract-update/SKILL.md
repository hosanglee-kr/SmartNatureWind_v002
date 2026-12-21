---
name: contract-update
description: "계약 문서(SPEC/CONTRACT/STATE/FLOW/BUDGET/TEST_PLAN) 동시 갱신이 필요한 변경(모듈 인터페이스, FSM 전이, 데이터 스키마, 동시성) 시 사용. 6문서를 같은 커밋으로 수정하고 commit_contracts_0204.py --dry-run --strict로 검증."
---

# 계약 문서 동시 갱신 워크플로

## 언제 사용
- 모듈 인터페이스 시그니처 변경
- FSM 상태/전이 변경
- JSON 스키마 변경
- 락/뮤텍스/위임 규약 변경
- API 엔드포인트 추가/변경

## 순서 (AGENTS.md 원칙 4)
1. 영향 문서 식별: SPEC → FLOW → CONTRACT → STATE → BUDGET → TEST_PLAN
2. 본문 수정
3. 각 문서 §개정 이력에 **동일 날짜** 기록 — 6문서 모두 개정할 때는 자동화 도구 사용:
   ```bash
   # 미리보기 (문서별 최신 버전 +1, 파일 무수정)
   python src/v0204/tools/commit_contracts_0204.py --add-revision "**제목 (작업 ID)**: 변경 요지" --author "Claude Code" --dry-run
   # 기록만 (커밋은 4·5단계 후 일괄)
   python src/v0204/tools/commit_contracts_0204.py --add-revision "..." --author "Claude Code" --revision-only
   ```
   - 버전을 6문서 동일 값으로 맞추려면 `--rev-ver vX.Y`
   - 일부 문서만 개정하거나 분할 `TEST_PLAN_L*`·`README_0204.md`는 수동으로 행 추가 (도구 대상 외)
   - 하나라도 표 해석에 실패하면 전 문서 무수정 + exit 1 → 표 헤더(`날짜`·`버전`·`변경 내용`·`작성자`) 확인
4. `python src/v0204/tools/commit_contracts_0204.py --dry-run --strict` 통과 확인 (+ TEST_PLAN 수정 시 `enhance_index_links_0204.py --verify`)
5. 문서+코드 **하나의 커밋**으로 반영

## 자주 놓치는 항목
- SPEC §5.1.4 (AI) / §5.4 (FE 자산)
- CONTRACT §7.15~7.18 (AI/Live/UI/AUDIT2)
- BUDGET §8.5 판정 표
- STATE §2.5 (Session ↔ runCtx FSM)

## 검증
- exit 0 필수
- 개정 이력 날짜/버전 일치
- 상대 경로 링크 유효성
