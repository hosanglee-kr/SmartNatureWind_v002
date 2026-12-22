# 4MB OTA 파티션 단일화 및 SSOT·예산 정합화 — 진행 계획 및 체크리스트

| 항목 | 값 |
|---|---|
| 문서 ID / 파일 리비전 / 리비전 ID | `0204_019_22_plan_checklist` / `_01` / R02 |
| 최초 작성일 / 최종 수정일 | 2026-12-22 / 2026-12-22 |
| 상태 | ✅ 구현 완료 (실기 전환 P3 `⏸` 이연) |
| 근거 | [0204_019_20_prd_03.md](0204_019_20_prd_03.md) R02 · [0204_019_21_design_01.md](0204_019_21_design_01.md) R02 |
| 방법론 | [Agent SOP 적용본 `0204-R007-r06`](../Impl_method/0204_Impl_method_R007.md) |

범례: 📝 작성 중 · 📌 확정 · ⏳ 착수 대기 · 🔄 진행 · ✅ 구현 완료 · ⏸ 이연

---

## §0. 진행 현황

> **재개 정보** — `P0`~`P2`·`P4` 완료(2026-12-22). **S3/C3 빌드·파티션 검산·`UNIT`·`CONTRACTS`·`LINKS`·`SYNC` 전 항목 PASS.** 실기 최초 1회 USB 동시 플래시(`P3`)만 기기 연결 시 수행(`⏸`).

| 단계 | 내용 | 설계(DS) | 요구사항 | 상태 | 커밋 |
|---|---|---|---|:-:|---|
| P0 | 롤백 태그, 기준선 바이너리 크기 기록 | — | — | ✅ | `rollback/0204_019_20_p0_baseline` |
| P1 | `boards/partitions_4mb_ota_0204.csv` 신설, `platformio.ini` 정비, `W10_Web_Static_0204.cpp` 캐시 통일 | DS-01~03 | REQ-01~03, NFR-01~02 | ✅ | `e634f01` |
| P2 | `BUDGET_0204.md` v3.19 단일화, `SPEC`·`README`·`TEST_PLAN*`·`AGENTS.md`·`SKILL.md` 정합화 | DS-04~05 | REQ-04~05, NFR-03 | ✅ | `2388bcd`, `aa0f7e8` |
| P3 | 실기 최초 1회 USB 동시 플래시(`upload`+`uploadfs`) 및 `Cache-Control` 확인 | DS-06 | REQ-06 | ⏸ | — |
| P4 (Pn) | `BUILD_C3`, 최종 게이트, 진행 현황 마감 | — | 전체 | ✅ | `37cb05f`, `247218f` |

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
- [ ] 기존 설정 JSON 백업
- [ ] USB 시리얼 `--target upload` + `--target uploadfs`
- [ ] 부팅 로그·FS 마운트·`curl -I` `Cache-Control` 확인
- [ ] `git checkout -- src/v0204/fe/dist/json/` (비밀값 복원 확인)

### P4 (Pn) — 최종 마감
- [x] `BUILD_C3` 1회 통과 + S3/C3 `app0` 잔여량 실측 기록 (BLE 주석화 효과: 각 −16 B / C3 `1,742,432 B` / 잔여 `158,112 B`)
- [x] `0204_impl_progress_01.md` 마감 갱신 + `graphify_sync_docs.py`

---

## 개정 이력

| 리비전 | 날짜 | 변경 범위 | 내용 |
|---|---|---|---|
| R01 | 2026-12-22 | 최초 작성 | `0204_019_21_design_01.md` R01 기반 P0~P4 단계·게이트·체크리스트 작성 (`STOP-2` 대기) |
| R02 | 2026-12-22 | 영향도 조사 반영 | `design R02` 연동: P2에 `SPEC_0204.md:765`, `README_0204.md:264`, `TEST_PLAN*`, `build-and-flash/SKILL.md:21`, `sync-agent-configs.py` 추가 |
