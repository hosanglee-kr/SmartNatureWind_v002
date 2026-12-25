---
name: contract-update
description: "스펙·계약 문서(SPEC/API/ADR/FLOW/STATE/CONTRACT/BUDGET) 변경이 필요한 작업(모듈 인터페이스, API, FSM 전이, 설정 스키마, 락·동시성, 예산) 시 사용. README §3 변경 영향 매트릭스로 소유 문서를 고르고, 시험 T-ID·카탈로그를 맞추고, CHANGELOG 1행을 같은 커밋으로 남긴 뒤 run_unit·commit_contracts --dry-run --strict로 검증."
---

# 계약 문서 갱신 워크플로 (AGENTS.md 원칙 4)

## 언제 사용
- API 엔드포인트 추가·변경, 응답 필드·상태 코드 변경
- 설정·NVS 스키마, 핀맵 변경
- FSM 상태·전이, Pause/Stop Reason 변경
- 락·태스크 경계·위임 규약 변경
- 예산(WCET·스택·RAM·번들) 값 갱신, 설계 결정(ADR)
- 파일 추가·역할 변경(소스 머리 주석 + `SPEC §3`)

## 순서
1. **소유 문서 찾기** — 대상(엔드포인트·필드·락·태스크 값·예산·T-항목)의 정의가 있는 문서는 [README §2 정의 소유 표](../../../src/v0204/docs/README_0204.md#2-정의-소유-표)로 확인한다. 옛 절 번호만 알면 `python tools/md_links.py where "SPEC §5.1.4"`.
2. **소유 문서 절을 고친다** — 정의는 한 곳에만. 다른 문서에는 요약 한두 줄과 링크만 둔다. 정의 절에는 `**대상 코드**:` 줄을 유지한다(표준 양식: `.agents/rules/contracts.md` §5).
3. **영향 문서 확인** — [README §3 변경 영향 매트릭스](../../../src/v0204/docs/README_0204.md#3-변경-영향-매트릭스)의 "반드시 갱신"은 같은 커밋에서, "해당 시 갱신"은 해당할 때만 고친다.
4. **시험 맞추기** — 자동 시험은 시험 코드 docstring 첫 줄을 `T-n: 제목`으로, 수동·미구현은 TEST_MANUAL의 `### T-n 제목` 절(`**구분**`·`**대상 코드**` 줄 포함)을 고친다. 새 번호는 카탈로그의 다음 번호를 쓴다.
5. **카탈로그 재생성** — `python tools/test_catalog.py --write` (TEST_PLAN §5는 손으로 고치지 않는다).
6. **CHANGELOG 1행**:
   ```bash
   python src/v0204/tools/commit_contracts_0204.py --add-revision "요약" --targets "API §4, STATE §2" --refs "0204_0xx_yy" --revision-only
   # 표기·형식 정정이면 같은 세트 버전 유지
   python src/v0204/tools/commit_contracts_0204.py --add-revision "요약" --rev-ver same --targets "…" --refs "…" --revision-only
   ```
   - 세트 버전 `CBD vMAJOR.MINOR`: 의미 변경 = MINOR +1(기본), 체계 재편 = MAJOR +1, 정정 = `--rev-ver same`.
   - 행 본문에 괄호 시점 태그(`(0204_0xx)`·`(Phase 2)`)를 쓰지 않는다 — `DOCFMT F09`로 실패한다. 작업 ID는 `--refs`에.
   - 문서 본문에는 버전·날짜·개정 이력 절을 두지 않는다.
7. **검사**:
   ```bash
   python src/v0204/tools/test_unit/run_unit_0204.py --only docfmt,catalog,hdrchk,contracts
   python tools/md_links.py check --baseline tools/md_links_baseline.json
   python src/v0204/tools/commit_contracts_0204.py --dry-run --strict
   ```
8. **커밋** — 문서 + 코드 + `CHANGELOG`를 **하나의 커밋**으로. 계약 문서만 있고 `CHANGELOG`가 없으면 pre-commit이 막는다(exit 3). 그 뒤 `python tools/graphify_hook.py run`.

## `commit_contracts_0204.py` 동작 요약
| 옵션 | 의미 |
|---|---|
| `--add-revision TEXT` | CHANGELOG 이력 표 맨 위에 1행 추가 |
| `--targets` · `--refs` | 행의 "대상 문서·절"·"근거" 열 |
| `--rev-ver VER\|same` | 세트 버전 지정(미지정 시 MINOR +1) |
| `--revision-only` | 기록만 하고 스테이징·커밋 생략(권장 — 커밋은 직접) |
| `--dry-run --strict` | 문서 존재·CHANGELOG 동반 여부 검증(CI 게이트) |

종료 코드: `0` 정상 · `1` 문서 누락·표 해석 실패 · `2` Git 오류 · `3` 계약 문서 변경에 CHANGELOG 행 없음 · `130` 중단.

## 자주 놓치는 항목
- API 응답 필드를 바꾸고 FE 소비 코드(`fe/src/html_v0204/js/`)와 번들 재생성(`pio_gzip_0204.py`)을 빠뜨림
- 새 락·태스크를 추가하고 `CONTRACT §2` 인벤토리·`§5` 락 순서, `BUDGET §1`·`§5` 스택을 빠뜨림
- 새 FSM 전이를 `STATE §2`에만 적고 `FLOW` 시퀀스를 빠뜨림
- 번들 크기를 바꾸고 `BUDGET §8.5` 판정 표를 빠뜨림
- 소스 파일을 추가하고 머리 주석(`관련 문서`)·`SPEC §3`·`README §5`를 빠뜨림

## 검증 기준
- 위 검사 모두 exit 0, `md_links` 기준선 밖 끊긴 링크 0
- `test_catalog.py --check` 최신
