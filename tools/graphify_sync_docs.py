#!/usr/bin/env python3
"""
소스명   : graphify_sync_docs.py
분류     : 그래프
모듈명   : 마크다운 문서·FE↔BE 브리지 그래프 증분 동기화
기능 요약:
  - `graphify update . --force`(코드 AST만)에 더해 계약 문서·AGENTS.md·README.md·운영 문서의 파일·섹션 계층과
    본문 표기(백틱·API 경로·코드 블록·링크) 연결을 로컬 파싱으로 graph.json에 보강
  - FE↔BE 상수/API/FSM 매핑 엣지, C++ 정의 노드, 시험 T-ID 연결, 소스 머리 주석 관련 문서 연결, ADR 허브 동기화
  - C++ 정의: graphify가 이미 만든 정의 노드(`CL_X::m()`, static 메서드 등)도 헤더 선언과 `implemented_in` 연결(오버로드 제외)
  - ADR 허브: 주석 참조 개념 노드(`ADR-000x`, docref)도 허브에 연결
  - 외부 타입 병합: 소스 파일 없는 같은 라벨 노드(파일마다 생긴 JsonDocument 등)를 하나로 합침(해석기 생성 전)
  - 사용처 연결: 함수 본문의 EN_ 열거자 참조(uses_enum)·FE JS 유일 함수 호출(calls)을 INFERRED로 연결
    (클래스 필드 uses_field는 DEC-019-37-17로 기본 제외)
  - 군집 이름 보정(마지막 단계): ID형·범용 허브·주 파일과 다른 이름 → 주 파일명, 같은 이름은 대표 구성원으로 구분
  - header_doc_refs(): 머리 주석의 `관련 문서` 절 참조 추출(check_src_header_0204.py도 사용)
  - 빈 라벨 노드는 파일명으로 보정, `_origin == "local_md_sync"` 노드/링크를 지우고 다시 만들어 멱등
  - 종료 코드는 항상 0(그래프 파일이 없으면 SKIP, 연결 대상이 없으면 WARN 후 계속)
관련 문서:
  - (없음)
사용:
  python tools/graphify_hook.py run          (권장: 재생성 → 본 도구 → 부수 변경 복원)
  python tools/graphify_sync_docs.py [--graph PATH] [--report] [--json PATH]
"""
from __future__ import annotations

import argparse
import ast
import json
import os
import posixpath
import re
import sys
import time
from fnmatch import fnmatch
from pathlib import Path
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parent.parent
GRAPH_JSON = ROOT / "graphify-out" / "graph.json"
SYNC_ORIGIN = "local_md_sync"

# ── 설정(0204_019_26 DS-01) ────────────────────────────────────────────────
DOC_GLOBS = ["AGENTS.md", "README.md", "src/v0204/docs/**/*.md"]
DOC_EXCLUDES = [
    "src/v0204/docs/spec/0204-v001/**",
    "src/v0204/docs/spec/0204-v002/**",
    "src/v0204/docs/manual/**",
    "src/v0204/docs/introduce/**",
    "src/v0204/docs/history/**",
    "src/v0204/docs/contracts/Ref/**",  # 타 프로젝트 참고 자료(UI_TERMINOLOGY_0170.md) - 0204_019_30에서 정리
    "**/CHANGELOG_0204.md",
]
OPS_DOCS = [
    "src/v0204/impl_plan/0204_impl_progress_01.md",
    "src/v0204/impl_plan/0204_impl_backlog_01.md",
    "src/v0204/impl_plan/Impl_method/0204_Impl_method_R*.md",  # 이름순 마지막 1개
]
BRIDGE_TARGETS = ["CT10_Ctl_0204.h", "000.const.js", "998.offline_0204.js", "010.config.js", "040.api.js",
                  "W10_Web_Const_0204.h"]
TEST_GLOBS = ["src/v0204/tools/test_device/*.py", "src/v0204/tools/test_e2e/*.cjs"]
MAX_HEADING = 5  # H1~H5 섹션(DS-02)
# 소스 머리 주석 `관련 문서` → 문서 절 documented_in 대상(0204_019_30 DS-10·DS-13, HDRCHK와 같은 범위)
SRC_HEADER_GLOBS = [
    "src/v0204/fw/**/*.h", "src/v0204/fw/**/*.cpp",
    "src/v0204/fe/src/html_v0204/js/**/*.js", "src/v0204/fe/src/html_v0204/css/*.css",
    "src/v0204/fe/src/html_v0204/index.html",
    "src/v0204/tools/**/*.py", "src/v0204/tools/**/*.cjs", "src/v0204/tools/**/*.bat", "src/v0204/tools/**/*.ps1",
    "tools/*.py", "tools/*.sh", "update_graph.bat",
]
SRC_HEADER_EXCLUDES = ["**/node_modules/**", "src/v0204/tools/.tmp/**"]

W10_DIR = ROOT / "src" / "v0204" / "fw" / "web"
FE_JS_DIR = ROOT / "src" / "v0204" / "fe" / "src" / "html_v0204" / "js"

HEADER_RE = re.compile(rf"^(#{{1,{MAX_HEADING}}})\s+(.+?)\s*$")
SEPARATOR_RE = re.compile(r"^[\-—=_\s]+$")
SPAN_RE = re.compile(r"`([^`\n]+)`")
ADR_CODE_RE = re.compile(r"^ADR-(\d{1,4})$")
ADR_DOC_RE = re.compile(r"\bADR-(\d{1,4})\b")
DOC_API_RE = re.compile(r"/api/v001/[A-Za-z0-9_/\-]+")


# ── 공통 ────────────────────────────────────────────────────────────────────
class Warnings:
    """연결 대상 누락 경고 수집기(DS-06). 연결은 생략하고 실행은 계속한다."""

    def __init__(self) -> None:
        self.items: list[tuple[str, str]] = []

    def __call__(self, code: str, msg: str) -> None:
        self.items.append((code, msg))


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s.strip()).lower()


def _node_id(kind: str, rel_path: str, key: int | str = 0) -> str:
    """새 노드 ID의 유일한 생성 지점. kind ∈ doc·docf·item·cppdef.

    key가 문자열이면 앵커·ID 기반(`doc_<경로>__<앵커>`, `item_<경로>__<ID>` — 0204_019_30 REQ-08·D-2:
    위쪽 편집으로 바뀌지 않음), 정수면 줄 번호 기반(`cppdef_<경로>_l<줄>`), 0이면 파일 노드.
    """
    slug = re.sub(r"[^a-z0-9]+", "_", rel_path.lower()).strip("_")
    if isinstance(key, str):
        k = re.sub(r"[^\w\-]+", "_", key.lower()).strip("_-") or "_"
        return f"{kind}_{slug}__{k}"
    return f"{kind}_{slug}_l{key}" if key else f"{kind}_{slug}"


def _rel(p: Path) -> str:
    return p.relative_to(ROOT).as_posix()


def _read(p: Path) -> str:
    return p.read_text(encoding="utf-8", errors="ignore")


def collect_docs(warn: Warnings) -> list[Path]:
    found: set[Path] = set()
    for pat in DOC_GLOBS:
        found.update(p for p in ROOT.glob(pat) if p.is_file())
    docs = sorted((p for p in found if not any(fnmatch(_rel(p), ex) for ex in DOC_EXCLUDES)), key=_rel)
    if not docs:
        warn("DOC_TARGET_EMPTY", f"DOC_GLOBS {DOC_GLOBS} - 제외 후 0개")
    for pat in OPS_DOCS:  # 운영 문서(DS-05): 패턴마다 이름순 마지막 1개
        hits = sorted(ROOT.glob(pat), key=_rel)
        if hits:
            docs.append(hits[-1])
        else:
            warn("OPS_MISSING", pat)
    if not any(sorted(ROOT.glob(pat)) for pat in TEST_GLOBS):
        warn("TEST_SOURCE_MISSING", f"TEST_GLOBS {TEST_GLOBS} 일치 0개")
    return docs


def _build_file_node_map(nodes: list[dict]) -> dict[str, str]:
    """파일명(basename) → 대표 그래프 노드 ID 매핑 (결정적 선택: 라벨이 파일명인 노드, 없으면 최소 ID)."""
    by_name: dict[str, list[dict]] = {}
    for n in nodes:
        if n.get("_origin") == SYNC_ORIGIN:
            continue
        sf = n.get("source_file", "")
        if sf:
            by_name.setdefault(Path(sf).name, []).append(n)
    out: dict[str, str] = {}
    for fname, items in sorted(by_name.items()):
        exact = [x for x in items if x.get("label") == fname]
        out[fname] = min(exact or items, key=lambda x: x["id"])["id"]
    return out


def _build_uri_to_route_files(warn: Warnings | None = None) -> dict[str, set[str]]:
    """W10_Web_Const_0204.h + W10_Web_Routes*.cpp → {URI: {라우트 파일명, ...}}.

    상수 이름은 단어 경계로 찾는다(DS-04): `HTTP_API_WIFI`가 `HTTP_API_WIFI_STATE` 안에서 잡히지 않게.
    """
    warn = warn or Warnings()
    uri_to_files: dict[str, set[str]] = {}
    w10_const_path = W10_DIR / "W10_Web_Const_0204.h"
    routes = sorted(W10_DIR.glob("W10_Web_Routes*.cpp"))
    if not w10_const_path.is_file() or not routes:
        warn("ROUTE_SOURCE_MISSING", "W10_Web_Const_0204.h 또는 W10_Web_Routes*.cpp 없음")
        return uri_to_files

    w10_txt = _read(w10_const_path)
    base_m = re.search(r'#define\s+HTTP_API_BASE\s+"([^"]+)"', w10_txt)
    api_base = base_m.group(1) if base_m else "/api/v001"
    be_const_uri: dict[str, str] = {}
    for m in re.finditer(r'constexpr\s+const\s+char\*\s+(HTTP_API_[A-Z0-9_]+)\s*=\s*HTTP_API_BASE\s*"([^"]+)"', w10_txt):
        be_const_uri[m.group(1)] = api_base + m.group(2)
    if not be_const_uri:
        warn("ROUTE_SOURCE_MISSING", "W10_Web_Const_0204.h에 HTTP_API_* 상수 0개")

    for rpath in routes:
        rtxt = _read(rpath)
        for cname, uri in sorted(be_const_uri.items()):
            if re.search(rf"\b{re.escape(cname)}\b", rtxt):
                uri_to_files.setdefault(uri, set()).add(rpath.name)
        for uri in re.findall(r'"(/api/v001/[A-Za-z0-9_/\-]+)"', rtxt):
            uri_to_files.setdefault(uri, set()).add(rpath.name)
    return uri_to_files


def _link(src: str, dst: str, relation: str, context: str, source_file: str, *,
          loc: int = 0, score: float = 0.9, weight: float = 0.9) -> dict:
    e = {
        "source": src,
        "target": dst,
        "relation": relation,
        "_origin": SYNC_ORIGIN,
        "confidence": "EXTRACTED",
        "confidence_score": score,
        "context": context,
        "source_file": source_file,
        "weight": weight,
    }
    if loc:
        e["source_location"] = f"L{loc}"
    return e


# ── FE↔BE 브리지 ────────────────────────────────────────────────────────────
def sync_fe_be_bridges(file_to_id: dict[str, str], uri_to_route_files: dict[str, set[str]],
                       links: list[dict], warn: Warnings) -> int:
    """FE ↔ BE 상수·API·FSM 매핑 브리지 엣지 생성."""
    added = 0
    seen: set[tuple[str, str, str]] = set()
    for name in BRIDGE_TARGETS:
        if name not in file_to_id:
            warn("BRIDGE_TARGET_MISSING", f"{name} 파일 노드 없음 - 관련 브리지 생략")

    def add_edge(src_id: str | None, dst_id: str | None, relation: str, context: str, source_file: str) -> None:
        nonlocal added
        if not src_id or not dst_id or src_id == dst_id or (src_id, dst_id, relation) in seen:
            return
        seen.add((src_id, dst_id, relation))
        links.append(_link(src_id, dst_id, relation, context, source_file, score=0.95, weight=1.0))
        added += 1

    ct10_id = file_to_id.get("CT10_Ctl_0204.h")
    const_js_id = file_to_id.get("000.const.js")
    offline_js_id = file_to_id.get("998.offline_0204.js")
    cfg_js_id = file_to_id.get("010.config.js")
    api_js_id = file_to_id.get("040.api.js")
    w10_const_id = file_to_id.get("W10_Web_Const_0204.h")

    # 1. Enum SSOT 동기화 (pio_gzip_0204.py: CT10_Ctl_0204.h -> 000.const.js)
    add_edge(ct10_id, const_js_id, "syncs_to", "AUTO_CONST.FSM_STATE/FSM_REASON", "src/v0204/tools/pio_gzip_0204.py")
    # 2. FSM 오프라인 미러링 (validate_contracts.py: CT10_Ctl_0204.h -> 998.offline_0204.js)
    add_edge(ct10_id, offline_js_id, "mirrors_fsm", "CT10_FSM_offline_mirror", "src/v0204/tools/validate_contracts.py")

    # 3. 000.const.js -> SNW.C.* 사용하는 FE JS 파일
    if const_js_id and FE_JS_DIR.is_dir():
        for js_path in sorted(FE_JS_DIR.rglob("*.js")):
            if js_path.name in ("000.const.js", "998.offline_data_0204.js"):
                continue
            if "SNW.C." in _read(js_path):
                add_edge(const_js_id, file_to_id.get(js_path.name), "syncs_to", "SNW.C.*", _rel(js_path))

    # 4. API 경로 SSOT: W10_Web_Const_0204.h <-> 010.config.js <-> 040.api.js <-> W10_Web_Routes_*.cpp
    cfg_js_path = FE_JS_DIR / "core" / "010.config.js"
    api_js_path = FE_JS_DIR / "core" / "040.api.js"
    if uri_to_route_files and cfg_js_path.is_file():
        fe_key_uri = dict(re.findall(r"^\s*([A-Za-z0-9_]+)\s*:\s*'(/api/v001/[A-Za-z0-9_/\-]+)'", _read(cfg_js_path), re.M))
        shared_uris = sorted(set(fe_key_uri.values()) & set(uri_to_route_files))
        if shared_uris:
            add_edge(w10_const_id, cfg_js_id, "syncs_to", f"API_PATHS({len(shared_uris)})", "src/v0204/tools/validate_contracts.py")
        if api_js_path.is_file() and api_js_id:
            used_keys = set(re.findall(r"SNW\.CFG\.API\.([A-Za-z0-9_]+)", _read(api_js_path)))
            route_uris: dict[str, list[str]] = {}
            for k in sorted(used_keys):
                uri = fe_key_uri.get(k)
                if not uri:
                    continue
                for rfile in sorted(uri_to_route_files.get(uri, ())):
                    route_uris.setdefault(rfile, []).append(uri)
            for rfile, uris in sorted(route_uris.items()):
                uniq = sorted(set(uris))
                ctx = ", ".join(uniq[:4]) + (f" (+{len(uniq) - 4})" if len(uniq) > 4 else "")
                add_edge(api_js_id, file_to_id.get(rfile), "calls_api", ctx, "src/v0204/fe/src/html_v0204/js/core/040.api.js")
    return added


# ── C++ 정의 노드(DS-03) ───────────────────────────────────────────────────
FW_DIR = ROOT / "src" / "v0204" / "fw"
CPP_DEF_RE = re.compile(r"^(?![\s#/*])(?:[^;{}()=]*?[\s*&])?(CL_\w+)::(~?\w+)\s*\(")


def find_cpp_defs() -> list[tuple[str, int, str, str]]:
    """`.cpp`의 클래스 밖 정의 → [(rel, 줄, 클래스, 메서드)]. 3줄 안에서 `{`가 `;`보다 먼저 나와야 정의."""
    out = []
    for cp in sorted(FW_DIR.rglob("*.cpp"), key=_rel):
        lines = _read(cp).splitlines()
        for i, line in enumerate(lines):
            m = CPP_DEF_RE.match(line)
            if not m:
                continue
            tail = "\n".join(lines[i:i + 3])
            b, sc = tail.find("{"), tail.find(";")
            if b >= 0 and (sc < 0 or b < sc):
                out.append((_rel(cp), i + 1, m.group(1), m.group(2)))
    return out


def sync_cpp_defs(nodes: list[dict], links: list[dict], file_to_id: dict[str, str], stats: dict) -> dict:
    """graphify가 헤더 선언에 합친 `.cpp` 정의 위치를 정의 노드로 복원한다(선언 → 정의 `implemented_in`)."""
    defs = find_cpp_defs()
    at = {(n.get("source_file", ""), n.get("source_location", "")) for n in nodes if n.get("_origin") != SYNC_ORIGIN}
    count: dict[tuple[str, str], int] = {}
    for _, _, c, mth in defs:
        count[(c, mth)] = count.get((c, mth), 0) + 1
    labels = {n["id"]: n.get("label", "") for n in nodes}
    files = {n["id"]: n.get("source_file", "") for n in nodes}
    decls: dict[tuple[str, str], set[str]] = {}
    for e in links:
        if e.get("relation") == "method" and files.get(e["target"], "").endswith(".h"):
            decls.setdefault((labels.get(e["source"], ""), _key(labels.get(e["target"], ""))), set()).add(e["target"])
    # graphify가 정의 노드(`CL_X::m()`)를 이미 만든 위치 → 노드 ID (static 메서드 등, 0204_019_37 DS-04)
    at_def: dict[tuple[str, str], list[str]] = {}
    for n in nodes:
        if n.get("_origin") != SYNC_ORIGIN and "::" in str(n.get("label", "")):
            at_def.setdefault((n.get("source_file", ""), n.get("source_location", "")), []).append(n["id"])
    linked = {(e["source"], e["target"]) for e in links if e.get("relation") == "implemented_in"}
    rep = {"detected": len(defs), "existing": 0, "linked_existing": 0, "created": 0, "overload_skipped": [], "no_decl": []}
    for rel, line, cls, mth in defs:
        if (rel, f"L{line}") in at:
            rep["existing"] += 1
            cand = decls.get((cls, mth), set())
            hits = [i for i in at_def.get((rel, f"L{line}"), []) if _key(labels.get(i, "")) == mth]
            if count[(cls, mth)] == 1 and len(cand) == 1 and len(hits) == 1:
                decl = next(iter(cand))
                if decl != hits[0] and (decl, hits[0]) not in linked:
                    links.append(_link(decl, hits[0], "implemented_in", "cpp_definition_existing", rel,
                                       loc=line, score=0.95, weight=1.0))
                    linked.add((decl, hits[0]))
                    rep["linked_existing"] += 1
            continue
        if count[(cls, mth)] > 1:
            rep["overload_skipped"].append(f"{cls}::{mth}")
            continue
        cand = decls.get((cls, mth), set())
        if len(cand) != 1:
            rep["no_decl"].append(f"{cls}::{mth} ({rel}:L{line}, 선언 {len(cand)})")
            continue
        nid = _node_id("cppdef", rel, line)
        nodes.append({"id": nid, "label": f"{cls}::{mth}() [def]", "_origin": SYNC_ORIGIN,
                      "community_name": Path(rel).name, "file_type": "code", "norm_label": _norm(f"{cls}::{mth}() [def]"),
                      "source_file": rel, "source_location": f"L{line}"})
        links.append(_link(next(iter(cand)), nid, "implemented_in", "cpp_definition", rel, loc=line, score=0.95, weight=1.0))
        fid = file_to_id.get(Path(rel).name)
        if fid:
            links.append(_link(fid, nid, "contains", "cpp_definition", rel, loc=line, score=1.0, weight=1.0))
        rep["created"] += 1
    rep["overload_skipped"] = sorted(set(rep["overload_skipped"]))
    stats["cppdef"] = rep["created"]
    stats["cppdef_linked"] = rep["linked_existing"]
    stats["cppdef_skip"] = len(defs) - rep["existing"] - rep["created"]
    return rep


# ── 표기 해석기(DS-08) ──────────────────────────────────────────────────────
SRC_EXTS = (".h", ".cpp", ".c", ".js", ".cjs", ".mjs", ".css", ".py", ".json", ".html", ".csv", ".bat", ".ini")
FENCE_RE = re.compile(r"^\s*(```|~~~)")
SPAN_TOKEN_RE = re.compile(r"[\w~./][\w.:/~\-]*(?:\([^()`]*\))?")
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
CODEBLOCK_TOKEN_RES = [
    re.compile(r"\bCL_\w+(?:::~?\w+)?"),
    re.compile(r"\b[A-Z][A-Za-z0-9]*\d+::~?\w+"),
    re.compile(r"(?<![\w.>:])[A-Za-z_]\w*\(\)"),  # `obj.m()`·`p->m()`는 대상 객체를 알 수 없어 제외
    re.compile(r"\b[\w.\-]+\.(?:h|cpp|js|cjs|py|css)\b"),
]
SKIP_TOKEN_RE = re.compile(r"^(?:[A-Z]{1,6}-\d+[\w.\-~]*|v?\d+(?:[.\-]\d+)*\w*|[0-9][\w.%]*|0x[0-9A-Fa-f]+|https?:.*)$")
MOD_RE = re.compile(r"^[A-Z]+\d+$")
ITEM_ROW_RE = re.compile(r"^\|\s*`?((?:BL|DEC|P)-\d+)`?\s*\|")  # 운영 문서 표의 ID 행(BL-034·DEC-01·P-06)
TARGET_CODE_RE = re.compile(r"^\s*\*\*대상 코드\*\*\s*:")  # 정의 절의 대상 코드 줄 → defines(0204_019_30 DS-04)
SEC_NUM_RE = re.compile(r"^(\d+(?:\.\d+)*)\.?\s")
CPP_SUFFIX_RE = re.compile(r"\([^()]*\)$")


def github_anchor(text: str) -> str:
    """GitHub 앵커 규칙(enhance_index_links_0204.py github_anchor와 같음 - graph_check가 대조)."""
    return "".join("-" if ch == " " else ch for ch in text.lower() if ch == " " or ch.isalnum() or ch in "-_")


def _code_shaped(tok: str) -> bool:
    """F-10: `_`·`::`·`()`·대문자·숫자·확장자·`/` 중 하나 이상. 순수 소문자 단어는 제외."""
    return bool(re.search(r"[_:()/A-Z0-9]|\.[a-z]{1,4}$", tok))


def _key(label: str) -> str:
    """정규화 키: 앞 `.` 제거, 뒤 ` [def]`·`(…)` 제거, `Class::` 접두 제거."""
    k = CPP_SUFFIX_RE.sub("", label.strip().removesuffix(" [def]")).lstrip(".")
    return k.rsplit("::", 1)[-1]


class Resolver:
    """문서 표기 → 그래프 노드. 결과: ("linked", [ids]) / ("ambiguous", n) / ("unresolved", 0) / None(대상 아님)."""

    def __init__(self, nodes: list[dict], links: list[dict], file_to_id: dict[str, str],
                 uri_to_route_nodes: dict[str, list[str]], api_base: str) -> None:
        self.file_to_id = file_to_id
        self.uri_to_route_nodes = uri_to_route_nodes
        self.api_base = api_base
        self.id_to_file = {n["id"]: n.get("source_file", "") for n in nodes}
        self.by_label: dict[str, set[str]] = {}
        self.by_key: dict[str, set[str]] = {}
        code = [n for n in nodes if n.get("label")
                and (n.get("_origin") != SYNC_ORIGIN or str(n["id"]).startswith("cppdef_"))]  # 정의 노드 포함(정의 우선)
        for n in code:
            self.by_label.setdefault(n["label"], set()).add(n["id"])
            if n.get("file_type") == "code":
                self.by_key.setdefault(_key(n["label"]), set()).add(n["id"])
        self.methods: dict[str, dict[str, set[str]]] = {}
        labels = {n["id"]: n["label"] for n in code}
        for e in links:
            if e.get("relation") == "method" and e["source"] in labels and e["target"] in labels:
                self.methods.setdefault(labels[e["source"]], {}).setdefault(_key(labels[e["target"]]), set()).add(e["target"])
        for n in code:  # `CL_X::m()` 라벨(기존 .cpp 정의 노드·DS-03 정의 노드)
            if "::" in n["label"] and n.get("file_type") == "code":
                cls = CPP_SUFFIX_RE.sub("", n["label"].removesuffix(" [def]")).rsplit("::", 1)[0]
                self.methods.setdefault(cls, {}).setdefault(_key(n["label"]), set()).add(n["id"])
        self.mod_nodes: dict[str, list[dict]] = {}
        for n in code:
            m = re.match(r"^([A-Z]+\d+)_", Path(n.get("source_file", "")).name)
            if m and n.get("file_type") == "code":
                self.mod_nodes.setdefault(m.group(1), []).append(n)

    def _pick(self, ids: set[str]) -> tuple[str, object]:
        if len(ids) == 1:
            return "linked", sorted(ids)
        if len(ids) == 2:
            a, b = (Path(self.id_to_file.get(i, "")) for i in sorted(ids))
            ma, mb = (re.match(r"^([A-Z]+\d+)_", x.name) for x in (a, b))
            same_mod = a.stem == b.stem or (ma and mb and ma.group(1) == mb.group(1))
            if a.stem and same_mod and {a.suffix, b.suffix} == {".h", ".cpp"}:  # 선언·정의 한 쌍 → 정의
                return "linked", [i for i in sorted(ids) if self.id_to_file[i].endswith(".cpp")]
        return ("ambiguous", len(ids)) if ids else ("unresolved", 0)

    def api(self, path: str) -> list[str] | None:
        uri = path if path.startswith("/api/") else self.api_base + path
        return self.uri_to_route_nodes.get(uri)

    def resolve(self, tok: str, doc_files: dict[str, str]) -> tuple[str, object] | None:
        tok = tok.strip().rstrip(".:;")
        if len(tok) < 2:
            return None
        base = tok.split("#", 1)[0].rsplit("/", 1)[-1]
        # 1. 소스 파일명/경로
        if base.endswith(SRC_EXTS) and "." in base[:-1]:
            fid = self.file_to_id.get(base)
            return ("linked", [fid]) if fid else None  # 그래프 밖 파일(산출물 등)은 대상 아님
        # 2. 문서 파일명
        if base.endswith(".md"):
            did = doc_files.get(base) or self.file_to_id.get(base)  # 수집 문서 → 문서 파일 노드, 그 밖 → graphify 노드
            return ("linked", [did]) if did else None
        # 6. API 경로(전체·짧은)
        if tok.startswith("/"):
            nodes = self.api(tok.rstrip("/"))
            return ("linked", nodes) if nodes else ("unresolved", 0)
        if SKIP_TOKEN_RE.match(tok) or not _code_shaped(tok):  # ID(T-1·BL-034)·버전·숫자·일반 소문자 단어
            return None
        name = CPP_SUFFIX_RE.sub("", tok).lstrip(".")
        if "::" in name:
            head, sym = name.rsplit("::", 1)
            # 3. CL_X::m
            if head in self.methods or head in self.by_label:
                return self._pick(self.methods.get(head, {}).get(sym, set()))
            # 4. 모듈 약칭 MOD::sym
            if MOD_RE.match(head):
                return self._pick({n["id"] for n in self.mod_nodes.get(head, []) if _key(n["label"]) == sym})
            name = sym
        # 5. 일반 심볼: 정확 라벨 → 정규화 키
        exact = self.by_label.get(tok)
        if exact and len(exact) == 1:
            return "linked", sorted(exact)
        return self._pick(self.by_key.get(name, set()))


# ── 문서 섹션 ───────────────────────────────────────────────────────────────
def _span_tokens(span: str) -> list[str]:
    span = span.strip()
    if not span:
        return []
    if " " not in span and "," not in span:
        return [span]
    return [t for t in SPAN_TOKEN_RE.findall(span) if t]


def _doc_text(doc_path: Path) -> str:
    text = _read(doc_path)
    if os.environ.get("GSD_IDSTAB"):  # graph_check idstab 시험: 문서 맨 앞에 문단을 넣어도 섹션 ID가 같아야 함
        text = "idstab 시험 문단\n\n" + text
    return text


def _parse_doc(doc_path: Path) -> list[dict]:
    """제목(H1~H5, 코드 블록 제외)과 줄별 표기를 뽑는다. 제목 행에는 앵커(중복은 -1, -2 …)를 붙인다."""
    out: list[dict] = []
    in_fence = False
    seen_anchor: dict[str, int] = {}
    for idx, line in enumerate(_doc_text(doc_path).splitlines(), start=1):
        if FENCE_RE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            toks = sorted({m.group(0) for r in CODEBLOCK_TOKEN_RES for m in r.finditer(line)})
            toks += DOC_API_RE.findall(line)
            out.append({"line": idx, "tokens": toks, "links": []})
            continue
        m = HEADER_RE.match(line)
        heading = None
        anchor = None
        if m:
            title = m.group(2).strip()
            if title and not SEPARATOR_RE.match(title):
                heading = (len(m.group(1)), title)
                a = github_anchor(title)
                n = seen_anchor.get(a, 0)
                seen_anchor[a] = n + 1
                anchor = a if n == 0 else f"{a}-{n}"
        toks: list[str] = []
        for span in SPAN_RE.findall(line):
            toks += _span_tokens(span)
        bare = SPAN_RE.sub(" ", line)
        toks += DOC_API_RE.findall(bare)
        item = ITEM_ROW_RE.match(line)
        out.append({"line": idx, "heading": heading, "anchor": anchor, "tokens": toks, "links": LINK_RE.findall(line),
                    "item": item.group(1) if item else None, "raw": line, "defines": bool(TARGET_CODE_RE.match(line))})
    return out


def sync_doc_sections(docs: list[Path], nodes: list[dict], links: list[dict], resolver: Resolver,
                      stats: dict, report: dict, ops: set[str]) -> dict[tuple[str, str], str]:
    """문서 절 노드·연결을 만든다. 반환: (문서 약칭 대문자, 절 번호) → 절 노드 ID(머리 주석 `관련 문서` 해석용)."""
    sec_num: dict[tuple[str, str], str] = {}
    parsed = {_rel(d): _parse_doc(d) for d in docs}
    doc_files = {Path(rel).name: _node_id("docf", rel, 0) for rel in parsed}
    doc_by_rel = {rel: _node_id("docf", rel, 0) for rel in parsed}
    anchors: dict[str, dict[str, str]] = {}
    for rel, rows in parsed.items():
        seen: dict[str, int] = {}
        amap: dict[str, str] = {}
        for r in rows:
            if r.get("heading"):
                amap[r["anchor"]] = _node_id("doc", rel, r["anchor"])
        anchors[rel] = amap

    for rel, rows in parsed.items():
        fid = doc_by_rel[rel]
        nodes.append({"id": fid, "label": Path(rel).name, "_origin": SYNC_ORIGIN, "community_name": Path(rel).name,
                      "file_type": "doc", "norm_label": _norm(Path(rel).name), "source_file": rel,
                      "source_location": "L1"})
        drep = {"sections": 0, "sections_no_code_ref": 0, "refs_linked": 0, "refs_ambiguous": 0,
                "refs_unresolved": 0, "ambiguous": [], "unresolved": []}
        stack: list[tuple[int, str]] = []
        cur, cur_title = fid, Path(rel).name
        seen_edges: set[tuple[str, str, str]] = set()
        seen_tok: set[tuple[str, str]] = set()
        seen_items: set[str] = set()
        has_ref: dict[str, bool] = {}
        sec_nodes: dict[str, dict] = {}
        stem = Path(rel).stem.upper()

        def edge(dst: str, relation: str, ctx: str, line: int, src: str | None = None) -> None:
            src = src or cur
            if dst == src or (src, dst, relation) in seen_edges:
                return
            seen_edges.add((src, dst, relation))
            links.append(_link(src, dst, relation, ctx, rel, loc=line))
            stats[{"references": "ref", "cites": "cites", "defines": "defines"}[relation]] += 1
            if relation in ("references", "defines") and src in has_ref:
                has_ref[src] = True

        for r in rows:
            if r.get("heading"):
                level, title = r["heading"]
                cur, cur_title = _node_id("doc", rel, r["anchor"]), title
                node = {"id": cur, "label": title, "_origin": SYNC_ORIGIN, "community_name": Path(rel).name,
                        "file_type": "doc", "norm_label": _norm(title), "source_file": rel,
                        "source_location": f"L{r['line']}"}
                nodes.append(node)
                sec_nodes[cur] = node
                mnum = SEC_NUM_RE.match(title)
                if mnum:
                    for key in (stem, stem.removesuffix("_0204")):
                        sec_num.setdefault((key, mnum.group(1)), cur)
                while stack and stack[-1][0] >= level:
                    stack.pop()
                parent = stack[-1][1] if stack else fid
                links.append(_link(parent, cur, "contains", "doc_hierarchy", rel, loc=r["line"], score=1.0, weight=1.0))
                stats["contains"] += 1
                stack.append((level, cur))
                stats["sections"] += 1
                drep["sections"] += 1
                has_ref.setdefault(cur, False)
            src = cur
            if r.get("defines") and cur in sec_nodes:
                sec_nodes[cur]["has_target_code"] = True
                stats["target_code_sections"] = stats.get("target_code_sections", 0) + 1
            if r.get("item") and rel in ops and r["item"] not in seen_items:
                # 운영 문서 ID 행 → 항목 노드(라벨 = ID, `graphify explain "BL-034"`로 조회). 문서당 첫 행만
                seen_items.add(r["item"])
                src = _node_id("item", rel, r["item"])
                nodes.append({"id": src, "label": r["item"], "_origin": SYNC_ORIGIN, "community_name": Path(rel).name,
                              "file_type": "doc", "norm_label": r["item"].lower(), "source_file": rel,
                              "source_location": f"L{r['line']}"})
                links.append(_link(cur, src, "contains", "doc_item", rel, loc=r["line"], score=1.0, weight=1.0))
                stats["contains"] += 1
                stats["items"] = stats.get("items", 0) + 1
            for tok in r["tokens"]:
                res = resolver.resolve(tok, doc_files)
                if res is None or (src, tok) in seen_tok:
                    continue
                seen_tok.add((src, tok))
                kind, val = res
                if kind == "linked":
                    drep["refs_linked"] += 1
                    for dst in val:  # type: ignore[union-attr]
                        edge(dst, "defines" if r.get("defines") else "references", tok, r["line"], src)
                elif kind == "ambiguous":
                    drep["refs_ambiguous"] += 1
                    drep["ambiguous"].append({"line": r["line"], "section": cur_title, "token": tok, "candidates": val})
                else:
                    drep["refs_unresolved"] += 1
                    drep["unresolved"].append({"line": r["line"], "section": cur_title, "token": tok})
            for target in r["links"]:  # 7. 링크 → cites
                if re.match(r"^[a-z]+:", target):
                    continue
                path, _, anchor = unquote(target).partition("#")
                trel = rel
                if path:
                    if not path.endswith(".md"):
                        continue
                    # 문자열 정규화(파일 시스템 조회 없음 — resolve() 876회가 동기화 시간의 약 15%였음)
                    cand = (posixpath.normpath(posixpath.join(posixpath.dirname(rel), path)), posixpath.normpath(path))
                    trel = next((c for c in cand if not c.startswith("../") and c in doc_by_rel), "")
                    if not trel:
                        continue  # 수집 대상 밖 문서
                if anchor:
                    dst = anchors[trel].get(anchor.lower())
                    if not dst:
                        drep["refs_unresolved"] += 1
                        drep["unresolved"].append({"line": r["line"], "section": cur_title, "token": target})
                        continue
                else:
                    dst = doc_by_rel[trel]
                edge(dst, "cites", f"{trel}#{anchor}" if anchor else trel, r["line"], src)
        drep["sections_no_code_ref"] = sum(1 for v in has_ref.values() if not v)
        for k in ("ambiguous", "unresolved"):
            drep[k].sort(key=lambda x: (x["line"], x["token"]))
        report[rel] = drep
        stats["docs"] += 1
    return sec_num


# ── 시험 코드 ↔ T-항목·대상 코드(DS-10) ───────────────────────────────────
TID_RE = re.compile(r"\bT-(\d+)([a-z]|-[A-Z]+)?(?:\s*~\s*T-(\d+))?")
TID_DEF_RE = re.compile(r"^(?:#{1,6}\s+|[-*]\s+|\|\s*)\**\[?T-(\d+)([a-z]|-[A-Z]+)?\b")
TEST_DOC_GLOBS = ["TEST_PLAN*_0204.md", "TEST_MANUAL*_0204.md"]  # 0204_019_30 D-11: 카탈로그 행·수동 절차 제목


def _tids(text: str) -> list[str]:
    """`T-158`·`T-159~T-162`(범위 펼침)·`T-158a`·`T-154-FE` → ID 목록."""
    out: list[str] = []
    for a, suf, b in TID_RE.findall(text):
        if b:
            out += [f"T-{i}" for i in range(int(a), int(b) + 1)]
        else:
            out.append(f"T-{a}{suf or ''}")
    return out


def build_tid_map(docs: list[Path]) -> dict[str, str]:
    """T-ID → 정의 위치의 문서 섹션 노드(제목이면 그 섹션, 목록·표 행이면 그 줄이 속한 섹션). 제목 우선.

    0204_019_30 DS-10 §10.b: 수동·미구현은 TEST_MANUAL의 `### T-n` 제목, 자동은 TEST_PLAN 카탈로그 행이 정의.
    """
    heads: dict[str, str] = {}
    rows: dict[str, str] = {}
    for d in docs:
        if not any(fnmatch(d.name, g) for g in TEST_DOC_GLOBS):
            continue
        rel = _rel(d)
        cur = _node_id("docf", rel, 0)
        for r in _parse_doc(d):
            if "raw" not in r:  # 코드 블록 줄
                continue
            if r.get("heading"):
                cur = _node_id("doc", rel, r["anchor"])
            m = TID_DEF_RE.match(r["raw"])
            if m:
                tid = f"T-{m.group(1)}{m.group(2) or ''}"
                (heads if r.get("heading") else rows).setdefault(tid, cur)
    return {**rows, **heads}


def _func_paths(fn: ast.AST) -> set[str]:
    return {n.value.split("?", 1)[0] for n in ast.walk(fn)
            if isinstance(n, ast.Constant) and isinstance(n.value, str) and re.match(r"^/[a-z][\w/\-]*$", n.value)}


def _called(fn: ast.AST) -> set[str]:
    return {n.func.id for n in ast.walk(fn) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)}


def sync_tests(nodes: list[dict], links: list[dict], resolver: "Resolver", file_to_id: dict[str, str],
               tid_map: dict[str, str], doc_files: dict[str, str], stats: dict) -> dict:
    """시험 함수 → T-항목 섹션 `verifies`, → `대상:` `tests`, → 라우트 파일 `calls_api`. 모두 시험 쪽에서 나가는 방향."""
    by_key = {(n.get("source_file", ""), n.get("label", "")): n["id"] for n in nodes if n.get("_origin") != SYNC_ORIGIN}
    rep = {"functions": 0, "verifies": 0, "tests": 0, "calls_api": 0, "unknown_tid": [], "unresolved_target": []}
    seen: set[tuple[str, str, str]] = set()

    def add(src: str, dst: str, rel_: str, ctx: str, sf: str, line: int) -> None:
        if (src, dst, rel_) in seen or src == dst:
            return
        seen.add((src, dst, rel_))
        links.append(_link(src, dst, rel_, ctx, sf, loc=line, score=0.95, weight=1.0))
        rep[rel_] += 1

    for pat in TEST_GLOBS:
        for p in sorted(ROOT.glob(pat), key=_rel):
            rel = _rel(p)
            if p.suffix == ".py":
                tree = ast.parse(_read(p))
                funcs = {f.name: f for f in tree.body if isinstance(f, ast.FunctionDef)}

                def paths_of(name: str, seen_fn: set[str]) -> set[str]:
                    if name in seen_fn or name not in funcs:
                        return set()
                    seen_fn.add(name)
                    out = _func_paths(funcs[name])
                    for c in sorted(_called(funcs[name])):
                        if not c.startswith("test_"):
                            out |= paths_of(c, seen_fn)  # 보조 함수(`_diag` 등)의 경로 포함
                    return out

                for name, f in sorted(funcs.items()):
                    if not name.startswith("test_"):
                        continue
                    nid = by_key.get((rel, f"{name}()"))
                    if not nid:
                        continue
                    doc = ast.get_docstring(f) or ""
                    first = doc.splitlines()[0] if doc else ""
                    tids = _tids(first.split(":", 1)[0]) if re.match(r"^T-\d", first) else []
                    for c in ast.walk(f):  # check('T-158a …') 첫 인자
                        if (isinstance(c, ast.Call) and isinstance(c.func, ast.Name) and c.func.id == "check" and c.args
                                and isinstance(c.args[0], ast.Constant) and isinstance(c.args[0].value, str)):
                            tids += _tids(c.args[0].value.split(" ", 1)[0])
                    rep["functions"] += 1
                    for tid in sorted(set(tids)):
                        base = re.sub(r"[a-z]$", "", tid)
                        sec = tid_map.get(tid) or tid_map.get(base)
                        if sec:
                            add(nid, sec, "verifies", tid, rel, f.lineno)
                        else:
                            rep["unknown_tid"].append(f"{rel}:{name} {tid}")
                    for ln in doc.splitlines()[1:]:
                        m = re.match(r"^\s*대상:\s*(.+)$", ln)
                        if not m:
                            continue
                        for tok in [t.strip() for t in m.group(1).split(",") if t.strip()]:
                            res = resolver.resolve(tok, doc_files)
                            if res and res[0] == "linked":
                                for dst in res[1]:  # type: ignore[union-attr]
                                    add(nid, dst, "tests", tok, rel, f.lineno)
                            else:
                                rep["unresolved_target"].append(f"{rel}:{name} {tok}")
                    for path in sorted(paths_of(name, set())):
                        for dst in resolver.api(path.rstrip("/")) or ():
                            add(nid, dst, "calls_api", path, rel, f.lineno)
            else:  # .cjs: 파일 노드 기준 정규식
                fid = file_to_id.get(p.name)
                if not fid:
                    continue
                txt = _read(p)
                for tid in sorted(set(_tids(" ".join(re.findall(r"\bT-\d+[^\s,)]*", txt))))):
                    if tid in tid_map:
                        add(fid, tid_map[tid], "verifies", tid, rel, 0)
                for path in sorted(set(DOC_API_RE.findall(txt))):
                    for dst in resolver.api(path) or ():
                        add(fid, dst, "calls_api", path, rel, 0)
    stats["tests"] = rep["functions"]
    for k in ("unknown_tid", "unresolved_target"):
        rep[k] = sorted(set(rep[k]))
    return rep


# ── 소스 머리 주석 `관련 문서` → 문서 절(0204_019_30 DS-10·DS-13) ────────────────
HDR_LABEL_RE = re.compile(r"^\W*(소스명|모듈 약어|모듈명|레이어|분류|기능 요약|관련 문서|동시성|사용)\s*:")
HDR_END_RE = re.compile(r"^\s*(\*/|\"\"\"|\x27\x27\x27|#>|-->)")
HDR_REF_RE = re.compile(r"\b([A-Z][A-Z0-9]*(?:_[A-Z0-9]+)*?)(?:_0204)?\s*§\s*(\d+(?:\.\d+)*)")


def header_doc_refs(text: str, max_lines: int = 80) -> list[tuple[str, str]] | None:
    """머리 주석의 `관련 문서:` 항목에서 (문서 약칭, 절 번호) 목록. 항목이 없으면 None, `(없음)`이면 []."""
    lines = text.splitlines()[:max_lines]
    start = next((i for i, ln in enumerate(lines) if re.match(r"^\W*관련 문서\s*:", ln)), None)
    if start is None:
        return None
    refs: list[tuple[str, str]] = []
    for i in range(start, len(lines)):
        ln = lines[i]
        if i > start and (HDR_LABEL_RE.match(ln) or HDR_END_RE.match(ln)):
            break
        body = ln.split(":", 1)[1] if i == start else ln
        refs += [(m.group(1).upper(), m.group(2)) for m in HDR_REF_RE.finditer(body)]
    return refs


def _src_header_files() -> list[Path]:
    found: set[Path] = set()
    for pat in SRC_HEADER_GLOBS:
        found.update(p for p in ROOT.glob(pat) if p.is_file())
    return sorted((p for p in found if not any(fnmatch(_rel(p), ex) for ex in SRC_HEADER_EXCLUDES)), key=_rel)


def sync_header_docs(links: list[dict], file_to_id: dict[str, str], sec_num: dict[tuple[str, str], str],
                     warn: Warnings, stats: dict) -> dict:
    rep = {"files_with_field": 0, "refs": 0, "resolved": 0, "unresolved": []}
    seen: set[tuple[str, str]] = set()
    for p in _src_header_files():
        refs = header_doc_refs(_read(p))
        if refs is None:
            continue
        rep["files_with_field"] += 1
        fid = file_to_id.get(p.name)
        for doc, num in refs:
            rep["refs"] += 1
            dst = sec_num.get((doc, num))
            if not dst:
                rep["unresolved"].append(f"{_rel(p)}: {doc} §{num}")
                warn("HEADER_DOC_UNRESOLVED", f"{_rel(p)} 관련 문서 {doc} §{num} - 해당 절 없음")
                continue
            rep["resolved"] += 1
            if fid and (fid, dst) not in seen:
                seen.add((fid, dst))
                links.append(_link(fid, dst, "documented_in", f"{doc} §{num}", _rel(p), loc=1, score=0.95, weight=1.0))
                stats["documented_in"] = stats.get("documented_in", 0) + 1
    return rep


# ── ADR 허브 ────────────────────────────────────────────────────────────────
def sync_adr_hubs(nodes: list[dict], links: list[dict], file_to_id: dict[str, str]) -> tuple[int, int]:
    adr_sources: dict[str, set[str]] = {}
    for n in nodes:
        if n.get("_origin") == SYNC_ORIGIN:
            continue
        m_adr = ADR_CODE_RE.match(str(n.get("label", "")).strip())
        if m_adr and n.get("source_file"):
            f_id = file_to_id.get(Path(n["source_file"]).name)
            if f_id:
                code = f"ADR-{int(m_adr.group(1)):04d}"
                adr_sources.setdefault(code, set()).add(f_id)
                if n.get("file_type") == "concept":  # 주석 참조 개념 노드(docref)도 허브에 연결(0204_019_37 DS-01)
                    adr_sources[code].add(n["id"])
    for doc_n in nodes:
        if doc_n.get("_origin") == SYNC_ORIGIN and doc_n.get("file_type") == "doc":
            for m_doc in ADR_DOC_RE.finditer(str(doc_n.get("label", ""))):
                code = f"ADR-{int(m_doc.group(1)):04d}"
                if code in adr_sources:
                    adr_sources[code].add(doc_n["id"])
    hubs = n_links = 0
    for code, src_ids in sorted(adr_sources.items()):
        hub_id = f"hub_{code.lower().replace('-', '_')}"
        nodes.append({
            "id": hub_id,
            "label": f"{code} (Hub)",
            "_origin": SYNC_ORIGIN,
            "community_name": "ADR",
            "file_type": "doc",
            "norm_label": code.lower(),
            "source_file": "",
        })
        hubs += 1
        for sid in sorted(src_ids):
            links.append(_link(sid, hub_id, "references", code, "local_adr_hub", score=0.95, weight=1.0))
            n_links += 1
    return hubs, n_links


# ── 외부 타입 병합·군집 이름 보정 (0204_019_37 DS-02·DS-05, BL-036) ─────────────
GENERIC_HUBS = {".log()", "log()", "millis()", "millis", "argparse", "Json_copyStr()", "Json_copyStr"}


def merge_external_types(nodes: list[dict], links: list[dict]) -> dict[str, int]:
    """소스 파일 없는 같은 라벨의 외부 타입 노드(파일마다 따로 생긴 JsonDocument 등)를 하나로 합친다.

    대표 = 같은 norm_label 묶음에서 id 사전순 첫 노드. 링크를 대표로 옮기고 (source, target, relation) 중복·자기 루프를 지운다.
    """
    def key(n: dict) -> str:
        return str(n.get("norm_label") or n.get("label", "")).lower()

    groups: dict[str, list[str]] = {}
    for n in nodes:
        if not n.get("source_file") and n.get("_origin") != SYNC_ORIGIN and n.get("file_type") == "code":
            groups.setdefault(key(n), []).append(n["id"])
    remap: dict[str, str] = {}
    merged: dict[str, int] = {}
    for k, ids in sorted(groups.items()):
        if len(ids) < 2:
            continue
        rep_id = min(ids)
        for i in ids:
            if i != rep_id:
                remap[i] = rep_id
        merged[k] = len(ids)
    if not remap:
        return merged
    nodes[:] = [n for n in nodes if n["id"] not in remap]
    reps = set(remap.values())
    seen: set[tuple[str, str, str]] = set()
    out: list[dict] = []
    for e in links:
        s, t = remap.get(e["source"], e["source"]), remap.get(e["target"], e["target"])
        if s == t and (e["source"] in remap or e["target"] in remap):
            continue  # 합쳐진 두 노드 사이 링크 → 자기 루프 제거
        if s in reps or t in reps:
            k3 = (s, t, e.get("relation", ""))
            if k3 in seen:
                continue
            seen.add(k3)
        e["source"], e["target"] = s, t
        out.append(e)
    links[:] = out
    return merged


def fix_community_names(nodes: list[dict], links: list[dict]) -> dict[str, list[str]]:
    """군집 이름 보정(군집 배정은 그대로). 마지막 단계에서 실행.

    ⓐ ID형 이름 ⓑ 범용 허브 이름 ⓒ 이름 노드의 파일이 군집 주 파일과 다른 경우 → 주 파일명(구성원 source_file 최빈, 동수는 사전순)
    ⓓ 같은 이름이 여러 군집이면 군집 ID 순으로 두 번째부터 ` · <대표 구성원>`(차수 최고·범용 허브 제외), 그래도 같으면 ` #<ID>`
    """
    deg: dict[str, int] = {}
    for e in links:
        deg[e["source"]] = deg.get(e["source"], 0) + 1
        deg[e["target"]] = deg.get(e["target"], 0) + 1
    node_ids = {n["id"] for n in nodes}
    comms: dict[int, list[dict]] = {}
    for n in nodes:
        c = n.get("community")
        if c is not None and not (n.get("_origin") == SYNC_ORIGIN and n.get("file_type") == "doc"):
            comms.setdefault(c, []).append(n)

    def top(counter: dict[str, int]) -> str:
        return sorted(counter.items(), key=lambda kv: (-kv[1], kv[0]))[0][0] if counter else ""

    old_names: dict[int, str] = {}
    new: dict[int, str] = {}
    for c in sorted(comms):
        ms = comms[c]
        names: dict[str, int] = {}
        files: dict[str, int] = {}
        for m in ms:
            names[str(m.get("community_name", ""))] = names.get(str(m.get("community_name", "")), 0) + 1
            if m.get("source_file"):
                f = Path(m["source_file"]).name
                files[f] = files.get(f, 0) + 1
        name, main = top(names), top(files)
        old_names[c] = name
        if main and name != main:
            hit = [m for m in ms if m.get("label") == name]
            id_like = name.startswith("src_v0204_") or name in node_ids
            off_main = not hit or Path(str(hit[0].get("source_file", ""))).name != main
            if id_like or name in GENERIC_HUBS or off_main:
                name = main
        new[c] = name
    by_name: dict[str, list[int]] = {}
    for c in sorted(new):
        by_name.setdefault(new[c], []).append(c)
    used = set(new.values())
    for name, cs in sorted(by_name.items()):
        for c in cs[1:]:
            cand = sorted((m for m in comms[c] if str(m.get("label", "")) not in GENERIC_HUBS and m.get("label")),
                          key=lambda m: (-deg.get(m["id"], 0), str(m.get("label", ""))))
            alt = f"{name} · {cand[0]['label']}" if cand else name
            if alt in used:
                alt = f"{name} #{c}"
            new[c] = alt
            used.add(alt)
    renamed: dict[str, list[str]] = {}
    for c, ms in comms.items():
        for m in ms:
            m["community_name"] = new[c]
        if old_names[c] != new[c]:
            renamed[str(c)] = [old_names[c], new[c]]
    return dict(sorted(renamed.items(), key=lambda kv: int(kv[0])))


# ── 사용처 연결 (0204_019_37 DS-07) ─────────────────────────────────────────────
# 추출기가 추적하지 않는 사용(열거자·클래스 필드·SNW.* 네임스페이스 호출)을 함수 본문 스캔으로 INFERRED 연결한다.
MASK_RE = re.compile(r"//[^\n]*|/\*.*?\*/|\"(?:\\.|[^\"\\\n])*\"|'(?:\\.|[^'\\\n])*'|`(?:\\.|[^`\\])*`", re.S)
WORD_RE = re.compile(r"\b[A-Za-z_]\w*\b")
JS_CALL_RE = re.compile(r"\.([A-Za-z_$][\w$]*)\s*\(")
CPP_KEYWORDS = {"return", "case", "else", "delete", "new", "throw", "goto", "sizeof", "typeof", "co_return", "co_yield",
                "and", "or", "not", "if", "while", "for", "switch", "do"}
USAGE_JS_SKIP = {"constructor", "mount", "unmount"}


def _mask(text: str) -> str:
    """주석·문자열·템플릿 리터럴을 같은 길이의 공백으로(줄바꿈 유지)."""
    return MASK_RE.sub(lambda m: re.sub(r"[^\n]", " ", m.group(0)), text)


def _line_starts(text: str) -> list[int]:
    out = [0]
    for i, ch in enumerate(text):
        if ch == "\n":
            out.append(i + 1)
    return out


def _body_range(masked: str, start: int) -> tuple[int, int] | None:
    """start(정의 줄 첫 글자)부터 첫 `{`의 짝까지. `{`보다 `;`가 먼저면 선언뿐이라 None."""
    b = masked.find("{", start)
    sc = masked.find(";", start)
    if b < 0 or (0 <= sc < b):
        return None
    depth = 0
    for i in range(b, len(masked)):
        c = masked[i]
        if c == "{":
            depth += 1
        elif c == "}":
            depth -= 1
            if depth == 0:
                return b, i + 1
    return None


def _parents(bodies: list[tuple[int, int, str]]) -> list[int]:
    """시작순 본문 목록의 부모 인덱스(-1 = 최상위). 본문은 서로 포함되거나 떨어져 있다."""
    parent: list[int] = []
    stack: list[int] = []
    for i, (s, e, _nid) in enumerate(bodies):
        while stack and bodies[stack[-1]][1] <= s:
            stack.pop()
        parent.append(stack[-1] if stack else -1)
        stack.append(i)
    return parent


def _innermost(bodies: list[tuple[int, int, str]], starts: list[int], parent: list[int], pos: int) -> str | None:
    """pos를 포함하는 가장 안쪽 본문의 노드. 시작이 pos 이하인 마지막 본문에서 부모 사슬만 따라간다(O(깊이))."""
    import bisect
    i = bisect.bisect_right(starts, pos) - 1
    while i >= 0:
        s, e, nid = bodies[i]
        if s <= pos < e:
            return nid
        i = parent[i]
    return None


_SHADOW_CACHE: dict[str, re.Pattern] = {}


def _shadow_re(name: str) -> re.Pattern:
    if name not in _SHADOW_CACHE:
        _SHADOW_CACHE[name] = re.compile(r"(?<![\w.>])(?!(?:" + "|".join(sorted(CPP_KEYWORDS)) + r")\b)[A-Za-z_][\w:<>]*[\s*&]+"
                                         + re.escape(name) + r"\s*(?:=|;|\[|\{)")
    return _SHADOW_CACHE[name]


def sync_usage_links(nodes: list[dict], links: list[dict], file_to_id: dict[str, str],
                     kinds: tuple[str, ...] = ("uses_enum", "calls")) -> dict[str, int]:
    # DEC-019-37-17 ①: 클래스 필드 사용처(uses_field, T2)는 질의 순위 악화로 기본 제외(구현은 유지, kinds로 선택)
    callable_at: dict[str, list[tuple[int, str]]] = {}
    for n in nodes:
        lab, sf = str(n.get("label", "")), str(n.get("source_file", "") or "")
        if not sf.endswith((".cpp", ".h", ".js")) or "(" not in lab or n.get("file_type") != "code":
            continue
        if n.get("_origin") == SYNC_ORIGIN and not str(n["id"]).startswith("cppdef_"):
            continue
        m = re.match(r"L(\d+)", str(n.get("source_location", "")))
        if m:
            callable_at.setdefault(sf, []).append((int(m.group(1)), n["id"]))
    labels = {n["id"]: str(n.get("label", "")) for n in nodes}
    # T1 열거자(라벨이 유일한 case_of 대상)
    enum_ids: dict[str, list[str]] = {}
    for e in links:
        if e.get("relation") == "case_of" and labels.get(e["target"], "").startswith("EN_"):
            enum_ids.setdefault(labels[e["target"]], []).append(e["target"])
    enums = {k: v[0] for k, v in enum_ids.items() if len(set(v)) == 1}
    # T2 클래스 필드(CL_X가 defines하는 호출 불가 노드, 클래스 안에서 이름 유일) · 메서드 노드 → 클래스
    fields: dict[str, dict[str, list[str]]] = {}
    method_cls: dict[str, str] = {}
    for e in links:
        src = labels.get(e["source"], "")
        if not src.startswith("CL_"):
            continue
        if e.get("relation") == "defines" and "(" not in labels.get(e["target"], "("):
            fields.setdefault(src, {}).setdefault(labels[e["target"]], []).append(e["target"])
        elif e.get("relation") == "method":
            method_cls[e["target"]] = src
    cls_fields = {c: {f: ids[0] for f, ids in fs.items() if len(set(ids)) == 1} for c, fs in fields.items()}
    for n in nodes:
        lab = str(n.get("label", ""))
        if "::" in lab and lab.startswith("CL_"):
            method_cls.setdefault(n["id"], lab.split("::", 1)[0])
    # T4 JS 유일 이름
    js_names: dict[str, list[str]] = {}
    for n in nodes:
        sf = str(n.get("source_file", "") or "")
        lab = str(n.get("label", ""))
        if sf.startswith("src/v0204/fe/src/html_v0204/js/") and lab.endswith("()") and n.get("file_type") == "code":
            nm = lab.lstrip(".")[:-2]
            if nm and nm not in USAGE_JS_SKIP:
                js_names.setdefault(nm, []).append(n["id"])
    js_unique = {k: v[0] for k, v in js_names.items() if len(v) == 1}

    have = {(e["source"], e["target"], e.get("relation", "")) for e in links}
    stats = {"uses_enum": 0, "uses_field": 0, "calls": 0, "bodies": 0, "skipped_bodies": 0}

    def add(src: str, dst: str, rel: str, sf: str, line: int) -> None:
        if rel not in kinds or src == dst or (src, dst, rel) in have:
            return
        e = _link(src, dst, rel, "usage_scan", sf, loc=line, score=0.8, weight=0.5)
        e["confidence"] = "INFERRED"
        links.append(e)
        have.add((src, dst, rel))
        stats[rel] += 1

    for sf in sorted(callable_at):
        p = ROOT / sf
        if not p.is_file():
            continue
        masked = _mask(_read(p))
        ls = _line_starts(masked)
        bodies: list[tuple[int, int, str]] = []
        for line, nid in sorted(callable_at[sf]):
            if line - 1 >= len(ls):
                continue
            r = _body_range(masked, ls[line - 1])
            if r:
                bodies.append((r[0], r[1], nid))
            else:
                stats["skipped_bodies"] += 1
        bodies.sort()
        stats["bodies"] += len(bodies)
        starts = [b[0] for b in bodies]
        parent = _parents(bodies)
        body_of = {nid: (st, en) for st, en, nid in bodies}
        shadow: dict[tuple[str, str], bool] = {}

        def line_of(pos: int) -> int:
            import bisect
            return bisect.bisect_right(ls, pos)

        if sf.endswith(".js"):
            fid = file_to_id.get(Path(sf).name)
            for m in JS_CALL_RE.finditer(masked):
                dst = js_unique.get(m.group(1))
                if not dst:
                    continue
                src = _innermost(bodies, starts, parent, m.start()) or fid
                if src:
                    add(src, dst, "calls", sf, line_of(m.start()))
            continue
        for m in WORD_RE.finditer(masked):
            w = m.group(0)
            if w.startswith("EN_"):
                dst = enums.get(w)
                if dst:
                    src = _innermost(bodies, starts, parent, m.start())
                    if src:
                        add(src, dst, "uses_enum", sf, line_of(m.start()))
                continue
            if "uses_field" not in kinds:  # T2 기본 제외(DEC-019-37-17) — 필드 탐색·가림 정규식 생략
                continue
            src = _innermost(bodies, starts, parent, m.start())
            if not src:
                continue
            fmap = cls_fields.get(method_cls.get(src, ""), {})
            dst = fmap.get(w)
            if not dst:
                continue
            # 지역 변수 선언으로 가려지는 경우 제외: `<타입> <이름> (=|;|[|{)` (return·case 등 키워드 뒤는 선언 아님)
            key = (src, w)
            if key not in shadow:
                s0, e0 = body_of[src]
                shadow[key] = bool(_shadow_re(w).search(masked, s0, e0))
            if not shadow[key]:
                add(src, dst, "uses_field", sf, line_of(m.start()))
    return stats


# ── 실행 ────────────────────────────────────────────────────────────────────
def _api_base() -> str:
    p = W10_DIR / "W10_Web_Const_0204.h"
    m = re.search(r'#define\s+HTTP_API_BASE\s+"([^"]+)"', _read(p)) if p.is_file() else None
    return m.group(1) if m else "/api/v001"


def run(graph_path: Path) -> dict:
    t0 = time.perf_counter()
    warn = Warnings()
    data = json.loads(graph_path.read_text(encoding="utf-8"))
    nodes: list[dict] = [n for n in data.get("nodes", []) if n.get("_origin") != SYNC_ORIGIN]
    links: list[dict] = [e for e in data.get("links", []) if e.get("_origin") != SYNC_ORIGIN]

    # 빈 라벨("") 노드 보정 - typedef enum 익명 별칭 등이 파일 허브 ID로 병합된 경우 파일명 채움
    fixed_labels = 0
    for n in nodes:
        if not str(n.get("label", "")).strip() and n.get("source_file"):
            fname = Path(n["source_file"]).name
            n["label"] = fname
            n["norm_label"] = _norm(fname)
            fixed_labels += 1

    # 외부 타입 병합은 해석기(Resolver)·파일 맵 생성 전에 - 문서 참조가 병합된 노드 하나로 해석되도록(1회 실행 = 재실행 결과)
    ext_merged = merge_external_types(nodes, links)
    docs = collect_docs(warn)
    ops = {_rel(d) for d in docs if any(fnmatch(_rel(d), pat) for pat in OPS_DOCS)}
    file_to_id = _build_file_node_map(nodes)
    uri_to_route_files = _build_uri_to_route_files(warn)
    uri_to_route_nodes = {uri: sorted({file_to_id[f] for f in files if f in file_to_id})
                          for uri, files in sorted(uri_to_route_files.items())}
    stats = {"docs": 0, "sections": 0, "items": 0, "ref": 0, "cites": 0, "contains": 0, "defines": 0, "documented_in": 0,
             "target_code_sections": 0, "cppdef": 0, "cppdef_skip": 0, "tests": 0}
    cpp_rep = sync_cpp_defs(nodes, links, file_to_id, stats)
    resolver = Resolver(nodes, links, file_to_id, uri_to_route_nodes, _api_base())

    doc_report: dict[str, dict] = {}
    sec_num = sync_doc_sections(docs, nodes, links, resolver, stats, doc_report, ops)
    doc_files = {p.name: _node_id("docf", _rel(p), 0) for p in docs}
    test_rep = sync_tests(nodes, links, resolver, file_to_id, build_tid_map(docs), doc_files, stats)
    hdr_rep = sync_header_docs(links, file_to_id, sec_num, warn, stats)
    stats["bridges"] = sync_fe_be_bridges(file_to_id, uri_to_route_files, links, warn)
    stats["adr_hubs"], stats["adr_links"] = sync_adr_hubs(nodes, links, file_to_id)
    usage = sync_usage_links(nodes, links, file_to_id)
    stats["usage"] = usage["uses_enum"] + usage["uses_field"] + usage["calls"]
    renamed = fix_community_names(nodes, links)  # 마지막: 모든 노드·링크가 정해진 뒤
    stats["communities_renamed"] = len(renamed)
    stats["fixed_labels"] = fixed_labels
    stats["ext_merged"] = sum(v - 1 for v in ext_merged.values())

    data["nodes"] = nodes
    data["links"] = links
    graph_path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    totals = {k: sum(d[k] for d in doc_report.values())
              for k in ("sections", "sections_no_code_ref", "refs_linked", "refs_ambiguous", "refs_unresolved")}
    totals["docs"] = len(doc_report)
    return {
        "stats": stats,
        "seconds": round(time.perf_counter() - t0, 2),
        "report": {
            "schema": 1,
            "graph_built_at_commit": data.get("built_at_commit", ""),
            "totals": totals,
            "docs": doc_report,
            "cppdef": cpp_rep,
            "tests": test_rep,
            "headers": hdr_rep,
            "target_code_sections": stats["target_code_sections"],
            "ext_merged": ext_merged,
            "usage": usage,
            "communities_renamed": renamed,
            "warnings": [{"code": c, "msg": m} for c, m in warn.items],
        },
    }


def _print_report(rep: dict) -> None:
    cols = ("sections", "sections_no_code_ref", "refs_linked", "refs_ambiguous", "refs_unresolved")
    print("| 문서 | 섹션 | 코드 참조 없는 섹션 | 연결 | 모호 | 미해석 |")
    print("|---|--:|--:|--:|--:|--:|")
    for rel, d in sorted(rep["docs"].items()):
        print(f"| {rel} | " + " | ".join(str(d[c]) for c in cols) + " |")
    t = rep["totals"]
    print(f"| 합계({t['docs']}) | " + " | ".join(str(t[c]) for c in cols) + " |")
    for rel, d in sorted(rep["docs"].items()):
        for kind in ("ambiguous", "unresolved"):
            if d[kind]:
                top = ", ".join(f"L{x['line']} `{x['token']}`" for x in d[kind][:10])
                print(f"  - {rel} {kind}({len(d[kind])}): {top}")


def main(argv: list[str] | None = None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")  # cp949 콘솔 대응(I-7)
    except (AttributeError, ValueError):
        pass
    ap = argparse.ArgumentParser(description="graph.json 문서·브리지 동기화")
    ap.add_argument("--graph", type=Path, default=GRAPH_JSON, help="대상 graph.json (기본: graphify-out/graph.json)")
    ap.add_argument("--report", action="store_true", help="사람용 보고 표 추가 출력")
    ap.add_argument("--json", type=Path, help="기계 판독 보고 저장 경로(--report 포함)")
    a = ap.parse_args(argv)

    if not a.graph.is_file():
        print(f"[sync_docs] SKIP: {a.graph} 없음")
        return 0
    r = run(a.graph)
    s, rep = r["stats"], r["report"]
    for w in rep["warnings"]:
        print(f"[sync_docs] WARN: {w['code']} {w['msg']}")
    links_total = s["ref"] + s["cites"] + s["contains"] + s["defines"]
    print(
        f"[sync_docs] 완료: docs {s['docs']}(sections {s['sections']}, items {s['items']}) · links {links_total}"
        f"(ref {s['ref']}/cites {s['cites']}/contains {s['contains']}/defines {s['defines']}) · documented_in {s['documented_in']}"
        f" · cppdef {s['cppdef']}(skip {s['cppdef_skip']}, existing+{s.get('cppdef_linked', 0)})"
        f" · tests {s['tests']} · bridges {s['bridges']} · ADR {s['adr_hubs']}({s['adr_links']})"
        f" · ext-{s.get('ext_merged', 0)} · usage {s.get('usage', 0)} · comm {s.get('communities_renamed', 0)}"
        f" · labels {s['fixed_labels']} · warn {len(rep['warnings'])} · t={r['seconds']:.2f}s"
    )
    if a.report or a.json:
        _print_report(rep)
    if a.json:
        a.json.parent.mkdir(parents=True, exist_ok=True)
        a.json.write_text(json.dumps(rep, ensure_ascii=False, indent=1, sort_keys=True), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
