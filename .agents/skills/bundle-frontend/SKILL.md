---
name: bundle-frontend
description: "v0204 웹 프론트엔드 번들링 + esbuild Minify + 결정적 Gzip. FE 소스(fe/src/html_v0204) 수정 후 사용. SSOT·i18n 게이트, 오프라인 모듈 2종 자동 제외, 번들 예산 strict 판정, 원본/배포본 UI E2E 검증을 포함."
---

# 프론트엔드 번들 + Minify + Gzip

## 사전 준비 (최초 1회 · package-lock 변경 시)

```bash
cd src/v0204/tools && npm ci && npx playwright install chromium && cd -
```
- Node.js ≥ 20 필요. `npm ci`를 생략하면 esbuild가 없어 **Minify 없이 concat 원문으로 gzip(폴백)** 되고, 번들 예산은 해당 실행에 한해 `warn`으로 강등된다. 이 상태의 dist는 커밋하지 않는다.

## 필수 실행 (AGENTS.md 원칙 3)

1. FE 원본만 수정한다: `src/v0204/fe/src/html_v0204/js/**/*.js`, `css/*.css`, `index.html`
   - 번들 산출물(`app_core_0204.js`, `app_ui_0204.js`, `app_pages_0204.js`, `common_base_0204.css`, `common_pages_0204.css`)은 **직접 편집 금지**
   - JSON 설정 원천은 `fe/src/json/` (dist의 json은 복사본)
2. 스테이징 실행
   ```bash
   python src/v0204/tools/pio_gzip_0204.py --no-zip
   ```
   처리 순서: SSOT 대조 → i18n 게이트 → C++ Enum 동기화 → 오프라인 JSON 주입 → JS 3청크·CSS 2청크 concat → **esbuild Minify**(dist만) → **결정적 gzip**(mtime=0) → `index.html` `?v=<번들 SHA-256 10자리>` → JSON 복사 → **번들 예산 판정**
3. 통합 정적 게이트 (i18n · SSOT · 원본/배포본 JS 구문 · 민감 키 · 번들 예산)
   ```bash
   python src/v0204/tools/test_unit/run_unit_0204.py            # --only/--skip/--changed/--budget-mode/--json
   ```
4. UI 회귀 확인 (원본 + 배포본)
   ```bash
   node src/v0204/tools/test_e2e/e2e_ui_browser_check_0204.cjs          # 원본(오프라인 어댑터) 24항목
   node src/v0204/tools/test_e2e/e2e_ui_browser_check_0204.cjs --dist   # fe/dist + Mock API, ?prod 28항목
   ```
5. 장치 반영 (필요 시)
   ```bash
   pio run -e esp32-s3-zero -j 12 --target uploadfs
   ```

## 산출 위치 원칙

| 위치 | 내용 | 용도 |
|---|---|---|
| `fe/src/html_v0204/<청크>.js/.css` | concat 원문 (Minify 안 함) | 로컬 디버깅·diff 가독성 |
| `fe/dist/html_v0204/<청크>.gz` | esbuild Minify 결과의 결정적 gzip | LittleFS 배포 |

- Minify 옵션: `minifyWhitespace`·`minifySyntax`만 사용, **`minifyIdentifiers` 금지**(`window.SNW.*`·인라인 핸들러·청크 간 전역 참조 보호), `treeShaking:false`, `format`/`target` 미지정 (`lib/fe_minify_0204.cjs`)
- 결정적 gzip: 같은 입력이면 dist 바이트가 같다. 재스테이징 후 `git diff -- src/v0204/fe`에 변화가 있으면 원본 변경이 반영된 것이다 (CI `DIST_FRESH` 단계가 같은 검사를 수행)

## 검증
- `pio_gzip_0204.py` exit 0, 로그의 청크별 `raw → min → gz` 크기 확인 (`min`이 숫자가 아니라 `fallback-*`이면 폴백 발생)
- 번들 예산: 스테이징 말미 `[fe_budget_0204]` 판정 — 현행 **`strict`**(초과 시 실패), 상한 SSOT `BUDGET_0204.md §8.5.1` = `lib/fe_budget_0204.py` `DEFAULT_LIMITS_BYTES`. 모드 우선순위: `--budget-mode` > ENV `V0204_BUDGET_MODE` > `tool_config_0204.jsonc` > `warn`
- 배포본: `src/v0204/fe/dist/html_v0204/`에 `.gz` 6종(`index.html.gz` + 번들 5종)만 존재, `998.offline_*.js` 미포함
- 오프라인 모듈 2종(`998.offline_data_0204.js`, `998.offline_0204.js`)은 `JS_BUNDLE_EXCLUDES`로 자동 제외

## 옵션·긴급 우회

| 옵션 / ENV | 효과 |
|---|---|
| `--strict-minify` / `V0204_STRICT_MINIFY=1` | Minify 폴백(esbuild 미가용·변환 오류) 시 exit 1 — CI 기본 |
| `--no-minify` / `V0204_NO_MINIFY=1` | Minify 생략(긴급 우회), 예산은 `warn` 강등 |
| `--offline-only` | JSON → `998.offline_data_0204.js` 주입만 (`--zip-only`와 상호 배타) |
| `--no-i18n-check` | i18n 게이트 스킵 (사유를 커밋 메시지에 기록) |

- Minify 변환 오류가 나면 로그의 `[fe_minify] <파일>:<줄>:<열>` 위치를 원본에서 수정한다. 폴백된 dist는 커밋하지 않는다.
