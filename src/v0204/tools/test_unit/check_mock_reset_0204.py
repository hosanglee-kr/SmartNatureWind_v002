#!/usr/bin/env python3
"""
소스명   : check_mock_reset_0204.py
분류     : 게이트
모듈명   : Mock API reset 무결성 검사
기능 요약:
  - test_e2e/mock_api_0204.py --port 0 기동 → MOCK_READY 대기
  - 초기 스냅샷(GET state·session/current·config·config/dirty·system·/api/mock/fault) 수집
  - 상태 변경(session start(FIXED) → pause, system 패치(dirty), fault 주입) + FSM 규약 확인(비허용 전이 400, fault 1회 소진)
  - POST /api/mock/reset → 재조회 → 휘발 필드 제거 후 Deep Equal, Mock 종료
  - 127.0.0.1 loopback만 사용(test_unit/ "네트워크 의존 금지" 규칙 예외)
  - 종료 코드: 0 PASS / 1 FAIL / 2 Mock 기동 실패
관련 문서:
  - TEST_PLAN §3.1
사용:
  python src/v0204/tools/test_unit/check_mock_reset_0204.py
"""
from __future__ import annotations

import fnmatch
import json
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

TAG = "[check_mock_reset_0204]"
HERE = Path(__file__).resolve().parent
TOOLS = HERE.parent
MOCK = TOOLS / "test_e2e" / "mock_api_0204.py"
VOLATILE = TOOLS / "test_e2e" / "fixtures" / "mock_volatile_fields_0204.json"
SNAP_PATHS = ("/api/v001/state", "/api/v001/session/current", "/api/v001/config",
              "/api/v001/config/dirty", "/api/v001/system", "/api/mock/fault")


def _req(base: str, method: str, path: str, body: dict | None = None) -> tuple[int, object]:
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(base + path, data=data, method=method,
                                 headers={"Content-Type": "application/json"} if data else {})
    try:
        with urllib.request.urlopen(req, timeout=5) as r:
            return r.status, json.loads(r.read().decode("utf-8") or "null")
    except urllib.error.HTTPError as e:
        raw = e.read().decode("utf-8", "replace")
        try:
            return e.code, json.loads(raw)
        except ValueError:
            return e.code, raw


def _strip(obj, patterns):
    if isinstance(obj, dict):
        return {k: _strip(v, patterns) for k, v in obj.items()
                if not any(fnmatch.fnmatchcase(k, p) for p in patterns)}
    if isinstance(obj, list):
        return [_strip(v, patterns) for v in obj]
    return obj


def _snapshot(base: str, patterns) -> dict:
    return {p: _strip(_req(base, "GET", p)[1], patterns) for p in SNAP_PATHS}


def main() -> int:
    patterns = json.loads(VOLATILE.read_text(encoding="utf-8"))["patterns"]
    proc = subprocess.Popen([sys.executable, str(MOCK), "--port", "0", "--exit-on-stdin-eof"],
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=subprocess.DEVNULL, text=True, encoding="utf-8")
    try:
        base = None
        deadline = time.time() + 15
        while time.time() < deadline:
            line = proc.stdout.readline() if proc.stdout else ""
            if line.startswith("MOCK_READY "):
                base = line.split()[1].strip()
                break
            if proc.poll() is not None:
                break
        if not base:
            print(f"{TAG} [ERROR] Mock 기동 실패 (MOCK_READY 미수신)")
            return 2

        fails: list[str] = []

        def expect(cond: bool, label: str) -> None:
            print(f"{TAG} {'[OK]  ' if cond else '[FAIL]'} {label}")
            if not cond:
                fails.append(label)

        before = _snapshot(base, patterns)

        code, _ = _req(base, "POST", "/api/v001/session/start", {"type": "FIXED", "payload": {"percent": 40}})
        expect(code == 200, "session/start FIXED → 200")
        code, _ = _req(base, "POST", "/api/v001/session/pause")
        expect(code == 200, "pause (ACTIVE→PAUSED) → 200")
        code, res = _req(base, "POST", "/api/v001/session/pause")
        expect(code == 400 and isinstance(res, dict) and res.get("ok") is False, "pause 재요청 (PAUSED) → 400 ok:false")
        _, cur = _req(base, "GET", "/api/v001/session/current")
        expect(isinstance(cur, dict) and cur.get("state") == "PAUSED" and cur.get("typeName") == "FIXED",
               "session/current = FIXED/PAUSED")
        code, res = _req(base, "POST", "/api/v001/system", {"system": {"logging": {"maxEntries": 77}}})
        expect(code == 200 and isinstance(res, dict) and res.get("updated") is True, "system 패치 → updated")
        _, dirty = _req(base, "GET", "/api/v001/config/dirty")
        expect(isinstance(dirty, dict) and dirty.get("system") is True, "config/dirty.system = true")
        code, _ = _req(base, "POST", "/api/mock/fault", {"path": "/api/v001/state", "status": 503, "count": 2})
        expect(code == 200, "fault 주입 등록")
        code, _ = _req(base, "GET", "/api/v001/state")
        expect(code == 503, "fault 적용 (GET state → 503)")

        mid = _snapshot(base, patterns)
        expect(mid != before, "변경 후 스냅샷이 초기와 다름 (검사 유효성)")

        code, _ = _req(base, "POST", "/api/mock/reset")
        expect(code == 200, "POST /api/mock/reset → 200")
        after = _snapshot(base, patterns)
        for p in SNAP_PATHS:
            expect(after[p] == before[p], f"reset 후 {p} 초기값과 일치")

        _, unm = _req(base, "GET", "/api/mock/unmocked")
        expect(unm == {}, f"미구현 라우트 호출 0건 ({unm})")

        print(f"{TAG} {'PASS' if not fails else f'FAIL ({len(fails)}건)'}")
        return 0 if not fails else 1
    finally:
        try:
            if proc.stdin:
                proc.stdin.close()
        except OSError:
            pass
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            proc.kill()


if __name__ == "__main__":
    if sys.platform == "win32":
        try:
            sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
        except Exception:
            pass
    sys.exit(main())
