# SPEC_0204 개정 이력 (보관)

| 항목 | 값 |
|---|---|
| 원 문서 | `contracts/SPEC_0204.md` — "7. 개정 이력" 절 원문 |
| 이동 | 2026-12-23, `0204_019_30` P2 (통합 변경 이력 도입 — 설계 DS-05) |
| 성격 | 보관(현행 사양 아님). 이후 변경은 [CHANGELOG_0204.md](../CHANGELOG_0204.md) |
| 마지막 문서별 버전 | v2.36 |

## 7. 개정 이력

| 날짜 | 버전 | 변경 내용 | 작성자 |
|---|---|---|---|
| **2026-12-23** | **v2.36** | **진단 API·제목 정리 (0204_019_23 · `BL-024`·`BL-028`)**: §5.1.7 `/diag` 응답 명세 신설(기존 `heap`·`fs_used`·`fs_total` + 신규 `stack_hwm`·`stack_task` — `async_tcp` 스택 최소 여유), 계약 문서 제목에서 버전 표기 제거(버전 원천 = 개정 이력 첫 행, `BL-024`) | Claude Code |
| **2026-12-22** | **v2.35** | **정적 `.gz` 직접 요청 응답 정합 (0204_019_20 · `BL-026`)**: §5.4.3 W10 정적 서빙 흐름에 0단계 추가 — `onNotFound` 경로의 `.gz` 직접 요청을 원래 자산 MIME + `Content-Encoding: gzip`으로 응답(등록 경로와 동일). **API 하위 경로 도달 정합 (0204_019_10 · `BL-029`)**: §5 REST 경로 매칭 규칙 추가 — 상위 경로 정확 일치 필터로 `/motion/pir/feed`·`/monitor/{timeline|session-summary|events}`·`/config/dirty`·`/comfort/auto`·`/system/{time/set|firmware/check}`·`/user_profiles/patch`가 각자 핸들러로 도달(기존 상위 핸들러가 가로챔). `AUTO_SELECT` PLAYLIST `profileId` 해석을 §5.1.1.3 사양대로 정정 | Claude Code |
| **2026-12-22** | **v2.34** | **규칙 스마트 쾌적 제어 반영 · AUTO 수동 전환 (0204_019_10)**: §4.6 적용 범위를 `_session.rule`(실행 단위)로 정정, `smartComfort` 의미(level 0/1/2, 실효 주기 하한 5분)와 "스마트 쾌적 동작"(대상·평가·제외·수동 변경 일시 중지) 신설. §5.1.1 `type`·`trigger` 열거값 4·5 보완, `ruleComfort` 필드, `POST /session/start` PRESET `rule?`·`ruleComfortPaused?`. §5.1.1.2 AUTO 세션 수동 전환(`trigger` → 1, `type` 유지). §5.1.1.4 `autoSwitchReason` 규칙 개입 형식 | Claude Code |
| **2026-12-21** | **v2.33** | **HTTP 요청 예산 현행화 (0204_017 후속)**: §5.4.7을 BUDGET §8.4 실측 SSOT 참조·요약으로 정합화 — 정적 초기 3 → 6(5청크), 새로고침 0(304) → HTML 1(no-cache)·번들 캐시, WS 5 → L1~L2 4 / L3+ 5 | Claude Code |
| **2026-12-21** | **v2.32** | **FE 번들 Minify·결정적 gzip·내용 해시 캐시 버스팅 (0204_017 P4)**: §5.4.1 청크별 실측을 원본/Minify/gzip 3열로 갱신(합계 gz 178,104 → 134,340 B), §5.4.3 5항 `?v=` 형식을 빌드 시각 → 번들 내용 SHA-256 10자리로 변경 및 결정적 gzip 명시, §5.4.4 `pageAssets[]` 개수 5개로 정정, §5.4.6을 BUDGET §8.5.1 SSOT 참조·요약으로 정합화(JS 목표 120 → 125 KB 통일, stale LittleFS/Flash 행 정리) | Claude Code |
| **2026-12-21** | **v2.31** | **비밀값 스테이징 범위 확장 (0204_017 P2, D-13)**: §5.4.3 5항에 Wi‑Fi 비밀번호(`.env/.wifi_secrets.json` → 스테이징 `cfg_wifi_0204.json`) buildfs 한정 주입·복원, 원본 JSON `pass` 빈 값 보관, 오프라인 ZIP 비밀값 마스킹 명시. `cfg_wifi_0204.json` 스키마 변경 없음 | Claude Code |
| **2026-11-22** | **v2.30** | **Fan PWM 핀 변경(GPIO 1)·CRUD 테일 ID 추출·하단 여백 확장 반영**: §3.2 Fan PWM 기본 핀 `6` → `1`(`A23_Com_ResetCfg_0204.h`·`cfg_system_0204.json`), `P10_PWM_ctrl_0204.h` `begin()` 초기화 순서 보정, `_variables.css` `--snw-content-pb` 하단 여백 확장 | Antigravity AI |
| **2026-11-22** | **v2.29** | **모니터 3탭 통합·`/monitor/chart` 메뉴·야간 감광 비활성화 사양 반영**: `#/monitor` `📈 물리 차트` 탭(`260.page.monitor.js`) 및 사이드바 `NAV_GROUPS` `/monitor/chart` (`nav.chart`, L2+) 추가, `020.i18n.js` 602키 대칭 확장, `body.snw-night-mode` 감광 필터 비활성화 | Antigravity AI |
| **2026-11-21** | **v2.28** | **FE 다국어 단일화·온보딩·상태 즉시 동기화 사양 반영**: `020.i18n.js` `presetName`/`styleName`/`presetStyleName`/`profileName` 단일 헬퍼(커스텀 항목 `nameKo`/`nameEn`/`name` 폴백 포함), `040.api.js` 세션 제어 API 호출 후 `StoreBridge.refreshNow()` 자동 동기화 반영 | Antigravity AI |
| **2026-11-21** | **v2.27** | **AI 프록시 비동기 워커 전환 사양 반영 (0204_015)**: §5.1.4.1 `POST /api/v001/ai/gemini` (`202 Accepted {jobId}` / `429 ai_busy`) 및 `GET /api/v001/ai/gemini?jobId=` 폴링 규격 추가 | Antigravity AI |
| **2026-11-20** | **v2.26** | **정적 캐시·NTP/상수 SSOT·하위 호환 정리 반영**: `Cache-Control` 정적 자산 `max-age=86400`(24h) 연장, `A20_Const` 상수 일원화(NTP `kr.pool.ntp.org`·TZ·Gemini·SoftAP·경로), `cfg_system_0204.json` `ntpServer` 현행화, `P000_`/`P010_`·`P10_*`·`TM10_*` 하위 호환 제거 | Antigravity AI |
| **2026-11-18** | **v2.25** | **FE/오프라인 AI·NowPlaying·AUTO_SELECT 보완 사양 반영 (0204_014_20/21)**: `999a.nowplaying.js` 자동 초기화·`getProfileDisplayName` 통일, `AUTO_SELECT` `PLAYLIST` `hasExplicitRule` 규칙 보존 및 매회 base 선택 모달 노출, `session.autoSelectSuffix` 추가(i18n 601키 대칭), `#/ai` 채팅 레이아웃/`.snw-ai-fab` 은닉, `998.offline_0204.js` 키워드 폴백·`040.api.js` AI 방어 라우트 반영 | Antigravity AI |
| **2026-11-18** | **v2.24** | **Stage 12~13 웹 API 보안·안정화 사양 반영 (0204_014_19)**: §5.4.10 신설 — `requireApiKey` 401 즉시 응답·`W10_USE_API_KEY` 게이트, `W10_pathEndsWith`·`nosniff`·`Cache-Control`·missing `404`, 단편화 body 누적 헬퍼(1MB 상한/`413`/`400`), `x-goog-api-key` 헤더, `execute-action` `session.type`/`typeName` 통일, 동시 업로드 `429` | Antigravity AI |
| **2026-11-17** | **v2.23** | **FE Core·Offline 정비 및 20종 CSS 모듈 분리 (0204_014_18_02)**: §5.4.1/§5.4.2 20 CSS 분할 및 5청크 실측치(178.1KB gz) 반영, §6 `OFFLINE_ROUTES`/`?prod`/Core 유틸 규약 현행화 | Antigravity AI |
| **2026-11-14** | **v2.22** | **Phase 2 백엔드 확장 — TriggerRule 단일 스키마 + AUTO_FULL/AUTO_SELECT + ENV_PAUSED 통합**: §4.6 `ST_A20_TriggerRule_t` 신규 (`autoOff`/`motion` 폐기), §5.1.1.1~5.1.1.5 Session Type 5종·Trigger 5종·payload·응답·`PATCH /session/rule`·reason 확장, `MOTION_BLOCKED` 폐기 → `ENV_PAUSED(7)` 통합, Stop Reason `USER_STOP(11)`/`TEMP_LOW_STOP(12)`/`DI_LOW_STOP(13)` 신규 | Antigravity AI |
| **2026-11-10** | **v2.21** | **웹 UI/UX 인터랙션 고도화 및 컴포넌트 표준 사양 반영 (b3d06c2)**: §5.4.9 신설 — 모니터 '히스토리' 탭 전환 및 지그재그 타임라인/시간축 명세, 바람 스튜디오 하단 분리 액션바/2열 그리드/AI FAB 자동 숨김, AI 어시스턴트 세그먼트 컨트롤/2x2 예시 칩/가변 높이 입력창 규격화 | Antigravity AI |
| **2026-11-09** | **v2.20** | **Stage 10.1 결함 패치 및 하드웨어 백엔드 타이머 구현 (0204_013_20_02)**: 13대 도구 `set_timer` 확장, 하드웨어 타이머 REST API(`/api/v001/control/timer`) 3종 신설, Comfort 5상태 매트릭스 및 영구 안전 해제(`setAutoComfort(false)`), `EN_CT10_TRIGGER_AUTO_COMFORT=3` 반영 | Antigravity AI |
| **2026-11-09** | **v2.19** | **Stage 10 IA 재설계 및 Comfort 자동 모드 (0204_013)**: 대시보드 3탭(제어/환경/프리셋), 퀵타이머, 스케줄 간단모드, AI 코어 통합, Comfort 5분 자동모드 백엔드 REST API(`POST/GET /api/v001/comfort/auto`) 및 NVS 연동 사양 반영 | Antigravity AI |
| **2026-11-16** | **v2.19** | **Batch 1~4 최종 현행화 (0204_014)**: 5청크(`2CSS+3JS`) 번들·디렉토리·실측 크기 현행화, `cfg_userProfile`/`cfg_schedules`/`cfg_nvsSpec` `rule` 단일 스키마 및 케어 프리셋(`pet` 70, `baby` 80) 반영, Fresh Start 라우터 및 1024px 반응형/5×2 프리셋 그리드·3색 상태 밴드·이중축 차트 반영 | Antigravity AI |
| **2026-11-09** | **v2.18** | **PlatformIO 빌드 환경 사양 갱신**: 기본 타깃 esp32-s3-zero(4MB/2MB PSRAM) 및 서브 타깃 esp32-c3-zero(4MB/No-PSRAM) 활성화 사양 반영 | Antigravity AI |
| **2026-11-09** | **v2.17** | **AI 빠른 참조 §링크 강화 (Phase B)**: TOC anchor 기반 [§N.M](#anchor) 자동 변환, src/v0204/tools/enhance_index_links_0204.py 추가, --verify로 anchor 유효성 검증 | Antigravity AI |
| **2026-11-08** | **v2.16** | **Stage 9.1 2차 감사 19대 이슈 해결 및 데스크톱 내비게이션 사양 반영 (0204_012)**: Live 도구 선언 CT10_AI SSOT 단일 위임, 6대 AI 라우트 checkApiKey 보안 인가 및 요청 버퍼 단편화/빈본문 가드, Gemini REST parts object 스키마 준수, Session Snapshot Lock 순서 정합, TimerPanel stopSession 위임 및 set_timer 백엔드 동기화, Store 세션 정규화 `normalizeSession`, 모니터/나우플레잉/차트/스튜디오/스케줄러 결함 해소, 데스크톱 영구 사이드바 2열 그리드 레이아웃 `ADR-10` 등록 | Antigravity AI |
| **2026-11-08** | **v2.15** | **Stage 9 웹 UI/UX 레이아웃 표준화 및 인터랙션 고도화 사양 반영 (0204_012)**: 하단 뷰포트 레이아웃 스택 표준화(`--snw-fab-bottom: 76px➔124px`, `--snw-content-pb: 80px➔128px`), Z-index 계층 재정립(fab: 990, modal: 1100), 바람 스타일 5종 탭 44px 모바일 터치 접근성 규격화, Now Playing Bar 상세 확장 모달(`showNowPlayingDetailsModal`) 스펙, Studio 3대 물리 슬라이더 Override `[수동 튜닝됨]` 뱃지 및 `[기본값 원복]` 리셋 액션 스펙, AI 페이지 인라인 스타일 제거 및 정규 CSS 클래스화, 54개 JS 번들(119.3 KB Gzip) 실측 유지, ADR-9 등록 | Antigravity AI |
| **2026-11-06** | **v2.14** | **Stage 8 AI 제어 체계 및 Gemini Live 실시간 음성·비용 가드레일 사양 추가 (0204_011)**: REST 2-turn 프록시(`/ai/gemini`), Gemini Live 토큰/도구위임/비용 API 8종 명세(§5.1.4), 12개 안전 도구 및 15개 위험 명령 차단, 세션당 30분 상한(403) 및 일일 $0.50 비용 한도 NVS 영구화, 54개 JS 번들링 및 정적 자산 예산(118.1 KB Gzip) 현행화, ADR-7/ADR-8 등록 | Antigravity AI |
| **2026-11-05** | **v2.13** | **Phase 1~6 사양 현행화 및 전면 단일 규격화 (0204_010/011)**: UserProfile/Schedule `steps[]` 및 `repeatSegments`, `profileId` 단일 규격화(레거시 `segments` 완전 제거), `/state` Top-level `runtime` (NVS) 노출, `control.session` 확장 필드(`profileName`, `stepRemainSec`, `currentStepDurationMs`), `/control/override` 레거시 위임 및 `/simulation` 일원화, i18n CI Gate 자동화 | Antigravity AI |
| **2026-11-04** | **v2.12** | **Stage 1~7 구현 완료 및 프론트/백엔드 풀스택 아키텍처 사양 현행화 (0204_010)**: Step 기반 작곡 구조체(`ST_A20_Step_t`), Session FSM 엔진(3-State & 스마트 Resume), Now Playing Bar, Wind Studio 8스텝 작곡기, Profile 스케줄러 & 충돌 감지, 일본 기상청 표준 DI Comfort 기상 추천, 20바 Canvas EQ & Haptic 피드백, 5축 감성 레이더 & A/B 시뮬레이션 모달, 64-링버퍼 세션 회고 타임라인, 첫 방문 4단계 온보딩, ko/en 완전 다국어화, 47 JS + 18 CSS 번들링 및 실측 예산 갱신 | Antigravity AI |
| 2026-10-30 | v2.11 | **W10 REST 라우팅 Regex 제거, onNotFound Gzip 서빙 및 ArduinoJson v7 타입 검사 강화**: REST CRUD ID 라우트 `/:id` 파라미터 매핑 통일, Gzip 정적 파일 서빙 `onNotFound` 핸들러 전환으로 정규식 의존성 제거, ArduinoJson v7 `.containsKey` 폐기 및 `.is<T>()` 타입 검사 규격화, PlatformIO espressif32 @ 7.1.3 버전 고정 | Antigravity AI |
| 2026-10-28 | v2.10 | 프론트엔드-백엔드 동기화 파이프라인 및 오프라인 모듈 2분할 규격화 (SYNC-1~SYNC-3): `pio_gzip_0204.py` C++ Enum ➔ `000.const.js` 자동 주입, `998.offline_data_0204.js`(캐시 데이터)와 `998.offline_0204.js`(시뮬레이터) 분리 및 플래시 번들 제외, 대시보드 5종 스타일 탭(38px)+4x2 프리셋 그리드 및 슬라이더 실시간 연동, 모달 오버레이 격리 | Antigravity AI |
| 2026-10-28 | v2.9 | 웹 오프라인 어댑터 및 한/영 다국어 연동 규격 추가 (OFFLINE-1~OFFLINE-3): JS 35종 번들링 정정, Mock 데이터 10개 프리셋/5개 스타일 factors 동기화, 스케줄/프로필 한/영 병기 표기, 프리셋 관리 화면 실시간 i18n 번역 연동 | Antigravity AI |
| 2026-10-28 | v2.8 | Batch I — 바람 물리 제어 Override 전면 개편(OVR-1~OVR-4), adjust 폐기, JS 35종 번들링, 3대 슬라이더 및 한/영 다국어 정합성 현행화 | Antigravity AI |
| 2026-10-27 | v2.7 | Batch H — 웹 UI 모달/세그먼트 고도화(UI-1~UI-4) 및 오프라인 로더 동기화 규약(LOAD-1~LOAD-3) 명시 | Antigravity AI |
| 2026-10-26 | v2.6 | Batch G — §5.1 B-4 clear flag + B-5 Vary + C-3 보장, §6 JS/백엔드 규약 9건 추가 | Antigravity AI |
| 2026-10-21 | v2.5 | LittleFS `fe/dist`, JSON `_0204`, 프론트엔드 `_0204` 자산명, 듀얼 정적 라우팅, 신규 API(`/control/ack`, `/wifi/state`, `/ai/gemini` 등) 일괄 현행화 | Antigravity AI |
| 2026-10-21 | v2.4 | §5.4 신규 — 프론트엔드 자산 규격, 디렉토리, W10 정적 라우팅, `cfg_pages_0204.json` 스키마, 시간 필드 연계, 예산, v0204 하위 호환 | Antigravity AI |
| 2026-10-20 | v2.3 | §5.3 신규 (시간 필드 단위 규격 5종, 절대시각 변환, v0204 신규 필드, 금지 패턴, 전량 매트릭스) | Antigravity AI |
| 2026-10-20 | v2.2 | Batch A~F 반영: §1.1 리팩토링 이력, §3 0201 접미사 전면 갱신 + E-2 29파일 반영, §3.5 분할 원칙, §5.1 API 응답 필드, §6 매크로/Include 정책, §5.2 F-05 흐름 | Antigravity AI |
| 2026-10-19 | v2.1 | N-1~N-4, G-1~G-3 반영 | Antigravity AI |
| 2026-10-19 | v2.0 | v0204 승격 (Gzip 파이프라인 유지) | Antigravity AI |
| 2026-10-19 | v1.2 | 웹 에셋 개발 원본 분리 + 번들 + Gzip + W10 Gzip 서빙 | Antigravity AI |
| 2026-10-19 | v1.1 | 실제 파일명 체계, JSON 매핑 정비 | Antigravity AI |
| (초기) | v1.0 | 최초 정적 감사 기반 CBD 사양서 | 개발팀 |
