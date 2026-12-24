# 0204_020_20 결함 선행 수정 — 진행 계획 및 체크리스트

| 항목 | 값 |
|---|---|
| 문서 ID / 파일 리비전 / 리비전 ID | `0204_020_22_plan_checklist` / `_01` / R01 |
| 최초 작성일 / 최종 수정일 | 2026-12-24 / 2026-12-24 |
| 상태 | 🔄 진행 — P0 |
| Refs 키 | `0204_020_20` (커밋 trailer `Refs` 값) |
| 근거 | [prd_design `_20`](0204_020_20_prd_design_01.md) R02 — STOP-1·STOP-2 승인(사용자, 2026-12-24 "승인, 여기까지 커밋하고 P0 진행") · R03 P0 시험 반영 · R04 범위 추가 W4(사용자 요청 "범위 밖 결함 1건도 포함") |
| 트랙 | M — prd_design `_20` + 본 문서(`x1` 비움) |
| 브랜치 | `fix/0204_020-defect-prefix` — `docs/0204_020-redesign-model` 끝(단위 `20` 승인 커밋)에서 분기. 롤백 태그 `rollback/0204_020_20_p0_baseline`. 마감 시 `docs/0204_020-redesign-model`로 병합 |
| 원칙 1 승인 | ✅ 사용자 2026-12-24 — C++ 11개 파일(`_20` §6). 편집 전 `python tools/approve_backend.py --purpose … --files …`로 마커를 만들고, 마감 시 `--revoke` |
| 실기 | 시험 기기 ESP32-S3 `192.168.123.107`(USB `COM5`, MAC `B4:3A:45:AD:F9:64` — DHCP로 이전 `.110`에서 바뀜, ARP로 확인) · 기기 REST 키 미설정(개방)이라 `SNW_API_KEY` 불필요 · 시험은 기본 예약이 없는 시간대(07~08시·12~19시)에 실행 |
| 방법론 | [Agent SOP 적용본 `0204-R007-r10`](../Impl_method/0204_Impl_method_R007.md) |

범례: 📝 작성 중 · 📌 확정 · ⏳ 착수 대기 · 🔄 진행 · ✅ 완료 · ⏸ 이연

---

## §0. 진행 현황

> **재개 정보** — **현재 단계**: P1 완료(DS-01·DS-02 + 범위 추가 F1 설정 저장 보호 DS-09, 실기 통과) · **다음 작업**: P1 커밋(요청 시) → P2(DS-07 예약 쉼·돌아가기) · **마지막 검증 커밋**: `7177e1c` · **미해결 이슈/블로커**: 없음(LittleFS 근본 부족은 `BL-052`)

| 단계 | 내용 | 설계 | 상태 | 커밋 |
|---|---|---|:-:|---|
| P0 | 브랜치·롤백 태그, 기준선(빌드 RAM·Flash, 기존 회귀), 시험 작성 → 현재 펌웨어에서 T-179~T-184 실패 재현 | DS-06 | ✅ | — |
| P1 | 시퀀서(꺼짐 0분 진행·휴식 단계·완료·단계 미러) · 프로필 모드 해제 · 설정 저장 보호(F1, R06 범위 추가) | DS-01·DS-02·DS-09 | ✅ | — |
| P2 | 예약 쉼·예약으로 돌아가기 (펌웨어) | DS-07 | ⏳ | — |
| P3 | 프로필 상한 10 · 프리셋 순번 0·기본 프리셋 삭제 거절 · 추가 응답 `id` (펌웨어) | DS-03·DS-05·DS-08 | ⏳ | — |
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
| DS-08 추가 응답 `id`(W4, R04 범위 추가) | REQ-12 | `W10_Web_Routes_CRUD_0204.cpp` | P3 |
| DS-09 설정 저장 보호(F1, R06 범위 추가) | REQ-13 | `A40_Com_Utils_IO_0204.cpp` · `tools/pio_gzip_0204.py` | P1 |
| DS-04 화면 필드 | REQ-07·08 | `200.page.dashboard.js` · `270.page.network.js` | P4 |
| DS-06 시험 | 전부 | `tools/test_device/e2e_phase2.py`(`--suite 020`, T-179~T-185) · `tools/test_e2e/e2e_ui_browser_check_0204.cjs` | P0·P4 |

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
- [x] 브랜치 `fix/0204_020-defect-prefix` 생성, 롤백 태그 `rollback/0204_020_20_p0_baseline`
- [x] `BUILD_S3` 기준선 — RAM 104,508 B(31.9%) · Flash 1,546,084 B(81.3%)
- [x] `UNIT` 기준선 — 10/10 PASS
- [x] 실기 확인 — 기기 펌웨어를 확인할 수 없어 기준선 펌웨어를 USB로 업로드(`--target upload`, 펌웨어만 — LittleFS 설정 유지). `FW_Ver_2.0.4`, SNTP 동기, 프로필 6개(상한)·예약 3개(기본)
- [x] `e2e_phase2.py --suite 020` 작성 — T-179~T-184, 시험마다 임시 프로필·예약을 만들고 끝나면 지움, docstring 첫 줄 `T-n: 제목`. `--only T-ID,…` 선택 실행 추가. 상한 도달 시 마지막 프로필 임시 차용·준비 실패 시 자체 복원
- [x] 범위 추가 W4(추가 응답 `id`) — 사용자 요청 2026-12-24, prd_design R04, 시험 T-185 추가
- [x] 현재 펌웨어에서 실행 → T-179~T-185 실패 재현 기록 — 결함 원인과 일치(§4 실행 기록). 시험 뒤 기기 원상 확인(임시 예약 삭제·프로필 6 복원·자동 쾌적 꺼짐)
- [x] 기존 회귀 기준선 — `e2e_phase2.py --suite base` 9/10(T-158a는 PIR 재실 감지 중이라 환경 요인 FAIL). `e2e_stage8_4.py`는 P5 최종에서
- [x] P1 전 영향도 조사(사용자 요청) → prd_design R05 §5.1(13항목), 결정 `DEC-020-20-04`·`05` 요청
- [x] 결정 `DEC-020-20-04` B · `05` B (사용자 2026-12-24) → P1 착수

### P1 — DS-01·DS-02
- [x] 승인 마커 생성(`approve_backend.py`, 11개 파일)
- [x] DS-01: 꺼짐 0분 진행(공용 람다), 자가 복구에서 휴식 단계 제외, 수동 프로그램 완료 시 `stopSession()`, 단계 미러 갱신 + 단계 전환 모니터 기록(`DEC-05` B)
- [x] DS-02: `stopSession()`·`onTriggerStop()`·`stopUserProfile()`에서 `useProfileMode = false` + 규칙 정지 때 세션 미러 종료(`DEC-04` B — `onTriggerStop()` 안에서 정리, 헤더 변경 없음)
- [x] `BUILD_S3`·`UNIT`·`DEVICE`(T-179·T-180) — §4
- [x] TEST_PLAN §5 카탈로그 T-179~T-185 반영 + CHANGELOG 1행(P0 시험 추가 뒤 `catalog` 검사 실패 해소)
- [x] **발견: 설정 저장 중 파일 비워짐(기존 결함)** → 결함 F1로 범위 추가(prd_design R06, 사용자 결정 2026-12-24: ①②③ + 배포 JSON 압축, ④ `BL-052`)
- [x] 승인 마커 갱신(12개 파일, `A40_Com_Utils_IO_0204.cpp` 추가)
- [x] DS-09: 저장 압축 JSON·쓰기 크기 검증·공간 부족 시 백업 양보(A40), 배포 JSON 압축·빈 폴더 제거(`pio_gzip_0204.py`)
- [x] 계약 문서 SPEC §3.1·§4.6, FLOW §11.1, BUDGET §8.5.1·§9 + CHANGELOG 1행(CBD v5.11) · 백로그 `BL-052`·`BL-053` 등록
- [x] `BUILD_S3`·`UNIT`·`E2E_DIST`·`DEVICE`(T-179·T-180, 저장 3회, 재부팅 유지) — §4. 시험 기기 FS 다시 올림(배포 기본값)

### P2 — DS-07 펌웨어
- [ ] `_schHold` 멤버·`armScheduleHold()`·구간 끝 계산·`releaseToSchedule()`
- [ ] 판정 9단계 쉼 조건, IDLE 자동 쾌적 쉼 조건
- [ ] AI `release_manual_to_schedule`·`POST /session/schedule-override` `false` → `releaseToSchedule()`
- [ ] `BUILD_S3`·`UNIT`·`DEVICE`(T-181·T-182)

### P3 — DS-03·DS-05 펌웨어
- [ ] `MAX_USER_PROFILES` 6 → 10, `MAX_PROFILES` 맞춤
- [ ] `_crudExtractTailId` 최솟값 인자, 프리셋 수정·삭제만 0 허용, 기본 프리셋 삭제 409
- [ ] DS-08: 추가 라우트 3개 성공 조건 `>= 0`, 응답 `id` = 실제 ID
- [ ] `BUILD_S3`(RAM 실측)·`DEVICE`(T-183·T-184·T-185)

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
| P0 | `BUILD_S3` | ✅ RAM 104,508 B(31.9%) · Flash 1,546,084 B(81.3%) | 2026-12-24 | `222f6d4` | 기준선 |
| P0 | `UNIT` | ✅ 10/10 PASS | 2026-12-24 | `222f6d4` | 기준선 |
| P0 | 업로드 | ✅ 기준선 펌웨어 `COM5` 업로드(해시 검증) | 2026-12-24 | `222f6d4` | 펌웨어만, LittleFS 유지 |
| P0 | `DEVICE` 재현 `--suite 020` | ❌(의도) PASS 3 · FAIL 13 — T-184a 순번 0 수정 400·T-184c 기본 프리셋 삭제 400(W1) · T-183a 6개에서 막힘(B12) · T-179a 1분 뒤 `profileRt`=(0, 꺼짐) 고착·출력 0·상태 PROFILE_RUN(B1) · T-180 완료 안 됨(B1·B15) · T-182b 확인 뒤 IDLE·이유 PROFILE_MODE·`profileMode` true(B3), 세션 미러 PLAYLIST 잔존(B9) · T-182c·d 돌아가기 무효(B3·B16) · T-181a IDLE·PROFILE_MODE(B3) · T-181b 정지 직후 자동 쾌적 프리셋 기동(B5) · T-181c 다음 예약 미실행(B3·B5). PASS: T-184b·T-183b·T-182a | 2026-12-24 | `222f6d4` + 시험 미커밋 | 로그 `tools/.tmp/0204_020_20_p0_suite020_baseline.log`. 첫 실행은 시험 코드 인코딩 오류로 중단 → 수정·프로필 6 복원 후 재실행 |
| P0 | `DEVICE` 재현 T-185 | ❌(의도) T-185a 응답 `id` 3 ≠ `schId` 4(W4) · T-185b 상한으로 추가 400 | 2026-12-24 | 동일 | — |
| P1 | `BUILD_S3` | ✅ RAM 104,508 B(+0) · Flash 1,546,480 B(+396) | 2026-12-24 | `7177e1c` + P1 미커밋 | — |
| P1 | `UNIT` | ✅ 10/10 (카탈로그 갱신 후) | 2026-12-24 | 동일 | — |
| P1 | `DEVICE` T-179·T-180 | ✅ 5/5 — 1→2(휴식)→3단계 진행, 휴식 중 출력 0·표시 2단계, 표시 3단계, 모니터 `stepChanges` ≥ 2, 완료 뒤 세션 종료·IDLE | 2026-12-24 | 동일 | 로그 `tools/.tmp/0204_020_20_p1_device.log` |
| P1 | 발견 — 설정 파일 비워짐 | ❌ P1 업로드 뒤 첫 부팅에서 `cfg_schedules_0204.json`이 0바이트(`EmptyInput`), `.bak`도 `schedules` 배열 없음 → 예약 3개 소실. 기본 예약 3개를 같은 ID로 다시 추가·저장 후 재부팅 확인(유지). 재부팅 때 이번엔 `cfg_userProfile_0204.json`이 0바이트 → `.bak`에서 복구(프로필 6이 시험 차용 상태 'T180'으로 남음). 원인 추정: LittleFS 여유 부족(사용 245,760 → 253,952 / 262,144 B) + 저장 함수가 실제 쓴 크기를 확인하지 않음(`A40_Com_Utils_IO_0204.cpp:195-201`, 0바이트만 검사). 기준선 펌웨어 시험(T-181·T-182·T-185 예약 추가·삭제)의 저장에서 생김 — P1 코드와 무관 | 2026-12-24 | 동일 | → F1 (R06) |
| P1 | F1 1차(크기 검증만) | ✅ `BUILD_S3` Flash 1,547,424 B · 펌웨어·FS 다시 올림 · T-179·T-180 5/5 · 재부팅 로드 오류 0 — 그러나 시리얼 `write verify failed (expect=8658 written=8654 free=0)`: 검증이 잘린 `.tmp`를 거절해 본 파일은 지켰지만 저장 자체가 실패(프로필 6 'T179' 잔존의 원인). FS를 새로 올린 직후에도 60/64블록 사용 | 2026-12-24 | 동일 | 로그 `tools/.tmp/0204_020_20_b17_device.log` |
| P1 | F1 최종 `BUILD_S3` | ✅ RAM 104,508 B(+0) · Flash 1,546,228 B(P1 대비 −252, pretty 직렬화 제거) | 2026-12-24 | 동일 | — |
| P1 | F1 `UNIT`·`E2E_DIST`·비밀키 | ✅ 10/10 · UI 28/28(`--dist`, 압축 JSON 로드) · `check_offline_secrets` 0건(`uploadfs` 뒤 복원 포함) | 2026-12-24 | 동일 | 배포 JSON 9종 26,752 → 15,139 B, 빈 폴더 2개 제거 |
| P1 | F1 `DEVICE` | ✅ FS 부팅 직후 245,760 B(이전 249,856) · 프로필 PUT 3회 `saveDirtyConfigs saved=1/1` · 이름 변경 → 재부팅 → 유지 확인 → 기본값 원복. 남은 경고 `bak→bak.old rename failed`(여유 4블록, 백업 한 세대) → `BL-052` | 2026-12-24 | 동일 | 예약 3개·프로필 6개 기본값 |
| P0 | `DEVICE` 기준선 `--suite base` | 9/10 — T-158a FAIL(PIR `motionActive` true 지속, 재실 감지 중이라 무재실 일시정지 불가 — 환경 요인) | 2026-12-24 | 동일 | 0204_019 최종 10/10 |

---

## 개정 이력

| 리비전 | 일자 | 내용 |
|---|---|---|
| R01 | 2026-12-24 | 최초 작성 — 승인된 prd_design `_20` R02 기준 P0~P5 체크리스트·게이트 |
