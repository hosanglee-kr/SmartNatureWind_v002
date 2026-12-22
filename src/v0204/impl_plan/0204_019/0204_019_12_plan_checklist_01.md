# 규칙 스마트 쾌적(`rule.smartComfort`) 제어 반영 — 진행 계획 및 체크리스트

| 항목 | 값 |
|---|---|
| 문서 ID / 파일 리비전 / 리비전 ID | `0204_019_12_plan_checklist` / `_01` / R06 |
| 최초 작성일 / 최종 수정일 | 2026-12-22 / 2026-12-22 |
| 상태 | 📌 확정 (STOP-3 승인, 착수 대기) |
| 근거 | [0204_019_10_prd_01.md](0204_019_10_prd_01.md) R04 · [0204_019_11_design_01.md](0204_019_11_design_01.md) R06 |
| 방법론 | [Agent SOP 적용본 `0204-R007-r05`](../Impl_method/0204_Impl_method_R007.md) |

범례: 📝 작성 중 · 📌 확정 · ⏳ 착수 대기 · 🔄 진행 · ✅ 구현 완료 · ⏸ 이연

---

## §0. 진행 현황

> **재개 정보** — 설계 결정 `DEC-019-07` ②·`08` ①·`09` ① 확정(2026-12-22). STOP-2 승인 완료(C++ 수정·계약 6문서, 2026-12-22). 영향도 조사 반영(설계 R03, C++ 대상 7개). 범위 변경(R04, X-1·X-2 편입) **STOP-3 승인**(`DEC-019-10` ①·`11` ①, 2026-12-22). **사용자 지시로 착수 대기** — 지시 후 P0부터. **선행 조건(설계 §4.5)**: 작업 단위 `2x`(4MB OTA 파티션) 변경이 커밋·정리된 뒤 착수.

| 단계 | 내용 | 설계(DS) | 요구사항 | 상태 | 커밋 |
|---|---|---|---|:-:|---|
| P0 | 브랜치·롤백 태그, 기준선 게이트(빌드 RAM/Flash 포함) | — | — | ⏳ | |
| P1 | 펌웨어: 런타임 필드·평가 함수·개입 적용·수동 감지·상태 노출·세션 승계·AUTO 수동 전환 | DS-01~06·10 (FW) | REQ-01~06·10·11, NFR-01~03 | ⏳ | |
| P2 | FE: 규칙 편집기·NowPlaying·대시보드·i18n·오프라인 모의·AUTO 수동 전환 표시, 번들 재생성 | DS-06·07·11 (FE) | REQ-06·07·12, NFR-03 | ⏳ | |
| P3 | 계약 6문서(`[PAUSE-STOP-6]` 정정 포함), TEST_PLAN T-169~T-177·T-166 정정, `e2e_phase2.py --suite` | DS-08·09 | REQ-08·09, NFR-04 | ⏳ | |
| P4 | 실기 검증(펌웨어·LittleFS 업로드, 신규·기존 회귀) — 기기 미확보 시 `⏸` | DS-09 | REQ-01~06·09~11, NFR-01 | ⏳ | |
| P5 (Pn) | `BUILD_C3`, 최종 게이트, 진행 현황·백로그 마감, `feat/0203_014` 병합 | — | 전체 | ⏳ | |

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
| `NOSCHEMA` | `git diff rollback/0204_019_p0_baseline -- src/v0204/fw/core/A20_Const_Sch_0204.h src/v0204/fe/src/json` | 출력 없음 (스키마·기본 JSON 불변) | quick | P1, P5 | < 5초 |
| `NOAUTO` | `git diff rollback/0204_019_p0_baseline -- src/v0204/fw/control/CT10_Ctl_Comfort_0204.cpp` 에서 `tickAutoComfort` 변경이 DS-10 가드 1블록뿐인지 확인 | ①·②·③ 분기 본문 diff 0, 추가는 가드 1블록(R04) | quick | P1 | < 5초 |
| `SECRETS` | `python src/v0204/tools/test_unit/check_offline_secrets_0204.py --staged` | 위반 0건 | quick | 커밋 전 | < 5초 |
| `DEVICE` | 업로드(`--target upload`, `--target uploadfs`) 후 `e2e_phase2.py <IP> --suite all`, `e2e_stage8_4.py <IP>`, 시리얼 `[CT10] RuleComfort` 로그 | T-158~T-175 PASS, 기본 7종 PASS | full | P4 | 30~40분 |

> **실기 주의**: `uploadfs` 후 `git checkout -- src/v0204/fe/dist/json/` 복원 여부 확인(보안 규칙 5). 응답 JSON은 키 필드 마스킹 후 출력.

---

## §2. 단계별 체크리스트

### P0 — 기준선
- [ ] 선행 조건 확인: 작업 단위 `2x` 변경 커밋 완료, `git status --short`에 `2x` 파일 없음(설계 §4.5)
- [ ] 작업 브랜치 생성(`DEC-019-09`): `git switch -c feat/0204_019-rule-smart-comfort` (기준 `feat/0203_014`)
- [ ] 롤백 기준점 태그 `rollback/0204_019_p0_baseline` 생성
- [ ] 기준선 게이트: `BUILD_S3`(RAM/Flash 기록 — `2x` 새 파티션 기준), `UNIT`, `CONTRACTS`, `LINKS`, `SYNC` → §3 기록

### P1 — 펌웨어 (DS-01~06 FW)
- [x] 사전 확인: `PATCH /session/rule` 핸들러의 `triggerRt` 보존 필드 목록(DS-01) — 설계 R03 F-11: 3개 필드만 복원, `rc*` 자동 리셋 → W10 수정 불필요
- [ ] DS-01 `triggerRt` 필드 5개, `applyRuleToTriggerRt()`에서 `rcLastEvalMs = millis()`, `resumeSession()` 복원 후 `rcLastEvalMs = millis()`(F-12)
- [ ] DS-02 `tickRuleComfort()` 신설, `tickLoop()`에서 `tickAutoComfort()` 뒤 호출
- [ ] DS-03 `applyRuleComfortStyle()` (PRESET: 오버라이드 재적용 / 세그먼트: `rcStyle` 치환 + 즉시 재해석), `applySegmentOn()` 2곳 치환
- [ ] DS-04 감지 3곳(`applyManualResolved`, `startOverrideFixed`, `applyMotionSimConfigToSim` 값 비교) → 공통 `markUserManualChange()`
- [ ] DS-10 AUTO 수동 전환(`trigger = MANUAL`), `tickAutoComfort` 앞 가드 1블록
- [ ] DS-05 `/state` `session.ruleComfort` 노출
- [ ] DS-06 FW: `startSession` PRESET `ruleComfortPaused` 처리 (`DEC-019-07` ②)
- [ ] 게이트: `BUILD_S3`(증가분 기록), `NOSCHEMA`, `NOAUTO` → §3 기록

### P2 — FE (DS-06·07 FE)
- [ ] `150.ui.rule_editor.js`: `level` 선택, 주기 하한 도움말, `분 주기` i18n화, 라벨 구분(`DEC-019-03` ①)
- [ ] `999a.nowplaying.js`: 일시 중지 배지, HINT 추천 줄, AUTO 수동 전환 표시·Auto 배지 조건(DS-11)
- [ ] `200.page.dashboard.js` 카드 보조 문구: PRESET·PLAYLIST에서도 규칙 개입 사유 표시
- [ ] 규칙 요약 3곳(`291.studio.js`, `310.page.rules.js`, `150.ui.rule_editor.js`) `level`별 표기(F-16)
- [ ] `tools/test_e2e/mock_api_0204.py`: 세션 `rule`·`ruleComfort` 반영(F-16)
- [ ] `200.page.dashboard.js`: 스타일·프리셋 버튼 규칙 승계 호출(DS-06)
- [ ] `020.i18n.js`: 신규 키 ko/en 대칭
- [ ] `998.offline_0204.js`: 모의 `/state`에 `ruleComfort` 기본 객체
- [ ] 번들 재생성 `pio_gzip_0204.py` (원칙 3)
- [ ] 게이트: `UNIT`, `STAGING`, `E2E_SRC`, `BUILD_S3` → §3 기록

### P3 — 계약·시험 (DS-08·09)
- [ ] 개정 이력 버전 번호를 `2x` 반영 후 최신값 기준으로 확인(설계 §4.5)
- [ ] SPEC §4.6·§5(`trigger` 열거값 4·5 보완 포함), FLOW, STATE(`trigger` Writer·L165 열거값 포함), CONTRACT(`[PAUSE-STOP-6]` 문구 정정 포함), BUDGET, TEST_PLAN(인덱스) 동일 날짜 개정 이력
- [ ] `TEST_PLAN_L9_L11_0204.md` §3.9 T-169~T-177, T-166 기대값 정정
- [ ] `e2e_phase2.py`: `--suite base|019|all`, T-169~T-177 구현, T-166 기대값 정정(`type == 4`), `tools/README.md` 사용법
- [ ] 게이트: `CONTRACTS`, `LINKS`, `UNIT`, `PYCOMPILE` → §3 기록

### P4 — 실기 검증 (기기 미확보 시 `⏸`)
- [ ] 기기 파티션 상태 확인(`2x` USB 전환 완료 여부), 설정 초기화 시 시험용 프로필·규칙 재생성
- [ ] 펌웨어·LittleFS 업로드, `fe/dist/json` 복원 확인
- [ ] `e2e_phase2.py <IP> --suite all` (T-158~T-175)
- [ ] `e2e_stage8_4.py <IP>` 기본 회귀
- [ ] T-166(정정)·T-176·T-177 PASS — X-1·X-2 해소 확인, 세기 슬라이더 값 유지 확인(`DEC-019-11` 전제)
- [ ] 시리얼 로그 `[CT10] RuleComfort` 개입·알림·일시 중지 대조, 수동 감지 오발동 없음 확인
- [ ] `/state` 크기 실측(BUDGET 기록)

### P5 (Pn) — 마감
- [ ] `BUILD_C3`, `E2E_DIST`, `DIST_FRESH`, `CONTRACTS`, `LINKS`, `UNIT`, `SYNC`
- [ ] PRD·설계·계획 상태 `✅`, 진행 현황 레지스트리 갱신, 백로그 `BL-023` 해소 이동, 신규 BL 등록(설계 F-9)
- [ ] `0204_014_10_02.md` 로드맵 #7 `[x]` + `0204_019` 참조
- [ ] 사용자 매뉴얼 §9.4 자동 개입 설명 추가(F-17)
- [ ] `done/0204_019` 태그, `feat/0203_014` `--no-ff` 병합

---

## §3. 게이트 기록표

| 일시 | 단계 | 게이트 | 결과 | 비고 |
|---|---|---|---|---|
| | | | | |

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
