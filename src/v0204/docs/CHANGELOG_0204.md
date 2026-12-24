# 계약 문서 변경 이력 (CHANGELOG_0204)

| 항목 | 값 |
|---|---|
| 계층 | L0 색인·이력 |
| 목적 | 스펙·계약·검증 문서 세트의 **유일한** 변경 이력. 새 행은 맨 위. 행은 `commit_contracts_0204.py --add-revision`으로 추가 |

## 세트 버전 규칙

- 형식 `CBD vMAJOR.MINOR`. 계약 변경 1건(커밋 묶음) = MINOR +1, 문서 체계 재편 = MAJOR +1. 표기 정정은 같은 버전(`--rev-ver same`)
- 문서 본문에는 버전·날짜·도입 시점을 쓰지 않는다. 문서 메타 표의 `세트 버전`은 이 문서의 첫 행을 가리킨다
- 이 파일이 커지면 연도별로 `history/CHANGELOG_<연도>.md`로 나눈다

## 버전 전환표

| 문서 | 마지막 문서별 버전 | 옛 개정 이력(보관) | 행 수 |
|---|---|---|--:|
| `SPEC_0204` | v2.36 | [history/REVISIONS_SPEC_0204.md](history/REVISIONS_SPEC_0204.md) | 41 |
| `FLOW_0204` | v3.17 | [history/REVISIONS_FLOW_0204.md](history/REVISIONS_FLOW_0204.md) | 31 |
| `CONTRACT_0204` | v3.19 | [history/REVISIONS_CONTRACT_0204.md](history/REVISIONS_CONTRACT_0204.md) | 32 |
| `STATE_0204` | v3.20 | [history/REVISIONS_STATE_0204.md](history/REVISIONS_STATE_0204.md) | 30 |
| `BUDGET_0204` | v3.21 | [history/REVISIONS_BUDGET_0204.md](history/REVISIONS_BUDGET_0204.md) | 35 |
| `TEST_PLAN_0204` | v4.16 | [history/REVISIONS_TEST_PLAN_0204.md](history/REVISIONS_TEST_PLAN_0204.md) | 35 |
| `TEST_PLAN_L1_L5_0204` | v1.2 | [history/REVISIONS_TEST_PLAN_L1_L5_0204.md](history/REVISIONS_TEST_PLAN_L1_L5_0204.md) | 3 |
| `TEST_PLAN_L6_L8_0204` | v1.2 | [history/REVISIONS_TEST_PLAN_L6_L8_0204.md](history/REVISIONS_TEST_PLAN_L6_L8_0204.md) | 3 |
| `TEST_PLAN_L9_L11_0204` | v1.10 | [history/REVISIONS_TEST_PLAN_L9_L11_0204.md](history/REVISIONS_TEST_PLAN_L9_L11_0204.md) | 11 |
| `README_0204` | v2.20 | [history/REVISIONS_README_0204.md](history/REVISIONS_README_0204.md) | 24 |
| `AGENT_OPERATIONS_0204` | v1.1 | [history/REVISIONS_AGENT_OPERATIONS_0204.md](history/REVISIONS_AGENT_OPERATIONS_0204.md) | 2 |

## 이력

| 날짜 | 세트 버전 | 대상 문서·절 | 요약 | 근거 |
|---|---|---|---|---|
| 2026-12-24 | CBD v5.14 | STATE §1·§2.4·§6.4.3, SPEC §4.6, CONTRACT §7.21, API §4.8, README §3 | 0204_020_20 반영 보완: 예약 쉼 소유권(_schHold)·단계 미러 T-loop 쓰기, F-5 해제 시점, Stop 라이프사이클(쉼 걸기·호출 경로·규칙 정지 정리), 시퀀서 진행 규칙, 타이머 만료 시 예약 쉼(TIMER-4) | 0204_020_20 |
| 2026-12-24 | CBD v5.13 | SPEC §4.2 | TriggerRule pirPause.holdSec 범위 10~3600 명시(펌웨어 하한과 일치), smartComfort level 0(끔) 파싱 복원 | 0204_020_20 |
| 2026-12-24 | CBD v5.12 | STATE §2·§7.4.2, API §4.9·§5.4·§7, SPEC §4 | 예약 쉼(판정 9단계 IDLE·USER_STOP)·예약으로 돌아가기(schedule-override false·AI release_manual_to_schedule), 프로필 상한 10, 프리셋 순번 0·기본 프리셋 삭제 409, 추가 응답 id = 실제 ID | 0204_020_20 |
| 2026-12-24 | CBD v5.11 | SPEC §3·§4.6, FLOW §11.1, BUDGET §8.5·§9 | 설정 저장 압축 JSON·크기 검증·공간 부족 시 백업 양보(B17), 배포 JSON 압축·빈 폴더 제거, LittleFS 실사용량 표기 | 0204_020_20 |
| 2026-12-24 | CBD v5.10 | TEST_PLAN §5 | 0204_020_20 실기 시험 묶음 --suite 020 카탈로그 반영(T-179~T-185: 단계 진행·완료·예약 쉼·돌아가기·프로필 상한·프리셋 순번 0·추가 응답 id) | 0204_020_20 |
| 2026-12-23 | CBD v5.9 | CONTRACT §2, STATE §1/§7.4/§8, SPEC §3/§4.10/§4.11/§5.3, API §7, BUDGET §8.5.1, TEST_MANUAL_L9_L11 T-138 | 0204_019_34 잔여 백로그 정리(BL-040~043, BL-046~048): 동시성 락 2종, AutoOff/TZ/겹침차단/클램프, NVS(코드 리셋값 포함)/팬곡선/검증 정합, CORS OPTIONS, dead code·주석·`_comp_form.css` 분리·CSS 예산 재배분·문서 정리 | 0204_019_34 |
| 2026-12-23 | CBD v5.8 | README §1, AGENT_OPERATIONS(삭제) | AGENT_OPERATIONS 흡수·삭제(세션 시작·종료·학습·문제 해결 → AGENTS.md §5, 시나리오 → AGENTS.md §2.1 작업 유형별 경로·스킬). README 문서 목록에서 운영 행 삭제, 이동 대응표 행 추가 | 0204_019_30 P6 |
| 2026-12-23 | CBD v5.8 | TEST_MANUAL_L6_L8 T-91, L9_L11 T-144·T-145·T-150 | TEST_MANUAL T-91·T-144·T-145·T-150 대상 코드에 그래프로 연결되는 JS·도구 참조 추가(CSS 파일은 그래프 노드 없음) | 0204_019_30 P4 |
| 2026-12-23 | CBD v5.8 | TEST_PLAN §5, TEST_MANUAL_L9_L11 §7~§9 | TEST_PLAN §5 T-항목 카탈로그 생성(162행: 자동 17·수동 4·미구현 141). 자동 항목 판정 대조 — 대조표 0204_019_33: 일치 12항목(T-158·T-168~T-178) TEST_MANUAL 본문 삭제, 부분 5항목(T-163~T-167)은 자동 판정·보충 판정으로, 판정 없음 4항목(T-159~T-162)은 미구현으로 | 0204_019_30 P4, 0204_019_33 |
| 2026-12-23 | CBD v5.7 | TEST_PLAN, TEST_MANUAL_L1_L5·L6_L8·L9_L11 | TEST_PLAN 표준 목차(검증 계층·환경·게이트·회귀 매트릭스·T-항목 카탈로그·장애 진단) 재편, TEST_MANUAL 3종 머리말·시점 태그 정리·T-항목 구분(수동 4·미구현 141·자동)·대상 코드 줄, 현행 차이 34항목 표시(BL-045). 환경 표 펌웨어·번들 값을 원천 링크로, 낡은 자동화 안내(audit_28·Stage 8 일괄 자동) 정정 | 0204_019_30 P4, BL-045 |
| 2026-12-23 | CBD v5.6 | TEST_MANUAL_L1_L5·L6_L8·L9_L11 | TEST_MANUAL 3종 절 구조 정렬: 절 번호 ## N., T-항목 ### T-n, 표 행·목록 항목 44개를 제목 절로(내용 그대로) | 0204_019_30 P4 |
| 2026-12-23 | CBD v5.6 | CONTRACT §1, BUDGET §1·§5 | 태스크 표 단일 정의: BUDGET §1·§5에 T-dht·T-ai 값 추가, BUDGET §1 async_tcp 스택을 §5 링크로(실측과 모순 해소), CONTRACT §1은 생성 주체·역할만 두고 값은 BUDGET 링크, AI 워커 함수명 정정 | BL-044 |
| 2026-12-23 | CBD v5.6 | STATE·CONTRACT·FLOW·API·ADR·BUDGET 코드 표기 | 표기 정정 — 코드 참조 한정 표기(DS-04): 이름만 쓴 s_stateMutex → CT10::/M10::, CT10 세션·쾌적 함수 → CL_CT10_ControlManager::, M10·N10 멤버 → 모듈::, ackEvent·setMode → ackEventState()·setProfileMode()(실제 이름). STATE §6.4.1~6.4.3 제목 앵커 변경(MOVE_MAP 3행). 모호 참조 73 → 27 | 0204_019_30 P3 |
| 2026-12-23 | CBD v5.6 | STATE §2.2 | 표기 정정 — STATE §2.2 대상 코드 줄, AGENTS.md §2 BUDGET 시작 절 §10(보관) → §9 | 0204_019_30 P3 |
| 2026-12-23 | CBD v5.6 | docs/spec → 백업 | 이전 스펙 통폐합 마감 — 대응표 history/SPEC_MERGE_MAP_0204(311행: v001 79·APP-02/FN-03 36·FN-01~07/APP-03/보완/양식 146·APP-01 50, 분석 번호 → 최종 위치), docs/spec/0204-v001·0204-v002 → src_backup/v0204_backup/docs_spec/(0바이트 2개 삭제) | 0204_019_30 P3 REQ-09 |
| 2026-12-23 | CBD v5.6 | MOVE_MAP, 링크 | P3 절 이동·제목 정리 대응을 history/MOVE_MAP_0204에 기록(121행: SPEC → SPEC·API·ADR·BUDGET, L2 제목 정리, 보관 절 → MILESTONES)하고 md_links.py rewrite로 링크 11개 재배선 | 0204_019_30 P3 |
| 2026-12-23 | CBD v5.6 | README 전체 | README 색인 재작성 — 표준 목차 7절(문서 목록·역할·소유 대상, 정의 소유 표, 변경 영향 매트릭스, 계층·폴더 규칙, 모듈↔파일 지도, 기능 → 관련 절 지도, 용어집 21항 — v002 Master Index 흡수). AGENTS.md §2에 API·ADR·CHANGELOG 행 추가, TEST_PLAN_L* 표기 → TEST_MANUAL_L*(D02 문서 집합 일치) | 0204_019_30 P3 REQ-09 |
| 2026-12-23 | CBD v5.5 | README §3~§7 | README 재편 전 §3~§7 보관 — 마일스톤(§3)·Batch G 커밋 전략(§6)·옛 6문서 워크플로·커밋 도구 설명(§4·§5, P6에서 규칙·스킬로 재작성)·실측 자원(§7, BUDGET §9와 같은 값)을 history/MILESTONES_0204로 원문 이동 | 0204_019_30 P3 |
| 2026-12-23 | CBD v5.5 | FLOW §1·§2·§2.1·§10 | FLOW 코드 기준 현행화·이전 스펙 흡수 — §1 부팅에 TM10::begin·MON::begin 추가, applySystemRuntimeFromConfig를 WDT 뒤로, §2 루프에 MON::tick 추가, §2.1 tickLoop 처리 순서 신설, §10 MOTION_BLOCKED 행 → ENV_PAUSED, F-1·F-4 행 현재형, 누락 장애 5행(NVS flush·DHT NaN·PSRAM·업로드 경합·STA 전용 폴백) (v002 FN-01·FN-02·APP-03) | 0204_019_30 P3 REQ-09 |
| 2026-12-23 | CBD v5.4 | FLOW 전체 | FLOW 형식 정리 — 표준 머리말·AI 빠른 참조·목차, 제목 시점 태그 제거(§4.1~§4.4·§7.1·§7.2·§8·§9·§13·§14 앵커 변경, 번호 유지), §14 머리에 규격 원천(SPEC §5.5~§5.7) 안내 | 0204_019_30 P3 |
| 2026-12-23 | CBD v5.4 | FLOW §4 | FLOW 제목 단계를 번호에 맞춤 — ## 4.1~4.4 → ###, 4.1.x → ####(번호·앵커 불변) | 0204_019_30 P3 |
| 2026-12-23 | CBD v5.4 | CONTRACT §1·§2·§4·§5·§6·§7.15 | CONTRACT 코드 기준 현행화·이전 스펙 흡수 — §2 MON::s_monitorMutex 추가·s_aiUsage, §1 async_tcp 스택은 BUDGET §5, §4·§4.1 정적 서빙은 onNotFound 접두 검사(정규식 아님), §5 [2-C] reloadAll 로드는 CT10 뮤텍스 밖·[2-E] s_monitorMutex 순서, §5.1 initRuleFromProfile, §6 Wi-Fi 요청 합치기, §7.15 AI-1~AI-4(isForbiddenAIFunction·차단 15종 이름·도구 14종·일일 audioSec 1,800초 403·비용 기록만) | 0204_019_30 P3 REQ-09 |
| 2026-12-23 | CBD v5.3 | CONTRACT 전체 | CONTRACT 형식 정리 — 표준 머리말·AI 빠른 참조·목차(§7.20~§7.25 포함), 제목·본문 시점 태그 제거(§5.1·§7.15~§7.25 앵커 변경, 번호 유지), §2.1 이전/이후를 현재형으로, 정의 절 대상 코드 줄. 단일 정의: §7.17·§7.22 화면 규격 본문을 SPEC §5.5·§5.7 링크와 규약 ID로 | 0204_019_30 P3 |
| 2026-12-23 | CBD v5.3 | API 전체 | API 이전 스펙(APP-01) 흡수·코드 기준 현행화 — §2~§9 엔드포인트 목록 표(라우트 94개: 메서드·경로·핸들러·인증·정확 일치), 새 절 §1.6 공통 응답 헤더·§2.5~§2.7·§4.9~§4.11·§5.3·§5.4·§6.1·§6.2·§9.1. 현행화: live-function 경로, 펌웨어 버전 2.0.4, AI 응답 스키마 6종·도구 14종·차단 명령 15종, Live 한도(일일 audioSec 1,800초 403, 비용은 기록만), pauseReason 위치·triggerRt 필드, runtime 6필드, /menu 인증 없음, /json/* 미서빙, OTA 크기 검사 없음 | 0204_019_30 P3 REQ-09 |
| 2026-12-23 | CBD v5.2 | STATE §1·§2.2·§2.3·§3·§4·§5·§6.4·§7·§8 | STATE 코드 기준 현행화·이전 스펙 흡수 — §2.2 전이 우선순위를 코드 순서 표로(AutoOff 래치 1순위, 실행 중 트리거 STOP·PAUSE가 OVERRIDE보다 먼저), §2.3·§7.3 MOTION_BLOCKED 행 → ENV_PAUSED, §1 autoOffRt → triggerRt·s_aiDailyUsage → s_aiUsage·s_dhtCache 행 추가, §6.4 백업 필드 triggerRt, §3 바람 위상 전이표, §4 Wi-Fi 모드·SoftAP 규칙, §5 NTP 서버 풀·동기 주기, §7.4 규칙 타이머 순수 가동 시간 식, §8 AI 도구 14종·Live 한도(v002 FN-01·02·04·05·APP-03) | 0204_019_30 P3 REQ-09 |
| 2026-12-23 | CBD v5.1 | STATE 전체 | STATE 형식 정리 — 표준 머리말·AI 빠른 참조·목차, 시점 태그 제거(§2.5·§3.1·§5.1·§7.4·§8 제목 앵커 변경, 번호 유지), §2.4를 규칙 문장으로, 정의 절 대상 코드 줄 | 0204_019_30 P3 |
| 2026-12-23 | CBD v5.1 | STATE §2.5·§3.1·§5.1·§7 | STATE 이력성 내용 보관 — §3.1 M10 옛 버그 타임라인·§7.4.3 autoOffRt → triggerRt 이관표를 history/MILESTONES_0204로. §7 하위 절을 번호 순(7.1→7.4)으로, §2.5·§3.1·§5.1 제목 단계를 번호에 맞춤(번호 유지) | 0204_019_30 P3 |
| 2026-12-23 | CBD v5.1 | SPEC §2·§3·§4 | 이전 스펙 흡수·현행화(SPEC) — §3 모듈 표를 파일별 역할 표로(v001 80파일, 코드 대조), §2 상태 LED 규칙, §4.6~§4.11 신설(파일 루트·원자 저장·복구, 검증·클램프·용량, 스케줄·프로필 규칙, windDict·webPage 제한, NVS 런타임 17키, 불쾌지수·팬 곡선·발생률 식 — v002 APP-02·FN-03·FN-04·FN-05). 코드와 어긋난 서술 현행화: offTime.time 기본값, STOP 모드 hysteresis 저장, 레거시 경고 로그 없음, nvsSpec 성격, reDirect 기본값, JSON 합계는 BUDGET §9 | 0204_019_30 P3 REQ-09 |
| 2026-12-23 | CBD v5.0 | API 전체 | API 형식 정리 — 표준 머리말·목차, 자원별 하위 절(공통: 인증·경로 매칭·본문·오류·시간 필드·경로 개요, State·Session·Control 8절, AI 4절 등), 시점 태그 제거·'신규' 열 삭제, 정의 절 대상 코드 줄. 값 변경 없음 | 0204_019_30 P3 |
| 2026-12-23 | CBD v5.0 | BUDGET 전체 | BUDGET 형식 정리 — 표준 머리말·AI 빠른 참조·목차, 제목·본문 시점 태그와 날짜 제거(§3·§8·§8.5.1 제목 앵커 변경, 번호 유지), 정의 절 대상 코드 줄, §8.7 갱신 주기를 현행 절 기준으로 | 0204_019_30 P3 |
| 2026-12-23 | CBD v5.0 | BUDGET §7·§8·§10 | BUDGET 이력성 절 보관 — 구버전 기준 실측(§7.1·§7.2·§8.1~§8.3·§8.5.2·§8.6)과 Batch·Phase·Stage별 예산 영향(§10)을 history/MILESTONES_0204로 원문 이동. 절 번호는 다시 매기지 않음(결번) | 0204_019_30 P3 |
| 2026-12-23 | CBD v5.0 | SPEC 전체, ADR 전체 | SPEC·ADR 형식 정리 — 표준 머리말·목차(SPEC 6절)·절 번호 재배열, 시점 태그·날짜 제거, 정의 절 대상 코드 줄, Reload 시퀀스·FE 예산·HTTP 요청 예산·시간 필드 중복은 FLOW §3·BUDGET §8·API §1 링크로, §6 코딩 컨벤션은 규칙 파일로(겹치는 항목 삭제), ADR 10건 표 템플릿 | 0204_019_30 P3 |
| 2026-12-23 | CBD v5.0 | SPEC §1.1·§5·§6.1, API, ADR | SPEC을 SPEC·API·ADR로 분리 — §5(API 규격) → API_0204, §6.1 ADR → ADR_0204, §1.1 리팩토링 이력 → history/MILESTONES_0204. 절 원문 그대로 이동(형식 정리는 다음 행) | 0204_019_30 P3 |
| 2026-12-23 | CBD v5.0 | TEST_MANUAL_L1_L5 T-36, TEST_PLAN §5 | 정적 감사 T-36 기대값을 통합 변경 이력·새 필수 문서 목록에 맞춤(7문서·UI_TERMINOLOGY → 필수 문서·CHANGELOG 동반), 문서 이동에 따른 링크·도구 경로 갱신 | 0204_019_30 P2 ③ |
| 2026-12-23 | CBD v5.0 | 전체(폴더 배치) | 문서 계층별 폴더 배치 — specification/(SPEC)·verification/(TEST_PLAN, 분할 3종 → TEST_MANUAL_L*)·docs/README(색인)·history/(AUDIT_LOG), 타 프로젝트 용어집 백업. 파일 이동만(git mv), 위치 대응은 history/MOVE_MAP_0204.md | 0204_019_30 P2 ② |
| 2026-12-23 | CBD v5.0 | 전체 | 통합 변경 이력 도입 — 문서별 개정 이력 절을 `history/REVISIONS_*`로 옮기고 이 표로 일원화. 문서 체계 재편(계층별 폴더·표준 양식)은 같은 세트 버전 안에서 진행 | `0204_019_30` |
