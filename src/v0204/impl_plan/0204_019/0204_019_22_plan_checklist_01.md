# 4MB OTA 파티션 단일화 및 SSOT·예산 정합화 — 진행 계획 및 체크리스트

| 항목 | 값 |
|---|---|
| 문서 ID / 파일 리비전 / 리비전 ID | `0204_019_22_plan_checklist` / `_01` / R07 |
| 최초 작성일 / 최종 수정일 | 2026-12-22 / 2026-12-22 |
| 상태 | ✅ 완료 (2026-12-22, `done/0204_019_20` 태그 · `feat/0203_014` 반영) |
| 근거 | [0204_019_20_prd_03.md](0204_019_20_prd_03.md) R02 · [0204_019_21_design_01.md](0204_019_21_design_01.md) R02 |
| 방법론 | [Agent SOP 적용본 `0204-R007-r06`](../Impl_method/0204_Impl_method_R007.md) |

범례: 📝 작성 중 · 📌 확정 · ⏳ 착수 대기 · 🔄 진행 · ✅ 구현 완료 · ⏸ 이연

---

## §0. 진행 현황

> **재개 정보** — **작업 단위 `2x` 완료(2026-12-22)** — `done/0204_019_20` 태그(`dfb8018`), P5 `BL-026`은 `0204_019_10` 병합 `10a110b`로 `feat/0203_014` 반영. 이하 이전 기록: `P0`~`P2`·`P4` 완료(2026-12-22). **S3/C3 빌드·파티션 검산·`UNIT`·`CONTRACTS`·`LINKS`·`SYNC` 전 항목 PASS.** **P3 실기 전환 완료(2026-12-22)** — `0204_019_10` P4 실기 검증의 USB 업로드로 함께 수행(§P3 기록).

| 단계 | 내용 | 설계(DS) | 요구사항 | 상태 | 커밋 |
|---|---|---|---|:-:|---|
| P0 | 롤백 태그, 기준선 바이너리 크기 기록 | — | — | ✅ | `rollback/0204_019_20_p0_baseline` |
| P1 | `boards/partitions_4mb_ota_0204.csv` 신설, `platformio.ini` 정비, `W10_Web_Static_0204.cpp` 캐시 통일 | DS-01~03 | REQ-01~03, NFR-01~02 | ✅ | `e634f01` |
| P2 | `BUDGET_0204.md` v3.19 단일화, `SPEC`·`README`·`TEST_PLAN*`·`AGENTS.md`·`SKILL.md` 정합화 | DS-04~05 | REQ-04~05, NFR-03 | ✅ | `2388bcd`, `aa0f7e8` |
| P3 | 실기 최초 1회 USB 동시 플래시(`upload`+`uploadfs`) 및 `Cache-Control` 확인 | DS-06 | REQ-06 | ✅ | — (기록만, 펌웨어는 `0204_019_10` 브랜치 빌드) |
| P4 (Pn) | `BUILD_C3`, 최종 게이트, 진행 현황 마감 | — | 전체 | ✅ | `37cb05f`, `247218f` |
| P5 | `BL-026` `onNotFound` `.gz` 직접 요청 응답 정합 (R04 범위 추가) | DS-07 | `BL-026` | ✅ | `a3a3281` (코드) · `5641607` (문서) — `0204_019_10` 브랜치, 병합 `10a110b` |

> 커밋 trailer: `Refs: 0204_019_20`, `Phase: P0`~`P4`. 커밋은 사용자 요청 시에만(`commit_policy: on-request`).

---

## §1. 게이트

| 게이트 ID | 명령 | 통과 기준 | 등급 | 적용 시점 |
|---|---|---|:-:|---|
| `BUILD_S3` | `pio run -e esp32-s3-zero -j 12` | exit 0, `app0` < `1,900,544 B`, `partitions.bin` 끝 `0x400000` | quick | P1, P4 |
| `BUILDFS_S3` | `pio run -e esp32-s3-zero --target buildfs` | exit 0, `littlefs.bin` == `262,144 B` | quick | P1, P4 |
| `BUILD_C3` | `pio run -e esp32-c3-zero -j 12` | exit 0, `app0` < `1,900,544 B`, `partitions.bin` S3 동일 | full | P4 (1회) |
| `UNIT` | `python src/v0204/tools/test_unit/run_unit_0204.py` | exit 0 | quick | P2, P4 |
| `CONTRACTS` | `python src/v0204/tools/commit_contracts_0204.py --dry-run --strict` | exit 0 | quick | P2, P4 |
| `LINKS` | `python src/v0204/tools/enhance_index_links_0204.py --verify` | exit 0 | full | P2, P4 |
| `SYNC` | `python tools/sync-agent-configs.py --check` | exit 0 | full | P2, P4 |
| `DEVICE` | USB `upload` + `uploadfs` 후 부팅 로그 및 `Cache-Control: public, max-age=86400` 확인 | 정상 부팅·OTA 슬롯 인식·헤더 일치 | full | P3 |

---

## §2. 단계별 체크리스트

### P0 — 기준선
- [x] 롤백 태그 생성: `rollback/0204_019_20_p0_baseline` (`e634f01~1` 기준)
- [x] 기준선 기록: S3 `firmware.bin` `1,583,312 B`, C3 `firmware.bin` `1,742,448 B`, LittleFS payload `159,953 B`

### P1 — 파티션 · 빌드 설정 · 캐시 통일 (`DS-01`~`DS-03`)
- [x] `boards/partitions_4mb_ota_0204.csv` 생성 (`0x1D0000` × 2, `0x040000`, `0x010000`)
- [x] `platformio.ini`: BLE 플래그 2줄 주석화(`L56-57`), S3/C3 `board_build.partitions` 통일(`L76,112`), `n16r8` 키 오타 수정(`L132`)
- [x] `W10_Web_Static_0204.cpp:170-172`: `max-age=3600` → `max-age=86400`
- [x] `BUILD_S3`, `BUILDFS_S3` 통과 + `partitions.bin` 디코딩 검산 (`littlefs.bin == 262,144 B`, `firmware.bin == 1,583,296 B`)

### P2 — 문서 정합화 (`DS-04`~`DS-05`)
- [x] `BUDGET_0204.md` v3.19 갱신(제목·목차·구버전 `[과거 이력]`·§8.4·§8.5.1·§9·§10.10·§11)
- [x] `SPEC_0204.md:765` (`max-age=86400`), `README_0204.md:264` (Flash 분모) 갱신
- [x] `TEST_PLAN_0204.md:97`, `TEST_PLAN_L1_L5_0204.md:252,483,486` (`n16r8` → `esp32-s3-zero`) 갱신
- [x] `AGENTS.md` §1 (`FW_Ver_2.0.4`, `N16R8 (향후 후보/주석·참조용)`, 파티션 정보) 및 `.agents/skills/build-and-flash/SKILL.md:21` 정합
- [x] `python tools/sync-agent-configs.py` (`.claude/` 미러 동기화) 및 `UNIT` (7/7), `CONTRACTS`, `LINKS`, `SYNC` 통과

### P3 — 실기 전환 (`DS-06`, 기기 연결 시)
- [ ] 기존 설정 JSON 백업 — **미수행**: `0204_019_10` P4 업로드 전에 백업하지 않음. `uploadfs`로 기기 설정이 배포본(`fe/dist/json`) 기본값으로 초기화됨(실기 `192.168.123.110`은 시험 기기라 영향 수용)
- [x] USB 시리얼 `--target upload` + `--target uploadfs` (COM5, 2026-12-22) — 파티션 테이블 `0x8000`·`boot_app0` `0xe000`·앱 `0x10000`(1,586,752 B) 해시 검증, LittleFS `0x3b0000`(262,144 B) 해시 검증, 번들 예산 strict PASS
- [x] 부팅·FS 마운트·`Cache-Control` 확인 — 부팅 후 즉시 `/state` 200, 정적 파일 서빙으로 LittleFS 마운트 확인. 브라우저 실제 경로 `/` → 302 `/index.html` → `/app_core_0204.js.gz?v=…`: `200`, `Content-Encoding: gzip`, `application/javascript`, **`Cache-Control: public, max-age=86400`**(DS-03 일치), `/index.html`: `no-cache, must-revalidate`. 시리얼 부팅 로그는 미수집(로그 수집을 업로드 후 시작)
- [x] `git checkout -- src/v0204/fe/dist/json/` (비밀값 복원 확인) — `git diff -- src/v0204/fe/dist/json` 0줄 (빌드 훅 자동 복원)

> **확인 방법 주의 (2026-12-22 원인 분석)**: `Accept-Encoding: gzip` 없이 `/app_core_0204.js`·`/html_v0204/app_core_0204.js`를 요청하면 **404**가 난다. `fe/dist`에는 `.gz`만 있어 서버가 gzip 협상 요청에만 응답하기 때문이며(`W10_Web_Static_0204.cpp` L174-194), 브라우저는 항상 gzip을 협상하므로 결함이 아니다. 헤더 확인은 `curl -s -H "Accept-Encoding: gzip" -D - -o /dev/null <URL>`(GET)로 한다. `curl -I`(HEAD)는 라우트가 GET만 등록되어 404(0204_018 P3 확인).
> **별개 기존 결함**: `/html_v0204/app_core_0204.js.gz` 직접 요청(`onNotFound` 경로)은 `Content-Encoding` 없이 `application/octet-stream`(+ `max-age=86400`)으로 응답 — 백로그 `BL-026`(화면은 등록 경로만 사용해 영향 없음).

### P5 — `BL-026` 수정 (DS-07, 사용자 승인 2026-12-22)
- [x] `W10_Web_Static_0204.cpp` `onNotFound`에 `.gz` 직접 요청 분기 추가 (`0204_019_10` 작업 브랜치에서 수행)
- [x] `BUILD_S3` — exit 0, Flash 1,542,848 B (81.2%, +228 B), 경고 0
- [x] SPEC §5.4.3 정적 서빙 흐름 0단계 추가, 백로그 `BL-026` 해소 기록
- [x] 실기: `/html_v0204/app_core_0204.js.gz` → `Content-Encoding: gzip`, `application/javascript`, `max-age=86400` / 등록 경로·HTML 회귀 없음 — 2026-12-22 USB 업로드(COM5) 후 `Accept-Encoding: gzip` GET 확인: 직접 경로 `200`·`gzip`·`application/javascript; charset=utf-8`·`public, max-age=86400`·`Vary`, 등록 경로 `/app_core_0204.js.gz` 동일, `/index.html` `no-cache, must-revalidate` 유지. 백로그 `BL-026` → §4 해소 이력
- [x] `BUILD_C3` (`0204_019_10` P5와 함께 1회) — 2026-12-22 exit 0, RAM 95,396 B · Flash 1,648,709 B (86.7%)

### P4 (Pn) — 최종 마감
- [x] `BUILD_C3` 1회 통과 + S3/C3 `app0` 잔여량 실측 기록 (BLE 주석화 효과: 각 −16 B / C3 `1,742,432 B` / 잔여 `158,112 B`)
- [x] `0204_impl_progress_01.md` 마감 갱신 + `graphify_sync_docs.py`
- [x] `done/0204_019_20` 태그 — 2026-12-22 사용자 요청, P5(`BL-026`) 포함 최종 상태 `dfb8018` 기준(`feat/0203_014` 병합 `10a110b`에 포함)

---

## 개정 이력

| 리비전 | 날짜 | 변경 범위 | 내용 |
|---|---|---|---|
| R01 | 2026-12-22 | 최초 작성 | `0204_019_21_design_01.md` R01 기반 P0~P4 단계·게이트·체크리스트 작성 (`STOP-2` 대기) |
| R02 | 2026-12-22 | 영향도 조사 반영 | `design R02` 연동: P2에 `SPEC_0204.md:765`, `README_0204.md:264`, `TEST_PLAN*`, `build-and-flash/SKILL.md:21`, `sync-agent-configs.py` 추가 |
| R03 | 2026-12-22 | P3 실기 전환 기록 | `0204_019_10` P4 USB 업로드로 실기 전환 수행·검증 결과 기록(설정 백업 미수행 명시), `Cache-Control` 86400 실기 확인, 404 원인(gzip 미협상 확인 방법) 분석과 올바른 확인 명령, `BL-026` 구분 |
| R04 | 2026-12-22 | 범위 추가 (사용자 요청) | P5(`BL-026` 수정, DS-07) 추가: 코드·S3 빌드·문서 완료, 실기·C3 확인 대기 |
| R05 | 2026-12-22 | P5 실기 확인 | `BL-026` 실기 헤더 확인 완료 기록, 백로그 해소 이력 이동. 남은 항목 `BUILD_C3` |
| R06 | 2026-12-22 | P5 완료 | `BUILD_C3` 통과 기록(`0204_019_10` P5 공동 실행), P5 `✅` |
| R07 | 2026-12-22 | 태그 완료 | `done/0204_019_20` 태그 기록, P5 커밋 열 기입, 상태·재개 정보 갱신 |
