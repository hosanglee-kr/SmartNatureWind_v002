# TEST_PLAN_0204 개정 이력 (보관)

| 항목 | 값 |
|---|---|
| 원 문서 | `contracts/TEST_PLAN_0204.md` — "7. 개정 이력" 절 원문 |
| 이동 | 2026-12-23, `0204_019_30` P2 (통합 변경 이력 도입 — 설계 DS-05) |
| 성격 | 보관(현행 사양 아님). 이후 변경은 [CHANGELOG_0204.md](../CHANGELOG_0204.md) |
| 마지막 문서별 버전 | v4.16 |

## 7. 개정 이력

| 날짜 | 버전 | 변경 내용 | 작성자 |
|---|---|---|---|
| **2026-12-23** | **v4.16** | **진단·자원 계측 회귀 (0204_019_23)**: §1 L9~L11 범위 T-114~T-178, §4 매트릭스 L13(T-178) 행, `e2e_stage8_4.py --suite` 옵션·`SNW_API_KEY` 안내(`BL-025`), 계약 문서 제목에서 버전 표기 제거(버전 원천 = 개정 이력 첫 행, `BL-024`) | Claude Code |
| **2026-12-22** | **v4.15** | **규칙 스마트 쾌적 회귀 반영 (0204_019_10)**: §1 L9~L11 범위 T-114~T-177로 갱신(기존 표기 T-156은 §3.8 T-158~T-168 누락), §2 L12 계층 추가, §4 매트릭스에 L12(T-158~T-177) 행 추가. T-166 기대값 정정(`type` 유지) | Claude Code |
| **2026-12-21** | **v4.14** | **도구 릴리스 게이트 추가 (0204_017 P5)**: §6 게이트 체크리스트에 `G-12.1 UNIT`(7/7, mock-reset 포함)·`G-12.2 E2E_SRC`(24/24)·`G-12.3 E2E_DIST`(28/28)·`G-12.4 E2E_ONLINE`(9/9, Mock 세션 FSM·상태 경합 회귀·설정 저장·fault·reset) 추가, §9.2 승인 조건 범위를 G-7.0~G-12.4로 확장(장치 불필요 자동 게이트이며 실기 회귀 대체 아님 명시) | Claude Code |
| **2026-12-21** | **v4.13** | **도구 준비·번들 URL 현행화 (0204_017 P4)**: §3.3에 Python 3.11·Node ≥ 20·`npm ci`(esbuild·playwright)·`run_unit_0204.py`·UI E2E 원본/배포본 준비 절차 추가. 분할 파일 T-9·T-11·T-29(L1_L5), L6_L8 번들 URL, L9_L11 `pageAssets[]` 확인 항목의 stale `P010_bundle_0204.js`/`P000_common_0204.css`를 5청크(`app_core/app_ui/app_pages_0204.js`, `common_base/common_pages_0204.css`)·`?v=` 내용 해시 확인으로 정정 | Claude Code |
| **2026-12-21** | **v4.12** | **도구 체계 통폐합 경로 현행화 (0204_017 P1)**: 실기·UI 자동화 스크립트 경로를 `src/v0204/test/` → `src/v0204/tools/test_device/`·`test_e2e/`로 갱신, 인덱스·분할 파일 직접 편집 + `enhance_index_links_0204.py --verify` 운영으로 전환(`split_test_plan_0204.py` 폐기). 회귀 항목·판정 기준 변경 없음 | Claude Code |
| **2026-11-22** | **v4.11** | **실시간 WS 풍속/차트 스트리밍·`reduced-motion` EQ·모니터 3탭 실기기 검증 반영**: `/ws/state`(4.5s 7프레임)·`/ws/chart`(4.5s 4프레임) 송신, `prefers-reduced-motion: reduce` EQ 누적 렌더, `body.snw-night-mode` 해제, `#/monitor` `📈 물리 차트` 탭 및 `check_i18n.py --strict` (`ko=602/en=602`) 실기기 검증 완료 반영 | Antigravity AI |
| **2026-11-21** | **v4.10** | **FE 다국어·온보딩·Now Playing 즉시 동기화 실기 검증 반영**: 온보딩 4단계 완주/취소, 한/영 전환 시 프리셋·스타일·플레이리스트·Now Playing Bar·환경 추천 표시, 플레이리스트 재생 직후 즉시 동기화 검증 완료 반영 | Antigravity AI |
| **2026-11-21** | **v4.9** | **AI 프록시 비동기 워커 검증 기준 반영 (0204_015)**: `TEST_PLAN_L9_L11_0204.md` T-114 `POST 202` + `GET ?jobId=` 폴링 및 `async_tcp` 무블로킹(`/state < 50ms`) 기준 반영 | Antigravity AI |
| **2026-11-20** | **v4.8** | **NTP 기본 서버(`kr.pool.ntp.org`)·정적 캐시(`86400s`) 검증 기준 현행화**: `TEST_PLAN_L6_L8_0204.md` T-94 기대값 `"kr.pool.ntp.org"` 갱신 및 `max-age=86400` 기준 반영 | Antigravity AI |
| **2026-11-18** | **v4.7** | **FE/오프라인 AI·NowPlaying·AUTO_SELECT 보완 검증 기준 반영 (0204_014_20/21)**: Now Playing Bar 자동 초기화 및 시나리오/모드명 일치, `#/ai` 모바일 레이아웃·`.snw-ai-fab` 비노출, 오프라인 AI 키워드 폴백(타이머 우선), `AUTO_SELECT` 매회 base 모달·`PLAYLIST` 규칙 보존, `check_i18n.py --strict` (`ko=601/en=601`) 검증 반영 | Antigravity AI |
| **2026-11-18** | **v4.6** | **Stage 12~13 웹 API 보안·안정화 검증 기준 반영 (0204_014_19)**: 정적 MIME(`nosniff`+`endsWith`)·missing `404`·`Cache-Control`, `requireApiKey` 401/`W10_USE_API_KEY`·WS 핸드셰이크, 4KB+ TCP 단편화 JSON POST, 빈 body `400`(`cost-reset` `200`/`control/mode` form), `1MB` 초과 `413`, 동시 업로드/OTA `429` 검증 항목 현행화 | Antigravity AI |
| **2026-11-17** | **v4.5** | **FE Core·Offline 정비 및 20종 CSS 분리 검증 결과 반영 (0204_014_18_02)**: `e2e_ui_browser_check_0204.cjs` 24/24 PASS, Core 스모크 10/10(`?prod` 포함) 및 `check_i18n.py --strict` (`ko=597/en=597`) 통과 반영 | Antigravity AI |
| **2026-11-14** | **v4.4** | **Phase 2 — L12 회귀 (T-158~T-168)**: `ENV_PAUSED` 진입/해제, `TempLow`/`DiLow` PAUSE/STOP 이원화, `AUTO_FULL`/`AUTO_SELECT` 세션, AUTO 중 사용자 개입, PIR 시작 유예(T-167), `PATCH /session/rule`(T-168) 11건 신규 (`TEST_PLAN_L9_L11_0204.md` §3.8, `test/e2e_phase2.py`) | Antigravity AI |
| **2026-11-10** | **v4.3** | **웹 UI/UX 인터랙션 고도화 검증 절차 반영 (T-156, b3d06c2)**: L11 계층에 T-156(모니터 히스토리 지그재그 타임라인/시간축, Wind Studio 하단 분리 액션바 및 AI FAB 자동 은닉, AI 어시스턴트 세그먼트/스마트 입력창 검증) 반영 | Antigravity AI |
| **2026-11-09** | **v4.2** | **Stage 10.1 결함 패치 및 하드웨어 백엔드 타이머 검증 항목 반영 (0204_013_20_02)**: L11 계층 T-154-FE(Comfort 5상태 매트릭스) 강화 및 T-155(하드웨어 타이머 브라우저 종료 후 단독 만료/재기동 차단 E2E) 추가 | Antigravity AI |
| **2026-11-09** | **v4.1** | **Stage 10 IA 재설계 및 Comfort 자동 모드 (0204_013)**: L9~L11 레이어에 T-153(Dashboard 3탭), T-154(Comfort 자동모드 백엔드), T-154-FE(Comfort UI 토글/배지) 반영 | Antigravity AI |
| **2026-11-09** | **v4.0** | **3분할 (Phase C)**: T-1~T-45 → `TEST_PLAN_L1_L5_0204.md`, T-46~T-113 → `TEST_PLAN_L6_L8_0204.md`, T-114~T-152 → `TEST_PLAN_L9_L11_0204.md`. 본 문서는 개요/매트릭스/게이트/트러블슈팅 인덱스로 전환. `src/v0204/tools/split_test_plan_0204.py` 자동 생성 | Antigravity AI |
| **2026-11-09** | **v3.5** | **AI 빠른 참조 §링크 강화 (Phase B)**: TOC anchor 기반 [§N.M](#anchor) 자동 변환, src/v0204/tools/enhance_index_links_0204.py 추가, --verify로 anchor 유효성 검증 | Antigravity AI |
| **2026-11-08** | **v3.4** | **Stage 9 웹 UI/UX 레이아웃 표준화 및 인터랙션 회귀 절차 신설 (§3.7 T-149~T-152)**: 모바일 하단 뷰포트 레이아웃 스택 및 FAB/Toast 동적 부상 검증(T-149), 메인 콘텐츠 스크롤 하단 여백 연동(T-150), 바람 스타일 5종 탭 44px 모바일 터치 접근성(T-151), Now Playing Bar 상세 확장 모달 및 Wind Studio Override 원복 액션 검증(T-152), §1.1 L11 계층, §7 L11 회귀 매트릭스, §9.1 G-11.1 릴리스 게이트 추가 | Antigravity AI |
| **2026-11-08** | **v3.3** | **통합 감사 28건 회귀 절차 신설 (§3.6 T-121~T-148)**: P0 긴급 안전성 5건(T-121~T-125), P1 기능 결함 10건(T-126~T-135), P2 정합성 13건(T-136~T-148), §1.1 L10 계층, §7 L10 회귀 매트릭스, §9.1 G-10.1~G-10.4 릴리스 게이트 신설 및 `validate_contracts.py` SSOT 자동 대조 CI 연계 | Antigravity AI |
| **2026-11-06** | **v3.2** | **Stage 8 AI 제어 및 Gemini Live 실시간 음성 회귀 절차 신설 (§3.5 T-114~T-120)**: REST 2-turn, 15종 위험 명령 차단, Live 토큰/30분 상한, Tool Calling 위임, 일일 비용 NVS 누적, AudioWorklet/Barge-in, 오프라인 Mock 검증 절차 및 자동화 E2E 스크립트(`test/e2e_stage8_4.py`) 연계 명시 | Antigravity AI |
| **2026-11-06** | **v3.1** | **Schedule 단일 규격 정합 & 세션 타이머 회귀 절차 신설 (v0204_011)**: §3.4 T-113 (세션 타이머 SNW.TimerPanel 동작 및 NowPlaying 연동) 신규 추가, Schedule의 profileId 단일 실행 재검증, L8 회귀 세트 24건 확장. | Antigravity AI |
| 2026-11-05 | v3.0 | **Phase 1~6 통합 (v0204_011) 회귀 절차 신설**: §3.4 T-90~T-112 (23건) 신규, §1.1 L8 계층 추가, §7 회귀 매트릭스 확장 (L8 행 + 필수 세트 29→39건), §8 트러블슈팅 20건 추가 (ADR-2 단일 규격 반영). | Antigravity AI |
| 2026-10-28 | v2.8 | 웹 오프라인 어댑터 및 한/영 다국어 연동 검증 반영: §3.3 T-73 (1건) 신규, §8 트러블슈팅 매트릭스 T-73 추가, §9.1 G-9.2 릴리스 게이트 추가 | Antigravity AI |
| 2026-10-28 | v2.7 | **Batch I 바람 물리 파라미터 직접 지정 (Override) 모델 및 UI 고도화 반영**: §3.3 T-70~T-72 (3건) 신규, §1.1 L7 계층 추가, §7 회귀 매트릭스 확장(필수 26→29건), §8 트러블슈팅 매트릭스 T-70~T-72 추가, §9.1 G-9.1 릴리스 게이트 추가 | Antigravity AI |
| 2026-10-27 | v2.6 | **Batch H 웹 UI/오프라인 로더 반영**: §8 트러블슈팅 매트릭스 T-68(모달/세그먼트 2열 그리드 및 Undo 복원 검증), T-69(로컬 오프라인 감지 및 동기 로드 가드 검증) 신규 추가 | Antigravity AI |
| 2026-10-26 | v2.5 | **Batch G 코드 재검토 반영**: §3.1 T-46~T-50 (C-1~C-5 P0 5건) 신규, §3.2 T-51~T-67 (B-1~B-13, NEW-C1~U4 P1 17건) 신규. §1.1 L6 계층 추가. T-1/T-3/T-9 판정 기준 보강(C-3/B-1/B-5 영향). §7 매트릭스 확장(필수 13→26건). §8 트러블슈팅 16건 추가. §9 G-8 게이트 신규 | Antigravity AI |
| 2026-10-21 | v2.4 | `cfg_motion_0204.json`, `P010_*_0204.*` 자산명, 리다이렉트 기대값 일괄 현행화 | Antigravity AI |
| 2026-10-21 | v2.3 | 프론트엔드 v0204 SPA 통합: T-29~T-35 (7건) 신규, T-36~T-40 정적 감사 확장, T-41~T-45 부하/안정성 신규, §7 매트릭스 재구성 (L1~L5 계층), §8 트러블슈팅 SPA 항목 추가, §9 Phase 7 릴리스 게이트 신규 | Antigravity AI |
| 2026-10-20 | v2.2 | Batch A~F 반영: T-14~T-28 신규 15건 추가, §D 트러블슈팅 확장, §C 매트릭스 재정렬 | Antigravity AI |
| 2026-10-19 | v2.1 | N-1 (T-10), G-1 (T-11), G-2/G-4 (T-12), N-3 (T-13) 신규 | Antigravity AI |
| 2026-10-19 | v2.0 | v0204 승격 | Antigravity AI |
| 2026-10-19 | v1.2 | T-9 (번들/Gzip 무결성) | Antigravity AI |
| 2026-10-19 | v1.1 | curl/jq 표준화, 소스 파일명 갱신 | Antigravity AI |
| (초기) | v1.0 | T-1~T-8 | 개발팀 |
