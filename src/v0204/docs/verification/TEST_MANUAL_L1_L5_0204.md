# 수동·미구현 시험 절차 L1~L5 (TEST_MANUAL_L1_L5_0204)

| 항목 | 값 |
|---|---|
| 계층 | L3 검증 |
| 목적 | 시험 코드가 아직 없는(`미구현`) 또는 사람이 직접 해야 하는(`수동`) T-항목의 절차와 기대 결과. 자동 항목은 자동 판정 밖의 보충 판정만 |
| 소유 대상 | T-1 ~ T-45 절차 — 백엔드 기본·확장 회귀, 프론트엔드 SPA, 정적 감사, 부하/안정성 ([README 정의 소유 표](../README_0204.md)) |
| 세트 버전 | [CHANGELOG](../CHANGELOG_0204.md) 첫 행 |

T-1 ~ T-45의 구분·실행 위치·대상 코드 목록은 [TEST_PLAN §5 카탈로그](TEST_PLAN_0204.md#5-t-항목-카탈로그), 표기 규칙은 [TEST_PLAN §1.2](TEST_PLAN_0204.md#12-절차-문서), 환경·사전 준비는 [TEST_PLAN §2](TEST_PLAN_0204.md#2-환경사전-준비)에 있다. 절차가 현재 코드와 어긋난 T-1 ~ T-45 항목은 `> **현행 차이**`로 표시했다(`BL-045`).

## AI 빠른 참조

| 절 | 범위 | 릴리스 필수 |
|---|---|---|
| [§1](#1-백엔드-기존-회귀-t-1--t-13) 백엔드 기존 회귀 | T-1 ~ T-13 | T-1, T-3, T-5, T-10 |
| [§2](#2-백엔드-확장-회귀-t-14--t-28) 백엔드 확장 회귀 | T-14 ~ T-28 | T-14, T-16, T-27 |
| [§3](#3-프론트엔드-spa-t-29--t-35) 프론트엔드 SPA | T-29 ~ T-35 | 7/7 |
| [§4](#4-정적-감사-t-36--t-40) 정적 감사 | T-36 ~ T-40 | CI 자동 |
| [§5](#5-부하안정성-t-41--t-45) 부하/안정성 | T-41 ~ T-45 | 병행 |

## 목차

1. [백엔드 기존 회귀 (T-1 ~ T-13)](#1-백엔드-기존-회귀-t-1--t-13)
2. [백엔드 확장 회귀 (T-14 ~ T-28)](#2-백엔드-확장-회귀-t-14--t-28)
3. [프론트엔드 SPA (T-29 ~ T-35)](#3-프론트엔드-spa-t-29--t-35)
4. [정적 감사 (T-36 ~ T-40)](#4-정적-감사-t-36--t-40)
5. [부하/안정성 (T-41 ~ T-45)](#5-부하안정성-t-41--t-45)

---

## 1. 백엔드 기존 회귀 (T-1 ~ T-13)

### T-1 F-03 (M10 tick) — PIR holdSec 정상 만료

**구분**: 미구현  
**대상 코드**: `A00_run()` · `CL_M10_MotionLogic::tick()` · `/api/v001/motion/pir/feed`

**목적**: `A00_run()`에 `g_M10_motionLogic->tick()`이 배치되어 PIR 감지 후 `holdSec` (기본 10초) 경과 시 `motionActive=false`로 전환되는지 검증.

**사전 조건**:
- `cfg_motion_0204.json` → `motion.pir.enabled = true`, `motion.pir.holdSec = 10`

**검증 절차**:
```bash
# 1. PIR 가상 감지 피드
curl -X POST http://$IP/api/v001/motion/pir/feed -d '{"pir":true}'

# 2. 즉시 상태 조회
curl -s http://$IP/api/v001/state | jq .control.sensor.motionActive

# 3. 5초 대기 후 재조회 (holdSec 미만)
sleep 5
curl -s http://$IP/api/v001/state | jq .control.sensor.motionActive

# 4. 15초 대기 후 재조회 (holdSec 경과)
sleep 10
curl -s http://$IP/api/v001/state | jq .control.sensor.motionActive
```

**합격 판정**:
- [ ] 2단계: `true`
- [ ] 3단계 (5초): `true` 유지
- [ ] 4단계 (15초): **`false`** 전환
- [ ] **[C-3] 30초 후에도 `false` 유지** (2×hold 버그 회귀 방지 — 이전 버그 시 20초 근처까지 true)
- [ ] 시리얼 로그: `[M10] motionActive=0` 출력

> **[C-3] 회귀 체크**: 이전 버그는 `holdSec=10` 시 실제 20초간 active 유지.
> 15초 시점 `false`이고 30초 시점에도 `false`면 C-3 수정 정상.

**실패 시 조치**: `A00_Main_0204.cpp`의 `A00_run()` 내 `g_M10_motionLogic->tick()` 호출 확인.

---

### T-2 F-04 (N10 tick) — NVS 런타임 저장/복구

**구분**: 미구현  
**대상 코드**: `CL_N10_NvsManager::tick()` · `CL_N10_NvsManager::flushIfNeeded()` · `/api/v001/control/reboot`

> **현행 차이**: 로그 문구 "[N10] Runtime flushed to NVS"는 코드에 없음(현재 "Runtime flushed (single commit)") — 절차 갱신 `BL-045`

**목적**: `A00_run()`에 `CL_N10_NvsManager::tick()`이 배치되어 변경된 런타임 상태가 10초 이내에 NVS 플래시에 반영되는지 검증.

**사전 조건**: 유효한 사용자 프로파일 1개 (`profileNo = 10`)

**검증 절차**:
```bash
# 1. 사용자 프로파일 활성
curl -X POST http://$IP/api/v001/control/profile/select -d '{"id":10}'

# 2. 즉시 상태 확인
curl -s http://$IP/api/v001/state | jq .control.profile.profileNo

# 3. 10초 대기 (N10 주기 플러시)
sleep 10

# 4. 소프트웨어 재부팅
curl -X POST http://$IP/api/v001/control/reboot

# 5. 부팅 완료 후 (30초) NVS 복원 확인
sleep 30
curl -s http://$IP/api/v001/metrics | jq .runtime.lastUserProfileNo
```

**합격 판정**:
- [ ] 2단계: `profileNo == 10`
- [ ] 5단계 (재부팅 후): `lastUserProfileNo == 10`
- [ ] 시리얼 로그: `[N10] Runtime flushed to NVS`

**실패 시 조치**: `A00_run()` 내 `CL_N10_NvsManager::tick()` 호출 확인.

---

### T-3 F-05 (Reload 위임) — 비동기 202 + pendingReload 폴링

**구분**: 미구현  
**대상 코드**: `CL_W10_WebAPI::routeReload()` · `CL_CT10_ControlManager::requestReload()` · `A00_run()`

> **현행 차이**: 로그 "[W10] routeReload -> 202 Accepted" 문구는 코드에 없음 — 절차 갱신 `BL-045`

**목적**: `POST /api/v001/reload`가 `async_tcp` 블로킹 없이 즉시 202 반환, `loopTask`가 실제 재로드 완료까지 `control.pendingReload` 정상 동작 검증.

**검증 절차**:
```bash
# 1. 응답 코드 + 소요 시간
curl -s -w "\nHTTP:%{http_code} TIME:%{time_total}s\n" -X POST http://$IP/api/v001/reload

# 2. 50ms 간격 pendingReload 상태 관찰
for i in {1..10}; do
  curl -s http://$IP/api/v001/state | jq .control.pendingReload
  sleep 0.05
done
```

**합격 판정**:
- [ ] HTTP: **`202 Accepted`**, 본문 `{"result":"queued"}`
- [ ] TIME: **`< 0.05s`** (50ms)
- [ ] 요청 직후: `pendingReload == true`
- [ ] 500ms 이내: `pendingReload == false`
- [ ] **[B-1] reload 중 N10 flush 블로킹 ≤ 20ms** (시리얼 타임스탬프 기준)
- [ ] 시리얼 로그 순서:
  ```
  [W10] routeReload -> 202 Accepted
  [A00] Executing pending reload (loopTask)...
  [N10] Runtime flushed (single commit)   ← [B-1] 단일 커밋 확인
  [CT10] reloadAll done
  [A00] Pending reload done (ok=1)
  ```

**실패 시 조치**: `W10_Web_Routes_Config_0204.cpp`의 `routeReload()` 및 `requestReload()` atomic CAS 로직 확인.

---

### T-4 F-05 (중복 방지) — 409 Conflict

**구분**: 미구현  
**대상 코드**: `CL_CT10_ControlManager::requestReload()` · `CL_W10_WebAPI::routeReload()`

**목적**: 이미 Reload 처리 중인 상태에서 추가 요청 시 409 반환 검증.

**검증 절차**:
```bash
# 1. 1차 요청 (202 기대)
curl -s -o /dev/null -w "%{http_code}\n" -X POST http://$IP/api/v001/reload

# 2. 즉시 (50ms 이내) 2차 요청 (409 기대)
curl -s -w "\n%{http_code}\n" -X POST http://$IP/api/v001/reload

# 3. 1초 대기 후 3차 요청 (202 기대)
sleep 1
curl -s -w "\n%{http_code}\n" -X POST http://$IP/api/v001/reload
```

**합격 판정**:
- [ ] 1차: **`202`**
- [ ] 2차: **`409`**, `{"error":"reload already pending"}`
- [ ] 3차: **`202`**

**실패 시 조치**: `requestReload()`의 `compare_exchange_strong` 로직 확인.

---

### T-5 F-06 (Motion Sim 위임) — 비동기 패치 + S10 반영

**구분**: 미구현  
**대상 코드**: `CL_W10_WebAPI::routeMotion()` · `CL_CT10_ControlManager::requestMotionSimApply()` · `CL_CT10_ControlManager::applyMotionSimConfigToSim()`

> **현행 차이**: 로그 "MotionSim apply requested (deferred)" 문구는 코드에 없음 — 절차 갱신 `BL-045`

**목적**: `POST /api/v001/motion`이 CT10 뮤텍스 대기 없이 즉시 200 반환, 다음 `tickLoop`에서 `applyMotionSimConfigToSim()` 지연 소비 검증.

**검증 절차**:
```bash
# 1. 현재 강도 확인
curl -s http://$IP/api/v001/state | jq .sim.intensity

# 2. 모션 시뮬 파라미터 패치
curl -s -w "\nHTTP:%{http_code} TIME:%{time_total}s\n" -X POST http://$IP/api/v001/motion \
  -d '{"motion":{"sim":{"intensity":85.0}}}'

# 3. 100ms 대기 후 상태 재조회
sleep 0.1
curl -s http://$IP/api/v001/state | jq .sim.intensity
```

**합격 판정**:
- [ ] HTTP: **`200`**, TIME: **`< 0.05s`**
- [ ] 3단계: `intensity == 85.0`
- [ ] 시리얼 로그:
  ```
  [CT10] MotionSim apply requested (deferred)
  [CT10] S10 runtime updated from motion.sim (intensity=85.0)
  ```

---

### T-6 I-2 정책 — 메모리 패치 후 save 없는 reload 시 소실

**구분**: 미구현  
**대상 코드**: `CL_W10_WebAPI::routeMotion()` · `CL_W10_WebAPI::routeConfigDirtySave()` · `CL_CT10_ControlManager::reloadAll()`

**목적**: `SPEC_0204.md §5.2`에 명시된 대로 메모리 패치 후 `config/save` 없이 `reload` 호출 시 디스크 원본으로 복원됨을 검증.

**검증 절차**:
```bash
# 1. 현재 강도 확인 (예: 70)
curl -s http://$IP/api/v001/state | jq .sim.intensity

# 2. intensity 85 패치 (save 없음)
curl -X POST http://$IP/api/v001/motion -d '{"motion":{"sim":{"intensity":85}}}'

# 3. reload 실행
curl -X POST http://$IP/api/v001/reload
sleep 1

# 4. 상태 조회 → 70 복원 확인
curl -s http://$IP/api/v001/state | jq .sim.intensity

# 5. 정상 순서 재검증
curl -X POST http://$IP/api/v001/motion -d '{"motion":{"sim":{"intensity":90}}}'
curl -X POST http://$IP/api/v001/config/save
curl -X POST http://$IP/api/v001/reload
sleep 1
curl -s http://$IP/api/v001/state | jq .sim.intensity
```

**합격 판정**:
- [ ] 4단계: `intensity == 70` (디스크 복원)
- [ ] 5단계: `intensity == 90` (save 후 reload 유지)

---

### T-7 I-3 (`_pendingMotionSimApply` 리셋) — 초기화 시 잔재 소거

**구분**: 미구현  
**대상 코드**: `CL_CT10_ControlManager::begin()` · `CL_CT10_ControlManager::reloadAll()`

> **현행 차이**: grep 경로 갱신 필요(src/v0204/fw/control/CT10_Ctl_Ctl_0204.cpp) — 절차 갱신 `BL-045`

**목적**: `CT10::begin()` 및 `reloadAll()` 시점 `_pendingMotionSimApply` 방어적 `false` 리셋 검증.

**검증 절차**:
```bash
# 정적 코드 확인
grep -n "_pendingMotionSimApply.store(false" \
  src/v0204/CT10_Ctl_Ctl_0204.cpp
```

**합격 판정**:
- [ ] `begin()` 내 `.store(false)` 존재
- [ ] `reloadAll()` 내 `.store(false)` 존재
- [ ] reload 실행 후 모션 시뮬 중복 적용 로그 미발생

---

### T-8 I-4 (Private 캡슐화) — 컴파일 검증

**구분**: 미구현  
**대상 코드**: `CL_CT10_ControlManager::applyMotionSimConfigToSim()` · `CT10_Ctl_0204.h`

> **현행 차이**: grep 경로 갱신 필요(src/v0204/fw/control/) — 절차 갱신 `BL-045`

**목적**: `applyMotionSimConfigToSim()`이 private으로 은닉되어 외부 모듈에서 직접 호출되지 않음 검증.

**검증 절차**:
```bash
# 1. private 섹션 확인
grep -A2 "private:" src/v0204/CT10_Ctl_0204.h | grep "applyMotionSimConfigToSim"

# 2. 외부 호출 부재 확인
grep -rn "applyMotionSimConfigToSim" src/v0204/*.cpp | \
  grep -v "CT10_Ctl_Ctl_0204.cpp"
# 기대: 0건

# 3. 빌드 성공 확인
pio run --environment esp32-s3-zero
```

**합격 판정**:
- [ ] private 섹션 내 선언 확인
- [ ] 외부 호출 0건
- [ ] 빌드 성공

---

### T-9 I-6 (번들/Gzip) — 웹 에셋 무결성

**구분**: 미구현  
**대상 코드**: `CL_W10_WebAPI::W10_registerStaticRoute()` · `CL_W10_WebAPI::W10_registerGzipServe()` · `pio_gzip_0204.py`

**목적**: Gzip 사전 압축 + 번들이 정상 서빙 검증.

**검증 절차**:
```bash
# 1. 번들 JS 3청크 gzip 헤더
for f in app_core_0204.js app_ui_0204.js app_pages_0204.js; do
  curl -sI -H "Accept-Encoding: gzip" http://$IP/html_v0204/$f | grep -iE "^HTTP|content-encoding"
done

# 2. CSS 2청크 gzip 헤더
for f in common_base_0204.css common_pages_0204.css; do
  curl -sI -H "Accept-Encoding: gzip" http://$IP/html_v0204/$f | grep -iE "^HTTP|content-encoding"
done

# 3. HTML 내 번들 참조 5개 + 내용 해시 ?v= 확인
curl -s --compressed http://$IP/html_v0204/index.html \
  | grep -oE "(app_core|app_ui|app_pages)_0204\.js\.gz\?v=[0-9a-f]{10}|common_(base|pages)_0204\.css\.gz\?v=[0-9a-f]{10}"
```

**합격 판정**:
- [ ] JS 3청크: `Content-Encoding: gzip`, 200
- [ ] CSS 2청크: `Content-Encoding: gzip`, 200
- [ ] HTML: 번들 참조 정확히 5개(JS 3 + CSS 2), 모두 동일한 `?v=<16진수 10자리>`(번들 내용 SHA-256, 빌드 시각 아님)
- [ ] **[B-5] `Vary: Accept-Encoding` 헤더 포함** (프록시 캐시 오염 방지)
- [ ] **[B-5] `Accept-Encoding: gzip;q=0` → `Content-Encoding` 미포함** (아래 T-61 상세)

---

### T-10 N-1 (`lastReloadOk`) — 상태 노출

**구분**: 미구현  
**대상 코드**: `CL_CT10_ControlManager::isLastReloadOk()` · `CL_CT10_ControlManager::reloadAll()`

**검증 절차**:
```bash
curl -s http://$IP/api/v001/state | jq .control.lastReloadOk
# 초기: true

curl -X POST http://$IP/api/v001/reload
sleep 0.5
curl -s http://$IP/api/v001/state | jq '{pending: .control.pendingReload, ok: .control.lastReloadOk}'
```

**합격 판정**:
- [ ] 초기: `true`
- [ ] reload 후: `pendingReload: false`, `lastReloadOk: true`

---

### T-11 G-1 (Accept-Encoding) — gzip/raw 분기

**구분**: 미구현  
**대상 코드**: `W10_acceptsGzip()` · `CL_W10_WebAPI::W10_registerStaticRoute()`

**검증 절차**:
```bash
# 1. gzip 포함
curl -I -H "Accept-Encoding: gzip" http://$IP/html_v0204/app_core_0204.js

# 2. gzip 미포함 (curl 기본)
curl -I http://$IP/html_v0204/app_core_0204.js
```

**합격 판정**:
- [ ] 1번: `Content-Encoding: gzip` 포함
- [ ] 2번: `Content-Encoding` 미포함 (raw)

---

### T-12 G-2/G-4 (Long Path) — regex gzip

**구분**: 미구현  
**대상 코드**: `CL_W10_WebAPI::W10_registerGzipServe()` · `W10_acceptsGzip()`

**검증 절차**:
```bash
curl -I -H "Accept-Encoding: gzip" http://$IP/html_v0204/index.html
```

**합격 판정**:
- [ ] 200 OK
- [ ] `Content-Encoding: gzip`
- [ ] `Content-Type: text/html; charset=utf-8`

---

### T-13 N-3 (Root Fallback) — 무한 루프 차단

**구분**: 미구현  
**대상 코드**: `CL_W10_WebAPI::routeStaticAssets()`

**검증 절차**:
```bash
# 정상 (메인 HTML 존재)
curl -I http://$IP/
# 기대: 302 → /index.html

# 부재 시 (수동 파일 삭제 시뮬레이션 필요, 선택)
```

**합격 판정**:
- [ ] 정상: 302 리다이렉트
- [ ] 파일 부재: 404 + 진단 메시지 (무한 루프 없음)

---

## 2. 백엔드 확장 회귀 (T-14 ~ T-28)

### T-14 A-1 — FIXED self-heal 폭주 방지

**구분**: 미구현  
**대상 코드**: `CL_CT10_ControlManager::tickSegmentSequence()` · `CL_CT10_ControlManager::applySegmentOn()`

**목적**: `tickSegmentSequence` 내 `mode == PRESET` 조건으로 FIXED 모드 무한 재호출 차단 검증.

**사전 조건**: FIXED 모드 스케줄 등록 (fixedSpeed=50, onMinutes=2, offMinutes=1)

**검증 절차**:
```bash
# 30초 관찰 후 시리얼 로그 카운트
grep -c "SegmentOn(SCH) FIXED" serial.log
```

**합격 판정**:
- [ ] 로그 카운트 **정확히 1회** (배치 A 이전: 750+ 폭주)
- [ ] WS `/state` 브로드캐스트 빈도 정상화 (`control.state === SCHEDULE_RUN` 유지)
- [ ] `sim.active == false` 유지 (FIXED 특성상 정상)

**실패 시 조치**: `CT10_Ctl_Ctl_Seg_0204.cpp`의 `tickSegmentSequence` 내 `v_seg.mode == EN_A20_SEG_MODE_PRESET` 조건 확인.

---

### T-15 A-2 — 캡슐화 위임

**구분**: 미구현  
**대상 코드**: `CL_W10_WebAPI::routeMotion()` · `CL_CT10_ControlManager::requestMotionSimApply()` · `CT10_Ctl_0204.h`

> **현행 차이**: grep 경로 갱신 필요(src/v0204/fw/) — 절차 갱신 `BL-045`

**목적**: W10에서 CT10 위임 메서드 경유 확인.

**검증 절차**:
```bash
# 1. 직접 접근 0건
grep -rn "s_control->sim\.\|s_control->motion->" src/v0204/*.cpp
# 기대: 0건

# 2. private 섹션에 motion/sim
grep -A5 "private:" src/v0204/CT10_Ctl_0204.h | grep -E "motion|sim"
```

**합격 판정**:
- [ ] grep 결과 0건
- [ ] motion/sim private 확인
- [ ] 컴파일 성공

---

### T-16 B-1 — 버전 SSOT

**구분**: 미구현  
**대상 코드**: `CL_W10_WebAPI::routeVersion()` · `A20_Const_Const_0204.h`

> **현행 차이**: 기대값 FW_Ver_2.0.0은 낡음 — 현재 FW_VERSION "FW_Ver_2.0.4" — 절차 갱신 `BL-045`

**검증 절차**:
```bash
curl -s http://$IP/api/v001/version | jq '{fw, control, config, api, simul}'
```

**합격 판정**:
- [ ] `fw == "FW_Ver_2.0.0"`
- [ ] `control == "CT10_Ctl_0204"`
- [ ] `config == "C10_Config_0204"`
- [ ] `api == "W10_Web_0204"`
- [ ] `simul == "S10_Simul_0204"`

---

### T-17 C — 매직넘버 상수화 물리 출력 무변동

**구분**: 미구현  
**대상 코드**: `S10_Simul_Physic_0204.cpp` · `S10_Simul_Const_0204.h` · `CL_S10_Simulation::tick()`

**검증 절차**:
```bash
# 1. Batch C 이전 60초 chart 스냅샷 저장 (기록)
# 2. Batch C 이후 60초 chart 스냅샷 저장
for i in {1..60}; do
  curl -s http://$IP/api/v001/state | jq -c '.sim | {windSpeed, targetWind, phase, gustActive, thermalActive}'
  sleep 1
done > chart_post_c.jsonl

# 3. 두 파일 비교
```

**합격 판정**:
- [ ] phase 시퀀스 패턴 유사
- [ ] windSpeed 평균 차이 < 5%
- [ ] gust/thermal 발생 빈도 ±1회 허용
- [ ] 최대/최소 범위 동일

---

### T-18 D-1 — WS 배치 mutex

**구분**: 미구현  
**대상 코드**: `CL_CT10_ControlManager::consumeAllDirty()` · `CT10_WS_collectPending()` · `CL_W10_WebAPI::_broadcast()`

**검증 절차**:
```bash
# 5분간 WS 4채널 구독 유지 (브라우저 DevTools)
# 지표:
# - WS 4채널 모두 정상 수신
# - chart diff 1200ms 주기
# - 시리얼 로그에 mutex timeout 없음
```

**합격 판정**:
- [ ] 4채널 지속
- [ ] chart 주기 1200ms
- [ ] mutex timeout 0건

---

### T-19 D-2/3/5 — heap 안정성

**구분**: 미구현  
**대상 코드**: `CL_W10_WebAPI::routeDiag()` · `CL_W10_WebAPI::W10_registerStaticRoute()` · `CL_S10_Simulation::toChartJson()`

**검증 절차**:
```bash
# 5분간 heap 샘플링
for i in {1..300}; do
  curl -s http://$IP/api/v001/diag | jq -c '{ts: now, heap: .heap, fs_used: .fs_used}'
  sleep 1
done > heap_log.jsonl

jq -s 'map(.heap) | {min:min, max:max, first:.[0], last:.[-1]}' heap_log.jsonl
```

**합격 판정**:
- [ ] `min > 100000` (100KB 여유)
- [ ] `last - first > -5000` (누수 없음)

---

### T-20 E — 링크 무결성

**구분**: 미구현  
**대상 코드**: `D10_Logger_0204.h`

**검증 절차**:
```bash
pio run --environment esp32-s3-zero 2>&1 | grep -iE "undefined|multiple"
# 기대: 0건

nm .pio/build/esp32-s3-zero/firmware.elf | grep -i "saveToFile"
# 기대: 0건 (E-6 제거 확인)
```

**합격 판정**:
- [ ] 링커 에러 0건
- [ ] saveToFile 심볼 부재

---

### T-21 E-2.1 — TM10 분리 SNTP 재동기화

**구분**: 미구현  
**대상 코드**: `CL_TM10_TimeManager::_onSntpTimeSync()` · `CL_TM10_TimeManager::_switchToNextServer()` · `CL_TM10_TimeManager::isTimeValid()`

> **현행 차이**: /state의 키는 control.time.valid로 보임(timeValid는 metrics·TM10 toJson) — 확인 필요 — 절차 갱신 `BL-045`

**검증 절차**:
```bash
# 재부팅 후 SNTP 상태
sleep 30
curl -s http://$IP/api/v001/state | jq .control.time.timeValid
# 기대: true
```

**합격 판정**:
- [ ] `timeValid == true`
- [ ] 시리얼 로그: `[TM10] SNTP synced OK`
- [ ] Fallback 전환 로그: `[TM10] NTP fallback switch`

---

### T-22 E-2.2 — W10 6분할 27 엔드포인트

**구분**: 미구현  
**대상 코드**: `CL_W10_WebAPI::begin()` · `W10_Web_Const_0204.h`

> **현행 차이**: W10 라우트 파일은 현재 6분할보다 많음(W10_Web_Routes*_0204.cpp 11종) — 절차 갱신 `BL-045`

**검증 절차**:
```bash
BASE=http://$IP/api/v001

# System (10)
curl -s $BASE/version | jq .module
curl -s $BASE/state | jq .control.active
curl -s $BASE/system | jq .meta.version
curl -s $BASE/motion | jq .motion.pir.enabled
curl -s $BASE/diag | jq .heap
curl -s $BASE/metrics | jq .metrics.active
curl -s $BASE/logs | jq .logs
curl -s $BASE/auth/test | jq .result
curl -s $BASE/wifi/scan | jq .wifi.scan | length
curl -s $BASE/wifi/state | jq .wifi.state.mode

# Control (5)
curl -s -X POST "$BASE/control/override/fixed?percent=50" | jq
curl -s $BASE/control/summary | jq .summary.state
curl -s $BASE/simulation | jq .sim.active
curl -s $BASE/sim/state | jq .sim.phase
curl -s -X POST $BASE/motion/pir/feed -d '{"pir":true}' | jq .fed

# Config (3)
curl -s $BASE/config | jq .system
curl -s -X POST $BASE/config/save | jq .result
curl -s $BASE/config/dirty | jq .system

# Network (3)
curl -s $BASE/wifi/config | jq .wifi.wifiMode
curl -s $BASE/system/firmware/check | jq .status
curl -s -X POST $BASE/system/time/set -d '{"timeCfg":{"syncIntervalMin":360}}' | jq .status

# CRUD (7)
curl -s $BASE/windProfile | jq .windDict.presets | length
curl -s $BASE/schedules | jq .schedules | length
curl -s $BASE/user_profiles | jq .userProfiles.profiles | length
curl -s -X POST $BASE/user_profiles/patch -d '{"userProfiles":{"profiles":[]}}' | jq .updated

# Reload
curl -s -X POST $BASE/reload | jq .result
```

**합격 판정**:
- [ ] 27 엔드포인트 모두 정상 응답 (200/202/400/404 의도된 코드)

---

### T-23 E-2.3 — C10_Sch 분할 + CRUD

**구분**: 미구현  
**대상 코드**: `CL_W10_WebAPI::routeSchedules()` · `CL_C10_ConfigManager::addScheduleFromJson()` · `C10_validateNoOverlapByDay()`

**검증 절차**:
```bash
BASE=http://$IP/api/v001

# 1. GET 기존 유지
curl -s $BASE/schedules | jq .schedules | length

# 2. POST 신규 (schNo=100)
curl -s -X POST $BASE/schedules -d '{
  "schedule": {
    "schNo":100, "name":"Test", "enabled":true,
    "period":{"enabled":true,"days":[1,1,1,1,1,1,1],"startTime":"08:00","endTime":"20:00"},
    "segments":[{"segNo":10,"onMinutes":20,"offMinutes":10,"mode":"PRESET","presetCode":"OCEAN","styleCode":"BALANCE","adjust":{}}]
  }
}' | jq

# 3. overlap 검증 (겹치는 시간 2건)
curl -s -X POST $BASE/schedules -d '{...겹치는 시간...}' | jq
# 기대: 400 에러
```

**합격 판정**:
- [ ] GET/POST/PUT/DELETE 200
- [ ] overlap 400

---

### T-24 E-2.4 — CT10_Ctl 4분할

**구분**: 미구현  
**대상 코드**: `CL_CT10_ControlManager::tickSegmentSequence()` · `CL_CT10_ControlManager::startOverrideFixed()` · `CL_CT10_ControlManager::startUserProfileByNo()`

> **현행 차이**: CT10 파일은 현재 4분할보다 많음 — 절차 갱신 `BL-045`

**검증 절차**:
```bash
# 1. FIXED 모드 스케줄 → 로그 1회 (T-14 재확인)
# 2. PRESET 모드 스케줄 → 로그 1회
# 3. Override fixed 20% → 3초 후 clear
# 4. Profile No=10 시작 → 5초 후 정지
# 5. Reload 중 스케줄 유지
```

**합격 판정**:
- [ ] FIXED/PRESET 각 로그 1회
- [ ] Override start/stop 정상
- [ ] Profile start/stop 정상
- [ ] Reload 후 스케줄 재개

---

### T-25 E-2.6 — UzProf 5분할

**구분**: 미구현  
**대상 코드**: `CL_W10_WebAPI::routeUserProfiles()` · `CL_C10_ConfigManager::addUserProfilesFromJson()` · `CL_C10_ConfigManager::deleteUserProfiles()`

**검증 절차**:
```bash
# profileNo=50 신규 → PUT → DELETE
curl -X POST $BASE/user_profiles -d '{"profile":{"profileNo":50,...}}'
curl -X PUT $BASE/user_profiles/{id} -d '{...}'
curl -X DELETE $BASE/user_profiles/{id}
```

**합격 판정**:
- [ ] POST 201
- [ ] PUT 200
- [ ] DELETE 200

---

### T-26 E-2.7 — WindDc 5분할

**구분**: 미구현  
**대상 코드**: `CL_W10_WebAPI::routeWindProfile()` · `CL_C10_ConfigManager::addWindProfileFromJson()` · `CL_C10_ConfigManager::deleteWindProfile()`

**검증 절차**:
```bash
# 프리셋 CRUD
curl -X POST $BASE/windProfile -d '{"preset":{"code":"TEST1","name":"Test","factors":{...}}}'
curl -X PUT $BASE/windProfile/{id} -d '{...}'
curl -X DELETE $BASE/windProfile/{id}

# config save
curl -X POST $BASE/config/save
```

**합격 판정**:
- [ ] CRUD 200
- [ ] config save 후 프리셋 유지
- [ ] reload 후에도 유지

---

### T-27 F-1 — Factory reset NVS 초기화

**구분**: 미구현  
**대상 코드**: `CL_C10_ConfigManager::factoryResetFromDefault()` · `CL_N10_NvsManager::resetRuntime()` · `/api/v001/control/factoryReset`

**검증 절차**:
```bash
# 1. override + profile 활성
curl -X POST $BASE/control/override/fixed?percent=50
curl -s $BASE/metrics | jq '{overrideActive, profileIdx}'
# → {"overrideActive":true,"profileIdx":0}

# 2. factory reset (자동 재부팅)
curl -X POST $BASE/control/factoryReset

# 3. 30초 후 재접속
sleep 30
curl -s $BASE/metrics | jq '{overrideActive, profileIdx}'
# → {"overrideActive":false,"profileIdx":-1}
```

**합격 판정**:
- [ ] 3단계: `false` / `-1`
- [ ] 시리얼 로그: `[C10] Factory Reset: NVS runtime reset done.`
- [ ] 재부팅 후: `[N10] Load runtime: mode=0 src=0 ...`

---

### T-28 F-2/F-3 — POST/PATCH 응답 동일성

**구분**: 미구현  
**대상 코드**: `CL_W10_WebAPI::routeSystem()` · `CL_W10_WebAPI::routeWifiConfig()`

**검증 절차**:
```bash
# system POST/PATCH
curl -s -X POST $BASE/system -d '{"meta":{"deviceName":"TestA"}}'
curl -s -X PATCH $BASE/system -d '{"meta":{"deviceName":"TestB"}}'

# wifi POST/PATCH
curl -s -X POST $BASE/wifi/config -d '{"wifi":{...}}'
curl -s -X PATCH $BASE/wifi/config -d '{"wifi":{...}}'
```

**합격 판정**:
- [ ] 응답 키 구조 완전 동일 (`updated`/`status`/`note`/`need_reboot`)
- [ ] 실패 케이스도 동일 코드 반환

---

## 3. 프론트엔드 SPA (T-29 ~ T-35)

### T-29 초기 로드 — SPA Shell 3자산

**구분**: 미구현  
**대상 코드**: `index.html` · `CL_W10_WebAPI::W10_registerGzipServe()` · `pio_gzip_0204.py`

**목적**: SPA Shell이 HTML 1 + CSS 2청크 + JS 3청크(총 6자산)만 로드 검증. (제목의 "3자산"은 HTML·CSS·JS 3종 자산을 뜻하며 앵커 호환을 위해 유지)

**검증 절차**:
```bash
# 1. 브라우저 접속
# http://$IP/

# 2. DevTools Network 탭 확인
# - HTML: 1건 (index.html)
# - CSS: 2건 (common_base_0204.css.gz, common_pages_0204.css.gz — ?v=<해시>)
# - JS: 3건 (app_core_0204.js.gz, app_ui_0204.js.gz, app_pages_0204.js.gz — ?v=<해시>)
# - 998.offline_* 요청 0건 (배포본 미포함)
# - WS: 4~5건

# 3. HTTP 총 요청 수
# 기대: 정적 자산 HTML/CSS/JS = 6건 (WS·REST API 제외)
```

**합격 판정**:
- [ ] 초기 정적 자산 HTTP 요청 6건 (HTML 1 + CSS 2 + JS 3, 모두 gzip 200)
- [ ] WS 4채널 (L1~L2)
- [ ] 총 세션 HTTP < 10건

---

### T-30 해시 라우팅 — 12페이지 마운트

**구분**: 미구현  
**대상 코드**: `070.router.js`

> **현행 차이**: 해시 목록 낡음 — 현재 ROUTES는 /home·/wind·/automation·/ai·/monitor·/settings 계층 — 절차 갱신 `BL-045`

**목적**: 12개 해시 라우트 모두 정상 마운트.

**검증 절차**:
브라우저 접속 후 URL 입력:

| # | URL | 페이지 | 마운트 |
|:---:|---|---|:---:|
| 1 | `#/dashboard` | 대시보드 | ⬜ |
| 2 | `#/chart` | 차트 | ⬜ |
| 3 | `#/schedule` | 스케줄 | ⬜ |
| 4 | `#/profiles` | 프로필 | ⬜ |
| 5 | `#/sensors` | 센서 | ⬜ |
| 6 | `#/settings` | 설정 | ⬜ |
| 7 | `#/network` | 네트워크 | ⬜ |
| 8 | `#/logs` | 로그 | ⬜ |
| 9 | `#/diagnostics` | 진단 | ⬜ |
| 10 | `#/firmware` | 펌웨어 | ⬜ |
| 11 | `#/ai` | AI | ⬜ |
| 12 | `#/info` | 정보 | ⬜ |

**추가 확인**: 각 해시 이동 시 Network 탭 **JS/CSS 재요청 0건** (캐시).

**합격 판정**:
- [ ] 12/12 페이지 마운트
- [ ] 이동 시 HTTP 0건 (캐시)

---

### T-31 레벨 접근 제어 — L1~L4

**구분**: 미구현  
**대상 코드**: `030.util.level.js` · `070.router.js`

> **현행 차이**: 페이지 수(2/6/9/12)는 라우트 재편으로 낡았을 수 있음 — 절차 갱신 `BL-045`

**검증 절차**:
```javascript
// 브라우저 콘솔

// L1: Dashboard, Info만
localStorage.setItem('snw.level', 'L1');
location.reload();
// 확인: 사이드바 Dashboard, Info만 표시

// L1에서 #/settings 직접 접근 → 경고 + Dashboard 리다이렉트
location.hash = '/settings';

// L2: +Chart/Schedule/Profiles/Sensors
localStorage.setItem('snw.level', 'L2');
location.reload();

// L3: +Settings/Network/Logs
localStorage.setItem('snw.level', 'L3');
location.reload();

// L4: 12 페이지 전체
localStorage.setItem('snw.level', 'L4');
location.reload();
```

**합격 판정**:
- [ ] L1: 2페이지 노출
- [ ] L2: 6페이지 노출
- [ ] L3: 9페이지 노출
- [ ] L4: 12페이지 노출
- [ ] L1에서 `/settings` 접근 시 경고 + 리다이렉트

---

### T-32 언어 토글 — ko/en

**구분**: 미구현  
**대상 코드**: `020.i18n.js`

> **현행 차이**: 키 nav.dashboard·dashboard.powerTitle는 020.i18n.js에 없음 — 현재 키로 교체 필요 — 절차 갱신 `BL-045`

**검증 절차**:
```javascript
// 헤더 🌐 버튼 클릭
// 한국어 → English → 한국어

// 확인:
document.querySelector('[data-i18n="nav.dashboard"]').textContent
// 한국어: '대시보드' / English: 'Dashboard'

document.querySelector('[data-i18n="dashboard.powerTitle"]').textContent
// 한국어: '전원 제어' / English: 'Power'
```

**합격 판정**:
- [ ] 언어 토글 시 nav/헤더/카드 텍스트 전환
- [ ] localStorage `snw.lang` 저장
- [ ] 새로고침 후 언어 유지

---

### T-33 대시보드 핵심 동작

**구분**: 미구현  
**대상 코드**: `200.page.dashboard.js` · `040.api.js`

> **현행 차이**: 전원·프리셋 UI 재구성됨(_onPauseToggle·_renderPresetGrid·overrideFixed()) — 절차 갱신 `BL-045`

**검증 절차**:
1. 전원 토글 → `POST /control/override/fixed?forever=true`
2. 프리셋 카드 클릭 → `POST /simulation {presetCode}`
3. 강도 슬라이더 드래그 → 300ms 후 `POST /simulation {intensity}`
4. 센서 카드 → 온도/습도/PIR 실시간 (WS 800ms)

**합격 판정**:
- [ ] 전원 On/Off 시 배지 ✋/⏸ 전환
- [ ] 프리셋 클릭 시 강조 + WS 상태 반영
- [ ] 슬라이더 변경이 PWM 갱신
- [ ] 센서 3카드 실시간

---

### T-34 설정 Save→Reload 순서

**구분**: 미구현  
**대상 코드**: `240.page.settings.js` · `040.api.js`

**검증 절차**:
1. `#/settings` 페이지 → 로그 레벨 DEBUG로 변경
2. Save 버튼 → patch → save → reload 순서 확인 (DevTools Network)
3. `pendingReload` 폴링 → `lastReloadOk: true`

**합격 판정**:
- [ ] `POST /system` → `POST /config/save` → `POST /reload` 순서
- [ ] 3~5초 내 reload 완료
- [ ] 성공 토스트 표시

---

### T-35 WS 5채널 + 자동 재연결

**구분**: 미구현  
**대상 코드**: `050.ws.js` · `010.config.js`

**검증 절차**:
1. 브라우저 DevTools Network → WS 탭
2. 5채널 구독 확인: `/ws/state`, `/ws/metrics`, `/ws/chart`, `/ws/summary`, `/ws/log`
3. **Wi-Fi 끊김 시뮬레이션** (라우터 재시작)
4. exponential backoff 관찰 (1s → 2s → 4s → 8s → 16s → 30s)
5. 3회 실패 시 REST 폴링 (2초) 자동 전환
6. Wi-Fi 복구 시 WS 재연결

**합격 판정**:
- [ ] 5채널 정상 구독
- [ ] 끊김 시 exponential backoff
- [ ] 3회 실패 → REST 폴링
- [ ] 복구 시 WS 재연결

---

## 4. 정적 감사 (T-36 ~ T-40)

### T-36 계약 문서 gate (CI)

**구분**: 미구현  
**대상 코드**: `commit_contracts_0204.py`

**검증 절차**:
```bash
python3 src/v0204/tools/commit_contracts_0204.py --dry-run --strict
```

**합격 판정**:
- [ ] exit 0
- [ ] 필수 문서 존재 — README·CHANGELOG·SPEC·FLOW·STATE·CONTRACT·BUDGET·TEST_PLAN(`commit_contracts_0204.py` `REQUIRED_FILES_V4`)
- [ ] 계약 문서 변경을 스테이징했을 때 `CHANGELOG_0204.md` 행이 함께 없으면 exit 3

---

### T-37 잔존 참조 grep

**구분**: 미구현  
**대상 코드**: `CL_C10_ConfigManager::getRootSnapshot()` · `CL_W10_WebAPI::routeMotion()`

> **현행 차이**: grep 경로 낡음(src/v0204/*.cpp → fw/**). (1) "_0204\." 패턴은 현 버전 파일명에 모두 걸려 의미 없음 — 절차 갱신 `BL-045`

**검증 절차**:
```bash
# (1) v0204 잔존
grep -rn "_0204\." src/v0204/*.h src/v0204/*.cpp | grep -v "\.md\|fe/dist\|data_src_v0204"
# 기대: 0건

# (2) A-2 캡슐화 위반
grep -rn "s_control->sim\.\|s_control->motion->" src/v0204/*.cpp
# 기대: 0건

# (3) B-2 화이트리스트 위반
grep -rn "g_A20_config_root\." src/v0204/W10_Web_Routes_*_0204.cpp | grep -v "getRootSnapshot"
# 기대: 0건
```

**합격 판정**:
- [ ] (1) 0건
- [ ] (2) 0건
- [ ] (3) 0건

---

### T-38 F-10 매크로 승격

**구분**: 미구현  
**대상 코드**: `C10_Config_Sch_Internal_0204.h` · `C10_Config_UzProf_Internal_0204.h`

> **현행 차이**: grep 경로 갱신 필요(src/v0204/fw/config/) — 절차 갱신 `BL-045`

**검증 절차**:
```bash
grep -rn "define G_C10_SCH_ID_START\|define G_C10_PROFILE_ID_START" \
  src/v0204/*_Util_0204.cpp
# 기대: 0건

grep -c "G_C10_SCH_ID_START" src/v0204/C10_Config_Sch_Internal_0204.h
# 기대: 1건
```

**합격 판정**:
- [ ] 파일 스코프 정의 0건
- [ ] Internal 헤더 정의 확인

---

### T-39 F-4 Logger 초기 INFO

**구분**: 미구현  
**대상 코드**: `main.cpp` · `CL_D10_Logger::setLevel()`

> **현행 차이**: main.cpp는 src/main.cpp(src/v0204 밖) — 문서 경로 src/v0204/main.cpp 낡음 — 절차 갱신 `BL-045`

**검증 절차**:
```bash
grep -n "setLevel(EN_L10_LOG_DEBUG)" src/v0204/main.cpp
# 기대: 0건

grep -n "setLevel(EN_L10_LOG_INFO)" src/v0204/main.cpp
# 기대: 1건
```

**합격 판정**:
- [ ] DEBUG 0건
- [ ] INFO 1건

---

### T-40 프론트엔드 하드코딩 감사

**구분**: 미구현  
**대상 코드**: `010.config.js` · `000.const.js` · `040.api.js`

> **현행 차이**: grep 경로 낡음 — 원본은 html_v0204/js/core·js/app 하위 — 절차 갱신 `BL-045`

**검증 절차**:
```bash
# (1) 하드코딩 API 경로
grep -rn "fetch('/api/" src/v0204/fe/src/html_v0204/*.js
# 기대: 0건

# (2) 하드코딩 LS 키
grep -rn "localStorage.getItem('snw\." src/v0204/fe/src/html_v0204/*.js | \
  grep -v "010.config.js"
# 기대: 0건

# (3) 하드코딩 상태 코드
grep -rnE "stateCode *=== *[0-9]" src/v0204/fe/src/html_v0204/*.js | \
  grep -v "000.const"
# 기대: 0건
```

**합격 판정**:
- [ ] (1)(2)(3) 모두 0건

---

## 5. 부하/안정성 (T-41 ~ T-45)

### T-41 Heap 안정성 (5분)

**구분**: 미구현  
**대상 코드**: `CL_W10_WebAPI::routeDiag()`

**검증 절차**:
```bash
for i in {1..300}; do
  curl -s http://$IP/api/v001/diag | jq -c '{ts: now, heap: .heap}'
  sleep 1
done > heap_5min.jsonl

jq -s 'map(.heap) | {min:min, max:max, first:.[0], last:.[-1]}' heap_5min.jsonl
```

**합격 판정**:
- [ ] `min > 100000`
- [ ] `last - first > -5000`

---

### T-42 24시간 장기 안정성

**구분**: 미구현  
**대상 코드**: `CL_W10_WebAPI::routeDiag()` · `CL_TM10_TimeManager::isTimeValid()`

**검증 절차**:
```bash
# 1시간마다 heap + SNTP 상태 + WS 카운트
for h in {1..24}; do
  curl -s http://$IP/api/v001/diag | jq -c '{h:'$h', heap:.heap, fs:.fs_used}'
  curl -s http://$IP/api/v001/state | jq -c '{h:'$h', timeValid:.control.time.valid}'
  sleep 3600
done
```

**합격 판정**:
- [ ] heap 최소값 하락 없음 (±10KB)
- [ ] SNTP timeValid 24h 유지
- [ ] 재부팅 없이 유지

---

### T-43 OTA 업데이트

**구분**: 미구현  
**대상 코드**: `CL_W10_WebAPI::routeUpdate()` · `260.page.firmware.js`

**검증 절차**:
```bash
# 브라우저 #/firmware → OTA 파일 선택 → 업로드
# 또는
curl -X POST http://$IP/api/v001/fwUpdate -F "firmware=@firmware.bin"
```

**합격 판정**:
- [ ] 업로드 진행률 표시
- [ ] 자동 재부팅
- [ ] 재부팅 후 버전 유지

---

### T-44 Factory reset 반복 3회

**구분**: 미구현  
**대상 코드**: `CL_C10_ConfigManager::factoryResetFromDefault()` · `/api/v001/control/factoryReset`

**검증 절차**:
```bash
for i in 1 2 3; do
  curl -X POST http://$IP/api/v001/control/override/fixed?percent=50
  sleep 1
  curl -X POST http://$IP/api/v001/control/factoryReset
  sleep 30
  curl -s http://$IP/api/v001/metrics | jq .overrideActive
  # 기대: false
done
```

**합격 판정**:
- [ ] 3회 모두 `overrideActive: false`
- [ ] 재부팅 후 정상 부팅

---

### T-45 브라우저 크로스 확인

**구분**: 미구현  
**대상 코드**: `070.router.js` · `200.page.dashboard.js`

**검증 절차**:
- Chrome (최신): ⬜
- Edge (최신): ⬜
- Safari (macOS/iOS): ⬜
- Firefox (최신): ⬜

각 브라우저에서 T-29~T-35 실행.

**합격 판정**:
- [ ] 4/4 브라우저 정상
