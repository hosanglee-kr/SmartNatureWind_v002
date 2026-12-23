#!/usr/bin/env python3
"""
소스명   : tool_common_0204.py
분류     : 운영
모듈명   : 도구 공통 설정·유틸(Python, import 전용)
기능 요약:
  - find_repo_root()            : platformio.ini가 있는 저장소 루트
  - load_tool_config(overrides) : tool_config_0204.jsonc 로드 + 병합(CLI > ENV(V0204_*) > 파일 > 기본값)
  - find_free_port(preferred)   : preferred>0이면 바인드 시도, 실패/0이면 OS 할당, 그마저 실패 시 fallback_base+n
  - create_run_dir(kind)        : tools/.tmp/run_<YYYYMMDD_HHMMSS>_<kind>/ 생성 → RunDir.finalize()로 latest_<kind>/ 미러링
  - Node 동등 구현: tool_common_0204.cjs
관련 문서:
  - TEST_PLAN §2.3
사용:
  from lib.tool_common_0204 import load_tool_config, create_run_dir   (src/v0204/tools 기준 import)
"""
from __future__ import annotations

import copy
import json
import os
import re
import shutil
import socket
import time
from pathlib import Path

CONFIG_NAME = "tool_config_0204.jsonc"

DEFAULTS: dict = {
    "paths": {
        "fe_src_html": "src/v0204/fe/src/html_v0204",
        "fe_src_json": "src/v0204/fe/src/json",
        "fe_dist_html": "src/v0204/fe/dist/html_v0204",
        "fe_dist_json": "src/v0204/fe/dist/json",
        "tmp_root": "src/v0204/tools/.tmp",
    },
    "ports": {"e2e_static": 0, "mock_api": 0, "fallback_base": 8899},
    "timeouts_ms": {"nav": 15000, "action": 5000, "server_ready": 10000},
    "e2e": {"headless": True},
    "budget": {"mode": "warn", "limits_bytes": {}},
    "tmp": {"keep_runs": 10},
}

# ENV → (섹션, 키, 변환)
ENV_MAP: dict[str, tuple[str, str, type]] = {
    "V0204_PORT": ("ports", "e2e_static", int),
    "V0204_MOCK_PORT": ("ports", "mock_api", int),
    "V0204_BUDGET_MODE": ("budget", "mode", str),
    "V0204_TMP_DIR": ("paths", "tmp_root", str),
    "V0204_HEADLESS": ("e2e", "headless", bool),
}


def find_repo_root(start: Path | None = None) -> Path:
    cur = (start or Path(__file__)).resolve()
    for p in [cur, *cur.parents]:
        if (p / "platformio.ini").is_file():
            return p
    raise FileNotFoundError("platformio.ini 를 찾을 수 없음 (저장소 루트 탐색 실패)")


def strip_jsonc(text: str) -> str:
    """문자열 리터럴 밖의 // · /* */ 주석과 후행 쉼표를 제거한다."""
    out: list[str] = []
    i, n = 0, len(text)
    in_str = False
    while i < n:
        c = text[i]
        if in_str:
            out.append(c)
            if c == "\\" and i + 1 < n:
                out.append(text[i + 1])
                i += 2
                continue
            if c == '"':
                in_str = False
            i += 1
            continue
        if c == '"':
            in_str = True
            out.append(c)
            i += 1
        elif text.startswith("//", i):
            j = text.find("\n", i)
            i = n if j < 0 else j
        elif text.startswith("/*", i):
            j = text.find("*/", i + 2)
            i = n if j < 0 else j + 2
        else:
            out.append(c)
            i += 1
    return re.sub(r",(\s*[}\]])", r"\1", "".join(out))


def _merge(base: dict, over: dict) -> dict:
    for k, v in over.items():
        if isinstance(v, dict) and isinstance(base.get(k), dict):
            _merge(base[k], v)
        else:
            base[k] = v
    return base


def _to_bool(v: str) -> bool:
    return v.strip().lower() not in ("0", "false", "no", "off", "")


def load_tool_config(overrides: dict | None = None, repo: Path | None = None) -> dict:
    repo = repo or find_repo_root()
    cfg = copy.deepcopy(DEFAULTS)
    path = repo / "src" / "v0204" / "tools" / CONFIG_NAME
    if path.is_file():
        _merge(cfg, json.loads(strip_jsonc(path.read_text(encoding="utf-8"))))
    else:
        print(f"[tool_common_0204] [WARN] {CONFIG_NAME} 없음 → 기본값 사용")
    for env, (sec, key, typ) in ENV_MAP.items():
        raw = os.environ.get(env)
        if raw is None or raw == "":
            continue
        cfg[sec][key] = _to_bool(raw) if typ is bool else typ(raw)
    if overrides:
        _merge(cfg, {k: v for k, v in overrides.items() if v is not None})
    cfg["_repo"] = str(repo)
    return cfg


def find_free_port(preferred: int = 0, fallback_base: int = 8899, host: str = "127.0.0.1") -> int:
    def _try(port: int) -> int | None:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind((host, port))
                return s.getsockname()[1]
            except OSError:
                return None

    if preferred > 0 and (p := _try(preferred)):
        return p
    if p := _try(0):
        return p
    for n in range(20):
        if p := _try(fallback_base + n):
            return p
    raise OSError("빈 포트 할당 실패")


class RunDir:
    def __init__(self, tmp_root: Path, kind: str, keep_runs: int = 10):
        self.kind = kind
        self.tmp_root = tmp_root
        self.keep_runs = keep_runs
        stamp = time.strftime("%Y%m%d_%H%M%S")
        self.path = tmp_root / f"run_{stamp}_{kind}"
        n = 1
        while self.path.exists():
            n += 1
            self.path = tmp_root / f"run_{stamp}_{kind}_{n}"
        self.path.mkdir(parents=True)
        self.latest = tmp_root / f"latest_{kind}"

    def finalize(self) -> Path:
        """latest_<kind>/ 로 최신본 복사(심볼릭 링크 미사용) + 오래된 run_* 정리."""
        if self.latest.exists():
            shutil.rmtree(self.latest, ignore_errors=True)
        shutil.copytree(self.path, self.latest)
        runs = sorted((p for p in self.tmp_root.glob(f"run_*_{self.kind}*") if p.is_dir()),
                      key=lambda p: p.stat().st_mtime, reverse=True)
        for old in runs[self.keep_runs:]:
            shutil.rmtree(old, ignore_errors=True)
        return self.latest


def create_run_dir(kind: str, cfg: dict | None = None) -> RunDir:
    cfg = cfg or load_tool_config()
    tmp = Path(cfg["paths"]["tmp_root"])
    if not tmp.is_absolute():
        tmp = Path(cfg["_repo"]) / tmp
    return RunDir(tmp, kind, int(cfg["tmp"]["keep_runs"]))


if __name__ == "__main__":  # 자가 진단
    c = load_tool_config()
    print(json.dumps({k: v for k, v in c.items() if k != "_repo"}, ensure_ascii=False, indent=2))
    print("free port:", find_free_port())
