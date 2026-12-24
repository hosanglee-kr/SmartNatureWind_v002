# 문서 색인 (README_0204)

| 항목 | 값 |
|---|---|
| 계층 | L0 색인·이력 |
| 목적 | 스펙·계약·검증 문서 세트의 입구 — 문서 목록, 정의 소유, 변경 영향, 폴더 규칙, 모듈·기능 지도, 용어집 |

재편 전 절 번호(예: `SPEC §5.1.4`)로 찾을 때는 [history/MOVE_MAP](history/MOVE_MAP_0204.md) 또는 `python tools/md_links.py where "<옛 위치>"`를 쓴다. 충돌하면 정의 소유 문서([§2](#2-정의-소유-표))가 우선한다(D-14).

## 목차

1. [문서 목록·역할·소유 대상](#1-문서-목록역할소유-대상)
2. [정의 소유 표](#2-정의-소유-표)
3. [변경 영향 매트릭스](#3-변경-영향-매트릭스)
4. [계층·폴더 규칙](#4-계층폴더-규칙)
5. [모듈↔파일 지도](#5-모듈파일-지도)
6. [기능 → 관련 절 지도](#6-기능--관련-절-지도)
7. [용어집](#7-용어집)

## 1. 문서 목록·역할·소유 대상

| 계층 | 문서 | 역할 | 소유 대상 |
|---|---|---|---|
| L0 | [README_0204.md](README_0204.md) | 이 색인 | 문서 목록·정의 소유 표·영향 매트릭스·용어집 |
| L0 | [CHANGELOG_0204.md](CHANGELOG_0204.md) | 문서 세트의 유일한 변경 이력(세트 버전 `CBD vX.Y`) | 변경 경위·버전 |
| L1 | [SPEC_0204.md](specification/SPEC_0204.md) | 시스템·하드웨어·모듈·설정 스키마·FE 자산·화면 규격 | 핀맵·파일 역할·설정 JSON·NVS 키·제어 규칙·FE 자산·명명 |
| L1 | [API_0204.md](specification/API_0204.md) | REST·WebSocket 규격 | 엔드포인트·요청·응답·상태 코드·WS 채널·시간 필드 |
| L1 | [ADR_0204.md](specification/ADR_0204.md) | 아키텍처 결정 기록 | ADR 번호·결정·근거 |
| L2 | [FLOW_0204.md](contracts/FLOW_0204.md) | 처리 순서(시퀀스)·예외/폴백 | 부팅·루프·위임·세션·AI 시퀀스 |
| L2 | [STATE_0204.md](contracts/STATE_0204.md) | 상태 소유권·FSM | 단일 Writer·상태·전이 우선순위·Pause/Stop Reason |
| L2 | [CONTRACT_0204.md](contracts/CONTRACT_0204.md) | 동시성 경계·공유 자원·활성 규약 | 태스크·락 인벤토리·락 순서·위임 패턴·규약 ID |
| L2 | [BUDGET_0204.md](contracts/BUDGET_0204.md) | 시간·메모리·번들 예산과 실측 | WCET·스택·RAM/Flash·FE 번들 상한 |
| L3 | [TEST_PLAN_0204.md](verification/TEST_PLAN_0204.md) | 검증 계층·게이트·회귀 매트릭스·T-항목 카탈로그 | T-ID·판정 |
| L3 | [TEST_MANUAL_L1_L5_0204.md](verification/TEST_MANUAL_L1_L5_0204.md) · [TEST_MANUAL_L6_L8_0204.md](verification/TEST_MANUAL_L6_L8_0204.md) · [TEST_MANUAL_L9_L11_0204.md](verification/TEST_MANUAL_L9_L11_0204.md) | 수동·미구현 T-항목 절차 | 계층별 절차 |
| 보관 | [MOVE_MAP_0204.md](history/MOVE_MAP_0204.md) | 재편 전 위치 → 새 위치 이동 대응표(`python tools/md_links.py where "<옛 위치>"`) | — |
| 보관 | [AUDIT_LOG_0204.md](history/AUDIT_LOG_0204.md) | 해결된 감사 이력 | — |

- `history/`에는 문서별 옛 개정 이력(`REVISIONS_*`), 마일스톤, 이동 대응표, 이전 스펙 통폐합 대응표를 둔다. 현행 사양이 아니며 그래프·형식 검사 대상이 아니다.
- `manual/`(사용자 문서)·`introduce/`(소개 자료)는 개발 계약 문서가 아니다.

## 2. 정의 소유 표

한 대상의 필드·값·조건은 소유 문서 한 곳에만 정의한다. 다른 문서는 한두 줄 요약과 링크만 둔다.

| 대상 유형 | 정의 소유 | 다른 문서에서의 표기 |
|---|---|---|
| REST/WS 엔드포인트·요청·응답 필드 | `API_0204.md` 자원 절 | 경로 + 링크(`/api/v001/state` → API §4.1) |
| 설정 파일·NVS 스키마, 상수, 핀맵, 파일 역할 | `SPEC_0204.md` | 키 이름 + 링크 |
| FSM 상태·전이·우선순위, 상태 소유(단일 Writer), 위임 플래그 | `STATE_0204.md` | 상태 이름 + 링크 |
| 태스크·코어 배치, 락 인벤토리·획득 순서, 공유 자원 경계 | `CONTRACT_0204.md` | 락 이름(`CT10::s_stateMutex` 같은 한정 표기) + 링크 |
| 시퀀스(부팅·루프·위임·AI·업로드 …) | `FLOW_0204.md` | 시퀀스 이름 + 링크 |
| 시간·메모리·Flash·스택·번들 예산 값과 실측 | `BUDGET_0204.md` | 값을 다시 적지 않고 링크 |
| 설계 결정과 근거 | `ADR_0204.md` | ADR 번호 |
| 시험 항목·판정 | 시험 코드(T-ID) + `TEST_PLAN` 카탈로그 | T-ID |
| 파일 역할·제공 기능 | 소스 머리 주석(요약은 SPEC §3) | 파일명 |
| 변경 경위·버전 | `CHANGELOG_0204.md` | 본문에 쓰지 않음 |

## 3. 변경 영향 매트릭스

계약에 닿는 변경은 아래 "반드시 갱신" 문서를 같은 커밋에서 고치고, `CHANGELOG`에 1행을 남긴다(`python src/v0204/tools/commit_contracts_0204.py --add-revision "<요약>" --targets "<문서 §>" --refs <그룹>`). 커밋 직전 검사(`--dry-run --strict`)는 계약 문서를 고쳤는데 `CHANGELOG` 행이 없으면 실패한다.

| 변경 유형 | 반드시 갱신 | 해당 시 갱신 | 공통 |
|---|---|---|---|
| API 추가·변경 | `API` | `CONTRACT`(새 락·태스크 경계), `BUDGET`(WCET·응답 크기), `FLOW`(새 시퀀스) | 시험 코드(T-ID) + 카탈로그 재생성, `CHANGELOG` 1행 |
| 설정·NVS 스키마 변경 | `SPEC` | `API`(노출 필드), `BUDGET`(메모리) | 〃 |
| FSM 상태·전이 변경 | `STATE`, `FLOW` | `API`(상태 코드 노출), `CONTRACT`(소유·락) | 〃 |
| 락·태스크·동시성 변경 | `CONTRACT` | `FLOW`, `BUDGET`(스택) | 〃 |
| 예산·실측 갱신 | `BUDGET` | — | 〃 |
| 설계 결정 | `ADR` | 영향받는 소유 문서 | 〃 |
| 파일 추가·역할 변경 | 소스 머리 주석, `SPEC` §3 | 이 색인 §5 | 〃 |

## 4. 계층·폴더 규칙

| 계층 | 폴더 | 문서 | 규칙 |
|---|---|---|---|
| L0 | `docs/` | 색인·변경 이력 | 메타 표(`계층`·`목적`)와 본문만 |
| L1 스펙 | `docs/specification/` | SPEC·API·ADR | 무엇을 제공하는가. 절 번호는 재편 때 다시 매길 수 있다 |
| L2 계약 | `docs/contracts/` | FLOW·STATE·CONTRACT·BUDGET | 지켜야 할 경계·순서·예산. **기존 절 번호를 다시 매기지 않는다**(결번 허용, 새 절은 끝에) |
| L3 검증 | `docs/verification/` | TEST_PLAN·TEST_MANUAL | 시험 항목·절차 |
| 보관 | `docs/history/` | 옛 이력·마일스톤·대응표 | 현행 아님 |

- L1~L3 문서 머리: `# 제목` → 메타 표(`계층`·`목적`·`소유 대상`·`세트 버전`) → `## AI 빠른 참조` → `## 목차` → `## 1. …`. 제목·본문에 버전·시점 태그를 쓰지 않는다(경위는 `CHANGELOG`). 형식 검사: `python src/v0204/tools/test_unit/check_doc_format_0204.py`
- 정의 절에는 첫 문단 다음 줄에 `**대상 코드**: <표기> · <표기>`를 둔다(지식 그래프 `defines` 연결). 표기: 파일 `` `파일명` ``, 메서드 `` `CL_X::method()` ``, 여러 파일에 있는 정적 심볼 `` `모듈::이름` ``
- 문서 사이 링크는 `docs/` 안에서 상대 경로. 절 참조 표기는 `<문서 약칭> §<번호>`(예: `STATE §2`)
- 크기 상한(경고): 문서 40KB, `##` 절 12KB

## 5. 모듈↔파일 지도

파일별 역할은 [SPEC §3](specification/SPEC_0204.md#3-모듈-구성)이 원천이다. 이 표는 모듈에서 주 계약 절로 가는 길만 둔다.

| 모듈 | 파일 접두 | 역할 요약 | 파일 목록 | 주 계약 절 |
|---|---|---|---|---|
| A00 | `main.cpp`, `A00_Main_0204` | 부팅·메인 루프 | [SPEC §3.1](specification/SPEC_0204.md#31-코어상수유틸) | [FLOW §1](contracts/FLOW_0204.md#1-부팅-시퀀스-a00_init)·[§2](contracts/FLOW_0204.md#2-메인-루프-파이프라인-a00_run) |
| A20·A22·A23 | `A20_Const_*`, `A22_Com_Lookup`, `A23_Com_ResetCfg` | 상수·구조체·룩업·기본값 리셋 | [SPEC §3.1](specification/SPEC_0204.md#31-코어상수유틸) | [SPEC §4](specification/SPEC_0204.md#4-설정nvs-스키마) |
| A30·A40 | `A30_LED`, `A40_Com_Utils*` | 상태 LED·유틸·원자 파일 IO | [SPEC §3.1](specification/SPEC_0204.md#31-코어상수유틸) | [SPEC §4.6](specification/SPEC_0204.md#46-파일-루트-구조로드저장) |
| C10 | `C10_Config_*` | 설정 로드·저장·CRUD·스냅샷 | [SPEC §3.2](specification/SPEC_0204.md#32-설정-관리-c10) | [CONTRACT §3.1](contracts/CONTRACT_0204.md#31-g_a20_config_root-생명주기-핵심-cbd-계약)·[SPEC §4](specification/SPEC_0204.md#4-설정nvs-스키마) |
| CT10 | `CT10_Ctl_*`, `CT10_Monitor` | 제어 FSM·세션·트리거·쾌적·WS·AI 도구·모니터 | [SPEC §3.3](specification/SPEC_0204.md#33-중앙-제어-ct10) | [STATE §2](contracts/STATE_0204.md#2-ct10-메인-제어-상태머신-7-state-fsm)·[CONTRACT §5](contracts/CONTRACT_0204.md#5-락-획득-순서-및-데드락-방지) |
| D10·M10·N10·P10 | `D10_Logger`, `M10_MotionLogic`, `N10_NvsManager`, `P10_PWM_ctrl` | 로거·PIR·NVS·PWM | [SPEC §3.4](specification/SPEC_0204.md#34-주변-모듈) | [SPEC §4.10](specification/SPEC_0204.md#410-nvs-런타임-저장소)·[STATE §3.1](contracts/STATE_0204.md#31-m10-모션-감지-상태) |
| S10·S20 | `S10_Simul_*`, `S20_WindSolver` | 바람 물리 시뮬·파라미터 해석 | [SPEC §3.4](specification/SPEC_0204.md#34-주변-모듈) | [STATE §3](contracts/STATE_0204.md#3-s10-시뮬레이션-물리-엔진-상태)·[FLOW §12](contracts/FLOW_0204.md#12-바람-물리-파라미터-해석-및-override-파이프라인-s20_resolvewindparams) |
| TM10·WF10 | `TM10_TimeMg`, `WF10_WiFiMgr` | 시간 동기화·Wi-Fi | [SPEC §3.4](specification/SPEC_0204.md#34-주변-모듈) | [STATE §4](contracts/STATE_0204.md#4-wf10-wi-fi-상태머신)·[§5](contracts/STATE_0204.md#5-tm10-시간-동기화-상태) |
| W10 | `W10_Web_*` | 웹 서버·REST·WS·정적 서빙·AI 프록시 | [SPEC §3.4](specification/SPEC_0204.md#34-주변-모듈) | [API](specification/API_0204.md)·[CONTRACT §4](contracts/CONTRACT_0204.md#4-태스크-경계별-함수-호출-매트릭스) |
| FE | `fe/src/html_v0204/js/*`, `css/*` | 웹 UI(SPA) | [SPEC §5.2](specification/SPEC_0204.md#52-소스-디렉터리-구조)·[§5.3](specification/SPEC_0204.md#53-js-파일-번호-체계) | [SPEC §5.5](specification/SPEC_0204.md#55-하단-뷰포트-레이아웃-스택)~[§5.8](specification/SPEC_0204.md#58-오프라인-어댑터부트스트랩) |
| 도구 | `src/v0204/tools/*`, `tools/*` | 빌드·검사·그래프 | `src/v0204/tools/README.md` | [BUDGET §8.5](contracts/BUDGET_0204.md#85-예산-대비-실측-판정) |

## 6. 기능 → 관련 절 지도

기능 하나를 바꿀 때 열 절이다. 시험 항목은 [TEST_PLAN](verification/TEST_PLAN_0204.md) 카탈로그에서 대상 코드로 찾는다. 대상 코드는 각 절의 `**대상 코드**:` 줄이 원천이다.

| 기능 | 정의(스펙) | 계약 | 시퀀스 | 예산 |
|---|---|---|---|---|
| 세션 시작·일시정지·정지 | [API §4.3](specification/API_0204.md#43-post-sessionstart)·[§4.9](specification/API_0204.md#49-세션-제어) | [STATE §2.5](contracts/STATE_0204.md#25-session-fsm--runctx-fsm-관계-adr-1)·[CONTRACT §5.1](contracts/CONTRACT_0204.md#51-session-위임-락-순서-adr-1) | [FLOW §4.1](contracts/FLOW_0204.md#41-session-위임-시퀀스-adr-1) | [BUDGET §2](contracts/BUDGET_0204.md#2-looptask-wcet-예산-a00_run) |
| 규칙(타이머·온도·DI·PIR) | [SPEC §4.2](specification/SPEC_0204.md#42-triggerrule) | [STATE §7.4](contracts/STATE_0204.md#74-pause-reason-및-stop-reason)·[CONTRACT §7.23](contracts/CONTRACT_0204.md#723-pausestop-이원화-결정-규칙) | [FLOW §4.1](contracts/FLOW_0204.md#41-session-위임-시퀀스-adr-1) | [BUDGET §2](contracts/BUDGET_0204.md#2-looptask-wcet-예산-a00_run) |
| Comfort 자동·규칙 스마트 쾌적 | [API §4.7](specification/API_0204.md#47-comfort-자동-모드)·[SPEC §4.11](specification/SPEC_0204.md#411-제어-규칙) | [CONTRACT §7.20](contracts/CONTRACT_0204.md#720-comfort-자동-모드-동시성-규약)·[§7.24](contracts/CONTRACT_0204.md#724-auto_full--auto_select-위임-계약) | [FLOW §7.1](contracts/FLOW_0204.md#71-comfort-자동-모드-5분-주기-평가-및-시작-시퀀스)·[§7.2](contracts/FLOW_0204.md#72-규칙-스마트-쾌적-평가-및-사용자-수동-변경-처리) | [BUDGET §2](contracts/BUDGET_0204.md#2-looptask-wcet-예산-a00_run) |
| 하드웨어 타이머 | [API §4.8](specification/API_0204.md#48-하드웨어-타이머) | [CONTRACT §7.21](contracts/CONTRACT_0204.md#721-하드웨어-백엔드-타이머-신뢰성-및-안전-계약-timer-1timer-4) | [FLOW §14.4](contracts/FLOW_0204.md#144-하드웨어-백엔드-타이머-기동-및-자동-정지-파이프라인) | — |
| 설정 저장·재적용 | [SPEC §4.5](specification/SPEC_0204.md#45-설정-재적용reload-정책)·[API §5](specification/API_0204.md#5-configcrud) | [CONTRACT §3.1](contracts/CONTRACT_0204.md#31-g_a20_config_root-생명주기-핵심-cbd-계약)·[STATE §6.1](contracts/STATE_0204.md#61-f-05-pending-reload) | [FLOW §3](contracts/FLOW_0204.md#3-설정-재로드reload-위임-시퀀스-f-05) | [BUDGET §2](contracts/BUDGET_0204.md#2-looptask-wcet-예산-a00_run) |
| AI 프록시·Live 음성 | [API §7](specification/API_0204.md#7-ai) | [CONTRACT §7.15](contracts/CONTRACT_0204.md#715-ai-제어-및-실시간-음성-안전-계약-ai-1ai-6)·[STATE §5.1](contracts/STATE_0204.md#51-w10-ai-프록시-job-슬롯-상태머신) | [FLOW §13](contracts/FLOW_0204.md#13-ai-제어-및-gemini-live-실시간-음성-시퀀스) | [BUDGET §3](contracts/BUDGET_0204.md#3-async_tcp-wcet) |
| 진단·스택 측정 | [API §2.4](specification/API_0204.md#24-진단-get-diag) | — | — | [BUDGET §5](contracts/BUDGET_0204.md#5-freertos-스택-예산) |
| Wi-Fi·시간 동기화 | [API §3](specification/API_0204.md#3-network)·[§2.6](specification/API_0204.md#26-시간-설정) | [STATE §4](contracts/STATE_0204.md#4-wf10-wi-fi-상태머신)·[§5](contracts/STATE_0204.md#5-tm10-시간-동기화-상태) | [FLOW §5](contracts/FLOW_0204.md#5-wi-fi-연결재연결-f-01-f-02)·[§6](contracts/FLOW_0204.md#6-시간-동기화-sntp-콜백--다중-경로) | — |
| 모니터·차트 | [API §6](specification/API_0204.md#6-monitor) | [CONTRACT §7.11](contracts/CONTRACT_0204.md#711-모니터링-저장조회-계약-mon-1mon-3)·[§7.12](contracts/CONTRACT_0204.md#712-모니터링-cold-저장csv-계약-mon-4mon-5) | [FLOW §14.6](contracts/FLOW_0204.md#146-모니터-3탭실시간물리-차트히스토리-통합-및-monitorchart-메뉴-연계) | — |
| 업로드·OTA·정적 서빙 | [API §8](specification/API_0204.md#8-uploadotaui)·[SPEC §5.4](specification/SPEC_0204.md#54-정적-라우팅) | [CONTRACT §4.1](contracts/CONTRACT_0204.md#41-w10-정적-웹-에셋-서빙-계약)·[§7.25](contracts/CONTRACT_0204.md#725-웹-api-보안안정화-계약) | [FLOW §11](contracts/FLOW_0204.md#11-웹-에셋-빌드서빙-파이프라인) | [BUDGET §8.4](contracts/BUDGET_0204.md#84-http-요청-예산-spa) |
| FE 번들·화면 | [SPEC §5](specification/SPEC_0204.md#5-fe-자산화면-구성) | — | [FLOW §11](contracts/FLOW_0204.md#11-웹-에셋-빌드서빙-파이프라인)·[§14](contracts/FLOW_0204.md#14-웹-uiux-동적-뷰포트-레이아웃-및-인터랙션-흐름) | [BUDGET §8.5](contracts/BUDGET_0204.md#85-예산-대비-실측-판정) |

## 7. 용어집

한글 용어를 쓰고 첫 등장에 코드 식별자를 함께 적는다. 코드 식별자는 번역하지 않는다.

| 용어 | 뜻 | 코드 식별자 |
|---|---|---|
| 세트 버전 | 스펙·계약·검증 문서 세트 전체의 버전. 계약 변경 1건 = MINOR +1 | `CBD vX.Y` ([CHANGELOG](CHANGELOG_0204.md)) |
| 정의 소유 문서 | 한 대상의 필드·값·조건을 정의하는 유일한 문서 | [§2](#2-정의-소유-표) |
| 대상 코드 줄 | 정의 절이 가리키는 코드 표기 줄 | `**대상 코드**:` |
| 7상태 제어 FSM | 메인 제어 상태(IDLE·OVERRIDE·PROFILE_RUN·SCHEDULE_RUN·AUTOOFF_STOPPED·TIME_INVALID·ENV_PAUSED) | `EN_CT10_state_t`, `decideRunSource()`, `applyDecision()` |
| 세션(Session) | 사용자가 명시한 실행 단위의 API 응답용 미러. FSM 결정에 참여하지 않음 | `_session` (ADR-1) |
| Dirty 플래그 | 메모리만 바꾸고 저장·전송은 나중에 몰아서 하도록 표시 | `C10::s_dirtyflagSpinlock`, `markDirty()`, `consumeAllDirty()` |
| 지연 해제(Deferred Free) | 재로드 후 옛 설정 포인터를 3초 뒤 해제해 UAF 방지 | `queuePendingFree()`, `processPendingFree()` |
| 루트 스냅샷 | 설정 8포인터를 스핀락 안에서 한 번에 복사 | `CL_C10_ConfigManager::getRootSnapshot()` |
| Smart Resume | 일시정지 경과(<5분/5~30분/>30분)에 따라 이어가기·스텝 처음·1스텝부터 | `S_PAUSE_CONTINUE_MS`, `S_PAUSE_STEP_RESET_MS` |
| ENV_PAUSED 히스테리시스 | 진입 `< threshold`, 재개 `≥ threshold + hysteresis` | `tempLow`/`diLow.hysteresis` |
| AutoOff 래치 | STOP 조건 후 사용자 ACK 전까지 정지 유지 | `_autoOffLatched` |
| 수동 재개 유예 | ENV_PAUSED 수동 재개 후 1시간 PAUSE 판정 무시 | `triggerRt.pauseBypassUntilMs` |
| DI(불쾌지수) | 온습도 체감 지수, 4단계 쾌적도 | `getDiscomfortIndex()`, `getComfortLevel()` |
| 팬 3구간 곡선 | 요청 비율을 기동·쾌적·고출력 구간으로 나눠 보정 | `applyFanConfigCurve()` |
| 바람 위상 | CALM·NORMAL·STRONG 확률 전이 | `updatePhase()` |
| 발생률 확률 | `1 − e^(−λΔt)`로 틱 길이와 무관한 돌풍·열기포 빈도 | `S10_probFromRatePerSec()` |
| Warm/Cold 이력 | PSRAM 링버퍼(Warm) + 1시간마다 LittleFS 바이너리(Cold) | `CL_MON_Monitor` |
| 자정 넘김 분해 | `start>end` 스케줄을 두 구간으로 나눠 겹침 검사 | `C10_validateNoOverlapByDay()` |
| 위험 명령 차단 | AI 도구 이름 15개를 대소문자 무시로 거부 | `CT10_AI::isForbiddenAIFunction()` |
| 재연결 병합 | Wi-Fi 재연결 요청이 대기 중이면 합침 | `requestReconnect()`, `EN_WF10_REQ_COALESCED` |
| Recovery AP | 기본값 할당마저 실패할 때 띄우는 복구 전용 AP | `NatureWind_Recovery` |
