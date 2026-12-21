---
name: bundle-frontend
description: "v0204 웹 프론트엔드 번들링 + Gzip 압축 실행. FE 소스(fe/src/html_v0204) 수정 후 사용. i18n 검증 게이트, 오프라인 모듈 2종 자동 제외, Gzip 헤더 검증을 포함."
---

# 프론트엔드 번들 + Gzip

## 필수 실행 (AGENTS.md 원칙 3)

1. FE 원본만 수정한다: `src/v0204/fe/src/html_v0204/js/**/*.js`, `css/*.css`, `index.html`
   - 번들 산출물(`app_core_0204.js`, `app_ui_0204.js`, `app_pages_0204.js`, `common_base_0204.css`, `common_pages_0204.css`)은 **직접 편집 금지**
2. 스테이징 실행 (SSOT 대조 → i18n 게이트 → C++ Enum 동기화 → 오프라인 JSON 주입 → JS 3청크·CSS 2청크 결합 → Gzip L9 → JSON 복사)
   ```bash
   python src/v0204/tools/pio_gzip_0204.py --no-zip
   ```
3. 통합 정적 게이트 (i18n · SSOT · 원본/배포본 JS 구문 · 민감 키 · 번들 예산)
   ```bash
   python src/v0204/tools/test_unit/run_unit_0204.py            # --only/--skip/--budget-mode 지원
   ```
4. UI 회귀 확인
   ```bash
   node src/v0204/tools/test_e2e/e2e_ui_browser_check_0204.cjs
   ```
5. 장치 반영 (필요 시)
   ```bash
   pio run -e esp32-s3-zero -j 12 --target uploadfs
   ```

## 검증
- `pio_gzip_0204.py` exit 0, 로그의 청크별 `raw → gz` 크기 확인
- 번들 예산: 스테이징 말미 `[fe_budget_0204]` 판정 (현행 `warn`, 상한 SSOT `BUDGET_0204.md §8.5.1`). 모드 지정: `--budget-mode strict` 또는 ENV `V0204_BUDGET_MODE`
- 배포본: `src/v0204/fe/dist/html_v0204/`에 `.gz` 6종(`index.html.gz` + 번들 5종)만 존재, `998.offline_*.js` 미포함
- 오프라인 모듈 2종(`998.offline_data_0204.js`, `998.offline_0204.js`)은 `JS_BUNDLE_EXCLUDES`로 자동 제외
- 긴급 시 i18n 게이트 스킵: `--no-i18n-check` (사유를 커밋 메시지에 기록)

> 0204_017 P3~P4에서 `--dist` E2E, esbuild Minify, 예산 `strict` 전환이 추가되면 본 절차를 갱신한다.
