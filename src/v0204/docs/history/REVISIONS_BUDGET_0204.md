# BUDGET_0204 개정 이력 (보관)

| 항목 | 값 |
|---|---|
| 원 문서 | `contracts/BUDGET_0204.md` — "11. 개정 이력" 절 원문 |
| 이동 | 2026-12-23, `0204_019_30` P2 (통합 변경 이력 도입 — 설계 DS-05) |
| 성격 | 보관(현행 사양 아님). 이후 변경은 [CHANGELOG_0204.md](../CHANGELOG_0204.md) |
| 마지막 문서별 버전 | v3.21 |

## 11. 개정 이력

| 날짜 | 버전 | 변경 내용 | 작성자 |
|---|---|---|---|
| **2026-12-23** | **v3.21** | **`async_tcp` 스택 실측 수단 (0204_019_23 · `BL-028`)**: §3 `GET /diag` WCET 행 추가, §5 `async_tcp` 행 실측 반영(부하 후 최소 여유 13,396 B, 판정 ≥ 819 B 통과 — 기존 할당 기재 4,096 B는 실측과 모순되어 라이브러리 설정값으로 정정), 계약 문서 제목에서 버전 표기 제거(버전 원천 = 개정 이력 첫 행, `BL-024`) | Claude Code |
| **2026-12-22** | **v3.20** | **규칙 스마트 쾌적 예산 영향 (0204_019_10)**: §2 `tickRuleComfort()` loopTask WCET(조기 반환 < 1 μs / 평가 < 300 μs 추정) 행, AUTO 재평가 표·Phase 2 영향 요약에 규칙 개입 행, §9에 P1 실측 증가분(S3 RAM +160 B, Flash +3,348 B, FE gz 91.8%)과 PRESET 개입 NVS 기록 빈도 추가 | Claude Code |
| **2026-12-22** | **v3.19** | **4MB OTA 파티션 단일화 및 SSOT 정합 (`0204_019_20`)**: 제목·목차(`Batch A~G`), 구버전 절(`[과거 이력]` 태그), §8.4 `max-age=86400` 통일, §8.5.1 현행 실측(`app_core` 31,973 B / 합계 134,567 B / JSON 25,386 B), §9 `boards/partitions_4mb_ota_0204.csv` (`app0/1` 1,900,544 B · `spiffs` 262,144 B · `coredump` 64 KB) 및 S3 실측 갱신 | Antigravity AI |
| **2026-12-21** | **v3.18** | **HTTP 요청 예산 실측 현행화 (0204_017 후속)**: §8.4를 배포본·Mock 실측으로 갱신 — 첫 방문 정적 6(HTML 1 + CSS 2 + JS 3)·REST 5·WS 4(L3+ 5), 화면 전환 정적 0, 새로고침 HTML 1(no-cache, 304 미발생)·번들 캐시. 5청크 이전 기준(정적 3·새로고침 0(304)·WS 5) 판정 폐기 | Claude Code |
| **2026-12-21** | **v3.17** | **FE 번들 Minify 재기준선 및 `strict` 전환 (0204_017 P4)**: §8.5.1 상한을 esbuild Minify 후 실측(합계 134,340 B, P0 대비 −26.3%) × 1.10 = 147,774 B로 재설정하고 판정 모드를 `strict`로 전환. Minify 폴백 실행의 `warn` 강등 규칙(NFR-02)·CI `V0204_STRICT_MINIFY` 명시, 장기 목표(JS < 125 KB·합계 < 150 KB) 전 항목 충족 기록 | Claude Code |
| **2026-12-21** | **v3.16** | **FE 번들 자동 예산 게이트 도입 (0204_017 P2)**: §8.5를 §8.5.1(번들 6에셋+합계 바이트 상한, `lib/fe_budget_0204.py` 사본 SSOT, P0 실측 182,379 B × 1.10 = 200,617 B, `warn` 모드)과 §8.5.2(기타 자원)로 분리. 구식 청크명(`P010_bundle`/`P000_common`) 판정 행 폐기, 장기 목표 초과 상태(JS·합계) 명시 | Claude Code |
| **2026-11-22** | **v3.15** | **WS Dirty Lock-Free 전환 & 모니터 차트 통합 후 5청크 실측치 현행화**: `CT10_WS_tick()` `consumeAllDirty` mutex 1회 → 0회(`std::atomic<bool>`), JS 3청크(`app_core` 42,837B + `app_ui` 31,227B + `app_pages` 86,395B = 160,459B gz) + CSS 2청크(19,392B gz) + HTML(2,496B gz) = 웹 자산 182,347B gz | Antigravity AI |
| **2026-11-21** | **v3.14** | **FE 다국어 단일화·상태 동기화 반영 후 5청크 실측치 현행화**: JS 3청크(`app_core` 42,800B + `app_ui` 30,856B + `app_pages` 85,704B = 159,360B gz) + CSS 2청크(19,361B gz) + HTML(2,495B gz) = 웹 자산 181,216B gz | Antigravity AI |
| **2026-11-21** | **v3.13** | **AI 프록시 비동기 워커 예산 반영 (0204_015)**: §3 `POST /ai/gemini` `< 5 ms` (`202`) 및 `GET` 폴링 `< 2 ms`, `T-ai` 내부 SRAM 스택 `10,240 B` + PSRAM Job 버퍼(`~20 KB`) 반영 | Antigravity AI |
| **2026-11-20** | **v3.12** | **정적 자산 캐시 연장 및 대시보드 병렬 로딩 반영**: `Cache-Control` `public, max-age=86400`(24h) 연장 반영 및 `Dashboard.mount()` `Promise.all` 병렬 API 호출 반영 | Antigravity AI |
| **2026-11-18** | **v3.11** | **FE/오프라인 AI·NowPlaying·AUTO_SELECT 보완 후 정적 자산 실측 반영 (0204_014_20/21)**: JS 3청크(`app_core` 41.7KB + `app_ui` 31.0KB + `app_pages` 84.9KB = 157.6KB gz) + CSS 2청크(`common_base` 11.1KB + `common_pages` 8.3KB = 19.4KB gz) + HTML(2.5KB gz) + JSON 9종(25.8KB) = LittleFS 총 점유 205.3KB (1MB 대비 20.0%) | Antigravity AI |
| **2026-11-18** | **v3.10** | **Stage 12~13 웹 API 보안·안정화 예산 반영 (§10.10, 0204_014_19)**: `esp32-s3-zero` RAM 30.8%/Flash 43.7% 실측, `W10_MAX_ACCUM_BODY`(1MB) 상한 및 `Cache-Control`(3600s) 대역폭 절감 반영 | Antigravity AI |
| **2026-11-17** | **v3.9** | **FE Core·Offline 정비 및 20종 CSS 분리 실측치 반영 (§10.9)**: JS 3청크(156.4KB gz) + CSS 2청크(19.2KB gz) + HTML(2.5KB gz) + JSON 9종(25.8KB) = LittleFS 총 점유 203.9KB (1MB 대비 19.9%) | Antigravity AI |
| **2026-11-16** | **v3.8** | **Batch 1~4 최종 프론트엔드 5청크 실측치 반영 (§10.9)**: JS 3청크(154.0KB gz) + CSS 2청크(19.4KB gz) + HTML(2.4KB gz) + JSON 9종(25.8KB) = LittleFS 총 점유 201.6KB (1MB 대비 19.7%) | Antigravity AI |
| **2026-11-14** | **v3.7** | **Phase 2 — TriggerRule & AUTO 예산 영향**: §2 `checkTriggers` WCET < 100 μs / `initRuleFromPayload` < 50 μs / `tickAutoComfort` AUTO 재평가 < 200 μs, §10.9 Phase 2 누적 영향 (Flash +2KB / RAM +32B / FE gz +2KB) | Antigravity AI |
| **2026-11-10** | **v3.6** | **Stage 10.1 UI/UX 고도화 프론트엔드 자산 실측치 반영 (§10.8, b3d06c2)**: 53개 JS 번들(130.0KB gz), 18개 CSS 번들(16.4KB gz), HTML(1.7KB gz), LittleFS 총 점유 169.0KB(1MB 예산 대비 16.9%) 실측치 현행화 | Antigravity AI |
| **2026-11-09** | **v3.5** | **Stage 10.1 하드웨어 백엔드 타이머 및 5상태 매트릭스 누적 영향 (§10.7, 0204_013_20_02)**: `loopTask` WCET 만료 부하(<150μs), 53개 JS(129.5KB gz) 및 18개 CSS(15.3KB gz), LittleFS 총 점유 146.5KB(1MB 예산 대비 14.7%) 실측치 반영 | Antigravity AI |
| **2026-11-09** | **v3.4** | **Stage 10 IA 재설계 및 Comfort 자동 모드 (0204_013)**: §2 `tickAutoComfort` loopTask WCET(<0.1μs), §10.6 번들 크기(127.3KB gz) 및 Flash(43.4%)/RAM(30.6%) 예산 영향 평가 반영 | Antigravity AI |
| **2026-11-09** | **v3.3** | **4MB Flash 플랫폼 예산 기준 현행화**: esp32-s3-zero / esp32-c3-zero 4MB Flash(LittleFS 1MB) 및 C3 No-PSRAM 안전 마진 기준 정합 | Antigravity AI |
| **2026-11-09** | **v3.2** | **AI 빠른 참조 §링크 강화 (Phase B)**: TOC anchor 기반 [§N.M](#anchor) 자동 변환, src/v0204/tools/enhance_index_links_0204.py 추가, --verify로 anchor 유효성 검증 | Antigravity AI |
| **2026-11-08** | **v3.1** | **Stage 9 웹 UI/UX 최적화 및 인터랙션 고도화 자원 실측 반영 (§10.5)**: 하단 뷰포트 레이아웃 스택 동적 변수화(런타임 0B), Now Playing 상세 확장 모달 및 Studio Override 원복 액션 탑재, 54개 JS 번들(119.3 KB Gzip) 및 18개 CSS(14.7 KB Gzip), LittleFS 총점유 149.8 KB(1MB 예산 대비 15.0%) 실측치 현행화 | Antigravity AI |
| **2026-11-08** | **v3.0** | **Phase 3 — §8/§10.4 SSOT 정합**: §8.5 판정 표 감사 완료 후 최종 재측정(RAM 100.5KB 30.7%, Flash 1.36MB 20.8%, JS gz 102.4KB, 프론트 gz 합계 118.3KB, LittleFS 148.8KB), §10.4 Stage 8 AI 자원 영향표 실측치 현행화 | Antigravity AI |
| **2026-11-06** | **v2.9** | **Stage 8 AI 제어 및 Live 실시간 음성 예산 영향 반영 (§10.4)**: §3 async_tcp AI 라우트 8종 WCET 추가, 54개 JS 번들링 및 정적 자산 Gzip 실측(118.1 KB / LittleFS 1MB 대비 11.8%), NVS 4키 메모리 영향, 프롬프트 캐시 30s 성능 최적화 명시 | Antigravity AI |
| **2026-11-05** | **v2.8** | **Phase 1~6 통합 (v0204_011) — Session/Preview/i18n/Offline 예산 영향**: §2 Session 위임 WCET 2행, §8.2.1 i18n 확장 +2.3KB gzip 반영, §10.3 Phase별 상세 영향표 신규 (ADR-2 단일 규격화 반영). RAM +88B, Flash +2.2KB, littlefs +9.7KB 흡수. 프론트 gzip 87.7KB < 80KB 목표 유지. | Antigravity AI |
| 2026-10-28 | v2.7 | Batch I — 35종 JS 번들 실측치 갱신 (JS 74.0KB, CSS 10.1KB, HTML 1.3KB = 총 85.4KB gzip), RAM 33.1%, Flash 23.3% 현행화 | Antigravity AI |
| 2026-10-27 | v2.6 | Batch H — §8.5 프론트엔드 자산 예산 실측치 갱신 (JS 64.8KB, CSS 10.1KB, HTML 1.3KB = 76.2KB gzip), 번들 압축률 80.3% 반영 | Antigravity AI |
| 2026-10-26 | v2.5 | **Batch G — §2 N10 flush 실측(10ms), §3 B-2/B-9/B-12/C-4/B-5 WCET 보정, §10.1/§10.2 신규 (Batch G 영향 + B-1 상세)** | Antigravity AI |
| 2026-10-21 | v2.4 | `_0204` 자산 실측명 반영, `/control/ack` 및 `/wifi/state` WCET 추가, 듀얼 서빙 폴백 반영 | Antigravity AI |
| 2026-10-21 | v2.3 | §8 신규 — 프론트엔드 자산 예산 (v0204 SPA). 배포 자산 실측 (JS 37.5 KB / CSS 7.6 KB / HTML 1.0 KB = 46.1 KB gzip), HTTP 요청 예산 (세션 3건), 예산 여유 분석, 확장 우선순위 | Antigravity AI |
| 2026-10-20 | v2.2 | Batch A~F 반영: §2 D-1 반영, §3 A-2/F-2/F-3 반영, §6 ws_mutex/sta_connected 메트릭, §8 RAM/Flash 실측, §9 Batch 예산 영향 신규 | Antigravity AI |
| 2026-10-19 | v2.1 | N-1, N-4, G-1/G-2 WCET 현행화 | Antigravity AI |
| 2026-10-19 | v2.0 | v0204 승격 (플래시/소켓 지표 유지) | Antigravity AI |
| 2026-10-19 | v1.2 | Gzip 압축/번들 지표 (424.3→114.4KB, 11→4 소켓) | Antigravity AI |
| 2026-10-19 | v1.1 | WCET/스택 정밀 동기화 | Antigravity AI |
| (초기) | v1.0 | 최초 정적 감사 기반 자원 예산서 | 개발팀 |
