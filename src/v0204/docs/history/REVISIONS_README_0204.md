# README_0204 개정 이력 (보관)

| 항목 | 값 |
|---|---|
| 원 문서 | `contracts/README_0204.md` — "8. 개정 이력" 절 원문 |
| 이동 | 2026-12-23, `0204_019_30` P2 (통합 변경 이력 도입 — 설계 DS-05) |
| 성격 | 보관(현행 사양 아님). 이후 변경은 [CHANGELOG_0204.md](../CHANGELOG_0204.md) |
| 마지막 문서별 버전 | v2.20 |

## 8. 개정 이력

| 날짜 | 버전 | 변경 내용 | 작성자 |
|---|---|---|---|
| **2026-12-21** | **v2.20** | **개정 이력 자동화 도구 반영 (0204_017 P5)**: §4.2·§5.1에 `commit_contracts_0204.py --add-revision`(6문서 일괄 행 추가, 헤더 이름 열 매핑, 문서별 버전 +1 또는 `--rev-ver`, 원자적 기록, `--dry-run` 미리보기·`--revision-only`) 사용법·규칙·종료 코드 추가 | Claude Code |
| **2026-12-21** | **v2.19** | **도구 체계 현행화 (0204_017 P4)**: §5.2에 `run_unit_0204.py` 통합 정적 게이트와 번들 빌드 단계(Minify·결정적 gzip·예산 strict) 추가, §5.3 curl 예시의 stale `P010_bundle_0204.js` → `app_core_0204.js` 정정 | Claude Code |
| **2026-11-17** | **v2.18** | **FE Core·Offline 정비 및 20종 CSS 모듈 분리 반영**: `fe/src/html_v0204/css/` 20종 분할 및 5청크 번들·오프라인 정합성 현행화 | Antigravity AI |
| **2026-11-09** | **v2.17** | **PlatformIO 환경 갱신**: esp32-s3-zero 기본 및 esp32-c3-zero 활성화 검증 게이트 반영 | Antigravity AI |
| **2026-11-08** | **v2.16** | **Stage 9.1 2차 통합 감사 19대 이슈 해결 및 데스크톱 내비게이션 반영 (0204_012)**: Live 도구 선언 CT10_AI SSOT 단일 위임, 6대 AI 라우트 checkApiKey 보안 인가 및 요청 버퍼 단편화/빈본문 가드, Gemini REST parts object 스키마 준수, Session Snapshot Lock 순서 정합, TimerPanel stopSession 위임 및 set_timer 백엔드 동기화, Store 세션 정규화 `normalizeSession`, 모니터/나우플레잉/차트/스튜디오/스케줄러 결함 해소, 데스크톱 영구 사이드바 2열 그리드 레이아웃 `ADR-10` 반영 | Antigravity AI |
| **2026-11-08** | **v2.15** | **Stage 9 웹 UI/UX 레이아웃 표준화 및 인터랙션 고도화 반영 (0204_012)**: 하단 뷰포트 레이아웃 스택 표준화(`--snw-fab-bottom: 76px➔124px`, `--snw-content-pb: 80px➔128px`), Z-index 계층 재정립(fab: 990, modal: 1100), 바람 스타일 5종 탭 44px 모바일 터치 접근성 규격화, Now Playing Bar 상세 확장 모달, Studio 3대 물리 슬라이더 Override `[수동 튜닝됨]` 뱃지 및 `[기본값 원복]` 리셋 액션, 54개 JS 번들(119.3 KB Gzip) 실측치 유지 | Antigravity AI |
| **2026-11-08** | **v2.14** | **통합 감사 28대 이슈 전 항목 해소 및 SSOT 자동 대조 CI 구축 (0204_012)**: P0 5건, P1 10건, P2 13건 전 항목 패치 및 검증, PlatformIO 펌웨어 빌드 성공(RAM 100.5KB / Flash 1.36MB), SPA 프론트엔드 에셋 번들(118.3 KB Gzip) 동기화, `validate_contracts.py` 신규 CI 및 `pio_gzip_0204.py` 스테이징 게이트 통합, TEST_PLAN §3.6 (T-121~T-148) 28건 확장 반영 | Antigravity AI |
| **2026-11-06** | **v2.13** | **Stage 8 AI 제어 체계 및 Gemini Live 실시간 음성·비용 가드레일 반영 (v0204_011)**: REST 2-turn 프록시(`/ai/gemini`), Gemini Live 웹소켓 도구 위임 브리지 및 비용 API 8종 등록, 12대 안전 제어 도구 및 15종 위험 명령 차단, 30분 상한(403) 및 일일 $0.50 NVS 가드레일, AudioWorklet 16k 송신/24k 저지연 재생 Barge-in Flush, 전역 플로팅 AI 바텀시트, 54개 JS 번들링 및 실측치 갱신 | Antigravity AI |
| **2026-11-06** | **v2.12** | **Schedule 단일 규격 정합 & 레거시 슬림화 및 TimerPanel 신규 구현 (v0204_011)**: Schedule 트리거 단일 규격화(`segments`, `repeat*`, `autoOff`, `motion` 완전 제거 및 Profile 위임 상속), 자동화 4번째 탭 세션 타이머(`SNW.TimerPanel` & `SNW.TimerManager`) 신규 구현, 구버전 스케줄/프로파일 페이지(`220`, `230`) 경량 파사드 전환(75KB 번들 절감), PlatformIO 펌웨어 클린 빌드 검증(RAM 100.4KB / Flash 1.32MB 실측 최적화) | Antigravity AI |
| 2026-11-05 | v2.11 | **Phase 1~6 구현 완료 및 전면 단일 규격화 (0204_010/011)**: 세션 위임 엔진(Session Delegation Model, 물리 백업/복원), 하위 호환성 전면 배제 및 UserProfile/Schedule 단일 규격(`steps[]`, `repeatSegments`, `profileId`) 일원화, i18n 475키 DICT 완성 및 `check_i18n.py` CI Gate 파이프라인 통합, Preview 파사드 단일화(ADR-5), 오프라인 어댑터 정합(N-11~N-14, N-28), B-2 스냅샷 규약 철저 준수 | Antigravity AI |
| 2026-11-04 | v2.10 | **Stage 1~7 구현 완료 및 프론트/백엔드 풀스택 아키텍처 완성 (0204_010)**: Step 기반 작곡 데이터 모델, Session FSM 엔진(3-State & 스마트 Resume), Now Playing Bar, Wind Studio/Playlist, Profile 스케줄러 & 충돌 감지, 일본 기상청 표준 DI Comfort 기상 추천, 20바 Canvas EQ & Haptic 피드백, 5축 감성 레이더 & A/B 시뮬레이션, 64-링버퍼 세션 회고 타임라인, 첫 방문 4단계 온보딩, ko/en 완전 다국어화, 47 JS + 18 CSS 번들링 현행화 | Antigravity AI |
| 2026-10-30 | v2.9 | **웹 라우팅 안정화 및 빌드 툴체인/환경 규격화**: REST API 정규식 의존성 제거(`/:id`), `onNotFound` 기반 Gzip 정적 서빙 안정화, ArduinoJson v7 `.is<T>()` 타입 안전성 강화, PlatformIO `espressif32 @ 7.1.3` 고정 및 `-j 12` 병렬 빌드 규격화 | Antigravity AI |
| 2026-10-28 | v2.8 | 계약 문서 간 중복 통폐합 및 마일스톤 정리 (0204_008): C++ 소스 목록 SPEC §3 위임, 감사 이력 상세 CONTRACT §7 단일 SSOT화 및 마일스톤 요약표 전환, 오프라인 2분할/동기화 반영 | Antigravity AI |
| 2026-10-28 | v2.7 | **웹 오프라인 어댑터 및 한/영 다국어 연동 검증 반영**: Mock 데이터 10개 프리셋/5개 스타일 factors 동기화, `/control/override` 인터셉트, 스케줄/프로필 한/영 병기 표기, 프리셋 관리 화면 실시간 i18n 번역 연동 및 T-73 회귀 절차 수립 | Antigravity AI |
| 2026-10-28 | v2.6 | **Batch I — 바람 물리 파라미터 직접 지정 (Override) 모델 전면 개편 및 UI 고도화 (0204_007)**: adjust Delta 완전 폐기 및 0~100% 절대값 `override` 모델 도입(OVR-1), 대시보드 3대 물리 슬라이더 및 SLEEP 모드 연동(OVR-2), 세그먼트 편집 모달 Override 아코디언 및 순서 이동(▲/▼)(OVR-3), 물리 수치별 정량 가이드 및 35종 JS 번들링/완전 다국어화(OVR-4) | Antigravity AI |
| 2026-10-27 | v2.5 | **Batch H — 웹 UI 고도화 및 오프라인 로더 개선 (0204_006)**: 모달 Flexbox 구조화(UI-1), 세그먼트 2열 그리드(UI-2), 이중 스크롤 제거(UI-3), Undo 복원 보존(UI-4), 오프라인 로더 순서 최적화(LOAD-1), 부트스트랩 대기 가드(LOAD-2), JSON 탐색 최적화(LOAD-3). 총 7개 파일 수정 | Antigravity AI |
| 2026-10-26 | v2.4 | **Batch G — P0/P1 코드 재검토**: C-1~C-5 (크리티컬), NEW-C1/C2/U1~U4 (프론트), B-1~B-13 (백엔드/프론트 혼합). §3.4 신규 27건 테이블. 17개 파일 수정 | Antigravity AI |
| 2026-10-21 | v2.3 | `tools`, `fe/dist`, `_0204` 자산 및 curl 검증 경로 일괄 현행화 | Antigravity AI |
| 2026-10-20 | v2.2 | Batch A~F 반영: §1 디렉토리 트리 0201 접미사, §3 감사 이력 A~F 통합, §4.3 E-2 분할 원칙, §5.2 도구 4종, §6 Batch G 커밋 전략, §7 실측 자원 사용량 | Antigravity AI |
| 2026-10-19 | v2.1 | N-1~N-4, G-1~G-3 반영 | Antigravity AI |
| 2026-10-19 | v2.0 | v0204 승격 + (v1.2의 Gzip/번들/소스-배포 분리 유지) | Antigravity AI |
| 2026-10-19 | v1.2 | JS 번들/Gzip 파이프라인, 소스/배포 분리 | Antigravity AI |
| 2026-10-19 | v1.1 | 폴더 구조 현행화, 커밋 스크립트 경로 | Antigravity AI |
| (초기) | v1.0 | 최초 계약 문서 체계 수립 | 개발팀 |
