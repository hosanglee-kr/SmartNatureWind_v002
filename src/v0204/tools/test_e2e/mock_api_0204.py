#!/usr/bin/env python3
"""
mock_api_0204.py — v0204 FE용 Mock REST/WS 서버 (0204_017 DS-08, P3 코어 + P5 확장)

[목적]
  장치 없이 `index.html?prod`(온라인 경로)로 FE를 구동한다. 표준 라이브러리만 사용.

[서빙]
  - 정적: 원본 모드 fe/src/html_v0204 + fe/src/json  /  --dist 모드 fe/dist/html_v0204 + fe/dist/json (원본 폴백 없음)
      · <name>.gz 가 있으면 Content-Encoding: gzip 으로 응답 (`/` → index.html[.gz])
      · 원본 모드에서 `.gz` 요청인데 압축본이 없으면 같은 이름의 비압축 concat 번들로 응답
  - REST (GET): 설정류는 fe/src/json SSOT 파일을 그대로, 런타임류는 fixtures/mock_defaults_0204.json
  - WebSocket: /ws/{state,metrics,chart,summary,log} 핸드셰이크 수락, state 는 연결 시 상태 1회 푸시
  - 미구현 /api/* : 404 {"error":"unmocked"} + 경로·횟수 기록 (GET /api/mock/unmocked 로 조회)
  - [P5] 세션 FSM (W10_Web_Routes_Session_0204.cpp 와 동일 응답·상태 코드)
      POST /api/v001/session/{start,pause,resume,stop}, GET /api/v001/session/current
      상태: ACTIVE / PAUSED / COMPLETED (비활성 typeName "NONE"). 비허용 전이는 펌웨어와 같이 400 + ok:false
      전이 시 /ws/state 브로드캐스트, GET /api/v001/state 의 control.session 동기화
  - [P5] 설정: POST|PATCH /api/v001/system(딥 머지, dirty 표시) → POST /api/v001/config/save(dirty 해제)
      GET /api/v001/system·/config 에 메모리 상태 반영 (파일에는 절대 기록하지 않음), POST /api/v001/reload → queued
  - [P5] 제어 훅: POST /api/mock/reset (초기 스냅샷 복원 + fault 해제 + WS 브로드캐스트)
                POST /api/mock/fault {"path","status","count","delay_ms","method"?} / GET /api/mock/fault (잔여 조회)

[사용]
  python src/v0204/tools/test_e2e/mock_api_0204.py [--port 0] [--dist] [--verbose] [--exit-on-stdin-eof]
  → stdout 첫 줄: MOCK_READY http://127.0.0.1:<port>
"""
from __future__ import annotations

import argparse
import base64
import copy
import gzip as _gzip  # noqa: F401  (gz 파일은 바이트 그대로 전송)
import hashlib
import json
import mimetypes
import signal
import struct
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlsplit

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "lib"))
import tool_common_0204 as tc  # noqa: E402

WS_GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"
WS_CHANNELS = {"state", "metrics", "chart", "summary", "log"}
MIME = {".html": "text/html; charset=utf-8", ".js": "application/javascript; charset=utf-8",
        ".css": "text/css; charset=utf-8", ".json": "application/json; charset=utf-8",
        ".svg": "image/svg+xml", ".png": "image/png", ".ico": "image/x-icon"}

SSOT_ROUTES = {
    "/api/v001/system": "cfg_system_0204.json",
    "/api/v001/wifi/config": "cfg_wifi_0204.json",
    "/api/v001/motion": "cfg_motion_0204.json",
    "/api/v001/schedules": "cfg_schedules_0204.json",
    "/api/v001/user_profiles": "cfg_userProfile_0204.json",
    "/api/v001/windDict": "cfg_windDict_0204.json",
    "/api/v001/windProfile": "cfg_windDict_0204.json",  # 오프라인 listWindProfiles 와 동일 (windDict 파일 전체)
}
CONFIG_ALL_KEYS = {  # GET /api/v001/config (오프라인 getConfigAll 과 동일 키)
    "system": "cfg_system_0204.json", "wifi": "cfg_wifi_0204.json", "motion": "cfg_motion_0204.json",
    "schedules": "cfg_schedules_0204.json", "userProfiles": "cfg_userProfile_0204.json",
    "windDict": "cfg_windDict_0204.json", "nvsSpec": "cfg_nvsSpec_0204.json", "webPage": "cfg_pages_0204.json",
}


SESSION_TYPES = ["NONE", "PLAYLIST", "PRESET", "FIXED", "AUTO_FULL", "AUTO_SELECT"]
TRIGGERS = ["NONE", "MANUAL", "SCHEDULE", "AUTO_COMFORT", "MANUAL_AUTO_FULL", "MANUAL_AUTO_SELECT"]
FAULT_STATUSES = {400, 401, 403, 404, 409, 500, 503}


def _deep_merge(dst: dict, patch: dict) -> bool:
    """patch 를 dst 에 재귀 병합. 값이 바뀌면 True."""
    changed = False
    for k, v in patch.items():
        if v is None:
            continue
        if isinstance(v, dict) and isinstance(dst.get(k), dict):
            changed |= _deep_merge(dst[k], v)
        elif dst.get(k) != v:
            dst[k] = copy.deepcopy(v)
            changed = True
    return changed


class MockState:
    def __init__(self, repo: Path, cfg: dict, dist: bool):
        p = cfg["paths"]
        self.html_root = (repo / (p["fe_dist_html"] if dist else p["fe_src_html"])).resolve()
        self.json_root = (repo / (p["fe_dist_json"] if dist else p["fe_src_json"])).resolve()
        self.ssot_json = (repo / p["fe_src_json"]).resolve()
        self.dist = dist
        fx = json.loads((HERE / "fixtures" / "mock_defaults_0204.json").read_text(encoding="utf-8"))
        self.unmocked: dict[str, int] = {}
        self.lock = threading.RLock()
        self.ws_state_clients: set = set()

        files = set(SSOT_ROUTES.values()) | set(CONFIG_ALL_KEYS.values())
        cfg_files = {f: json.loads((self.ssot_json / f).read_text(encoding="utf-8"))
                     for f in sorted(files) if (self.ssot_json / f).is_file()}
        routes = fx["routes"]
        self._initial = {
            "routes": routes,
            "cfg": cfg_files,
            "session": routes.get("/api/v001/session/current") or {"active": False, "typeName": "NONE", "state": "COMPLETED"},
            "dirty": routes.get("/api/v001/config/dirty") or {},
        }
        self.faults: list[dict] = []
        self._restore()

    # ---------- 상태 스냅샷 ----------
    def _restore(self) -> None:
        init = copy.deepcopy(self._initial)
        self.routes: dict = init["routes"]
        self.cfg: dict = init["cfg"]
        self.session: dict = init["session"]
        self.dirty: dict = init["dirty"]

    def reset(self) -> None:
        with self.lock:
            self._restore()
            self.faults = []

    # ---------- 조회 ----------
    def state_doc(self) -> dict:
        doc = copy.deepcopy(self.routes.get("/api/v001/state") or {})
        ctl = doc.setdefault("control", {})
        ctl["session"] = copy.deepcopy(self.session)
        return doc

    def api_get(self, path: str):
        with self.lock:
            if path in SSOT_ROUTES:
                return copy.deepcopy(self.cfg.get(SSOT_ROUTES[path]))
            if path == "/api/v001/config":
                return {k: copy.deepcopy(self.cfg[f]) for k, f in CONFIG_ALL_KEYS.items() if f in self.cfg}
            if path == "/api/v001/state":
                return self.state_doc()
            if path == "/api/v001/session/current":
                return copy.deepcopy(self.session)
            if path == "/api/v001/config/dirty":
                return copy.deepcopy(self.dirty)
            data = self.routes.get(path)
            return copy.deepcopy(data) if data is not None else None

    def note_unmocked(self, method: str, path: str) -> None:
        with self.lock:
            key = f"{method} {path}"
            self.unmocked[key] = self.unmocked.get(key, 0) + 1

    # ---------- fault 주입 ----------
    def add_fault(self, spec: dict) -> tuple[int, dict]:
        path = spec.get("path")
        status = spec.get("status")
        if not isinstance(path, str) or not path.startswith("/api/v001/"):
            return 400, {"error": "path must start with /api/v001/"}
        if status not in FAULT_STATUSES:
            return 400, {"error": f"status must be one of {sorted(FAULT_STATUSES)}"}
        count = int(spec.get("count", 1))
        delay = max(0, min(int(spec.get("delay_ms", 0)), 10000))
        method = (spec.get("method") or "").upper() or None
        with self.lock:
            self.faults.append({"path": path, "status": status, "count": max(1, count),
                                "delay_ms": delay, "method": method})
            return 200, {"ok": True, "faults": copy.deepcopy(self.faults)}

    def take_fault(self, method: str, path: str) -> dict | None:
        with self.lock:
            for f in self.faults:
                if f["path"] == path and (f["method"] in (None, method)):
                    f["count"] -= 1
                    hit = dict(f)
                    if f["count"] <= 0:
                        self.faults.remove(f)
                    return hit
        return None

    # ---------- 세션 FSM (W10_Web_Routes_Session_0204.cpp 응답 규약) ----------
    def session_start(self, body: dict) -> tuple[int, dict]:
        type_str = str(body.get("type") or "PRESET").upper()
        if type_str not in SESSION_TYPES or type_str == "NONE":
            return 400, {"error": "invalid_session_type"}
        if type_str == "AUTO_FULL":
            trig = "MANUAL_AUTO_FULL"
        elif type_str == "AUTO_SELECT":
            trig = "MANUAL_AUTO_SELECT"
        else:
            trig = str(body.get("trigger") or "MANUAL").upper()
            trig = trig if trig in TRIGGERS else "MANUAL"
        payload = body.get("payload") if isinstance(body.get("payload"), dict) else {}
        sess = {"active": True, "type": SESSION_TYPES.index(type_str), "typeName": type_str,
                "trigger": TRIGGERS.index(trig), "state": "ACTIVE", "pausedAccumMs": 0}
        if type_str == "PLAYLIST":
            prof = self._find_profile(payload.get("profileId"))
            if prof is None:
                return 400, {"ok": False, "error": "start_failed"}
            steps = prof.get("segments") or prof.get("steps") or []
            sess.update({"profileId": prof.get("profileId"), "profileNo": prof.get("profileNo"),
                         "profileName": prof.get("name", ""), "currentStep": 1,
                         "totalSteps": len(steps) if isinstance(steps, list) else 0, "loopCount": 0})
        elif type_str == "PRESET":
            sess.update({"presetCode": payload.get("presetCode", ""), "styleCode": payload.get("styleCode", "")})
        elif type_str == "FIXED":
            try:
                pct = float(payload.get("percent", 0))
            except (TypeError, ValueError):
                return 400, {"ok": False, "error": "start_failed"}
            if not 0 < pct <= 100:
                return 400, {"ok": False, "error": "start_failed"}
            sess["percent"] = pct
        # [0204_019] 세션 규칙·규칙 스마트 쾌적 런타임 (실기와 같은 키, 개입 시뮬레이션 없음)
        rule = payload.get("rule") if isinstance(payload.get("rule"), dict) else {}
        sc = rule.get("smartComfort") if isinstance(rule.get("smartComfort"), dict) else {}
        try:
            level = int(sc.get("level", 2))
        except (TypeError, ValueError):
            level = 2
        try:
            period = max(int(sc.get("intervalMin", 5)), 5)
        except (TypeError, ValueError):
            period = 5
        rc_unit = type_str in ("PRESET", "PLAYLIST")
        sess["rule"] = rule
        sess["ruleComfort"] = {"active": bool(sc.get("enabled")) and level > 0 and rc_unit, "level": level,
                               "periodMin": period, "nextEvalSec": period * 60,
                               "paused": bool(payload.get("ruleComfortPaused")) and rc_unit,
                               "lastAction": "NONE", "recStyle": ""}
        with self.lock:
            self.session = sess
        return 200, {"ok": True, "result": "session_started", "type": type_str}

    def _find_profile(self, profile_id):
        root = self.cfg.get("cfg_userProfile_0204.json") or {}
        profs = (root.get("userProfiles") or root).get("profiles") or []
        for prof in profs:
            if str(prof.get("profileId")) == str(profile_id):
                return prof
        return None

    def session_pause(self) -> tuple[int, dict]:
        with self.lock:
            if self.session.get("state") == "ACTIVE" and self.session.get("active"):
                self.session["state"] = "PAUSED"
                return 200, {"ok": True, "result": "session_paused"}
        return 400, {"ok": False, "error": "not_active_or_already_paused"}

    def session_resume(self) -> tuple[int, dict]:
        with self.lock:
            if self.session.get("state") == "PAUSED":
                self.session["state"] = "ACTIVE"
                return 200, {"ok": True, "result": "session_resumed"}
        return 400, {"ok": False, "error": "not_paused"}

    def session_stop(self) -> tuple[int, dict]:
        with self.lock:
            was = self.session.get("state") in ("ACTIVE", "PAUSED") and bool(self.session.get("active"))
            self.session = {"active": False, "type": 0, "typeName": "NONE", "trigger": 0,
                            "state": "COMPLETED", "pausedAccumMs": 0}
        return 200, {"ok": was, "result": "session_stopped"}

    # ---------- 설정 ----------
    def patch_system(self, body: dict) -> dict:
        with self.lock:
            root = self.cfg.setdefault("cfg_system_0204.json", {})
            changed = _deep_merge(root, body)
            if changed:
                self.dirty["system"] = True
        return {"updated": changed}

    def save_config(self) -> dict:
        with self.lock:
            for k in list(self.dirty.keys()):
                self.dirty[k] = False
        return {"result": "saved", "status": "clean"}


def _within(root: Path, target: Path) -> bool:
    try:
        target.resolve().relative_to(root)
        return True
    except ValueError:
        return False


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "SNW-Mock/0204"
    state: MockState
    verbose = False

    # ---------- 공통 응답 ----------
    def log_message(self, fmt, *args):  # noqa: D401
        if self.verbose:
            sys.stderr.write("[mock_api_0204] " + (fmt % args) + "\n")

    def _send(self, status: int, body: bytes, ctype: str, extra: dict | None = None) -> None:
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def _json(self, status: int, obj) -> None:
        self._send(status, json.dumps(obj, ensure_ascii=False).encode("utf-8"), MIME[".json"])

    # ---------- 라우팅 ----------
    def do_GET(self):  # noqa: N802
        path = unquote(urlsplit(self.path).path)
        if path.startswith("/ws/") and self.headers.get("Upgrade", "").lower() == "websocket":
            return self._websocket(path[4:])
        if path == "/api/mock/health":
            return self._json(200, {"ok": True, "dist": self.state.dist})
        if path == "/api/mock/unmocked":
            with self.state.lock:
                return self._json(200, dict(self.state.unmocked))
        if path == "/api/mock/fault":
            with self.state.lock:
                return self._json(200, {"faults": copy.deepcopy(self.state.faults)})
        if path.startswith("/api/"):
            if self._apply_fault("GET", path):
                return None
            data = self.state.api_get(path)
            if data is None:
                self.state.note_unmocked("GET", path)
                return self._json(404, {"error": "unmocked", "path": path})
            return self._json(200, data)
        return self._static(path)

    do_HEAD = do_GET

    def _read_body(self):
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length) if length else b""
        if not raw:
            return None, raw
        try:
            return json.loads(raw.decode("utf-8")), raw
        except (ValueError, UnicodeDecodeError):
            return ..., raw

    def _apply_fault(self, method: str, path: str) -> bool:
        hit = self.state.take_fault(method, path)
        if not hit:
            return False
        if hit["delay_ms"]:
            time.sleep(hit["delay_ms"] / 1000.0)
        self._json(hit["status"], {"error": "mock_fault", "status": hit["status"]})
        return True

    def do_POST(self):  # noqa: N802
        return self._mutate("POST")

    def do_PATCH(self):  # noqa: N802
        return self._mutate("PATCH")

    def do_DELETE(self):  # noqa: N802
        return self._mutate("DELETE")

    def _mutate(self, method: str):
        path = unquote(urlsplit(self.path).path)
        body, raw = self._read_body()
        st = self.state

        # --- Mock 제어 훅 ---
        if path == "/api/mock/reset" and method == "POST":
            st.reset()
            self._broadcast_state()
            return self._json(200, {"ok": True, "result": "reset"})
        if path == "/api/mock/fault" and method == "POST":
            if not isinstance(body, dict):
                return self._json(400, {"error": "json body required"})
            code, res = st.add_fault(body)
            return self._json(code, res)

        if path.startswith("/api/v001/") and self._apply_fault(method, path):
            return None
        if body is ...:
            return self._json(400, {"error": "json parse error"})
        body = body if isinstance(body, dict) else {}

        # --- 세션 FSM ---
        if method == "POST" and path.startswith("/api/v001/session/"):
            action = path.rsplit("/", 1)[-1]
            if action == "start":
                if not raw:
                    return self._json(400, {"error": "empty body"})
                code, res = st.session_start(body)
            elif action == "pause":
                code, res = st.session_pause()
            elif action == "resume":
                code, res = st.session_resume()
            elif action == "stop":
                code, res = st.session_stop()
            else:
                code, res = None, None
            if code is not None:
                if code == 200:
                    self._broadcast_state()
                return self._json(code, res)

        # --- 설정 ---
        if path == "/api/v001/system" and method in ("POST", "PATCH"):
            if not raw:
                return self._json(400, {"error": "empty body"})
            return self._json(200, st.patch_system(body))
        if path == "/api/v001/config/save" and method == "POST":
            return self._json(200, st.save_config())
        if path == "/api/v001/reload" and method == "POST":
            return self._json(200, {"result": "queued", "note": "mock: no-op"})

        st.note_unmocked(method, path)
        return self._json(404, {"error": "unmocked", "path": path})

    def _broadcast_state(self) -> None:
        msg = json.dumps(self.state.state_doc(), ensure_ascii=False)
        with self.state.lock:
            clients = list(self.state.ws_state_clients)
        for h in clients:
            try:
                h._ws_send(msg)
            except OSError:
                with self.state.lock:
                    self.state.ws_state_clients.discard(h)

    # ---------- 정적 ----------
    def _static(self, path: str):
        if path in ("", "/"):
            path = "/index.html"
        if path.startswith("/json/"):
            root, rel = self.state.json_root, path[len("/json/"):]
        else:
            root, rel = self.state.html_root, path.lstrip("/")
        target = root / rel
        if not _within(root, target):
            return self._json(403, {"error": "forbidden"})

        gz_ctype = None
        if target.is_file():
            if target.suffix == ".gz":
                gz_ctype = MIME.get(Path(target.stem).suffix, "application/octet-stream")
        elif Path(str(target) + ".gz").is_file():
            target = Path(str(target) + ".gz")
            gz_ctype = MIME.get(Path(target.stem).suffix, "application/octet-stream")
        elif (not self.state.dist) and target.suffix == ".gz" and target.with_suffix("").is_file():
            target = target.with_suffix("")  # 원본 모드: 압축본 없으면 비압축 concat 번들
        else:
            return self._send(404, f"Not Found: {path}".encode(), "text/plain; charset=utf-8")

        body = target.read_bytes()
        if gz_ctype:
            return self._send(200, body, gz_ctype, {"Content-Encoding": "gzip", "Vary": "Accept-Encoding"})
        ctype = MIME.get(target.suffix) or mimetypes.guess_type(target.name)[0] or "application/octet-stream"
        return self._send(200, body, ctype)

    # ---------- WebSocket (RFC 6455 최소 구현) ----------
    def _websocket(self, channel: str):
        key = self.headers.get("Sec-WebSocket-Key")
        if channel not in WS_CHANNELS or not key:
            self.state.note_unmocked("WS", "/ws/" + channel)
            return self._json(404, {"error": "unmocked", "path": "/ws/" + channel})
        accept = base64.b64encode(hashlib.sha1((key + WS_GUID).encode()).digest()).decode()
        self.send_response(101, "Switching Protocols")
        self.send_header("Upgrade", "websocket")
        self.send_header("Connection", "Upgrade")
        self.send_header("Sec-WebSocket-Accept", accept)
        self.end_headers()
        self.wfile.flush()
        self._ws_lock = threading.Lock()
        if channel == "state":
            self._ws_send(json.dumps(self.state.state_doc(), ensure_ascii=False))
            with self.state.lock:
                self.state.ws_state_clients.add(self)
        try:
            while True:
                op, payload = self._ws_recv()
                if op is None or op == 0x8:
                    try:
                        self._ws_send(b"", opcode=0x8)
                    except OSError:
                        pass
                    break
                if op == 0x9:
                    self._ws_send(payload, opcode=0xA)
        except (OSError, ConnectionError):
            pass
        finally:
            with self.state.lock:
                self.state.ws_state_clients.discard(self)
        self.close_connection = True

    def _ws_send(self, data, opcode: int = 0x1) -> None:
        payload = data.encode("utf-8") if isinstance(data, str) else data
        n = len(payload)
        head = bytes([0x80 | opcode])
        if n < 126:
            head += bytes([n])
        elif n < 65536:
            head += bytes([126]) + struct.pack("!H", n)
        else:
            head += bytes([127]) + struct.pack("!Q", n)
        with self._ws_lock:  # 브로드캐스트(다른 스레드)와 프레임 섞임 방지
            self.wfile.write(head + payload)
            self.wfile.flush()

    def _read_exact(self, n: int) -> bytes | None:
        buf = b""
        while len(buf) < n:
            chunk = self.rfile.read(n - len(buf))
            if not chunk:
                return None
            buf += chunk
        return buf

    def _ws_recv(self) -> tuple[int | None, bytes]:
        h = self._read_exact(2)
        if not h:
            return None, b""
        op, masked, n = h[0] & 0x0F, h[1] & 0x80, h[1] & 0x7F
        if n == 126:
            n = struct.unpack("!H", self._read_exact(2) or b"\0\0")[0]
        elif n == 127:
            n = struct.unpack("!Q", self._read_exact(8) or b"\0" * 8)[0]
        mask = self._read_exact(4) if masked else b""
        data = self._read_exact(n) if n else b""
        if data is None:
            return None, b""
        if masked and mask:
            data = bytes(b ^ mask[i % 4] for i, b in enumerate(data))
        return op, data


def main() -> int:
    if sys.platform == "win32":
        try:
            sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
        except Exception:
            pass
    ap = argparse.ArgumentParser(description="v0204 Mock REST/WS 서버 (P3 코어 + P5 FSM·설정·reset·fault)")
    ap.add_argument("--port", type=int, help="고정 포트 (기본: tool_config ports.mock_api, 0=자동)")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--dist", action="store_true", help="fe/dist 배포본만 서빙 (원본 폴백 없음)")
    ap.add_argument("--verbose", action="store_true", help="요청 로그 출력 (stderr)")
    ap.add_argument("--exit-on-stdin-eof", action="store_true",
                    help="stdin 이 닫히면 종료 (부모 프로세스가 비정상 종료해도 고아 프로세스 방지 — E2E·check_mock_reset 이 사용)")
    args = ap.parse_args()

    cfg = tc.load_tool_config({"ports": {"mock_api": args.port}})
    repo = Path(cfg["_repo"])
    Handler.state = MockState(repo, cfg, args.dist)
    Handler.verbose = args.verbose

    port = int(cfg["ports"]["mock_api"])
    httpd = None
    for candidate in ([port] if port > 0 else []) + [0] + [cfg["ports"]["fallback_base"] + n for n in range(20)]:
        try:
            httpd = ThreadingHTTPServer((args.host, candidate), Handler)
            break
        except OSError:
            continue
    if httpd is None:
        print("[mock_api_0204] [ERROR] 빈 포트 할당 실패", file=sys.stderr)
        return 1
    httpd.daemon_threads = True
    real_port = httpd.server_address[1]
    print(f"MOCK_READY http://{args.host}:{real_port}", flush=True)
    print(f"[mock_api_0204] mode={'dist' if args.dist else 'src'} html={Handler.state.html_root}", file=sys.stderr, flush=True)

    def _stop(*_):
        threading.Thread(target=httpd.shutdown, daemon=True).start()
    if args.exit_on_stdin_eof:
        def _watch_stdin():
            try:
                while sys.stdin.buffer.read(4096):
                    pass
            except (OSError, ValueError):
                pass
            _stop()
        threading.Thread(target=_watch_stdin, daemon=True).start()
    signal.signal(signal.SIGINT, _stop)
    if hasattr(signal, "SIGTERM"):
        signal.signal(signal.SIGTERM, _stop)
    try:
        httpd.serve_forever(poll_interval=0.2)
    finally:
        httpd.server_close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
