# 0204_020_30 엔진·데이터·API v002 — 진행 계획 및 체크리스트

| 항목 | 값 |
|---|---|
| 문서 ID / 파일 리비전 / 리비전 ID | `0204_020_32_plan_checklist` / `_01` / R01 |
| 최초 작성일 / 최종 수정일 | 2026-12-25 / 2026-12-25 |
| 상태 | 📝 작성 중 — 🔍 STOP-2 승인 대기 |
| Refs 키 | `0204_020_30` (커밋 trailer `Refs` 값) |
| 근거 | [prd `_30`](0204_020_30_prd_01.md) R04(✅ STOP-1·STOP-3) · [design `_31`](0204_020_31_design_01.md) R01 |
| 트랙 | L |
| 브랜치 | `feat/0204_020-engine-v002` — `feat/0204_020`(`5cd01e5`)에서 분기. 마감 시 `feat/0204_020`에 `--no-ff` 병합 → `done/0204_020_30` → 브랜치 삭제(적용본 §P P-13) |
| 원칙 1 승인 | STOP-2에서 함께 받는다 — C++ 대상: `fw/control/CT10_*`·`fw/config/C10_*`·`fw/web/W10_*`·`fw/storage/N10_*`·`fw/simul/{S10,S20,P10,M10}_*`·`fw/time/TM10_*`·`fw/wifi/WF10_*`·`fw/core/{A00,A20,A23,A30}_*`, 파티션 표 |
| 시험 기기 | ESP32-S3 Zero `192.168.123.107`, COM5 (PIR 센서 없음 — `BL-063`) |
| 방법론 | [Agent SOP 적용본 `0204-R007-r12`](../Impl_method/0204_Impl_method_R007.md) |

범례: 📝 작성 중 · 📌 확정 · ⏳ 착수 대기 · 🔄 진행 · ✅ 구현 완료 · ⏸ 이연

---

## §0. 진행 현황

> **재개 정보** — **현재 단계**: 문서(prd R04 ✅ STOP-1·STOP-3, design R01·plan R01 작성) · **다음 작업**: STOP-2 승인 → P0(롤백 태그·기준선 측정·`e2e_v002.py` 뼈대·적용본 §5.2 `DEVICE_V2`) · **마지막 검증 커밋**: — (문서 미커밋) · **미해결 이슈/블로커**: 없음. 커밋은 요청 시에만

| 단계 | 내용 | 설계(DS) | 상태 | 커밋 |
|---|---|---|:-:|---|
| P0 | 롤백 기준점 + 기준선 측정 + v002 시험 뼈대 + `DEVICE_V2` 게이트 | DS-01(뼈대)·DS-17 | ⏳ | (자동) |
| P1 | ① 상태·판정·쉼(예약 외) — 자료형·판정 5줄(1~4)·옛 장치 삭제·조건 세트·쾌적 판단·PIR·프로그램·부팅 복원·시각 직접 설정·주입 경로 | DS-01~07·12(일부)·17 | ⏳ | (자동) |
| P2 | ② 출력 경로·램프·섞기·미리 듣기·파형 | DS-08·17 | ⏳ | (자동) |
| P3 | ③ 설정 9파일·저장 방식·가림·NVS 정리·파티션 384 KB | DS-09·10·17 | ⏳ | (자동) |
| P4 | ④ 예약 v2 — 겹침·바탕 예약·판정 5순위·쉼·지켜보기·`sch_en` | DS-11·17 | ⏳ | (자동) |
| P5 | ⑤ REST v002 나머지·WS 3채널·v001 정리·v002 목업 | DS-12·13·17 | ⏳ | (자동) |
| P6 | ⑥ AI 도구 11·운전 기록 3파일·mDNS·LED | DS-14·15·16·17 | ⏳ | (자동) |
| P7 | 최종 게이트 + 마감 동기화 | 전체 | ⏳ | (자동) |

> 커밋 열은 `plan_sync`가 생성(수기 기입 금지). 조회: `git log --reverse --format='%h %s' --grep='^Refs: 0204_020_30$'`

---

## §1. 게이트

| 게이트 ID | 명령 | 통과 기준 | 등급 | 적용 시점 | 예상 소요 |
|---|---|---|:-:|---|---|
| `BUILD_S3` | `pio run -e esp32-s3-zero -j 12` | exit 0, `firmware.bin`·RAM을 §3에 기록 | quick | P0·P1~P6 각 커밋·P7 | 3~5분 |
| `BUILD_C3` | `pio run -e esp32-c3-zero -j 12` | exit 0, 앱 여유 ≥ 32 KB(NFR-03) | full | P7 1회 | 8~20분 |
| `UNIT` | `python src/v0204/tools/test_unit/run_unit_0204.py` | exit 0 | quick | 각 단계 | 1~3분 |
| `STAGING` | `python src/v0204/tools/pio_gzip_0204.py --no-zip` | exit 0, 번들 예산 `strict` | quick | 설정 원본·목업 변경 시(P3·P5) | 1분 |
| `DIST_FRESH` | `STAGING` 후 `git diff --exit-code -- src/v0204/fe` | exit 0 | full | P3·P5·P7 | 1분 |
| `E2E_SRC` | `node src/v0204/tools/test_e2e/e2e_ui_browser_check_0204.cjs` | exit 0 (옛 화면 — `json_legacy` 데이터) | quick | P3·P5·P7 | 2분 |
| `E2E_ONLINE` | `… --online` | exit 0 | full | P5·P7 | 2분 |
| `E2E_DIST` | `… --dist` | exit 0 | full | P7 | 2분 |
| `CONTRACTS` | `python src/v0204/tools/commit_contracts_0204.py --dry-run --strict` | exit 0 | quick | 계약 문서 변경 커밋마다 | 1분 |
| `DEVICE_V2` | `python src/v0204/tools/test_device/e2e_v002.py 192.168.123.107 --suite pN` | 실패 0 | quick(실기) | P1~P6 끝, P7 `--suite all` | 5~20분(24시간 항목 별도) |
| `LINKS` | `python src/v0204/tools/enhance_index_links_0204.py --verify` ; `python tools/md_links.py check --baseline tools/md_links_baseline.json` | 둘 다 exit 0 | full | P7(문서 변경 단계는 수시) | 1분 |
| `SYNC` | `python tools/sync-agent-configs.py --check` | exit 0 | full | P0·P3·P7 | 수 초 |
| `LINT` | `python tools/plan_sync.py --lint-range feat/0204_020..HEAD` | 오류 0 | full | P7·병합 전 | 수 초 |
| `GRAPH` | `python tools/graphify_hook.py run` | exit 0, 변화는 `chore(graphify)` 분리 커밋 | — | 코드·문서 변경 커밋마다 | 1~2분 |

---

## §2. 단계별 체크리스트

### P0 — 롤백 기준점 · 기준선 · 시험 뼈대
- [ ] STOP-2 승인 기록(prd·design·plan 상태, 원칙 1 승인 범위)
- [ ] 태그 `rollback/0204_020_30_p0_baseline`
- [ ] 기준선 측정: `BUILD_S3`(S3 `firmware.bin`·RAM), C3는 빌드하지 않고 추정치(S3 대비 +159,744 B, 목표 모델 DEC-020-10-23 — `BUILD_C3`는 P7 1회만, 적용본 §P P-05), 실기 `/diag`(`heap_free`·LittleFS 사용 블록), 현행 `e2e_phase2.py --suite all`·`e2e_stage8_4.py` 결과(마지막 v001 기준선)
- [ ] `tools/test_device/e2e_v002.py` 뼈대(헬퍼·봉투 해석·`--suite`·`--base`·`assert_masked`, 머리 주석)
- [ ] 적용본 §5.2에 `DEVICE_V2` 추가 → 적용본 r13, `AGENTS.md`·`.agents/rules/impl_method.md` 인용 리비전 → `sync-agent-configs` → `SYNC`
- [ ] `UNIT`·`LINKS`·`GRAPH`, 커밋(요청 시)

### P1 — 상태·판정·쉼(예약 외) [DS-01~07, DS-12 일부]
- [ ] **커밋 ①** 자료형·판정·운전 경로: `A20_Const_Run_0204.h`(spec), CT10 운전 상태 `_rs`, `_decide()`(1~4순위), 요청 메서드(`startRun`·`patchRun`·`pauseRun`·`resumeRun`·`stopRun`), `_endRun`, v002 공통 틀(`W10_Web_V2Util`)·`GET /state`·운전 5경로 — `BUILD_S3`
- [ ] **커밋 ②** 옛 장치·옛 경로 삭제: 상태기계 7상태·정지 래치·프로필 모드(Mode.cpp)·override(Ovr.cpp)·규칙 평가·자동 쾌적 4장치·세션 이중 상태·옛 예약 실행 + 붙은 v001 경로(세션·override·모드·ack·타이머·프로필 시작·자동 쾌적)·AI 옛 도구(get_status·stop_run만 임시 유지) — `BUILD_S3`, 크기 기록
- [ ] **커밋 ③** 조건 세트(`_evalConditions`)·쾌적 판단(`CL_CT10_Judge`)·센서 유효성·PIR GPIO 읽기(`hw.pir.enabled` 거짓이면 판정 안 함)·프로그램 진행(`_tickProgram`, 메모리 시험용 `GET·POST /programs`)·NVS `run`·`recent`·`alive`·부팅 복원(리셋 원인별·30분 규칙)·`reloadAll`의 `resetRuntime` 제거·`TM10::setManualTime`·`nowEpoch`·`POST /device/time`·주입 4경로 — `BUILD_S3`
- [ ] 계약: STATE §2·FLOW §1·§2·API v002 절(상태·운전·주입·시각)·CONTRACT §2·§5 확인·BUDGET §2 + CHANGELOG — `CONTRACTS`
- [ ] README 모듈↔파일 지도, 새 파일 머리 주석 — `UNIT`
- [ ] OTA 굽기 → `DEVICE_V2 --suite p1`(시작·바꾸기·멈춤·끄기 기한·프로그램·조건·판단·PIR 꺼짐/켬+주입·재부팅 복원·시각) 통과
- [ ] 요청 WCET·tick 시간 실측(NFR-13) → BUDGET §2
- [ ] §3 기록, `GRAPH`, 커밋(요청 시)

### P2 — 출력 경로·램프·섞기·미리 듣기 [DS-08]
- [ ] P10 `setTarget`·`tickRamp`(15%p/s, 0은 즉시, 시동값), `setDutyPercent` 직접 호출을 `tickRamp` 하나로
- [ ] 곡선: 0보다 큰 출력 ≥ `startPercentMin`, STEADY도 곡선, 세기 범위는 기기 한계 안
- [ ] S10 `computeFanPercent()`, S20 override 치환 삭제, `applyResolvedWind` 2초 섞기(위상 초기화·돌풍 리셋 삭제, 같은 값이면 건너뜀)
- [ ] `/simulation`·`/motion` v001 경로와 `patchFromJson` 삭제
- [ ] `startPreview`·`POST /run/preview`·`GET /winds/{code}/wave`
- [ ] 계약: SPEC 제어 규칙·API·BUDGET §3 + CHANGELOG — `CONTRACTS`
- [ ] `BUILD_S3` → `DEVICE_V2 --suite p2`(램프 6.7초 이상·정지 즉시 0·바람 변경 1초 변화 ≤ 15%p·미리 듣기 전후 동일)
- [ ] §3 기록, `GRAPH`, 커밋(요청 시)

### P3 — 설정 9파일·저장·가림·NVS·파티션 [DS-09·10]
- [ ] 태그 `rollback/0204_020_30_p3_partition`(파티션 변경 전)
- [ ] 섹션 9개(`wind`·`programs`·`favorites`·`auto` 신설, `motion`·`userProfiles`·`windDict` 삭제), 경로표·`_loadCfgJsonFile`·`10_cfg_jsonFile.json`
- [ ] C10 파일 묶음(Wind·Prog·Fav·Auto), 검증 400(`C10_validate*`), `version` 2 판정·내장 기본값
- [ ] 저장 일원화(v002 쓰기 = 검증 → 메모리 → dirty), CRC 비교, `revertDirty`, `GET /config/dirty`·`save`·`revert`·`GET /config`(가림 + `sch_en` 합침 — `sch_en`은 P4)·`import`
- [ ] 비밀값 가림(`toJson_System`·`toJson_Wifi` `mask`, `"***"`·`""` 유지, `PUT /device/keys {clear}`)
- [ ] 바람·프로그램·즐겨찾기·조건·자동 경로(쓰는 곳 있으면 409, 즐겨찾기 12 상한)
- [ ] 출하 기본 파일 9종(`fe/src/json/`), 옛 3파일 → `fe/src/json_legacy/`, `A23_Com_ResetCfg` 새 기본값, `tools/check_default_cfg_0204.py`(→ `run_unit`), `CFG_DEFAULT_FILE_EXISTS` 죽은 코드 삭제
- [ ] `pio_gzip_0204.py`(9파일 배포·옛 3파일은 옛 목업 주입만)·`mock_api_0204.py`(옛 경로 → `json_legacy`) — `STAGING`·`DIST_FRESH`·`E2E_SRC`
- [ ] NVS: 옛 13키 1회 삭제, 묶음 5초, 옛 API 삭제, 공장 초기화가 `run`·`recent`·`alive`·`sch_en` 지움
- [ ] 파티션 표 변경(`app` `0x1C0000`·`spiffs` `0x60000`), `/diag` `fs_total`·`fs_used`·`fs_blocks_used`
- [ ] 시험 기기 USB 전체 지우기 → `upload` → `uploadfs`(중단 시 `git checkout -- src/v0204/fe/dist/json/`, `check_offline_secrets_0204.py --staged`)
- [ ] 계약: SPEC §2·§4·API·BUDGET §9 + CHANGELOG, `AGENTS.md` §1 파티션 행 → `SYNC` — `CONTRACTS`
- [ ] `BUILD_S3` → `DEVICE_V2 --suite p3`(공장 초기화 기본값·저장 전 재부팅·CRC·revert·가림·import/export·`fs_total`·백업 2세대·옛 NVS 키 없음)
- [ ] §3 기록, `GRAPH`, 커밋(요청 시)

### P4 — 예약 v2 [DS-11]
- [ ] 예약 자료형 v2·`cfg_schedules` v2 출하 기본 3개(10~19 더우면 켜기 꺼짐·19~23 저녁·23~07 수면)
- [ ] 겹침 `C10_schOverlap`·제안·바탕 예약 예외·켤 때 검사, `tools/test_device/sched_rules_v002.py`
- [ ] `CT10_Ctl_Sched_0204.cpp`: 지금 걸린 예약(일반 ≤ 1 + 바탕 ≤ 1), 시각 예약 시작·`REPLACED`·`WINDOW_END`, 조건부 켜기 지켜보기·`COND_CLEAR`, 시각 무효 시 바탕 예약만
- [ ] 쉼 `hold[8]`(거는 경우·길이·`holdMin`·`"window"`), `followSchedule`·`holdSchedule`·`detachRun`, `windowBound`·`windowEndSoon`
- [ ] NVS `sch_en`(바로 저장·5초 묶음, 없으면 파일 기본값), `GET /config`에 합침, 부팅 복원에 `hold`
- [ ] 예약 경로·운전 예약 경로(`follow-schedule`·`hold`·`detach`), v001 `/schedules` 삭제
- [ ] 단위 `20` 시나리오(T-179~T-185) v002로 다시 쓰기(새 T-ID)
- [ ] 계약: STATE(쉼·지켜보기)·SPEC §4·API + CHANGELOG — `CONTRACTS`
- [ ] `BUILD_S3` → `DEVICE_V2 --suite p4`(겹침 표·맞닿음·자정 넘김·바탕 교대·시각 예약·조건부 켜기(시험값 1분)·끈 뒤 `hold.until`·시각 무효·이전 시나리오)
- [ ] §3 기록, `GRAPH`, 커밋(요청 시)

### P5 — REST v002 나머지·WS 3채널·v001 정리·목업 [DS-12·13]
- [ ] 남은 v002 경로(기기 관리·하드웨어·공통·`GET /chart`), 경로 수 71(메서드)·54(URL) 확인
- [ ] WS `/ws/state`(state·metrics·summary 통합)·`/ws/chart`·`/ws/log`, `markDirty` 정리
- [ ] 남은 v001 운전·설정·모니터 경로와 WS metrics/summary 삭제 — 시스템 v001 경로(펌웨어·파일·Wi-Fi·재부팅·공장 초기화·시각·version·menu·diag·logs)는 유지
- [ ] Python 목업 v002(`mock_api_0204.py`), 브라우저 `998.offline_v002_0204.js`(URL 단위), `pio_gzip` 주입, `check_mock_reset_0204.py` — `STAGING`·`DIST_FRESH`·`E2E_SRC`·`E2E_ONLINE`
- [ ] 계약: API(나머지·WS·봉투·v001 정리 표)·BUDGET §3 + CHANGELOG — `CONTRACTS`
- [ ] `BUILD_S3` → `DEVICE_V2 --suite p5`(경로마다 정상·범위 밖, WS 1초 알림), 목업에 `--suite p5 --base`
- [ ] §3 기록, `GRAPH`, 커밋(요청 시)

### P6 — AI 도구·운전 기록·mDNS·LED [DS-14·15·16]
- [ ] **먼저** mDNS 크기·힙 측정(빈 추가 빌드) → §3 기록, C3 추정 여유 32 KB 미만이면 STOP-3
- [ ] AI 디스패치 표·도구 11·편집 도구 dirty·프롬프트 상태 요약, AI v002 경로
- [ ] 운전 기록 3파일(구조체·머리 32 B·부팅 훑기·집계·묶어 쓰기·이벤트·시각 무효 레코드 고침), 옛 5파일 삭제, `GET /history`·`events`·`export`
- [ ] mDNS(`snw-xxxx.local`), LED `setScene`·우선순위·`ledOff`
- [ ] 계약: SPEC(기록·mDNS·LED)·API(기록·AI)·BUDGET §9 + CHANGELOG — `CONTRACTS`
- [ ] `BUILD_S3` → `DEVICE_V2 --suite p6`(AI 도구·위험 명령·기록 짧은 확인), 24시간 기록·NVS/기록 쓰기 횟수 별도 실행(NFR-06·REQ-19)
- [ ] TEST_MANUAL: mDNS 접속·LED 색·전원 차단 31분 복원·실센서 PIR(`BL-063`, 센서 연결 뒤)
- [ ] §3 기록, `GRAPH`, 커밋(요청 시)

### P7 — 최종 게이트 + 마감 동기화
- [ ] full 게이트: `BUILD_C3`(앱 여유 ≥ 32 KB)·`E2E_DIST`·`E2E_ONLINE`·`DIST_FRESH`·`LINKS`·`SYNC`·`LINT`·`DEVICE_V2 --suite all`
- [ ] NFR 판정표(NFR-01·03·04·05·06·07·08·09·10·12·13) §3에 기록
- [ ] 추적 커버리지: REQ-01~24·31~36 → DS → 게이트(§2 표 대조)
- [ ] 계약 정합: v002 경로 수·NVS 키·파티션 값이 문서와 코드에서 같다, TEST_PLAN `test_catalog.py --write`
- [ ] `plan_sync`로 §0 커밋 열 생성
- [ ] 백로그: `BL-052`·`BL-060`·`BL-061` 해소 이력으로, `BL-020`·`BL-031` 흡수 완료 기록, 후속 등록(있으면)
- [ ] 진행 현황 020 `30` 행 ✅, 다음 단위 `40` 안내
- [ ] `feat/0204_020`에 `--no-ff` 병합 → `done/0204_020_30` → 푸시 → 작업 브랜치 삭제(P-13)

---

## §3. 게이트 기록표

| 시점 | 게이트 ID | 실측 결과 | 실행 일시 | 커밋 | 비고 |
|---|---|---|---|---|---|
| P0 기준선 | `BUILD_S3` | | | | |
| P0 기준선 | 실기 `/diag` | | | | heap_free·LittleFS 블록 |

---

## 부록. 후속 과제

> 상세·상태는 백로그 파일이 원천. 여기에는 ID만 기록한다.

| BL ID | 요약 | 이관 그룹 |
|---|---|---|
| `BL-062` | 기기 API 키 인증 켜기와 비밀값 경로 정리 | 020 후속 |
| `BL-063` | PIR 센서 실기 확인(센서 연결 뒤) | 020 후속 |

---

## 개정 이력

| 리비전 | 날짜 | 변경 범위 | 내용 |
|---|---|---|---|
| R01 | 2026-12-25 | 최초 작성 | prd R04·design R01 기준 P0~P7 체크리스트, 게이트 14종(`DEVICE_V2` 신설 예정), P1 세 커밋 분할, P3 파티션 롤백 태그 |
