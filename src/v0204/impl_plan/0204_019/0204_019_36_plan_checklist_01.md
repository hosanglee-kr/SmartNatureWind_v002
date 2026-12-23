# 0204_019 잔여 백로그 정리 (배치 1 비-C++ · 배치 2 C++ 의심 항목) — 진행 계획 및 체크리스트

| 항목 | 값 |
|---|---|
| 문서 ID / 파일 리비전 / 리비전 ID | `0204_019_36_plan_checklist` / `_01` / R06 |
| 최초 작성일 / 최종 수정일 | 2026-12-23 / 2026-12-23 |
| 상태 | ✅ 완료 — P1~P5 마감 (`BUILD_S3`·`UNIT` 10/10·`E2E_SRC` 24/24·`E2E_DIST` 28/28·`CONTRACTS`·`LINKS`·`CATALOG` 통과) |
| Refs 키 | `0204_019_34` (커밋 trailer `Refs` 값) |
| 근거 | [0204_019_34_prd_01.md](0204_019_34_prd_01.md) R01 · [0204_019_35_design_01.md](0204_019_35_design_01.md) R05 |
| 브랜치 | `fix/0204_019-backlog-cleanup` |
| 방법론 | [Agent SOP 적용본 `0204-R007-r09`](../Impl_method/0204_Impl_method_R007.md) |

범례: 📝 작성 중 · 📌 확정 · ⏳ 착수 대기 · 🔄 진행 · ✅ 구현 완료 · ⏸ 이연

---

## §0. 진행 현황

> **재개 정보** — STOP-1 승인 완료(`DEC-019-34-01`~`04`). **STOP-2 승인 대기 중**([설계서](0204_019_35_design_01.md) 검토 후 구현 재개).  
> 기적용 비-C++ 5건(`SPEC_0204.md` §5.3, `commit_contracts_0204.py`, `capture_manual_screenshots_0204.cjs`, `145.ai.client.js`, `git rm 999a.nowplaying.js.001`)은 작업 트리에 그대로 유지(C++ 수정 0건).

| 단계 | 내용 | 설계(DS) | 상태 | 비고 |
|---|---|---|:-:|---|
| P0 | 브랜치 생성(`fix/0204_019-backlog-cleanup`), `PRD` STOP-1 확정, `design`/`plan_checklist` 작성 | — | ✅ | STOP-2 승인 완료 |
| P1 | **배치 1** 마무리: `BL-047` ①(CSS 중복/청크)·③(`147.ai.live.js` i18n)·④(`999.app.js` 주석) + `STAGING`·`E2E` | §2.2 | ✅ | `UNIT` 10/10 · `E2E_SRC` 24/24 · `E2E_DIST` 28/28 |
| P2 | **배치 2 — P2 항목**: `BL-040`(동시성) · `BL-041`(타이머·TZ·겹침·클램프) | DS-01~DS-04 | ✅ | `BUILD_S3` 통과 |
| P3 | **배치 2 — P3 항목**: `BL-043`(설정) · `BL-042`(웹 API) · `BL-046`(코드·주석·`T-138`) | DS-05~DS-07 | ✅ | `BUILD_S3`·`HDRCHK` 통과 |
| P4 | **계약 문서·CHANGELOG 동시 갱신** + 정적 게이트 전체 | §4 | ✅ | `CATALOG`·`CHANGELOG` `CBD v5.9`·`STAGING`·`CONTRACTS`·`LINKS`·`UNIT` 10/10 통과 |
| P5 | **마감**: 백로그 §4 해소 이동, 진행 현황 갱신, `graphify_hook.py run` | — | ✅ | 커밋·병합 및 `graphify_hook.py run`(일반 터미널)은 사용자 요청 시 |

---

## §1. 게이트

| 게이트 ID | 명령 | 통과 기준 | 적용 시점 |
|---|---|---|---|
| `BUILD_S3` | `pio run -e esp32-s3-zero -j 12` (`BypassSandbox: true`) | exit 0, RAM·Flash 변화 기록 | P2 끝, P3 끝, P4 |
| `STAGING` | `python src/v0204/tools/pio_gzip_0204.py --no-zip` | exit 0, `check_i18n --strict` + 번들 예산 `strict` 통과 | P1, P3(`cfg_nvsSpec_0204.json`) |
| `E2E_SRC`·`E2E_DIST` | `node src/v0204/tools/test_e2e/e2e_ui_browser_check_0204.cjs [--dist]` | exit 0, 콘솔 에러 0 | P1, P4 |
| `UNIT` | `python src/v0204/tools/test_unit/run_unit_0204.py` | 전 항목 통과 | P1, P4 |
| `DOCFMT` | `python src/v0204/tools/test_unit/check_doc_format_0204.py` | 오류 0 | P4 |
| `HDRCHK` | `python src/v0204/tools/test_unit/check_src_header_0204.py` | 오류 0 | P3, P4 |
| `CATALOG` | `python tools/test_catalog.py --check` | exit 0 | P4 |
| `CONTRACTS` | `python src/v0204/tools/commit_contracts_0204.py --dry-run --strict` | exit 0 | P4 |
| `LINKS` | `python tools/md_links.py check --baseline tools/md_links_baseline.json` | 기준선 밖 0 | P4 |
| `DEVICE` | 기기 `GET /state` KST 비교, 타이머 일시정지 시험, `OPTIONS` 204 확인 | 기기 연결 시 수행 | 선택(P5) |

---

## §2. 단계별 체크리스트

### P0 — 문서 기준선 및 STOP-2
- [x] `fix/0204_019-backlog-cleanup` 브랜치 분기
- [x] `0204_019_34_prd_01.md` R01 작성 및 STOP-1(`DEC-019-34-01`~`04`) 확정
- [x] `0204_019_35_design_01.md` R01 작성
- [x] `0204_019_36_plan_checklist_01.md` R01 작성
- [x] **STOP-2 승인** (설계서·계획서 확인 후 P1~P5 진행)

### P1 — 배치 1 (비-C++)
- [x] `BL-048` `SPEC_0204.md` §5.3 JS 파일 번호표 정정 (기적용)
- [x] `BL-047` ② `145.ai.client.js` `CACHE_MAX` 제거 · `CFG.LS_KEY.AI_HISTORY` 참조 (기적용)
- [x] `BL-047` ⑤ `capture_manual_screenshots_0204.cjs` 폴백 경로 환경변수화 (기적용)
- [x] `BL-047` ⑥ `git rm 999a.nowplaying.js.001` (기적용)
- [x] `BL-047` ⑦ `commit_contracts_0204.py` 도움말 정정 (기적용)
- [x] `BL-047` ① CSS `.snw-btn--sm` 중복 제거(`_comp_ui.css` vs `_player.css` diff 대조 선행) 및 `.snw-btn--full` 청크 확인
- [x] `BL-047` ③ `147.ai.live.js` 토스트 2건 i18n 키화
- [x] `BL-047` ④ `999.app.js` `ensureApi()` 주석 정정
- [x] `STAGING` · `UNIT` · `E2E_SRC` · `E2E_DIST`

### P2 — 배치 2 (P2: `BL-040` · `BL-041`)
- [x] `BL-040` ① `CT10_Ctl_AIPrompt_0204.cpp` `s_promptCacheMutex` 보호 (리프 락)
- [x] `BL-040` ② `D10_Logger_0204.h` `s_bufMux` 스핀락 보호 (엔트리 1건 복사)
- [x] `BL-041` ① `CT10_Ctl_Ctl_0204.cpp` AutoOff 일시정지 경과 시간 차감
- [x] `BL-041` ② `TM10_TimeMg_0204.cpp` `_toPosixTz()` 변환 헬퍼 적용
- [x] `BL-041` ③ `C10_Config_Sch_LoadSave_0204.cpp` `p_failOnOverlap=true` 저장 차단 적용 (+ CRUD/AIAction 진입점 선검증, `saveDirtyConfigs` 지연 저장 실패 방지)
- [x] `BL-041` ④ `C10_Config_UzProf_Util_0204.cpp` 로더 클램프 3종 추가
- [x] `BUILD_S3` (P2 후 1회)

### P3 — 배치 2 (P3: `BL-043` · `BL-042` · `BL-046`)
- [x] `BL-043` ② 배포 JSON ↔ `A23_Com_ResetCfg_0204.h` 팬 곡선 기본값 통일
- [x] `BL-043` ③ `C10_Config_Sys_0204.cpp` `wifiMode`·`maxEntries>0` 로드/패치 대칭 검증
- [x] `BL-043` ④ `cfg_nvsSpec_0204.json` `SNW_RUN` 17키 정합 + `998.offline_data_0204.js` 확인 + `STAGING`
- [x] `BL-043` ⑤ 미사용 `freeLazySection()` 선언·구현 제거
- [x] `BL-042` ① `OPTIONS` 프리플라이트 `204` 공통 처리
- [x] `BL-042` ② 모니터 경로 상수 `W10_Web_Const_0204.h` 이관
- [x] `BL-042` ④ `saveAIDailyUsageInternal()` `esp_err_t` 반환값 검사·로그
- [x] `BL-042` ⑤ 미사용 `G_LIVE_TOKEN_TIMEOUT_MS` 제거 (`W10_Web_0204.h:41` + `validate_contracts.py:130` + `API_0204.md:797`)
- [x] `BL-046` ① `C10_reissueSegIdsAndValidateSegNos()` dead code + 호출부 2곳 제거
- [x] `BL-046` ② `C10_fromJson_TriggerRule` 선언을 `C10_Config_0204.h`로 승격
- [x] `BL-046` ③ 미정의 `WF10::syncTimeIfNeeded()` 제거
- [x] `BL-046` ④ `CT10_Ctl_0204.h` `getCurrent*Mock()` 주석 명확화
- [x] `BL-046` ⑤ `W10_Web_WS_0204.cpp` `WS /logs` → `WS /ws/log`
- [x] `BL-046` ⑥ 낡은 본문 주석 정정
- [x] `BUILD_S3` · `HDRCHK`

### P4 — 계약·검증
- [x] `CONTRACT §2`, `STATE §1/§7.4/§8`, `SPEC §3/§4.8/§4.10/§4.11`, `API §1.6/§7`, `TEST_MANUAL_L9_L11` `T-138` 갱신 + `test_catalog.py --write`
- [x] `CHANGELOG_0204.md` 1행 추가 (`commit_contracts_0204.py --add-revision`)
- [x] `DOCFMT` · `HDRCHK` · `CATALOG` · `CONTRACTS` · `LINKS` · `UNIT` · `STAGING` · `E2E_SRC` · `E2E_DIST`

### P5 — 마감
- [x] `0204_impl_backlog_01.md` §4 해소 이동 (`BL-040`~`043`, `BL-046`~`048`)
- [x] `0204_impl_progress_01.md` 대시보드·레지스트리 갱신
- [ ] `python tools/graphify_hook.py run` (샌드박스 `.git/graphify_hook.lock` 제한 → 일반 터미널 실행 안내)
- [ ] 커밋 계획 (사용자 요청 시): `Refs: 0204_019_34`, `Phase: P1`~`P5`

---

## §3. 실행 기록 (게이트·수치)

| 단계 | 게이트 | 결과 | 비고 |
|---|---|---|---|
| P0 | STOP-1 / 문서 작성 | ✅ | `DEC-019-34-01`~`04` 확정, `design`/`plan_checklist` R04, STOP-2 승인 |
| P1 | `STAGING` · `UNIT` · `E2E_SRC` · `E2E_DIST` | ✅ | 번들 135,978 / 147,774 B (92.0%), `UNIT` 10/10, `E2E_SRC` 24/24, `E2E_DIST` 28/28 |
| P2·P3 | `BUILD_S3` | ✅ | RAM 104,508 B (31.9%, P0 대비 +128 B) · Flash 1,546,084 B (81.3%, P0 대비 +1,620 B) · 00:09:49 (A23 17키 반영 후) |
| P4 | `CATALOG` · `CHANGELOG` · `STAGING` · `CONTRACTS` · `LINKS` · `UNIT` | ✅ | `CBD v5.9`, 카탈로그 162행 오류 0, `cfg_nvsSpec` 1,291 B, `_comp_form.css` 분리 후 FE 135,885 B(−93 B), `BUDGET §8.5.1`·`fe_budget_0204.py` 동기, `E2E_SRC` 24/24 · `E2E_DIST` 28/28, `UNIT` 5/5 |

---

## 개정 이력

| 리비전 | 날짜 | 구분 | 내용 |
|---|---|---|---|
| R01 | 2026-12-23 | 최초 작성 | P0~P5 체크리스트, 게이트 표, 기적용 비-C++ 5건 기록 및 STOP-2 승인 대기 상태 명시 |
| R02 | 2026-12-23 | 영향도 반영 | 설계 R02 §4 영향도 결과(CSS diff 선행, `saveDirtyConfigs` 선검증, `cfg_nvsSpec` 오프라인 미러 확인)를 P1~P3 체크리스트에 반영 |
| R03 | 2026-12-23 | 교차 계층 보완 | 설계 R03 반영: `STATE §1/§8`, `API §7`, `SPEC §3/§4.10/§4.11` 추가 및 `CATALOG` 게이트 편입 |
| R04 | 2026-12-23 | 전수 스캔 반영 | 설계 R04 반영: `BL-042` ⑤ `validate_contracts.py:130` 동시 수정 체크 항목 추가 |
| R05 | 2026-12-23 | 마감 | P1~P5 전체 완료 기록, `BUILD_S3` 크기(RAM 104,508 B / Flash 1,545,896 B) 및 최종 `UNIT` 10/10 PASS 기록 |
| R06 | 2026-12-23 | 추가 마감 2건 완료 | `A23_Com_ResetCfg_0204.h` 17키 정합(`SPEC §4.10` 단서 제거), `_comp_form.css` 분리(`BUDGET §8.5.1`·`fe_budget_0204.py` 재배분, FE −93 B), `CT10_Ctl_0204.h:381` 주석·`debug.log` 정리 및 `BUILD_S3`·`STAGING`·`E2E`·`UNIT` 통과 기록 |
