# 🛠️ SmartNatureWind v0204 — 빌드·검증·문서 도구 (`src/v0204/tools/`)

`src/v0204` 프론트엔드 번들링, i18n/SSOT 계약 검증, 계약 문서 분할·인덱스·커밋, 스펙 문서 생성을 담당하는 Python 3 도구 모음입니다.

---

## 📁 도구 목록

| 스크립트 | 역할 | 주요 연동 대상 |
|---|---|---|
| [`pio_gzip_0204.py`](pio_gzip_0204.py) | FE 번들링 + Gzip(L9) + LittleFS 스테이징 + 오프라인 ZIP 생성 (`pre:` PlatformIO 훅) | `fe/src/`, `fe/dist/`, `dist/`, `check_i18n.py`, `validate_contracts.py` |
| [`check_i18n.py`](check_i18n.py) | JS/HTML 내 `i18n` 키 사용 누락 및 `ko`/`en` DICT 100% 대칭성 검증 (CI Gate) | `fe/src/html_v0204/js/core/020.i18n.js`, `index.html` |
| [`validate_contracts.py`](validate_contracts.py) | 계약 문서(SPEC) ↔ C++ 헤더 ↔ JS/JSON 스키마 3자 SSOT 정합성 검증 | `docs/contracts/SPEC_0204.md`, `fw/`, `fe/src/` |
| [`commit_contracts_0204.py`](commit_contracts_0204.py) | `docs/contracts/` 필수 계약 문서 검증 및 일괄 Git 커밋 (CI Gate 겸용) | `docs/contracts/*.md`, `docs/manual/UserManual_0204_004.md` |
| [`split_test_plan_0204.py`](split_test_plan_0204.py) | `TEST_PLAN_0204.md`를 `L1_L5` / `L6_L8` / `L9_L11` + 인덱스 파일로 분할 | `docs/contracts/TEST_PLAN*_0204.md` |
| [`enhance_index_links_0204.py`](enhance_index_links_0204.py) | 계약 문서 6종의 목차(TOC) 앵커 링크 검증 및 인덱스 보강 | `docs/contracts/*.md` |
| [`lm_spec_gen.py`](lm_spec_gen.py) | 로컬 LM Studio(`localhost:1234`)를 이용한 C++ 소스 기반 기능 스펙 초안 생성기 | `fw/` 소스 → `docs/spec/` |

---

## 🚀 주요 실행 명령

> 프로젝트 루트(`SmartNatureWind_v002/`)에서 실행하는 것을 기준으로 합니다.

### 1. 프론트엔드 번들링 & 배포 스테이징
```bash
# 전체 파이프라인 실행 (SSOT 검증 + i18n 검증 + JS/CSS 번들 + Gzip + JSON 복사 + 오프라인 ZIP)
python src/v0204/tools/pio_gzip_0204.py

# 주요 옵션
python src/v0204/tools/pio_gzip_0204.py --no-zip     # 스테이징만 수행 (ZIP 생략)
python src/v0204/tools/pio_gzip_0204.py --no-gz      # ZIP에서 .gz 제외
python src/v0204/tools/pio_gzip_0204.py --zip-only   # 스테이징 스킵, ZIP만 생성
```
- `platformio.ini`의 `extra_scripts = pre:src/v0204/tools/pio_gzip_0204.py`로 등록되어 있어 `pio run --target buildfs` / `uploadfs` 실행 시 자동 호출됩니다.

### 2. CI / 품질 검증 게이트
```bash
# i18n 키 완전성 및 ko/en 대칭성 엄격 검증
python src/v0204/tools/check_i18n.py --strict

# SSOT 3자 정합성 검증 (SPEC ↔ C++ 헤더 ↔ JS/JSON)
python src/v0204/tools/validate_contracts.py --strict

# 계약 문서 존재·무결성 드라이런 검증 (CI Gate)
python src/v0204/tools/commit_contracts_0204.py --dry-run --strict
```

### 3. 계약 문서 관리 (`docs/contracts/`)
```bash
# 계약 문서 일괄 커밋
python src/v0204/tools/commit_contracts_0204.py -m "docs(contracts): 계약 문서 갱신"

# TEST_PLAN 분할 및 목차 앵커 검증
python src/v0204/tools/split_test_plan_0204.py --dry-run
python src/v0204/tools/enhance_index_links_0204.py --verify
```

### 4. LM 기반 스펙 문서 생성
```bash
# LM Studio 로컬 API 서버(http://localhost:1234) 실행 상태에서 사용
python src/v0204/tools/lm_spec_gen.py --help
```

---

## 🔗 관련 문서 및 설정
- 프로젝트 공통 가이드: [AGENTS.md](../../../AGENTS.md)
- PlatformIO 빌드 설정: [platformio.ini](../../../platformio.ini)
- CI 워크플로우: [.github/workflows/agent-guards.yml](../../../.github/workflows/agent-guards.yml), [.github/workflows/ci_1_build_009.yml](../../../.github/workflows/ci_1_build_009.yml)
- 테스트 도구 안내: [test/README.md](../test/README.md)
