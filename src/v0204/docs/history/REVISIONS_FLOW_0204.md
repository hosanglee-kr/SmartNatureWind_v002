# FLOW_0204 개정 이력 (보관)

| 항목 | 값 |
|---|---|
| 원 문서 | `contracts/FLOW_0204.md` — "15. 개정 이력" 절 원문 |
| 이동 | 2026-12-23, `0204_019_30` P2 (통합 변경 이력 도입 — 설계 DS-05) |
| 성격 | 보관(현행 사양 아님). 이후 변경은 [CHANGELOG_0204.md](../CHANGELOG_0204.md) |
| 마지막 문서별 버전 | v3.17 |

## 15. 개정 이력

| 날짜 | 버전 | 변경 내용 | 작성자 |
|---|---|---|---|
| **2026-12-23** | **v3.17** | **제목 정리 (0204_019_23)**: 계약 문서 제목에서 버전 표기 제거(버전 원천 = 개정 이력 첫 행, `BL-024`). 흐름 변경 없음(`/diag` 필드 추가는 기존 요청 처리 흐름 내 계산 — SPEC v2.36) | Claude Code |
| **2026-12-22** | **v3.16** | **규칙 스마트 쾌적 · AUTO 수동 전환 흐름 (0204_019_10)**: §7.2 신설 — `tickLoop`의 `tickRuleComfort()` 단계(대상 실행 단위·금지 조건·실효 주기·level별 처리, 세그먼트 스타일 치환으로 스텝 유지), 사용자 수동 변경 감지(`markUserManualChange`: 규칙 개입 일시 중지 · AUTO `trigger` → MANUAL), `tickAutoComfort` 수동 전환 세션 생략 | Claude Code |
| **2026-12-21** | **v3.15** | **FE 빌드 파이프라인 도구 체계 개정 (0204_017 P4)**: §11.1 다이어그램에 SSOT·i18n 게이트, esbuild Minify(식별자 유지)와 청크 단위 폴백 분기(`V0204_STRICT_MINIFY`), 결정적 gzip(mtime=0), 번들 내용 해시 캐시 버스팅(`?v=` SHA-256 10자리), 번들 예산 `strict` 판정 노드 추가. JSON 원천 오기(`fe/dist/json` → `fe/src/json`) 정정, stale "75 KB 번들" 표기 삭제, 배포 스테이징 ".gz + raw" → ".gz만" 정정 | Claude Code |
| **2026-11-22** | **v3.14** | **모니터 3탭 통합·사이드바 `/monitor/chart` 추가·WS 실시간 차트/EQ 복구 흐름 반영**: §14.6 `#/monitor` `📈 물리 차트` 탭 및 `NAV_GROUPS` `/monitor/chart` 메뉴 연계, `S10::tick` → `std::atomic<bool>` `markDirty` → `W10::_broadcast` `textAll()` 실시간 스트리밍 흐름 반영 | Antigravity AI |
| **2026-11-21** | **v3.13** | **FE 세션 즉시 동기화 및 한·영 실시간 재렌더 흐름 반영**: `040.api.js` 세션 제어(`startSession`/`pause`/`resume`/`stop`) → `StoreBridge.refreshNow()` → 홈 제어 카드 & Now Playing Bar 즉시 반영, 스타일 변경 시 활성 `PRESET` 세션 연동 및 `snw:langchange` 흐름 반영 | Antigravity AI |
| **2026-11-21** | **v3.12** | **AI 프록시 비동기 워커 및 적응형 폴링 시퀀스 반영 (0204_015)**: §13.1 `async_tcp` → `T-ai(gemini_worker)` 분리, `POST 202` 즉시 반환, Turn 2 지연 생성, `040.api.js` 적응형 폴링(`700ms`/`350ms`) 흐름 반영 | Antigravity AI |
| **2026-11-20** | **v3.11** | **부팅·NTP 폴백·대시보드 병렬 로딩 흐름 현행화**: `g_P10_pwm.begin()` 직접 호출 반영, NTP 기본 서버 `kr.pool.ntp.org` 및 폴백 순서(`Google -> pool.ntp.org -> Cloudflare`) 현행화, `Dashboard.mount()` `Promise.all` 병렬 조회 반영 | Antigravity AI |
| **2026-11-18** | **v3.10** | **FE/오프라인 AI·NowPlaying·AUTO_SELECT 흐름 현행화 (0204_014_20/21)**: `999a.nowplaying.js` 자가 초기화(`_initialized` 가드), `AUTO_SELECT` 반복 클릭 시 직전 선택 pre-select 모달 및 `PLAYLIST` `hasExplicitRule` 분기, `998.offline_0204.js` `_offlineKeywordFallback` 흐름 및 `#/ai` 진입 시 `.snw-ai-fab` 은닉 흐름 반영 | Antigravity AI |
| **2026-11-18** | **v3.9** | **Stage 12~13 웹 API 요청 처리 파이프라인 현행화 (0204_014_19)**: §9 `requireApiKey`·단편화 body 누적(`beginBody`/`appendBody`/`takeBodyBuf`/`freeBody`)·`getRootSnapshot()` 위임 흐름 반영, `onRequest`(빈 body `400`/인증) vs `onBody`/`onUpload`(이중 `send()` 방지) 역할 분리 | Antigravity AI |
| **2026-11-17** | **v3.8** | **FE Core·Offline 정비 및 20종 CSS 모듈 분리 반영 (§11.1)**: `pio_gzip_0204.py` 20 CSS + 54 JS → 5청크 파이프라인 및 `snw:levelchange`·`?prod` 흐름 현행화 | Antigravity AI |
| **2026-11-14** | **v3.7** | **Phase 2 백엔드 확장 — AUTO_FULL/SELECT 위임 + ENV_PAUSED 시퀀스**: §4.1.3 `AUTO_FULL` 5분 재평가 crossfade, §4.1.4 `AUTO_SELECT` base 고정 + 자동 스타일, §4.1.5 `checkTriggers`→`ENV_PAUSED` 진입/재개 시퀀스 신규 | Antigravity AI |
| **2026-11-10** | **v3.6** | **웹 UI/UX 모니터 히스토리 렌더링 및 Studio 전환 흐름 명세 (§14.5, b3d06c2)**: 타임라인 5% 인접 마커 2단 지그재그 분기 시퀀스 및 Wind Studio 진입/이탈 시 CSS `:has` 기반 AI FAB 자동 은닉/복원 인터랙션 파이프라인 반영 | Antigravity AI |
| **2026-11-09** | **v3.5** | **Stage 10.1 하드웨어 백엔드 타이머 기동 및 자동 정지 파이프라인 명세 (§14.4, 0204_013_20_02)**: 브라우저 오프라인 상태에서도 ESP32 백엔드 단독 만료 평가, PWM 안전 감속 정지, `setAutoComfort(false)` 영구 안전 해제 시퀀스 반영 | Antigravity AI |
| **2026-11-09** | **v3.4** | **Stage 10 IA 재설계 및 Comfort 자동 모드 (0204_013)**: §7.1 Comfort 자동 모드 5분 주기 평가/시작 시퀀스 다이어그램 및 §14.3 대시보드 3탭 전환/Now Playing Bar 배지 연동 인터랙션 흐름도 반영 | Antigravity AI |
| **2026-11-09** | **v3.3** | **AI 빠른 참조 §링크 강화 (Phase B)**: TOC anchor 기반 [§N.M](#anchor) 자동 변환, src/v0204/tools/enhance_index_links_0204.py 추가, --verify로 anchor 유효성 검증 | Antigravity AI |
| **2026-11-08** | **v3.2** | **Stage 9 웹 UI/UX 동적 레이아웃 및 Now Playing 상세 확장 인터랙션 흐름 신설 (§14, 0204_012)**: Now Playing Bar 활성화에 따른 `has-nowplaying` 클래스 토글, AI FAB 및 Toast 동적 부상(76px➔124px), 메인 컨테이너 패딩 확장(80px➔128px) 및 미니플레이어 탭 시 세션 상세 모달 팝업 시퀀스 명세 | Antigravity AI |
| **2026-11-08** | **v3.1** | **통합 감사 28대 이슈 부팅 및 파이프라인 흐름 현행화 (0204_012)**: §1 C10 begin 실패 시 B-11 Recovery AP 폴백 분기 복구 및 부팅 최후단 `applySystemRuntimeFromConfig` 호출 추가, §11.1 빌드 파이프라인에 `validate_contracts.py` SSOT 자동 대조 CI 게이트 연계 | Antigravity AI |
| **2026-11-06** | **v3.0** | **Stage 8 AI 제어 및 Gemini Live 실시간 음성 시퀀스 신설 (§13)**: §13.1 Gemini REST 2-turn 프록시 시퀀스, §13.2 Gemini Live AudioWorklet 양방향 음성·Barge-in·도구 위임 시퀀스 다이어그램 추가 | Antigravity AI |
| **2026-11-05** | **v2.9** | **Phase 1~6 통합 (v0204_011) — Session 위임 + Runtime Export + Settings timeCfg 시퀀스 신설**: §4.1 Session Start/Pause/Resume/Stop 위임 시퀀스 (ADR-1), §4.2 Schedule profileId 단일 실행 (ADR-3 하위 호환 배제), §4.3 Runtime(NVS) Export, §4.4 Settings→TM10 재적용 (N-2). | Antigravity AI |
| 2026-10-28 | v2.8 | 프론트엔드-백엔드 동기화 및 오프라인 2분할 부트스트랩 시퀀스 갱신 (§11.1~11.2, §12): `pio_gzip_0204.py` C++ Enum/JSON Mock 주입, `offline_data` ➔ `offline` 순차 주입 및 차트 가상 스트리밍 흐름 반영 | Antigravity AI |
| 2026-10-28 | v2.7 | Batch I — §12 바람 물리 파라미터 해석 및 Override 파이프라인(S20_resolveWindParams) 시퀀스 신설 | Antigravity AI |
| 2026-10-27 | v2.6 | Batch H — 프론트엔드 오프라인 어댑터 선행 주입 및 부트스트랩 대기 가드(LOAD-1~LOAD-2) 시퀀스 반영 | Antigravity AI |
| 2026-10-26 | v2.5 | Batch G — §1 C-1/B-11/B-13 부팅 분기, §10 예외 8건 추가 (C-1/B-4/B-5/B-11/B-12/B-13) | Antigravity AI |
| 2026-10-21 | v2.4 | 전체 흐름/시퀀스 다이어그램을 GitHub 및 Obsidian 호환 Mermaid 표준 형식으로 전면 전환 | Antigravity AI |
| 2026-10-21 | v2.3 | `pio_gzip_0204.py`, `fe/dist` 경로, 듀얼 서빙 폴백 시퀀스, `_0204` 자산 일괄 현행화 | Antigravity AI |
| 2026-10-20 | v2.2 | Batch A~F 반영: §8 A-2 위임 흐름 신규, §9 F-2/F-3 헬퍼 신규, §2 Step2/3/5/8/10 F-03~F-06/C-5 반영, §10 예외 F-1/F-4 추가, §11 D-2/D-3 정적 서빙 | Antigravity AI |
| 2026-10-19 | v2.1 | N-1 state 폴링, G-2/G-4 regex 서빙, root 404 차단 | Antigravity AI |
| 2026-10-19 | v2.0 | v0204 승격 + (v1.2의 빌드 파이프라인 흐름 유지) | Antigravity AI |
| 2026-10-19 | v1.2 | 빌드 파이프라인 + Gzip 서빙 흐름 | Antigravity AI |
| 2026-10-19 | v1.1 | A00_init/A00_run 순서 동기화 | Antigravity AI |
| (초기) | v1.0 | 최초 정적 감사 기반 흐름도 | 개발팀 |
