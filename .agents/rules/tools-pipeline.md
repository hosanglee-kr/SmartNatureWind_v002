---
trigger: glob
globs: "src/v0204/tools/**/*.py, src/v0204/tools/**/*.cjs"
description: "v0204 빌드/검증 파이프라인 스크립트 규칙"
---

# 파이프라인 스크립트 규칙

## 도구 배치·명명 (0204_017)
- 루트 `src/v0204/tools/` = 공개 진입점만 (AGENTS.md·CI·`platformio.ini`가 직접 호출). 기존 진입점 경로·파일명 변경 금지
- 하위 폴더: `lib/`(2개 이상 도구가 공유하는 import 전용 모듈), `test_unit/`(장치·브라우저 불필요 검사), `test_e2e/`(로컬 브라우저 E2E·Mock), `test_device/`(실기 ESP32, CI 자동 실행 금지), `.tmp/`(실행 산출물, gitignore)
- 신규 파일명: `<역할접두>_<대상>[_<세부>]_0204.<ext>` — 접두 `pio_`/`check_`/`fe_`/`run_`/`e2e_`/`mock_`/`tool_`, Node는 `.cjs` 통일
- 레거시 명칭 예외 4종: `check_i18n.py`, `validate_contracts.py`, `e2e_stage8_4.py`, `e2e_phase2.py`
- 실행 산출물(로그·스크린샷)은 `src/v0204/tools/.tmp/`에만 기록하고 API 키 값을 남기지 않는다

## 정적 에셋 파이프라인 (AGENTS.md 원칙 3)
- FE 소스 수정 시 `python src/v0204/tools/pio_gzip_0204.py` 필수
- `check_i18n.py --strict` 자동 실행됨 (staging 진입부)
- 긴급 스킵: `--no-i18n-check` 또는 `platformio.ini: custom_no_i18n_check = true`

## 계약 검증 (AGENTS.md 원칙 4)
- `commit_contracts_0204.py --dry-run --strict`
- 종료 코드: 0 정상 / 1 문서 누락 / 2 Git 오류

## 오프라인 2분할 (SYNC-2)
- `998.offline_data_0204.js` (JSON Mock 캐시)
- `998.offline_0204.js` (경량 시뮬레이터)
- `JS_BUNDLE_EXCLUDES`에 자동 등록 → LittleFS 배포 제외

## C++ Enum 동기화 (SYNC-1)
- `CT10_Ctl_0204.h` Enum → `000.const.js` 자동 주입 (마커 블록)
- 마커: `/* === AUTO-SYNC: C++ ENUM START === */`

## SSOT 자동 대조 (AUDIT-6)
- `validate_contracts.py`가 `pio_gzip_0204.py` 스테이징에서 자동 실행
- 문서(SPEC/README/BUDGET) ↔ C++ 헤더 ↔ 프론트엔드 config/offline 정합성 검증

## graphify 래퍼 규약 (Phase D)

- 정식 엔트리: `python tools/graphify_init.py <subcommand>`
- 서브커맨드: `build` / `check` / `update`(→`build --update`) / `query` / `path` / `explain` / `export` / `mcp`
- **fast path 보존**: `graphify-out/graph.json` 존재 + 자연어 질문 → `query` 직행. 재빌드 신호(`--update`, `--cluster-only`, URL) 없으면 탐지 스킵
- 원본 `SKILL.md` PowerShell은 `SKILL.original.md`로 백업 후 참조만
- AGENTS.md 원칙 2 준수: `grep_search`/무차별 `view_file` 금지 → `query`/`path`/`explain` 우선
- 코드/설계 변경 후 `build --update` 필수 (그래프 최신화)

