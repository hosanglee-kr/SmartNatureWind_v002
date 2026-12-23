# 마일스톤 (MILESTONES_0204)

| 항목 | 값 |
|---|---|
| 성격 | 보관 — 문서 재정비(`0204_019_30`) 때 현행 문서에서 옮긴 이력성 절. 현행 사양이 아님 |
| 경로 기준 | `src/v0204/docs/` |

## SPEC §1.1 리팩토링 이력

### 1.1 리팩토링 이력 (Batch A~G & Stage 1~7)

- **A** (P0): FIXED self-heal 무한 재호출 차단, CT10 캡슐화 위임, checkApiKey null 방어
- **B** (SSOT): 버전 상수, 화이트리스트, SemVer, NVS 키 상수화, preset 기본값
- **C** (매직넘버): S10 물리 상수, A00 WDT/loop, WF10 백오프, 시간 sanity
- **D** (성능): WS mutex 배치, String 할당 최소화, atomic 전환, 고정 배열
- **E** (Dead Code): 미사용 include, 주석 레거시, saveToFile 제거
- **E-2** (분할): 29파일 (W10 Routes 6분할, TM10 .cpp, Sch/UzProf/WindDc 5분할, CT10_Ctl 4분할, A40 IO)
- **F** (로직): Factory reset NVS 초기화, POST/PATCH 헬퍼, Logger INFO, profile fall-through 차단
- **G** (P0/P1): USB CDC 타임아웃(C-1), 프리셋 마운트 순서(C-2), PIR holdSec 단일 판정(C-3), 업로드 stale 핸들(C-4), 라우터 재진입 가드(C-5), NVS 단일 커밋(B-1/B-7), async_tcp getRootSnapshot(B-2/B-9), RFC 7231 q-value(B-5), in-memory 복구(B-11), OTA abort(B-12), LED 범위 검증(B-13), 프론트 0값 보존/XSS/API Key 보안(NEW-C1~U4)
- **H** (Stage 1~7 / 0204_010): Step 작곡 데이터 모델(`ST_A20_Step_t`), Session FSM 엔진(`IDLE`/`PLAYING`/`PAUSED`) 및 5분/30분 스마트 Resume, Now Playing Bar, Wind Studio 8스텝 작곡기, Profile 스케줄러 & 충돌 감지, 일본 기상청 표준 DI Comfort 기상 추천, 20바 Canvas EQ & Haptic 피드백, 5축 감성 레이더 & A/B 시뮬레이션 모달, 64-링버퍼 세션 회고 타임라인, 첫 방문 4단계 온보딩, ko/en 완전 다국어화, 48 JS + 18 CSS 번들링 및 세션 자동종료 TimerPanel 구현
- **I** (Stage 8 / 0204_011): AI 제어 체계 확립 (REST 2-turn 프록시 `/api/v001/ai/gemini`, Gemini Live 실시간 양방향 음성 웹소켓 프록시 및 도구 위임 브리지 `/api/v001/ai/live-*`, 12대 안전 Tool Calling 디스패처, 15종 위험 시스템 명령 원천 차단, 세션당 30분 상한(403) 및 일일 비용($0.50) 가드레일 NVS 4키 누적, AudioWorklet 16kHz PCM16 송신 & 24kHz 저지연 재생 Barge-in 큐, Web Speech STT/TTS 및 웨이크워드 감지, 전역 플로팅 AI 바텀시트 `999b.ai-sheet.js`, AI Studio `290.page.ai.js`, 54 JS 번들링)
- **J** (Stage 9 / 0204_012): 웹 UI/UX 전면 레이아웃 표준화 및 인터랙션 고도화 (하단 뷰포트 레이아웃 스택 CSS 변수화, Now Playing 연동 AI FAB/Toast 동적 부상 76px➔124px 및 본문 하단 스크롤 가림 해소 80px➔128px, Z-index 계층 재정립, 바람 스타일 5종 탭 44px 모바일 터치 접근성 규격화, Now Playing Bar 상세 확장 모달 `showNowPlayingDetailsModal` 구현, Studio 3대 물리 슬라이더 Override `[수동 튜닝됨]` 뱃지 및 `[기본값 원복]` 리셋 액션 탑재, AI 페이지 인라인 스타일 제거 및 정규 CSS 클래스화, 54 JS 번들 119.3 KB / 18 CSS 번들 14.7 KB 실측 유지)
- **K** (Stage 9.1 / 0204_012 2차 감사 19대 이슈 해결 및 데스크톱 내비게이션 ADR-10 확립): P0 6건, P1 8건, P2 5건 결함 패치 (Live 도구 선언 CT10_AI SSOT 위임, 6대 AI 라우트 checkApiKey 보안 인가 가드, 단편화/빈본문 가드, Gemini REST parts object 스키마 준수, Session Snapshot Lock 순서 정합, TimerPanel stopSession 위임 및 set_timer 백엔드 동기화, Store 세션 정규화 `normalizeSession`, 모니터/나우플레잉/차트/스튜디오/스케줄러 결함 해소, 데스크톱 1024px 영구 사이드바 2열 그리드 레이아웃 `ADR-10` 탑재)
