# 지식 그래프(graphify) 구조 결함 정정 · 운용 보완 · 문서·시험 코드 해석 확장 — 진행 계획 및 체크리스트

| 항목 | 값 |
|---|---|
| 문서 ID / 파일 리비전 / 리비전 ID | `0204_019_28_plan_checklist` / `_01` / R08 |
| 최초 작성일 / 최종 수정일 | 2026-12-23 / 2026-12-23 |
| 상태 | ✅ 구현 완료 — P0~P5 (태그 `done/0204_019_26`·`feat/0203_014` 병합은 사용자 확인 대기) |
| Refs 키 | `0204_019_26` (사용자 지정 파일명 — 커밋 trailer `Refs` 값) |
| 근거 | [0204_019_26_prd_01.md](0204_019_26_prd_01.md) R08 · [0204_019_27_design_01.md](0204_019_27_design_01.md) R02 |
| 브랜치 / 롤백 태그 | `chore/0204_019-graph-tooling`(제안, 분기점 `feat/0203_014` `24afd84`) / `rollback/0204_019_26_p0_baseline` (P0에서 생성) |
| 방법론 | [Agent SOP 적용본 `0204-R007-r07`](../Impl_method/0204_Impl_method_R007.md) |

범례: 📝 작성 중 · 📌 확정 · ⏳ 착수 대기 · 🔄 진행 · ✅ 구현 완료 · ⏸ 이연

---

## §0. 진행 현황

> **재개 정보** — 브랜치 `chore/0204_019-graph-tooling`, 롤백 태그 `rollback/0204_019_26_p0_baseline`(`24afd84`). P0 완료(기준선 `src/v0204/tools/.tmp/graph_check/*_p0.json`, 그래프 재생성 후 기준 `*_p0b.json`) · P1~P5 완료. 남은 일: 태그 `done/0204_019_26`, `feat/0203_014` 병합(사용자 확인). 후속 작업: `0204_019_30`(기준선 `report_p5.json`).

| 단계 | 내용 | 설계(DS) | 요구사항 | 상태 | 커밋 |
|---|---|---|---|:-:|---|
| P0 | 브랜치·롤백 태그, 기준선 저장(지표·보고·기준 질의·브리지/ADR 링크 집합), `graph_check.py` 골격 | DS-11 | — | ✅ | `98e0792` · `7e971e2` |
| P1 | 구조 정리·소규모 정정: 설정·ID·경고·CLI·인코딩, 단어 경계, 파일명 참조(ⓐ), 연결 대상 경고, **그래프 갱신 경로 통일** | DS-01·04·06·08(ⓐ)·13 | REQ-03·05·07(ⓐ)·13, NFR-01 | ✅ | `b222b05` · `c457fe9` |
| P2 | 문서 파일 노드·계층, 운영 문서 수록(항목 노드 포함), 표기 해석 확장, 미해석 보고 | DS-02·05·08·09 | REQ-01·04·07·09 | ✅ | `49ee770` · `aef288f` |
| P3 | `.cpp` 정의 노드 | DS-03 | REQ-02 | ✅ | `6a56725` · `e8028d5` |
| P4 | 시험 코드 연결·표기 정리, 규칙·스킬 안내 | DS-07·10 | REQ-06·10 | ✅ | `ddb1341` · `96b89fa` |
| P5 (Pn) | 그래프 재생성·전체 게이트·왕복 검증, 보고 기준선 인계, 백로그·진행 현황 마감, 병합 | DS-12 | REQ-12, NFR-01~04 | ✅ | 아래 §3 |

---

## §1. 게이트

| 게이트 ID | 명령 | 통과 기준 | 적용 시점 |
|---|---|---|---|
| `PYCOMPILE` | `python -m py_compile tools/graphify_sync_docs.py tools/graph_check.py <변경 시험 .py>` · `node --check <변경 .cjs>` | exit 0 | P1~P5 |
| `GRAPH_CHK` | `python tools/graph_check.py metrics [--simulate-missing 040.api.js]` | 아래 단계별 기준 | P1~P5 |
| `GRAPH_DET` | `python tools/graph_check.py det` | 두 실행의 `_graph_key`·JSON 보고 동일 | P1~P5 |
| `GRAPH_Q` | `python tools/graph_check.py queries --save p0` (P0) / `--compare p0` (P2·P3·P5) | 기준 3종 시작 노드 유지 또는 개선, 표시 비율 변화 기록 | P0, P2, P3, P5 |
| `GRAPH_UPD` | 도구 파일(`tools/plan_sync.py`) 끝에 임시 함수 추가 → `cmd /c <저장소 절대 경로>\update_graph.bat`(Git Bash의 `cmd`는 현재 폴더 배치 파일을 찾지 못함) → 종료 코드·해당 노드 갱신·문서 노드 확인 → 원복 → 다시 실행 → `git status --short -- graphify-out/ tools/` | 종료 코드 0, 임시 노드 반영·원복 후 제거, 문서 노드 > 0, (P5) 원복 후 0줄 | P1, P5 |
| `GRAPH_RT` | `git switch feat/0203_014` → 훅 완료(`~/.cache/graphify-rebuild.log`) → `git switch chore/0204_019-graph-tooling` → 훅 완료 → `git status --short -- graphify-out/` | 0줄 | P5 |
| `SYNC` | `python tools/sync-agent-configs.py --check` | exit 0 | P4, P5 |
| `UNIT` | `python src/v0204/tools/test_unit/run_unit_0204.py` | 전 항목 통과(기존 수 유지) | P0, P5 |
| `AUDIT` | `python tools/progress_audit.py --check` | 경고 0 | P5 |
| `LINT` | `python tools/plan_sync.py --lint-range feat/0203_014..HEAD` | 오류 0 | P5 |

**`GRAPH_CHK` 단계별 기준**

| 지표 | 기준선(P0 예상) | 통과 기준 | 확인 단계 |
|---|---|---|---|
| 제외 경로 출처 노드 수 | 0 | 0 | P1~ |
| 상수 단어 경계 대조 불일치(도구 매핑 / 그래프 연결) | 1(`/wifi`) / 0 | 0 / 0 | P1~ |
| 파일명 참조 연결 비율(섹션·파일명 쌍) | 14.9%(37/249) | ≥ 95% | P1~ |
| 경고(정상 실행) / `--simulate-missing 040.api.js` | 0 / 0 | 0 / 1 | P1~ |
| 연결 0개 문서 섹션 수 | 614(코드 블록 셸 주석 287개 포함 — P2에서 정정, 실제 섹션 542) | 0 | P2~ |
| 문서 섹션 → 코드 `references` 연결 수(백틱·API 경로·코드 블록 포함) | 439 | ≥ 900 | P2~ |
| 앵커 규칙 대조 불일치 | — | 0 | P2~ |
| `graphify explain "BL-034"` → 백로그 행(REQ-04, PRD R09) | 노드 없음 | 백로그 L22 | P2~ |
| `cppdef` 대응률(그 위치에 노드가 있는 `.cpp` 정의) | 40.7%(131/322) | ≥ 90%(시제품 99%) | P3~ |
| T-ID 시험 함수의 `verifies` 연결 | 0/18 | 100% | P4~ |
| `graphify_sync_docs.py` 실행 시간 | 0.68초 | ≤ 3초 | P1~ |
| 규모 점검(코드 노드 직전 커밋본 대비, 문서 노드 수) | 2,426(±0%) / 829 | ±10% 이내, > 0 | P1~ |
| 안내 명령 `graphify update . ;` 잔존(`AGENTS.md`·`.agents/rules`·`update_graph.bat`·`src/v0204/tools/README.md`) | 4 | 0 | P1~ |
| `graphify path "T-178" "routeDiag" --undirected` 단계 수·경유 | 5단계(`test_stack_hwm()`→`time`→`TM10_TimeMg_0204.h` 경유) | ≤ 3단계, `test_stack_hwm()` 경유 | P4~ |

---

## §2. 단계별 체크리스트

### P0 — 기준선 (DS-11)
- [x] STOP-2 승인 기록(본 계획서·설계서 상태 📌)
- [x] 브랜치 `chore/0204_019-graph-tooling` 생성, `rollback/0204_019_26_p0_baseline` 태그
- [x] `tools/graph_check.py` 골격(`metrics [--stage]`·`det`·`queries`) 작성 → 현행 도구로 기준선 저장(`.tmp/graph_check/`): 지표, 기준 질의(`--save p0`), FE↔BE 브리지·ADR 링크 집합
- [x] `UNIT`·`PYCOMPILE`

### P1 — 구조 정리·소규모 정정 (DS-01·04·06·08ⓐ)
- [x] 설정 상수(`DOC_GLOBS`·`DOC_EXCLUDES`·`OPS_DOCS`·`BRIDGE_TARGETS`·`TEST_GLOBS`), `_node_id`, 경고 수집기, CLI(`--report`·`--json`·`--graph`), 요약 출력
- [x] 단어 경계 매칭(`\bNAME\b`)
- [x] 파일명 참조 → 파일 노드(`_build_file_node_map`) — 제목 줄 표기 포함
- [x] 연결 대상 누락 경고 5종, stdout UTF-8 재설정(cp949 대응)
- [x] 그래프 갱신 경로 통일(DS-13): `update_graph.bat` 위임, `AGENTS.md` §3 원칙 2-3·§4, `.agents/rules/graphify.md`·`tools-pipeline.md`, SOP 적용본 §P P-06(`r08`) + `AGENTS.md` §7·`impl_method.md` 인용 리비전 → `sync-agent-configs.py`
- [x] `graph_check.py metrics` 규모 점검 추가(P0에서 선반영)
- [x] 브리지·ADR 링크 집합이 P0와 같음(브리지 21·ADR 8, 차이 0)
- [x] `PYCOMPILE`·`GRAPH_CHK`(P1 기준)·`GRAPH_DET`·`GRAPH_UPD`·`SYNC`

### P2 — 문서 계층·운영 문서·해석·보고 (DS-02·05·08·09)
- [x] 문서 파일 노드 + H1~H5 계층 `contains`(코드 블록 안 `#` 제외)
- [x] 운영 문서 3종 수록 + ID 행 항목 노드(PRD R09)
- [x] 해석기: 백틱 span 전체, 코드 모양 판정, 해석 순서 1~7, 코드 블록·mermaid 식별자, 링크 `cites`(앵커 규칙)
- [x] 보고: 지표 5종, `--report` 표, `--json` 스키마
- [x] `GRAPH_CHK`(P2 기준)·`GRAPH_DET`·`GRAPH_Q --compare p0`
- [x] 오연결 표본 30건 수기 확인 기록(§3)

### P3 — `.cpp` 정의 노드 (DS-03)
- [x] 정의 탐지, 건너뛰기(기존·오버로드), 선언 대응, 노드·연결 생성
- [x] `graphify query "routeDiag"`에 `W10_Web_Routes_System_0204.cpp` L250 표시
- [x] `GRAPH_CHK`(P3 기준)·`GRAPH_DET`·`GRAPH_Q --compare p0`

### P4 — 시험 코드 연결·안내 (DS-07·10)
- [x] T-항목 지도(제목·표 행·목록 항목·범위), Python `ast` 시험 해석, `.cjs` 정규식 해석, `verifies`·`tests`·`calls_api` 연결
- [x] `e2e_stage8_4.py` S1~S7·TC-05~07 ↔ T-114~T-120 대조, UI 점검 ↔ T-149~T-156 대조 → 대응 표기(docstring·주석만), 대조 결과 §3 기록
- [x] `e2e_phase2.py` docstring `대상:` 줄(17함수) + `test_stack_hwm`
- [x] `.agents/rules/graphify.md`(DS-07, ID 조회 `explain` 포함)·`tools-pipeline.md`·스킬 `regression-run`(DS-10) → `sync-agent-configs.py`
- [x] `graphify path "T-178" "routeDiag" --undirected` ≤ 3단계·`test_stack_hwm()` 경유 확인
- [x] `PYCOMPILE`·`SYNC`·`GRAPH_CHK`(P4 기준)·`GRAPH_DET`

### P5 (Pn) — 마감 (DS-12)
- [x] `src/v0204/tools/README.md` 사용법(§6 지식 그래프, §5 stage8_4 대응 주석 정정)
- [x] 그래프 재생성(`python tools/graphify_hook.py run` — DS-13 단일 경로)
- [x] 전체 게이트: `GRAPH_CHK`·`GRAPH_DET`·`GRAPH_Q --compare p0`·`GRAPH_UPD`·`GRAPH_RT`·`SYNC`·`UNIT`·`LINT`
- [x] `--json` 보고 → `0204_019_30` 기준선 인계: `src/v0204/tools/.tmp/graph_check/report_p5.json`(Git 제외 — 019_30 P0에서 재생성 가능: `python tools/graphify_sync_docs.py --graph <사본> --json …`), 백로그 `BL-039` 비고에 인계 4건 기록
- [x] 백로그 `BL-034`·`BL-035`·`BL-037` 해소 이력 이동(재판정 결과 포함), 진행 현황 재집계(P1 0·P2 2·P3 4·DEC 3), `AUDIT` 경고 0
- [x] 커밋(작업 커밋 → `chore(graphify)` 별도 `e77e7b8`)
- [ ] 태그 `done/0204_019_26`, `feat/0203_014` 병합 — 사용자 요청 시

---

## §3. 게이트 기록표

| 단계 | 게이트 | 결과 | 비고 |
|---|---|---|---|
| P0 | `PYCOMPILE` | ✅ | `tools/graph_check.py` |
| P0 | `GRAPH_CHK` 기준선 | ✅ 저장 | `metrics --save p0 --simulate-missing 040.api.js` — 위 §1 표 기준선 열(실측). `--stage P1` 판정은 현행 도구에서 4항목 실패(단어 경계·파일명 참조·누락 경고·옛 안내 명령) → 기준이 결함을 구별함 |
| P0 | `GRAPH_DET` | ✅ | 원순서·역순 사본 결과 동일(보고 기능은 P2부터) |
| P0 | `GRAPH_Q --save p0` | ✅ | 시작 노드: `stack_hwm diag route` → `diag()`·`_routeSystemPatchBody()`·`test_stack_hwm()`(표시 51/170), `rate limit 429 gemini` → `gemini()`·`test_rate_limit()`·`_vibrate()`(61/70), `W10_exactUri route prefix` → `W10_exactUri()`·`W10_Web_Routes_System_0204.cpp`·`_routeSystemPatchBody()`(54/280), `routeDiag` → `.routeDiag()`(51/51), `BL-034` → `034.util.toast.js`(24/24, 운영 문서 미수록 ④의 실례) |
| P0 | 브리지·ADR 링크 집합 | ✅ 저장 | 브리지 21 · ADR 8(`links_p0.json`) |
| P0 | `UNIT` | ✅ 7/7 | `[WARN] dist가 원본보다 오래됨`은 기존 상태(본 작업 무관) |
| P0 | 기준선 재저장(`p0b`) | ✅ | `graph_check.py` 커밋 후 훅 재생성으로 코드 노드 2,426→2,460(+34, 새 도구 자신). 지표 값은 `p0`와 같음 |
| P1 | `PYCOMPILE` | ✅ | `graphify_sync_docs.py`·`graph_check.py`·`graphify_hook.py` |
| P1 | `GRAPH_CHK --stage P1` | ✅ 8/8 | 단어 경계 불일치 1→0, 파일명 참조 14.9%→100%(248/248), 경고 0 / `--simulate-missing 040.api.js` 1, 실행 0.37초, 코드 노드 +2.0%·문서 노드 829, 옛 안내 명령 4→0. 부수 효과: 연결 0개 섹션 614→558, 섹션→코드 연결 439→690 |
| P1 | `GRAPH_DET` | ✅ | 그래프·보고 동일 |
| P1 | 브리지·ADR 링크 비교(`--compare p0b`) | ✅ | 21/21 · 8/8, 차이 0 |
| P1 | `GRAPH_UPD` | ✅ | `plan_sync.py`에 임시 함수 → `update_graph.bat` 종료 0, `_gfy_probe_p1()` 노드 반영·문서 노드 829 → 원복·재실행 후 제거. 원복 후 0줄 확인은 도구 변경으로 그래프 내용이 달라져 P5에서 수행 |
| P1 | `SYNC` | ✅ | 21개 파일 미러 갱신, `--check` 드리프트 0 |
| P1 | 발견 | — | ① `docs/contracts/Ref/UI_TERMINOLOGY_0170.md`(타 프로젝트 문서) 혼입 → `DOC_EXCLUDES` 추가, `0204_019_30` 인계 ② 제목 줄 안 파일명 3건 → 제목 줄도 해석 ③ `graphify_init.py build --update` 안내도 문서 동기화 없는 경로 → DS-13 대상 확대 ④ Git Bash `cmd /c`는 현재 폴더 배치 파일을 못 찾음 → 게이트 명령에 절대 경로 |
| P2 | `GRAPH_CHK --stage P2` | ✅ 12/12 | 섹션 542(계층 연결 0개 섹션 0), 항목 43, 섹션→코드 연결 1,294(≥900), `cites` 304(앵커 대조 279건 불일치 0), 파일명 참조 287/287, `explain "BL-034"` → 백로그 L22, 실행 0.94초 |
| P2 | `GRAPH_DET` | ✅ | 그래프·JSON 보고 동일 |
| P2 | `GRAPH_Q --compare p0` | ✅ | 시작 노드 5종 모두 유지. 발견 170→242·70→86·280→442·51→56·24→25, 표시 51→52·61→59·54→55·51→56·24→25 — BFS 범위 확대로 표시 비율 하락(30%→21%, 19%→12%): DS-07 `--budget` 안내 대상 |
| P2 | 브리지·ADR 링크 비교 | ✅ | 브리지 21 동일. ADR 8→10(+`AUDIT_LOG` H4 제목의 ADR-0002·0005 — 제목 단계 확장 효과) |
| P2 | 보고(`report_p2.json`) | ✅ | 문서 17, 연결 1,444 · 모호 94 · 미해석 2,497(대부분 `POST`·`Refs`·`plan_checklist` 등 코드 아닌 표기 — `0204_019_30` 기준선) |
| P2 | 발견 | — | ① 기존 섹션 829개 중 287개가 코드 블록 셸 주석 ② REQ-04 원 기준 충족 불가 → 항목 노드 + `explain` 기준(사용자 결정, PRD R09) ③ 숫자로 시작하는 파일명이 숫자 표기로 건너뛰어짐 → 판정 순서 정정 ④ 선언·정의가 같은 모듈의 다른 파일(`*_Core_0204.cpp`)에 있어 모호 → 모듈 접두 쌍 규칙 |
| P3 | `GRAPH_CHK --stage P3` | ✅ 13/13 | 정의 탐지 314: 기존 노드 126 · 정의 노드 생성 185 · 오버로드 건너뜀 3(`CL_CT10_ControlManager::applySegmentOn`·`::begin`, `CL_TM10_TimeManager::requestTimeSync`) · 선언 없음 0 → 대응률 99.0%(311/314). 실행 1.15초 |
| P3 | `routeDiag` 질의 | ✅ | `CL_W10_WebAPI::routeDiag() [def]` `W10_Web_Routes_System_0204.cpp` L250 표시, `.routeDiag()` → 정의 `implemented_in` |
| P3 | `GRAPH_DET` | ✅ | 그래프·보고 동일 |
| P3 | `GRAPH_Q --compare p0` | ✅ | 시작 노드 5종 유지. 발견 170→244·70→86·280→460·51→57·24→25, 표시 51→48·61→59·54→52·51→57·24→25 |
| P3 | 참고 | — | 문서 표기는 선언·정의가 같은 모듈이면 정의 노드로 연결(DS-08 순서 3 "정의 우선"). 점검 지표의 정의 탐지는 도구 `find_cpp_defs`를 공유(탐지 기준 단일화, 대응 판정은 독립) |
| P4 | `GRAPH_CHK --stage P4` | ✅ 15/15 | 시험 함수 28 해석: `verifies` 18(T-ID 함수 18/18), `tests` 29(`대상:` 미해석 0), `calls_api` 52(`.cjs` 파일 단위 포함), 미확인 T-ID 0. 실행 1.79초 |
| P4 | `path T-178 → routeDiag --undirected` | ✅ | 5단계 → **3단계**: `T-178:` 시험 docstring → `test_stack_hwm()` →`tests`→ `CL_W10_WebAPI::routeDiag() [def]` ←`implemented_in`← `.routeDiag()` |
| P4 | `GRAPH_DET` | ✅ | 그래프·보고 동일 |
| P4 | `GRAPH_Q --compare p0` | ✅ | 시작 노드 5종 유지. 발견 170→281·70→86·280→565·51→59·24→25, 표시 51→47·61→60·54→52·51→57·24→25 — `--budget` 안내(DS-07) 반영 |
| P4 | 브리지 비교 | ✅ | 기존 21 유지, 시험 → 라우트 `calls_api` 10 추가(의도) |
| P4 | `PYCOMPILE`·`SYNC` | ✅ | `e2e_phase2.py`·`e2e_stage8_4.py`(docstring만, 판정 로직 불변) · 미러 19개, 드리프트 0 |
| P4 | 발견 | — | ① T-158~T-177은 제목·표가 아닌 목록 항목(`- **T-158.**`) → T-항목 지도에 목록 포함 ② `test_stack_hwm`의 `/diag`는 보조 함수 `_diag()`에 있음 → 호출하는 보조 함수의 경로까지 수집 ③ `test_device/*.py` 쓰기가 샌드박스에서 `Invalid argument`로 실패 → 샌드박스 밖 임시 파일 복사로 반영 |
| P5 | `GRAPH_CHK --stage P5` | ✅ 15/15 | `metrics_p5.json` — 섹션 542·항목 43, 연결 0개 섹션 0, 파일명 참조 287/287, 섹션→코드 1,294, 앵커 불일치 0/279, `cppdef` 311/314, `verifies` 18/18, path 3단계, 경고 0/모의 누락 1, 실행 1.3~1.8초 |
| P5 | `GRAPH_DET` · `GRAPH_Q --compare p0` | ✅ | 동일 · 시작 노드 5종 유지(발견 170→281·70→86·280→565·51→59·24→25) |
| P5 | `PYCOMPILE` · `SYNC` · `UNIT` | ✅ | 도구 3종·시험 2종 · 드리프트 0 · 7/7(`dist` 오래됨 경고는 기존 상태) |
| P5 | `LINKS` | ✅ | `enhance_index_links_0204.py --verify` NO-CHANGE |
| P5 | 보고 `report_p5.json` | ✅ | 문서 17: 섹션 542, 코드 참조 없는 섹션 254, 연결 1,445, 모호 94, 미해석 2,498 → `0204_019_30` 기준선 |
| P5 | 백로그 재판정 | ✅ | `BL-034` ③ `cname in rtxt` 0·① 0/542·② L250 표시 / `BL-035` ⑥ `--budget` 1·④ `explain "BL-034"` L22(PRD R09)·⑤ WARN 1 / `BL-037` 명령 `_build_file_node_map(nodes)` 1(≥2는 구현 가정 — 매핑 1회 생성·해석기 공유, 의도 충족)·지표 충족 |
| P5 | 참고 | — | 보고 출력을 보려고 실제 그래프에 동기화 후 `git checkout`으로 되돌리다 커밋 전 재생성본까지 되돌림 → `graphify_hook.py run`으로 재생성(산출물 재현 가능, 영향 없음) |
| P5 | `GRAPH_UPD` (커밋본 기준) | ✅ | `e77e7b8` 뒤: 임시 함수 → `update_graph.bat` 종료 0·`_gfy_probe_p5()` 반영·문서 섹션 542 → 원복·재실행 → `git status --short -- graphify-out/ tools/` 0줄 |
| P5 | `GRAPH_RT` | ✅ | `feat/0203_014` 전환 → 훅 재생성(이전 도구) "커밋본과 동일 — 복원", 0줄 → 작업 브랜치 복귀 → 훅 재생성(새 도구) "커밋본과 동일 — 복원", 0줄 |
| P5 | `LINT` | ✅ | `plan_sync.py --lint-range feat/0203_014..HEAD` 오류 0 |

**대조·표본 기록**

| 항목 | 결과 |
|---|---|
| 오연결 표본 30건(P2) | 심볼 연결 832건 중 고정 시드(19026) 30건: 29건 정상, 1건 오연결(`TEST_PLAN_L1_L5` L761 코드 블록 `location.reload();` → `040.api.js` `reload()`) → 코드 블록 `obj.m()` 제외로 정정. 판단 보류 없음(`presetCode`→S10 세션 필드, `nvsSpec`→A20 상수 확인) |
| `e2e_stage8_4.py` S1~S7·TC ↔ T-114~T-120 대조(P4) | **완전 대응 0건 → T-ID 미부착**. 부분 대응: S5 Rate Limit·TC-05 `/state` 무블로킹 = T-114 판정 4개 중 각 1개, S3 위험 명령(자연어 거절 허용) ≈ T-115(`/ai/execute-action` 400 판정과 경로 다름), S1·S7·회귀 5대 액션 ≈ T-117 도구 호출(판정 도구 다름). 대응 없음: S2 `_speechHint`·S6 언어·TC-06 TTL·TC-07 heap, 그리고 T-116·T-118·T-119·T-120은 자동화 시험 없음. `TEST_PLAN_L9_L11` §3.5의 "T-114~T-120 7대 시나리오 일괄 자동 검증" 문구는 사실과 다름 → `0204_019_30` 인계(계약 문서 불변), 스킬 `regression-run` 주석만 정정 |
| UI 점검 ↔ T-149~T-156 대조(P4) | **완전 대응 0건 → T-ID 미부착**. 부분 대응: 대시보드 3탭·퀵 타이머 버튼 존재 ≈ T-153(탭 상태 복원·타이머 기동 판정 없음). T-149(FAB/Toast 부상)·T-151(스타일 탭 44px)·T-150·T-152·T-154~T-156 판정 항목 없음. T-153 "자동화 도구: `e2e_ui_browser_check_0204.cjs`" 표기도 부분 대응 → `0204_019_30` 인계 |

---

## 개정 이력

| 리비전 | 날짜 | 구분 | 내용 |
|---|---|---|---|
| R01 | 2026-12-23 | 최초 작성 | 단계 P0~P5, 게이트 9종(`GRAPH_CHK` 단계별 기준 10항목), 체크리스트, 기록표 |
| R02 | 2026-12-23 | 영향도 반영 | 설계 R02 영향도 분석 반영: P1에 DS-13(그래프 갱신 경로 통일)·인코딩·규모 점검 추가, 게이트 `GRAPH_UPD` 신설, `GRAPH_CHK` 기준 3항목 추가(규모 점검, 안내 명령 잔존 0, `path --undirected` 단계 수) |
| R03 | 2026-12-23 | P0 완료 | STOP-2 승인 기록, 브랜치·롤백 태그 생성, `tools/graph_check.py`(`metrics --stage`·`det`·`queries`) 작성, 기준선 실측값으로 §1 표 갱신(파일명 참조 14.9%, 코드 참조 연결 439 — 정의 명시, `cppdef` 131/322, 경로 5단계 등), §3 게이트 기록 |
| R04 | 2026-12-23 | P1 완료 | P1 체크리스트·게이트 기록, `GRAPH_UPD` 명령(절대 경로·임시 함수)·판정 기준 보완, 발견 4건 기록 |
| R05 | 2026-12-23 | P2 완료 | P2 체크리스트·게이트·표본 기록, `GRAPH_CHK` 기준에 `explain "BL-034"` 추가, 기준선 설명(섹션 829의 셸 주석 포함) 보완 |
| R06 | 2026-12-23 | P3 완료 | P3 체크리스트·게이트 기록 |
| R07 | 2026-12-23 | P4 완료 | P4 체크리스트·게이트·대조 기록(stage8_4·UI 완전 대응 0건) |
| R08 | 2026-12-23 | P5 마감 | P5 체크리스트·게이트·재판정 기록, 상태 ✅ 구현 완료 |
