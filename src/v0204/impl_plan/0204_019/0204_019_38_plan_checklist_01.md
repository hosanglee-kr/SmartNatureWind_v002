# 0204_019_37 지식 그래프 고아 노드 정리 및 ADR 허브 정합화 — 진행 계획 및 체크리스트

| 항목 | 값 |
|---|---|
| 문서 ID / 파일 리비전 / 리비전 ID | `0204_019_38_plan_checklist` / `_01` / R05 |
| 최초 작성일 / 최종 수정일 | 2026-12-23 / 2026-12-23 |
| 상태 | 🔄 P6 진행 — P0~P5 완료 |
| Refs 키 | `0204_019_37` (커밋 trailer `Refs` 값) |
| 근거 | [0204_019_37_prd_04.md](0204_019_37_prd_04.md) R13 (M 트랙 `prd_design` 겸용 — §3 REQ, §4.1 단계, §5 DS-01~DS-12, §6 영향도) |
| 브랜치 | `chore/0204_019-graph-orphans` (`feat/0203_014`의 `d70b4c7`에서 분기) |
| 원칙 1 승인 | 2026-12-23 — ① 헤더 8개 익명 enum 22개 선언부 변환(DS-08) ② 헤더 4개 미사용 타입·별칭 5건 삭제(DS-09). 그 밖의 `.h`·`.cpp` 수정 금지 |
| 방법론 | [Agent SOP 적용본 `0204-R007-r09`](../Impl_method/0204_Impl_method_R007.md) |

범례: 📝 작성 중 · 📌 확정 · ⏳ 착수 대기 · 🔄 진행 · ✅ 구현 완료 · ⏸ 이연

---

## §0. 진행 현황

> **재개 정보** — STOP-1·STOP-3 확정(`DEC-019-37-01`~`16`), 원칙 1 승인, 문서 커밋 `a069ee8`·`3d6ce99`. **STOP-2 승인(2026-12-23)**. P0 완료(`912d2af`·`5dc86c2`) — 기준선 `metrics_base_037`·`queries_base_037`(`src/v0204/tools/.tmp/graph_check/`), S3 RAM 104,508 / Flash 1,546,084 B. P1 완료(`9f71489`·`f60feac`), P2 완료(`5edea8c`), P3 완료(`d2bbb57`·`999f379`), 기준선 `base_037_p1`~`p3`. `graphify-out/`은 P6까지 미커밋(E4). **P4 STOP-3 확정**(`DEC-019-37-17` ① — T2 제외, 코드 고아 목표 ≤ 510, T2는 `BL-050`). P4 완료, 기준선 `base_037_p4`(코드 고아 501). P5 완료(`0d42344`) — 보고서를 동기화 후 그래프로 재생성. 다음: P6 마감.
> 순서: 안전장치·지표 먼저(P0) → 도구로 그래프 구조 정리(P1·P2) → 소스 변경을 한 블록으로(P3, 빌드 1회) → 사용처 연결(P4, P3 빌드 대기 중 코딩 시작) → 보고서(P5) → 마감(P6, C3 빌드 대기 중 문서 갱신). 커밋 trailer `Phase`는 이 번호를 쓴다.

| 단계 | 내용 | DS | 상태 | 커밋 |
|---|---|---|:-:|---|
| P0 | 고아 지표·`--stage37`·`det` 이름 비교 추가, FE 상수 파서 선행 보강, 기준선 저장 (`BUILD_S3` 기준선 백그라운드) | DS-03·DS-11 | ✅ | `a069ee8`..`5dc86c2` (5건) |
| P1 | ADR 개념 노드 → 허브, `static` 메서드 선언 ↔ 정의 (도구만) | DS-01·DS-04 | ✅ | `9f71489`..`f60feac` (2건) |
| P2 | 외부 타입 병합, 군집 이름 보정 — `BL-036` (도구만) | DS-02·DS-05 | ✅ | `5edea8c` (1건) |
| P3 | **소스 블록**: 익명 enum 22개 변환 + C++ 미사용 선언 5건 삭제(**원칙 1 승인 범위**) + JS 미사용 함수 3건 삭제 — 재컴파일·번들·E2E·그래프 재생성 각 1회 | DS-08·DS-09·DS-10 | ✅ | `d2bbb57`..`999f379` (2건) |
| P4 | 사용처 연결 — 열거자 → JS (도구만, 필드는 `DEC-019-37-17` ①로 제외) | DS-07 | ✅ | P4 커밋 (1건) |
| P5 | 보고서 재생성 (`graphify_hook.py`) | DS-06 | ✅ | `0d42344` (1건) |
| P6 | 안내 문서 갱신, 전체 게이트, 전후 수치, `BL-036` 해소, 레지스트리·백로그 (`BUILD_C3` 1회, 백그라운드) | DS-12 | ⏳ | — |

---

## §1. 게이트

| 게이트 ID | 명령 | 통과 기준 | 적용 시점 |
|---|---|---|---|
| `GRAPH_GATE` (묶음) | `python tools/graph_check.py metrics --stage P7 --stage37 <Pk> --compare <기준> && python tools/graph_check.py det && python tools/graph_check.py queries --compare base_037` | 세 명령 모두 exit 0 — 기존 `0204_019_26`·`30` 기준(`--stage P7`) 회귀 없음 + `CRITERIA_37` 해당 단계까지 PASS + 그래프·보고·군집 이름 표 결정성 + 판정 질의 3종 시작 노드 유지 (약 16초) | P0(기준선)·P1·P2·P3·P4·P5·P6 |
| `BUILD_S3` | `pio run -e esp32-s3-zero -j 12` (`BypassSandbox: true`, 백그라운드, 로그는 스크래치 폴더) | exit 0, 빌드 로그의 RAM/Flash 사용 바이트가 P0 기준선과 같음(`.pio/` 열람 금지 규칙으로 `firmware.bin`은 직접 보지 않음) | P0(기준선), P3 |
| `BUILD_C3` | `pio run -e esp32-c3-zero -j 12` (백그라운드) | exit 0 | P6 1회 |
| `UNIT` | `python src/v0204/tools/test_unit/run_unit_0204.py` (12초) / 도구 단계는 `--only hdrchk` (2초) | 10/10 / exit 0 | 전체: P0·P3·P6, `hdrchk`: P1·P2·P4·P5 |
| `STAGING` · `DIST_FRESH` | `python src/v0204/tools/pio_gzip_0204.py --no-zip` (3초) + `git diff --exit-code -- src/v0204/fe` | exit 0, 번들 예산 `strict`, `DIST_FRESH`는 재실행 후 diff 0 | P0(DS-11)·P3·P6 |
| `E2E_SRC` · `E2E_DIST` | `node src/v0204/tools/test_e2e/e2e_ui_browser_check_0204.cjs [--dist]` | exit 0, 콘솔 에러 0 | P3 1회 |
| `LINKS` | `python src/v0204/tools/enhance_index_links_0204.py --verify` ; `python tools/md_links.py check --baseline tools/md_links_baseline.json` | 둘 다 exit 0 | P6 |
| `SYNC` | `python tools/sync-agent-configs.py --check` | exit 0 | P6 (DS-12 `.agents/` 갱신 후) |

- 그래프 갱신은 `python tools/graphify_hook.py run`만 쓴다. `graphify update .` 단독 실행은 금지다.
- 동기화 실행 시간은 3초 이하를 유지한다(현재 1.48초, 기존 P1 기준).

### §1.1 실행 효율 규칙

실측(2026-12-23): 그래프 재생성 10~25초 · `metrics` 7초 · `det` 3초 · `queries` 6초 · `UNIT` 12초 · `STAGING` 3초 · `BUILD_S3` 약 10분 · `BUILD_C3` 8~20분. **병목은 빌드**이므로 빌드를 기다리지 않는 순서로 짠다.

| # | 규칙 | 효과 |
|:-:|---|---|
| E1 | **빌드는 백그라운드로 실행하고 기다리는 동안 다음 도구 작업을 한다.** P0 기준선 빌드 중에는 P0 도구 작업, P3 빌드 중에는 P4 코딩, P6 C3 빌드 중에는 DS-12 문서를 진행한다. 빌드 결과가 필요한 커밋(P3)만 통과를 확인한 뒤 커밋한다. 빌드 두 개를 동시에 돌리지 않는다 | 빌드 대기 약 30~40분 → 0에 가깝게 |
| E2 | **도구 개발 루프는 스크래치 사본에서 돈다.** 단계 시작 때 `graphify-out/graph.json`을 스크래치 폴더에 `base.json`으로 1회 복사한다. 반복할 때는 `base.json → work.json` 복사 → `python tools/graphify_sync_docs.py --graph work.json` → `python tools/graph_check.py --graph work.json metrics --stage37 <Pk>`(약 10초)를 쓴다. 단계 끝에 `graphify_hook.py run`을 1회 실행해 실제 그래프에 반영한다 | 반복당 25초 → 약 10초, 실제 그래프는 단계 끝까지 깨끗하게 유지 |
| E3 | **게이트는 `GRAPH_GATE` 한 줄로 묶는다.** `--stage P7`(기존 기준)과 `--stage37`(이번 기준)을 한 번의 `metrics` 실행으로 판정한다(DS-03) | 지표 계산 2회 → 1회 |
| E4 | **커밋할 때는 `GRAPHIFY_SKIP_HOOK=1`을 붙이고, 그래프 산출물(`graphify-out/`)은 P6에서 1회만 커밋한다**(`chore(graphify)` + `Refs: none`, 적용본 P-06·`0204_019_90` K-15). 단계 중에는 `graphify_hook.py run`으로 작업 트리의 그래프만 갱신해 측정한다. 직전 수동 실행이 있으므로 `post-commit` 백그라운드 재생성은 중복이다(실측: 수동·훅 실행이 겹쳐 같은 작업이 두 번 돎) | 훅 중복 실행·잠금 경합 제거, 산출물 커밋 6회 → 1회 |
| E5 | **소스 변경은 P3 한 블록으로 묶는다.** C++(DS-08·09)와 JS(DS-10)를 한 단계에서 바꿔 `STAGING`·`E2E`·그래프 재생성을 각 1회만 한다. 커밋은 성격별로 나눈다(`refactor(fw)` / `refactor(fe)` + 번들·`fe/dist`) | 번들·E2E·재생성 2회 → 1회 |
| E6 | **위험한 것을 먼저, 되돌리기 쉬운 형태로.** DS-11(FE 상수 파서)은 두 형식을 모두 읽어 지금도 동작이 같으므로 P0에서 먼저 커밋한다. P3에서 enum을 바꿀 때 파서 쪽 위험이 이미 없어진다 | P3 블록 축소, 치명 위험 조기 제거 |
| E7 | **단위 검사는 단계 성격에 맞춰 고른다.** 도구만 바꾸는 단계는 `--only hdrchk`(2초), 소스·마감 단계는 전체(12초) | 반복 비용 축소 |
| E8 | **재시도 지점을 단계마다 남긴다.** 각 단계 끝 커밋과 `metrics --save base_037_p<k>`를 기준선으로 남겨, 다음 단계가 실패하면 그 단계만 다시 한다 | 실패 시 되돌림 범위 최소화 |

---

## §2. 단계별 체크리스트

### P0 — 지표·안전장치·기준선 (DS-03·DS-11)
- [x] 브랜치 `chore/0204_019-graph-orphans` 생성, prd `_04`·계획서 커밋(`a069ee8`·`3d6ce99`)
- [x] **STOP-2 승인**
- [x] `BUILD_S3` 기준선을 **백그라운드로 시작**(E1) — RAM 104,508 B · Flash 1,546,084 B(증분 빌드 11초)
- [x] `graph_check.py`: `m_orphans()`(분류 12종·`intended_leaf`·`review`), `m_community_names()`(`id_like`·`duplicated`·`generic`·`mismatch_main_file`)
- [x] `graph_check.py`: `--stage37`·`CRITERIA_37`, `--stage`와 동시 판정(E3), `--compare`에 `orphans` 증감표
- [x] `graph_check.py det`: 군집 이름 표(`community → community_name`) 비교 추가 — `_graph_key`가 이름을 무시하므로(영향도 §6.2)
- [x] DS-11: `pio_gzip_0204.py` 정규식이 두 형식 모두 읽게 하고, 파싱 실패 시 `[FAIL]`·`return 1`
- [x] DS-11 검증: `STAGING` 로그 "이미 최신 상태"·FSM/Reason 개수 기록, `DIST_FRESH` diff 0, 스크래치 헤더 사본으로 ⓐ `enum X_t : uint8_t` 형식에서 같은 값 ⓑ 맞지 않는 형식에서 `return 1` 확인(사본은 커밋하지 않음)
- [x] 머리 주석 갱신(`graph_check.py`·`pio_gzip_0204.py`)
- [x] 기준선 저장: `metrics --save base_037` · `queries --save base_037`
- [x] 기준선 확인: `orphans.code = 721`(정의 = `file_type = code` — `_03` 수치 재현, 비문서 고아 `nonmd` 899는 분류 합계 검증용), 빈 라벨 0(REQ-02). 실측이 예상과 다른 값: `community_names.id_like` 9(예상 5), `duplicated` 6종(예상 14 — 문서 노드 제외 기준), `generic` 3, `mismatch_main_file` 48/141(백로그 37/138은 측정 시점·정의 차이), 외부 중복 라벨 14종
- [x] `UNIT` 전체 · `GRAPH_GATE`(`--stage37 P0`)
- [x] `BUILD_S3` 기준선 완료 확인
- [x] 커밋(E4): `chore(graph): 고아 지표·0204_019_37 판정 기준 추가` / `fix(tools): FE 상수 동기화가 C++ 형식 enum도 읽도록 보강` (`Phase: P0`)

### P1 — ADR 개념 노드·`static` 메서드 연결 (DS-01·DS-04)
- [x] 스크래치 `base.json` 복사(E2)
- [x] `sync_adr_hubs()`: `file_type = concept`인 `ADR-n` 노드 ID를 허브 소스에 추가
- [x] `sync_cpp_defs()`: `existing` 경로에서 선언 → 기존 정의 노드 `implemented_in`, `rep["linked_existing"]`
- [x] 사본 루프로 `--stage37 P1` 통과 확인: `docref` 0, 허브 3, `.cpp` 정의 하나뿐인 선언 미연결 0(기준 교정 — 인라인·생성자 14·오버로드 3은 대상 아님)
- [x] `graphify_hook.py run` 1회 → `GRAPH_GATE`(`--stage37 P1`) · `UNIT --only hdrchk`
- [x] ADR 링크 집합이 바뀌므로 `metrics --save base_037_p1`(E8)
- [x] 커밋(E4): 도구만 (그래프 산출물은 P6에서 1회)

### P2 — 외부 타입 병합·군집 이름 보정 (DS-02·DS-05, `BL-036`)
- [x] 스크래치 `base.json` 갱신 복사(E2)
- [x] `merge_external_types()`: 같은 `norm_label`의 소스 없는 노드 병합, 링크 재지정·중복 제거
- [x] `fix_community_names()`: ID형·범용 허브 → 주 파일명, 중복 이름 구분, `renamed` 보고
- [x] 사본 루프로 `--stage37 P2` 통과: `id_like`·`duplicated`·`generic` 0, 외부 중복 0
- [x] `mismatch_main_file` 변화 기록(기준 37/138)
- [x] `graphify_hook.py run` 1회 → `GRAPH_GATE`(`--stage37 P2`, `det` 군집 이름 표 동일 포함) · `UNIT --only hdrchk`
- [x] `metrics --save base_037_p2`(E8)
- [x] 커밋(E4): 도구만 (그래프 산출물은 P6에서 1회)

### P3 — 소스 블록 (DS-08·DS-09·DS-10, 원칙 1 승인 범위)
- [x] `.agents/state/backend-approval.json` 승인 마커 생성(`approve_backend.py`)
- [x] DS-08: 스크래치 폴더의 일회성 스크립트로 22개 변환(8파일 44줄 ± 44줄, 다른 줄 0)(`WF10_WiFiMgr_0204.h:67` 클래스 내부 포함) → `git diff -- src/v0204/fw`에서 enum 여는 줄·닫는 줄 44줄만 바뀌었는지 확인
- [x] DS-09: 삭제 직전 `git grep -nw`로 5개 이름의 사용 0건 재확인 → `A20_Const_Sch_0204.h`(2) · `C10_Config_0204.h`(2) · `A40_Com_Utils_0204.h`(1) 삭제, 관련 주석 정리
- [x] **`BUILD_S3` 백그라운드 시작**(E1) → 대기 중 아래 FE 작업과 P4 코딩 진행
- [x] DS-10: 삭제 직전 3개 이름 재검색(HTML·JS, 번들 제외) → `999.app.js` `isUploading()` · `120.ui.chart.js` `_drawSeries()` · `040.api.js` `setControlMode()` 삭제
- [x] `STAGING` 1회(E5): FE 상수 "이미 최신 상태"(DS-11 실제 헤더 확인), FSM/Reason 개수 = P0, 번들·`fe/dist` 변경분은 DS-10 삭제분뿐
- [x] `E2E_SRC` · `E2E_DIST` 1회 · `UNIT` 전체
- [x] `BUILD_S3` 완료 확인: exit 0, RAM 104,508 B·Flash 1,546,084 B = P0(바이트 동일, 711초)
- [x] `graphify_hook.py run` 1회 → `GRAPH_GATE`(`--stage37 P3`): 빈 라벨 보정 0, 파일 노드 L1
- [x] 승인 마커 해제
- [x] 커밋(E4, 성격별): `refactor(fw): 익명 enum을 이름 있는 enum으로 변환·미사용 선언 삭제` / `refactor(fe): 미사용 함수 3건 삭제`(원본 + 번들 + `fe/dist` 한 커밋, `DIST_FRESH`) — 그래프 산출물은 P6
- [x] `metrics --save base_037_p3`(E8)

### P4 — 사용처 연결 (DS-07)
- [x] (P3 빌드 대기 중 착수) `_body_index()`: 주석·문자열 마스킹, C++(`.cpp` 정의·헤더 인라인)·JS 본문 범위, 본문 → 노드 대응
- [x] T1 `uses_enum` → 사본 루프: 실행 시간, `--stage P7`의 경로 기준(T-178 → routeDiag, 시험 함수 경유), `queries`
- [x] T2 `uses_field` → 같은 확인 — 판정 질의 시작 노드 변경으로 중단 → STOP-3 확정(`DEC-019-37-17` ①): 기본 `kinds`에서 제외, `BL-050` 등록
- [x] T4 JS `calls` → 같은 확인
- [x] (P3 커밋 이후) `graphify_hook.py run` 1회 → `GRAPH_GATE`(`--stage37 P4`): `enum_member` ≤ 30 (`class_field` 기준 삭제, `DEC-019-37-17` ①) · `UNIT --only hdrchk`
- [x] `metrics --save base_037_p4`(E8)
- [x] 커밋(E4): 도구만 (그래프 산출물은 P6에서 1회)

### P5 — 보고서 재생성 (DS-06)
- [x] `graphify_hook.py`: `regen_report()`, `run` 순서 변경, 대체 경로(경고 블록), 머리 주석
- [x] God Node·Surprising·질문은 코드 부분 그래프, Summary는 전체 그래프 수치인지 확인
- [x] `graphify_hook.py run` 2회: 두 번째 실행에서 `graphify-out/` 변경 없음 (보고서 바이트 동일·그래프 키 동일)
- [x] `GRAPH_GATE`(`--stage37 P5`): 보고서 수치 = `graph.json`(엣지는 노드 쌍 기준), 빈 라벨 표기 0, 금지 명령 안내 0 · `UNIT --only hdrchk`
- [x] 대체 경로 시험: `GRAPHIFY_REPORT_FAIL=1`로 예외를 강제해 경고 블록 확인(2회 호출에도 1개, 시험 후 보고서 복원)
- [x] 커밋(E4): 도구만 (그래프 산출물은 P6에서 1회)
- [x] 도구 커밋 1건은 훅을 켠 채 커밋하고, 훅 로그(`~/.cache/graphify-rebuild.log`)에서 백그라운드 실행의 보고서 단계 결과를 확인(E4 예외 1회) — `0d42344` 훅 로그 `report: 재생성 (동기화 후 그래프 기준)`

### P6 — 마감
- [ ] **`BUILD_C3` 백그라운드 시작**(E1) → 대기 중 아래 문서 작업
- [ ] DS-12: `src/v0204/tools/README.md` 그래프 절 · `.agents/rules/graphify.md` · `.agents/rules/tools-pipeline.md` · `update_graph.bat` 머리 주석 → `sync-agent-configs.py` → `SYNC`
- [ ] `GRAPH_GATE`(`--stage37 P6`): `orphans.code ≤ 510`(`DEC-019-37-17` ①), 전후 비교표를 §3에 기록
- [ ] `UNIT` 전체 · `LINKS` · `DIST_FRESH`(재실행 diff 0)
- [ ] `BUILD_C3` 완료 확인
- [ ] 백로그: `BL-036` 해소 이력으로 이동(측정값 포함) · `BL-050`(T2) 미해소 유지 확인
- [ ] **`0204_019_90` 입력 메모(§4)**(사용한 양식·도구·검사 규칙·효율화 방식) — §4 뼈대의 "마감 시 기록" 칸을 실측으로 채움
- [ ] 그래프 산출물 1회 커밋: `graphify_hook.py run` → `chore(graphify): 0204_019_37 마감 그래프 재생성` (`Refs: none`, E4)
- [ ] 진행 현황 레지스트리 갱신(문서·코드 상태, 최종 확인일), prd `_04` 상태 ✅·개정 이력
- [ ] 태그·병합은 사용자 요청 시. 병합 후 `graphify_hook.py run` 재실행(합집합 병합 드라이버로 중복 외부 노드가 되살아날 수 있음 — 영향도 §6.2)

---

## §3. 실행 기록 (게이트·수치)

| 단계 | 게이트 | 결과 | 비고 |
|---|---|---|---|
| P0 | STOP-1·STOP-3 / 문서 | ✅ | `DEC-019-37-01`~`16` 확정, 원칙 1 승인, prd `_04` R11, 커밋 `a069ee8`·`3d6ce99` |
| P0 | `GRAPH_GATE`(`--stage P7` 20/20 · `--stage37 P0` 2/2 · `det` 이름 표 포함 동일) · `UNIT` 10/10 · `HDRCHK` 오류 0 · `STAGING` diff 0 · `BUILD_S3` | ✅ | DS-11 사본 검증: C++ 형식 헤더 → 같은 값(`000.const.js` 무변경), 형식 불일치 → `return 1`. 커밋 `912d2af`·`5dc86c2` |
| P1 | `GRAPH_GATE`(`--stage P7` 통과 · `--stage37 P1` 4/4 · `det` 동일 · 질의 5종 시작 노드 유지) · `HDRCHK` | ✅ | 코드 고아 721 → 667, `docref` 6 → 0, 메서드 선언 72 → 17(남은 = 인라인·생성자 14 + 오버로드 3), 머리 주석 +8(새 함수 docstring). 동기화 1.40~1.55초(첫 실행 2.98·3.16초는 캐시 영향). 판정 기준 교정 1건 |
| P2 | `GRAPH_GATE`(`--stage P7` 통과 · `--stage37 P2` 6/6 · `det` 이름 표 동일 · 질의 5종 시작 노드 유지) · `HDRCHK` | ✅ | 외부 타입 94 → 14(고아 82 → 39), 군집 이름 ID형 9 → 0 · 중복 6 → 0 · 범용 3 → 0 · 주 파일 불일치 48 → 18(52개 이름 변경). 재실행 동일성 문제 1건(해석기 전 병합으로 해결, 문서 참조 +4) |
| P3 | `BUILD_S3` · `STAGING`·`DIST_FRESH` · `E2E_SRC` 24/24 · `E2E_DIST` 28/28 · `UNIT` 10/10 · `GRAPH_GATE`(`--stage37 P3` 통과) · pre-commit i18n·민감 키 | ✅ | RAM/Flash 바이트 동일, FE 상수 "이미 최신 상태"(DS-11 실제 헤더 확인), 번들 변경 = 삭제분, 코드 고아 626 → 608. 빌드 중 동기화 시간 3초 초과(경합) → 빌드 후 재측정 통과 |
| P4 | 사용처 연결 시험(사본) | ✅ | T1+T2+T4: 코드 고아 608 → 299, 링크 +2,226, `rate limit 429 gemini` 시작 노드 변경 · T1+T4: 499, 질의 유지 · T1+`_`필드+T4: 459, 질의 유지. `_innermost` O(토큰×본문) → 부모 사슬 O(깊이)로 수정(12초 → 2~3.5초) |
| P4 | STOP-3(`DEC-019-37-17` ①) · `GRAPH_GATE`(`--stage P7` 통과 · `--stage37 P4` 8/8 · `det` 동일 · 질의 5종 시작 노드 유지) · `HDRCHK` | ✅ | 기본 `kinds = (uses_enum, calls)`: 코드 고아 608 → 501(열거자 87 → 14, JS 메서드 106 → 73), 링크 +1,004(`uses_enum` 585 · `calls` 419), 노드/링크 3,619 / 11,937. 사본 499와 차이 +2는 머리 주석·docstring 갱신분 |
| P5 | `GRAPH_GATE`(`--stage P7` 통과 · `--stage37 P5` 통과 · `det` 동일 · 질의 5종 시작 노드 유지) · 2회 실행 동일 · 대체 경로 · `HDRCHK` | ✅ | 보고서 3,064 노드 / 7,025 엣지(동기화 전) → 3,625 / 11,777(노드 쌍 기준, 링크 11,952), God Node 빈 라벨·문서 절 0, 갱신 안내 교체. 엣지 판정 기준 교정 1건: graphify는 같은 노드 쌍의 링크를 하나로 셈(175건 차이) → `m_report`를 노드 쌍 기준으로 |
| P0 | 사전 실측 (도구 시간·현 기준) | ✅ | 재생성 10~25초, `metrics` 7초, `det` 3초, `queries` 6초, `UNIT` 12초(10/10), `STAGING` 3초(diff 0), 기존 `--stage P7` 통과 |

### 기준선 (`d70b4c7`, Phase 0 실측)

| 지표 | 값 |
|---|---:|
| 노드 / 링크 | 3,670 / 10,744 |
| 전체 고아 / 비문서 고아(`nonmd`) / 코드 고아(`file_type = code`) | 1,024 / 899 / 721 |
| 코드 고아 분류 (`code_by_category`) | 클래스 필드 193 · JS 메서드 109 · 구조체 필드 97 · 열거자 87 · 메서드 선언 72 · 외부 58 · 기타 54 · JS 생명주기 41 · 순서 enum 10 |
| 의도된 잎 / 검토 대상 | 51 / 670 |
| S3 RAM / Flash | 104,508 B / 1,546,084 B |
| ADR `docref` 고아 / 허브 | 6 / 3 |
| `static` 메서드 선언 고아 | 72 |
| 열거자 고아 / 필드 고아 (그중 `CL_*` 사용처 연결 가능) | 97 / 290 (192) |
| 소스 없는 노드 고아 (중복 라벨분) | 82 (45) |
| 군집 이름 ID형 / 같은 이름 반복 / 범용 허브 / 주 파일 불일치 | 9 / 6종 / 3 / 48 (157 군집 중 크기 5 이상 141) |
| 소스 없는 노드 중복 라벨 | 14종 |
| 동기화 실행 시간 | 1.48초 |

## §4. 인계 — `0204_019_90` 입력 메모

> P6 마감 때 작성한다. `0204_019_90` 착수 시 [PRD §1.3](0204_019_90_prd_01.md#13-방법론-후보-목록-현재-진행-과정에서-도출-2026-12-23) K·P·E 항목의 실증 표시와 출처를 이 절로 갱신한다. 근거 수치는 §3. 아래 "예상" 칸은 착수 시점에 알 수 있는 것만 적은 뼈대이며, "마감 시 기록" 칸을 실측으로 채운다.

### 4.1 지식 그래프 운용(K) 실증 결과

| 019_90 ID | 예상 | 마감 시 기록 (결과·근거·일반화 시 주의) |
|---|---|---|
| K-03 결정성 | 보강 — 내용 비교 키(`_graph_key`)가 군집 이름을 무시해 이름 보정의 결정성이 `det`에 안 보였음 → 이름 표 비교 추가 | |
| K-09 언어 추출 한계 보강 | 보강 — ① 이미 정의 노드가 있는 경로(`static` 메서드)도 선언과 연결 ② 익명 `typedef enum`이 파일 노드와 합쳐짐 → **소스 형식 변경이 도구 보정보다 근본 해결**인 사례 | |
| K-12 점검 지표·게이트 | 보강 — 고아 지표(전체·코드·심볼 3종 정의 통일 + 원인 분류 12종 + "의도된 잎" / "검토 대상") | |
| K-15 산출물 커밋 정책 | 재확인 — 마감 1회 | |
| (신규 후보) 보고서 = 질의 원천 | 외부 도구 보고서가 후처리 전 그래프로 만들어져 질의 결과와 달랐음 → 후처리 뒤 재생성, 분석은 코드 부분 그래프 | |
| (신규 후보) 사용처 연결 | 추출기가 추적하지 않는 열거자·필드·네임스페이스 호출을 함수 본문 스캔으로 `INFERRED` 연결 | |
| (신규 후보) 군집 이름 보정 | 최고 차수 노드 이름 → 범용 허브·ID형 제외, 주 파일명, 중복 구분 | |

### 4.2 사용한 양식·도구·검사 규칙

| 구분 | 이름 | 역할 | 마감 시 기록 |
|---|---|---|---|
| 양식 | `prd_design`(M 트랙) + `plan_checklist`, 결정 요청 SOP §4.6 형식 | prd `_04`가 설계 겸용 | 리비전 수·STOP 횟수 |
| 도구 | `tools/graph_check.py` | `--stage37`·`orphans`·`community_names`·`det` 이름 비교 | |
| 도구 | `tools/graphify_sync_docs.py` | ADR 허브·`static` 연결·외부 병합·이름 보정·사용처 연결 | |
| 도구 | `tools/graphify_hook.py` | 보고서 재생성·대체 경로 | |
| 도구 | `src/v0204/tools/pio_gzip_0204.py` | FE 상수 파서 두 형식·실패 시 중단 | |
| 검사 | `GRAPH_GATE` 묶음, `CRITERIA_37` | 단계별 판정 | 판정 항목 수·실패 사례 |

### 4.3 효율화 방식(P 후보)

| 방식 | 예상 효과 | 019_90 반영 후보 | 마감 시 기록 (실측) |
|---|---|---|---|
| 도구·검사 시간을 먼저 재서 병목 확정(E1~E8) | 빌드 대기 제거 | P-03 보강(영향도와 함께 "시간 영향도") | |
| 빌드 백그라운드 + 대기 중 다음 단계 코딩 | 약 30~40분 대기 → 0 | 신규 P 항목 | |
| 그래프 사본 개발 루프 | 반복 25초 → 10초 | P-08 보강 | |
| 게이트 한 줄 묶음(`--stage`·`--stage37` 동시) | 지표 계산 2회 → 1회 | P-07 보강 | |
| 커밋 시 훅 끄기 + 산출물 마감 1회 | 중복 재생성 제거 | K-15 보강 | |
| 소스 변경 한 블록 | 번들·E2E·재생성 1회 | 신규 P 항목 | |
| 하위 호환 안전장치 선행 커밋(DS-11) | 치명 위험 조기 제거 | 신규 P 항목 | |
| 영향도 전수 조사에서 "헤더를 정규식으로 읽는 도구" 발견 | 소스 형식 변경 전 필수 점검 | P-03 보강(점검 목록) | |

### 4.4 실행 환경 함정(E 후보)

| 예상 | 마감 시 기록 |
|---|---|
| 헤더 수정 시 전체 재컴파일(S3 약 10분, C3 8~20분) — 계획 시간에 반영 | |
| cp949 콘솔에서 그래프 라벨(이모지) 출력 중단 → `PYTHONIOENCODING=utf-8`(E-01 재확인) | |
| 전체 디렉터리 `grep`이 백업 폴더 때문에 2분 초과 → `git grep`(추적 파일만) | |

---

## 개정 이력

| 리비전 | 날짜 | 구분 | 내용 |
|---|---|---|---|
| R01 | 2026-12-23 | 최초 작성 | prd `_04` R09(DS-01~DS-10) 기준 단계 P0~P7(숫자 연번 — `plan_sync` trailer 규칙), 게이트, 단계별 체크리스트, 기준선 표 작성. STOP-2 승인 대기 |
| R02 | 2026-12-23 | 영향도 반영 | prd R10 §6 반영: P0 `det` 군집 이름 비교·DS-11 기준선, P3 DS-11(`pio_gzip` 정규식 보강·실패 시 중단, 헤더와 한 커밋)·`STAGING`/`DIST_FRESH`·`firmware.bin` 크기, P4 경로 시험 확인, P5 코드 부분 그래프·훅 로그, P7 DS-12 안내 문서·`SYNC`·병합 후 재실행 |
| R03 | 2026-12-23 | 진행 효율 보완 | 도구·검사 시간 실측으로 병목(빌드)을 확정하고 §1.1 효율 규칙 E1~E8 신설: 빌드 백그라운드와 대기 중 다음 작업, 스크래치 사본 개발 루프, `GRAPH_GATE` 묶음(`--stage`·`--stage37` 동시), 커밋 시 훅 중복 방지(`GRAPHIFY_SKIP_HOOK=1`), 소스 변경 P3 한 블록(C++ + JS, 번들·E2E·재생성 1회), DS-11 P0 선행, 단계별 단위 검사 선택, 단계별 기준선 저장. 단계 P0~P7 → **P0~P6**(옛 P6 JS → P3, 옛 P7 → P6) |
| R04 | 2026-12-23 | STOP-2 승인·마감 인계 추가 | STOP-2 승인 기록. E4를 적용본 P-06·`0204_019_90` K-15에 맞춰 "그래프 산출물 P6 1회 커밋"으로 바로잡음(단계별 `graphify-out` 커밋 제거). P6에 `0204_019_90` 입력 메모(§4)·산출물 1회 커밋 항목 추가, §4 인계 뼈대(K·도구·P·E) 신설 |
| R05 | 2026-12-23 | STOP-3 확정 | `DEC-019-37-17` ① 반영 — P4 기준에서 `class_field` ≤ 100 삭제, P6 `orphans.code` ≤ 300 → ≤ 510, P4 단계 이름·T2 항목 정리, `BL-050` 인계 항목 추가 |
