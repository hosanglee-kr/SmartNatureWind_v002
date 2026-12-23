---
trigger: glob
globs: "src/v0204/**/*.h, src/v0204/**/*.cpp"
description: "v0204 C++ 백엔드 규칙"
---

# C++ 백엔드 규칙 (v0204)

## 불변 원칙
- **수정 전 승인**: 목적·기능변화 정리 후 사용자 확인
- **root 접근**: `g_A20_config_root` 직접 참조 금지 → `getRootSnapshot()` 경유 (예외 없음)

## ArduinoJson v7
- 단일 `JsonDocument`, `createNested*` 금지
- `containsKey()` 금지 → `obj["k"].is<JsonVariant>()` 또는 정밀 타입 (`is<int>`, `is<const char*>`)

## 로깅 / 문자열
- `CL_D10_Logger::log(EN_L10_LOG_..., "[모듈] ...")`
- `memset` + `strlcpy`, 물리량 `1.0f` 표기

## 네이밍
| 구분 | 접두사 | 예시 |
|---|---|---|
| 클래스/구조체/Enum | `CL_`, `ST_*_t`, `EN_` | `CL_W10_WebAPI`, `ST_A20_ConfigRoot_t`, `EN_CT10_STATE_IDLE` |
| 상수/전역/정적 | `G_`, `g_`, `s_` | `G_W10_PAGES_JSON`, `g_A20_config_root`, `s_stateMutex` |
| 멤버/지역/인자 | `_`, `v_`, `p_` | `_currentSpeed`, `v_jsonDocument`, `p_requestObject` |

## 동시성 (CONTRACT §5 준수)
- 락 순서: `s_stateMutex` → (S10/C10/N10/M10) — **역방향 금지**
- async_tcp는 위임 경유: `feedPIR`, `patchSimFromJson`, `exportSimJson`
- `_session`은 mirror 전용 — `decideRunSource()`에 참여 금지 (ADR-1)

## 세션/AI 안전 계약
- Session Start 3-way 위임: `startUserProfileByNo` / `startOverridePreset` / `startOverrideFixed`
- AI 15종 위험 명령 원천 차단 (`CT10_AI::isForbiddenAIFunction()`)
- AI 도구 선언은 `CT10_AI::appendAIFunctionDeclarations()` 단일 위임 (SSOT)
- 6대 AI 라우트 `checkApiKey()` 인가 필수 + 요청 버퍼 단편화 검사 (`index + len != total`)

## 안정성·자원 규칙 (SPEC 컨벤션 이관)
- **NVS 쓰기 (B-1/B-7)**: `nvs_set_*` × N + `nvs_commit` × 1 (개별 `Preferences::put*` 금지). 반환값 `ESP_OK` 검사, 실패 시 dirty 유지 재시도 (float은 `nvs_set_blob` 4B 호환)
- **부팅 복구 (B-11)**: config root null 시 in-memory defaults + 부팅 계속. 파일 쓰기 금지 (손상 파일 보존 → 사용자 복구)
- **OTA 세션 (B-12)**: 시작 시 `Update.isRunning()` → `abort()`, 각 write 반환 검사
- **HW 파라미터 검증 (B-13)**: LED pin `0~48`, numPixels `1~16` 범위 검증
- **매크로·Include (E-2)**: 다중 .cpp 참조 매크로는 `*_Internal_0204.h`로 승격(예: `G_C10_SCH_ID_START` → `C10_Config_Sch_Internal_0204.h`). 각 분할 .cpp는 참조 심볼의 헤더를 직접 include(예: `C10_Config_Sch_JSON_0204.cpp` → `A22_Com_Lookup_0204.h`). 파일 분할 원칙은 SPEC §3.5
- **A40 자립성**: `ST_A20_AutoOff_t`/`ST_A20_Motion_t` 참조 → `A20_Const_Sch_0204.h` 자체 include

## 머리 주석 (DS-13, `HDRCHK`)
- 파일 **첫 줄**부터 `/* … */` 블록(`.h`의 `#pragma once`는 블록 뒤). 항목 순서: `소스명`(파일명) · `모듈 약어` · `모듈명` · `기능 요약`(공개 함수·라우트·태스크) · `관련 문서`(`<문서> §<번호>`, 없으면 `(없음)`) · `동시성`(해당 시) · `참고`(선택)
- 머리 주석에 이력(`[Batch …]`·`[Phase …]`·`[E-2.x]`·`[0204_0xx]`·`(vX.Y)`)·명명 규칙 블록을 쓰지 않는다 — 경위는 CHANGELOG·Git
- 검사: `python src/v0204/tools/test_unit/check_src_header_0204.py --files <파일> [--diff-base HEAD]`(주석만 바꾼 커밋은 `H09` 0 확인)

```c
/*
 * ------------------------------------------------------
 * 소스명   : W10_Web_Routes_System_0204.cpp
 * 모듈 약어 : W10
 * 모듈명   : Smart Nature Wind Web API - Routes (System & Status)
 * ------------------------------------------------------
 * 기능 요약:
 *  - routeVersion : GET /api/v001/version
 * 관련 문서:
 *  - API §2 · BUDGET §3
 * 동시성: async_tcp에서 실행, CT10::s_stateMutex 경유
 * ------------------------------------------------------
 */
```

## 참조
- 락 인벤토리: CONTRACT §2, §5
- WCET: BUDGET §2~3
- FSM: STATE §2
- AI 안전: CONTRACT §7.15, API §7
- 태스크 값(스택·우선순위·코어): BUDGET §1·§5 / 태스크 경계·위임: CONTRACT §1·§4
