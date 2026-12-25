# 0204_010~0204_017 잔여 백로그 정리 — 진행 계획 및 체크리스트

| 항목 | 값 |
|---|---|
| 문서 ID / 파일 리비전 / 리비전 ID | `0204_018_plan_checklist` / `_01` / R04 |
| 최초 작성일 / 최종 수정일 | 2026-12-22 / 2026-12-22 |
| 상태 | ✅ 구현 완료 |
| 근거 | [0204_018_prd_01.md](0204_018_prd_01.md) R03 · [0204_018_design_01.md](0204_018_design_01.md) R03 |
| 방법론 | [Agent SOP 적용본 `0204-R007-r04`](../Impl_method/0204_Impl_method_R007.md) |

범례: 📝 작성 중 · 📌 확정 · ⏳ 착수 대기 · 🔄 진행 · ✅ 구현 완료 · ⏸ 이연

---

## §0. 진행 현황

> **재개 정보** — 종료(2026-12-22). 남은 작업: `done/0204_018` 태그, `feat/0203_014` 병합

| 단계 | 내용 | 설계(DS) | 요구사항 | 상태 | 커밋 |
|---|---|---|---|:-:|---|
| P0 | 브랜치·롤백 태그, 기준선 게이트 | — | — | ✅ | `10c9527` |
| P1 | 레거시 문서 정리(스니펫·루틴·로드맵), `AGENTS.md` 앵커 정정 | DS-06·08 | REQ-06·07·08·11 | ✅ | `293187a` |
| P2 | `STATE` 보완, `0204_015` 현행화, 실기 스크립트 확장 | DS-01·02·03·04 | REQ-01·02·03·10 | ✅ | `6eaa9fc` |
| P3 | 실기 검증 (기기 미확보 시 `⏸`) | DS-05 | REQ-04·05 | ✅ (2026-12-22 실기 수행) | (P3 결과 커밋) |
| P4 (Pn) | 최종 게이트, 진행 현황·백로그 마감, `feat/0203_014` 병합 | DS-07 | REQ-09 | ✅ | (자동) |

> 커밋 열: `plan_sync` 미구현(`BL-022`)으로 마감 시 조회 결과를 1회 수동 반영. P4 커밋은 마감 커밋 자신이므로 조회로 확인. 조회: `git log --reverse --format='%h %s' --grep='^Refs: 0204_018$'`
> 커밋 trailer: `Refs: 0204_018`, `Phase: P0`~`P4`, 해당 시 `Design: DS-xx`, `Req: REQ-xx`. 커밋은 사용자 요청 시에만(`commit_policy: on-request`).

---

## §1. 게이트

| 게이트 ID | 명령 | 통과 기준 | 등급 | 적용 시점 | 예상 소요 |
|---|---|---|:-:|---|---|
| `CONTRACTS` | `python src/v0204/tools/commit_contracts_0204.py --dry-run --strict` | exit 0 | quick | P0, P2, P4 | < 10초 |
| `LINKS` | `python src/v0204/tools/enhance_index_links_0204.py --verify` | exit 0 | full | P0, P4 | < 10초 |
| `UNIT` | `python src/v0204/tools/test_unit/run_unit_0204.py` | exit 0 | quick | P0, P2, P4 | 1분 내외 |
| `SYNC` | `python tools/sync-agent-configs.py --check` | exit 0 | full | P0, P4 | < 5초 |
| `PYCOMPILE` | `python -m py_compile src/v0204/tools/test_device/e2e_stage8_4.py` | exit 0 | quick | P2, P4 | < 5초 |
| `NOFW` | `git diff --stat rollback/0204_018_p0_baseline -- src/v0204/fw` | 출력 없음 | quick | P1~P4 | < 5초 |
| `NOFE` | `git diff --stat rollback/0204_018_p0_baseline -- src/v0204/fe` | 출력 없음 (FE 무변경 → `STAGING`·`E2E_*`·`DIST_FRESH` 미실행 근거) | quick | P1~P4 | < 5초 |
| `ANCHORS` | `python <scratchpad>/anchor_check.py AGENTS.md` (설계 DS-08 대조 방법: 제목 → GitHub 앵커) | `BROKEN` 0건 | quick | P0, P1, P4 | < 5초 |
| `SECRETS` | `python src/v0204/tools/test_unit/check_offline_secrets_0204.py --staged` | 위반 0건 | quick | 커밋 전 | < 5초 |
| `DOCCHK-P1` | `grep -c -- '- \[ \]'` on `0204_012/0204_012_11구현.md`, `0204_012/0204_012_40_agent_02.md`, `0204_013/0204_013_20_01.md`, `0204_014/0204_014_10_02.md` | 각 0 (BL-013 미반영 항목은 신규 `BL` 수만큼 허용) | quick | P1 | < 5초 |
| `DOCCHK-P2` | `grep -c "s_aiJob" src/v0204/docs/contracts/STATE_0204.md` / `grep -c "## 5.1 W10 AI 프록시 Job 슬롯"` / `grep -c "구현 완료" 0204_015/0204_015_10_0{1,2}.md` | ≥ 2 / = 1 / 각 ≥ 1 | quick | P2 | < 5초 |
| `BUILD_S3` | `pio run -e esp32-s3-zero -j 12` | exit 0 | full | P3 (기기 펌웨어 갱신이 필요할 때만) | 수 분 |
| `DEVICE` | DS-05 절차 (`curl` 3경로 + `e2e_stage8_4.py <IP> --suite all` + 시리얼 `stackHwm`) | 헤더 4종 확인, TC-05·06·07 PASS, `stackHwm` ≥ 2,048 B | full | P3 | 10~15분 |

> **미실행 게이트(근거)**: `STAGING`·`E2E_SRC`·`E2E_DIST`·`E2E_ONLINE`·`DIST_FRESH` — FE 무변경(`NOFE`로 입증). `BUILD_C3` — 펌웨어 무변경(`NOFW`로 입증).

---

## §2. 단계별 체크리스트

### P0 — 기준선
- [x] 작업 브랜치 생성(`DEC-018-06` ①): `git switch -c docs/0204_018-backlog-cleanup`
- [x] 롤백 기준점 태그 `rollback/0204_018_p0_baseline` 생성
- [x] 기준선 게이트: `CONTRACTS`, `LINKS`, `UNIT`, `SYNC`, `ANCHORS`(기준선 깨짐 9건) → §3 기록
- [x] 대상 문서 미체크 수 기준선 기록(15 / 8 / 7 / 10, `0204_014_18_02` 1)

### P1 — 레거시 문서 정리 (DS-06)
- [x] `BL-010`: `0204_012_11구현.md` 스니펫 블록 위 "TEST_PLAN 반영 완료" 주석 + T-121~T-125 링크, `- [ ]` 15개 → `- `
- [x] `BL-012`: `0204_013_20_01.md` 스니펫 블록 위 주석 + T-154-FE 링크, `- [ ]` 7개 → `- `
- [x] `BL-011`: `0204_012_40_agent_02.md` 운영 루틴 주석, `- [ ]` 8개 → `- `
- [x] `BL-013`: `0204_014_10_02.md` 로드맵 10건 대조(설계 DS-06 표) → `[x]`+반영 위치 / 설계 변경 표기 / 미반영 시 신규 `BL` — 반영 9(설계 변경 4: #2·#3·#4·#6), **미구현 1(#7 → `BL-023`)**
- [x] DS-08: `AGENTS.md` L29~31 앵커 9개 정정
- [x] 문서별 diff가 대상 범위로 한정되는지 확인(NFR-02)
- [x] 게이트: `DOCCHK-P1`, `ANCHORS`, `NOFW`, `NOFE` → §3 기록

### P2 — 계약 보완 · 0204_015 현행화 · 실기 스크립트 (DS-01~04)
- [x] DS-01: `STATE_0204.md` §1 `s_aiJob` 행 추가
- [x] DS-02: §5.1 상태 전이표·조회 응답·불변식 신설, 빠른 참조·목차·§8 링크, §9 v3.18 이력("동작 변경 없음")
- [x] DS-03: `0204_015_10_01/02` 상단 상태, §2.2 `ai_busy` 정정, §9 구현 결과 표(TC-01은 이 단계 게이트 결과로 기재)
- [x] DS-04: `e2e_stage8_4.py` `--suite`/`--soak`/`--state-max-ms`, `SNW_API_KEY` 헤더, TC-05·06·07 시험, 출력 마스킹, `tools/README.md` 사용법 추가
- [x] 인자 없이 실행 시 기존 7개 시험만 실행되는지 코드 확인
- [x] `LINKS` 확인(STATE 목차·빠른 참조 §5.1 앵커 일치)
- [x] 게이트: `CONTRACTS`, `UNIT`, `PYCOMPILE`, `DOCCHK-P2`, `NOFW`, `NOFE` → §3 기록

### P3 — 실기 검증 (DS-05, 기기 미확보 시 `⏸`)
- [x] 기기 펌웨어 확인(필요 시 `BUILD_S3` + `upload`), `uploadfs` 후 `fe/dist/json/` 복원 확인
- [x] BL-004: 헤더 3경로 측정, `0204_014_18_02.md` L353 `[x]` + 실측 URL·결과·명령 정정
- [x] BL-005: `e2e_stage8_4.py <IP> --suite all`, 시리얼 `[AI_PROF] stackHwm` 최솟값 기록
- [x] 결과를 `0204_015_10_02.md` §9와 §3에 기록, `onNotFound` 경로 결함 시 신규 `BL` 등록
- [x] 게이트: `DEVICE` → §3 기록

### P4 (Pn) — 마감 (DS-07)
- [x] 최종 게이트: `CONTRACTS`, `LINKS`, `UNIT`, `SYNC`, `PYCOMPILE`, `ANCHORS`, `NOFW`, `NOFE` (클린 워킹 트리, `+dirty` 금지)
- [x] 추적 커버리지: REQ-01~11·NFR-01~04 → DS → 게이트 충족 확인
- [x] 백로그: 해소 `BL` 해소 이력 이동, 신규 `BL`(BL-013 미반영·onNotFound·후속 과제 2건) 등록, P3 이연 시 `BL-004`·`BL-005` 비고 갱신
- [x] 진행 현황: `012`·`013`·`014`·`015` 정합성, `0204_018` `✅`, 대시보드 재집계, 점검 이력
- [x] §0 커밋 열 생성(`plan_sync` 미구현 → §0 조회 명령 결과 수동 반영, `BL-022`)
- [x] 3종 문서 `✅` 동기화, 문서 리비전 1회 상승, 지식 그래프 갱신
- [x] 마감 커밋 후 `done/0204_018` 태그 — 존재 확인(2026-12-22 백로그 점검)
- [x] `feat/0203_014`로 전환 후 `git merge --no-ff docs/0204_018-backlog-cleanup` (`DEC-018-06`), 병합 후 `git status` 확인 — 병합 `dea093c` 확인(2026-12-22 백로그 점검)

---

## §3. 게이트 기록표

| 시점 | 게이트 ID | 실측 결과 | 실행 일시 | 커밋 | 비고 |
|---|---|---|---|---|---|
| P0 기준선 | `CONTRACTS` | exit 0 (DRY-RUN 검증 완료) | 2026-12-22 13:55 | `6fcd0ad` | |
| P0 기준선 | `LINKS` | exit 0 (6문서 NO-CHANGE) | 2026-12-22 13:55 | `6fcd0ad` | |
| P0 기준선 | `UNIT` | 7/7 PASS (i18n·contracts·js-src·js-dist·secrets·budget·mock-reset) | 2026-12-22 13:56 | `6fcd0ad` | |
| P0 기준선 | `SYNC` | exit 0 (drift 0) | 2026-12-22 13:55 | `6fcd0ad` | |
| P0 기준선 | `ANCHORS` | BROKEN 9 / OK 10 | 2026-12-22 13:55 | `6fcd0ad` | 정정 대상(DS-08) |
| P0 기준선 | 미체크 수 | 15 / 8 / 7 / 10 / `0204_014_18_02` 1 | 2026-12-22 13:55 | `6fcd0ad` | |
| P1 | `DOCCHK-P1` | 0 / 0 / 0 / 1 | 2026-12-22 | `6fcd0ad+dirty` | 잔여 1 = BL-013 #7 미구현 → `BL-023` 등록(허용) |
| P1 | `ANCHORS` | OK 19 / BROKEN 0 (+ 신규 TEST_PLAN 링크 3 OK) | 2026-12-22 | `6fcd0ad+dirty` | |
| P1 | `NOFW`·`NOFE` | 변경 0건 | 2026-12-22 | `6fcd0ad+dirty` | |
| P2 | `CONTRACTS` | exit 0 | 2026-12-22 | `293187a+dirty` | STATE v3.18 |
| P2 | `LINKS` | exit 0 (STATE 28 anchors OK, §5.1 포함) | 2026-12-22 | `293187a+dirty` | |
| P2 | `UNIT` | 7/7 PASS | 2026-12-22 | `293187a+dirty` | 도구 변경 → 전체 실행 |
| P2 | `PYCOMPILE` | exit 0 | 2026-12-22 | `293187a+dirty` | 인자·마스킹 스모크 확인(`requests` 대체 모듈). 로컬 Python에 `requests` 미설치 — 실기 실행 전 `pip install requests` 필요 |
| P2 | `DOCCHK-P2` | `s_aiJob` 5 / §5.1 1 / `0204_015` 상태 각 1 | 2026-12-22 | `293187a+dirty` | |
| P2 | `NOFW`·`NOFE` | 변경 0건 | 2026-12-22 | `293187a+dirty` | |
| P3 | `DEVICE` 사전 | 1차 시도 미실행 | 2026-12-22 14:06 | `6eaa9fc` | `192.168.4.1` 접속 불가 → 기기 STA IP `192.168.123.110` 확인. 기기는 `FW_Ver_2.0.3`(v0203 빌드)·0204 번들 없음(404) |
| P3 | `BUILD_S3`+`upload` | SUCCESS (Flash 48.9%, 1,539,292 B), 해시 검증 | 2026-12-22 14:08 | `fd71120` | 사용자 승인(방안 ①). 이후 `/version` = `FW_Ver_2.0.4` |
| P3 | `uploadfs` | SUCCESS, 번들 예산 strict OK(134,567 B), `fe/dist/json` 복원 확인(변경 0) | 2026-12-22 14:09 | `fd71120` | 기기 설정 기본값으로 초기화됨 |
| P3 | `DEVICE` BL-004 | ①② `200`·`Content-Encoding: gzip`·JS MIME·`nosniff`·`Vary` / ③ `onNotFound` `.gz` 경로 `Content-Encoding` 누락·`application/octet-stream` / HEAD(`curl -I`) `404` | 2026-12-22 14:09 | `fd71120` | ③ → `BL-026` |
| P3 | `DEVICE` `--suite all` | 8/10: S5 실패(시험 구조 결함 → `BL-027`, 수동 확인 `429 rate limited` PASS), TC-05 실패(최대 52.8 ms ≥ 50, 평균 35.5 ms) | 2026-12-22 14:10–14:14 | `fd71120` | 기준 조정 후 재측정 |
| P3 | `DEVICE` `--suite 015 --state-max-ms 86` | 3/3 PASS: TC-05 평균 38.6 ms(유휴 40.7)·최대 67.1 ms / TC-06 ①②④ PASS·③ 해당 없음 / TC-07 heap 편차 0 B | 2026-12-22 14:15–14:17 | `fd71120` | 기준 = 유휴 최대 + 50 ms (설계 §5 리스크 대응) |
| P3 | 시리얼 `stackHwm` | `[AI_PROF]` 20회, 최솟값 4,636 B (≥ 2,048) | 2026-12-22 14:17 | `fd71120` | DTR/RTS 비활성 로깅(재부팅 없음) |
| P4 최종 | `CONTRACTS`·`LINKS`·`SYNC`·`PYCOMPILE` | 모두 exit 0 | 2026-12-22 14:02 | `6eaa9fc`+P4 마감 변경(커밋 직전) | 마감 문서만 변경 상태에서 측정 |
| P4 최종 | `UNIT` | 7/7 PASS | 2026-12-22 14:03 | 〃 | |
| P4 최종 | `ANCHORS` | AGENTS.md BROKEN 0 / 0204_018·진행 현황·백로그 링크 정상 | 2026-12-22 14:03 | 〃 | 백로그 `040.api.js#L89-L90`은 줄 번호 링크(정상) |
| P4 최종 | `NOFW`·`NOFE` | 변경 0건 | 2026-12-22 14:02 | 〃 | 빌드·번들·UI E2E 미실행 근거 |
| P4 최종 | `DOCCHK-P1` | 0 / 0 / 0 / 1 | 2026-12-22 14:03 | 〃 | 1 = `BL-023` |
| P4 최종 | 추적 커버리지 | REQ-01~03·06~11, NFR-01~04 충족 / REQ-04·05 이연 | 2026-12-22 | 〃 | |

---

## 부록. 후속 과제

> 상세·상태는 [백로그](../0204_impl_backlog_01.md)가 원천. 마감 시 `BL` ID만 기록한다.

| BL ID | 요약 | 이관 그룹 |
|---|---|---|
| `BL-026` | `onNotFound` 경로 `.gz` 직접 요청 시 `Content-Encoding` 누락 (C++) | — |
| `BL-027` | 실기 시험 S5 레이트 리밋 시험 구조 결함 (도구) | — |
| `BL-023` | `rule.smartComfort` 제어 미반영 (C++) | 신규 그룹 권장 |
| `BL-024` | STATE 제목 버전 표기 불일치 | — |
| `BL-025` | `--suite` 사용법 계약·스킬 안내 | — |

---

## 개정 이력

| 리비전 | 날짜 | 변경 범위 | 내용 |
|---|---|---|---|
| R01 | 2026-12-22 | 최초 작성 | P0~P4 단계, 게이트 12종(본 그룹 추가 `NOFW`·`NOFE`·`PYCOMPILE`·`DOCCHK-P1/P2`·`SECRETS` 포함), 미실행 게이트 근거, 체크리스트 |
| R02 | 2026-12-22 | STOP-2 승인 반영 | `DEC-018-06` ① 확정(완료 후 `feat/0203_014` 병합 단계 추가), `DS-08`(AGENTS.md 앵커 정정) P1 편입, `ANCHORS` 게이트 추가. 상태 `🔄 진행` |
| R03 | 2026-12-22 | 마감 | P3 `⏸`(기기 미연결), P4 마감: 백로그·진행 현황 갱신, §0 커밋 열 반영, 후속 과제 5건 기록. 상태 `✅` |
| R04 | 2026-12-22 | 실기 수행 | 사용자 요청으로 `P3` 실기 수행(펌웨어·웹 파일 업로드 후 측정). BL-004·BL-005 해소, 신규 `BL-026`·`BL-027`. 상태 `✅` |
