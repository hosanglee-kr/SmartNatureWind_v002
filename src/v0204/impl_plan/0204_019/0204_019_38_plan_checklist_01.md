# 0204_019_37 지식 그래프 고아 노드 정리 및 ADR 허브 정합화 — 진행 계획 및 체크리스트

| 항목 | 값 |
|---|---|
| 문서 ID / 파일 리비전 / 리비전 ID | `0204_019_38_plan_checklist` / `_01` / R01 |
| 최초 작성일 / 최종 수정일 | 2026-12-23 / 2026-12-23 |
| 상태 | 📝 작성 완료 — **STOP-2 승인 대기** |
| Refs 키 | `0204_019_37` (커밋 trailer `Refs` 값) |
| 근거 | [0204_019_37_prd_04.md](0204_019_37_prd_04.md) R08 (M 트랙 `prd_design` 겸용 — §3 REQ, §5 DS-01~DS-10) |
| 브랜치 | `chore/0204_019-graph-orphans` (`feat/0203_014`의 `d70b4c7`에서 분기) |
| 원칙 1 승인 | 2026-12-23 — ① 헤더 8개 익명 enum 22개 선언부 변환(DS-08) ② 헤더 4개 미사용 타입·별칭 5건 삭제(DS-09). 그 밖의 `.h`·`.cpp` 수정 금지 |
| 방법론 | [Agent SOP 적용본 `0204-R007-r09`](../Impl_method/0204_Impl_method_R007.md) |

범례: 📝 작성 중 · 📌 확정 · ⏳ 착수 대기 · 🔄 진행 · ✅ 구현 완료 · ⏸ 이연

---

## §0. 진행 현황

> **재개 정보** — STOP-1·STOP-3 확정(`DEC-019-37-01`~`16`), 원칙 1 승인, 문서 커밋 `a069ee8`. **STOP-2 승인 대기**(본 계획서와 prd §5 상세 설계 검토 후 P0부터 착수).
> 단계 순서는 위험이 낮은 도구 작업을 먼저 하고, 기준선을 잡은 뒤 소스를 바꾼다: P0(지표) → P1·P2(도구, 그래프 구조) → P3(C++, 재컴파일 1회) → P4(사용처 연결 — P3 이후 열거자가 타입에 붙은 상태에서 수행) → P5(보고서) → P6(FE) → P7(마감). 커밋 trailer `Phase`는 이 번호를 쓴다.

| 단계 | 내용 | DS | 상태 | 커밋 |
|---|---|---|:-:|---|
| P0 | 고아 지표·`--stage37` 추가, 기준선 저장, `BUILD_S3` 기준선 (도구만) | DS-03 | ⏳ | `a069ee8` (1건) |
| P1 | ADR 개념 노드 → 허브, `static` 메서드 선언 ↔ 정의 (도구만) | DS-01·DS-04 | ⏳ | — |
| P2 | 외부 타입 병합, 군집 이름 보정 — `BL-036` (도구만) | DS-02·DS-05 | ⏳ | — |
| P3 | 익명 enum 22개 변환 + C++ 미사용 선언 5건 삭제 (**원칙 1 승인 범위**, 재컴파일 1회) | DS-08·DS-09 | ⏳ | — |
| P4 | 사용처 연결 — 열거자 → 필드 → JS (도구만) | DS-07 | ⏳ | — |
| P5 | 보고서 재생성 (`graphify_hook.py`) | DS-06 | ⏳ | — |
| P6 | JS 미사용 함수 3건 삭제 + 번들 재생성 (FE 게이트) | DS-10 | ⏳ | — |
| P7 | 전체 게이트, 전후 수치, `BL-036` 해소, 레지스트리·백로그 갱신 (`BUILD_C3` 1회) | — | ⏳ | — |

---

## §1. 게이트

| 게이트 ID | 명령 | 통과 기준 | 적용 시점 |
|---|---|---|---|
| `GRAPH_CHK` | `python tools/graph_check.py metrics --stage37 <단계> --compare base_037` | exit 0, 해당 단계까지 `CRITERIA_37` 전부 PASS | 모든 단계 끝 |
| `GRAPH_CHK_30` | `python tools/graph_check.py metrics --stage P7` | 기존 `0204_019_26`·`30` 기준 회귀 없음 | P1·P2·P4·P7 |
| `GRAPH_DET` | `python tools/graph_check.py det` | 그래프·보고 동일 | P1·P2·P4·P7 |
| `GRAPH_Q` | `python tools/graph_check.py queries --compare base_037` | 판정 질의 3종 시작 노드 유지 | P2·P4·P7 |
| `BUILD_S3` | `pio run -e esp32-s3-zero -j 12` (`BypassSandbox: true`) | exit 0, RAM/Flash가 P0 기준선과 같음 | P0(기준선), P3 |
| `BUILD_C3` | `pio run -e esp32-c3-zero -j 12` | exit 0 | P7 1회 |
| `UNIT` | `python src/v0204/tools/test_unit/run_unit_0204.py` | 10/10 | P0·P3·P6·P7 |
| `STAGING` · `DIST_FRESH` | `python src/v0204/tools/pio_gzip_0204.py --no-zip` (+ `git diff --exit-code -- src/v0204/fe` 재실행 확인) | exit 0, 번들 예산 `strict` | P6·P7 |
| `E2E_SRC` · `E2E_DIST` | `node src/v0204/tools/test_e2e/e2e_ui_browser_check_0204.cjs [--dist]` | exit 0, 콘솔 에러 0 | P6 |
| `LINKS` | `python src/v0204/tools/enhance_index_links_0204.py --verify` ; `python tools/md_links.py check --baseline tools/md_links_baseline.json` | 둘 다 exit 0 | P7 |
| `SYNC` | `python tools/sync-agent-configs.py --check` | exit 0 | P7 (`.agents/` 변경 시) |

- 그래프 갱신은 `python tools/graphify_hook.py run`만 쓴다. `graphify update .` 단독 실행은 금지다.
- 동기화 실행 시간은 3초 이하를 유지한다(현재 1.48초, `GRAPH_CHK_30` P1 기준).

---

## §2. 단계별 체크리스트

### P0 — 지표·기준선 (DS-03)
- [x] 브랜치 `chore/0204_019-graph-orphans` 생성, prd `_04` 커밋(`a069ee8`)
- [ ] **STOP-2 승인**
- [ ] `graph_check.py`: `m_orphans()`에 분류 12종, `intended_leaf`·`review`를 추가하고 `compute_metrics()`에 연결
- [ ] `graph_check.py`: `m_community_names()`(`id_like`·`duplicated`·`generic`·`mismatch_main_file`) 추가
- [ ] `graph_check.py`: `--stage37`과 `CRITERIA_37` 추가, `--compare`에 `orphans` 증감표 추가
- [ ] 머리 주석 `기능 요약` 갱신 (`hdrchk`)
- [ ] 기준선 저장: `metrics --save base_037` · `queries --save base_037`
- [ ] 기준선 확인: `orphans.code = 721`, 분류 합계 = 721, `community_names.id_like = 5`
- [ ] `BUILD_S3` RAM/Flash 기준선 기록
- [ ] `UNIT` 10/10 · `GRAPH_CHK`(`--stage37 P0`)
- [ ] 커밋: `chore(graph): 고아 지표·0204_019_37 판정 기준 추가` (`Phase: P0`)

### P1 — ADR 개념 노드·`static` 메서드 연결 (DS-01·DS-04)
- [ ] `sync_adr_hubs()`: `file_type = concept`인 `ADR-n` 노드 ID를 허브 소스에 추가
- [ ] `sync_cpp_defs()`: `existing` 경로에서 선언 → 기존 정의 노드 `implemented_in` 연결, `rep["linked_existing"]` 추가
- [ ] `graphify_hook.py run` → `GRAPH_CHK`(`--stage37 P1`): `docref` 0, 허브 3, `method_decl` ≤ 모호 건수
- [ ] `GRAPH_CHK_30` · `GRAPH_DET` 통과
- [ ] ADR 링크 집합이 바뀌므로 `metrics --save base_037_p3a` 재저장
- [ ] 커밋(도구) + 커밋(`graphify-out`, `Refs: none`)

### P2 — 외부 타입 병합·군집 이름 보정 (DS-02·DS-05, `BL-036`)
- [ ] `merge_external_types()`: 같은 `norm_label`의 소스 없는 노드 병합, 링크 재지정·중복 제거
- [ ] `fix_community_names()`: ID형·범용 허브 → 주 파일명, 중복 이름 구분, `renamed` 보고
- [ ] `GRAPH_CHK`(`--stage37 P2`): `id_like`·`duplicated`·`generic` 0, 외부 중복 0
- [ ] `mismatch_main_file` 변화 기록(기준 37/138)
- [ ] `GRAPH_CHK_30` · `GRAPH_DET` · `GRAPH_Q` 통과
- [ ] 커밋(도구) + 커밋(`graphify-out`)

### P3 — 익명 enum 변환·C++ 미사용 선언 삭제 (DS-08·DS-09, 원칙 1 승인 범위)
- [ ] `.agents/state/backend-approval.json` 승인 마커 생성(`approve_backend.py`)
- [ ] DS-08: 스크래치 폴더의 일회성 스크립트로 22개 변환 → diff 44줄(여는 줄·닫는 줄)만 바뀌었는지 확인
- [ ] DS-08: `WF10_WiFiMgr_0204.h:67` 클래스 내부 enum 변환 확인
- [ ] DS-09: 삭제 직전에 `grep -rnw`로 5개 이름의 사용 0건 재확인 → `A20_Const_Sch_0204.h`(2) · `C10_Config_0204.h`(2) · `A40_Com_Utils_0204.h`(1) 삭제, 관련 주석 정리
- [ ] `BUILD_S3`: exit 0, RAM/Flash가 P0 기준선과 같음
- [ ] `graphify_hook.py run` → `GRAPH_CHK`(`--stage37 P3`): `fixed_labels = 0`, 파일 노드 L1
- [ ] `UNIT` 10/10
- [ ] 승인 마커 해제
- [ ] 커밋: `refactor(fw): 익명 enum을 이름 있는 enum으로 변환·미사용 선언 삭제` + 커밋(`graphify-out`)

### P4 — 사용처 연결 (DS-07)
- [ ] `_body_index()`: 주석·문자열 마스킹, C++(`.cpp` 정의·헤더 인라인)·JS 본문 범위, 본문 → 노드 대응
- [ ] T1 `uses_enum` → 실행 시간·`GRAPH_Q` 확인
- [ ] T2 `uses_field` → 실행 시간·`GRAPH_Q` 확인(3초 초과 시 `.cpp`로 범위 축소, 시작 노드가 바뀌면 중단하고 STOP-3)
- [ ] T4 JS `calls` → 확인
- [ ] `GRAPH_CHK`(`--stage37 P4`): `enum_member` ≤ 30, `class_field` ≤ 100
- [ ] `GRAPH_CHK_30` · `GRAPH_DET` · `GRAPH_Q` 통과
- [ ] 커밋(도구) + 커밋(`graphify-out`)

### P5 — 보고서 재생성 (DS-06)
- [ ] `graphify_hook.py`: `regen_report()` 추가, `run` 순서 변경, 대체 경로(경고 블록)
- [ ] `graphify_hook.py run` 2회: 두 번째 실행에서 `graphify-out/` 변경 없음
- [ ] `GRAPH_CHK`(`--stage37 P5`): 보고서 수치 = `graph.json`, 빈 라벨 표기 0, 금지 명령 안내 0
- [ ] 대체 경로 시험: `regen_report()`에 예외를 강제로 넣어 경고 블록이 들어가는지 확인(커밋하지 않음)
- [ ] 머리 주석 갱신
- [ ] 커밋(도구) + 커밋(`graphify-out`)

### P6 — JS 미사용 함수 삭제 (DS-10)
- [ ] 삭제 직전에 3개 이름 재검색(HTML·JS, 번들 제외)
- [ ] `999.app.js` `isUploading()` · `120.ui.chart.js` `_drawSeries()` · `040.api.js` `setControlMode()` 삭제
- [ ] `STAGING` → `fe/dist`·번들 변경분 확인
- [ ] `E2E_SRC` · `E2E_DIST` · `UNIT`
- [ ] `graphify_hook.py run`
- [ ] 커밋: 원본 + 번들 + `fe/dist` 한 커밋(`DIST_FRESH`) + 커밋(`graphify-out`)

### P7 — 마감
- [ ] `GRAPH_CHK`(`--stage37 P7`): `orphans.code ≤ 300`, 전후 비교표를 §3에 기록
- [ ] `GRAPH_CHK_30` · `GRAPH_DET` · `GRAPH_Q` · `UNIT` · `LINKS` · `DIST_FRESH`
- [ ] `BUILD_C3` 1회
- [ ] 백로그: `BL-036` 해소 이력으로 이동(측정값 포함)
- [ ] 진행 현황 레지스트리 갱신(문서·코드 상태, 최종 확인일)
- [ ] prd `_04` 상태 ✅, 개정 이력
- [ ] 태그·병합은 사용자 요청 시

---

## §3. 실행 기록 (게이트·수치)

| 단계 | 게이트 | 결과 | 비고 |
|---|---|---|---|
| P0 | STOP-1·STOP-3 / 문서 | ✅ | `DEC-019-37-01`~`16` 확정, 원칙 1 승인, prd `_04` R09, 커밋 `a069ee8` |

### 기준선 (`d70b4c7`, Phase 0 실측)

| 지표 | 값 |
|---|---:|
| 노드 / 링크 | 3,670 / 10,744 |
| 전체 고아 / 코드 고아 | 1,024 / 721 |
| ADR `docref` 고아 / 허브 | 6 / 3 |
| `static` 메서드 선언 고아 | 72 |
| 열거자 고아 / 필드 고아 (그중 `CL_*` 사용처 연결 가능) | 97 / 290 (192) |
| 소스 없는 노드 고아 (중복 라벨분) | 82 (45) |
| 군집 이름 ID형 / 같은 이름 반복 | 5 / 14종 |
| 동기화 실행 시간 | 1.48초 |

---

## 개정 이력

| 리비전 | 날짜 | 구분 | 내용 |
|---|---|---|---|
| R01 | 2026-12-23 | 최초 작성 | prd `_04` R09(DS-01~DS-10) 기준 단계 P0~P7(숫자 연번 — `plan_sync` trailer 규칙), 게이트, 단계별 체크리스트, 기준선 표 작성. STOP-2 승인 대기 |
