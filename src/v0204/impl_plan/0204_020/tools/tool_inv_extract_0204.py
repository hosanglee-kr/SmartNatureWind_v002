"""
소스명   : tool_inv_extract_0204.py
분류     : 운영
모듈명   : 0204_020 현행 기능 원천 목록 추출
기능 요약:
  - 코드·문서에서 "현재 제공 기능"의 원천 목록을 기계적으로 뽑아 JSON으로 저장한다
    (화면 라우트·사이드바·하단 탭, API 문서 엔드포인트, 펌웨어 API 경로 상수, 설정 JSON 키 경로,
     NVS 키, 화면 API 클라이언트 메서드와 사용처 수, AI 도구, 제어 엔진 열거자, i18n 화면 문자열 수)
  - 카탈로그(0204_020_15_inventory_01.md) 누락 검사(check_inv_coverage_0204.py)의 기준 입력이다
  - 설정 JSON은 키 경로만 모으고 값은 읽어 들이기만 할 뿐 저장·출력하지 않는다(비밀값 비노출)
  - 출력은 결정적이다(정렬, 시각 미기록). 기준 커밋만 기록한다
관련 문서:
  - src/v0204/impl_plan/0204_020/0204_020_13_approach_01.md §6 1단계
  - src/v0204/impl_plan/0204_020/0204_020_12_plan_checklist_01.md §2 INV_COVERAGE
사용:
  python src/v0204/impl_plan/0204_020/tools/tool_inv_extract_0204.py [--out PATH] [--summary]
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]  # tools → 0204_020 → impl_plan → v0204 → src → 저장소
V = ROOT / "src" / "v0204"
FE = V / "fe" / "src" / "html_v0204"
JSON_DIR = V / "fe" / "src" / "json"
DEFAULT_OUT = HERE / "out" / "sources.json"

# 비밀값 파일은 열지 않는다(security.md). 설정 JSON 원본(fe/src/json)은 키 경로만 쓴다.
FORBIDDEN = (".env", ".pio", "littlefs.bin")

METHODS = ("GET", "POST", "PUT", "PATCH", "DELETE", "WS")


def _read(p: Path) -> str:
    rel = p.relative_to(ROOT).as_posix()
    if any(f in rel for f in FORBIDDEN):
        raise SystemExit(f"[tool_inv_extract] ERROR 금지 경로 접근 시도: {rel}")
    return p.read_text(encoding="utf-8")


def _rel(p: Path) -> str:
    return p.relative_to(ROOT).as_posix()


def _line_of(text: str, idx: int) -> int:
    return text.count("\n", 0, idx) + 1


# ── 1. 화면 라우트·사이드바·하단 탭 ───────────────────────────────────────────
def extract_routes():
    p = FE / "js" / "core" / "070.router.js"
    t = _read(p)
    routes = []
    for m in re.finditer(
        r"'(/[^']*)':\s*\{\s*page:\s*'(\w+)'(?:,\s*params:\s*\{\s*tab:\s*'(\w+)'\s*\})?,\s*level:\s*'(L\d)'", t
    ):
        routes.append({"path": m.group(1), "page": m.group(2), "tab": m.group(3) or "",
                       "level": m.group(4), "src": f"{_rel(p)}:{_line_of(t, m.start())}"})
    nav = []
    for m in re.finditer(r"\{\s*path:\s*'(/[^']*)',\s*key:\s*'([\w.]+)',\s*icon:\s*'[^']*',\s*minLevel:\s*'(L\d)'", t):
        nav.append({"path": m.group(1), "key": m.group(2), "minLevel": m.group(3),
                    "src": f"{_rel(p)}:{_line_of(t, m.start())}"})
    ip = FE / "index.html"
    it = _read(ip)
    tabs = []
    for m in re.finditer(r'data-route="(/[^"]*)"', it):
        tabs.append({"path": m.group(1), "src": f"{_rel(ip)}:{_line_of(it, m.start())}"})
    return routes, nav, tabs


# ── 2. API 문서 엔드포인트(절별 "엔드포인트 목록" 표) ─────────────────────────
def _expand_paths(cell: str):
    items = re.findall(r"`(/[^`]+)`", cell)
    out, base = [], None
    for it in items:
        if base and it.count("/") == 1 and base.count("/") >= 2 and not it.startswith(("/ws", "/api")):
            parent = base.rsplit("/", 1)[0]
            out.append(parent + it)
        else:
            out.append(it)
            base = it
    return out


def extract_api_doc():
    p = V / "docs" / "specification" / "API_0204.md"
    t = _read(p)
    lines = t.split("\n")
    out, section, in_list = [], "", False
    for i, line in enumerate(lines, 1):
        if line.startswith("## "):
            section = line[3:].strip()
            in_list = False
            continue
        if line.startswith("**엔드포인트 목록**"):
            in_list = True
            continue
        if in_list and line.startswith("### "):
            in_list = False
        if not in_list or not line.startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 2:
            continue
        meth = [m for m in re.split(r"[·,/ ]+", cells[0].replace("`", "")) if m in METHODS]
        if not meth:
            continue
        for path in _expand_paths(cells[1]):
            for m in meth:
                out.append({"method": m, "path": path.split("?")[0], "section": section, "src": f"{_rel(p)}:{i}"})
    # 중복 제거(같은 메서드+경로가 여러 행에 있으면 첫 행)
    seen, uniq = set(), []
    for e in out:
        k = (e["method"], e["path"])
        if k not in seen:
            seen.add(k)
            uniq.append(e)
    return uniq


# ── 3. 펌웨어 API 경로 상수 ───────────────────────────────────────────────────
def extract_api_fw():
    p = V / "fw" / "web" / "W10_Web_Const_0204.h"
    t = _read(p)
    out = []
    for m in re.finditer(r'^constexpr const char\*\s+(\w+)\s*=\s*(HTTP_API_BASE|WS_API_BASE)\s*"([^"]*)"', t, re.M):
        prefix = "" if m.group(2) == "HTTP_API_BASE" else "/ws"
        out.append({"name": m.group(1), "path": prefix + m.group(3), "src": f"{_rel(p)}:{_line_of(t, m.start())}"})
    return out


# ── 4. 설정 JSON 키 경로(값은 저장하지 않음) ──────────────────────────────────
def _walk(node, prefix, depth, acc):
    if isinstance(node, dict):
        for k in node:
            path = f"{prefix}.{k}" if prefix else k
            acc.add((path, depth))
            _walk(node[k], path, depth + 1, acc)
    elif isinstance(node, list):
        for el in node:
            _walk(el, prefix + "[]", depth, acc)


def extract_cfg():
    out = []
    for p in sorted(JSON_DIR.glob("*.json")):
        try:
            data = json.loads(_read(p))
        except json.JSONDecodeError as e:
            print(f"[tool_inv_extract] WARN JSON 파싱 실패 {_rel(p)} — {e}", file=sys.stderr)
            continue
        acc: set = set()
        _walk(data, "", 1, acc)
        del data  # 값은 보관하지 않는다
        for path, depth in sorted(acc):
            out.append({"file": p.name, "key": path, "depth": depth})
    return out


# ── 5. NVS 키 ─────────────────────────────────────────────────────────────────
def extract_nvs():
    out = []
    for p in sorted((V / "fw" / "storage").glob("*.h")):
        t = _read(p)
        for m in re.finditer(r'(G_N10_KEY_\w+)\s*=\s*"([^"]+)"', t):
            out.append({"const": m.group(1), "key": m.group(2), "src": f"{_rel(p)}:{_line_of(t, m.start())}"})
    return out


# ── 6. 화면 API 클라이언트 메서드와 사용처 ────────────────────────────────────
KEYWORDS = {"if", "for", "while", "switch", "catch", "return", "function", "else", "constructor"}
OFFLINE_PREFIX = "998.offline"  # 오프라인 목업 모듈(배포 제외) — 화면 사용처와 따로 센다


def _cfg_api_paths():
    """010.config.js SNW.CFG.API 키 → 경로(접두어 /api/v001 제거)."""
    p = FE / "js" / "core" / "010.config.js"
    t = _read(p)
    m = re.search(r"\bAPI:\s*\{(.*?)\n\s*\},", t, re.S)
    out = {}
    if m:
        for k, v in re.findall(r"(\w+):\s*'(/[^']*)'", m.group(1)):
            out[k] = re.sub(r"^/api/v\d+", "", v)
    return out


def extract_api_client():
    p = FE / "js" / "core" / "040.api.js"
    t = _read(p)
    api_paths = _cfg_api_paths()
    names = []
    defs = list(re.finditer(r"^\t\t(?:async\s+)?([a-zA-Z_]\w*)\s*\([^)]*\)\s*\{", t, re.M))
    for i, m in enumerate(defs):
        if m.group(1) in KEYWORDS:
            continue
        body = t[m.end(): defs[i + 1].start() if i + 1 < len(defs) else len(t)]
        meth = re.search(r"method:\s*'(\w+)'", body)
        targets = []
        for key in dict.fromkeys(re.findall(r"SNW\.CFG\.API\.(\w+)", body)):
            path = api_paths.get(key, f"?{key}")
            if re.search(r"SNW\.CFG\.API\." + key + r"\}/\$\{", body):
                path += "/{id}"
            targets.append({"key": key, "path": path, "method": meth.group(1) if meth else "GET"})
        calls = sorted(set(re.findall(r"(?:this|SNW\.Api)\.(\w+)\s*\(", body)))
        names.append((m.group(1), _line_of(t, m.start()), targets, calls))
    js_files = [f for f in sorted((FE / "js").rglob("*.js")) if f.name != "040.api.js"]
    texts = {f: _read(f) for f in js_files}
    out = []
    for name, line, targets, calls in names:
        pat = re.compile(r"\." + re.escape(name) + r"\b")  # 호출·참조(bind 등) 모두
        hits = sorted({_rel(f) for f, tx in texts.items() if pat.search(tx)})
        users = [h for h in hits if not Path(h).name.startswith(OFFLINE_PREFIX)]
        offline = [h for h in hits if Path(h).name.startswith(OFFLINE_PREFIX)]
        out.append({"method": name, "src": f"{_rel(p)}:{line}", "targets": targets, "calls": calls,
                    "used_by": users, "use_count": len(users), "offline_only": bool(offline) and not users})
    return out


# ── 7. AI 도구 ────────────────────────────────────────────────────────────────
def extract_ai_tools():
    p = V / "fw" / "control" / "CT10_Ctl_AIAction_0204.cpp"
    t = _read(p)
    return [{"name": m.group(1), "src": f"{_rel(p)}:{_line_of(t, m.start())}"}
            for m in re.finditer(r'd\["name"\]\s*=\s*"(\w+)"', t)]


# ── 8. 제어 엔진 열거자 ───────────────────────────────────────────────────────
def extract_engine_enums():
    p = V / "fw" / "control" / "CT10_Ctl_0204.h"
    t = _read(p)
    out = []
    for m in re.finditer(r"enum\s+(EN_\w+)\s*:\s*uint8_t\s*\{(.*?)\};", t, re.S):
        body_start = m.start(2)
        for e in re.finditer(r"\b(EN_[A-Z0-9_]+)\s*=\s*(\d+)", m.group(2)):
            out.append({"enum": m.group(1), "name": e.group(1), "value": int(e.group(2)),
                        "src": f"{_rel(p)}:{_line_of(t, body_start + e.start())}"})
    return out


# ── 9. i18n 화면 문자열 수(참고 지표) ─────────────────────────────────────────
def extract_i18n_count():
    p = FE / "js" / "core" / "020.i18n.js"
    t = _read(p)
    keys = set(re.findall(r"^\s*'([\w.]+)'\s*:\s*\{", t, re.M)) | set(re.findall(r"^\s*'([\w.]+)'\s*:\s*['\"]", t, re.M))
    return {"file": _rel(p), "key_like_entries": len(keys)}


def git_head() -> str:
    try:
        return subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=ROOT, capture_output=True,
                              text=True, check=True).stdout.strip()
    except Exception:
        return "unknown"


def main() -> int:
    # 파이프·리디렉션 시 Windows 기본 인코딩(cp949)으로 한글·기호 출력이 실패하지 않게 고정
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=str(DEFAULT_OUT), help="출력 JSON 경로")
    ap.add_argument("--summary", action="store_true", help="항목 수 요약 출력")
    a = ap.parse_args()

    routes, nav, tabs = extract_routes()
    data = {
        "meta": {"base_commit": git_head(), "tool": "tool_inv_extract_0204.py",
                 "note": "설정 JSON은 키 경로만 기록(값 없음)"},
        "routes": routes,
        "nav": nav,
        "bottom_tabs": tabs,
        "api_doc": extract_api_doc(),
        "api_fw": extract_api_fw(),
        "cfg": extract_cfg(),
        "nvs": extract_nvs(),
        "api_client": extract_api_client(),
        "ai_tools": extract_ai_tools(),
        "engine_enums": extract_engine_enums(),
        "i18n": extract_i18n_count(),
    }
    counts = {k: (len(v) if isinstance(v, list) else v) for k, v in data.items() if k != "meta"}
    data["meta"]["counts"] = {k: v for k, v in counts.items() if isinstance(v, int)}

    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8", newline="\n")

    unused = [c["method"] for c in data["api_client"] if c["use_count"] == 0]
    print(f"[tool_inv_extract] 저장 {out.relative_to(ROOT).as_posix()} (기준 {data['meta']['base_commit']})")
    if a.summary:
        for k, v in counts.items():
            print(f"  {k:<14} {v}")
        print(f"  api_client 미사용 {len(unused)}: {', '.join(unused)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
