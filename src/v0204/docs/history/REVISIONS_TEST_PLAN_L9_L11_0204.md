# TEST_PLAN_L9_L11_0204 개정 이력 (보관)

| 항목 | 값 |
|---|---|
| 원 문서 | `contracts/TEST_PLAN_L9_L11_0204.md` — "개정 이력" 절 원문 |
| 이동 | 2026-12-23, `0204_019_30` P2 (통합 변경 이력 도입 — 설계 DS-05) |
| 성격 | 보관(현행 사양 아님). 이후 변경은 [CHANGELOG_0204.md](../CHANGELOG_0204.md) |
| 마지막 문서별 버전 | v1.10 |

## 개정 이력

| 날짜 | 버전 | 변경 내용 | 작성자 |
|---|---|---|---|
| **2026-12-23** | **v1.10** | **진단·자원 계측 (0204_019_23)**: §3.10 T-178(`/diag` `stack_hwm`, `--suite stack`) 신설, 상단 범위 T-114~T-178(기존 T-152 표기 낡음 정정)·빠른 참조 표 §3.8~§3.10 행, §3.5 `--suite`·`SNW_API_KEY` 안내(`BL-025`) | Claude Code |
| **2026-12-22** | **v1.9** | **규칙 스마트 쾌적 · AUTO 수동 전환 회귀 (0204_019_10)**: §3.9 신설 T-169~T-177(`e2e_phase2.py --suite 019`), T-166 판정을 계약 `[PAUSE-STOP-6]` 기준(`type` 유지)으로 정정 | Claude Code |
| **2026-12-21** | **v1.8** | **번들 자산 확인 항목 현행화 (0204_017 P4)**: T-121 `pageAssets[]` 판정의 stale `P010_bundle_0204.js`를 5청크로 정정 | Claude Code |
| **2026-12-21** | **v1.7** | **도구 체계 통폐합 경로 현행화 (0204_017 P1)**: Stage 8·Phase 2 실기 자동화(`test_device/`), Stage 9/10 UI 자동화(`test_e2e/`) 스크립트 경로 갱신. 판정 기준 변경 없음 | Claude Code |
| **2026-11-21** | **v1.6** | **FE 다국어·온보딩·Now Playing 즉시 동기화 실기 검증 기준 반영**: 온보딩 4단계 완주·중간 취소, 한/영 전환 시 프리셋/스타일/플레이리스트/Now Playing Bar/환경 추천 표시, 플레이리스트(`#/wind/playlist`) 재생 직후 Now Playing Bar 즉시 노출 검증 반영 | Antigravity AI |
| **2026-11-21** | **v1.5** | **AI 프록시 비동기 워커 검증 기준 반영 (0204_015)**: T-114 `POST 202` + `GET ?jobId=` 폴링, `429 ai_busy`, `async_tcp` 무블로킹(`/state < 50ms`) 판정 기준 반영 | Antigravity AI |
| **2026-11-14** | **v1.4** | **Phase 2 — L12 회귀 (T-158~T-168) 추가**: `ENV_PAUSED`, TempLow/DiLow PAUSE/STOP 이원화, `AUTO_FULL`/`AUTO_SELECT`, 사용자 개입, PIR 시작 유예(T-167), `PATCH /session/rule`(T-168) 반영 | Antigravity AI |
| **2026-11-10** | **v1.3** | **웹 UI/UX 인터랙션 고도화 검증 절차 신설 (T-156, b3d06c2)**: 모니터 히스토리 지그재그 타임라인/시간축, Wind Studio 하단 분리 액션바 및 AI FAB 자동 은닉, AI 어시스턴트 세그먼트/스마트 입력창 검증 절차 반영 | Antigravity AI |
| **2026-11-09** | **v1.2** | **Stage 10.1 하드웨어 백엔드 타이머 및 Comfort 5상태 검증 항목 추가**: T-154-FE 5상태 매트릭스/스위치 렌더링 강화, T-155(하드웨어 타이머 브라우저 종료 후 단독 만료 및 Comfort 재기동 차단 E2E) 신설 | Antigravity AI |
| 2026-11-09 | v1.1 | Stage 10 신규 검증 항목 T-153(Dashboard 3탭), T-154(Comfort 자동모드 백엔드), T-154-FE(Comfort UI 토글/배지) 추가 | Antigravity AI |
| 2026-11-09 | v1.0 | TEST_PLAN_0204.md에서 L9~L11 분할 (T-114~T-152). `src/v0204/tools/split_test_plan_0204.py` 자동 생성 | Antigravity AI |
