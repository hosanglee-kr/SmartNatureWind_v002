# 0204_020_30 엔진·데이터·API v002 — 진행 계획 및 체크리스트

| 항목 | 값 |
|---|---|
| 문서 ID / 파일 리비전 / 리비전 ID | `0204_020_32_plan_checklist` / `_01` / R05 |
| 최초 작성일 / 최종 수정일 | 2026-12-25 / 2026-12-25 |
| 상태 | 📝 작성 중 — ✅ 원칙 1(C++ 수정) 승인 · 🔍 STOP-2 대기(설계·계획 사용자 검토 중) |
| Refs 키 | `0204_020_30` (커밋 trailer `Refs` 값) |
| 근거 | [prd `_30`](0204_020_30_prd_01.md) R08(✅ STOP-1·STOP-3) · [design `_31`](0204_020_31_design_01.md) R06 · 목표 모델 [`_10_prd_03`](0204_020_10_prd_03.md) R20 |
| 트랙 | L |
| 브랜치 | `feat/0204_020-engine-v002` — `feat/0204_020`(`5cd01e5`)에서 분기. 마감 시 `feat/0204_020`에 `--no-ff` 병합 → `done/0204_020_30` → 브랜치 삭제(적용본 §P P-13) |
| 원칙 1 승인 | ✅ 사용자 2026-12-25("펌웨어 코드 수정은 승인") — 단, 착수는 STOP-2(설계 `_31`·본 계획 사용자 검토) 뒤. 편집 전 `python tools/approve_backend.py --purpose … --files …`로 마커를 만들고 마감 시 `--revoke` — C++ 대상: `fw/control/CT10_*`·`fw/config/C10_*`·`fw/web/W10_*`·`fw/storage/N10_*`·`fw/simul/{S10,S20,P10,M10}_*`·`fw/time/TM10_*`·`fw/wifi/WF10_*`·`fw/core/{A00,A20,A23,A30}_*`, 파티션 표 |
| 시험 기기 | ESP32-S3 Zero `192.168.123.107`, COM5 (PIR 센서 없음 — `BL-063`, C3 실기 없음) |
| 방법론 | [Agent SOP 적용본 `0204-R007-r12`](../Impl_method/0204_Impl_method_R007.md) |

범례: 📝 작성 중 · 📌 확정 · ⏳ 착수 대기 · 🔄 진행 · ✅ 구현 완료 · ⏸ 이연

> **이 문서의 원칙**(R05 효율화): 무엇을·어떻게는 설계 `_31`의 DS 절이 원천이다. 여기에는 **순서·완료 기준·게이트·기록**만 둔다. 항목의 `[DS-xx]`가 설계 절을 가리킨다. 단계마다 반복하는 마감 절차는 §1.2 '단계 마감 묶음'으로 한 번만 정의한다.

---

## §0. 진행 현황

> **재개 정보** — **현재 단계**: 문서(prd R08·design R06·plan R05, 목표 모델 R20) · **다음 작업**: 사용자의 설계 `_31`·계획 `_32` 검토 → 보완 → STOP-2 승인 → P0 · **마지막 검증 커밋**: `2ba0c74`(문서) · **미해결 이슈/블로커**: 없음(원칙 1 C++ 수정은 2026-12-25 승인). 커밋은 요청 시에만

| 단계 | 내용 | 설계(DS) | 완료 기준 | 기기 굽기 | 상태 | 커밋 |
|---|---|---|---|---|:-:|---|
| P0 | 기준선·롤백 태그·시험 뼈대·`DEVICE_V2`·**파티션 384 KB·PIR 기본값 꺼짐** | DS-01(뼈대)·04(기본값)·10(파티션)·17 | 기준선 기록, 새 파티션 `fs_total` 393,216 B, `e2e_v002.py --suite smoke` 통과 | **USB 전체 1회**(지우기 + 펌웨어 + 파일 시스템) | ⏳ | (자동) |
| P1 | ① 상태·판정·쉼(예약 외)·옛 장치 삭제 | DS-01~07·12(P1 경로) | `--suite p1` 통과, WCET 실측 | OTA | ⏳ | (자동) |
| P2 | ② 출력 경로·램프·섞기·미리 듣기·파형 | DS-08 | `--suite p2,smoke` 통과 | OTA | ⏳ | (자동) |
| P3 | ③ 설정 9파일·저장·가림·NVS 정리 | DS-09·10(NVS) | `--suite p3,smoke` 통과 | OTA + 파일 시스템 | ⏳ | (자동) |
| P4 | ④ 예약 v2 | DS-11 | `--suite all` 통과(중간 전체 회귀) | OTA | ⏳ | (자동) |
| P5 | ⑤ REST v002 나머지·WS 3채널·v001 정리·목업 서버 | DS-12·13 | `--suite p5,smoke` 통과, 목업에 `--suite p5 --base` 통과 | OTA | ⏳ | (자동) |
| P6 | ⑥ AI 도구 11·운전 기록 3파일·mDNS·LED | DS-14·15·16 | `--suite p6,smoke` 통과, 24시간 시험 시작 | OTA | ⏳ | (자동) |
| P7 | 최종 게이트·마감 동기화 | 전체 | full 게이트·NFR 판정·병합 | — | ⏳ | (자동) |

> 커밋 열은 `plan_sync`가 생성(수기 기입 금지). 조회: `git log --reverse --format='%h %s' --grep='^Refs: 0204_020_30$'`

---

## §1. 게이트

### §1.1 게이트 정의

| 게이트 ID | 명령 | 통과 기준 | 등급 | 적용 시점 | 예상 소요 |
|---|---|---|:-:|---|---|
| `BUILD_S3` | `pio run -e esp32-s3-zero -j 12` | exit 0, `firmware.bin`·RAM 기록 | quick | 코드 커밋마다 | 3~5분 |
| `BUILD_C3` | `pio run -e esp32-c3-zero -j 12` | exit 0, 앱 여유 ≥ 32 KB(NFR-03) | full | P7 1회(적용본 §P P-05) | 8~20분 |
| `UNIT` | `python src/v0204/tools/test_unit/run_unit_0204.py` | exit 0 | quick | 단계 마감 | 1~3분 |
| `STAGING` | `python src/v0204/tools/pio_gzip_0204.py --no-zip` | exit 0, 번들 예산 `strict` | quick | `fe/src` 변경 단계(P0·P3) | 1분 |
| `DIST_FRESH` | `STAGING` 후 `git diff --exit-code -- src/v0204/fe` | exit 0 | full | P0·P3·P7 | 1분 |
| `E2E_SRC` | `node src/v0204/tools/test_e2e/e2e_ui_browser_check_0204.cjs` | exit 0(옛 화면) | quick | P0·P3·P5·P7 | 2분 |
| `E2E_ONLINE` | `… --online` | exit 0 | full | P5·P7 | 2분 |
| `E2E_DIST` | `… --dist` | exit 0 | full | P7 | 2분 |
| `CONTRACTS` | `python src/v0204/tools/commit_contracts_0204.py --dry-run --strict` | exit 0 | quick | 문서 커밋마다 | 1분 |
| `DEVICE_V2` | `python src/v0204/tools/test_device/e2e_v002.py 192.168.123.107 --suite <묶음>` | 실패 0 | quick(실기) | 단계 마감 | `pN,smoke` 5~10분 · `all` 20~30분 |
| `LINKS` | `python src/v0204/tools/enhance_index_links_0204.py --verify` ; `python tools/md_links.py check --baseline tools/md_links_baseline.json` | 둘 다 exit 0 | full | 문서 커밋마다(빠름)·P7 | 1분 |
| `SYNC` | `python tools/sync-agent-configs.py --check` | exit 0 | full | P0·P7 | 수 초 |
| `LINT` | `python tools/plan_sync.py --lint-range feat/0204_020..HEAD` | 오류 0 | full | P7·병합 전 | 수 초 |
| `GRAPH` | `python tools/graphify_hook.py run` | exit 0, 변화는 `chore(graphify)` 분리 커밋 | — | **단계 마감 1회** | 1~2분 |

- `smoke`: 앞 단계의 핵심 시나리오만 고른 빠른 묶음(시작·끄기 기한·멈춤·재부팅 복원, P4부터 예약 시작·쉼, P3부터 저장 전 재부팅). 단계마다 누적 전체를 돌리지 않고 `pN,smoke`를 돌리며, 전체(`all`)는 P4(중간)와 P7에서만 돈다.

### §1.2 단계 마감 묶음 (P1~P6 공통)

1. **시험 먼저**: 그 단계 시험 묶음 `pN`을 `e2e_v002.py`에 써 둔다(구현 전 — 수용 기준을 코드로 고정).
2. **코드 커밋**(1~3개, 커밋마다 `BUILD_S3`): `feat(0204_020_30): …` · `Phase: Pk`.
3. **굽기·기기 시험**: OTA(P3은 파일 시스템도) → `DEVICE_V2 --suite pN,smoke`. 실패하면 고치고 2로.
4. **문서 커밋**(1개): 그 단계의 계약 문서 절(설계 DS-17 표) + README 모듈↔파일 지도 + CHANGELOG 1행 → `CONTRACTS`·`LINKS`·`UNIT`.
5. **기록**: §3에 게이트 결과(빌드 크기·RAM·시험 결과·실측값), §0 재개 정보 갱신(체크리스트 갱신은 리비전을 올리지 않는다).
6. **그래프**: `GRAPH` → `chore(graphify)` 커밋(`Refs: none`).
7. 커밋은 사용자 요청 시에만 한다(`commit_policy: on-request`). 요청이 없으면 단계 결과를 보고하고 기다린다.

### §1.3 STOP-3 조건 (진행 중 멈추고 묻는 경우)

| 조건 | 시점 |
|---|---|
| C3 앱 여유 추정이 32 KB 아래(S3 크기 + 159,744 B 추정) | 코드 커밋마다 `BUILD_S3` 결과로 |
| mDNS를 더했을 때 C3 추정 여유 32 KB 미만 또는 `heap_free` 100 KB 이하 | P6 첫 작업 |
| 설계·목표 모델과 다르게 해야 할 것이 나옴 | 언제든 |
| 요청 WCET가 BUDGET 한도(< 10 ms)를 넘음 | P1·P5 실측 |

---

## §2. 단계별 체크리스트

### P0 — 기준선 · 시험 뼈대 · 파티션 [DS-01·04·10·17]
- [ ] STOP-2 승인 기록(prd·design·plan 상태) — 원칙 1 승인 범위는 2026-12-25 기록됨
- [ ] 태그 `rollback/0204_020_30_p0_baseline`(지금 HEAD — 코드는 `feat/0204_020`과 같고 옛 파티션)
- [ ] 기준선(옛 파티션에서): `BUILD_S3` 크기·RAM, 실기 `/diag`(`heap_free`·LittleFS 블록), v001 `e2e_stage8_4.py`·`e2e_phase2.py --suite 020`(옮길 시나리오의 마지막 v001 결과) → §3
- [ ] `e2e_v002.py` 뼈대 + `smoke` 묶음 골격 [DS-01]
- [ ] 적용본 §5.2 `DEVICE_V2`(r13), `AGENTS.md`·`.agents/rules/impl_method.md` 인용 리비전
- [ ] 파티션 표(`app` `0x1C0000`·`spiffs` `0x60000`) [DS-10], PIR 기본값 `false`(`A23_Com_ResetCfg_0204.h`·`fe/src/json/cfg_system_0204.json`) [DS-04] → `BUILD_S3` → `STAGING`·`DIST_FRESH`·`E2E_SRC`
- [ ] USB 전체 굽기: `pio run -e esp32-s3-zero -t erase` → `upload` → `uploadfs`(중단 시 `git checkout -- src/v0204/fe/dist/json/`·`check_offline_secrets_0204.py --staged`) → `/diag` `fs_total` 393,216 B 확인, 옛 화면으로 기본 동작 확인
- [ ] 문서 커밋: SPEC §2·§4(PIR 기본값)·BUDGET §9 + `AGENTS.md` §1 파티션 행 + CHANGELOG → `CONTRACTS`·`SYNC`·`LINKS`
- [ ] `GRAPH`, §3 기록, 커밋(요청 시)

### P1 — 상태·판정·쉼(예약 외) [DS-01~07·12]
- [ ] 시험 묶음 `p1`(설계 §3 DS-01~07 행 + R04·R05 추가 항목 중 p1)
- [ ] 커밋 ① 새 구조: 자료형·느낌 배율·S20 인자·`programs`·`auto` 섹션(내장 기본값)·운전 상태·`_decide`(1~4)·요청 메서드·`recent` 규칙·v002 공통 틀·P1 경로(설계 DS-12 표 'P1')·임시 출력 → `BUILD_S3` → OTA → `smoke`의 시작·끄기만 먼저 확인(조기 피드백)
- [ ] 커밋 ② 옛 장치·옛 경로 삭제(설계 DS-03 삭제 표, `routeControl` 람다 보존)·세션 구조를 쓰던 AI·상태 경로·`prepareRestart` → `BUILD_S3`, 크기 기록
- [ ] 커밋 ③ 조건 세트·쾌적 판단·센서 유효성·PIR 읽기·프로그램 진행·우선순위·NVS `run`·`recent`·`alive`·부팅 복원·`reloadAll` 정리·시각 직접 설정·주입 경로 → `BUILD_S3`
- [ ] 마감 묶음(§1.2): `--suite p1,smoke`, 요청 WCET·tick 실측(NFR-13), 문서 STATE §2·FLOW §1·§2·API v002(상태·운전·조건·자동·주입·시각)·CONTRACT §2·§5 확인·BUDGET §2

### P2 — 출력 경로 [DS-08]
- [ ] 시험 묶음 `p2`
- [ ] 커밋: S10 `step(dt)` 분리 → P10 램프·단일 출력·곡선 → 2초 섞기 → 미리 듣기·파형 → `/simulation`·`/motion` 삭제 → `BUILD_S3`
- [ ] 마감 묶음: `--suite p2,smoke`, 파형 계산 시간·힙, 문서 SPEC 제어 규칙·API(미리 듣기·파형)·BUDGET §3

### P3 — 설정·저장·NVS [DS-09·10]
- [ ] 시험 묶음 `p3`(기본값 비교 `check_default_cfg_0204.py` 포함)
- [ ] 커밋 ① 섹션 9개·경로표·C10 묶음·검증 400·`version` 판정·섹션 사본 교체(해제 칸 9)·칩별 금지 핀 → `BUILD_S3`
- [ ] 커밋 ② 저장 일원화·CRC·revert·`/config/*`(chunked·7섹션·import 24 KB)·가림·바람·프로그램·즐겨찾기·조건·자동 경로·NVS 옛 13키 삭제 → `BUILD_S3`
- [ ] 커밋 ③ 출하 기본 파일 9종·`json_legacy`·`A23` 기본값·`pio_gzip`·`mock_api`(옛 경로) → `STAGING`·`DIST_FRESH`·`E2E_SRC`
- [ ] 마감 묶음: OTA + `uploadfs` → `--suite p3,smoke`, `GET /config` 중 `heap_free` 최저값, 문서 SPEC §4·API·BUDGET §9

### P4 — 예약 v2 [DS-11]
- [ ] 시험 묶음 `p4` + `rules_v002.py`(겹침·제안·쾌적 판단 기대값, `run_unit` 등록) + 단위 `20` 시나리오(T-179~T-185) v002 이전
- [ ] 커밋 ① 예약 자료형·id 칸·`sch_en`·겹침·제안·출하 기본 3개·예약 경로·v001 `/schedules` 삭제 → `BUILD_S3`
- [ ] 커밋 ② 판정 5순위·시각/조건부·바탕 예약·쉼 규칙·`followSchedule`·`holdSchedule`·`detachRun`·`windowBound`·쉼 복원 → `BUILD_S3`
- [ ] 마감 묶음: **`--suite all`**(중간 전체 회귀), 문서 STATE(쉼·지켜보기)·SPEC §4·API

### P5 — REST v002 나머지·WS·정리 [DS-12·13]
- [ ] 시험 묶음 `p5`(경로마다 정상·범위 밖, WS 1초)
- [ ] 커밋 ① 상태 문구 값·`restartRequired`·남은 경로(핸들러 본체 공유)·WS 3채널 → `BUILD_S3`
- [ ] 커밋 ② 남은 v001 운전·설정·모니터 경로·WS metrics/summary 삭제(시스템 v001 경로 유지) → `BUILD_S3`
- [ ] 커밋 ③ Python 목업 서버 v002·`check_mock_reset` → `E2E_SRC`·`E2E_ONLINE`
- [ ] 마감 묶음: `--suite p5,smoke`, 목업 `--suite p5 --base`, 큰 응답 처리 시간, 경로 수 71·54 대조, 문서 API(나머지·WS·봉투·v001 정리 표)·BUDGET §3

### P6 — AI·운전 기록·mDNS·LED [DS-14·15·16]
- [ ] **먼저** mDNS만 더한 빌드로 크기·힙 측정 → §1.3 확인
- [ ] 시험 묶음 `p6`
- [ ] 커밋 ① AI 도구 11·디스패치 표·AI v002 경로 → `BUILD_S3`
- [ ] 커밋 ② 운전 기록 3파일·`mon_head`·기록 경로·옛 5파일 삭제 → `BUILD_S3`
- [ ] 커밋 ③ mDNS·LED 장면 → `BUILD_S3`
- [ ] 마감 묶음: `--suite p6,smoke`, 문서 SPEC(기록·mDNS·LED)·API(기록·AI)·BUDGET §9
- [ ] **24시간 시험 시작**(REQ-19 건수·NFR-06 쓰기 횟수·NFR-05 사용률) — P7 작업과 겹쳐 돌리고 P7에서 판정
- [ ] TEST_MANUAL 절 작성: mDNS 접속·LED 색·전원 차단 31분·OTA 뒤 이어 가기·실센서 PIR(`BL-063`)

### P7 — 최종 게이트·마감
- [ ] full 게이트: `BUILD_C3`·`E2E_DIST`·`E2E_ONLINE`·`DIST_FRESH`·`LINKS`·`SYNC`·`LINT`·`DEVICE_V2 --suite all`
- [ ] 24시간 시험 판정 + NFR 판정표(NFR-01 WAN 차단 `all` · 03 · 04(C3 실기 없음 → 정적 RAM만, 실기 `heap_free`는 '판정 보류') · 05 · 06 · 07 · 08 · 09 · 10 · 12 · 13) → §3
- [ ] 추적 커버리지(REQ-01~24·31~36 → DS → 시험), 계약 정합(경로 수·NVS 키·파티션 값), `test_catalog.py --write`
- [ ] `plan_sync` §0 커밋 열, 백로그(`BL-052`·`BL-060`·`BL-061` 해소, `BL-020`·`BL-031` 흡수 완료), 진행 현황 `30` 행 ✅
- [ ] `feat/0204_020`에 `--no-ff` 병합 → `done/0204_020_30` → 푸시 → 브랜치 삭제(P-13)

---

## §3. 게이트 기록표

| 시점 | 게이트 ID | 실측 결과 | 실행 일시 | 커밋 | 비고 |
|---|---|---|---|---|---|
| P0 기준선 | `BUILD_S3` | | | | 옛 파티션 |
| P0 기준선 | 실기 `/diag` | | | | heap_free·LittleFS 블록 |
| P0 기준선 | v001 `e2e_stage8_4`·`e2e_phase2 --suite 020` | | | | 마지막 v001 결과 |
| P0 | 새 파티션 `/diag` | | | | `fs_total`·블록 |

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
| R05 | 2026-12-25 | 진행 계획 효율화 | ① 설계 중복 제거 — 항목은 `[DS-xx]` 참조, 단계마다 완료 기준·굽기 방식 열 ② '단계 마감 묶음'(시험 먼저 → 코드 커밋 → 기기 시험 → 문서 커밋 → 기록 → 그래프) 한 번 정의, 그래프는 단계 마감 1회 ③ 기기 시험 `pN,smoke`(누적 전체는 P4·P7만) ④ 파티션·PIR 기본값을 P0으로 — USB 전체 굽기 2 → 1(prd R08·design R06) ⑤ P1 커밋 ① 뒤 조기 확인 ⑥ 24시간 시험을 P6 끝에 시작해 P7과 겹침 ⑦ STOP-3 조건 표 ⑧ P0 v001 기준선은 옮길 시나리오(`--suite 020`)·`stage8_4`만 ⑨ 목표 모델 R20 반영(확인 대기 문구 삭제) |
| R04 | 2026-12-25 | 설계 R04·prd R06 반영 | P1에 섹션 자료형·시험용 경로·PIR 기본값 `false`(+`STAGING`·`DIST_FRESH`·`uploadfs`)·`prepareRestart`·우선순위·복원 보완, P2 S10 `step` 분리, P3 섹션 사본 교체·칩별 금지 핀·chunked·import 24 KB·빠진 시험, P4 쉼·구간 끝 규칙·해제 기준·`rules_v002.py`, P6 `mon_head`, P7 NFR 판정 보완, 목표 모델 개정 확인 2건 |
| R03 | 2026-12-25 | 설계 R03·prd R05 반영 | P1 안전 줄(얼림)·시각 NTP 우선, P4 쉼 규칙·시각 무효 '매일'·시각 예약 ⓓ, P5 상태 문구 값·`restartRequired`, 브라우저 목업 제외(단위 `40`), P6 LED 센서 오류 |
| R02 | 2026-12-25 | 설계 R02 반영 | P1 커밋①(느낌 배율·S20 인자·임시 출력)·②(`routeControl` 람다 보존·AI·상태 경로·안전 줄)·③(복원 저장 형식), P3 기본값 비교는 기기 시험·`GET /config` 7섹션 스트림, P4 예약 id 칸 번호, P5 핸들러 공유·큰 응답 WCET·브라우저 목업 제안 |
| R01 | 2026-12-25 | 최초 작성 | prd R04·design R01 기준 P0~P7 체크리스트, 게이트 14종(`DEVICE_V2` 신설 예정), P1 세 커밋 분할, P3 파티션 롤백 태그 |
