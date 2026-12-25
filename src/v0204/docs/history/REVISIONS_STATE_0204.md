# STATE_0204 개정 이력 (보관)

| 항목 | 값 |
|---|---|
| 원 문서 | `contracts/STATE_0204.md` — "9. 개정 이력" 절 원문 |
| 이동 | 2026-12-23, `0204_019_30` P2 (통합 변경 이력 도입 — 설계 DS-05) |
| 성격 | 보관(현행 사양 아님). 이후 변경은 [CHANGELOG_0204.md](../CHANGELOG_0204.md) |
| 마지막 문서별 버전 | v3.20 |

## 9. 개정 이력

| 날짜 | 버전 | 변경 내용 | 작성자 |
|---|---|---|---|
| **2026-12-23** | **v3.20** | **제목 정리 (0204_019_23)**: 계약 문서 제목에서 버전 표기 제거(버전 원천 = 개정 이력 첫 행, `BL-024`). 상태·Writer 변경 없음(`/diag` `stack_hwm`은 저장 상태가 아닌 요청 시 계산값) | Claude Code |
| **2026-12-22** | **v3.19** | **규칙 스마트 쾌적 런타임 · AUTO 수동 전환 소유권 (0204_019_10)**: §1에 `_session.trigger`(수동 전환 Writer `markUserManualChange`)·`triggerRt.rc*`(규칙 스마트 쾌적 런타임, 실행 단위 수명) 행 추가, `_session.autoSwitchReason` Writer에 `tickRuleComfort` 추가. §2.5.2 `trigger` 열거값 4·5 보완(기존 누락) | Claude Code |
| **2026-12-22** | **v3.18** | **AI 프록시 Job 슬롯 상태 명세 보완 (0204_018) — 동작 변경 없음**: §1 `s_aiJob` 소유권 행, §5.1 상태 전이표·조회 응답·불변식 신설(0204_015 구현 기준 문서화). 타 계약 문서 변경 없음 | Claude Code |
| **2026-12-21** | **v3.17** | **FE 세션 상태 경합 수정 보완 (0204_017 P6)**: §6.4.4에 진행 중 재호출 규칙 추가 — `refreshNow()`가 진행 중 재호출을 기존 요청에 합치지 않고 종료 후 새 GET 1회 재조회(`_fetch` GET dedupe로 조작 이전 요청이 재사용돼 v3.16 판정이 우회되던 경우, CI에서 재발 실측) | Claude Code |
| **2026-12-21** | **v3.16** | **FE 세션 상태 경합 수정 (0204_017 P5)**: §6.4.4 신설 — `StoreBridge.refreshNow()`가 요청 이후 `/ws/state`를 수신하면 늦게 도착한 `GET /state` 응답을 폐기(정지·reset 결과가 오래된 스냅샷으로 되돌아가는 경합, CI 온라인 E2E에서 실측). 펌웨어 FSM·단일 Writer 무변경 | Claude Code |
| **2026-12-21** | **v3.15** | **도구 체계 개정 (0204_017 P4) — 상태 계약 변경 없음**: FE 빌드 파이프라인(esbuild Minify·결정적 gzip·내용 해시 캐시 버스팅·번들 예산 `strict`) 개정에 따른 CBD 6문서 동시 개정 기록. RunCtx FSM·단일 Writer·위임 플래그·AutoOff 래치 무변경 | Claude Code |
| **2026-11-22** | **v3.14** | **`_dirty*` 4플래그 Lock-Free(`std::atomic<bool>`) 전환 반영**: §1/§6.3 `markDirty()`·`consumeAllDirty()`의 `s_stateMutex` 의존 제거(`acquire`/`release`/`acq_rel`, `tickLoop` 내 재귀 데드락 해소) | Antigravity AI |
| **2026-11-21** | **v3.13** | **FE 세션 정규화·초기 상태 동기화 규약 반영**: `060.store.js` `normalizeSession()` `active` 추론 규약(`s.active !== undefined ? Boolean(s.active) : true`), `StoreBridge.start()` 초기 `refreshNow()`, `999a.nowplaying.js` 초기 `render()` 보장 명시 | Antigravity AI |
| **2026-11-21** | **v3.12** | **AI 프록시 비동기 Job 상태 소유권 반영 (0204_015)**: §8 `W10_Web_Gemini_0204.cpp` Job 슬롯(`IDLE`/`RUNNING`/`DONE`/`ERROR`, 30s TTL) 및 `s_aiJobMutex` 소유권 추가 | Antigravity AI |
| **2026-11-20** | **v3.11** | **시간·네트워크 상수 SSOT 및 하위 호환 정리 확인**: `TM10` 기본 서버 `kr.pool.ntp.org`·TZ `Asia/Seoul` `A20_Const` 상수 일원화 및 `TM10_*` 전역 호환 함수 제거 확인 (FSM 상태/전이 변경 없음) | Antigravity AI |
| **2026-11-18** | **v3.10** | **FE/오프라인 AI·NowPlaying·AUTO_SELECT 상태 규약 현행화 (0204_014_20/21)**: `AUTO_SELECT` `PLAYLIST` 실행 시 프로필 고유 `rule` 보존(`hasExplicitRule` 없을 때 덮어쓰기 방지), `#/ai` 뷰 상태 `body.is-ai-page` 추가, `998.offline_0204.js` `AUTO_SELECT` 센서 기반 스타일 상태 전이 반영 | Antigravity AI |
| **2026-11-18** | **v3.9** | **Stage 12~13 웹 API 상태 소유권 현행화 (0204_014_19)**: §1 `s_uploadOwner` 단일 업로드/OTA 점유 상태(`onDisconnect` 자동 해제) 추가, `/ai/execute-action` 응답 `session.type`(숫자)+`typeName`(문자열) 계약 통일 | Antigravity AI |
| **2026-11-17** | **v3.8** | **FE Core·Offline 클라이언트 상태 정합성 반영 (0204_014_18_02)**: `SNW.Offline.active`/`setActive()` 단일 진실 소스, `runtime.control.profileMode` 통합, `runtime.timer` 만료 시 `AUTOOFF_STOPPED(5)`/`AUTOOFF_TIMER(9)` 전이, `snw:levelchange` 상태 동기화 | Antigravity AI |
| **2026-11-14** | **v3.7** | **Phase 2 — Pause/Stop 이원화 + ENV_PAUSED 통합**: §1 `runCtx.pauseReason`/`triggerRt.pauseMask`/`_session.rule`/`pauseBypassUntilMs`/`autoSwitchReason` 필드 추가, §2.1 `ENV_PAUSED(7)` 신규 & `MOTION_BLOCKED` 제거, §2.2 `checkTriggers` 우선순위 재정의, §7.4 신규 (Pause/Stop reason enum, `pauseMask` 래치, `autoOffRt`→`triggerRt` 이관) | Antigravity AI |
| **2026-11-10** | **v3.6** | **웹 UI/UX 클라이언트 상태 관리 및 히스토리/스튜디오 격리 규정 (b3d06c2)**: 모니터 '히스토리' 탭의 타임라인 레인 분기(lane 0/1) 순수 뷰 상태 격리, Wind Studio 진입 시 바텀바 뷰 상태와 AI FAB 토글 상태 무결성 확인, `SNW.CFG.LS_KEY` 내 AI 키 통합에 따른 단일 클라이언트 상태 소유권 보장 | Antigravity AI |
| **2026-11-09** | **v3.5** | **Stage 10.1 결함 패치 및 하드웨어 백엔드 타이머 구현 (0204_013_20_02)**: `runtimeAutoOff` 백엔드 소유권 확장, `EN_CT10_TRIGGER_AUTO_COMFORT=3` 세션 트리거 추가, 타이머 만료 시 정지 사유 9번(AUTOOFF_TIMER) 및 `setAutoComfort(false)` 부수효과 명세, 13개 안전 도구 현행화 | Antigravity AI |
| **2026-11-09** | **v3.4** | **Stage 10 IA 재설계 및 Comfort 자동 모드 (0204_013)**: §1 `s_autoComfortEnabled` NVS 소유권 및 접근 매트릭스 명세 반영 | Antigravity AI |
| **2026-11-09** | **v3.3** | **AI 빠른 참조 §링크 강화 (Phase B)**: TOC anchor 기반 [§N.M](#anchor) 자동 변환, src/v0204/tools/enhance_index_links_0204.py 추가, --verify로 anchor 유효성 검증 | Antigravity AI |
| **2026-11-08** | **v3.2** | **통합 감사 28대 이슈 해결 상태 정합성 반영 (0204_012)**: 오프라인 FSM 종료 이유 'POWER_OFF' ➔ 'NONE' C++ SSOT 일치, `ST_A20_ScheduleSegment_t` 독립 구조체 유지로 오버로드 충돌 방지, `_persistOffTimeLastYday` 리셋 무결성 보장, `C10_Config_Sch_Internal_0204.h` 안전 인라인 브릿지 명세 | Antigravity AI |
| **2026-11-06** | **v3.1** | **Stage 8 AI 제어 및 Live 음성 상태 소유권 반영**: §1 3행 확장(`s_aiDailyUsage`, `s_promptCache`, `runtimeAutoOff`), §8 분할 소유권에 AI 프롬프트/액션/라우트 모듈 3종 추가, 자정 리셋 및 30분 상한 상태 수명주기 명시 | Antigravity AI |
| **2026-11-05** | **v3.0** | **Phase 1~6 통합 (v0204_011) — Session 위임 엔진 반영**: §1 5행 확장 (`_session`, `_pausedExec`, `profileName`, `currentStepStartMs`, `runCtx.state` vs `_session.state`), §2.5 신규 (Session FSM ↔ runCtx FSM 관계, ADR-1), §6.4 신규 (Pause/Resume/Stop 위임 라이프사이클, Smart Resume). | Antigravity AI |
| 2026-10-27 | v2.5 | Batch H 웹 UI 고도화/오프라인 로더 동기화 상태 무결성 확인 (C++ FSM 변경 없음) | Antigravity AI |
| 2026-10-26 | v2.4 | **Batch G — §1 M10 `_state.pirActive` 판정 규약 명시, §3.1 신규 (C-3 타임라인)** | Antigravity AI |
| 2026-10-21 | v2.3 | AutoOff 래치 해제 엔드포인트 `/control/ack` (`HTTP_API_CTL_ACK`) 명시 및 현행화 | Antigravity AI |
| 2026-10-20 | v2.2 | Batch A~F 반영: §1 `_dirty*`/`s_staConnected` atomic 명시, §2.4 F-5 profile fall-through, §3 S10 상수, §4 WF10 C-7/C-8/D-4, §6.3 D-1 배치, §7 AutoOff, §8 E-2 분할 상태 소유권 신규 | Antigravity AI |
| 2026-10-19 | v2.1 | N-1, G-2/G-4, N-3 현행화 | Antigravity AI |
| 2026-10-19 | v2.0 | v0204 승격 + (v1.2의 번들 상태 규격 유지) | Antigravity AI |
| 2026-10-19 | v1.2 | `_0204` 상태 규격 동기화 | Antigravity AI |
| 2026-10-19 | v1.1 | Enum/변수명 동기화, `_persistOffTimeLastYday` 추가 | Antigravity AI |
| (초기) | v1.0 | 최초 정적 감사 기반 상태 명세 | 개발팀 |
