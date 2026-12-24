# 0204_020_20 결함 선행 수정 — 진행 계획 및 체크리스트

| 항목 | 값 |
|---|---|
| 문서 ID / 파일 리비전 / 리비전 ID | `0204_020_22_plan_checklist` / `_01` / R01 |
| 최초 작성일 / 최종 수정일 | 2026-12-24 / 2026-12-24 |
| 상태 | 🔄 진행 — P0 |
| Refs 키 | `0204_020_20` (커밋 trailer `Refs` 값) |
| 근거 | [prd_design `_20`](0204_020_20_prd_design_01.md) R02 — STOP-1·STOP-2 승인(사용자, 2026-12-24 "승인, 여기까지 커밋하고 P0 진행") |
| 트랙 | M — prd_design `_20` + 본 문서(`x1` 비움) |
| 브랜치 | `fix/0204_020-defect-prefix` — `docs/0204_020-redesign-model` 끝(단위 `20` 승인 커밋)에서 분기. 롤백 태그 `rollback/0204_020_20_p0_baseline`. 마감 시 `docs/0204_020-redesign-model`로 병합 |
| 원칙 1 승인 | ✅ 사용자 2026-12-24 — C++ 11개 파일(`_20` §6). 편집 전 `python tools/approve_backend.py --purpose … --files …`로 마커를 만들고, 마감 시 `--revoke` |
| 실기 | 시험 기기 `192.168.123.110` · 기기 REST 키는 환경 변수 `SNW_API_KEY` |
| 방법론 | [Agent SOP 적용본 `0204-R007-r10`](../Impl_method/0204_Impl_method_R007.md) |

범례: 📝 작성 중 · 📌 확정 · ⏳ 착수 대기 · 🔄 진행 · ✅ 완료 · ⏸ 이연

---

## §0. 진행 현황

> **재개 정보** — **현재 단계**: P0 진행 — 브랜치·롤백 태그, 기준선 측정, 시험 묶음 `--suite 020` 작성, 현재 펌웨어에서 결함 재현 · **다음 작업**: P0 체크리스트(§3) 순서대로 · **마지막 검증 커밋**: 단위 `20` 승인 커밋 · **미해결 이슈/블로커**: 없음

| 단계 | 내용 | 설계 | 상태 | 커밋 |
|---|---|---|:-:|---|
| P0 | 브랜치·롤백 태그, 기준선(빌드 RAM·Flash, 기존 회귀), 시험 작성 → 현재 펌웨어에서 T-179~T-184 실패 재현 | DS-06 | 🔄 | — |
| P1 | 시퀀서(꺼짐 0분 진행·휴식 단계·완료·단계 미러) · 프로필 모드 해제 | DS-01·DS-02 | ⏳ | — |
| P2 | 예약 쉼·예약으로 돌아가기 (펌웨어) | DS-07 | ⏳ | — |
| P3 | 프로필 상한 10 · 프리셋 순번 0·기본 프리셋 삭제 거절 (펌웨어) | DS-03·DS-05 | ⏳ | — |
| P4 | 화면: 홈 습도·불쾌지수, Wi-Fi 시간 설정, 프리셋 추가 상한, 충돌 안내 창, 오프라인 목업 + 번들 | DS-04·DS-05·DS-07 | ⏳ | — |
| P5 | 계약 문서(SPEC·STATE·API·TEST_PLAN 카탈로그·CHANGELOG), 전체 게이트, C3 빌드 1회, 실기 최종, 마감 | — | ⏳ | — |

조회: `git log --reverse --format='%h %s' --grep='^Refs: 0204_020_20$'` — 커밋 열은 `plan_sync --write`로 생성

---

## §1. 설계 요약

원천은 [prd_design `_20`](0204_020_20_prd_design_01.md)이다. 설계가 바뀌면 그 문서의 리비전을 올리고(범위·설계 변경은 STOP-3 재승인), 이 문서에는 진행 상태만 기록한다.

| 설계 | 요구사항 | 대상 | 단계 |
|---|---|---|:-:|
| DS-01 시퀀서 | REQ-01~04 | `CT10_Ctl_Ctl_Seg_0204.cpp` | P1 |
| DS-02 프로필 모드 해제 | REQ-05 | `CT10_Ctl_Ctl_0204.cpp` · `CT10_Ctl_Basic_0204.cpp` · `CT10_Ctl_Ctl_Mode_0204.cpp` | P1 |
| DS-07 예약 쉼·돌아가기 | REQ-10·11 | `CT10_Ctl_0204.h` · `Basic` · `Ctl` · `StMG` · `Comfort` · `AIAction` · `W10_Web_Routes_Session_0204.cpp` / `999a.nowplaying.js` · `998.offline_0204.js` | P2·P4 |
| DS-03 프로필 상한 | REQ-06 | `A20_Const_Const_0204.h` | P3 |
| DS-05 프리셋 라우트·화면 | REQ-09 | `W10_Web_Routes_CRUD_0204.cpp` / `300.page.windprofile.js` · `020.i18n.js` | P3·P4 |
| DS-04 화면 필드 | REQ-07·08 | `200.page.dashboard.js` · `270.page.network.js` | P4 |
| DS-06 시험 | 전부 | `tools/test_device/e2e_phase2.py`(`--suite 020`, T-179~T-184) · `tools/test_e2e/e2e_ui_browser_check_0204.cjs` | P0·P4 |

---

## §2. 게이트

명령은 [적용본 §5.2](../Impl_method/0204_Impl_method_R007.md#52-프로젝트-게이트-smartnaturewind-v0204)를 따른다.

| 게이트 | 통과 기준 | 실행 시점 |
|---|---|---|
| `BUILD_S3` | exit 0, RAM·Flash를 P0 기준선과 비교(NFR-02: RAM ≤ +4 KB, Flash ≤ +2 KB) | 모든 펌웨어 단계 |
| `UNIT` | `run_unit_0204.py` exit 0 | P0·P1·P2·P4·P5 |
| `DEVICE` | 단계별 T-ID PASS. P5에서 `e2e_phase2.py --suite all` + `e2e_stage8_4.py` | P0(재현)·P1·P2·P3·P5 |
| `STAGING` · `E2E_SRC` | 번들 예산 `strict`, 화면 점검 exit 0·콘솔 오류 0 | P4 |
| `CONTRACTS` · `LINKS` · `E2E_DIST` · `DIST_FRESH` · `SYNC` · `LINT` | 적용본 §5.2 기준 | P5 |
| `BUILD_C3` | exit 0 (1회) | P5 |

---

## §3. 단계별 체크리스트

### P0 — 기준선·시험 작성·결함 재현
- [x] STOP-1·STOP-2 승인, C++ 11개 파일 수정 승인 (사용자, 2026-12-24)
- [x] 본 문서 작성
- [ ] 브랜치 `fix/0204_020-defect-prefix` 생성, 롤백 태그 `rollback/0204_020_20_p0_baseline`
- [ ] `BUILD_S3` 기준선 — RAM·Flash 사용량 기록
- [ ] `UNIT` 기준선
- [ ] 실기 확인 — 기기 응답, 펌웨어가 기준선 코드와 같은지(다르면 기준선 펌웨어 업로드)
- [ ] `e2e_phase2.py --suite 020` 작성 — T-179~T-184, 시험마다 임시 프로필·예약을 만들고 끝나면 지움, docstring 첫 줄 `T-n: 제목`
- [ ] 현재 펌웨어에서 실행 → T-179~T-184 실패 재현 기록(실패 지점이 결함 원인과 맞는지)
- [ ] 기존 회귀 기준선 — `e2e_phase2.py --suite base` (가능하면 `e2e_stage8_4.py`)

### P1 — DS-01·DS-02
- [ ] 승인 마커 생성(`approve_backend.py`)
- [ ] DS-01: 꺼짐 0분 진행(공용 도우미), 자가 복구에서 휴식 단계 제외, 수동 프로그램 완료 시 `stopSession()`, 단계 미러 갱신
- [ ] DS-02: `stopSession()`·`onTriggerStop()`·`stopUserProfile()`에서 `useProfileMode = false`
- [ ] `BUILD_S3`·`UNIT`·`DEVICE`(T-179·T-180)

### P2 — DS-07 펌웨어
- [ ] `_schHold` 멤버·`armScheduleHold()`·구간 끝 계산·`releaseToSchedule()`
- [ ] 판정 9단계 쉼 조건, IDLE 자동 쾌적 쉼 조건
- [ ] AI `release_manual_to_schedule`·`POST /session/schedule-override` `false` → `releaseToSchedule()`
- [ ] `BUILD_S3`·`UNIT`·`DEVICE`(T-181·T-182)

### P3 — DS-03·DS-05 펌웨어
- [ ] `MAX_USER_PROFILES` 6 → 10, `MAX_PROFILES` 맞춤
- [ ] `_crudExtractTailId` 최솟값 인자, 프리셋 수정·삭제만 0 허용, 기본 프리셋 삭제 409
- [ ] `BUILD_S3`(RAM 실측)·`DEVICE`(T-183·T-184)

### P4 — 화면 + 번들
- [ ] DS-04: 홈 습도(`humidity`)·불쾌지수(`/comfort` `di`), Wi-Fi 화면 최상위 `timeCfg`
- [ ] DS-05: 프리셋 10개면 '추가' 끄고 안내(i18n 키), 기본 프리셋 삭제 버튼 숨김
- [ ] DS-07: 충돌 안내 창 '⏹ 수동 정지 · 예약 실행', 오프라인 목업 `setScheduleOverride(false)` 세션 정지
- [ ] 화면 점검 확인 항목 ①·②(③은 목업 지원 시)
- [ ] `pio_gzip_0204.py`(원칙 3)·`STAGING`·`E2E_SRC`·`UNIT`

### P5 — 계약 문서·전체 게이트·마감
- [ ] 계약 문서(원칙 4): STATE §2 F-5·판정 표 9단계·§7.4.2 `USER_STOP`·세션 미러 표, SPEC §4.3 진행 규칙·§4 상수 표, API §4.9·§5.4·AI 도구 표, TEST_PLAN §5 카탈로그(`test_catalog.py --write`), CHANGELOG 1행
- [ ] `CONTRACTS`·`LINKS`·`E2E_DIST`·`DIST_FRESH`·`SYNC`·`LINT`
- [ ] `BUILD_C3` 1회
- [ ] `DEVICE` 최종: `e2e_phase2.py --suite all` + `e2e_stage8_4.py`
- [ ] 백로그: 범위 밖 관찰 2건(`_20` §7) 등록, B16 해소 기록
- [ ] 승인 마커 해제(`--revoke`), 그래프 갱신, 진행 현황·`_20` 상태, `done/0204_020_20` 태그

---

## §4. 실행 기록

| 단계 | 게이트 | 결과 | 일시 | 기준 커밋 | 비고 |
|---|---|---|---|---|---|

---

## 개정 이력

| 리비전 | 일자 | 내용 |
|---|---|---|
| R01 | 2026-12-24 | 최초 작성 — 승인된 prd_design `_20` R02 기준 P0~P5 체크리스트·게이트 |
