# 계약·스펙·테스트 문서 재정비 — 진행 계획 및 체크리스트

| 항목 | 값 |
|---|---|
| 문서 ID / 파일 리비전 / 리비전 ID | `0204_019_32_plan_checklist` / `_01` / R08 |
| 최초 작성일 / 최종 수정일 | 2026-12-23 / 2026-12-23 |
| 상태 | ✅ 완료 — P0~P7(`BUILD_C3`는 사용자 지시로 제외). 태그·병합은 사용자 요청 시 |
| Refs 키 | `0204_019_30` (커밋 trailer `Refs` 값) |
| 근거 | [0204_019_30_prd_01.md](0204_019_30_prd_01.md) R10 · [0204_019_31_design_01.md](0204_019_31_design_01.md) R09 |
| 브랜치 / 롤백 태그 | `docs/0204_019-docs-restructure`(분기점 `feat/0203_014` `4a4b766`) / `rollback/0204_019_30_p0_baseline` (`4a4b766`) |
| 방법론 | [Agent SOP 적용본 `0204-R007-r08`](../Impl_method/0204_Impl_method_R007.md) |

범례: 📝 작성 중 · 📌 확정 · ⏳ 착수 대기 · 🔄 진행 · ✅ 구현 완료 · ⏸ 이연

---

## §0. 진행 현황

> **재개 정보** — STOP-2 승인(2026-12-23). P0 완료(`56ad352`), P1 완료(`8417350`·`7118bca`), P2 완료(`9ccf577`~`21f7403`), P3 완료(`d8516c9`~`8517749`, 24커밋, 세트 버전 `CBD v5.6`), P4 완료(`08d5acb`~`7a32f7f`, 8커밋, `CBD v5.8`, 카탈로그 162행), P5 완료(`b4e6aff`~`fda0ee4`, 13커밋, 머리 주석 190개), P6 완료(`f98db24`~`bdcfd96`, 5커밋, SOP 적용본 `0204-R007-r09`). P7 완료(전체 게이트 — `BUILD_C3` 사용자 지시로 제외, 그래프 재생성 커밋, `BL-039` 해소·`BL-049` 등록, 동결 해제). 다음: 태그 `done/0204_019_30`·병합(사용자 요청 시) → C++ 의심 `BL-040`~`043` → `0204_019_40`(입력 §4). ~~재편 기간 계약 문서 변경 동결~~ → P7에서 해제. 기준선 저장 위치 `src/v0204/tools/.tmp/docs_restructure/`(Git 제외). 재편 기간(P2~P3)에는 다른 작업의 계약 문서 수정을 동결한다(진행 현황에 표시).

| 단계 | 내용 | 설계(DS) | 요구사항 | 상태 | 커밋 |
|---|---|---|---|:-:|---|
| P0 | 브랜치·롤백 태그, 기준선(그래프 보고·문서 인벤토리·대상별 서술 지도·T-ID 정의 수·머리 주석 실측·코드 주석 참조·L2 절 번호·BE 빌드 크기) | DS-03·10·13 | — | ✅ | `56ad352` |
| P1 | **도구 일괄**: 규칙 초안 + 검사·변환 도구 전부를 현행 문서 대상으로 먼저 완성(`DOCFMT`·`md_links`·`commit_contracts` 이중 모드·`validate_contracts`·그래프 동기화·`graph_check` 기준·`test_catalog`·`HDRCHK`) | DS-02·04·05·06·07·08·09·10·11(도구)·13(도구)·15·17 | REQ-03·04·07·08·12 | ✅ | `8417350` · `7118bca` |
| P2 | **기계적 재배치**(스크립트): 이력 추출 → `CHANGELOG`·`history/`, 폴더 이동(`git mv`), 링크 재배선, 도구·훅·CI 경로 전환 | DS-01·05·14(경로)·15 | REQ-01·05, NFR-02·05 | ✅ | `117a24e` · `9ccf577` · `4b9c83d` · `d12c7e6` · `21f7403` |
| P3 | **문서별 완성**(문서 하나씩 끝까지): 분리·통합 → 이전 스펙 흡수·현행화 → 단일 정의·항목 템플릿·표기·태그·`**대상 코드**:` | DS-01·02·03·04·07·12 | REQ-01·02·04·06·09, NFR-01 | ✅ | `d8516c9`~`8517749` (SPEC `ffa2590`·`4235b77`·`7461fc3` · API `a9d8053`·`cb3a2d2` · BUDGET `d6a3fdb`·`e1ceaee` · STATE `1749c72`·`a219cab`·`5517052` · CONTRACT `6040327`·`08ede5b` · FLOW `4c736b7`·`f725bc8`·`874c813` · README `ab5b46e`·`2742acc` · MOVE_MAP `4efdd84` · 통폐합 `4cf3f9a`) |
| P4 | TEST_PLAN 카탈로그화: 판정 대조, 자동 항목 본문 삭제, `TEST_MANUAL` 3종 정리 | DS-11 | REQ-10, NFR-03 | ✅ | `08d5acb`(BL-044) · ① `a87f867` · ② `c1aa295` · ③ `d478553` · MOVE_MAP `680f2ab` · `7563733` · `7a32f7f` |
| P5 | 소스 머리 주석: 초안 생성 스크립트 → 검토·현행화 → BE 8 · FE 2 · 도구 1 커밋 | DS-13 | REQ-14, NFR-06 | ✅ | BE `b4e6aff`·`bd5497c`·`f92a9ac`·`d5e3290`·`b853362`·`65de21e`·`3232372`·`3c1e894` · 도구 `ccb0026` · FE `afb2480`·`fda0ee4` · 도구 수정 `2301eeb`·HDRCHK 전체 |
| P6 | 운영 규칙·문서 맵(라우팅 표)·스킬·SOP 적용본 | DS-14·17 | REQ-11 | ✅ | AGENTS `f98db24` · 규칙 `46ab307` · SOP r09 `649bbee` · 스킬 `e1edd06` · 도구 README `bdcfd96` |
| P7 (Pn) | 마감: 전체 게이트(`BUILD_C3` 1회), 그래프 재생성·보고 비교, 분량 비교, 백로그·진행 현황 | DS-16 | REQ-13, NFR-04 | ✅ | 기록·백로그 커밋 + `graphify-out` 커밋(§3 P7). `BUILD_C3` 제외(사용자 지시), NFR-04 미달 → `BL-049` |

### §0.1 진행 방식 (R06 효율화)

| 항목 | 이전 계획(R05) | 바꾼 방식 | 효과 |
|---|---|---|---|
| 문서 손질 횟수 | 같은 문서를 이동(P3)·정리(P4)·이전 스펙 흡수(P6)에서 세 번 열고 세 번 검증 | **문서별 완성**(P3): 문서 하나를 분리·흡수·정리까지 끝내고 다음 문서로. 이동 커밋과 내용 커밋은 문서마다 나눔(NFR-05 유지) | 문서 읽기·검증 3회 → 1회. 완성된 문서부터 바로 `DOCFMT` 오류 0 |
| 도구 개발 | P1·P2·P5·P6·P7에 흩어짐 | **P1에 모음**. 모든 도구를 현행 문서·코드로 먼저 시험하고(`--self-test`·현행 기준선 재현), 이후 단계는 도구를 쓰기만 함 | 도구 맥락을 한 번만 올림. 문서 작업 중 도구 결함으로 멈추는 일 감소 |
| 기계적 작업 | 수작업 위주 | **일회용 스크립트**(`.tmp/docs_restructure/scripts/`, Git 제외): 이력 절 추출·행 수 대조, 시점 태그 후보 목록, 머리 주석 초안(그래프의 공개 함수·라우트로) | 반복 편집 시간 감소, 대조는 자동 |
| 검사 적용 | `DOCFMT`를 P4 이후 전체에 일괄 | **완성 문서 목록**(`docfmt` 대상)을 문서 완성 때마다 늘림 | 중간 단계에서도 게이트가 의미 있음 |
| 그래프 갱신 | 커밋마다 훅 실행 가능 | 문서 커밋은 `GRAPHIFY_SKIP_HOOK=1`, 그래프 검사는 사본(`--graph`)으로 단계 끝에만. `graphify-out/`은 마감 1회 커밋 | 커밋 시간 단축, 산출물 잡음 없음 |
| 빌드·번들 게이트 | BE 폴더 커밋마다 판단, FE 4커밋마다 `STAGING` | BE는 커밋마다 `HDRCHK --diff-base`(주석 외 변경 0)만, **`BUILD_S3`는 BE 8커밋 뒤 1회**. FE는 JS 1커밋·CSS+HTML 1커밋, 커밋마다 `STAGING`(원칙 3) | 빌드 8회 → 1회, FE 번들 재생성 4회 → 2회 |
| 게이트 등급 | 단계마다 여러 게이트 | 단계 중간: `run_unit --only docfmt,catalog,contracts`(quick). 단계 끝: 해당 게이트 전체. 마감: full | 반복 실행 시간 감소 |
| 단계 수 | P0~P9(10) | P0~P7(8) | 보고·기록 지점 감소 |

- **바뀌지 않는 것**: 설계 결정(D-1~D-16), 승인 범위, 커밋 분리 원칙(이동 ↔ 내용), 수용 기준·목표 지표.
- **선택(사용자 지시 시)**: P5 머리 주석은 문서와 파일이 겹치지 않고, L1 문서 목차가 설계(DS-02 §2.a)로 이미 정해져 있다. 그래서 P3와 **병렬**(별도 작업 트리의 하위 에이전트)로 돌릴 수 있다. 다만 토큰 사용이 늘고 `관련 문서` 해석 확인은 P3 뒤로 미뤄지므로, 기본은 순차다.

---

## §1. 게이트

| 게이트 ID | 명령 | 통과 기준 | 적용 시점 |
|---|---|---|---|
| `PYCOMPILE` | `python -m py_compile <변경·신규 .py>` | exit 0 | P1 |
| `DOCFMT` | `python src/v0204/tools/test_unit/check_doc_format_0204.py [--paths …]` (`--self-test` 포함) | P1: 자기 시험 통과. P3~: **완성 문서 목록** 오류 0(크기·`F07`·`F10` 경고는 기록) | P1, P3~P7 |
| `HDRCHK` | `python src/v0204/tools/test_unit/check_src_header_0204.py [--files …]` + `--diff-base HEAD~1 --files …` | 템플릿 통과, 주석 외 변경 0 | P1(자기 시험), P5 커밋마다, P7 |
| `CATALOG` | `python tools/test_catalog.py --check` | exit 0 | P1(현행 문서로 생성 시험), P4~P7 |
| `CONTRACTS` | `python src/v0204/tools/commit_contracts_0204.py --dry-run --strict` | exit 0 | P1~P7 |
| `LINKS` | `python src/v0204/tools/enhance_index_links_0204.py --verify` + `python tools/md_links.py check` | exit 0 / 깨진 링크가 P1 기준선 이하, 재편 문서 대상 0 | P1(기준선), P2~P7 |
| `GRAPH_DET` | `python tools/graph_check.py det` + `idstab` | 동일 / 섹션 ID 불변 | P1, P7 |
| `GRAPH_CHK` | `python tools/graph_check.py metrics --stage P1\|P3\|P7` | 설계 DS-10 §10.c 기준 | P1(현행 문서로 동작 확인), P3, P5(`documented_in`), P7 |
| `GRAPH_Q` | `python tools/graph_check.py queries --compare p0` | 기준 질의 5종 시작 노드 같거나 개선 | P1, P2, P3, P7 |
| `GRAPH_REPORT` | `python tools/graphify_sync_docs.py --graph <사본> --json …` → P0 보고와 비교 | 설계 DS-04 목표치 | P0(저장), P3, P7 |
| `UNIT` | `python src/v0204/tools/test_unit/run_unit_0204.py` (중간: `--only docfmt,catalog,contracts`) | 전 항목 통과 | 단계 끝마다 |
| `BUILD_S3` | `pio run -e esp32-s3-zero -j 12` | exit 0, RAM·Flash 바이트가 P0와 같음 | P0(기준), P5(BE 8커밋 뒤 1회) |
| `BUILD_C3` | `pio run -e esp32-c3-zero -j 12` | exit 0 (주석만 바뀌었음은 `BUILD_S3` 크기 동일·`HDRCHK`로 확인) | P7 |
| `STAGING` | `python src/v0204/tools/pio_gzip_0204.py --no-zip` | exit 0, 예산 `strict` 통과, `fe/dist` JS·CSS 바이트 동일 | P5(FE 커밋마다, 2회) |
| `E2E_SRC`·`E2E_DIST` | `node src/v0204/tools/test_e2e/e2e_ui_browser_check_0204.cjs [--dist]` | exit 0, 콘솔 에러 0 | P5(FE 뒤 1회), P7 |
| `DIST_FRESH` | `pio_gzip_0204.py --no-zip` 후 `git diff --exit-code -- src/v0204/fe` | exit 0 | P7 |
| `SYNC` | `python tools/sync-agent-configs.py --check` | exit 0 | P1(규칙 초안), P6, P7 |
| `DEVICE` | `e2e_stage8_4.py`·`e2e_phase2.py <IP>` | 판정을 보탠 항목 PASS | P4(판정을 보탠 경우만) |
| `AUDIT` | `python tools/progress_audit.py --check` | 경고 0 | P7 |
| `LINT` | `python tools/plan_sync.py --lint-range feat/0203_014..HEAD` | 오류 0 | P7 |

> PRD의 `E2E_UI`는 `E2E_SRC`·`E2E_DIST`를 뜻한다.

**목표 지표**(설계 DS-04·DS-11·DS-13·DS-16)

| 지표 | 기준선 | 목표 | 확인 |
|---|---|---|---|
| 모호 참조(L1~L3) | 91(P0, 계약 문서 12종) | ≤ 30 | P3, P7 |
| 코드 참조 0개 섹션 비율(L1~L3) | 37%(P0, 158/427) | ≤ 25% | P3, P7 |
| 정의 소유 절의 `**대상 코드**:` 보유율 | — | 100% | P3, P7 |
| 계약 문서 본문 개정 이력 절 / 제목 시점 태그 | 12종 / 54 | 0 / 0 | P2 / P3 |
| 카탈로그 행 수 | **162**(P1 `test_catalog.py` 실측: 제목·표 행·목록 항목 정의 + 인덱스 전용 2. P0의 143은 목록형 정의 T-158~T-177을 빠뜨린 값) | 162 | P4 |
| 자동 항목 본문 | 19 | 0(판정 대조 완료분) | P4 |
| 머리 주석 템플릿 통과 | BE 40/79 · FE·도구 0 | 186/186 | P5 |
| BE 빌드 크기 | RAM 104,380 B · Flash 1,544,464 B | 같음 | P5, P7 |
| 이전 스펙 파일(`docs/spec/0204-v00*`) | 97 | 0 | P3 |
| L1~L3 본문 총량(NFR-04) | 447.9KB(P0, 계약 문서 12종) | ≤ 336KB(75%) | P7 |
| 문서 40KB 초과 / `##` 절 12KB 초과 | 5종 / 7개(P0) | 경고 목록으로 관리(`DEC-05` ②) — TEST_MANUAL 3종은 각 40KB 이하 목표 | P3, P4, P7 |

---

## §2. 단계별 체크리스트

### P0 — 기준선
- [x] STOP-2 승인 기록(설계서 📌, C++ 79개 머리 주석 승인 포함) — 사용자 "현 상태 유지"(2026-12-23)
- [x] 브랜치 `docs/0204_019-docs-restructure` 생성, 태그 `rollback/0204_019_30_p0_baseline`(`4a4b766`)
- [x] 그래프 보고 기준선 `report_p0.json`(현행 그래프 사본으로 `graphify_sync_docs.py --json`)
- [x] 문서 인벤토리·대상별 서술 지도·T-ID 정의 수·코드 주석 문서 참조·L2 절 번호 목록 → `baseline_p0.json`, 머리 주석 실측 → §3
- [x] `BUILD_S3` 크기 기준, `UNIT`·`CONTRACTS`·`LINKS`(현행)
- [x] 설계·계획 문서 커밋 `56ad352`

### P1 — 도구 일괄 (현행 문서로 먼저 검증)
- [x] 규칙 초안(`.agents/rules/contracts.md` 새 절): 문서별 표준 목차·항목 템플릿·표기 표준·코드 참조 표기·크기 상한·검사 규칙 코드표(DS-02 §2.a~c·DS-04·DS-08·DS-17) → `SYNC`
- [x] `check_doc_format_0204.py`(`F01`~`F11`·`S01`·`S02`·`D01`·`D02`, `--self-test`, 출력 형식 DS-17) + `run_unit` `docfmt`(완성 문서 목록 방식, 처음에는 빈 목록)
- [x] `tools/md_links.py` `check`·`rewrite`·`where` → 링크 기준선 저장
- [x] `commit_contracts_0204.py`: **`CHANGELOG_0204.md`가 있으면 통합 이력 모드, 없으면 현행 모드**(이중 모드 — P2 전환 전에도 CI 무중단), 문서 목록을 설정 한 곳으로, `--targets`·`--refs`·`CHANGELOG` 동반 검사·영향 안내
- [x] `validate_contracts.py`: 절 번호 대신 표기(경로·상수명)로 찾고, 읽을 문서를 후보 목록(`API_0204.md` → 없으면 `SPEC_0204.md`)에서 고름
- [x] `tools/graphify_sync_docs.py`: 앵커 기반 섹션 ID, `defines`, `documented_in` 해석기, T-ID 정의 위치(카탈로그 행·`TEST_*` 지도), 제외 경로 설정 / `graph_check.py`: `idstab`·§10.c 기준·`--stage P1|P3|P7`
- [x] `tools/test_catalog.py` `--write`·`--check`(대상 파일 패턴 설정 — 현행 분할 3종으로 생성 시험) + `run_unit` `catalog`(P4부터 활성)
- [x] `check_src_header_0204.py`(기본·`--diff-base`·`--files`·주석 속 문서 참조 경고, 자기 시험) + `run_unit` `hdrchk`(완성 파일 목록 방식)
- [ ] 일회용 스크립트(`.tmp/docs_restructure/scripts/`, Git 제외): 이력 절 추출·행 수 대조(P2 착수 시), 시점 태그 후보 목록(P3), 머리 주석 초안 생성(P5) — **사용 단계 착수 시 작성으로 변경**(대상 문서 구조가 바뀐 뒤 만들어야 한 번에 맞음)
- [x] `PYCOMPILE`·`UNIT`·`CONTRACTS`·`LINKS`(기준선)·`GRAPH_DET`·`GRAPH_CHK --stage P1`·`GRAPH_Q`

### P2 — 기계적 재배치
- [x] 커밋 ①(이력): 문서별 개정 이력 절 → `docs/history/REVISIONS_<문서>_0204.md`(스크립트 추출, 행 수 자동 대조), `docs/CHANGELOG_0204.md`(세트 버전 규칙·버전 전환표·`CBD v4.0` 행), 6문서 "버전:" 안내 줄 삭제 → `commit_contracts`가 통합 이력 모드로 전환됨
- [x] 커밋 ②(이동만, `git mv`): `specification/`·`contracts/`·`verification/`·`history/`, `AUDIT_LOG`, TEST_PLAN 분할 3종 → `TEST_MANUAL_L*_0204.md`(D-11), `UI_TERMINOLOGY` 백업
- [x] 커밋 ③(경로): `md_links.py rewrite`(파일 단위 이동분 — impl_plan은 링크만, D-4), 도구 경로 설정·`.graphifyignore`·`tools/pre-commit.sh`·`ci_4_ui_e2e_001.yml`, TEST_PLAN T-36~T-40 기대값 + `CHANGELOG` 행(F-21)
- [x] `CONTRACTS`(정상 + `CHANGELOG` 누락 시 실패 확인)·`LINKS`·`UNIT`·`GRAPH_Q`

### P3 — 문서별 완성 (문서마다: 커밋 ① 분리·이동(내용 그대로) → 커밋 ② 정리)
- 문서마다 할 일: 표준 목차(DS-02 §2.a) → 이전 스펙 해당분 흡수·현행화(DS-12, `SPEC_MERGE_MAP` 행) → 단일 정의(요약 + 링크, 값 불일치는 `BL`) → 항목 템플릿·표기 표준 → 시점 태그·이력성 절(`MILESTONES`) → `**대상 코드**:` → `MOVE_MAP` 행 → `md_links.py rewrite`(절 단위 이동분) → `docfmt` 완성 목록에 추가 → `DOCFMT`·`LINKS`
- [x] ① `SPEC_0204` → `SPEC`·`API`·`ADR`(부록 A, UI 규격 SPEC — D-12, ADR 절 형식 — D-15) + v002 `APP-01`·`APP-02`·`FN-*` 흡수 + v001 파일 역할(SPEC 모듈 표 "역할" 열 초안)
- [x] ② `STATE`(+ v002 `APP-03` 상태 매트릭스) ③ `CONTRACT`(§7 해결 행 보관, + `APP-03` 뮤텍스) ④ `FLOW`(크기 경고 확인, 번호 유지 — D-7) ⑤ `BUDGET`(§10 보관)
- [x] ⑥ `README` 색인(문서 목록·정의 소유 표·영향 매트릭스·모듈↔파일 지도·기능 지도·용어집 — D-13·D-14, v002 마스터 인덱스 흡수), `AGENT_OPERATIONS` 흡수 대상 목록 작성(반영은 P6)
- [x] L2 절 번호가 P0 목록과 같음(재번호 0, 결번 허용 — D-7)
- [x] `docs/spec/0204-v001`·`0204-v002` → `src_backup/v0204_backup/docs_spec/`, 새 사양 내용은 별도 커밋(`Req: REQ-09`, `CHANGELOG` 행)
- [x] 표본 15개 리뷰·정의 절 `**대상 코드**:` 목록(100%) §3 기록
- [x] `DOCFMT`(L0~L2 완성 문서 오류 0)·`CONTRACTS`·`LINKS`·`UNIT`·`GRAPH_CHK --stage P3`·`GRAPH_Q`·`GRAPH_REPORT`(중간)

### P4 — TEST_PLAN 카탈로그화
- [x] 수동 판정(물리 조작 후보 6개 → 본문 확인), `**구분**:` 표시, 표 행 항목 23개 → 제목 절, 인덱스 전용 T-68·T-69 출처 확인
- [x] 자동 항목 판정 대조 → `0204_019_33_crosscheck_01.md`(누락 0, 보탠 판정은 `DEVICE`)
- [x] 자동 항목 본문 삭제(대조 완료분), `TEST_PLAN` 표준 목차·카탈로그(`--write`, 143행), `TEST_MANUAL` 3종 템플릿·크기 기록 → `docfmt` 완성 목록에 L3 추가
- [x] `CATALOG`·`DOCFMT`·`CONTRACTS`·`LINKS`·`UNIT`

### P5 — 소스 머리 주석
- [x] 초안 생성(스크립트: 그래프의 공개 함수·라우트·`[def]`, v001 역할 요약, 기존 머리 내용) → 파일별 검토·현행화·이력 줄 삭제·`관련 문서`
- [x] BE 8커밋(폴더별), 커밋마다 `HDRCHK --diff-base` → 8커밋 뒤 `BUILD_S3` 1회(크기 = P0)
- [x] FE 2커밋(JS 56 / CSS 20 + `index.html`), 커밋마다 `STAGING`(번들 포함, `fe/dist` JS·CSS 바이트 동일)·`HDRCHK --diff-base` → `E2E_SRC`·`E2E_DIST` 1회
- [x] 도구 1커밋(30), `UNIT`·`HDRCHK --diff-base`
- [x] FE·도구 본문 주석의 문서 절 참조 현행화(D-9, 해당 커밋에 포함). BE 본문 주석 변경 0 확인
- [x] SPEC 모듈 구성 표 "역할" 열 확정(머리 주석 `기능 요약` 기준)
- [x] `hdrchk` 완성 목록 = 186, `GRAPH_CHK`(`documented_in` 해석 100%)

### P6 — 운영 규칙·문서 맵·스킬
- [x] `AGENTS.md` §2 라우팅 표(D-13·DS-17, MOVE_MAP 안내 한 줄)·§3 원칙 4·§4·§5(`AGENT_OPERATIONS` 흡수분)·§6, `DOCFMT` `D02` 통과 → `AGENT_OPERATIONS_0204.md` 삭제
- [x] (P3 인계) 규칙·스킬의 옛 표기 정정: `backend-cpp.md` `isDangerousAction` → `CT10_AI::isForbiddenAIFunction()`, `SPEC §5.1.4`·`CONTRACT §7.15~7.18` 등 옛 절 참조(→ `md_links.py where`), README 옛 §4·§5(워크플로·커밋 도구 설명)는 `history/MILESTONES_0204.md` 보관본을 바탕으로 새 절차로 재작성
- [x] `.agents/rules/contracts.md` 전면 개정, `backend-cpp.md`·`frontend-js.md`(SPEC §6 컨벤션 흡수)·`frontend-css.md`·`tools-pipeline.md`(머리 주석)
- [x] 스킬 `contract-update`(기여자 순서)·`regression-run`·`build-and-flash`·`bundle-frontend`(링크 경로), `src/v0204/tools/README.md`(새 도구·규칙 코드표), 새 검사의 CI 적용 안내(F-22)
- [x] SOP 적용본 `0204-R007-r09`(§0 `ssot`·`approval_required`·`track_override`, §5.2 `LINKS`, §P P-04 — F-17), `.agents/rules/impl_method.md`, `AGENTS.md` §7 인용 리비전
- [x] `sync-agent-configs.py` → `SYNC`, `LINKS`

### P7 (Pn) — 마감
- [x] 전체 게이트: `DOCFMT`·`HDRCHK`·`CATALOG`·`CONTRACTS`·`LINKS`·`GRAPH_DET`·`GRAPH_CHK`·`GRAPH_Q`·`UNIT`·`DIST_FRESH`·`E2E_DIST`·`SYNC` — `BUILD_C3`는 사용자 지시("ESP32-C3 빌드 제외")로 생략
- [x] 그래프 재생성(`python tools/graphify_hook.py run`) → `GRAPH_REPORT` 최종 비교(목표 지표), 추적 질의 2종(파일 → 절·시험, 절 → 코드), `md_links.py where` 표본 10건
- [x] 분량 비교(NFR-04), 크기 경고 목록 — 목표 미달 → `BL-049`
- [x] 백로그 `BL-039` 해소 이력, `BL-038` 대상 수 갱신, 진행 현황 재집계·동결 해제 → `AUDIT`
- [x] `0204_019_40` 입력 메모(§4)(사용한 양식·도구·검사 규칙·효율화 방식)
- [x] 커밋(작업 커밋 → `graphify-out/` 별도 1회), `LINT`
- [ ] 태그 `done/0204_019_30`, `feat/0203_014` 병합 — 사용자 요청 시

---

## §3. 게이트 기록표

| 단계 | 게이트·항목 | 결과 | 비고 |
|---|---|:-:|---|
| P0 | 분기점·태그 | ✅ | `feat/0203_014` `4a4b766` → `docs/0204_019-docs-restructure`, `rollback/0204_019_30_p0_baseline` |
| P0 | `GRAPH_REPORT` 기준선 | ✅ 저장 | `.tmp/docs_restructure/report_p0.json` — 전체 문서 17·섹션 542·코드 참조 0개 254·모호 94·연결 1,445·미해석 2,503. **계약 문서 12종**: 섹션 427·코드 참조 0개 158(37%)·모호 91·연결 1,318 |
| P0 | 문서 인벤토리 | ✅ | 12종 447.9KB·7,525줄·H4 이상 60. 40KB 초과: SPEC 77.0·CONTRACT 46.4·FLOW 49.3·L6_L8 42.8(+`AUDIT_LOG` 절 기준). `##` 12KB 초과 7개(설계 F-24) |
| P0 | 대상별 서술 지도 | ✅ | API 경로 60개 중 43개가 3개 이상 문서에, 뮤텍스 7개 중 2개, 태스크 4개 모두(`baseline_p0.json` `targets`) |
| P0 | T-ID 정의 | ✅ | 분할 3종 제목 118 + 표 행 전용 23 = 141, 인덱스 전용 2(T-68·T-69) → 카탈로그 기준 143 |
| P0 | 머리 주석 실측 | ✅ | BE 79(머리 있음 79·`기능 요약` 40·이력 줄 61/46파일 — 측정식 차이로 PRD 64와 다름), FE JS 54(`기능 요약` 8)·CSS 20(9)·오프라인 2·`index.html` 0, 도구 30(이력 줄 11/11파일) |
| P0 | 코드 주석 문서 참조 / L2 절 번호 | ✅ 저장 | 37곳 / FLOW 36·STATE 36·CONTRACT 30·BUDGET 33개 번호 |
| P0 | `BUILD_S3` | ✅ | RAM 104,380 B · Flash 1,544,464 B(`build_s3_p0.log`) |
| P0 | `UNIT`·`CONTRACTS`·`LINKS` | ✅ | 7/7 PASS · exit 0 · exit 0 |
| P1 | `PYCOMPILE` | ✅ | 신규 4종(`tools/md_links.py`·`tools/test_catalog.py`·`check_doc_format_0204.py`·`check_src_header_0204.py`) + 수정 5종(`commit_contracts`·`validate_contracts`·`run_unit`·`graphify_sync_docs`·`graph_check`) |
| P1 | `DOCFMT --self-test` / 현행 문서 `--all` | ✅ 15/15 / 기준 기록 | 현행 13종: 오류 345(F09 171·F04 65·F08 50·F02 13·F03 13·D01 13·F05 11·F06 6·F01 3)·경고 52(F07 36·S02 7·S01 6·F10 3) — `docfmt_p1_all.json`. 완성 문서 목록은 비어 있음(P3부터) |
| P1 | `HDRCHK --self-test` / `--all` | ✅ 18/18 / 기준 기록 | 언어 8종 표준 통과·H01~H05·H09(4언어) 검출. 대상 190(PRD 약 186 + 신규 도구 4): 오류 234(H02 164·H04 47·H01 22·H03 1)·경고 H06 3 — `hdrchk_p1_all.txt`. 실제 190개 파일에 주석만 추가 시 주석 외 변경 오판 0. 완성 목록 = 신규 도구 4종(오류 0) |
| P1 | `md_links.py` | ✅ | 임시 트리 시험: 파일·절 단위 재배선, 이동한 파일 안 상대 링크, 2회 실행 변경 0(멱등), 재배선 후 깨진 링크 0, `where "SPEC §5.1.4"`·상위 절 조회. **링크 기준선**: 문서 230·깨진 링크 3,373(고유 181) — v002 내보내기 잔재 3,194(`start_span`/`end_span`, 백업 예정)·계약 문서 26·impl_plan 131·`README_v0.0.6.kr.md` 21·매뉴얼 1 → `links_p1.json` |
| P1 | `commit_contracts` 이중 모드 | ✅ | 현행 `--dry-run --strict` exit 0. 임시 저장소: CHANGELOG 1행(`CBD v4.0`→`v4.1`, `same`, `\|` 이스케이프), 표 없음 오류, 계약 문서만 스테이징 → exit 3, CHANGELOG 함께 → 0, 영향 안내 출력, 재편 배치 판별 |
| P1 | `validate_contracts --strict` | ✅ | 후보 문서 목록(`API_DOC_CANDIDATES`)·절 번호 문구 제거, exit 0 |
| P1 | 그래프 동기화(사본) | ✅ | 앵커 기반 ID(`doc_<경로>__<앵커>`·`item_<경로>__<ID>`), `defines`·`documented_in`·T-ID(TEST_PLAN·TEST_MANUAL) — 보고 합계 P0와 동일(섹션 542·모호 94·연결 1,445), `verifies` 18 유지, 머리 주석 관련 문서 필드 2(신규 도구, 절 참조 0) |
| P1 | `GRAPH_CHK --stage P1` | ✅ 16/16 | 0204_019_26 기준 15 + `idstab`(섹션·항목 ID 585 변경 0). 참고: `defines` 0, ADR 절 0·허브 3, T-ID 제목 중복 0(`T-154`·`T-154-FE`는 다른 ID — 검사식 정정) |
| P1 | `GRAPH_DET` / `GRAPH_Q --compare p0` | ✅ / ✅ | 그래프·보고 동일 / 시작 노드 5종 유지 |
| P1 | `test_catalog.py` | ✅ | 현행 분할 3종으로 생성 시험: 행 162 · 자동 21 · 수동 0 · 미구현 141, 코드 T-ID 누락 0. 목록형 정의(`- **T-158. …**`, 범위 `T-159~T-162`) 지원 추가 |
| P1 | `UNIT` | ✅ 10/10 | 신규 `docfmt`·`catalog`(구간 없음 → 생략)·`hdrchk`(완성 4종) 포함. `--changed` 매핑: `docs/contracts/`·`docs/` → `docfmt`·`catalog`, `fw/*.h·.cpp` → `hdrchk` |
| P1 | `CONTRACTS`·`LINKS`·`SYNC` | ✅ | exit 0 · `enhance --verify` 0 + `md_links check --baseline` 기준선 밖 0 · 드리프트 0 |
| P2 | 커밋 ① 이력 | ✅ `9ccf577` | 개정 이력 절 11종 → `history/REVISIONS_*`(행 수 자동 대조 일치, 합계 247행), `CHANGELOG_0204.md`(버전 전환표 11행, 첫 행 **CBD v5.0** — D-6 정정), "버전:" 줄 6·목차 줄 7 삭제, `MOVE_MAP` 이력 절 11행. SPEC AI 빠른 참조의 `BUDGET §7` 오링크(기존) 정정. pre-commit 통합 이력 모드 통과 |
| P2 | 재배선 도구 결함 | ✅ 정정 `117a24e` | 첫 실행에서 옮겨지지 않은 링크까지 정규화(`./x`→`x`, `폴더/`→`폴더`)해 무관 파일 18개 변경 → 전부 되돌리고(`git checkout`) "옮겨진 대상만" 규칙·대응표 표 인식·`history/` 제외로 고친 뒤 재적용. 임시 트리 시험에 `./`·`폴더/` 보존 사례 추가 |
| P2 | 커밋 ② 이동 | ✅ `4b9c83d` | `git mv` 8건(유사도 100%, 내용 변경 0): SPEC → `specification/`, TEST_PLAN → `verification/`, 분할 3종 → `verification/TEST_MANUAL_L*`, README → `docs/`, AUDIT_LOG → `history/`, UI_TERMINOLOGY → `src_backup/v0204_backup/docs_ref/`. 선행 `3eaf49d`(`commit_contracts` 필수 목록에서 API·ADR 보류 — P3에서 추가) |
| P2 | 커밋 ③ 경로·링크 | ✅ `d12c7e6` · `21f7403` | 도구(`enhance_index_links` 대상·`run_unit` 매핑·`md_links` 경로)·`.graphifyignore`·`pre-commit.sh`·`ci_4` 경로 필터 / 링크 44개 재배선(AGENTS 9·README_v0.0.6 6·docs/README 13·SPEC 4·TEST_PLAN 6·CONTRACT 2·tools/README 2·impl_plan 1·v001 1), T-36 기대값·진단 행 + CHANGELOG |
| P2 | `CONTRACTS` | ✅ | 재편 배치·통합 이력 모드 `--dry-run --strict` exit 0, pre-commit 통과 |
| P2 | `LINKS` | ✅ | `enhance --verify` 0. `md_links`: 깨진 링크 3,367 → 3,358(감소). 기준선 밖 10건은 README 이동으로 키(파일 경로)만 바뀐 **기존** 깨진 링크로 전수 대조(설명 안 되는 것 0) → 새 기준선 `links_p2.json` |
| P2 | `UNIT` | ✅ 10/10 | |
| P2 | `GRAPH_Q`·`GRAPH_CHK P1`(사본) | ✅ / ✅ | 시작 노드 5종 유지 / 통과. 보고: 문서 16·섹션 509(감사 이력 보관·개정 이력 절 제거)·모호 71·연결 1,198, `verifies` 18·미확인 T-ID 0 |
| P2 | `CATALOG`(생성 시험) | ✅ | `verification/TEST_MANUAL_L*` 기준 행 162 · 자동 21 · 오류 0 |
| P3 | 커밋 구성 | ✅ 24커밋 | 문서마다 ① 분리·보관(원문 이동) → ② 형식 정리(값 불변) → ③ 이전 스펙 흡수·코드 기준 현행화(`Req: REQ-09`, 세트 버전 MINOR +1: `CBD v5.1`~`v5.6`). 문서 순서 SPEC·ADR → BUDGET → API → STATE → CONTRACT → FLOW → README. 이전 스펙 대조는 하위 에이전트 4개(API 라우트 인벤토리·스키마·FN/APP-03·v001 역할)가 읽기 전용으로 분석, 결과는 `.tmp/docs_restructure/merge/` |
| P3 | 현행화(문서 오류 정정) | ✅ | 코드와 어긋난 서술을 코드 기준으로 정정: API 20건(`live-func` 경로·버전 2.0.4·AI 응답 스키마 6·도구 14종·차단 15종·Live 한도 = 일일 audioSec 1,800초·비용 기록만 등), STATE 우선순위(AutoOff 래치 1순위 — 문서는 OVERRIDE 1순위였음)·`MOTION_BLOCKED` 행·`autoOffRt` 이름, CONTRACT 락 순서 [2-C]·`s_monitorMutex` 누락·async_tcp 스택, FLOW 부팅 순서(TM10·MON·런타임 설정 위치)·장애 5행, SPEC TriggerRule 기본값·hysteresis·레거시 로그 등 |
| P3 | 이전 스펙 통폐합 | ✅ `4cf3f9a` | `history/SPEC_MERGE_MAP_0204.md` 311행(v001 79 · APP-02/FN-03 36 · FN·APP-03 등 146 · APP-01 50), 미반영 '옮김'은 사유 기록(코드 미검증 3·형식 채택 보류 2). `docs/spec/` → `src_backup/v0204_backup/docs_spec/`(폴더 잠금으로 파일 단위 `git mv`), 0바이트 2개 삭제 |
| P3 | L2 절 번호(D-7) | ✅ | 기존 번호 전부 유지(제목 단계·태그만 정리). 결번 = 보관 절(BUDGET §7.1·§7.2·§8.1~§8.3·§8.5.2·§8.6·§10, STATE §7.4.3). 새 번호 FLOW §2.1(`tickLoop` 순서, §2 하위) 1개 |
| P3 | `DOCFMT` | ✅ 오류 0 · 경고 8 | 완성 목록 9종 등록(`673ec51`). 경고: 크기 SPEC 46.8KB(§4 15.9·§5 12.6KB)·API 53.3KB(§4 14.9KB)·FLOW 45.1KB·CONTRACT §7 18.7KB, CONTRACT §7.0 색인 표 F07 — `DEC-05` ② 경고 목록(마감 보고) |
| P3 | 표본 리뷰(DS-03) | ✅ 15/15 · 중복 1 | API 경로 3(`/state`·`/session/start`·`/diag` → API만 필드 정의) · 락 3(`CT10::s_stateMutex`·`N10::s_mutex`·`MON::s_monitorMutex` → CONTRACT §2) · 태스크 3(T-loop·T-async·T-ai) · FSM 상태 3(ENV_PAUSED·AUTOOFF_STOPPED·TIME_INVALID → STATE §2.1) · 화면 규격 3(하단 스택·44px·Z-index → SPEC §5.5·§5.7, CONTRACT §7.17·§7.22는 링크). **중복 1**: 태스크 스택·우선순위가 CONTRACT §1과 BUDGET §1에 모두 있음(T-dht·T-ai는 CONTRACT만) → `BL-044` |
| P3 | `**대상 코드**:` | ✅ 91절 · defines 100% | 정의 절 대상 코드 줄 91개(SPEC 17·API 30·STATE 14·CONTRACT 6·FLOW 1·BUDGET 9·ADR 관련 코드 10 외), 심볼 존재 전수 확인(없는 이름 `isDangerousAction` → 실제 `CT10_AI::isForbiddenAIFunction()`). BUDGET §9는 CSV·ini만이라 연결 0 → `pio_gzip_0204.py` 보탬 |
| P3 | `GRAPH_CHK --stage P3`·`GRAPH_Q`(사본 `g_p3.json`) | ✅ / ✅ | P3 판정 통과(대상 코드 절 defines 100%·ADR 절 10·허브 연결). 기준 질의 5종 시작 노드 유지 |
| P3 | `GRAPH_REPORT`(중간) | ✅ 모호 27 · ⏳ 코드 참조 0개 31.8% | L1~L3: 모호 참조 91(P0) → 73 → **27**(한정 표기 `003d78c`, 목표 ≤ 30 달성), 연결 1,318 → 1,509. 코드 참조 0개 절 158/427(37%) → 132/415(**31.8%**, 목표 ≤ 25%) — L1·L2만 49/237(20.7%). 남은 몫은 TEST_MANUAL 62/141(P4 T-항목 `**대상 코드**:`)·AGENT_OPERATIONS 12/20(P6 흡수 삭제) |
| P3 | `LINKS` | ✅ | `enhance --verify` 0. `md_links`: MOVE_MAP 124행(P3 121 + 3) → 재배선 11개. 깨진 링크 3,358 → **153**(이전 스펙 내보내기 잔재가 백업 경로로 빠짐), P2 기준선 밖 0 |
| P3 | `CONTRACTS`·`UNIT` | ✅ / ✅ 10/10 | pre-commit 통합 이력 모드 매 커밋 통과. `validate_contracts`가 API 짧은 경로를 인정하지 않아 `contracts` 단계 실패 → 도구 정정(`8517749`) 후 10/10 |
| P3 | 백로그 | ✅ `BL-040`~`BL-044` | 코드 의심(문서는 코드 기준으로 정정, 코드는 미수정 — 원칙 1): 동시성 3·트리거/타이머 4·웹 API 내부 5·설정 정합 6, 문서 위생 1(태스크 표 중복) |
| P4 | 착수 정리 | ✅ `08d5acb` | `BL-044` 태스크 표 단일 정의(BUDGET §1·§5 T-dht·T-ai, CONTRACT §1 값 → 링크) 해소. `BL-040`~`BL-043`(C++)에 진행 시점 메모 — 019_30 마감 뒤 별도 작업 단위, 019_40보다 먼저(사용자 결정) |
| P4 | 커밋 구성 | ✅ 8커밋 | ① 절 구조 정렬(내용 그대로) → ② 표준 목차·템플릿(`CBD v5.7`) → ③ 카탈로그·판정 대조(`CBD v5.8`) → MOVE_MAP 69행·재배선 3 → 대상 코드 보완 → 카탈로그 재생성 |
| P4 | 수동 판정 | ✅ 수동 4 | T-46(USB 분리 전원)·T-92(콜드 부팅 10회)·T-112(콜드 부팅 포함 스모크)·T-119(마이크 발화·스피커 청취). 설계 후보 6은 키워드 근사 — 본문 판정 결과 4. 나머지 비자동은 `미구현`(API·브라우저·grep으로 옮길 수 있음). T-68·T-69는 절차 없음(출처: 장애 진단표 행) |
| P4 | 판정 대조(NFR-03) | ✅ 누락 0 | [0204_019_33](0204_019_33_crosscheck_01.md): 자동 21 → 일치 12(본문 삭제) · 부분 5(T-163~T-167, 보충 판정) · 판정 없음 4(T-159~T-162 — 시험 T-ID 제거, 미구현). 보탠 판정 없음 → `DEVICE` 불필요 |
| P4 | 카탈로그 | ✅ 162행 | 자동 17 · 수동 4 · 미구현 141. 표 행 23·목록 21개를 제목 절로(T-ID 정의 = 제목 또는 카탈로그 행). `test_catalog.py`: docstring 제목·`C02` 조건·`[보충]`·대상 코드 표기 |
| P4 | `DOCFMT` | ✅ 오류 0 · 경고 15 | 완성 목록 13종(L3 4종 추가). L3 경고: TEST_PLAN 58KB(카탈로그 생성분 — §5)·L6_L8 50KB·L9_L11 41KB·`##` 12KB 초과 4 |
| P4 | `**대상 코드**:` | ✅ 239절 · defines 100% | TEST_MANUAL 145항목 전부(에이전트 3 병렬 추출 + grep 실존 확인). CSS 전용 4항목에 JS·도구 참조 병기(`7563733`) |
| P4 | `GRAPH_CHK --stage P4`·`GRAPH_Q`(사본 `g_p4.json`) | ✅ / ✅ | 판정 통과, 시작 노드 유지 |
| P4 | `GRAPH_REPORT`(중간) | ✅ 코드 참조 0개 21.9% · 모호 28 | L0~L3 13종: 섹션 462 · 코드 참조 0개 101(**21.9%**, P3 32.1% — 목표 ≤25% 달성) · 모호 28(≤30). TEST_MANUAL 0개 절 62 → 23 |
| P4 | `LINKS`·`CONTRACTS`·`UNIT` | ✅ / ✅ / ✅ 10/10 | 깨진 링크 153(P3 수준, MOVE_MAP 재배선 3). `validate_contracts --strict` 0 |
| P4 | 현행 차이 | 📝 `BL-045` | 절차가 코드와 어긋난 34항목 `> **현행 차이**` 표시(로그 문구·grep 경로·라우트·i18n 키·UI 재편·제거 심볼) — 절차 갱신은 백로그 |
| P5 | 진행 방식 | ✅ | 공통 지침서(`.tmp/docs_restructure/p5/BRIEF.md`) + 하위 에이전트 8개 병렬(BE 4 · FE JS 2 · CSS·HTML 1 · 도구 1)이 파일별로 현행 코드를 읽고 작성, 주 에이전트가 폴더마다 `HDRCHK --diff-base HEAD` 재검증 후 커밋 |
| P5 | 커밋 구성 | ✅ 13커밋 | BE 8(config 19·control 13·simul 8·web 18·core 15·storage 2·time 2·wifi 2) · 도구 1(30) · FE 2(JS 56 / CSS 20 + `index.html`) · 도구 수정 2 |
| P5 | `HDRCHK` | ✅ 190 · 오류 0 | 커밋마다 `--diff-base HEAD` 주석 외 변경 0. 완성 목록 `["*"]`(186 + P1 신규 4). 이력 줄·`[코드 네이밍 규칙]`·`[구현 규칙]` 블록 삭제, `.h` `#pragma once`는 블록 뒤로 |
| P5 | 현행화(머리 주석) | ✅ | 코드와 다른 서술 정정: AI 도구 12 → 14종, WS 채널 실제 경로, `/api/v1/menu` → `/api/v001/menu`, 옛 번들명 `P000_common_0200.css`(CSS 8), A22·A23 모듈 약어, WF10 "NTP Sync" 삭제, `cfg_nvsSpec_0200` → `_0204`, `pio_gzip` "54 JS + 20 CSS" 등. 머리 없던 파일 신설(CT10_Monitor·Routes_Monitor·N10.h·CSS 7·`index.html` 등). 본문 문서 절 참조(H06) FE·도구 6건 현행화, BE 본문 주석 변경 0 |
| P5 | `BUILD_S3` | ✅ 크기 = P0 | RAM 104,380 B · Flash 1,544,464 B(P0와 바이트 동일, `build_s3_p5.log`, 전체 재컴파일 9분 53초) |
| P5 | `STAGING`·`E2E_SRC`·`E2E_DIST` | ✅ / ✅ 24/24 / ✅ 28/28 | `fe/dist` JS·CSS `.gz` 바이트 동일, `index.html.gz`만 변경. `index.html` 머리 블록이 예산(2,731 B) 초과 → 최소 항목으로 줄여 2,677 B(98.0%). `validate_contracts` FSM 명칭 추출이 머리 주석의 함수명에 걸려 오탐 → 정의부 고정(`2301eeb`) |
| P5 | `UNIT` | ✅ 10/10 | `hdrchk` 전체 대상 |
| P5 | `GRAPH_CHK --stage P5`(사본 `g_p5.json`, 재생성 그래프) | ✅ | 머리 주석 관련 문서 해석 440/440(파일 188) · defines 239/239. 커밋본 그래프에 현행 소스를 동기화하면 줄 이동으로 `[def]` 중복 → 모호 참조 급증하므로 재생성 사본으로 측정(`graphify-out`은 P7에 1회 커밋) |
| P5 | SPEC 모듈 표 "역할" 열 | ✅ | P3에서 현행 코드 기준으로 작성 — 머리 주석 정정 항목(A20·A22·A23·WF10·AIAction·Monitor 등) 행 대조 불일치 0 |
| P5 | 백로그 | ✅ `BL-046`~`BL-048` | 코드·본문 주석 의심(C++, 승인 필요) · FE·도구 정리 · SPEC §5.3 번호표 불일치. 에이전트 보고 중 D10 로그 버퍼·AI 프롬프트 캐시 무잠금은 기존 `BL-040` |
| P6 | 커밋 구성 | ✅ 5커밋 | AGENTS.md(§2 라우팅 표·§3 원칙 4·§4·§5 세션 운영·§6) + `AGENT_OPERATIONS_0204.md` 흡수·삭제 · 경로 규칙 5종 + 링크 기준선 · SOP 적용본 r09 + `impl_method.md`·AGENTS §7 · 스킬 2종 · 도구 README |
| P6 | `DOCFMT` `D02` | ✅ | README 문서 목록 ↔ AGENTS.md §2.2 일치(`AGENT_OPERATIONS` 삭제·`MOVE_MAP` 추가) |
| P6 | `LINKS` | ✅ 기준선 밖 0 | `tools/md_links_baseline.json` 신설(재편 전부터 끊긴 링크 135건, 대부분 레거시 그룹 문서의 루트 상대 경로). 현재 끊긴 링크 153(기준선 파일 내) · 기준선 밖 0. SOP §5.2 `LINKS`에 `--baseline` 검사 추가 |
| P6 | `SYNC`·`UNIT` | ✅ drift 0 / ✅ 10/10 | `.claude/` 미러 재생성 |
| P6 | 스킬 점검 | ✅ | `contract-update` 전면 재작성(기여자 순서, 옛 README §4·§5 흡수), `regression-run` 카탈로그·TEST_MANUAL·§3 게이트로. `build-and-flash`·`bundle-frontend`는 참조 절(BUDGET §8.5.1)이 현행이라 변경 없음. docstring T-ID 규약을 P4 결정(부분 판정 = T-ID + `**보충 판정**`, 판정 없음 = T-ID 없음)으로 정정 |
| P6 | 남은 표기 | 📝 | `commit_contracts_0204.py --help`의 `--add-revision`·`--rev-ver` 설명이 옛 "CBD 6문서 개정 이력" 문구 — 동작은 CHANGELOG 모드, 도움말만 낡음 → `BL-047` ⑦ |
| P7 | 정적 게이트 | ✅ | `DOCFMT` 13종 오류 0·경고 15(자기 시험 통과) · `HDRCHK` 190·오류 0 · `CATALOG` 162(자동 17·수동 4·미구현 141) · `CONTRACTS` · `LINKS` enhance exit 0 + 기준선 밖 0 · `SYNC` drift 0 · `AUDIT` 경고 0(대시보드 재집계 후) |
| P7 | `UNIT`·`DIST_FRESH`·`E2E_SRC`·`E2E_DIST` | ✅ 10/10 / ✅ / ✅ 24/24 / ✅ 28/28 | 스테이징 후 `git diff -- src/v0204/fe` 변화 없음, 콘솔 에러 0 |
| P7 | `BUILD_C3` | ⏭ 생략 | 사용자 지시("ESP32-C3 빌드 제외"). 주석만 바뀐 근거: `BUILD_S3` 크기 P0와 동일(P5)·`HDRCHK --diff-base` 주석 외 변경 0 |
| P7 | `GRAPH_CHK --stage P7`·`GRAPH_DET`·`GRAPH_Q` | ✅ / ✅ 동일 / ✅ 시작 노드 5종 유지 | `graphify_hook.py run` 재생성(docs 17 · sections 563 · links 3,356 · documented_in 398 · cppdef 185). 기준 질의 발견 노드 증가(예: `W10_exactUri` 280 → 609) |
| P7 | `GRAPH_REPORT` 최종 | ✅ 모호 27 · ✅ 코드 참조 0개 19.4% | L1~L3: 모호 참조 91(P0) → **27**(목표 ≤ 30), 코드 참조 0개 절 37% → **84/433 = 19.4%**(목표 ≤ 25%). 전체: refs_linked 1,445 → 2,153, 모호 94 → 32(`report_p7.json`) |
| P7 | 추적 질의 2종·`where` 표본 | ✅ | 파일 → 절·시험: `explain W10_Web_Routes_System_0204.cpp` → BUDGET §3·SPEC §4.11·FLOW §9 `documented_in`, `path T-178 → routeDiag` 3단계(시험 경유). 절 → 코드: `explain "2.1 상태 정의"` → `EN_CT10_STATE_*` 7개. `md_links where` 10/10 해석 |
| P7 | 분량(NFR-04) | ❌ 미달 | P0와 같은 범위(README·CHANGELOG·SPEC·FLOW·CONTRACT·STATE·BUDGET·TEST_PLAN·TEST_MANUAL 3종) **447.9KB → 396.4KB(−11.5%)**·7,525 → 7,094줄, 목표 ≤ 336KB. API·ADR 분리분 60.4KB 포함 시 456.8KB. 카탈로그(생성) 35.9KB 포함 → `BL-049` |
| P7 | 크기 경고 | 📝 15건 | 40KB 초과: SPEC 46.8 · API 53.3 · FLOW 45.2 · TEST_PLAN 56.9 · TEST_MANUAL_L6_L8 49.1KB. `##` 12KB 초과 10절(SPEC §4·§5, API §4, CONTRACT §7, TEST_PLAN §5, L1_L5 §1, L6_L8 §2·§4, L9_L11 §6). P0 대비 40KB 초과 5종 유지, SPEC 77.0 → 46.8KB |
| P7 | 백로그·진행 현황 | ✅ | `BL-039` 해소 이동, `BL-038` 대상 141행·착수 가능, `BL-049` 등록, `BL-020` 승인 문구 정정. 대시보드 P1 0 · P2 3 · P3 11 · DEC 3, 동결 해제 |

---

## §4. 인계 — `0204_019_40` 입력 메모

> `0204_019_40` 착수 시 PRD §1.3 D·T·P·E 항목의 실증 표시(📐 → ✅)와 출처를 이 절로 갱신한다. 근거 수치는 §3.

### 4.1 문서 체계(D)·추적성(T) 실증 결과

| 019_40 ID | 결과 | 0204 실증 근거 | 일반화 시 주의 |
|---|:-:|---|---|
| D-01 계층 모델 | ✅ | `docs/` 아래 L0(README·CHANGELOG) · `specification/` · `contracts/` · `verification/` · `history/`, L4 = 소스 머리 주석 | 보관 폴더는 그래프·형식 검사에서 제외해야 지표가 흔들리지 않음 |
| D-02 관심사 기준 분할 | ✅ | SPEC §5(시점 누적 39KB) → SPEC·API·ADR 분리, 이력성 절 → `history/` | — |
| D-03 단일 정의 + 소유 표 | ✅ | README §2 정의 소유 표, BUDGET ↔ CONTRACT 태스크 표 중복 해소(`BL-044`) | 중복 발견 시 소유 문서 값을 남기고 코드와 대조 |
| D-04 표준 양식 | ✅ | 13종 `DOCFMT` 오류 0(`F01`~`F11`) | 메타 표 4항목(계층·목적·소유 대상·세트 버전) |
| D-05 통합 변경 이력 | ✅ | `CHANGELOG` 세트 버전 `CBD v5.8`, 문서별 이력 12종 → `history/REVISIONS_*`, pre-commit exit 3 | 행 본문에도 시점 태그 금지(`F09`) — 작업 ID는 근거 열로 |
| D-06 시점 태그 정리 | ✅ | 제목 시점 태그 54 → 0 | — |
| D-07 크기 상한 | ⚠ | 경고 15건 관리(`S01`·`S02`), 분량 447.9KB → 396.4KB로 **목표(−25%) 미달**(`BL-049`) | 자동 생성 카탈로그·항목별 메타 줄이 분량을 늘림 — 목표치 산정 시 생성분을 분리해 셀 것 |
| D-08 코드 참조 표기 | ✅ | L1~L3 모호 참조 91 → 27, `대상 코드` 줄 절 defines 239/239 | 그래프 노드가 없는 파일 유형(CSS)은 JS·도구 참조를 함께 적어야 연결됨 |
| D-09 변경 영향 매트릭스 | ✅ | README §3, AGENTS 원칙 4·스킬 `contract-update`·SOP P-04가 이 표를 가리킴 | — |
| D-10 형식 검사 강제 | ✅ | `check_doc_format`·`check_src_header`·`test_catalog`가 `run_unit` → CI | 완성 문서 목록(`DOCFMT_TARGETS`·`HDRCHK_DONE`)으로 점진 적용하면 재편 중에도 게이트 유지 |
| D-11 이전 사본 통폐합 | ✅ | 이전 스펙 97개 → 0, `SPEC_MERGE_MAP` 대응표 | — |
| D-12 이동 커밋 분리 | ✅ | P2·P3 이동 커밋과 내용 커밋 분리, `MOVE_MAP` + `md_links where` 표본 10/10 | 옛 위치 조회 도구가 있어야 규칙·스킬의 옛 절 참조를 한 번에 정정 가능 |
| D-13 머리 주석 템플릿 | ✅ | 190개 `HDRCHK` 오류 0, `--diff-base`로 주석 외 변경 0, BE 빌드 크기 P0와 동일 | 주석 안 함수명이 정규식 기반 검사 도구에 걸릴 수 있음(`validate_contracts` 오탐 사례), FE는 번들 예산 영향(`index.html` 최소 머리) |
| T-01 시험 docstring 규약 | ✅(수정) | **"판정이 같은 시험에만" → "판정하는 시험에 붙이고, 일부 판정이면 문서에 `자동 판정`·`보충 판정`"**으로 바꿈. 판정 없는 시험은 T-ID 없음 | 대조 결과: 일치 12 · 부분 5 · 판정 없음 4(`0204_019_33`) |
| T-04 카탈로그 | ✅ | 162행(자동 17 · 수동 4 · 미구현 141), 제목 = 시험 docstring | 자동 항목 정의 = 카탈로그 행. 미구현 전환은 별도 작업(`BL-038`) |
| T-05 3방향 추적 | ✅ | `explain <파일>` → `documented_in` 절, `path T-178 → routeDiag` 3단계, 절 `explain` → 상수·심볼 | — |

### 4.2 사용한 도구·검사 규칙

| 도구 | 역할 | 규칙 코드 |
|---|---|---|
| `check_doc_format_0204.py` | 문서 형식 | `F01`~`F11` · `S01`·`S02` · `D01`·`D02` |
| `check_src_header_0204.py` | 머리 주석·주석 외 변경 0 | `H01`~`H06`·`H09` |
| `tools/test_catalog.py` | 카탈로그 생성·검사 | `C01`~`C03` |
| `tools/md_links.py` | 링크 검사·재작성·옛 위치 조회·기준선 | `L01`·`L02` |
| `tools/graph_check.py` | 그래프 지표 `--stage Pn`·결정성·기준 질의 | 단계별 판정표 |
| `commit_contracts_0204.py` | CHANGELOG 행·동반 검사 | exit 3 |

- 출력 형식 통일: `[도구] <등급> <코드> <파일>:<줄> — <문제> — <고치는 법>`, 오류 시에만 exit 1.

### 4.3 효율화 방식(P 후보)

| 방식 | 효과 | 019_40 반영 후보 |
|---|---|---|
| 도구를 P1에 모아 현행 문서로 먼저 시험 | 이후 단계는 도구를 쓰기만 함 | P-01 보강 |
| 문서별 완성(이동·흡수·정리를 문서 하나씩 끝까지) | 문서 읽기·검증 3회 → 1회 | 신규 P 항목 |
| 완성 목록 방식 점진 게이트 | 재편 중에도 `DOCFMT`·`HDRCHK`를 CI 게이트로 유지 | D-10 보강 |
| 일회용 스크립트는 사용 단계 착수 시 작성 | 대상 구조가 바뀐 뒤 한 번에 맞음 | 신규 P 항목 |
| 공통 지침서 + 하위 에이전트 병렬(머리 주석 190개, 8개) + 주 에이전트 재검증 | 파일별 현행 코드 확인을 병렬화 | 신규 P 항목(지침서 템플릿) |
| 그래프 지표는 재생성 사본으로 측정, 커밋은 마감 1회 | 줄 이동으로 인한 `[def]` 중복·모호 급증 회피 | P-08 보강 |
| 끊긴 링크 기준선 파일 | 레거시 문서를 고치지 않고 새 끊김만 차단 | D-10 보강 |
| 느린 보조 대상 빌드(C3)는 마감 1회 — 이번에는 사용자 지시로 생략 | 단계 시간 단축 | SOP 게이트 적용 시점 |

### 4.4 실행 환경 함정(E 후보)
- 주석만 바꿔도 C++ 79개 전체 재컴파일(약 10분) — 계획 시간에 반영.
- cp949 콘솔에서 이모지 출력으로 스크립트가 파일 쓰기 전에 중단 → `PYTHONIOENCODING=utf-8`(E-01 재확인).
- 대화 압축 뒤 응답 언어가 바뀌는 사례 — 사용자 언어 규칙은 메모리·규칙에 둘 것.

---

## 개정 이력

| 리비전 | 날짜 | 구분 | 내용 |
|---|---|---|---|
| R01 | 2026-12-23 | 최초 작성 | P0~P9 단계·게이트(`DOCFMT`·`HDRCHK`·`CATALOG` 신설)·목표 지표·체크리스트 |
| R02 | 2026-12-23 | 영향도 재검토 반영 | 설계 R02(F-16~F-23, D-7~D-9): P0 주석 참조·L2 절 번호 목록, P2 T-36~T-40·커밋 훅, P3 폴더 이름(`D-8`), P4 절 번호 대조, P7 본문 주석 현행화, P8 SOP 적용본 `r09`·스킬 |
| R03 | 2026-12-23 | STOP-2 승인 | 설계 R03(`D-8` ②) 반영, 상태 🔄 P0 |
| R04 | 2026-12-23 | 목적 정합 재검토 | 설계 R04 반영: 목표 지표를 P0 실측 기준으로(모호 91 → ≤30, 코드 참조 0개 37% → ≤25%, 카탈로그 143, 분량 ≤336KB, 크기 경고 관리), `DOCFMT` 판정 시점(P4부터 오류 0), P3 커밋 ①에 TEST_MANUAL 3종 이름 변경(D-11)·UI 규격 SPEC(D-12), P3 링크 재배선 범위, P5 수동 판정·143행, P6 흡수분 P4 규칙 적용. P0 실측 §3 기록 |
| R05 | 2026-12-23 | 관점별 재점검 반영 | 설계 R05(D-13~D-16, DS-02 §2.a~c, DS-10 §10.a~c, DS-17): 게이트 `GRAPH_CHK`·`GRAPH_Q` 추가, P1 표준 목차·템플릿·표기 표준·`F10`·`F11`·`D02`·`where`, P3 표준 목차·ADR 형식·`GRAPH_Q`, P4 README 색인·항목 템플릿, P6 그래프 스키마 기준, P7 `documented_in`, P8 라우팅 표·기여자 순서, P9 추적 질의 확인 |
| R06 | 2026-12-23 | 진행 방식 효율화 | 사용자 요청 "진행 계획 효율적인 방법 검토 및 보완": §0.1 신설. 단계 P0~P9(10) → P0~P7(8) — 도구 일괄 개발(P1, 현행 문서로 먼저 검증·`commit_contracts` 이중 모드), 기계적 재배치(P2, 일회용 스크립트), **문서별 완성**(P3 — 이동·정리·이전 스펙 흡수를 문서 하나씩 끝까지), 카탈로그(P4), 머리 주석(P5 — 초안 생성 스크립트, `BUILD_S3` 8회 → 1회, FE 커밋 4 → 2), 규칙(P6), 마감(P7). 완성 문서 목록 방식의 점진 게이트, 그래프 훅 생략·사본 검사, 머리 주석 병렬 선택지 |
| R07 | 2026-12-23 | P1 기록 | P1 도구 구현·게이트 결과 §3 기록, 카탈로그 목표 143 → 162(실측 보정), 일회용 스크립트는 사용 단계 착수 시 작성으로 변경 |
| R08 | 2026-12-23 | P2 기록 | P2 커밋 ①②③ 결과·재배선 도구 결함 정정 경위 §3 기록, 세트 버전 시작값 CBD v5.0(설계 D-6 정정) |
