---
trigger: glob
globs: "src/v0204/fe/src/**/*.css"
description: "v0204 웹 프론트엔드 CSS 규칙"
---

# 프론트엔드 CSS 규칙 (v0204)

## ⚠️ 번들 산출물 직접 편집 금지 (필수)
- `common_base_0204.css`, `common_pages_0204.css`는 `pio_gzip_0204.py`가 생성하는 **번들 결과물**이므로 **절대 직접 수정하지 않는다.**
- 반드시 `src/v0204/fe/src/html_v0204/css/*.css` 원본 모듈 파일을 수정한 뒤 `pio_gzip_0204.py`(또는 `uploadfs`)로 번들링한다.

## Z-index 계층 (ADR-4 + 0204_012)
`header(50) < nowplaying(95) < ai-fab(990) < bottom-nav(1000) < sidebar-overlay(1040) < sidebar(1050) < modal(1100) < toast(1200)`

- CSS 변수로 관리: `--snw-z-*`

## 하단 뷰포트 스택 (ADR-9 / 0204_012)
| 상태 | `--snw-fab-bottom` | `--snw-content-pb` |
|---|---|---|
| 기본 | `76px + safe-area` (≥1024px 24px) | `144px + safe-area` (≥1024px 96px) |
| `body.has-nowplaying` | `124px + safe-area` (≥1024px 72px) | `192px + safe-area` (≥1024px 140px) |

- 값의 원천은 `_variables.css`(위 표는 요약)

- `transition: bottom 0.25s` 로 부드럽게 부상

## 모바일 터치 접근성 (UI-7)
- 바람 스타일 탭: `min-height: 44px; padding: 10px 6px`

## 모달 구조 (UI-1)
- `.snw-modal-box`: Flexbox, Header/Body/Footer
- Body만 `overflow-y: auto` (Header/Footer 고정)

## 세그먼트 그리드 (UI-2)
- `.snw-seg-grid`: 2열 그리드
- 삭제 시 Undo 토스트로 복원

## 데스크톱 영구 사이드바 (ADR-10)
- `min-width: 1024px` → `.snw-app` 2열 그리드 (`var(--snw-sidebar-w) 1fr`)
- `#btn-menu` 은닉

## 머리 주석 (DS-13, `HDRCHK`)
- 첫 줄부터 `/* … */` 블록. 항목 순서: `소스명` · `레이어`(`CSS (번들 common_base_0204.css|common_pages_0204.css)` — `pio_gzip_0204.py` `CSS_CHUNKS`) · `모듈명` · `기능 요약` · `관련 문서`
- 이력 태그·`/*!` 금지. 한 줄 제목 주석(`/* === _x.css === */`)은 두지 않는다

## 참조
- SPEC §5.5 (하단 뷰포트 레이아웃)
- CONTRACT §7.17 (UI-5~UI-8)
