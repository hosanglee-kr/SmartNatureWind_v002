#!/usr/bin/env python3
"""
mock_api_0204.py — v0204 FE용 Mock REST/WS 서버 (0204_017 DS-08, P3 코어)

[목적]
  장치 없이 `index.html?prod`(온라인 경로)로 FE를 구동한다. 표준 라이브러리만 사용.

[서빙]
  - 정적: 원본 모드 fe/src/html_v0204 + fe/src/json  /  --dist 모드 fe/dist/html_v0204 + fe/dist/json (원본 폴백 없음)
      · <name>.gz 가 있으면 Content-Encoding: gzip 으로 응답 (`/` → index.html[.gz])
      · 원본 모드에서 `.gz` 요청인데 압축본이 없으면 같은 이름의 비압축 concat 번들로 응답
  - REST (GET): 설정류는 fe/src/json SSOT 파일을 그대로, 런타임류는 fixtures/mock_defaults_0204.json
  - WebSocket: /ws/{state,metrics,chart,summary,log} 핸드셰이크 수락, state 는 연결 시 상태 1회 푸시
  - 미구현 /api/* : 404 {"error":"unmocked"} + 경로·횟수 기록 (GET /api/mock/unmocked 로 조회)
  - P5 확장 예정: 세션 FSM POST, config/save, /api/mock/reset, /api/mock/fault

[사용]
  python src/v0204/tools/test_e2e/mock_api_0204.py [--port 0] [--dist] [--verbose]
  → stdout 첫 줄: MOCK_READY http://127.0.0.1:<port>
"""
from __future__ import annotations

import argparse
import base64
import gzip as _gzip  # noqa: F401  (gz 파일은 바이트 그대로 전송)
import hashlib
import json
import mimetypes
import signal
import struct
import sys
import threading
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


class MockState:
    def __init__(self, repo: Path, cfg: dict, dist: bool):
        p = cfg["paths"]
        self.html_root = (repo / (p["fe_dist_html"] if dist else p["fe_src_html"])).resolve()
        self.json_root = (repo / (p["fe_dist_json"] if dist else p["fe_src_json"])).resolve()
        self.ssot_json = (repo / p["fe_src_json"]).resolve()
        self.dist = dist
        fx = json.loads((HERE / "fixtures" / "mock_defaults_0204.json").read_text(encoding="utf-8"))
        self.routes: dict = fx["routes"]
        self.unmocked: dict[str, int] = {}
        self.lock = threading.Lock()

    def ssot(self, name: str):
        return json.loads((self.ssot_json / name).read_text(encoding="utf-8"))

    def api_get(self, path: str):
        if path in SSOT_ROUTES:
            return self.ssot(SSOT_ROUTES[path])
        if path == "/api/v001/config":
            return {k: self.ssot(f) for k, f in CONFIG_ALL_KEYS.items() if (self.ssot_json / f).is_file()}
        return self.routes.get(path)

    def note_unmocked(self, method: str, path: str) -> None:
        with self.lock:
            key = f"{method} {path}"
            self.unmocked[key] = self.unmocked.get(key, 0) + 1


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
        if path.startswith("/api/"):
            data = self.state.api_get(path)
            if data is None:
                self.state.note_unmocked("GET", path)
                return self._json(404, {"error": "unmocked", "path": path})
            return self._json(200, data)
        return self._static(path)

    do_HEAD = do_GET

    def do_POST(self):  # noqa: N802  (P3 코어: 상태 변경 미지원)
        path = unquote(urlsplit(self.path).path)
        length = int(self.headers.get("Content-Length") or 0)
        if length:
            self.rfile.read(length)
        self.state.note_unmocked("POST", path)
        return self._json(404, {"error": "unmocked", "path": path})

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
        if channel == "state":
            state = self.state.routes.get("/api/v001/state")
            if state is not None:
                self._ws_send(json.dumps(state, ensure_ascii=False))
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
    ap = argparse.ArgumentParser(description="v0204 Mock REST/WS 서버 (P3 코어)")
    ap.add_argument("--port", type=int, help="고정 포트 (기본: tool_config ports.mock_api, 0=자동)")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--dist", action="store_true", help="fe/dist 배포본만 서빙 (원본 폴백 없음)")
    ap.add_argument("--verbose", action="store_true", help="요청 로그 출력 (stderr)")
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
