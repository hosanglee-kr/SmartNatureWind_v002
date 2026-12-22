---
name: build-and-flash
description: "v0204 펌웨어 및 LittleFS 파일시스템 빌드/플래시. PlatformIO -j 12 병렬 빌드, 링크 무결성 검증, 잔존 참조 grep, 리소스 예산 확인 포함."
---

# 빌드 + 플래시

> ⚠️ **실행 환경**: `pio`가 PATH에 없으면 `C:\Users\A003comlhsd\.platformio\penv\Scripts\pio.exe`를 사용하며, `.platformio` 접근을 위해 `BypassSandbox: true`로 실행해야 합니다. (상세: `.agents/rules/platformio.md`)

## 펌웨어 빌드 및 업로드

```bash
# 기본 타깃 (ESP32-S3 Zero - 4MB Flash / 2MB PSRAM)
pio run -e esp32-s3-zero -j 12
pio run -e esp32-s3-zero -j 12 --target upload

# 서브 타깃 (ESP32-C3 Zero - 4MB Flash / No PSRAM)
pio run -e esp32-c3-zero -j 12
pio run -e esp32-c3-zero -j 12 --target upload
```
> 활성 env는 `platformio.ini`의 `esp32-s3-zero`(기본)·`esp32-c3-zero`(서브) 2종입니다 (`esp32-s3-n16r8`은 향후 후보/주석·참조용).
> CI 역할 분담: PR CI(`ci_1_build_009.yml`)는 `default_envs`(S3)만 빌드하고, C3를 포함한 전 env 빌드는 릴리스 워크플로(`release_v2.yml`)가 담당합니다.

## 파일시스템 (LittleFS)

```bash
# 기본 타깃
pio run -e esp32-s3-zero -j 12 --target uploadfs

# C3 타깃
pio run -e esp32-c3-zero -j 12 --target uploadfs
```

> ⚠️ `pio run --target upload` (펌웨어만 업로드) 시 프론트엔드 번들/Gzip은 갱신되지 않습니다.
> FE 정적 자산 변경 후에는 반드시 `uploadfs`를 실행해야 합니다.

> **FE Minify·번들 예산 (0204_017)**: `buildfs`/`uploadfs`는 `pio_gzip_0204.py` 훅에서 esbuild Minify와 번들 예산(`strict`, `BUDGET_0204.md §8.5.1`)을 판정합니다.
> - 사전 준비: `cd src/v0204/tools && npm ci` (Node ≥ 20). 미설치·`node` 미가용 시 `[WARN] esbuild 미가용` 후 concat 원문으로 gzip 폴백하며 빌드는 계속됩니다(예산은 해당 실행만 `warn` 강등) — 이 이미지는 Minify 되지 않은 상태이므로 배포 전 `npm ci` 후 재실행합니다.
> - 예산 초과로 `strict` 실패 시 원본 크기를 줄이거나, 의도된 증가라면 BUDGET §8.5.1 표와 `lib/fe_budget_0204.py`를 같은 커밋으로 재기준선합니다.
> - `pio_gzip_0204.py` 로그는 cp949 호환 문자만 사용하므로 빌드 로그를 파일로 리디렉션해도 됩니다(0204_017 후속 — 이전에는 `—` 문자로 PlatformIO 출력 스레드가 중단돼 빌드가 멈춤). 다른 도구 출력에서 인코딩 오류가 나면 `PYTHONIOENCODING=utf-8`을 설정합니다.
> - 빌드가 중단되면 비밀값이 주입된 `fe/dist/json/`이 남을 수 있으므로 `git checkout -- src/v0204/fe/dist/json/`으로 복원합니다(`security.md` 5항).

## 링크 무결성 검증

```bash
pio run -e esp32-s3-zero 2>&1 | grep -iE "undefined|multiple"
# 기대: 0건
```

## 잔존 참조 검증

```bash
# 이전 버전(_0203·v0203) 모듈·경로 잔존 참조
grep -rnE "_0203\.|v0203/" src/v0204/fw --include="*.h" --include="*.cpp"
# 기대: 0건
```

## B-2 화이트리스트 위반 검증

```bash
# 주석 행(//, *) 제외 — 이력 설명 주석의 오탐 방지
grep -rn "g_A20_config_root\." src/v0204/fw/web --include="W10_Web_Routes_*_0204.cpp" | grep -v "getRootSnapshot" | grep -vE ":[0-9]+:\s*(//|\*)"
# 기대: 0건
```

## A-2 캡슐화 위반 검증

```bash
grep -rn "s_control->sim\.\|s_control->motion->" src/v0204/fw --include="*.cpp"
# 기대: 0건
```
