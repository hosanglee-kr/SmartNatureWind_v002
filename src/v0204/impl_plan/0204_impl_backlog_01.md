# SmartNatureWind v0204 — 구현 백로그

| 항목 | 값 |
|---|---|
| 문서 ID / 파일 리비전 / 리비전 ID | `v0204_impl_backlog` / `_01` / R01 |
| 최초 작성일 / 최종 수정일 | 2026-12-22 / 2026-12-23 |
| 상태 | 🔄 운영 중 |
| SOP / 진행 현황 | [Agent SOP 적용본 §8](Impl_method/0204_Impl_method_R007.md#8-진행-현황--백로그-관리) / [0204_impl_progress_01.md](0204_impl_progress_01.md) |

> 잔여·결정 항목의 **유일한 원천**. 해소 항목은 삭제하지 않고 §4로 이동한다. 규칙은 SOP §8.3을 따른다.
> **다음 ID**: `BL-046` / `DEC-04`  (ID 대역: `BL-00x` 기능·정합성 · `BL-01x` 문서 위생 · `BL-02x` 후속 백로그 그룹 이관분)

---

## 1. 미해소 백로그

| ID | 그룹 | 우선 | 내용 | 검증 명령 / 판정 기준 | 승인 | 상태 | 비고 |
|---|---|:-:|---|---|:-:|:-:|---|
| `BL-020` | 080 | P2 | 수면·유아 시나리오 본체 LED 자동 소등 `rule.ledOff` (`A20`, `CT10`, `A30_LED`, JSON, `SPEC §4.6`) — [0204_080_10_01.md §1](0204_080/0204_080_10_01.md) | `grep -rl ledOff src/v0204 --include=*.h --include=*.cpp` → ≥1 | **필요**(C++·CBD 6문서) | ⏸ | `DEC-03` 결과에 따름 |
| `BL-021` | 080 | P3 | 목표/실측 PWM 이중 게이지 + `(약 N단 세기)` 환산 뱃지 (`200.page.dashboard.js`, `_dashboard.css`) — [0204_080_10_01.md §2](0204_080/0204_080_10_01.md) | `/state` 실측 필드 노출 여부 선확인 | 불필요(FE만 — 필요 값 `/state`·`/ws/state` 노출 확인, 2026-12-23) | ⏸ | `0204_080_20_prd_design_01.md` R02 작성 완료·향후 진행(사용자 2026-12-23, 결정 3건 확정). `DEC-03`과 분리해 독립 진행 — `DEC-03`에는 `BL-020`만 남음 |
| `BL-031` | 019 | P3 | 세션 유지형 스타일 변경 API — PRESET 세션을 재시작하지 않고 스타일만 바꾸는 경로(`DEC-019-07` ③ 미선택안). 현재 대시보드 스타일 버튼은 PRESET 세션 재시작(`_restartPresetKeepRule`) 또는 `POST /simulation` | `0204_020`(Override 정책) 검토 시 채택 여부 결정 → 채택 시 SPEC §5.1.1 API 추가 | **필요**(C++·CBD 6문서) | ⏳ | `0204_019_12` 부록 후속 과제. 0204_020 문서 미반영 확인(2026-12-22) |
| `BL-036` | — | P3 | 지식 그래프 가독성: 노드 5개 이상 군집 138개 중 37개 이름이 주 파일과 불일치(`.log()` 연결 183개 허브가 라우트 파일을 `CL_D10_Logger` 군집으로 끌어들임), 소스 파일 없는 외부 타입 노드 181개 중복(`JsonDocument` 28, `Path` 12 등) | 수동 — 군집 이름 불일치 수·소스 없는 노드 수 재측정 | 불필요(도구) | ⏸ | 2026-12-23 점검. `0204_019_26` 범위 외(사용자 지정 1~6) |
| `BL-038` | 019 | P3 | TEST_PLAN 미구현 T-항목의 시험 코드 전환 — T-ID로 시험 코드에 대응되지 않는 약 120개(키워드 분류: API `curl` 절차 56 → `e2e_*.py`, 화면 조작 30 → Playwright UI 점검, 정적 `grep`·빌드 9 → `run_unit_0204.py`, 기타 15 판정 필요, 물리 조작 6은 수동 유지). 전환한 항목은 TEST_PLAN 본문 삭제·카탈로그 `자동` 표시 — `0204_019_30` REQ-07 이후 착수 | 수동 — `test_catalog.py` 카탈로그의 `미구현` 행 수 0(물리 조작 `수동` 제외) | 불필요(시험 코드). 기기 실행 필요 | ⏸ | `DEC-019-26-04` ③ 확정(2026-12-23). `0204_019_30` REQ-07(카탈로그) 이후 착수. 별도 그룹 또는 작업 단위(M~L), API 56개부터 우선 · P4 추가분([0204_019_33 §4](0204_019/0204_019_33_crosscheck_01.md)): T-159~T-162(현재 측정값 기준 임계값으로 API 유도), T-163~T-167 보충 판정, `e2e_stage8_4.py` S1~S7·TC-05~07 T-ID 연결 |
| `BL-039` | 019 | P2 | 계약·스펙·테스트 문서 재정비(사용자 목표: 통합·분할, 중복 제거, 구조 표준화, 비대화 방지, 그래프 신뢰성, 변경 이력 통합 관리): 문서 체계(SPEC 76KB·§5 39KB 시점별 누적, 운영 지침·감사 이력 혼재), 대상별 다문서 서술(단일 정의 원칙 부재), 문서 표준 양식(머리말 구성 제각각), 제목 버전 잔존(`README_0204` `(v2.17)`·`AGENT_OPERATIONS` `(v1.0)`)·SPEC 1행 공백·제목 단계 불일치, 코드 참조 표기 규약(모호 387·섹션 60% 코드 참조 0), 버전·단계 태그(제목 54·본문 138), 개정 이력 약 64KB(14%), 이전 스펙 사본 `docs/spec/0204-v001`·`0204-v002`(97개 파일, 2026-12-21 이후 갱신 중단), TEST_PLAN 카탈로그화(`DEC-019-26-04` ③), 펌웨어 소스 머리 주석 표준화(기능 요약 없음 39/79, 머리 이력 태그 64줄) — [0204_019_30_prd_01.md](0204_019/0204_019_30_prd_01.md) | `ls tools/test_catalog.py` → 1 (카탈로그 도구). 문서 형식 검사(`DOCFMT`) 12종 통과 | 불필요(문서·도구). 원칙 4 해석(TEST_PLAN = 시험 코드 + 카탈로그)은 사용자 확인 | ⏳ | `0204_019_30` PRD R06 확정(STOP-1 — `DEC-019-30-01`~`07` 전부). 선행 `0204_019_26` ✅(2026-12-23). 인계: 기준선 `src/v0204/tools/.tmp/graph_check/report_p5.json`, `AGENT_OPERATIONS_0204.md` L53 갱신 명령, `docs/contracts/Ref/UI_TERMINOLOGY_0170.md`(타 프로젝트 문서) 처리, TEST_PLAN 자동화 표기 불일치(T-114~T-120·T-153) — [0204_019_27_design_01.md §4.3](0204_019/0204_019_27_design_01.md) |

| `BL-040` | 019 | P2 | 펌웨어 동시성 의심(문서 재정비 P3 코드 대조 중 발견): ① AI 프롬프트 캐시 `s_promptCache`를 `gemini_worker`(T-ai)와 async_tcp가 락 없이 공유(`CT10_Ctl_AIPrompt_0204.cpp`) ② D10 로그 순환 버퍼를 락 없이 기록 ③ 지연 해제 큐 `s_pendingFree`(2슬롯)가 차면 가장 오래된 옛 설정을 즉시 해제(UAF 위험 낮음) | 코드 리뷰(`graphify explain "s_promptCache"`, `processPendingFree`) → 항목마다 보호 기제를 CONTRACT §2에 적거나 수정 | **필요**(C++) | 📝 | 근거: [history/SPEC_MERGE_MAP_0204.md](../docs/history/SPEC_MERGE_MAP_0204.md)·`0204_019_30` P3 현행화 대조 · **진행 시점(2026-12-23 결정)**: `0204_019_30` 마감(P7) 뒤 별도 작업 단위로 `BL-040`~`BL-043` 묶음 진행, `0204_019_40`보다 먼저 — 1순위. 019_30 안에서 하지 않는 이유: P5 머리 주석 "주석 외 변경 0" 검사·P7 빌드 크기 비교와 충돌 |
| `BL-041` | 019 | P2 | 트리거·타이머 로직 의심: ① 런타임 AutoOff(하드웨어 타이머) 만료 판정이 일시정지 시간을 빼지 않음(`CT10_Ctl_Ctl_0204.cpp:307-308` — 규칙 타이머는 뺌, STATE §7.4) ② 타임존 기본값 `"Asia/Seoul"`을 POSIX 변환 없이 `TZ`에 설정(`TM10_TimeMg_0204.cpp:135`) ③ 스케줄 시간 겹침이 경고 로그만 남기고 저장을 막지 않음(`p_failOnOverlap=true` 호출 없음 — SPEC §4.8) ④ `timer.minutes`·`pirPause.holdSec`·`smartComfort.intervalMin`·`level` 로더 클램프 없음 | 기기: 타이머 중 일시정지 후 정지 시각 측정, `GET /state` `control.time.hour`와 KST 비교 / `grep -rn "p_failOnOverlap" src/v0204/fw` | **필요**(C++) | 📝 | 근거: [history/SPEC_MERGE_MAP_0204.md](../docs/history/SPEC_MERGE_MAP_0204.md)·`0204_019_30` P3 현행화 대조 · **진행 시점(2026-12-23 결정)**: `0204_019_30` 마감(P7) 뒤 별도 작업 단위로 `BL-040`~`BL-043` 묶음 진행, `0204_019_40`보다 먼저 — 2순위. 019_30 안에서 하지 않는 이유: P5 머리 주석 "주석 외 변경 0" 검사·P7 빌드 크기 비교와 충돌 |
| `BL-042` | 019 | P3 | 웹 API 내부 정합: ① `OPTIONS` 핸들러가 없어 CORS 프리플라이트가 404(응답 헤더 `Allow-Methods`에는 OPTIONS — API §1.6) ② `monitor/events`·`export` 경로 상수가 cpp 지역 상수(`W10_Web_Routes_Monitor_0204.cpp:5-6`, `W10_Web_Const_0204.h` 단일 원천 이탈) ③ `/system/firmware/check` 최신 버전 하드코딩 TODO(`W10_Web_Routes_Network_0204.cpp:207`) ④ `saveAIDailyUsageInternal()`이 `nvs_set_*`·`nvs_commit` 반환값 미검사(B-7 규칙 밖) ⑤ `G_LIVE_TOKEN_TIMEOUT_MS` 미사용 | `curl -X OPTIONS http://<IP>/api/v001/state -i` → 404 여부 / 각 근거 줄 `grep` | **필요**(C++) | 📝 | 근거: [history/SPEC_MERGE_MAP_0204.md](../docs/history/SPEC_MERGE_MAP_0204.md)·`0204_019_30` P3 현행화 대조 · **진행 시점(2026-12-23 결정)**: `0204_019_30` 마감(P7) 뒤 별도 작업 단위로 `BL-040`~`BL-043` 묶음 진행, `0204_019_40`보다 먼저 — 4순위. 019_30 안에서 하지 않는 이유: P5 머리 주석 "주석 외 변경 0" 검사·P7 빌드 크기 비교와 충돌 |
| `BL-043` | 019 | P3 | 설정 정합: ① `comfortPercentMin`이 팬 곡선 계산에 쓰이지 않음(순서 보정만 — SPEC §4.11) ② 팬 곡선 기본값 두 벌(코드 리셋 10/20/80/95 vs 배포 JSON 18/22/65/90) ③ `wifiMode` 범위 검사는 패치만, `maxEntries>0` 검사는 로드만(`C10_Config_Sys_0204.cpp`) ④ `cfg_nvsSpec_0204.json`이 실제 NVS(`SNW_RUN` 17키)와 다름(SPEC §4.10) ⑤ `freeLazySection()` 호출처 없음 ⑥ 팩토리 리셋이 AI 사용량 4키를 지우지 않음(의도 확인) | 리뷰 + `grep -rn "comfortPercentMin\|freeLazySection" src/v0204/fw` | **필요**(C++·JSON) | 📝 | 근거: [history/SPEC_MERGE_MAP_0204.md](../docs/history/SPEC_MERGE_MAP_0204.md)·`0204_019_30` P3 현행화 대조 · **진행 시점(2026-12-23 결정)**: `0204_019_30` 마감(P7) 뒤 별도 작업 단위로 `BL-040`~`BL-043` 묶음 진행, `0204_019_40`보다 먼저 — 3순위. 019_30 안에서 하지 않는 이유: P5 머리 주석 "주석 외 변경 0" 검사·P7 빌드 크기 비교와 충돌 |
| `BL-045` | 019 | P3 | TEST_MANUAL 절차 현행화 — 절차·기대값이 현재 코드와 어긋난 34항목(`> **현행 차이**` 표시): 로그 문구 부재(T-2·T-3·T-5), grep 옛 경로(T-7·T-8·T-15·T-37~T-40·T-57·T-58), 기대값(T-16 `FW_Ver_2.0.0`, T-21, T-141, T-150 `--snw-content-pb`), 분할 수(T-22·T-24), 라우트·i18n 키·UI 재편(T-30~T-33, T-47, T-70~T-72, T-95, T-151, T-152), 제거·이동 심볼(T-140·T-145·T-148), 문구(T-147), 재현 수단(T-65) | `grep -c "^> \*\*현행 차이" src/v0204/docs/verification/TEST_MANUAL_*.md` → 합계 0 (P4 시점 34) | 불필요(문서) | 📝 | `0204_019_30` P4 대상 코드 대조 — `BL-038` 시험 코드 전환 시 함께 처리 가능 |
---

## 2. 결정 대기

| ID | 그룹 | 쟁점 | 선택지(기능·동작 차이) | 권장안 | 선택안 | 결정일 |
|---|---|---|---|---|---|---|
| `DEC-01` | 020 | 사용자 중심 기능·화면 통폐합을 구현 대상으로 승격할지 | ① 전체 승격: SOP L 트랙으로 `prd`부터 재작성 ② `🧊 보류` ③ 일부(020-A/B)만 분리 승격 | ③ — 020-A/B(스마트 오토·안정성) 우선 승격, 나머지 보류 | | |
| `DEC-02` | 090 | Stage 9 스탠드얼론 음성 PoC 착수 여부 | ① 하드웨어 확보 후 착수 ② `🧊 보류`(상품화 GO 판정 전) | ② — 재개 조건: 하드웨어 확보 + 상품화 GO | | |
| `DEC-03` | 080 | 후속 백로그 2건 처리 방식 | ① `020` 승격 시 020-C(수면)에 `BL-020` 흡수 ② 독립 그룹(M 트랙)으로 착수 | ① — 수면 환경 일괄 제어(LED 소등)와 범위 중복 | | |

---

## 3. 판단 자료

### 3.1 `DEC-01` — `0204_020` 워크스트림 요약 (구 `0204_016`)

> 근거: [0204_020_10_01.md](0204_020/0204_020_10_01.md) 최종 방향(3차 검토, L148~245) — 상시 AI 자율 개입은 네트워크 의존성·지연·비용·블랙박스화 우려로 배제하고, 오프라인 자립형 **`스마트 오토` + `수면 플레이리스트` + 온디맨드 `AI 대화창`** 구조를 제안.

| ID | 영역 | 핵심 항목 | 대상 | C++ 승인 |
|---|---|---|---|:-:|
| 020-A | 자동화 모드 통폐합 (`스마트 오토`) | 스마트 쾌적+취향맞춤 오토 단일화, 프리셋 선택(`cfg_windDict_0204.json`), 체감 오프셋(±20%), 풍속 Min/Max 잠금, 반응 민감도, 재실 연동 대기 | BE(`CT10_Ctl_Comfort`) + FE + 계약 | 필요 |
| 020-B | 자동화 제어 안정성 | Override 정책·토스트, 히스테리시스·최소 유지 시간(3~5분), 상태 근거 1줄 배너 | BE(`CT10_Ctl_Ctl_Ovr`, `Comfort`) + FE | 필요 |
| 020-C | 수면 모드 플레이리스트 통합 | 3단계 수면 템플릿(입면/숙면/기상 전), DI 미세 보정, 수면 환경 일괄 제어(LED·비프·RPM), 상대/절대 시각, 홈 퀵 버튼 | BE(`Seg`) + JSON + FE | 필요 |
| 020-D | 바람 형태 통폐합 (`바람 테마`) | 프리셋+프로파일+플레이리스트 → 단일 테마, 스키마 통합·마이그레이션 | FE + JSON + `SPEC §4` | 조건부 |
| 020-E | 화면 IA 재편 | 3탭(`홈`/`바람 스튜디오`/`자동화·기기 관리`), 엔지니어링 화면(`250`/`260`/`280`) `고급 진단` 격리, 미니 플레이어 고도화 | FE(`cfg_pages`, `070.router.js`) | 불필요 |
| 020-F | 시각화·체험·AI 온디맨드 | 감성 슬라이더 3종, Live Wind Canvas, 30초 체험, AI 대화창 `스마트 오토` 인텐트 | FE + BE(`CT10_Ctl_AIAction`, `AIPrompt`) | 필요 |

- 권장 착수 순서(승격 시): `020-A/B` → `020-C`(+`BL-020`) → `020-E` → `020-D/F`
- BE 포함 항목은 `AGENTS.md` 원칙 1(사용자 승인)·원칙 4(CBD 6문서 동시 갱신) 적용

---

## 4. 해소 이력

| ID | 그룹 | 내용 | 해소일 | 해소 근거 | 해소 방식 |
|---|---|---|---|---|---|
| `BL-044` | 019 | 태스크 표 단일 정의: 스택·우선순위가 CONTRACT §1과 BUDGET §1에 중복, T-dht·T-ai 행은 CONTRACT에만 | 2026-12-23 | `0204_019_30` P4 착수 커밋 — 재판정: `grep -n "3,072\|10,240" src/v0204/docs/contracts/*.md` → BUDGET에만 | BUDGET §1·§5에 T-dht·T-ai 행 추가(코드 `xTaskCreatePinnedToCore` 인자 대조), BUDGET §1 `async_tcp` 4,096 B → §5 링크(§5 실측과 모순 해소), CONTRACT §1은 생성 주체·역할만 두고 값은 BUDGET 링크, 함수명 `_w10_ensureAiWorker` → `W10_ensureAiWorker` 정정 |
| `BL-034` | 019 | 지식 그래프 구조 결함 3건: ① 문서 섹션 연결 0개 ② `.cpp` 클래스 밖 정의가 헤더 선언에 합쳐짐 ③ API 상수 부분 문자열 오탐(`/wifi`) | 2026-12-23 | `0204_019_26` P1~P3 (`b222b05`·`49ee770`·`6a56725`) — 재판정: ③ `grep -c "cname in rtxt" tools/graphify_sync_docs.py` → 0. ① 연결 0개 섹션 0/542(기존 829 중 287은 코드 블록 셸 주석이었음). ② `graphify query "routeDiag"`에 `CL_W10_WebAPI::routeDiag() [def]` `W10_Web_Routes_System_0204.cpp` L250 표시, `.cpp` 정의 대응률 99.0%(311/314, 오버로드 3 제외) | 도구 수정 |
| `BL-035` | 019 | 지식 그래프 운용 보완 3건: ④ 운영 문서 미수록 ⑤ 브리지 대상 하드코딩 무경고 ⑥ 질의 잘림 안내 없음 | 2026-12-23 | `0204_019_26` P1·P2·P4 (`b222b05`·`49ee770`·`96b89fa`) — 재판정: ⑥ `grep -c -- "--budget" .agents/rules/graphify.md` → 1. ④ 기준 변경(PRD R09, 사용자 결정): `graphify query "BL-034"`는 graphify 점수 규칙상 충족 불가 → 운영 문서 ID 행 항목 노드 + `graphify explain "BL-034"` → 백로그 L22. ⑤ `graph_check.py metrics --simulate-missing 040.api.js` → `BRIDGE_TARGET_MISSING` 1건, 정상 실행 경고 0 | 도구·규칙 수정 |
| `BL-037` | 019 | 문서·시험 코드 해석 확장(도구 부분): ⓐ 파일명 참조 미연결 ⓑ 표기 정규화 ⓓ 짧은 API 경로 ⓔ 문서 링크 ⓕ H4·H5 ⓘ 코드 블록·mermaid, 미해석 보고, 시험 코드 ↔ T-항목 | 2026-12-23 | `0204_019_26` P1·P2·P4 (`b222b05`·`49ee770`·`ddb1341`) — 재판정: 명령 `grep -c "_build_file_node_map(nodes)"` → 1(기준 ≥2는 구현 가정 — 구조 변경 후 매핑 1회 생성·해석기 공유 L386, 의도 충족). 지표: 파일명 참조 287/287(100%), 섹션→코드 연결 1,294(≥900), `cites` 304(앵커 불일치 0), `--report`·`--json` 출력, 시험 `verifies` 18/18. 보고 `report_p5.json`(연결 1,445·모호 94·미해석 2,498)은 `0204_019_30` 기준선 | 도구 수정 |
| `BL-033` | — | graphify Git 훅(`post-checkout`·`post-commit`)이 문서 노드 없는 코드 그래프로 `graphify-out/` 덮어씀 | 2026-12-23 | `d1fe4f6`·`673a5cc` — 훅을 추적 도구 `tools/graphify_hook.py`로 위임(`install`, 원본 `*.graphify-orig` 백업): 백그라운드 `graphify update --force` → `graphify_sync_docs.py`, 노드·링크 내용이 커밋본과 같으면 부수 변경(군집·`built_at_commit`·보고서 수치·mtime) 복원, 도구 없는 이전 브랜치는 조용히 종료. 왕복 검증 중 발견한 `graphify_sync_docs.py` 비결정(공유 라벨 `path` 등의 첫 노드 선택)을 공유 라벨 미연결로 정정(문서 링크 544 → 279). 재판정: `grep -c graphify_hook.py .git/hooks/post-checkout` → 3, 브랜치 왕복 후 `git status --short` 0줄, 그래프 5,514 노드 유지, 그래프 전용 커밋 시 훅 건너뜀 | 도구 수정 (S 트랙) |
| `BL-022` | — | Agent SOP 지원 도구 3종: `plan_sync`(§0 커밋 열 자동 생성, SOP §7.2) · `progress_audit`(진행 현황·백로그 점검, SOP §8.6) · `agent-guards` CI trailer·마감 정합성 검사(SO | 2026-12-23 | `0204_019_23` P4 — `tools/plan_sync.py`(§0 커밋 열 생성·`--check`·`--lint-range`), `tools/progress_audit.py`(§8.5 점검·`--run-checks`·`--check`), `agent-guards.yml` trailer lint·audit 단계, 적용본 `r07`. 재판정: `ls tools/plan_sync.py tools/progress_audit.py` → 2, `grep -c 'plan_sync.py --lint-range' .github/workflows/agent-guards.yml` → 1. `LINT` `main..HEAD` 오류 0 | 도구 수정 (0204_019_23) |
| `BL-024` | — | `STATE_0204.md` 제목의 버전 표기 `(v3.7)`가 개정 이력 최신(v3.19, 2026-12-22 재확인)과 불일치 | 2026-12-23 | `0204_019_23` P3 — 계약 6종 제목에서 버전 제거(`DEC-019-23-03` ①, 버전 원천 = 개정 이력 첫 행). 재판정: 6종 제목 `(v` → 0건 | 문서 수정 (0204_019_23) |
| `BL-025` | — | 실기 측정 옵션(`e2e_stage8_4.py --suite 015/all`, `SNW_API_KEY`) 안내를 `TEST_PLAN_L9_L11_0204.md` T-114·`TEST_PLAN_0204.md`·스킬 `regression-run`·`AGE | 2026-12-23 | `0204_019_23` P1·P3 — `--suite`·`SNW_API_KEY` 안내: `TEST_PLAN_L9_L11` 6·`TEST_PLAN_0204` 6·스킬 `regression-run` 3·`AGENTS.md` 1건 | 문서 수정 (0204_019_23) |
| `BL-027` | — | 실기 시험 `test_rate_limit`(S5) 구조 결함: 첫 요청 결과까지 대기 후 1초 뒤 재요청 → 접수 후 5초 경과로 레이트 리밋 미발동. 레이트 리밋 자체는 정상(연속 `POST` → `429`) | 2026-12-23 | `0204_019_23` P2 — S5를 접수(202) 직후 즉시 2차 `POST` + 본문 `rate limited` 판정(`ai_busy` 구분)으로 정정. 실기: 2차 요청 24~81 ms → `429 rate limited`, 연속 3/3 PASS, base 7/7 | 도구 수정 (0204_019_23) |
| `BL-028` | 019 | `async_tcp` 태스크 스택(`4,096 B`) AI 라우트·업로드 동시 부하 시 실측 HighWaterMark 확인 및 필요 시 8 KB 상향 검토 (`BUDGET_0204.md` §5 `[F-10 관측]`) | 2026-12-23 | `0204_019_23` P3 — `/diag` `stack_hwm`·`stack_task` 계측(C++) 후 실측: `stack_task=async_tcp`, 부하 20초 후 최소 여유 **13,396 B** ≥ 819 B → 상향 불필요. BUDGET v3.21 §5 기록(기존 할당 4,096 B 기재는 실측과 모순 → 라이브러리 설정값으로 정정) | C++·도구·문서 수정 (0204_019_23) |
| `BL-030` | 012 | `0204_012_40_agent_01.md` §5 "세션 종료 체크리스트"(L2528~2539) 미체크 8건 | 2026-12-23 | `0204_019_23` P1 — `0204_012_40_agent_01.md` §5 체크박스 8건 일반 목록 전환 + 운영 루틴 주석. 재판정: `grep -c -- "- \[ \]" …agent_01.md` → 0 (`progress_audit --run-checks` 자동 판정) | 문서 수정 (0204_019_23) |
| `BL-032` | — | `e2e_stage8_4.py` 실행 환경: 시스템 Python에 `requests` 미설치 시 `ModuleNotFoundError`, cp949 콘솔에서 이모지 출력 `UnicodeEncodeError` | 2026-12-23 | `0204_019_23` P2 — `e2e_stage8_4.py` 표준 라이브러리(`urllib`) 전환(`DEC-019-23-04` ①) + stdout UTF-8 재설정. 재판정: `requests` 0건, 시스템 Python 실행 7/7 | 도구 수정 (0204_019_23) |
| `BL-023` | 014 | `rule.smartComfort`가 저장·노출되지만 제어에 반영되지 않음 | 2026-12-22 | `0204_019_10` — `tickRuleComfort()`(실행 단위별 평가·level 1 알림/2 스타일 조정·수동 변경 시 일시 중지), `/state` `control.session.ruleComfort` 노출, 계약 6문서(SPEC v2.34 등). 재판정: `grep -rn "rule.smartComfort" src/v0204/fw/control --include=*.cpp \| grep -v "v_rule\["` → 6. 실기 T-169~T-177 9/9 PASS | 신규 그룹 구현 (0204_019_10) |
| `BL-029` | 019 | API 라우트 하위 경로 가로채기(라이브러리 접두 매칭으로 상위 경로 핸들러가 `/X/...` 요청 처리) | 2026-12-22 | `W10_exactUri` 정확 일치 필터를 상위 경로 GET·POST·PATCH 11곳에 적용(PUT·DELETE `/{id}` 유지). 실기: 하위 8경로 고유 응답(`/monitor/timeline`→`events`, `/config/dirty`→dirty 플래그, `/comfort/auto`→`autoComfort`, `/system/firmware/check`, `/monitor/events`·`session-summary`, `/user_profiles/patch`→`updated`, `/motion/pir/feed`→`fed`), 상위 6경로 불변, `e2e_phase2` base 10/10·`e2e_stage8_4` 7/7. SPEC v2.35 §5 | C++ 수정 (0204_019_10 P4, 사용자 요청) |
| `BL-026` | 014 | 정적 서빙 `onNotFound` 경로의 `.gz` 직접 요청이 `Content-Encoding` 없이 `octet-stream`으로 응답 | 2026-12-22 | 실기(`192.168.123.110`, `Accept-Encoding: gzip`): `/html_v0204/app_core_0204.js.gz` → `200`, `Content-Encoding: gzip`, `application/javascript`, `Cache-Control: public, max-age=86400`, `Vary`. 회귀: 등록 경로 `/app_core_0204.js.gz` 동일, `/index.html` `no-cache` 유지. `0204_019_22` P5 | C++ 수정 (`W10_Web_Static_0204.cpp`, 0204_019_20 P5) |
| `BL-004` | 014 | 실기 `.gz` 응답 헤더 확인 | 2026-12-22 | `FW_Ver_2.0.4` 실기(`192.168.123.110`): `/app_core_0204.js`(gzip 협상)·`/app_core_0204.js.gz` → `200`, `Content-Encoding: gzip`, JS MIME, `nosniff`, `Vary`. `0204_014_18_02.md` L353 `[x]`. `onNotFound` 경로 결함은 `BL-026` | 실기 측정 (0204_018 P3) |
| `BL-005` | 015 | 실기 TC-05~07 | 2026-12-22 | `e2e_stage8_4.py --suite 015 --state-max-ms 86` 3/3 PASS: TC-05 처리 중 평균 38.6 ms(유휴 40.7 ms), TC-06 PASS, TC-07 heap 편차 0 B·`stackHwm` 최솟값 4,636 B. `0204_015_10_02.md` §9 | 실기 측정 (0204_018 P3) |
| `BL-003` | 015 | `STATE_0204.md` AI Job 슬롯 FSM 반영 + `0204_015` 문서 현행화 | 2026-12-22 | `6eaa9fc` — STATE v3.18 §1 `s_aiJob` 행·§5.1 전이표, `0204_015_10_01/02` 구현 완료·§2.2 정정·§9 결과. 재판정: `grep -c "s_aiJob" src/v0204/docs/contracts/STATE_0204.md` → 5 | 문서 보완 (0204_018) |
| `BL-010` | 012 | `0204_012_11구현.md` T-121~T-125 스니펫 체크박스 15건 | 2026-12-22 | `293187a` — "TEST_PLAN 반영 완료" 주석 + 일반 목록 전환. 재판정: `grep -c -- "- \[ \]" src/v0204/impl_plan/0204_012/0204_012_11구현.md` → 0 | 문서 정리 (0204_018, `DEC-018-01` ②) |
| `BL-011` | 012 | `0204_012_40_agent_02.md` 세션 운영 루틴 체크박스 8건 | 2026-12-22 | `293187a` — 반복 루틴 주석 + 일반 목록 전환. 재판정: 같은 방식 → 0 | 문서 정리 (0204_018) |
| `BL-012` | 013 | `0204_013_20_01.md` T-154-FE 스니펫 체크박스 7건 | 2026-12-22 | `293187a` — "TEST_PLAN 반영 완료" 주석 + 일반 목록 전환. 재판정: → 0 | 문서 정리 (0204_018, `DEC-018-01` ②) |
| `BL-013` | 014 | `0204_014_10_02.md` 초기 로드맵 체크박스 10건 | 2026-12-22 | `293187a` — 코드 대조: 반영 9건 `[x]`(설계 변경 4건 표기), 미구현 1건(#7) → `BL-023` 이관. 재판정: → 1 (BL-023 대상) | 코드 대조 정리 + 분리 (0204_018) |
| `BL-001` | 014 | `OFFLINE_ROUTES`에 `POST /ai/gemini`, `/ai/execute-action` 방어 핸들러 | 2026-12-22 | [040.api.js L89-90](../fe/src/html_v0204/js/core/040.api.js#L89-L90) 존재(`227a211` 시점 반영). 재판정: `grep -cE "re: /.+(gemini\|execute-action)" src/v0204/fe/src/html_v0204/js/core/040.api.js` → 2 | 오판 정정 (`Progress_001`의 "미등록" 판정 오류) |
