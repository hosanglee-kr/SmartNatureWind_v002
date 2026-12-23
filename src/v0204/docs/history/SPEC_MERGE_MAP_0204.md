# 이전 스펙 통폐합 대응표 (SPEC_MERGE_MAP_0204)

| 항목 | 값 |
|---|---|
| 성격 | 보관 — 문서 재정비(`0204_019_30` P3, REQ-09)에서 `docs/spec/0204-v001`(파일별 스펙 79)·`0204-v002`(기능 명세·CBD 사본)를 현행 문서로 통폐합한 대응. 원본은 `src_backup/v0204_backup/docs_spec/` |
| 처리 기준 | 옮김(현행 코드와 맞고 현행 문서에 없음) · 현행화(코드 기준으로 고쳐 옮김) · 이미 있음 · 원천은 코드(함수·멤버 목록 등) · 폐기(현행 없음) · 양식 차용 |
| 경로 기준 | `src/v0204/docs/` |

## 분석 시점 번호 → 최종 위치

분석 표의 `이동처`는 분석 시점의 제안 번호다. 최종 위치는 아래와 같다(반영 커밋은 `CHANGELOG` `CBD v5.1`~`v5.6` 행, `Req: REQ-09`).

| 분석 표기 | 최종 위치 |
|---|---|
| SPEC §4.1 파일별 루트 구조 · §4.2 로드·저장 규칙 · 스텝 미러 필드 | SPEC §4.6 |
| SPEC §4.3 검증·클램프·용량 | SPEC §4.7 |
| SPEC §4.4 schedules·userProfiles 규칙 · 자정 넘김 분해 | SPEC §4.8 |
| SPEC §4.5 windDict·webPage 제한 | SPEC §4.9 |
| SPEC §4.7 NVS 런타임 저장소 · APP-02 §4 NVS 매핑 | SPEC §4.10 |
| SPEC "제어 규칙"(신규) · 불쾌지수·팬 곡선·발생률 | SPEC §4.11 |
| SPEC §2 상태 LED | SPEC §2 |
| v001 "역할 요약 → SPEC §3" | SPEC §3.1~§3.4 역할 열 |
| STATE §2.2·§2.3·§1·§3·§4·§5·§7 | 같은 번호(STATE 현행화 커밋) |
| FLOW §1·§2·§2.1·§10 | 같은 번호(FLOW 현행화 커밋) |
| CONTRACT §2·§5·§6 | 같은 번호(CONTRACT 현행화 커밋) |
| API §n | API_0204 §n (API 흡수 커밋) |
| Master Index 용어집·추적 | README §6·§7 |

**미반영 '옮김' 행**: WebSocket 1틱 1채널 정책·CRUD 본문 예시·wifi scan/state 응답 필드(코드 미검증 — 다음 API 변경 때 확인), APP-03 상태 매트릭스·도메인별 장애 매트릭스 **형식 채택**(내용은 반영, 표 형식 전환은 보류), FLOW §10 로그 태그 열(보류).

## 1. v001 파일별 스펙 (79)

| v001 파일 | 처리 | 비고 |
|---|---|---|
| `A00_Main_0204.cpp.md` | 역할 요약 → SPEC §3 | 부팅 순서는 FLOW §1이 원천 |
| `A00_Main_0204.h.md` | 역할 요약 → SPEC §3 | — |
| `A20_Const_0204.h.md` | 역할 요약 → SPEC §3 | — |
| `A20_Const_Const_0204.h.md` | 역할 요약 → SPEC §3 | — |
| `A20_Const_Motion_0204.h.md` | 역할 요약 → SPEC §3 | — |
| `A20_Const_Sch_0204.h.md` | 역할 요약 → SPEC §3 | v001 요약이 일반론 → 현행화 |
| `A20_Const_Sys_0204.h.md` | 역할 요약 → SPEC §3 | 현행화 |
| `A20_Const_WS_0204.h.md` | 역할 요약 → SPEC §3 | — |
| `A20_Const_Wifi_0204.h.md` | 역할 요약 → SPEC §3 | 타입명 현행화 |
| `A22_Com_Lookup_0204.h.md` | 역할 요약 → SPEC §3 | 소스 머리 주석이 A23 내용으로 낡음(머리 주석 정비 때 반영) |
| `A23_Com_ResetCfg_0204.h.md` | 역할 요약 → SPEC §3 | — |
| `A30_LED_0204.h.md` | 역할 요약 → SPEC §3 | — |
| `A40_Com_Utils_0204.h.md` | 역할 요약 → SPEC §3 | 락 가드 규약은 CONTRACT가 원천 |
| `A40_Com_Utils_IO_0204.cpp.md` | 역할 요약 → SPEC §3 | `.bak.old` 현행화 |
| `C10_Config_0204.h.md` | 역할 요약 → SPEC §3 | 락 3종은 CONTRACT §2에 이미 있음 |
| `C10_Config_Core_0204.cpp.md` | 역할 요약 → SPEC §3 | — |
| `C10_Config_Extras_0204.cpp.md` | 역할 요약 → SPEC §3 | — |
| `C10_Config_Sch_CRUD_0204.cpp.md` | 역할 요약 → SPEC §3 | — |
| `C10_Config_Sch_Internal_0204.h.md` | 역할 요약 → SPEC §3 | — |
| `C10_Config_Sch_JSON_0204.cpp.md` | 역할 요약 → SPEC §3 | — |
| `C10_Config_Sch_LoadSave_0204.cpp.md` | 역할 요약 → SPEC §3 | — |
| `C10_Config_Sch_Util_0204.cpp.md` | 역할 요약 → SPEC §3 | v001에 역할 절 없음(코드로 작성) |
| `C10_Config_Sys_0204.cpp.md` | 역할 요약 → SPEC §3 | — |
| `C10_Config_UzProf_CRUD_0204.cpp.md` | 역할 요약 → SPEC §3 | — |
| `C10_Config_UzProf_Internal_0204.h.md` | 역할 요약 → SPEC §3 | — |
| `C10_Config_UzProf_JSON_0204.cpp.md` | 역할 요약 → SPEC §3 | — |
| `C10_Config_UzProf_LoadSave_0204.cpp.md` | 역할 요약 → SPEC §3 | — |
| `C10_Config_UzProf_Util_0204.cpp.md` | 역할 요약 → SPEC §3 | — |
| `C10_Config_WindDc_CRUD_0204.cpp.md` | 역할 요약 → SPEC §3 | — |
| `C10_Config_WindDc_Internal_0204.h.md` | 역할 요약 → SPEC §3 | — |
| `C10_Config_WindDc_JSON_0204.cpp.md` | 역할 요약 → SPEC §3 | — |
| `C10_Config_WindDc_LoadSave_0204.cpp.md` | 역할 요약 → SPEC §3 | — |
| `C10_Config_WindDc_Util_0204.cpp.md` | 역할 요약 → SPEC §3 | — |
| `CT10_Ctl_0204.h.md` | 역할 요약 → SPEC §3 | FSM은 STATE §2가 원천 |
| `CT10_Ctl_AIAction_0204.cpp.md` | 역할 요약 → SPEC §3 | — |
| `CT10_Ctl_AIPrompt_0204.cpp.md` | 역할 요약 → SPEC §3 | 계약 후보 2 |
| `CT10_Ctl_Basic_0204.cpp.md` | 역할 요약 → SPEC §3 | 트리거 기능 현행화 |
| `CT10_Ctl_Comfort_0204.cpp.md` | 역할 요약 → SPEC §3 | 규칙 스마트 쾌적 현행화 |
| `CT10_Ctl_Ctl_0204.cpp.md` | 역할 요약 → SPEC §3 | — |
| `CT10_Ctl_Ctl_Mode_0204.cpp.md` | 역할 요약 → SPEC §3 | — |
| `CT10_Ctl_Ctl_Ovr_0204.cpp.md` | 역할 요약 → SPEC §3 | — |
| `CT10_Ctl_Ctl_Seg_0204.cpp.md` | 역할 요약 → SPEC §3 | — |
| `CT10_Ctl_IOWS_0204.cpp.md` | 역할 요약 → SPEC §3 | — |
| `CT10_Ctl_StMG_0204.cpp.md` | 역할 요약 → SPEC §3 | 트리거·래치 기술이 낡음(Basic으로 이동) |
| `CT10_Monitor_0204.cpp.md` | 역할 요약 → SPEC §3 | 계약 후보 1 |
| `CT10_Monitor_0204.h.md` | 역할 요약 → SPEC §3 | 클래스명 현행화 |
| `D10_Logger_0204.h.md` | 역할 요약 → SPEC §3 | 계약 후보 3 |
| `M10_MotionLogic_0204.h.md` | 역할 요약 → SPEC §3 | `s_stateMutex`는 CONTRACT에 있음 |
| `N10_NvsManager_0204.cpp.md` | 역할 요약 → SPEC §3 | — |
| `N10_NvsManager_0204.h.md` | 역할 요약 → SPEC §3 | NVS 키 목록은 SPEC §4(NVS) 원천 확인 |
| `P10_PWM_ctrl_0204.h.md` | 역할 요약 → SPEC §3 | — |
| `S10_Simul_0204.h.md` | 역할 요약 → SPEC §3 | 계약 후보 4·5 |
| `S10_Simul_Const_0204.h.md` | 역할 요약 → SPEC §3 | — |
| `S10_Simul_Core_0204.cpp.md` | 역할 요약 → SPEC §3 | — |
| `S10_Simul_IO_0204.cpp.md` | 역할 요약 → SPEC §3 | — |
| `S10_Simul_Physic_0204.cpp.md` | 역할 요약 → SPEC §3 | — |
| `S20_WindSolver_0204.h.md` | 역할 요약 → SPEC §3 | — |
| `TM10_TimeMg_0204.cpp.md` | 역할 요약 → SPEC §3 | 계약 후보 6 |
| `TM10_TimeMg_0204.h.md` | 역할 요약 → SPEC §3 | — |
| `W10_Web_0204.h.md` | 역할 요약 → SPEC §3 | "40여 종" 등 개수 표현은 옮기지 않음 |
| `W10_Web_Const_0204.h.md` | 역할 요약 → SPEC §3 | 경로 목록은 API_0204가 원천 |
| `W10_Web_Gemini_0204.cpp.md` | 역할 요약 → SPEC §3 | `gemini_worker`·`s_aiJobMutex`는 CONTRACT에 있음 |
| `W10_Web_Routes_0204.cpp.md` | 역할 요약 → SPEC §3 | — |
| `W10_Web_Routes_AILive_0204.cpp.md` | 역할 요약 → SPEC §3 | — |
| `W10_Web_Routes_CRUD_0204.cpp.md` | 역할 요약 → SPEC §3 | — |
| `W10_Web_Routes_Comfort_0204.cpp.md` | 역할 요약 → SPEC §3 | — |
| `W10_Web_Routes_Config_0204.cpp.md` | 역할 요약 → SPEC §3 | — |
| `W10_Web_Routes_Control_0204.cpp.md` | 역할 요약 → SPEC §3 | 라우트 목록 현행화 |
| `W10_Web_Routes_Monitor_0204.cpp.md` | 역할 요약 → SPEC §3 | 라우트 목록 현행화 |
| `W10_Web_Routes_Network_0204.cpp.md` | 역할 요약 → SPEC §3 | — |
| `W10_Web_Routes_Session_0204.cpp.md` | 역할 요약 → SPEC §3 | 라우트 목록 현행화 |
| `W10_Web_Routes_System_0204.cpp.md` | 역할 요약 → SPEC §3 | — |
| `W10_Web_Routes_WindDict_0204.cpp.md` | 역할 요약 → SPEC §3 | — |
| `W10_Web_Static_0204.cpp.md` | 역할 요약 → SPEC §3 | 에셋 청크 규격은 SPEC §5.4가 원천 |
| `W10_Web_Upload_0204.cpp.md` | 역할 요약 → SPEC §3 | — |
| `W10_Web_Util_0204.cpp.md` | 역할 요약 → SPEC §3 | — |
| `W10_Web_WS_0204.cpp.md` | 역할 요약 → SPEC §3 | — |
| `WF10_WiFiMgr_0204.cpp.md` | 역할 요약 → SPEC §3 | — |
| `WF10_WiFiMgr_0204.h.md` | 역할 요약 → SPEC §3 | `s_staConnected`·`WF10_Reconnect`는 CONTRACT에 있음 |

## 2. v002 APP-02·FN-03 (설정·NVS 스키마)

| # | 원 자산·절 | 처리 | 이동처 | 현행화 내역 / 근거(file:line) |
|---|---|---|---|---|
| 1 | APP-02 §1 문서 메타데이터 | 폐기 | — | 소스 파일 목록은 SPEC §3.2(설정 관리 C10)와 중복 |
| 2 | APP-02 §2 매핑 표 — 섹션 키→경로 | 이미 있음 | SPEC §4 표 | APP-02의 `cfg_userProfiles_0204.json`은 **오기**. 실제 `cfg_userProfile_0204.json` (`fe/src/json/10_cfg_jsonFile.json:9`). SPEC §4는 맞음 |
| 3 | APP-02 §2 매핑 표 — "루트 JSON 래퍼" 열 | 옮김 | SPEC §4.1(신설) 파일별 루트 구조 | 래퍼 형태는 파일 작성자에게 필요한 사실. 코드: system 루트 직하(`C10_Config_Sys_0204.cpp` load), nvsSpec 래핑·루트형 모두 로드(`C10_Config_Extras_0204.cpp:13,83`), 저장은 래핑(`:301`); schedules 루트 `version`·`jsonFile`·`schedules[]`(`C10_Config_Sch_LoadSave_0204.cpp:117-123`); userProfiles·windDict는 `userProfiles{version,jsonFile,profiles[]}`·`windDict{version,jsonFile,presets[],styles[]}`(`fe/src/json/cfg_userProfile_0204.json:2-5`, `cfg_windDict_0204.json:2-5`) |
| 4 | APP-02 §2 매핑 표 — 구조체·Dirty 플래그 열 | 원천은 코드 | — | `ST_A20_ConfigRoot_t`(`A20_Const_*`), `_dirty_*`(`C10_Config_0204.h`) |
| 5 | APP-02 §2.1 백업/복구 · FN-03 §2.3-2 원자 저장 | 옮김 + 현행화 | SPEC §4.2(신설) 영속화 규칙 | 현재 SPEC·계약에는 "`.bak` 자동 복구" 한 줄뿐(FLOW 예외표). 코드: 저장 `.tmp` 직렬화→`.bak`→`.bak.old` 이동→본 파일→`.bak`→`.tmp`→본 파일 rename, **성공 시 `.bak.old` 삭제**(`core/A40_Com_Utils_IO_0204.cpp:190-257`). 로드 실패 시 `.bak`→`.bak.old` 순 복구 후 본 경로로 rename(`:96-180`) |
| 6 | APP-02 §2.1 지연 해제(E-1) · FN-03 §4.2 재로드 시퀀스 | 이미 있음 | CONTRACT §3.1, SPEC §5.2 | `PENDING_FREE_SLOTS=2`, `PENDING_FREE_GRACE_MS=3000`(`config/C10_Config_0204.h:237-238`) — 일치 |
| 7 | APP-02 §2.1 스레드 안전성 · FN-03 §7 동시성 | 이미 있음 | CONTRACT §2 (`C10::s_recursiveMutex`·`s_rootSwapMux`, Dirty 스핀락) | 일치 |
| 8 | APP-02 §3.1 system 필드·기본값 전량 | 원천은 코드 | — | `core/A23_Com_ResetCfg_0204.h:287-335`(`A20_resetSystemDefault`). **주의**: 배포 JSON 값이 코드 기본값과 다름 — `hw.fanConfig` 배포 18/22/65/90(`fe/src/json/cfg_system_0204.json` fanConfig) vs 코드 10/20/80/95(`A23:304-307`); `meta.deviceName` 배포 `SmartNatureWind_v0204` vs 코드 `SmartNatureWind` |
| 9 | APP-02 §3.1 제약·클램프 열 (webSocket·logging) | 옮김 | SPEC §4.3(신설) 로드·패치 검증 규칙 | `chIntervalMs` 20..60000, `priority` 0..10, `chartLargeBytes` 256..60000, `chartThrottleMul` 1..10, `wsCleanupMs` 200..60000 (load `C10_Config_Sys_0204.cpp:146-183`, patch `:613-650`); `chName`은 덮지 않음(`:156`,`:628`). 현행화: `maxEntries>0` 검사는 **로드만**(`:124-126`), 패치는 0 허용(`:593-597`) |
| 10 | APP-02 §3.1 `security.*` clear 플래그 · FN-03 TC-03-03 | 이미 있음 | API_0204 §2 System (`clearApiKey`) · FLOW 예외표 | `clearGeminiApiKey`도 코드에 있음(`C10_Config_Sys_0204.cpp:665,679`) — API_0204 §2가 `clearApiKey`만 쓰면 보강 후보 |
| 11 | APP-02 §3.2 wifi | 옮김 + 현행화 | SPEC §4.3 | `MAX_STA_NETWORKS=5`(`A20_Const_Const_0204.h:120`), `ssid`·`pass` 버퍼 32B=최대 31자(`:111-112`, `A20_Const_Wifi_0204.h:23-24`). 로드: `sta[]` 있으면 교체·빈 ssid 건너뜀(`C10_Config_Sys_0204.cpp:321-343`); 패치: 전체 교체·빈 ssid도 들어감(`:944-957`). **현행화**: "wifiMode 범위 외 무시"는 **패치만**(`:916-923`), 로드는 검사 없이 캐스팅(`:307`) |
| 12 | APP-02 §3.3 motion 필드·기본값 | 원천은 코드 | — | `A23:355-382` — APP-02 값과 일치 |
| 13 | APP-02 §3.3 timing "Patch 시 >0 필수" | 옮김 | SPEC §4.3 | `C10_Config_Sys_0204.cpp:1004-1017` (0이면 무시). 로드에는 검사 없음 |
| 14 | APP-02 §3.4 schedules 필드·ID 규칙 | 옮김 + 현행화 | SPEC §4.4(신설) schedules·userProfiles 규칙 | `schNo` 1..65535 필수(`C10_Config_Sch_Util_0204.cpp:82-86`), 0·중복 금지(`:48-52`,`:154-165`); 저장 시 `schNo` 내림차순·동률 `schId` 내림차순(`:304-327`), 루트 `version`=`G_JSON_VERSION`·`jsonFile`=경로 basename(`C10_Config_Sch_LoadSave_0204.cpp:117-123`); `period` 기본 `00:00`/`23:59`(`Sch_Util:114-120`) |
| 15 | APP-02 §3.4 · FN-03 §2.3-4 자정 넘김 겹침 검증 | 옮김 + 현행화 | SPEC §4.4 | **현행화 ①**: `start>end`는 **같은 요일**에 `[start,1440)`+`[0,end)` 두 구간으로 넣는다(다음 요일로 넘기지 않음) (`C10_Config_Sch_Util_0204.cpp:197-236`). `start==end`·비활성은 제외(`:194,199`). **현행화 ②**: 모든 호출이 `p_failOnOverlap=false`(기본값 `C10_Config_0204.h:143`; 호출 `C10_Config_Core_0204.cpp:381,456`, `CT10_Ctl_AIAction_0204.cpp:346`) → 겹침은 **로그만, 저장 차단 없음** |
| 16 | APP-02 §3.5 userProfiles·steps | 옮김 + 현행화 | SPEC §4.4 | `steps[]` 최대 8, `durationMin` 기본 20·1..1440 클램프(`C10_Config_UzProf_Util_0204.cpp:188-202`), `stepNo` 없으면 순번+1·255 상한(`:194-195`), `type` 미지정·미지값→`PRESET`(`:207`, `A22_Com_Lookup_0204.h:64-72`), `fixedSpeed` 기본 50(`:241`), override 값 기본 -1(`:216-219`), `profileNo` 0 금지(`:166-170`), segNo 중복 금지(`:262-275`). **현행화**: 경로명(행 2), 배포 JSON의 `stepNo`는 10·20…(`cfg_userProfile_0204.json:47`) — "k+1" 고정 아님; `repeatCount`는 uint16로 읽어 uint8에 저장(`:179`, `A20_Const_Sch_0204.h:338`) |
| 17 | APP-02 §3.6 TriggerRule | 이미 있음 + 현행화 | SPEC §4.6 | 기본값·PAUSE 클램프는 일치(`C10_Config_UzProf_Util_0204.cpp:32-108`). 불일치는 §4 참조(offTime 기본값, STOP 시 0 저장, 레거시 경고 로그) |
| 18 | APP-02 §3.7 windDict 제한·문자열 검증 | 옮김 | SPEC §4.5(신설) windDict·webPage 제한 | `presets[]`≤10·`styles[]`≤5(`EN_A20_WINDPRESET_COUNT`/`EN_A20_WINDSTYLE_COUNT`, `A20_Const_Sch_0204.h:42-53,84`), ASCII 32..126(`C10_Config_WindDc_Util_0204.cpp:48`), code 중복 거부(`:161,201`) |
| 19 | APP-02 §3.7 factors 필드 목록·기본값 | 원천은 코드 + 현행화 | — | 필드: `A20_Const_Sch_0204.h:105-132`. **현행화**: 메모리 기본 사전은 preset 1개(OCEAN)·style 1개(BALANCE)이고 OCEAN `gustFrequency=45`, `fanLimit=90`(`A23:395-403`) — APP-02의 40/95는 factor 초기값(`A23:202-218`)일 뿐 |
| 20 | APP-02 §3.8 webPage | 이미 있음 + 옮김 | SPEC §5.4.4(배포 파일) + §4.5(제한) | 제한 24/8/32/16(`A20_Const_Const_0204.h:148-151`), `uri`·`path` 빈 항목은 건너뜀(`C10_Config_Extras_0204.cpp:184-187,207-211,263-266`). **현행화**: "기본 17개 리다이렉트"는 **파일 로드 실패 시 메모리 기본값**(`A23:536-552`); 배포 파일은 리다이렉트 1개·pageAssets 5개(`fe/src/json/cfg_pages_0204.json`) |
| 21 | APP-02 §3.8 nvsSpec | 현행화 | SPEC §4 표 설명 정정(백로그) | 실제 NVS와 무관한 메타. 코드 기본 6개 camelCase 키·ns `SNW`(`A23:471-496`), 배포 파일은 snake_case 12개·ns `SNW`·`man_prof` 기본 "-1"(`fe/src/json/cfg_nvsSpec_0204.json`) → 실제 ns `SNW_RUN`, 키 17개, `man_prof` 기본 0과 불일치. FW 사용처는 로드·저장·/config 내보내기뿐 |
| 22 | APP-02 §4 NVS 매핑 표 | 옮김 + 현행화 | SPEC §4.7(신설) NVS 런타임 저장소 | 본 문서 §2 표로 대체. 현행화: `ovr_fixed`는 `nvs_set_blob` 4B(`N10_NvsManager_0204.cpp:380`); AI 4키는 별도 즉시 커밋·반환값 무시(`:407-417`); 팩토리 리셋은 런타임 13키만 초기화하고 AI 4키는 유지(`:283-295`) |
| 23 | FN-03 §1 메타·§2.1 목적·§2.2 FN-03-0x 분할 | 폐기 | — | FN ID 체계는 현행 문서에서 쓰지 않음 |
| 24 | FN-03 §2.3-1 기본값 선행 오버레이 | 옮김 | SPEC §4.2 | 예: `loadWifiConfig`가 `A20_resetWifiDefault` 먼저 호출(`C10_Config_Sys_0204.cpp:300-302`) — 누락 키는 코드 기본값 |
| 25 | FN-03 §2.3-3 Dirty 추적·`/config/save` | 이미 있음 | STATE §6.3, CONTRACT(Dirty Save 행), BUDGET(`/config/save`) | 일치 |
| 26 | FN-03 §2.3-5 NVS 단일 커밋 | 이미 있음 | SPEC §6(NVS 쓰기 B-1/B-7), BUDGET(N10 tick) | 일치 (`N10_NvsManager_0204.cpp:352-402`) |
| 27 | FN-03 §3.1 전역 설정 루트 | 이미 있음 | CONTRACT §3.1 | — |
| 28 | FN-03 §3.2 배열 용량 상한 | 옮김 | SPEC §4.3 상수 표 | `A20_Const_Const_0204.h:120-151` — APP-02 값과 일치 |
| 29 | FN-03 §3.2 ID/번호 무결성 | 옮김 | SPEC §4.4 | 행 14·16과 같음 |
| 30 | FN-03 §4.1 설정 생명주기 상태표 | 이미 있음 | STATE §6.1·§6.3 | 별도 상태 이름(UNINITIALIZED 등)은 코드에 없음 — 옮기지 않음 |
| 31 | FN-03 §5 REST 접점 | 이미 있음 | API_0204 §5 Config·CRUD | — |
| 32 | FN-03 §5 파일 경로·NVS 요약 | 이미 있음 / 옮김 | SPEC §4 표 / §4.7 | NVS는 행 22 |
| 33 | FN-03 §6 예외 처리 표 | 이미 있음(대부분) | FLOW 예외표(`.bak`), SPEC §6(NVS 재시도), BUDGET(factoryReset F-1) | CRUD 음수 오류 코드·OOM 정리는 원천은 코드 |
| 34 | FN-03 §7 ArduinoJson v7 규칙 | 이미 있음 | SPEC §6 (JSON 규칙) | — |
| 35 | FN-03 §8 TC-03-01·03·04·05 | 이미 있음 | TEST_MANUAL L6_L8 (T-57 NVS flush, `.bak` 복구 절차, T-90 팩토리 리셋, T-96 Runtime) | SPEC 대상 아님 |
| 36 | FN-03 §8 TC-03-02 자정 넘김 겹침 | 현행화(시험) | TEST_PLAN 후보 — SPEC 아님 | 기대값 "화요일 구간 겹침 감지·저장 차단"은 코드와 불일치(행 15 ①②). 옮긴다면 기대값을 "같은 요일 분해·경고 로그"로 |

## 3. v002 FN-01~07·APP-03·20_보완·00_Spec_Std·Master Index·00_Arch_CBD

| # | 원 자산·절 | 처리 | 이동처(문서 §) | 현행화 내역/근거(file:line) |
|---|---|---|---|---|
| 1 | FN-01 §1 메타데이터 | 폐기 | — | 새 머리말(메타 표)로 대체 |
| 2 | FN-01 §2.1 기능 목적 | 이미 있음 | SPEC §1, §3.1·§3.4 | — |
| 3 | FN-01 §2.2 세부 기능 분할 FN-01-01~04 | 양식 차용 | README 기능→절 지도 | — |
| 4 | FN-01 §2.3-1 3단계 부팅 복구 | 이미 있음 | FLOW §1 [3-1]~[3-3], FLOW §10 (B-11) | `core/A00_Main_0204.cpp:86-135` |
| 5 | FN-01 §2.3-2 TWDT 마지막 등록 | 이미 있음 | FLOW §1 가드 | `core/A00_Main_0204.cpp:224-234` |
| 6 | FN-01 §2.3-3 상태 LED 점멸 규칙 | 옮김 | SPEC §2 (Status NeoPixel 행 아래) | `core/A30_LED_0204.h:46,55` |
| 7 | FN-01 §2.3-4 로거 레벨·256 링버퍼·WS 0명 생략 | 이미 있음 | SPEC §3.4 (D10 RingBuffer 256 + WS) | 0명 생략은 원천은 코드 `core/D10_Logger_0204.h:140` |
| 8 | FN-01 §3.1 전역 인스턴스·상수 | 원천은 코드 | (CONTRACT §3 전역 표가 이미 있음) | `core/A00_Main_0204.cpp:55-66` |
| 9 | FN-01 §3.2 공통 유틸·가드 클래스 | 원천은 코드 | — | `core/A40_Com_Utils_0204.h` |
| 10 | FN-01 §4.1 부팅 10단계 | 현행화 | FLOW §1 | FLOW에 `TM10::begin()`(`A00_Main:180`)·`MON::begin()`(`:216`) 누락, `applySystemRuntimeFromConfig()`는 WDT **뒤**(`:234`→`:238`)인데 FLOW는 앞 |
| 11 | FN-01 §4.2 메인 루프 9단계 | 현행화 | FLOW §2 | FLOW에 `CL_MON_Monitor::tick()`(`A00_Main:291`, TM10 다음·processPendingFree 앞) 누락 |
| 12 | FN-01 §5 GPIO·로그 접점 | 이미 있음 | SPEC §2, API_0204 §2 (`/logs`) | — |
| 13 | FN-01 §6 예외 처리 표 | 이미 있음 | FLOW §10 (B-11·B-13 행) | LittleFS 마운트 실패 → `begin(true)` 포맷 후 계속: `A00_Main:77-80` |
| 14 | FN-01 §7 비기능(정적 초기화·로거 .bss) | 원천은 코드 | (CONTRACT §3 `A00_getControl()` 행) | — |
| 15 | FN-01 §8 TC-01-01~04 | 폐기 | (T-항목 체계로 대체) | 미커버 시나리오 여부는 시험 문서 담당이 대조 |
| 16 | FN-02 §1 메타데이터 | 폐기 | — | — |
| 17 | FN-02 §2.1·§2.2 목적·분할 | 양식 차용 | README 기능→절 지도 | — |
| 18 | FN-02 §2.3-1 모드 분기·STA 실패 AP 폴백·AP 비밀번호 8자 미만 개방 | 옮김 | STATE §4 | `wifi/WF10_WiFiMgr_0204.cpp:133-153,164` |
| 19 | FN-02 §2.3-2 지수 백오프·재연결 5회 | 이미 있음 | STATE §4 (C-7·C-8) | `WF10_WiFiMgr_0204.cpp:84-90` |
| 20 | FN-02 §2.3-3 lock-free `s_staConnected` | 이미 있음 | CONTRACT §2.1 | — |
| 21 | FN-02 §2.3-4 재연결 요청 병합(COALESCED) | 옮김 | CONTRACT §6 (Wi-Fi Reconnect 행 보강) | `WF10_WiFiMgr_0204.cpp:400-415`, `WF10_WiFiMgr_0204.h:77-79` |
| 22 | FN-02 §2.3-5 NTP 서버 풀·재시도 백오프·동기 주기 | 옮김 | STATE §5 | `core/A20_Const_Const_0204.h:54-66`, `time/TM10_TimeMg_0204.h:50-63,97-98`, `TM10_TimeMg_0204.cpp:328-345` |
| 23 | FN-02 §3.1 상수 목록 | 원천은 코드 | — | — |
| 24 | FN-02 §3.2 입출력 | 원천은 코드 | — | — |
| 25 | FN-02 §4.1 연결·SNTP 연동 시퀀스 | 이미 있음 | FLOW §5, §6 | `onWiFiDisconnected()`가 `s_timeValid=_isTimeSane()` 유지: `TM10_TimeMg_0204.cpp:288-301` (STATE §5에 한 줄 추가 권장, #22에 포함) |
| 26 | FN-02 §5 REST 접점 | 이미 있음 | API_0204 §3 Network | — |
| 27 | FN-02 §6 예외 표 | 이미 있음 | FLOW §10 (STA·GOT_IP·NTP 행) | AP 8자·COALESCED 행은 #18·#21로 흡수 |
| 28 | FN-02 §7 비기능(태스크 격리·콜백 방식) | 이미 있음 | CONTRACT §1 (T-wf 8,192 B), FLOW §6 | — |
| 29 | FN-02 §8 TC-02-01~04 | 폐기 | — | — |
| 30 | FN-03 §1 메타데이터 | 폐기 | — | — |
| 31 | FN-03 §2.2 분할 | 양식 차용 | — | — |
| 32 | FN-03 §2.3-1 기본값 선행 오버레이 | 옮김 | SPEC §4 머리 규칙 | `config/C10_Config_Sys_0204.cpp:67-69,281-283,349-351` |
| 33 | FN-03 §2.3-2 원자 저장(.tmp)·2중 백업(.bak/.bak.old) | 옮김 | SPEC §4 머리 규칙 (FLOW §10 `.bak` 행과 연결) | `core/A40_Com_Utils_IO_0204.cpp:108-170`(로드 복구), `:196-246`(저장 순서) |
| 34 | FN-03 §2.3-3 Dirty 플래그 지연 저장 | 이미 있음 | CONTRACT §6 Dirty Save, CONTRACT §2 | — |
| 35 | FN-03 §2.3-4 자정 넘김 분해·schNo 내림차순 정렬 | 옮김 | SPEC §4 (Schedules 규칙) | `config/C10_Config_Sch_Util_0204.cpp:180-235,304-325`, `C10_Config_Sch_LoadSave_0204.cpp:100-107` |
| 36 | FN-03 §2.3-5 NVS 단일 커밋·키 15B | 이미 있음 | SPEC §6 (B-1/B-7), CONTRACT §4 `N10::flush()` | 키 길이는 원천은 코드 |
| 37 | FN-03 §4.1 설정 생명주기 상태표 | 이미 있음 | CONTRACT §3.1, STATE §6.1 | — |
| 38 | FN-03 §4.2 무중단 재로드·지연 해제 | 이미 있음 | FLOW §3, CONTRACT §6 (2슬롯) | 포화 시 가장 오래된 슬롯 즉시 해제: `config/C10_Config_Core_0204.cpp:282-293` (§5 백로그 참고) |
| 39 | FN-03 §5 API·파일·NVS 접점 | 이미 있음 | API_0204 §5 | — |
| 40 | FN-03 §6 예외 표 | 이미 있음 | FLOW §10 | NVS flush 실패 시 dirty 유지 재시도 행만 옮김 → FLOW §10 (`storage/N10_NvsManager_0204.cpp:364-395`) |
| 41 | FN-03 §7 비기능(ArduinoJson v7·UAF·NVS) | 이미 있음 | SPEC §6, CONTRACT §3.1 | — |
| 42 | FN-03 §8 TC-03-01~05 | 폐기 | — | — |
| 43 | FN-04 §1 메타데이터 | 폐기 | — | — |
| 44 | FN-04 §2.1·§2.2 목적·분할 | 양식 차용 | — | — |
| 45 | FN-04 §2.3-1 DI 수식·4단계 쾌적도·추천 조합 | 옮김 | SPEC 새 "제어 규칙" 절(또는 §4.6 뒤) | `control/CT10_Ctl_Comfort_0204.cpp:26-85` |
| 46 | FN-04 §2.3-2 PWM 3구간 커브 | 옮김(+현행화) | SPEC 같은 절 | `simul/P10_PWM_ctrl_0204.h:40-44,130-178`; `comfortPercentMin`은 순서 보정에만 쓰이고 곡선에 안 쓰임; 결과는 `minFanPct`~`fanLimitPct`로 다시 클램프(`simul/S10_Simul_Core_0204.cpp:393-404`) |
| 47 | FN-04 §2.3-3 일시정지 시간 보정 타이머 | 옮김 | STATE §7 (AutoOff 절) | `control/CT10_Ctl_Basic_0204.cpp:195-205`, `CT10_Ctl_Ctl_0204.cpp:1048-1056` (만료 판정 불일치 → §5) |
| 48 | FN-04 §3 런타임 구조체 | 원천은 코드 | — | `control/CT10_Ctl_0204.h` |
| 49 | FN-04 §4.1 FSM 10단계 우선순위표 | 현행화 | STATE §2.2 | 코드 순서: AutoOff 래치 → (실행 문맥일 때만) STOP·PAUSE 트리거 → OVERRIDE → … (`control/CT10_Ctl_StMG_0204.cpp:78-172`). STATE §2.2는 OVERRIDE를 1순위로 적었고 "runSource=USER_PROFILE(모드 무관)" 단계가 빠짐 |
| 50 | FN-04 §4.2 `tickLoop` 처리 순서 | 옮김(+현행화) | FLOW §2 아래 새 하위 절 | `control/CT10_Ctl_Ctl_0204.cpp:280-345`; v002에 없던 `tickRuleComfort()` 추가됨 |
| 51 | FN-04 §5 API·WS·NVS 접점 | 이미 있음 | API_0204 §4, §9 | — |
| 52 | FN-04 §6 예외 표 | 이미 있음 | STATE §7.4.1(히스테리시스), STATE §7.2(offTime), FLOW §3(reload) | DHT 이상치 폴백 행만 옮김 → FLOW §10 (`control/CT10_Ctl_Basic_0204.cpp:20-31,61-69`, `CT10_Ctl_Comfort_0204.cpp:31-34`); self-heal은 원천은 코드 |
| 53 | FN-04 §7 비기능 | 이미 있음 | CONTRACT §1 (T-dht), BUDGET §2 | — |
| 54 | FN-04 §8 TC-04-01~06 | 폐기 | — | TC-04-04 시나리오는 §5 백로그 재현 절차로 재사용 가능 |
| 55 | FN-05 §1 메타데이터 | 폐기 | — | — |
| 56 | FN-05 §2.2 분할 | 양식 차용 | — | — |
| 57 | FN-05 §2.3-1 바람 파라미터 결합 | 이미 있음 | FLOW §12 | 하한 보장(`turbulenceLengthScale≥1`, `thermalBubbleStrength≥0.1`)은 원천은 코드 |
| 58 | FN-05 §2.3-2 포아송 이벤트 확률 | 옮김 | SPEC 새 "제어 규칙" 절(물리) | `simul/S10_Simul_Physic_0204.cpp:35-41,327,389`, 기본 λ `config/C10_Config_WindDc_Util_0204.cpp:105-107` |
| 59 | FN-05 §2.3-3 von Kármán 12밴드 | 원천은 코드 | — | 튜닝 수식 |
| 60 | FN-05 §2.3-4 관성 필터·PWM 변환식 | 원천은 코드 | — | 풍속 범위 [0.2, 11.0]은 이미 STATE §3 불변식 |
| 61 | FN-05 §3 구조체 | 원천은 코드 | — | — |
| 62 | FN-05 §4.1 위상 마르코프 전이표 | 옮김(+현행화) | STATE §3 | `simul/S10_Simul_Physic_0204.cpp:105-146`, `S10_Simul_Const_0204.h:21-26`; 스팬 하한 0.5 m/s 추가 |
| 63 | FN-05 §4.2 시뮬·모니터 틱 순서 | 원천은 코드 | (MON 주기는 CONTRACT §7.11~7.12) | — |
| 64 | FN-05 §5 REST | 이미 있음 | API_0204 §6 Monitor | — |
| 65 | FN-05 §6 예외 표 | 이미 있음 | API_0204 §5.3.3(SNTP 미동기), SPEC 프리셋 폴백 | PSRAM 실패 → MON 비활성·503 행만 옮김 → FLOW §10 (`control/CT10_Monitor_0204.cpp:22,64`, `web/W10_Web_Routes_Monitor_0204.cpp:13`) |
| 66 | FN-05 §7 비기능(차트 스냅샷·M10 콜백) | 이미 있음 | STATE §3 (D-5), CONTRACT §5 금지 | — |
| 67 | FN-05 §8 TC-05-xx | 폐기 | — | — |
| 68 | FN-06 §1 메타데이터 | 폐기 | — | — |
| 69 | FN-06 §2.2 분할 | 양식 차용 | — | — |
| 70 | FN-06 §2.3-1 위험 명령 15종 | 현행화 | API_0204 §7 (옛 SPEC §5.1.4.3) | API 목록(`system_reboot`·`wifi_modify`…)이 코드와 다름. 코드 목록: `control/CT10_Ctl_AIAction_0204.cpp:147-166` (v002 목록과 일치) |
| 71 | FN-06 §2.3-2 프롬프트 캐시(FNV-1a·30 s) | 이미 있음 | API_0204 §7 (프롬프트 캐싱), STATE §1 `s_promptCache` | 해시 입력 `type`·`state`·`profileNo`: `control/CT10_Ctl_AIPrompt_0204.cpp:29-34,62` |
| 72 | FN-06 §2.3-3 Turn 2 지연 생성 | 이미 있음 | FLOW §13.1 | `web/W10_Web_Gemini_0204.cpp:282-308` |
| 73 | FN-06 §2.3-4 Live 일일 30분 가드 | 현행화 | API_0204 §7 가드레일 | API는 "1회 접속 30분 초과 시 자동 종료"로 적음. 코드는 **일일 누적** `audioSec≥1800` → 토큰 403, `≥1500` warn (`web/W10_Web_Routes_AILive_0204.cpp:34-35,73-81`) |
| 74 | FN-06 §3.1 상수·Job 슬롯 | 이미 있음 | API_0204 §7 표, STATE §5.1 | — |
| 75 | FN-06 §3.2 허용 도구 14종 | 현행화 | API_0204 §7 (옛 §5.1.4.2) | API는 "13대"(`turn_on`·`set_oscillation`·`delete_schedule`·`get_environment` 등 코드에 없는 이름). 코드 14종: `control/CT10_Ctl_AIAction_0204.cpp:180-372`(실행), `:386-514`(선언). FLOW §13.1은 이미 "14종" |
| 76 | FN-06 §4.1 AI Job 상태 | 이미 있음 | STATE §5.1 | — |
| 77 | FN-06 §4.2 2-Turn 시퀀스 | 이미 있음 | FLOW §13.1 | — |
| 78 | FN-06 §5 REST·Gemini 규격 | 이미 있음 | API_0204 §7, §1 (`x-goog-api-key`) | — |
| 79 | FN-06 §6 예외 표 | 이미 있음 | STATE §5.1, API_0204 §7 | — |
| 80 | FN-06 §7 비기능 | 이미 있음 | CONTRACT §1 (T-ai), API_0204 §1 | — |
| 81 | FN-06 §8 TC-06-xx | 폐기 | — | — |
| 82 | FN-07 §1 메타데이터 | 폐기 | — | — |
| 83 | FN-07 §2.2 분할 | 양식 차용 | — | — |
| 84 | FN-07 §2.3-1 스냅샷·위임 원칙 | 이미 있음 | CONTRACT §3.1, §6 | — |
| 85 | FN-07 §2.3-2 본문 누적(`beginBody`~`freeBody`) | 이미 있음 | CONTRACT §4.3, FLOW §9 | — |
| 86 | FN-07 §2.3-3 업로드 단일 소유 | 이미 있음 | STATE §1 `s_uploadOwner` | 429 응답은 #94 |
| 87 | FN-07 §2.3-4 gzip 협상·파일명 정제·폴더 매핑 | 이미 있음 / 옮김 | gzip: API_0204 §8 (B-5). 정제·매핑: 옮김 → API_0204 §8 | `web/W10_Web_Upload_0204.cpp:48-100` |
| 88 | FN-07 §2.3-5 WS 우선순위·1틱 1채널·차트 스로틀 | 옮김 | API_0204 §9 WebSocket | `control/CT10_Ctl_IOWS_0204.cpp:97-98,132-133,233-236,306`; 설정 범위 `config/C10_Config_Sys_0204.cpp:174-179`; 기본값 `fe/src/json/cfg_system_0204.json:18-41` |
| 89 | FN-07 §3.1 구조체·상수 | 원천은 코드 | — | — |
| 90 | FN-07 §3.2 입출력 | 원천은 코드 | — | — |
| 91 | FN-07 §4.1 라우트 등록 순서 | 원천은 코드 | — | `web/W10_Web_0204.cpp` `begin()` |
| 92 | FN-07 §4.2 JSON 요청 처리 시퀀스 | 이미 있음 | FLOW §9 | — |
| 93 | FN-07 §5 외부 인터페이스 | 이미 있음 | API_0204 | — |
| 94 | FN-07 §6 예외 표 | 이미 있음 | FLOW §10 (OTA·gzip 행) | 업로드/OTA busy 429·공간 부족 500 행만 옮김 → API_0204 §8 (`web/W10_Web_Upload_0204.cpp:111,278`) |
| 95 | FN-07 §7 비기능(.gz 사전 계산·캐시 헤더) | 이미 있음 | API_0204 §8 (D-2/D-3), SPEC §5.4.7 | — |
| 96 | FN-07 §8 TC-07-xx | 폐기 | — | — |
| 97 | APP-03 §1 메타데이터 | 폐기 | — | — |
| 98 | APP-03 §2.1 상태 우선순위 매트릭스 | 현행화 + 양식 차용 | STATE §2.2·§2.3 (한 표로 통합) | 순서는 코드와 일치(#49 근거). ENV_PAUSED 진입은 "실행 문맥(ENV_PAUSED·override·profile·schedule)"일 때만(`CT10_Ctl_StMG_0204.cpp:87-90`). STATE §2.3의 `MOTION_BLOCKED` 행은 제거 대상 |
| 99 | APP-03 §2.2 세션 FSM·Smart Resume | 이미 있음 | STATE §6.4.2 | `control/CT10_Ctl_0204.h:470-471`, `CT10_Ctl_Ctl_0204.cpp:874-885` |
| 100 | APP-03 §2.3 reason·pause 코드표 | 이미 있음 | STATE §7.4.1·§7.4.2 | 숫자 값은 원천은 코드 (`CT10_Ctl_0204.h:214-216` 마스크) |
| 101 | APP-03 §3.1 태스크 구조 | 이미 있음 | CONTRACT §1 | — |
| 102 | APP-03 §3.2 락 계층 L1→L2→L3 | 폐기 | CONTRACT §5가 정본 | 코드는 CT10 뮤텍스 → `s_rootSwapMux` 순(`control/CT10_Ctl_Ctl_0204.cpp:77,85`)으로 v002의 "C10(L1) 먼저"와 반대. 단 `MON::s_monitorMutex`는 옮김 → CONTRACT §2 (`control/CT10_Monitor_0204.cpp:23,72-73,146`) |
| 103 | APP-03 §4.1 로거 규격 | 원천은 코드 | — | `core/D10_Logger_0204.h:63,71` |
| 104 | APP-03 §4.2 장애 시나리오 Fail-safe 매트릭스 | 양식 차용 + 옮김(행) | FLOW §10 (도메인 열 추가, 누락 행 추가) | 누락 행: #40·#52·#65·#94·STA-only 폴백 |
| 105 | 20_보완 §1 79파일 매핑 점검 | 폐기 | — | 작성 경위 |
| 106 | 20_보완 §2 8섹션 템플릿 준수 점검 | 폐기 | — | — |
| 107 | 20_보완 §3 품질 점검·누락 4건 | 폐기 | — | 2번(NVS spec vs SNW_RUN)은 APP-02 담당 |
| 108 | 20_보완 §4 보완 제안 | 폐기 | — | — |
| 109 | 20_보완 패치1 (APP-02 §3.8·§4) | 범위 밖 | APP-02 담당 | — |
| 110 | 20_보완 패치2 (APP-01 JSON 예시) | 범위 밖 | APP-01 담당 | — |
| 111 | 20_보완 패치3 Step ↔ 세그먼트 미러 필드 | 옮김 | SPEC §4 (UserProfile `steps[]`) | `config/C10_Config_UzProf_Util_0204.cpp:196-209` (APP-02 담당과 중복 확인 필요) |
| 112 | 20_보완 패치⑤ execute-action `result` 이원화 | 옮김 | API_0204 §7 (`/ai/execute-action`) | `web/W10_Web_Gemini_0204.cpp:288-295,668`; 조회형 3종은 JSON 문자열(`CT10_Ctl_AIAction_0204.cpp:266-275,350`) |
| 113 | 20_보완 패치⑥ Master Index 표 복구 | 폐기 | — | — |
| 114 | 20_보완 용어집 보강 패치 | 양식 차용 | README 용어집 (§3 용어집 후보로 정리) | — |
| 115 | 20_보완 §2 계층형 분류(복제본) | 양식 차용 | README 기능→절 지도 | — |
| 116 | 20_보완 보강 요약·다음 단계 | 폐기 | — | — |
| 117 | 20_보완 §3 79파일 매트릭스(복제본) | 원천은 코드 | README 모듈↔파일 지도(코드에서 생성) | — |
| 118 | Spec_Std 1부 §1 문서 계층 구조 | 양식 차용 | — | — |
| 119 | Spec_Std 1부 §2 템플릿 ①~⑧ | 양식 차용 | 정의 절 작성 순서 참고 | — |
| 120 | Spec_Std 1부 §3 품질 체크리스트 | 양식 차용 | check_doc_format 규칙 후보 | — |
| 121 | Spec_Std 2부 §1 11개 문서 구성 | 폐기 | — | — |
| 122 | Spec_Std 2부 §2 Sub-FN 분할 기준 | 양식 차용 | README 기능→절 지도 | — |
| 123 | Spec_Std 2부 §3 4단계 작성 계획 | 폐기 | — | — |
| 124 | Spec_Std 2부 §4 다음 단계 | 폐기 | — | — |
| 125 | Master Index §1 문서 체계 | 폐기 | README §2가 대체 | — |
| 126 | Master Index §2 계층형 기능 분류 | 양식 차용 | README 기능→절 지도 | — |
| 127 | Master Index §2.1 서브기능↔문서↔TC 추적 | 양식 차용 | README 기능→절 지도 + TEST_PLAN 카탈로그 | — |
| 128 | Master Index §3 79파일 매핑 | 원천은 코드 | README 모듈↔파일 지도 | 파일 수·이름은 `fw/**` 에서 생성 |
| 129 | Master Index §4 용어집 | 옮김(선별) | README 용어집 | §3 참고. "Lock Hierarchy L1→L3"·"9단계 우선순위"는 틀려 제외 |
| 130 | CBD/CONTRACT §1 메타·이력 | 폐기 | — | — |
| 131 | CBD/CONTRACT §2 태스크 소유권 | 이미 있음 | CONTRACT §1, §4 | "직접 호출 금지 대상" 열은 양식 차용 후보 |
| 132 | CBD/CONTRACT §3 config root 접근 | 이미 있음 | CONTRACT §3.1 | — |
| 133 | CBD/CONTRACT §4 락 계층·타임아웃 | 폐기 | CONTRACT §2·§5 | #102와 같은 이유 |
| 134 | CBD/CONTRACT §5.1 위임 패턴 | 이미 있음 | CONTRACT §6 | COALESCED·AI Job 행은 #21·STATE §5.1 |
| 135 | CBD/CONTRACT §5.2 함수 계약 | 이미 있음 | CONTRACT §4, §4.3 | 시그니처는 원천은 코드 |
| 136 | CBD/STATE §1 메타·이력 | 폐기 | — | — |
| 137 | CBD/STATE §2 Single-Writer 매트릭스 | 이미 있음 | STATE §1 | `s_dhtCache` 행만 옮김 → STATE §1 (`control/CT10_Ctl_Basic_0204.cpp:24-33,61-69`) |
| 138 | CBD/STATE §3.1 FSM 전이·부수효과 | 현행화 | STATE §2.3 | #98과 함께 처리 |
| 139 | CBD/STATE §3.2 세션 FSM | 이미 있음 | STATE §2.5, §6.4 | — |
| 140 | readme_cbd 1부 §1 이론 배경 | 폐기 | — | — |
| 141 | readme_cbd 1부 §2 5대 문서 역할 | 양식 차용 | README 정의 소유 표 | BLE HID·I2C·DPI 등 다른 프로젝트 내용 섞임 → 그대로 옮기지 않음 |
| 142 | readme_cbd 1부 §3 추적성 | 양식 차용 | README 변경 영향 매트릭스 | — |
| 143 | readme_cbd 1부 §4 신규 기능 워크플로 | 이미 있음 | README §4.1 | — |
| 144 | readme_cbd 1부 §5 리뷰 체크리스트 | 양식 차용 | contract-update 스킬 점검 항목 | 큐 timeout=0 등 이 프로젝트에 없는 항목 제외 |
| 145 | readme_cbd 2부 §1~5 이력 관리 체계 | 이미 있음 | 재편 설계 `0204_019_31` (CHANGELOG·세트 버전·문서별 이력 제거) | — |
| 146 | 00_Arch_CBD/`1 2.md`, `1 3.md` (0 B) | 삭제 | — | — |

## 4. v002 APP-01 (REST/WS)

| 원 자산·절 | 처리 | 이동처 | 현행화 내역 |
|---|---|---|---|
| APP-01 §1 문서 메타 | 폐기 | — | 머리말 표준·절별 `대상 코드`로 대체 |
| APP-01 §2 인증 정책 | 이미 있음 | API §1.1 | `/menu`·정적 인증 없음 예외 추가 |
| APP-01 §2 공통 응답 헤더 | 옮김 | API §1.6 | OPTIONS 핸들러 없음 명시 |
| APP-01 §2 본문 한도 1MB·12KB | 이미 있음 | API §1.3 | — |
| APP-01 §2 업로드·OTA 2MB·429 | 현행화 | API §8.1 | 2MB는 fileUpload만, OTA는 크기 검사 없음 |
| APP-01 §3.1 version | 옮김 | API §2.1 | `fw` 2.0.4 |
| APP-01 §3.1 state | 옮김 | API §4.1 | 500 control not ready |
| APP-01 §3.1 diag | 이미 있음 | API §2.4 | APP-01의 3필드는 구버전(stack_hwm·stack_task 누락) |
| APP-01 §3.1 metrics | 옮김 | API §2.5 | 루트 `metrics` |
| APP-01 §3.1 logs | 옮김 | API §2.5 | — |
| APP-01 §3.1 auth/test | 옮김 | API §2.5 | — |
| APP-01 §3.1 system GET | 옮김 | API §2.2 | 필드는 SPEC §4 링크 |
| APP-01 §3.1 system POST·PATCH | 옮김 | API §2.2 | 오류 코드 추가 |
| APP-01 §3.1 motion GET·POST·PATCH | 옮김 | API §4.11 | — |
| APP-01 §3.1 wifi/scan | 원천은 코드 | API §3 목록 | 응답 필드 미포함 |
| APP-01 §3.1 wifi/state | 원천은 코드 | API §3 목록 | 응답 필드 미포함 |
| APP-01 §3.1 wifi/config GET | 옮김 | API §3.1 | 필드는 SPEC §4 링크 |
| APP-01 §3.1 wifi/config POST·PATCH | 옮김 | API §3.1 | `note` 필드 추가 |
| APP-01 §3.1 system/time/set | 옮김 | API §2.6 | 즉시 저장 명시 |
| APP-01 §3.1 firmware/check | 옮김 | API §2.1 | 최신값 하드코딩 명시 |
| APP-01 §3.2 session/start | 옮김 | API §4.3 | type 기본 PRESET, 400 본문 2종 |
| APP-01 §3.2 session/pause·resume·stop | 옮김 | API §4.9 | — |
| APP-01 §3.2 session/rule | 옮김 | API §4.9 | — |
| APP-01 §3.2 session/current | 옮김 | API §4.9 | 필드 목록 코드 기준 |
| APP-01 §3.2 session/schedule-override | 옮김 | API §4.9 | — |
| APP-01 §3.2 comfort GET | 옮김 | API §4.7 | — |
| APP-01 §3.2 comfort/auto GET·POST | 이미 있음 | API §4.7 | 400 BAD_REQUEST 추가 |
| APP-01 §3.2 control/profile/select·stop | 옮김 | API §4.10 | stop 500 추가 |
| APP-01 §3.2 control/override/fixed | 현행화 | API §4.10 | form 본문만(query 아님) |
| APP-01 §3.2 control/override/preset·clear | 옮김 | API §4.10 | styleCode 기본 BALANCE |
| APP-01 §3.2 control/ack | 옮김 | API §4.10 | — |
| APP-01 §3.2 control/mode | 옮김 | API §4.10 | 400 오류·NVS 기록 추가 |
| APP-01 §3.2 control/timer | 이미 있음 | API §4.8 | — |
| APP-01 §3.2 reboot·factoryReset | 옮김 | API §2.3 | — |
| APP-01 §3.2 control/summary | 옮김 | API §6.2 | — |
| APP-01 §3.2 simulation·sim/state | 옮김 | API §4.11 | — |
| APP-01 §3.2 sim/chart | 옮김 | API §6.2 | 500 control not ready |
| APP-01 §3.2 motion/pir/feed | 옮김 | API §4.11 | — |
| APP-01 §3.3 config·save·dirty·init | 옮김 | API §5.3 | — |
| APP-01 §3.3 reload | 이미 있음 | API §5.2 | — |
| APP-01 §3.3 windDict·windProfile·schedules·user_profiles CRUD·patch | 현행화 | API §5.4 | `{id}`는 양의 정수(0-based 아님), `?id=` 허용, patch 즉시 저장 |
| APP-01 §3.3 monitor·events·timeline·session-summary | 현행화 | API §6.1 | 503 사유 = 모니터 비활성(PSRAM 아님), 400 invalid type |
| APP-01 §3.3 monitor/export | 현행화 | API §6.1 | `format` 파라미터 없음, 파일명 규칙 추가 |
| APP-01 §3.4 AI 9개 엔드포인트·`result` 규약 | 현행화 | API §7.1·§7.2·§7.3 | 오류 코드 보강(400·503), 도구 14종·차단 15개 코드 기준 |
| APP-01 §3.4 fileUpload·fwUpdate·menu | 현행화 | API §8.1·§2.7 | OTA 크기 검사 없음, menu 인증 없음 |
| APP-01 §3.5 CRUD 본문 예시 | 원천은 코드 | SPEC §4 링크(API §5.4) | 예시 미이관(미포함 참조) |
| APP-01 §4.1 WS 핸드셰이크 | 이미 있음 | API §1.1·§9 | — |
| APP-01 §4.1 WS 스케줄러·cleanup | 옮김 | API §9.1 | cleanup 10000ms만 이관, 1틱 1채널 미포함 |
| APP-01 §4.2 WS 5채널 표 | 옮김 | API §9.1 | 루트 키만(세부 필드 미포함) |
| APP-01 §4.3 차트 스로틀 | 옮김 | API §9.1 | — |
