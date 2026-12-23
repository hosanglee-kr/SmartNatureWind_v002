---
trigger: glob
globs: "src/v0204/tools/**/*.py, src/v0204/tools/**/*.cjs, tools/*.py"
description: "v0204 빌드/검증 파이프라인 스크립트 규칙"
---

# 파이프라인 스크립트 규칙

## 도구 배치·명명 (0204_017)
- 루트 `src/v0204/tools/` = 공개 진입점만 (AGENTS.md·CI·`platformio.ini`가 직접 호출). 기존 진입점 경로·파일명 변경 금지
- 하위 폴더: `lib/`(2개 이상 도구가 공유하는 import 전용 모듈), `test_unit/`(장치·브라우저 불필요 검사), `test_e2e/`(로컬 브라우저 E2E·Mock), `test_device/`(실기 ESP32, CI 자동 실행 금지), `.tmp/`(실행 산출물, gitignore)
- 신규 파일명: `<역할접두>_<대상>[_<세부>]_0204.<ext>` — 접두 `pio_`/`check_`/`fe_`/`run_`/`e2e_`/`mock_`/`tool_`, Node는 `.cjs` 통일
- 레거시 명칭 예외 4종: `check_i18n.py`, `validate_contracts.py`, `e2e_stage8_4.py`, `e2e_phase2.py`
- 시험 함수 docstring 표기 규약(첫 줄 `T-xxx: 제목`, 둘째 줄 `대상: …`): 스킬 `regression-run` §2. 판정 로직과 무관한 메타데이터로, 지식 그래프의 `verifies`·`tests`·`calls_api` 연결 근거다(0204_019_26 DS-10)
- 실행 산출물(로그·스크린샷)은 `src/v0204/tools/.tmp/`에만 기록하고 API 키 값을 남기지 않는다

## 머리 주석 (DS-13, `HDRCHK`)
- `.py` 모듈 docstring(`#!`·인코딩 줄 다음, 첫 문장) · `.cjs` `#!` 다음 `//` 블록 · `.bat` `@echo off` 다음 `REM` 블록 · `.ps1` 첫 줄 `<# … #>` · `.sh` `#!` 다음 `#` 블록
- 항목 순서: `소스명` · `분류`(`빌드`·`게이트`·`그래프`·`시험`·`운영`) · `모듈명` · `기능 요약` · `관련 문서`(없으면 `(없음)`) · `사용`(실행 예, 필수)
- `argparse(description=__doc__)`처럼 docstring을 출력하는 도구는 `--help` 문구가 머리 주석을 따른다
- 검사: `python src/v0204/tools/test_unit/check_src_header_0204.py --files <파일> [--diff-base HEAD]`(Python은 docstring을 뺀 AST 비교)

```python
"""
소스명   : check_i18n.py
분류     : 게이트
모듈명   : i18n DICT 키 완전성 검증
기능 요약:
  - SNW.I18n.t('key') 참조 키가 020.i18n.js DICT에 있는지 검사, 없으면 --strict에서 exit 1
관련 문서:
  - (없음)
사용:
  python src/v0204/tools/check_i18n.py [--strict]
"""
```

## 정적 에셋 파이프라인 (AGENTS.md 원칙 3)
- FE 소스 수정 시 `python src/v0204/tools/pio_gzip_0204.py` 필수
- `check_i18n.py --strict` 자동 실행됨 (staging 진입부)
- 긴급 스킵: `--no-i18n-check` 또는 `platformio.ini: custom_no_i18n_check = true`

## Minify·결정적 gzip·번들 예산 (0204_017 P4)
- 의존성: `src/v0204/tools/package.json` + `package-lock.json` (esbuild·playwright 정확 버전 고정) → `npm ci`. `node_modules/`는 gitignore
- Minify는 **dist `.gz`에만** 적용, 원본 트리 `<청크>.js/.css`는 concat 원문 유지. `lib/fe_minify_0204.cjs` 옵션 변경 금지: `minifyIdentifiers` 금지, `treeShaking:false`, `format`/`target` 미지정
- 폴백(NFR-02): `node`/esbuild 미가용·변환 오류 → 청크 단위 concat 원문 gzip + `[WARN]`, 예산은 해당 실행만 `warn` 강등. CI는 `V0204_STRICT_MINIFY=1`로 폴백을 실패 처리. 긴급 우회 `V0204_NO_MINIFY=1`
- gzip은 `_write_gz_deterministic()`(mtime=0, 파일명 공백)만 사용 — `gzip.open()` 직접 호출 금지. 캐시 버스팅 `?v=`는 번들 5종 내용 SHA-256 10자리 (빌드 시각 금지)
- 번들 예산 SSOT: `BUDGET_0204.md §8.5.1` ↔ `lib/fe_budget_0204.py` `DEFAULT_LIMITS_BYTES` (같은 커밋으로 갱신), 모드는 `tool_config_0204.jsonc` `budget.mode`(현행 `strict`)
- SCons 훅 내부에서는 `__file__`이 정의되지 않으므로 경로는 `project_root`(`env["PROJECT_DIR"]`) 기준으로 계산
- PlatformIO 훅(`pio_gzip_0204.py`)의 로그 문자열은 **cp949로 인코딩 가능한 문자만** 사용 (`—`·이모지 금지, `-`·`->` 사용). Windows에서 pio 출력을 파일로 리디렉션하면 비호환 문자에서 PlatformIO 출력 스레드가 중단돼 빌드가 멈춘다

## 계약 검증 (AGENTS.md 원칙 4)
- `commit_contracts_0204.py --dry-run --strict`
- 종료 코드: 0 정상 / 1 문서 누락 / 2 Git 오류 / 3 계약 문서 변경에 CHANGELOG 행 없음
- 계약 문서 변경 이력 1행: `commit_contracts_0204.py --add-revision "요약" --targets "문서 §절" --refs "작업 ID" [--rev-ver same] --revision-only`(통합 이력 `CHANGELOG_0204.md`)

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
- 코드/설계 변경 후 `python tools/graphify_hook.py run` 필수 (그래프 최신화 — 재생성 `--force` + 문서 동기화, `update_graph.bat`도 같은 경로). `graphify update .`·`graphify_init.py build --update`는 문서 노드를 다시 붙이지 않거나 덮어쓰기를 거부하므로 쓰지 않는다
- **Git 훅 (BL-033)**: `post-checkout`·`post-commit`은 `tools/graphify_hook.py`로 위임 — 백그라운드에서 `graphify update . --force` → `graphify_sync_docs.py` → `GRAPH_REPORT.md` 재생성(실패 시 경고 블록, 0204_019_37 DS-06) 실행, `graph.json`이 커밋본과 같으면 부수 변경(보고서 수치·mtime) 복원. 새 클론·`graphify hook install` 재실행 후에는 `python tools/graphify_hook.py install`로 재설치, 끄기 `GRAPHIFY_SKIP_HOOK=1`, 수동 갱신도 같은 경로 `python tools/graphify_hook.py run`(0204_019_26 DS-13)

