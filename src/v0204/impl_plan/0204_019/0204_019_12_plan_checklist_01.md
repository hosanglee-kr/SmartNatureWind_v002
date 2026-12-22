# 규칙 스마트 쾌적(`rule.smartComfort`) 제어 반영 — 진행 계획 및 체크리스트

| 항목 | 값 |
|---|---|
| 문서 ID / 파일 리비전 / 리비전 ID | `0204_019_12_plan_checklist` / `_01` / R09 |
| 최초 작성일 / 최종 수정일 | 2026-12-22 / 2026-12-22 |
| 상태 | ✅ 완료 (2026-12-22, `done/0204_019_10` 태그 · `feat/0203_014` 병합 `10a110b`) |
| 근거 | [0204_019_10_prd_01.md](0204_019_10_prd_01.md) R04 · [0204_019_11_design_01.md](0204_019_11_design_01.md) R06 |
| 방법론 | [Agent SOP 적용본 `0204-R007-r05`](../Impl_method/0204_Impl_method_R007.md) |

범례: 📝 작성 중 · 📌 확정 · ⏳ 착수 대기 · 🔄 진행 · ✅ 구현 완료 · ⏸ 이연

---

## §0. 진행 현황

> **재개 정보** — **작업 단위 `1x` 완료(2026-12-22)** — `done/0204_019_10` 태그, `feat/0203_014` `--no-ff` 병합 `10a110b`. 후속: 그래프 산출물 노드 감소(5,339 → 4,598) 처리 판단, `2x` `done/` 태그 여부.

| 단계 | 내용 | 설계(DS) | 요구사항 | 상태 | 커밋 |
|---|---|---|---|:-:|---|
| P0 | 브랜치·롤백 태그, 기준선 게이트(빌드 RAM/Flash 포함) | — | — | ✅ | 태그 `rollback/0204_019_10_p0_baseline` → `7ffcc76` |
| P1 | 펌웨어: 런타임 필드·평가 함수·개입 적용·수동 감지·상태 노출·세션 승계·AUTO 수동 전환 | DS-01~06·10 (FW) | REQ-01~06·10·11, NFR-01~03 | ✅ | `95f8149` |
| P2 | FE: 규칙 편집기·NowPlaying·대시보드·i18n·오프라인 모의·AUTO 수동 전환 표시, 번들 재생성 | DS-06·07·11 (FE) | REQ-06·07·12, NFR-03 | ✅ | `95f8149` |
| P3 | 계약 6문서(`[PAUSE-STOP-6]` 정정 포함), TEST_PLAN T-169~T-177·T-166 정정, `e2e_phase2.py --suite` | DS-08·09 | REQ-08·09, NFR-04 | ✅ | `95f8149` (계약) · `868d738` (시험 도구) |
| P4 | 실기 검증(펌웨어·LittleFS 업로드, 신규·기존 회귀) — 기기 미확보 시 `⏸` | DS-09 | REQ-01~06·09~11, NFR-01 | ✅ | `95f8149` · `a3a3281` (BL-026·BL-029) · `868d738` |
| P5 (Pn) | `BUILD_C3`, 최종 게이트, 진행 현황·백로그 마감, `feat/0203_014` 병합 | — | 전체 | ✅ | `5641607` · `dfb8018` · 태그 `done/0204_019_10` → `dfb8018` · 병합 `10a110b` |

> 커밋 열: `plan_sync` 미구현(`BL-022`)으로 마감 시 조회 결과를 1회 수동 반영. 조회: `git log --reverse --format='%h %s' --grep='^Refs: 0204_019_10$'` (작업 단위 2개 그룹 — 공통 원본 §7.1. 작업순번 도입 전 커밋 `4ac8fed`는 `Refs: 0204_019`)
> 커밋 trailer: `Refs: 0204_019_10`, `Phase: P0`~`P5`, 해당 시 `Design: DS-xx`, `Req: REQ-xx`. 커밋은 사용자 요청 시에만(`commit_policy: on-request`).

---

## §1. 게이트

| 게이트 ID | 명령 | 통과 기준 | 등급 | 적용 시점 | 예상 소요 |
|---|---|---|:-:|---|---|
| `BUILD_S3` | `pio run -e esp32-s3-zero -j 12` | exit 0, RAM/Flash 기준선 대비 증가 기록(BUDGET 여유 내) | quick | P0, P1, P2, P5 | 2~5분 |
| `BUILD_C3` | `pio run -e esp32-c3-zero -j 12` | exit 0 | full | P5 (1회) | 8~20분 |
| `UNIT` | `python src/v0204/tools/test_unit/run_unit_0204.py` | exit 0 | quick | P0, P2, P3, P5 | 1분 내외 |
| `STAGING` | `python src/v0204/tools/pio_gzip_0204.py --no-zip` | exit 0, 번들 예산 `strict` | quick | P2, P5 | 1분 내외 |
| `E2E_SRC` | `node src/v0204/tools/test_e2e/e2e_ui_browser_check_0204.cjs` | exit 0, 콘솔 에러 0 | quick | P2 | 1~2분 |
| `E2E_DIST` | `node src/v0204/tools/test_e2e/e2e_ui_browser_check_0204.cjs --dist` | exit 0, 404·콘솔 에러 0 | full | P5 | 1~2분 |
| `DIST_FRESH` | `pio_gzip_0204.py --no-zip` 후 `git diff --exit-code -- src/v0204/fe` | exit 0 (재생성분 커밋 후) | full | P5 | 1분 |
| `CONTRACTS` | `python src/v0204/tools/commit_contracts_0204.py --dry-run --strict` | exit 0 | quick | P0, P3, P5 | < 10초 |
| `LINKS` | `python src/v0204/tools/enhance_index_links_0204.py --verify` | exit 0 | full | P0, P3, P5 | < 10초 |
| `SYNC` | `python tools/sync-agent-configs.py --check` | exit 0 | full | P0, P5 | < 5초 |
| `PYCOMPILE` | `python -m py_compile src/v0204/tools/test_device/e2e_phase2.py` | exit 0 | quick | P3, P5 | < 5초 |
| `NOSCHEMA` | `git diff rollback/0204_019_10_p0_baseline -- src/v0204/fw/core/A20_Const_Sch_0204.h src/v0204/fe/src/json` | 출력 없음 (스키마·기본 JSON 불변) | quick | P1, P5 | < 5초 |
| `NOAUTO` | `git diff rollback/0204_019_10_p0_baseline -- src/v0204/fw/control/CT10_Ctl_Comfort_0204.cpp` 에서 `tickAutoComfort` 변경이 DS-10 가드 1블록뿐인지 확인 | ①·②·③ 분기 본문 diff 0, 추가는 가드 1블록(R04) | quick | P1 | < 5초 |
| `SECRETS` | `python src/v0204/tools/test_unit/check_offline_secrets_0204.py --staged` | 위반 0건 | quick | 커밋 전 | < 5초 |
| `DEVICE` | 업로드(`--target upload`, `--target uploadfs`) 후 `e2e_phase2.py <IP> --suite all`, `e2e_stage8_4.py <IP>`, 시리얼 `[CT10] RuleComfort` 로그 | T-158~T-175 PASS, 기본 7종 PASS | full | P4 | 30~40분 |

> **실기 주의**: `uploadfs` 후 `git checkout -- src/v0204/fe/dist/json/` 복원 여부 확인(보안 규칙 5). 응답 JSON은 키 필드 마스킹 후 출력.

---

## §2. 단계별 체크리스트

### P0 — 기준선
- [x] 선행 조건 확인: 작업 단위 `2x` 변경 커밋 완료, `git status --short`에 `2x` 파일 없음(설계 §4.5)
- [x] 작업 브랜치 생성(`DEC-019-09`): `git switch -c feat/0204_019-rule-smart-comfort` (기준 `feat/0203_014`)
- [x] 롤백 기준점 태그 `rollback/0204_019_10_p0_baseline` 생성
- [x] 기준선 게이트: `BUILD_S3`(RAM/Flash 기록 — `2x` 새 파티션 기준), `UNIT`, `CONTRACTS`, `LINKS`, `SYNC` → §3 기록

### P1 — 펌웨어 (DS-01~06 FW)
- [x] 사전 확인: `PATCH /session/rule` 핸들러의 `triggerRt` 보존 필드 목록(DS-01) — 설계 R03 F-11: 3개 필드만 복원, `rc*` 자동 리셋 → W10 수정 불필요
- [x] DS-01 `triggerRt` 필드 5개, `applyRuleToTriggerRt()`에서 `rcLastEvalMs = millis()`, `resumeSession()` 복원 후 `rcLastEvalMs = millis()`(F-12)
- [x] DS-02 `tickRuleComfort()` 신설, `tickLoop()`에서 `tickAutoComfort()` 뒤 호출
- [x] DS-03 `applyRuleComfortStyle()` (PRESET: 오버라이드 재적용 / 세그먼트: `rcStyle` 치환 + 즉시 재해석), `applySegmentOn()` 2곳 치환
- [x] DS-04 감지 3곳(`applyManualResolved`, `startOverrideFixed`, `applyMotionSimConfigToSim` 값 비교) → 공통 `markUserManualChange()`
- [x] DS-10 AUTO 수동 전환(`trigger = MANUAL`), `tickAutoComfort` 앞 가드 1블록
- [x] DS-05 `/state` `session.ruleComfort` 노출
- [x] DS-06 FW: `startSession` PRESET `ruleComfortPaused` 처리 (`DEC-019-07` ②)
- [x] 게이트: `BUILD_S3`(증가분 기록), `NOSCHEMA`, `NOAUTO` → §3 기록

### P2 — FE (DS-06·07 FE)
- [x] `150.ui.rule_editor.js`: `level` 선택, 주기 하한 도움말, `분 주기` i18n화, 라벨 구분(`DEC-019-03` ①)
- [x] `999a.nowplaying.js`: 일시 중지 배지, HINT 추천 줄, AUTO 수동 전환 표시·Auto 배지 조건(DS-11)
- [x] `200.page.dashboard.js` 카드 보조 문구: PRESET·PLAYLIST에서도 규칙 개입 사유 표시
- [x] 규칙 요약 `level`별 표기(F-16) — 실제 요약 표시는 2곳(`291.studio.js`, `310.page.rules.js`), `150.ui.rule_editor.js`는 요약 없음(설계 F-16 정정)
- [x] `tools/test_e2e/mock_api_0204.py`: 세션 `rule`·`ruleComfort` 반영(F-16)
- [x] `200.page.dashboard.js`: 스타일·프리셋 버튼 규칙 승계 호출(DS-06)
- [x] `020.i18n.js`: 신규 키 ko/en 대칭
- [x] `998.offline_0204.js`: 모의 `/state`에 `ruleComfort` 기본 객체, AUTO 세션 `trigger`를 펌웨어와 같은 4·5로 정정(기존 1 → 수동 전환 표시 오인 방지)
- [x] 번들 재생성 `pio_gzip_0204.py` (원칙 3)
- [x] 게이트: `UNIT`, `STAGING`, `E2E_SRC`, `BUILD_S3` → §3 기록

### P3 — 계약·시험 (DS-08·09)
- [x] 개정 이력 버전 번호를 `2x` 반영 후 최신값 기준으로 확인(설계 §4.5)
- [x] SPEC §4.6·§5(`trigger` 열거값 4·5 보완 포함), FLOW, STATE(`trigger` Writer·L165 열거값 포함), CONTRACT(`[PAUSE-STOP-6]` 문구 정정 포함), BUDGET, TEST_PLAN(인덱스) 동일 날짜 개정 이력
- [x] `TEST_PLAN_L9_L11_0204.md` §3.9 T-169~T-177, T-166 기대값 정정
- [x] `e2e_phase2.py`: `--suite base|019|all`, T-169~T-177 구현, T-166 기대값 정정(`type == 4`), `tools/README.md` 사용법
- [x] 게이트: `CONTRACTS`, `LINKS`, `UNIT`, `PYCOMPILE` → §3 기록

### P4 — 실기 검증 (기기 미확보 시 `⏸`)
- [x] 기기 파티션 상태 확인(`2x` USB 전환 완료 여부), 설정 초기화 시 시험용 프로필·규칙 재생성 — `2x` 파티션 전환 후 기본 설정 상태(`0204_019_22` R03), 시험 스크립트가 세션별 규칙을 직접 지정
- [x] 펌웨어·LittleFS 업로드, `fe/dist/json` 복원 확인 — COM5 `upload`·`uploadfs` 해시 검증, `fe/dist/json` diff 0줄
- [x] `e2e_phase2.py <IP> --suite all` (T-158~T-177) — 최종 펌웨어 기준 base 10/10 · 019 9/9 PASS (1차 실행 FAIL 6건의 원인·수정은 §3)
- [x] `e2e_stage8_4.py <IP>` 기본 회귀 — 7/7 PASS (`PYTHONIOENCODING=utf-8`, PlatformIO Python: 시스템 Python에 `requests` 없음)
- [x] T-166(정정)·T-176·T-177 PASS — X-1·X-2 해소 확인, 세기 슬라이더 값 유지 확인(`DEC-019-11` 전제)
- [x] 시리얼 로그 `[CT10] RuleComfort` 개입·알림·일시 중지 대조, 수동 감지 오발동 없음 확인 — `paused by user (session restart)`·`(simulation)`, `style: RELAX -> BALANCE (unit=1)`, `hint: … (level 1)`, `style: SLEEP -> BALANCE (unit=2)`, `AUTO manual takeover (type=5, simulation)`. 부팅·T-177(세기만 변경) 구간 오발동 없음
- [x] `/state` 크기 실측(BUDGET 기록) — 2,674 B (`ruleComfort` 포함)
- [x] (P4 중 범위 추가, 사용자 요청) 기존 결함 4건 수정: T-158a·T-166 시험 코드, T-165 `AUTO_SELECT` PLAYLIST `profileId` 해석(C++), T-158b → `BL-029` 라우트 가로채기
- [x] (P4 중 범위 추가, 사용자 요청) `BL-026`(`0204_019_22` P5) 실기 확인, `BL-029` 상위 경로 정확 일치 필터(C++) 수정·실기 확인

### P5 (Pn) — 마감
- [x] `BUILD_C3`, `E2E_DIST`, `DIST_FRESH`, `CONTRACTS`, `LINKS`, `UNIT`, `SYNC` — §3 기록. `DIST_FRESH`는 재스테이징 결과가 작업 트리와 동일(결정적 출력)함을 확인, 최종 판정은 커밋 후 `git diff --exit-code -- src/v0204/fe`
- [x] PRD·설계·계획 상태 `✅`, 진행 현황 레지스트리 갱신, 백로그 `BL-023` 해소 이동, 신규 BL 등록(설계 F-9) — F-9는 R04에서 범위 편입(X-1, DS-10)되어 신규 BL 불필요. P4 중 발견 `BL-029`는 등록·해소
- [x] `0204_014_10_02.md` 로드맵 #7 `[x]` + `0204_019` 참조
- [x] 사용자 매뉴얼 §9.4 자동 개입 설명 추가(F-17) — `UserManual_0204_006.md` v2.19
- [x] `done/0204_019_10` 태그, `feat/0203_014` `--no-ff` 병합 — 2026-12-22 사용자 요청: 성격별 5커밋(`95f8149`·`a3a3281`·`868d738`·`5641607`·`dfb8018`), 태그 `done/0204_019_10` → `dfb8018`, 병합 `10a110b`(충돌 없음)

---

## §3. 게이트 기록표

| 일시 | 단계 | 게이트 | 결과 | 비고 |
|---|---|---|---|---|
| 2026-12-22 | P0 | 선행 조건 | ✅ | `2x` 커밋 완료(`e634f01`~`7ffcc76`), 작업 트리에 그래프 산출물만 존재 |
| 2026-12-22 | P0 | 브랜치·태그 | ✅ | `feat/0204_019-rule-smart-comfort`, `rollback/0204_019_10_p0_baseline` → `7ffcc76` |
| 2026-12-22 | P0 | `BUILD_S3` | ✅ exit 0 | RAM 31.8% (104,220 B) · Flash 81.0% (1,539,272 / 1,900,544 B, `2x` 파티션) |
| 2026-12-22 | P0 | `UNIT`·`CONTRACTS`·`LINKS`·`SYNC` | ✅ exit 0 ×4 | `SYNC` 0 drift |
| 2026-12-22 | P1 | `BUILD_S3` | ✅ exit 0, CT10 경고 0 | RAM 31.9% (104,380 B, **+160 B**) · Flash 81.2% (1,542,620 B, **+3,348 B**) |
| 2026-12-22 | P1 | `NOSCHEMA` | ✅ | `fw/core`·`fe/src/json` diff 없음 |
| 2026-12-22 | P1 | `NOAUTO` | ✅ | `CT10_Ctl_Comfort_0204.cpp` 삭제 줄 0, `tickAutoComfort` 추가는 DS-10 가드 1블록 |
| 2026-12-22 | P2 | `STAGING` | ✅ exit 0 | 번들 예산 strict PASS, `_total_fe_gz` 135,611 / 147,774 B (91.8%), i18n strict 통과 |
| 2026-12-22 | P2 | `UNIT` | ✅ 7/7 PASS | i18n·contracts·js-src·js-dist·secrets·budget·mock-reset |
| 2026-12-22 | P2 | `E2E_SRC` | ✅ 24/24 | 콘솔 에러 0건 |
| 2026-12-22 | P2 | `BUILD_S3` | ➖ 생략 | P1 빌드 이후 펌웨어 변경 없음 (`fe/dist/json` 무변경 확인) |
| 2026-12-22 | P3 | 계약 개정 버전 | ✅ | `2x` 반영 후 최신값 기준: SPEC v2.34, FLOW v3.16, STATE v3.19, CONTRACT v3.18, BUDGET v3.20, TEST_PLAN v4.15, L9_L11 v1.9 (모두 2026-12-22) |
| 2026-12-22 | P3 | `CONTRACTS` | ✅ exit 0 | `--dry-run --strict` |
| 2026-12-22 | P3 | `LINKS` | ✅ exit 0 | NO-CHANGE |
| 2026-12-22 | P3 | `UNIT` | ✅ exit 0 | 7/7 |
| 2026-12-22 | P3 | `PYCOMPILE` | ✅ exit 0 | `e2e_phase2.py` (`--suite base\|019\|all`, `--period-wait`, `SNW_API_KEY`) |
| 2026-12-22 | P4 | 업로드 | ✅ | COM5 `upload`·`uploadfs`(LittleFS `0x3b0000`) 해시 검증, `fe/dist/json` diff 0줄 |
| 2026-12-22 | P4 | `DEVICE` 1차 (`--suite all`) | ❌ 13/19 | FAIL: T-158a·b·165·166(기존 결함), T-171·T-176(설계 F-6 오류 — `/simulation`은 `patchSimFromJson` 경로) |
| 2026-12-22 | P4 | 수정 ① | ✅ | `patchSimFromJson()` 수동 변경 감지 추가(설계 R07), `BL-026` `.gz` 직접 요청 헤더 — S3 빌드 Flash 1,543,132 B |
| 2026-12-22 | P4 | 원인 분석 (기존 결함 4건) | ✅ | T-158a: 시험이 `control.pauseReason` 참조(실제 `control.session.pauseReason`) · T-166: 시험이 쿼리 문자열 전송(라우트는 본문 파라미터) · T-165: `AUTO_SELECT` PLAYLIST가 `profileId`를 `profileNo`로 전달 → 400 · T-158b: `POST /motion`이 `/motion/pir/feed`를 가로챔(라이브러리 접두 매칭) → `BL-029` |
| 2026-12-22 | P4 | 수정 ② | ✅ | 시험 코드 2건, `startSession` `AUTO_SELECT` PLAYLIST 프로필 해석·재생목록 payload 설정, `W10_exactUri` 상위 경로 필터 11곳 — S3 빌드 RAM 104,380 B · Flash 1,544,324 B (81.3%, P1 대비 +1,704 B), 경고 0 |
| 2026-12-22 | P4 | `BL-026` 실기 | ✅ | `/html_v0204/app_core_0204.js.gz` → `gzip`·JS MIME·`max-age=86400`, 등록 경로·`/index.html` `no-cache` 회귀 없음 |
| 2026-12-22 | P4 | `BL-029` 실기 | ✅ | 하위 8경로 고유 응답(`/monitor/timeline`→`events`, `/config/dirty`→dirty 플래그, `/comfort/auto`→`autoComfort`, `/system/firmware/check`, `/monitor/events`·`session-summary`, `/user_profiles/patch`→`updated`, `/motion/pir/feed`→`fed`), 상위 6경로 응답 불변 |
| 2026-12-22 | P4 | `DEVICE` 최종 | ✅ | `e2e_phase2.py --suite base` 10/10 · `--suite 019` 9/9 · `e2e_stage8_4.py` 7/7 |
| 2026-12-22 | P4 | `CONTRACTS`·`LINKS`·`UNIT`·`SYNC` | ✅ exit 0 ×4 | UNIT 7/7 |
| 2026-12-22 | P5 | `BUILD_C3` | ✅ exit 0 | RAM 29.1% (95,396 B) · Flash 86.7% (1,648,709 / 1,900,544 B). 신규 경고 1건(`CT10_Ctl_Comfort_0204.cpp:361` `-Wclass-memaccess`)은 프로젝트 공통 `memset` 초기화 패턴(빌드 전체 438건 동종) |
| 2026-12-22 | P5 | `STAGING` | ✅ exit 0 | 번들 예산 strict PASS, `fe` 변경 14파일(원본 7·번들 3·dist 4) 동일 — 결정적 출력 |
| 2026-12-22 | P5 | `E2E_DIST` | ✅ 28/28 | 배포본 + Mock API, 실패 0 |
| 2026-12-22 | P5 | `NOSCHEMA`·`NOAUTO` | ✅ | diff 0줄 · `CT10_Ctl_Comfort_0204.cpp` 삭제 줄 0 |
| 2026-12-22 | P5 | `BUILD_S3` | ✅ | P4 최종 빌드(RAM 104,380 B · Flash 1,544,324 B) 이후 펌웨어 변경 없음 |
| 2026-12-22 | P5 | `DIST_FRESH` | ✅ exit 0 | 커밋 후 재스테이징 → `git diff --exit-code -- src/v0204/fe` 변경 없음 |
| 2026-12-22 | P5 | 커밋·태그·병합 | ✅ | 5커밋, `done/0204_019_10` → `dfb8018`, `feat/0203_014` `--no-ff` 병합 `10a110b`, 커밋 전 `SECRETS --staged` 0건·pre-commit(계약 strict·i18n·민감 키) 통과 |

---

## 부록. 후속 과제

| 항목 | 내용 | 처리 |
|---|---|---|
| 설계 X-1 (F-9) | `AUTO_SELECT` 세션에서 대시보드 스타일 버튼(`patchSim`)으로 바꾼 스타일이 추천 변화 시 덮어써짐 | **R04 범위 편입** (DS-10) |
| 설계 X-2 | `CONTRACT` `[PAUSE-STOP-6]`(AUTO 중 수동 조작 시 `trigger → MANUAL`) 구현 코드 미확인 | **R04 범위 편입** (DS-10·11) |
| `DEC-019-07` ③ | 세션 유지형 스타일 변경 API | `0204_020`(Override 정책) 검토 시 |

---

## 개정 이력

| 리비전 | 날짜 | 변경 범위 | 내용 |
|---|---|---|---|
| R01 | 2026-12-22 | 최초 작성 | 설계 R01 기반 P0~P5, 게이트 16종(`NOSCHEMA`·`NOAUTO` 신설), 실기 T-169~T-175 |
| R02 | 2026-12-22 | 결정 반영 | 설계 R02 기준으로 근거 갱신, `DEC-019-07` ② 확정에 따라 DS-06 조건 제거, 재개 정보 갱신 |
| R03 | 2026-12-22 | 영향도 조사 반영 | 설계 R03 기준: P1 사전 확인 완료(F-11), 재개 시 평가 시각 재설정 추가, P2 FE 항목 3건(대시보드 보조 문구·규칙 요약 3곳·Mock API), P4 T-166 판정, P5 매뉴얼·범위 밖 BL 등록. STOP-2 승인 기록, 착수 대기 |
| R04 | 2026-12-22 | 범위 변경 (STOP-3) | X-1·X-2 편입: P1 DS-10, P2 DS-11, P3 `[PAUSE-STOP-6]`·STATE `trigger`·T-176·T-177·T-166 정정, P4 판정 항목, `NOAUTO` 기준을 "가드 1블록만"으로 변경, P5 BL 등록 항목 삭제 |
| R05 | 2026-12-22 | 결정 확정 (STOP-3) | PRD R04·설계 R05 기준 갱신, 재개 정보 갱신 |
| R06 | 2026-12-22 | 영향도 조사 반영 | 설계 R06 기준: P0 선행 조건(`2x` 커밋)·새 파티션 기준선, P2 Auto 배지 조건, P3 이력 버전 확인·`trigger` 열거값 보완, P4 기기 파티션 확인·시험 데이터 재생성 |
| R07 | 2026-12-22 | P4 완료 | 실기 결과 기록(1차 FAIL 원인·수정, 최종 base 10/10·019 9/9·stage8_4 7/7), 범위 추가(기존 결함 4건·`BL-026` 실기·`BL-029`, 사용자 요청), 재개 정보 갱신 |
| R08 | 2026-12-22 | P5 마감 | 게이트 기록(C3·STAGING·E2E_DIST·NOSCHEMA·NOAUTO), 문서 마감(PRD R05·설계 R08 `✅`, 매뉴얼 v2.19, 로드맵 #7, `BL-023` 해소), 상태 `✅`. 태그·병합은 커밋 요청 대기 |
| R09 | 2026-12-22 | 태그·병합 완료 | §0 커밋 열 기입, P5 `✅`, `DIST_FRESH`·커밋·태그·병합 기록, 상태·재개 정보 갱신 |
