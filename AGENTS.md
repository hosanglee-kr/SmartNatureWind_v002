# 🌌 SmartNatureWind v0204 — 공통 에이전트 가이드 (AGENTS.md)

> **Claude Code + Google Antigravity IDE 공통 SSOT**.
> 경로별 규칙은 `.agents/rules/`(Antigravity)와 `.claude/rules/`(Claude Code)에서 자동 로드.
> `.claude/`는 `tools/sync-agent-configs.py`로 생성된 미러 — **직접 편집 금지**.

---

## 1. 개발 환경

| 항목 | 내용 |
|---|---|
| MCU | ESP32-S3 Zero (기본, 4MB Flash / 2MB PSRAM), ESP32-C3 Zero (서브, 4MB / No PSRAM), ESP32-S3-N16R8 (향후 후보/주석·참조용, 16MB/8MB) |
| 파티션 | `boards/partitions_4mb_ota_0204.csv` (S3/C3 공통 — `app0`/`app1` 각 1,856 KB, `spiffs` 256 KB, `coredump` 64 KB) |
| 빌드 | PlatformIO + Arduino-ESP32 (`-std=gnu++17`), default env: `esp32-s3-zero`, **`-j 12` 필수** |
| 파일시스템 | LittleFS (`./src/v0204/fe/dist`) |
| 에셋 파이프라인 | `pio_gzip_0204.py` (54 JS + 20 CSS → 5청크 + esbuild Minify + 결정적 Gzip L9 + 예산 `strict`) · 사전 `cd src/v0204/tools && npm ci` (Node ≥ 20) |
| 활성 버전 | **v0204** (FW_Ver_2.0.4) / C++·에셋 모두 `_0204` 접미사 |

---

## 2. SSOT 계약 문서 맵 — **섹션 단위 Read**

전체 파일을 여는 대신 **필요 섹션만** 최소 범위로 Read한다.

| 문서 | 언제 여는가 | **시작 섹션** | 링크 |
|---|---|---|---|
| SPEC_0204.md | 스키마/API/핀맵 변경 | §4, §5 | [SPEC §4](src/v0204/docs/specification/SPEC_0204.md#4-설정-파일-스키마) · [§5](src/v0204/docs/specification/SPEC_0204.md#5-통신-및-api-사양) |
| API_0204.md | REST/WS 엔드포인트·응답 필드 | §1, 해당 자원 절 | [API](src/v0204/docs/specification/API_0204.md) |
| ADR_0204.md | 아키텍처 결정 | — | [ADR](src/v0204/docs/specification/ADR_0204.md) |
| CHANGELOG_0204.md | 계약 문서 변경 이력(세트 버전) | 이력 표 첫 행 | [CHANGELOG](src/v0204/docs/CHANGELOG_0204.md) |
| CONTRACT_0204.md | 락/위임/태스크 경계 | §2, §5, §7.{해당 배치} | [§2](src/v0204/docs/contracts/CONTRACT_0204.md#2-뮤텍스스핀락세마포어-인벤토리) · [§5](src/v0204/docs/contracts/CONTRACT_0204.md#5-락-획득-순서-및-데드락-방지) · [§7](src/v0204/docs/contracts/CONTRACT_0204.md#7-감사-관측-및-이슈-추적표) |
| STATE_0204.md | FSM/단일 Writer | §2, §6, §7 | [§2](src/v0204/docs/contracts/STATE_0204.md#2-ct10-메인-제어-상태머신-7-state-fsm) · [§6](src/v0204/docs/contracts/STATE_0204.md#6-위임-플래그-라이프사이클-f-05-f-06) · [§7](src/v0204/docs/contracts/STATE_0204.md#7-autooff-래치-및-이벤트-상태) |
| FLOW_0204.md | 새 시퀀스/부팅 | §1, §2, §11~14 | [§1](src/v0204/docs/contracts/FLOW_0204.md#1-부팅-시퀀스-a00_init) · [§2](src/v0204/docs/contracts/FLOW_0204.md#2-메인-루프-파이프라인-a00_run) · [§13](src/v0204/docs/contracts/FLOW_0204.md#13-stage-8-ai-제어-및-gemini-live-실시간-음성-시퀀스) · [§14](src/v0204/docs/contracts/FLOW_0204.md#14-웹-uiux-동적-뷰포트-레이아웃-및-인터랙션-흐름-0204_012-신규) |
| BUDGET_0204.md | WCET/RAM/Flash/번들 | §2, §3, §8.5, §10 | [§2](src/v0204/docs/contracts/BUDGET_0204.md#2-looptask-wcet-예산-a00_run) · [§8.5](src/v0204/docs/contracts/BUDGET_0204.md#85-예산-대비-실측-판정) · [§10](src/v0204/docs/contracts/BUDGET_0204.md#10-batch-af-예산-영향-요약) |
| **TEST_PLAN_0204.md** | 레이어 개요/매트릭스/게이트 | §1, §4, §6 | [§1 링크](src/v0204/docs/verification/TEST_PLAN_0204.md#1-분할-파일-링크) · [§4 매트릭스](src/v0204/docs/verification/TEST_PLAN_0204.md#4-회귀-매트릭스-요약) |
| **TEST_MANUAL_L1_L5_0204.md** | T-1~T-45 실행 | §2~§6 | [L1_L5](src/v0204/docs/verification/TEST_MANUAL_L1_L5_0204.md) |
| **TEST_MANUAL_L6_L8_0204.md** | T-46~T-113 실행 | §3.1~§3.4 | [L6_L8](src/v0204/docs/verification/TEST_MANUAL_L6_L8_0204.md) |
| **TEST_MANUAL_L9_L11_0204.md** | T-114~T-178 실행 (Stage 8/9, Phase 2, 규칙 스마트 쾌적, 진단·자원) | §3.5~§3.10 | [L9_L11](src/v0204/docs/verification/TEST_MANUAL_L9_L11_0204.md) |
| **AUDIT_LOG_0204.md** | **감사 이력** | §1~§11 | [AUDIT_LOG](src/v0204/docs/history/AUDIT_LOG_0204.md) |
| **AGENT_OPERATIONS_0204.md** | **운영 표준** | §1~§5 | [OPS](src/v0204/docs/contracts/AGENT_OPERATIONS_0204.md) |
| README_0204.md | CBD 워크플로/커밋 도구 | §4, §5 | [README §4](src/v0204/docs/README_0204.md) |
| **UserManual_0204_*.md** | **개발 시 참조하지 않음** (사용자 문서) | — | — |
| **0204_Impl_method_R007.md** | **구현 작업 절차(Agent SOP) 프로젝트 적용본** — 신규 그룹 착수·문서 작성·마감·커밋 | §0, §3, §5.2, §7, §8, §P | [적용본](src/v0204/impl_plan/Impl_method/0204_Impl_method_R007.md) · [§3 워크플로](src/v0204/impl_plan/Impl_method/0204_Impl_method_R007.md#3-에이전트-실행-워크플로-4-phase-sop) · [§8 진행 관리](src/v0204/impl_plan/Impl_method/0204_Impl_method_R007.md#8-진행-현황--백로그-관리) · [공통 원본](src/v0204/impl_plan/Impl_method/Impl_method_R007.md) |
| **0204_impl_progress_01.md** | 전체 그룹 진행 현황 · 세션 재개 시작점 | §1, §2 | [진행 현황](src/v0204/impl_plan/0204_impl_progress_01.md) |
| **0204_impl_backlog_01.md** | 잔여 작업(`BL`)·결정 대기(`DEC`) 원천 | §1, §2 | [백로그](src/v0204/impl_plan/0204_impl_backlog_01.md) |

---

## 3. 4대 불변 원칙 (위반 시 즉시 리젝트)

### 원칙 1 — 백엔드 수정 승인
C++ 소스(`.h`, `.cpp`) 수정이 필요하면 **목적·기능변화를 먼저 정리해 사용자 승인**을 받는다.
프론트/문서/스크립트만 수정할 때는 승인 불필요.

### 원칙 2 — Graph-First
1. `graphify query "<질문>"` / `path` / `explain`으로 **파일:라인 확정**
2. 확정된 최소 라인 범위만 `Read`
3. 작업 후 `python tools/graphify_hook.py run` (또는 `cmd /c update_graph.bat`) — 코드 재생성(`--force`)과 문서 동기화를 한 번에 수행. `graphify update .` 단독 실행은 노드 감소로 덮어쓰기를 거부하므로 쓰지 않는다

무차별 `grep_search`/`view_file` 금지.

### 원칙 3 — 정적 에셋 파이프라인
FE 소스(`fe/src/html_v0204/`) 수정 시:
- **번들 산출물(`app_core_0204.js`, `app_ui_0204.js`, `app_pages_0204.js`, `common_base_0204.css`, `common_pages_0204.css`) 직접 편집 금지** → 반드시 `js/*.js` · `css/*.css` 원본 수정
- 수정 후 **반드시** 실행:
```

python src/v0204/tools/pio_gzip_0204.py

```
- 오프라인 모듈 2종(`998.offline_data_0204.js`, `998.offline_0204.js`)은 자동 제외
- `check_i18n.py --strict` 게이트 자동 실행
- 배포본(`fe/dist`)만 esbuild Minify(식별자 유지), 원본 트리 번들은 concat 원문. 번들 예산 `strict`(BUDGET §8.5.1) 초과 시 실패
- dist는 결정적 gzip이므로 재스테이징 후 `git diff -- src/v0204/fe` 변화분을 원본 변경과 함께 커밋 (CI `DIST_FRESH`)

### 원칙 4 — CBD 계약 동시 갱신
인터페이스/FSM/스키마 변경 시 **6문서 동시 갱신** 후 커밋:
```

python src/v0204/tools/commit_contracts_0204.py --dry-run --strict

```

---

## 4. 주요 CLI (상세는 Skill 참조)

> **원칙 2 (Graph-First) 실행 순서**:
> `check` → `query` (자연어 직행) → 최소 라인 Read → 작업 → `python tools/graphify_hook.py run`

| 작업 | 명령 | Skill |
|---|---|---|
| 빌드 + 플래시 | `pio run -e esp32-s3-zero -j 12 [--target upload/uploadfs]` (`BypassSandbox: true`, 미인식 시 `%USERPROFILE%\.platformio\penv\Scripts\pio.exe`) | `build-and-flash` |
| 계약 갱신 | `commit_contracts_0204.py --dry-run --strict` | `contract-update` |
| 회귀 실행 | `python src/v0204/tools/test_device/e2e_stage8_4.py <IP> [--suite base\|015\|all]` · `e2e_phase2.py <IP> [--suite base\|019\|all]` (기기 API 키: 환경 변수 `SNW_API_KEY`) / TEST_PLAN T-항목 | `regression-run` |
| UI E2E 점검 | `node src/v0204/tools/test_e2e/e2e_ui_browser_check_0204.cjs [--dist]` (원본 / 배포본+Mock API) | `regression-run` |
| 프론트 번들 | `pio_gzip_0204.py` (+ `check_i18n.py --strict`, esbuild Minify, 번들 예산 `strict`) | `bundle-frontend` |
| 통합 정적 게이트 | `python src/v0204/tools/test_unit/run_unit_0204.py` (i18n·SSOT·JS 구문·민감 키·예산) | `bundle-frontend` |
| 그래프 질의 | `graphify query "<q>"` | `graphify` |
| 그래프 갱신 | `python tools/graphify_hook.py run` (또는 `cmd /c update_graph.bat`) | `graphify` |
| 그래프 탐색 | `graphify explain "<concept>"` / `graphify path "<A>" "<B>"` | `graphify` |
| 동기화 | `python tools/sync-agent-configs.py [--check]` | — |

---

## 5. 세션 학습 영속화

- **Claude Code**: Auto memory 자동 (`~/.claude/projects/<repo>/memory/`)
- **Antigravity**: `/learn` 명령으로 수동 저장 (rules/skill 제안 → 승인)

**저장 대상**
- 반복 지적 (예: "`_0204` 접미사 누락은 리젝트")
- 마일스톤 결정 (예: "ADR-10 데스크톱 영구 사이드바 확정")

**저장 금지**: 이미 AGENTS.md/계약서에 명시된 내용, 코드에서 유추 가능한 정보

---

## 6. 코드 컨벤션 → 경로 트리거 rules

| 경로 | 규칙 파일 |
|---|---|
| `src/v0204/**/*.{h,cpp}` | `.agents/rules/backend-cpp.md` |
| `src/v0204/fe/src/**/*.js` | `.agents/rules/frontend-js.md` |
| `src/v0204/fe/src/**/*.css` | `.agents/rules/frontend-css.md` |
| `src/v0204/docs/contracts/**/*.md` | `.agents/rules/contracts.md` |
| `src/v0204/tools/*.py` | `.agents/rules/tools-pipeline.md` |
| `src/v0204/impl_plan/**/*.md` | `.agents/rules/impl_method.md` |

---

## 7. 구현 방법론 (Agent SOP) 바인딩

신규 기능·개선·도구 작업은 [Agent SOP 적용본 `0204-R007-r08`](src/v0204/impl_plan/Impl_method/0204_Impl_method_R007.md)(공통 원본 `R007-r09` 기준)을 따른다. 아래는 요약이며 전체 값은 적용본 §0, 게이트는 적용본 §5.2, 프로젝트 전용 규칙은 적용본 §P가 원천이다.

| 문서 | 역할 | 수정 조건 |
|---|---|---|
| [공통 원본 `Impl_method_R007.md`](src/v0204/impl_plan/Impl_method/Impl_method_R007.md) | 여러 프로젝트에 공통 적용하는 일반화된 방법론 | **다른 프로젝트에도 공통으로 필요한 사항만** 프로젝트 고유 값을 제거·일반화해 개정 → 적용본에 전파 |
| [적용본 `0204_Impl_method_R007.md`](src/v0204/impl_plan/Impl_method/0204_Impl_method_R007.md) | 본 프로젝트에 바인딩해 적용하는 방법론 | 본 프로젝트에만 해당하는 값·규칙·예외 → 문서 일반 정보·§0·§5.2·**§P**에만 반영(공통 절 직접 수정 금지) |

| 키 | 값 |
|---|---|
| `docs_path` | `src/v0204/impl_plan/0204_<그룹번호>/` |
| `index_path` / `backlog_path` | `src/v0204/impl_plan/0204_impl_progress_01.md` / `0204_impl_backlog_01.md` |
| `archive_path` | `src_backup/v0204_backup/impl_plan_backup/` |
| `project_version` | `0204` → 작업 문서명 `0204_<그룹>_<작업순번>_<유형>_<파일리비전>.md` (예: `0204_019_10_prd_01.md`; 작업순번 = 작업 단위 `1x`·`2x`… + 문서 순서 `x0` prd · `x1` design · `x2` plan_checklist) |
| `approval_required` | C++ 수정(원칙 1), 인터페이스·FSM·스키마·동시성 변경(원칙 4) |
| `commit_policy` | `on-request` |
| `branch_pattern` | `<type>/0204_<그룹>-<slug>` |
| `trailer_required` | `Refs`, `Phase` (그룹 무관 커밋은 `Refs: none`) |
| `gates` | 적용본 §5.2 (`BUILD_S3`·`UNIT`·`STAGING`·`E2E_*`·`CONTRACTS`·`LINKS`·`SYNC`·`BUILD_C3`·`DEVICE`) |

- **기존 그룹(`0204_010`~`0204_015`, `0204_017`, `0204_020`, `080`, `090`)**: SOP 이전 양식(레거시)이므로 재작성하지 않는다. 재개·승격 시점에만 SOP 양식으로 새 파일을 만든다(SOP §8.2).
- **세션 시작 시**: 구현 작업이면 진행 현황 파일 → 대상 그룹 `plan_checklist` §0 재개 정보 순으로 확인한다(SOP §4.2).
- **변경 위치 판정**: "다른 프로젝트에도 그대로 필요한가?" → 예: 공통 원본 / 아니오: 적용본 §P / 판단이 어려우면 적용본 §P에 먼저 두고 다른 프로젝트에서도 필요해질 때 승격(공통 원본 "관리 원칙").
- **공통 원본 개정 시**: 적용본의 공통 절을 원본과 맞추고(§0·§5.2·§P 보존) 적용본 리비전과 "적용 기준 원본", 본 절·`.agents/rules/impl_method.md`의 인용 리비전을 함께 갱신한다.

---

*모든 기술 답변은 정중한 **한국어**로 작성한다.*
