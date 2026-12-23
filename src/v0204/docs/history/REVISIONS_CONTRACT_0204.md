# CONTRACT_0204 개정 이력 (보관)

| 항목 | 값 |
|---|---|
| 원 문서 | `contracts/CONTRACT_0204.md` — "8. 개정 이력" 절 원문 |
| 이동 | 2026-12-23, `0204_019_30` P2 (통합 변경 이력 도입 — 설계 DS-05) |
| 성격 | 보관(현행 사양 아님). 이후 변경은 [CHANGELOG_0204.md](../CHANGELOG_0204.md) |
| 마지막 문서별 버전 | v3.19 |

## 8. 개정 이력

| 날짜 | 버전 | 변경 내용 | 작성자 |
|---|---|---|---|
| **2026-12-23** | **v3.19** | **제목 정리 (0204_019_23)**: 계약 문서 제목에서 버전 표기 제거(버전 원천 = 개정 이력 첫 행, `BL-024`). 락·태스크 경계 변경 없음(`/diag` `stack_hwm`은 `async_tcp` 자기 태스크 조회 — 락 불필요) | Claude Code |
| **2026-12-22** | **v3.18** | **규칙 스마트 쾌적 · AUTO 수동 전환 계약 (0204_019_10)**: §7.23 `[PAUSE-STOP-6]` 문구 정정("슬라이더/프리셋 조작" → 프리셋·스타일 변경 또는 오버라이드, 세기 슬라이더 제외, `type` 유지)과 구현 위치 명시 — 이전에는 계약만 있고 펌웨어 미구현. §7.24에 `[RULE-COMFORT-1~4]` 신설(평가 범위·주기, 세그먼트 실행 오버라이드 금지, 수동 변경 감지 락 컨텍스트, NVS 기록 빈도) | Claude Code |
| **2026-12-21** | **v3.17** | **정적 에셋 번들 구성 현행화 (0204_017 P4)**: §4.1 6항의 stale `P010_bundle_0204.js` 단일 파일 기술을 3 JS + 2 CSS 청크(esbuild Minify·결정적 gzip)와 내용 해시 캐시 버스팅(`?v=`)으로 정정. W10 서빙 계약·락·태스크 경계 변경 없음 | Claude Code |
| **2026-11-22** | **v3.16** | **WS Dirty Lock-Free 전환 & UX-3 야간 감광 비활성화 계약 반영**: `_dirty*` 4플래그 `s_stateMutex` → `std::atomic<bool>` lock-free(§4.1/§6 `consumeAllDirty` mutex 0회, `tickLoop` 재귀 데드락 방지), §7.13 `[UX-3]` `body.snw-night-mode` `filter: brightness(0.75)` 비활성화, `#/monitor` 3탭(`물리 차트`)·`/monitor/chart` 메뉴 연계 반영 | Antigravity AI |
| **2026-11-21** | **v3.15** | **FE 다국어 단일화·모달 타이머·온보딩 안전 계약 반영**: 프리셋/스타일/기본 프로필 7종 `SNW.I18n` 단일 헬퍼 경유 계약(하드코딩 금지), `999.app.js` `_modalCloseTimer` 취소 및 `998.overlay.onboarding.js` 중복/중간 취소 가드 계약 반영 | Antigravity AI |
| **2026-11-21** | **v3.14** | **AI 프록시 비동기 워커 계약 반영 (0204_015)**: §1 `T-ai` (`gemini_worker`, 10,240 B) 및 §2 `W10::s_aiJobMutex` 추가, `async_tcp` 내 동기 HTTPS 호출 금지 및 `s_keyBuf` 워커 전용화 계약 명시 | Antigravity AI |
| **2026-11-20** | **v3.13** | **하위 호환 제거 및 상수 SSOT 일원화 계약 반영**: `A20_resetWebPageDefault` 구버전 `P000_`/`P010_` 에셋 등록 제거, `P10_*`/`TM10_*` 호환 래퍼·`A20_Const_Sch` 미러 별칭·`autoOff/motion` deprecated 경고 제거, `A20_Const` 상수 일원화(NTP/TZ/Gemini/SoftAP/경로) | Antigravity AI |
| **2026-11-18** | **v3.12** | **FE/오프라인 AI·NowPlaying·AUTO_SELECT 계약 현행화 (0204_014_20/21)**: `CT10_Ctl_Ctl_0204.cpp` `AUTO_SELECT` `PLAYLIST` `hasExplicitRule` 조건부 `initRuleFromPayload` 계약, `040.api.js` `OFFLINE_ROUTES` AI 명시적 오류(`ok: false`), `999a.nowplaying.js` 멱등 초기화·표시명 일원화 계약 반영 | Antigravity AI |
| **2026-11-18** | **v3.11** | **Stage 12~13 웹 API 보안·안정화 계약 반영 (§7.25, 0204_014_19)**: `§3.1` 위반 4건 교정(`System`/`Network`/`WF10`), 단편화 body 단일 블록 누적(`WEB-BODY-1`), 이중 `send`/빈 body hang 방지(`WEB-BODY-2`), 단일 업로드/OTA 소유권 `s_uploadOwner`+`onDisconnect`(`WEB-UP-1`), `CRUD`·`Monitor` 정적 경로 상수화(`WEB-STR-1`) | Antigravity AI |
| **2026-11-17** | **v3.10** | **FE Core·Offline 정합성 및 20종 CSS 분리 계약 현행화 (0204_014_18_02)**: `040.api.js` `OFFLINE_ROUTES`·`998.offline_0204.js` `setActive()`/타이머 만료 동기화 및 Now Playing Bar 데스크톱 사이드바/Footer 여백 규약 확인 | Antigravity AI |
| **2026-11-14** | **v3.9** | **Phase 2 — Pause/Stop 이원화 + AUTO 위임 계약**: §3.1 `initRuleFromPayload` 화이트리스트 추가, §7.23 `PAUSE-STOP-1~9` 및 `RULE-LIVE-1` 신규 (히스테리시스·`pauseMask`·세션 스냅샷·AUTO 개입·유예·실시간 규칙 갱신), §7.24 `AUTO-1~6` 신규 (trigger 강제·base 고정·재평가·rule 스냅샷) | Antigravity AI |
| **2026-11-10** | **v3.8** | **웹 UI/UX 인터랙션 고도화 및 컴포넌트 격리 계약 (§7.22 UI-11~UI-13, b3d06c2)**: 모니터 히스토리 2단 지그재그 타임라인/시간축 규약(UI-11), 스튜디오 하단 분리 액션바 및 AI FAB 강제 은닉 규약(UI-12), AI 어시스턴트 세그먼트 컨트롤 및 자동 신축 입력창 규약(UI-13) 명시 | Antigravity AI |
| **2026-11-09** | **v3.7** | **Stage 10.1 하드웨어 백엔드 타이머 신뢰성 및 안전 계약 (§7.21 TIMER-1~TIMER-3, UI-10 갱신, 0204_013_20_02)**: 하드웨어 백엔드 타이머 신뢰성 계약(TIMER-1), 만료 시 Comfort 재기동 억제(TIMER-2: setAutoComfort(false)), 브라우저 동기 실패 경고(TIMER-3), Comfort 5상태 매트릭스 UI-10 명시 | Antigravity AI |
| **2026-11-09** | **v3.6** | **Stage 10 IA 재설계 및 Comfort 자동 모드 (0204_013)**: §7.20 COMFORT-1(AutoOff 래치 억제), COMFORT-2(락 획득 순서 준수), UI-10(Now Playing 자동 배지 표출) 동시성 및 안전 계약 추가 | Antigravity AI |
| **2026-11-09** | **v3.5** | **AI 빠른 참조 §링크 강화 (Phase B)**: TOC anchor 기반 [§N.M](#anchor) 자동 변환, src/v0204/tools/enhance_index_links_0204.py 추가, --verify로 anchor 유효성 검증 | Antigravity AI |
| **2026-11-08** | **v3.4** | **Stage 9.1 2차 통합 감사 19대 이슈 해결 및 계약 규약 신설 (§7.18 AUDIT2-1~AUDIT2-5, 0204_012)**: AI Live 토큰 및 경로 인증 보안 강화(checkApiKey 6대 라우트 강제 및 본문 단편화 가드), Gemini 도구 선언 CT10_AI SSOT 단일 위임, Gemini REST parts object 스키마 준수, 프론트엔드 세션 스토어 정규화 헬퍼(`normalizeSession`) 탑재, 데스크톱 영구 사이드바 그리드 규약(ADR-10) 명시 | Antigravity AI |
| **2026-11-08** | **v3.3** | **Stage 9 웹 UI/UX 레이아웃 표준화 및 인터랙션 고도화 계약 신설 (§7.17 UI-5~UI-8, 0204_012)**: 모바일 하단 뷰포트 레이아웃 스택 표준화(NowPlaying 연동 FAB/토스트 동적 부상 및 스크롤 끝단 가림 해소), 바람 스타일 탭 44px 터치 접근성 보장, Now Playing Bar 상세 확장 모달 규약, 물리 Override 상태 가시화 및 원클릭 복원 규약 명시 | Antigravity AI |
| **2026-11-08** | **v3.2** | **통합 감사 28대 이슈 해결 및 계약 규약 신설 (§7.16 AUDIT-1~6, 0204_012)**: FactoryReset SPA 단일 스키마, AI CRUD 헬퍼 위임, T-async getRootSnapshot 원자 캡처, T-loop WS 0-클라이언트 가드, C10 begin 실패 시 Recovery AP 폴백 및 런타임 설정 자동 적용, SSOT 자동 대조 CI 게이트 규약 명시 | Antigravity AI |
| **2026-11-06** | **v3.1** | **Stage 8 AI 제어 및 Gemini Live 실시간 음성 안전 계약 (§7.15 AI-1~AI-6)**: 15종 위험 명령 원천 차단, Tool Calling FSM 위임, 30분 세션 상한 및 403 차단, NVS 4키 일일 비용 가드레일, AudioWorklet 16k/24k 인라인 스트리밍 및 Barge-in Flush, 30초 프롬프트 캐싱 계약 명시, 개정 이력 위치 정상화 | Antigravity AI |
| **2026-10-30** | **v2.9** | **W10 REST 라우팅 Regex 의존성 제거, onNotFound Gzip 서빙 및 ArduinoJson v7 파싱 계약 (§7.14 ROUTE-1~3)**: `/:id` 기반 REST 라우팅 통일, `onNotFound` 핸들러 기반 `/html_v0204/` Gzip 정적 서빙, ArduinoJson v7 `.is<T>()` 타입 안전성 계약 명시 | Antigravity AI |
| 2026-10-28 | v2.8 | 프론트엔드-백엔드 동기화 및 오프라인 2분할 계약 추가 (§7.9 SYNC-1~SYNC-3): `CT10_Ctl_0204.h` Enum ➔ `000.const.js` 자동 주입, `998.offline_data_0204.js` 분리 및 플래시 제외, 대시보드 프리셋/스타일 슬라이더 동기화, 모달 오버레이 격리 | Antigravity AI |
| 2026-10-28 | v2.7 | 웹 오프라인 어댑터 및 한/영 다국어 연동 규약 추가 (§7.8 OFFLINE-1~OFFLINE-3): Mock 데이터 10개 프리셋/5개 스타일 factors 동기화, `/control/override` 인터셉트, 스케줄/프로필 한/영 병기 표기, 프리셋 관리 목록 실시간 i18n 반영 | Antigravity AI |
| 2026-10-28 | v2.6 | Batch I — §7.7 바람 물리 제어 Override 전면 개편 (OVR-1~OVR-4), adjust 폐기, 3대 물리 제어 슬라이더 및 한/영 다국어 정합성 현행화 | Antigravity AI |
| 2026-10-27 | v2.5 | Batch H — §7.6 프론트엔드 오프라인 로딩 및 부트스트랩 동기화 계약 추가 (LOAD-1~LOAD-2) | Antigravity AI |
| 2026-10-26 | v2.4 | Batch G — §4 3행 추가, §7.4 27건 감사 신규, §7.5 B-2 위반 수정 화이트리스트 확정, index.html 통일 및 레거시 호환 제거 | Antigravity AI |
| 2026-10-21 | v2.3 | 정규식 라우트(`html_v0204|html_v3`), 듀얼 폴백 서빙, `P010_bundle_0204.js`, `CT10::ackEventState` 일괄 현행화 | Antigravity AI |
| 2026-10-20 | v2.2 | Batch A~F 반영: §2.1 D-4 atomic, §4 A-2/F-2/F-3/D-1 매트릭스, §4.2~§4.4 신규, §7.3 A-1~F-10 통합 | Antigravity AI |
| 2026-10-19 | v2.1 | N-1~N-4, G-1~G-3 현행화 | Antigravity AI |
| 2026-10-19 | v2.0 | v0204 승격 + (v1.2의 Gzip 서빙 계약 유지) | Antigravity AI |
| 2026-10-19 | v1.2 | W10 Gzip 서빙, I-6 번들 | Antigravity AI |
| 2026-10-19 | v1.1 | 심볼/시그니처 동기화 | Antigravity AI |
| (초기) | v1.0 | 최초 정적 감사 기반 계약서 | 개발팀 |
