#!/usr/bin/env python3
"""
소스명   : graph_check.py
분류     : 그래프
모듈명   : 지식 그래프(graphify-out/graph.json) 점검 도구
기능 요약:
  - metrics : graph.json 지표 계산, --stage P1..P7 단계 기준 판정(idstab·defines·ADR·documented_in·T-ID 정의 중복 등),
    --save/--compare로 FE<->BE 브리지·ADR 허브 링크 집합 저장·비교
  - metrics : 고아 지표(orphans — 전체·코드·심볼, 원인 분류 12종, 의도된 잎·검토 대상)·군집 이름 지표(community_names)·
    보고서 정합(report), --stage37 P0..P6 단계 판정(0204_019_37 CRITERIA_37 — --stage와 한 번에 판정 가능),
    --compare 시 저장된 고아 분류 대비 증감표
  - det     : graph.json 사본 2개(원순서·역순)에 graphify_sync_docs.py를 실행해 결정성 확인(내용 키 + 군집 이름 표)
  - queries : 기준 질의 5종의 시작 노드·발견/표시 노드 수 저장·비교
  - graph.json은 읽기만, 산출물은 src/v0204/tools/.tmp/graph_check/
  - 종료 코드: 0 통과 / 1 판정 실패 / 2 실행 오류
관련 문서:
  - (없음)
사용:
  python tools/graph_check.py [--graph PATH] metrics [--stage P1..P7] [--stage37 P0..P6] [--save NAME] [--compare NAME]
                                                     [--simulate-missing FILE] [--json PATH]
  python tools/graph_check.py [--graph PATH] det [--simulate-missing FILE]
  python tools/graph_check.py [--graph PATH] queries [--save NAME | --compare NAME]
"""
from __future__ import annotations

import argparse
import importlib.util
import json
import re
import shutil
import subprocess
import sys
import time
from collections import Counter, defaultdict
from fnmatch import fnmatch
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GRAPH_JSON = ROOT / "graphify-out" / "graph.json"
SYNC_TOOL = ROOT / "tools" / "graphify_sync_docs.py"
HOOK_TOOL = ROOT / "tools" / "graphify_hook.py"
ANCHOR_TOOL = ROOT / "src" / "v0204" / "tools" / "enhance_index_links_0204.py"
OUT_DIR = ROOT / "src" / "v0204" / "tools" / ".tmp" / "graph_check"

SYNC_ORIGIN = "local_md_sync"

# 설계 DS-01과 같은 대상 정의(도구 쪽 상수가 바뀌면 함께 맞춘다)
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
TEST_GLOBS = ["src/v0204/tools/test_device/*.py", "src/v0204/tools/test_e2e/*.cjs"]
W10_DIR = ROOT / "src" / "v0204" / "fw" / "web"

# 옛 갱신 안내 명령 잔존 점검 대상(DS-13)
UPDATE_CMD_FILES = ["AGENTS.md", "update_graph.bat", "src/v0204/tools/README.md", ".agents/rules/*.md"]
UPDATE_CMD_RE = re.compile(r"graphify update \.(?:\s*;|\s+%\*|\s*$)", re.M)

BASE_QUERIES = [  # 앞 3종이 판정 대상(GRAPH_Q)
    "stack_hwm diag route",
    "rate limit 429 gemini",
    "W10_exactUri route prefix",
    "routeDiag",
    "BL-034",
]
PATH_PROBE = ("T-178", "routeDiag", "test_stack_hwm()")

FW_DIR = ROOT / "src" / "v0204" / "fw"
REPORT_MD = ROOT / "graphify-out" / "GRAPH_REPORT.md"
# 0204_019_37 DS-03/DS-05: 군집 이름 후보에서 뺄 범용 허브(라벨)
GENERIC_HUBS = {".log()", "log()", "millis()", "millis", "argparse", "Json_copyStr()", "Json_copyStr"}
JS_LIFECYCLE = {"constructor()", ".constructor()", "mount()", ".mount()", "unmount()", ".unmount()"}
ORPHAN_CATS = ["docref", "rationale", "ordinal_enum", "enum_member", "class_field", "struct_field", "method_decl",
               "js_lifecycle", "js_method", "external", "import", "other"]
INTENDED_LEAF = ("rationale", "js_lifecycle", "ordinal_enum")
NON_SYMBOL = ("rationale", "docref", "import", "external")
EN_TOKEN_RE = re.compile(r"\bEN_\w+\b")

FILE_EXTS = (".h", ".cpp", ".js", ".cjs", ".css", ".py", ".md", ".json", ".html", ".csv", ".bat", ".ini")
BACKTICK_RE = re.compile(r"`([^`\n]+)`")
HEADER_RE = re.compile(r"^(#{1,6})\s+\S")
FENCE_RE = re.compile(r"^\s*(```|~~~)")
TID_RE = re.compile(r"\bT-(\d+)(?:\s*~\s*T-(\d+))?")


# ── 공통 ────────────────────────────────────────────────────────────────────
def _out(name: str) -> Path:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    return OUT_DIR / name


def _load(path: Path = GRAPH_JSON) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _import(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)  # type: ignore[union-attr]
    return mod


def _rel(p: Path) -> str:
    return p.relative_to(ROOT).as_posix()


def _doc_targets() -> list[Path]:
    found: set[Path] = set()
    for pat in DOC_GLOBS:
        found.update(p for p in ROOT.glob(pat) if p.is_file())
    return sorted(p for p in found if not any(fnmatch(_rel(p), ex) for ex in DOC_EXCLUDES))


def _loc(n: dict) -> int:
    m = re.match(r"L(\d+)", str(n.get("source_location", "")))
    return int(m.group(1)) if m else 0


def _is_doc_node(n: dict) -> bool:
    """문서 섹션·문서 파일 노드(동기화 도구 출처)."""
    return n.get("_origin") == SYNC_ORIGIN and n.get("file_type") == "doc" and bool(n.get("source_file"))


def _is_section(n: dict) -> bool:
    return _is_doc_node(n) and not str(n.get("id", "")).startswith(("docf_", "item_"))


def _sync_supports(opt: str) -> bool:
    return opt in SYNC_TOOL.read_text(encoding="utf-8")


def run_sync(graph_path: Path, json_path: Path | None = None, extra_env: dict | None = None) -> tuple[int, str, float]:
    """graph_path 사본에 동기화 도구를 실행한다. (종료 코드, 출력, 소요 초)."""
    env_py = [sys.executable]
    if _sync_supports("--graph"):
        cmd = env_py + [str(SYNC_TOOL), "--graph", str(graph_path)]
        if json_path is not None and _sync_supports("--json"):
            cmd += ["--json", str(json_path)]
    else:  # P0 기준선: CLI 이전 도구는 모듈 상수를 바꿔 실행
        code = (
            "import importlib.util,sys;from pathlib import Path;"
            f"s=importlib.util.spec_from_file_location('gsd',{str(SYNC_TOOL)!r});m=importlib.util.module_from_spec(s);"
            f"s.loader.exec_module(m);m.GRAPH_JSON=Path({str(graph_path)!r});sys.exit(m.main())"
        )
        cmd = env_py + ["-c", code]
    t0 = time.perf_counter()
    cp = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace",
                        env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8", **(extra_env or {})})
    return cp.returncode, (cp.stdout or "") + (cp.stderr or ""), time.perf_counter() - t0


def _warn_count(output: str) -> int:
    return sum(1 for ln in output.splitlines() if "WARN" in ln)


def _drop_file(g: dict, fname: str) -> dict:
    drop = {n["id"] for n in g["nodes"]
            if n.get("_origin") != SYNC_ORIGIN and (Path(n.get("source_file", "")).name == fname or n.get("label") == fname)}
    g = dict(g)
    g["nodes"] = [n for n in g["nodes"] if n["id"] not in drop]
    g["links"] = [e for e in g["links"] if e["source"] not in drop and e["target"] not in drop]
    return g


def _bridge_sets(g: dict) -> dict[str, list[str]]:
    ids = {n["id"]: n for n in g["nodes"]}

    def name(i: str) -> str:
        n = ids.get(i, {})
        return Path(n.get("source_file", "")).name or n.get("label", i)

    bridge, adr = [], []
    for e in g["links"]:
        if e.get("_origin") != SYNC_ORIGIN:
            continue
        rel = e.get("relation")
        if rel in ("syncs_to", "calls_api", "mirrors_fsm"):
            bridge.append(f"{name(e['source'])} -{rel}-> {name(e['target'])}")
        elif str(e["target"]).startswith("hub_adr_"):
            adr.append(f"{name(e['source'])} -> {e['target']}")
    return {"bridge": sorted(set(bridge)), "adr": sorted(set(adr))}


# ── 지표 ────────────────────────────────────────────────────────────────────
def _uri_truth() -> dict[str, set[str]]:
    """URI → 라우트 파일(상수 이름 단어 경계 + URI 문자열 직접 사용)."""
    const_h = W10_DIR / "W10_Web_Const_0204.h"
    if not const_h.is_file():
        return {}
    txt = const_h.read_text(encoding="utf-8", errors="ignore")
    m = re.search(r'#define\s+HTTP_API_BASE\s+"([^"]+)"', txt)
    base = m.group(1) if m else "/api/v001"
    consts = {c: base + u for c, u in re.findall(
        r'constexpr\s+const\s+char\*\s+(HTTP_API_[A-Z0-9_]+)\s*=\s*HTTP_API_BASE\s*"([^"]+)"', txt)}
    truth: dict[str, set[str]] = defaultdict(set)
    for rp in sorted(W10_DIR.glob("W10_Web_Routes*.cpp")):
        rt = rp.read_text(encoding="utf-8", errors="ignore")
        for c, uri in consts.items():
            if re.search(rf"\b{re.escape(c)}\b", rt):
                truth[uri].add(rp.name)
        for uri in re.findall(r'"(/api/v001/[A-Za-z0-9_/\-]+)"', rt):
            truth[uri].add(rp.name)
    return truth


def m_boundary_tool() -> int:
    """동기화 도구의 URI→라우트 파일 매핑 중 실제(단어 경계·URI 직접 사용)와 다른 URI 수."""
    tool = _import(SYNC_TOOL, "gsd_probe")
    fn = getattr(tool, "_build_uri_to_route_files", None)
    if fn is None:
        return -1
    got, truth = fn(), _uri_truth()
    return sum(1 for u in set(got) | set(truth) if set(got.get(u, ())) != set(truth.get(u, ())))


def m_boundary_mismatch(g: dict) -> int:
    """문서·브리지 연결 중, URI를 실제로 쓰지 않는 라우트 파일로 간 연결 수."""
    truth = _uri_truth()
    ids = {n["id"]: n for n in g["nodes"]}
    bad = 0
    for e in g["links"]:
        if e.get("_origin") != SYNC_ORIGIN:
            continue
        tgt = Path(ids.get(e["target"], {}).get("source_file", "")).name
        if not tgt.startswith("W10_Web_Routes"):
            continue
        uris = re.findall(r"/api/v001/[A-Za-z0-9_/\-]+", str(e.get("context", "")))
        if uris and not any(tgt in truth.get(u, ()) for u in uris):
            bad += 1
    return bad


def _section_index(g: dict) -> dict[str, list[tuple[int, str]]]:
    idx: dict[str, list[tuple[int, str]]] = defaultdict(list)
    for n in g["nodes"]:
        if _is_section(n) and _loc(n) > 0:
            idx[n["source_file"]].append((_loc(n), n["id"]))
        elif _is_doc_node(n):  # 문서 파일 노드: 첫 제목 앞 줄의 소속
            idx[n["source_file"]].append((0, n["id"]))
    for v in idx.values():
        v.sort()
    return idx


def _enclosing(sections: list[tuple[int, str]], line: int) -> str | None:
    best = None
    for ln, nid in sections:
        if ln > line:
            break
        best = nid
    return best


def m_filename_refs(g: dict) -> tuple[int, int]:
    """문서 백틱 안 파일명 표기(섹션·파일명 쌍) 중 해당 파일 노드로 연결된 수 / 전체."""
    code_files: dict[str, set[str]] = defaultdict(set)  # basename → 노드 id들
    for n in g["nodes"]:
        if n.get("source_file") and (n.get("_origin") != SYNC_ORIGIN or str(n["id"]).startswith("docf_")):
            code_files[Path(n["source_file"]).name].add(n["id"])  # .md 표기는 문서 파일 노드도 인정
    out_edges: dict[str, set[str]] = defaultdict(set)
    for e in g["links"]:
        out_edges[e["source"]].add(e["target"])
    sec_idx = _section_index(g)
    pairs: set[tuple[str, str]] = set()
    for doc in _doc_targets():
        rel = _rel(doc)
        secs = sec_idx.get(rel, [])
        for i, line in enumerate(doc.read_text(encoding="utf-8", errors="ignore").splitlines(), start=1):
            for tok in BACKTICK_RE.findall(line):
                base = Path(tok.strip().split()[0].split("#")[0].rstrip(")")).name if tok.strip() else ""
                if base.endswith(FILE_EXTS) and base in code_files:
                    sec = _enclosing(secs, i) or f"{rel}#nosec"
                    pairs.add((sec, base))
    linked = sum(1 for sec, base in pairs if out_edges.get(sec, set()) & code_files[base])
    return linked, len(pairs)


def m_cppdef(g: dict) -> tuple[int, int]:
    """`.cpp` 클래스 밖 정의(탐지 규칙은 동기화 도구 find_cpp_defs와 공유) 중 그 위치에 노드가 있는 수 / 전체."""
    at: set[tuple[str, int]] = {(n.get("source_file", ""), _loc(n)) for n in g["nodes"]}
    defs = _import(SYNC_TOOL, "gsd_cpp").find_cpp_defs()
    return sum(1 for rel, line, _, _ in defs if (rel, line) in at), len(defs)


def m_tid_verifies(g: dict) -> tuple[int, int]:
    """T-ID를 docstring/주석에 적은 시험 함수 중 `verifies` 연결이 있는 수 / 전체."""
    funcs: list[tuple[str, str]] = []  # (source_file, label)
    for pat in TEST_GLOBS:
        for p in sorted(ROOT.glob(pat)):
            txt = p.read_text(encoding="utf-8", errors="ignore")
            if p.suffix == ".py":
                for m in re.finditer(r'^def (\w+)\([^)]*\)[^:]*:\s*\n\s+(?:"""|\'\'\')([^\n]*)', txt, re.M):
                    if TID_RE.search(m.group(2)):
                        funcs.append((_rel(p), f"{m.group(1)}()"))
    has_ver = {e["source"] for e in g["links"] if e.get("relation") == "verifies"}
    by_key = {(n.get("source_file", ""), n.get("label", "")): n["id"] for n in g["nodes"]}
    covered = sum(1 for k in funcs if by_key.get(k) in has_ver)
    return covered, len(funcs)


def m_anchor_mismatch(g: dict) -> tuple[int, int]:
    """`cites` 연결(링크) 중 대상 제목의 앵커가 표기 앵커와 다른 수 / 검사 수."""
    cites = [e for e in g["links"] if e.get("relation") == "cites" and e.get("_origin") == SYNC_ORIGIN
             and "#" in str(e.get("context", ""))]
    if not cites:
        return 0, 0
    anchor = _import(ANCHOR_TOOL, "enh_links").github_anchor
    ids = {n["id"]: n for n in g["nodes"]}
    bad = 0
    for e in cites:
        want = str(e["context"]).split("#", 1)[1]
        title = str(ids.get(e["target"], {}).get("label", ""))
        got = anchor(title)
        if want and got != want and re.sub(r"-\d+$", "", want) != got:  # 중복 제목 앵커(-1, -2)
            bad += 1
    return bad, len(cites)


def m_update_cmd_left() -> int:
    cnt = 0
    for pat in UPDATE_CMD_FILES:
        for p in sorted(ROOT.glob(pat)):
            cnt += len(UPDATE_CMD_RE.findall(p.read_text(encoding="utf-8", errors="ignore")))
    return cnt


def m_scale(g: dict) -> dict:
    code_now = sum(1 for n in g["nodes"] if n.get("_origin") != SYNC_ORIGIN and n.get("file_type") == "code")
    try:
        head = json.loads(subprocess.run(["git", "show", "HEAD:graphify-out/graph.json"], cwd=ROOT,
                                         capture_output=True, check=True).stdout.decode("utf-8"))
        code_head = sum(1 for n in head["nodes"] if n.get("_origin") != SYNC_ORIGIN and n.get("file_type") == "code")
    except (subprocess.CalledProcessError, ValueError, KeyError):
        code_head = None
    docs = sum(1 for n in g["nodes"] if _is_section(n))
    ratio = None if not code_head else round(code_now / code_head - 1, 4)
    return {"code_nodes": code_now, "code_nodes_head": code_head, "code_delta_ratio": ratio, "doc_nodes": docs}


def m_path_probe(graph: Path = GRAPH_JSON) -> dict:
    a, b, via = PATH_PROBE
    cp = subprocess.run(["graphify", "path", a, b, "--undirected", "--graph", str(graph)], cwd=ROOT,
                        capture_output=True, text=True, encoding="utf-8", errors="replace",
                        env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8"})
    txt = (cp.stdout or "") + (cp.stderr or "")
    m = re.search(r"Shortest path \((\d+) hops?\)", txt)
    return {"hops": int(m.group(1)) if m else None, "via_test": via in txt}


def m_id_lookup(graph: Path = GRAPH_JSON) -> dict:
    """REQ-04: `graphify explain "BL-034"`가 백로그의 그 행을 찾는지."""
    cp = subprocess.run(["graphify", "explain", "BL-034", "--graph", str(graph)], cwd=ROOT, capture_output=True,
                        text=True, encoding="utf-8", errors="replace",
                        env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8"})
    m = re.search(r"Source:\s+(\S+) L(\d+)", cp.stdout or "")
    return {"source": m.group(1) if m else None, "line": int(m.group(2)) if m else None}


# ── 0204_019_30 DS-10 §10.c ────────────────────────────────────────────────
def _sync_ids(path: Path) -> set[str]:
    return {n["id"] for n in _load(path)["nodes"]
            if n.get("_origin") == SYNC_ORIGIN and str(n.get("id", "")).startswith(("doc_", "item_"))}


def m_idstab(graph_path: Path) -> dict:
    """문서 맨 앞에 문단을 넣고 동기화해도 섹션·항목 노드 ID 집합이 같아야 한다."""
    a, b = _out("idstab_a.json"), _out("idstab_b.json")
    shutil.copyfile(graph_path, a)
    shutil.copyfile(graph_path, b)
    run_sync(a)
    run_sync(b, extra_env={"GSD_IDSTAB": "1"})
    x, y = _sync_ids(a), _sync_ids(b)
    return {"ids": len(x), "changed": len(x ^ y)}


def m_defines(g: dict) -> dict:
    flagged = {n["id"] for n in g["nodes"] if n.get("has_target_code")}
    with_def = {e["source"] for e in g["links"] if e.get("relation") == "defines"}
    return {"target_code_sections": len(flagged), "with_defines": len(flagged & with_def)}


def m_adr(g: dict) -> dict:
    ids = {n["id"]: n for n in g["nodes"]}
    adr_secs = {n["id"]: n for n in g["nodes"] if _is_section(n) and str(n.get("source_file", "")).endswith("ADR_0204.md")
                and re.match(r"ADR-\d+", str(n.get("label", "")))}
    hubs = [n["id"] for n in g["nodes"] if str(n.get("id", "")).startswith("hub_adr_")]
    linked = {e["target"] for e in g["links"] if e["target"] in hubs and e["source"] in adr_secs}
    return {"adr_sections": len(adr_secs), "hubs": len(hubs), "hubs_linked_from_adr_doc": len(linked)}


def m_tid_dup() -> dict:
    """T-ID가 둘 이상의 제목 절에서 정의되면 중복(정의 노드는 하나여야 함 — DS-10 §10.b)."""
    cnt: Counter = Counter()
    for p in _doc_targets():
        if not (p.name.startswith("TEST_PLAN") or p.name.startswith("TEST_MANUAL")):
            continue
        fence = False
        for ln in p.read_text(encoding="utf-8", errors="ignore").splitlines():
            if FENCE_RE.match(ln):
                fence = not fence
                continue
            m = None if fence else re.match(r"^#{1,6}\s+\**T-(\d+)([a-z]|-[A-Z]+)?(?![\w-])", ln)
            if m:
                cnt[f"T-{m.group(1)}{m.group(2) or ''}"] += 1
    dup = sorted(k for k, v in cnt.items() if v > 1)
    return {"heading_tids": len(cnt), "duplicated": len(dup), "examples": dup[:10]}


# ── 0204_019_37 DS-03: 고아·군집 이름·보고서 지표 ─────────────────────────────
def _fw_en_counts() -> Counter:
    """펌웨어 소스(.h·.cpp)에서 EN_ 토큰 출현 수. 한 번만 나오면 선언뿐인 순서 enum(ordinal_enum)."""
    cnt: Counter = Counter()
    for p in sorted(FW_DIR.rglob("*")):
        if p.suffix in (".h", ".cpp") and p.is_file():
            cnt.update(EN_TOKEN_RE.findall(p.read_text(encoding="utf-8", errors="ignore")))
    return cnt


def _adjacency(g: dict) -> dict[str, list[tuple[str, str, str]]]:
    """노드 ID → [(관계, 상대 ID, 'in'|'out')]."""
    adj: dict[str, list[tuple[str, str, str]]] = defaultdict(list)
    for e in g["links"]:
        rel = e.get("relation", "")
        adj[e["source"]].append((rel, e["target"], "out"))
        adj[e["target"]].append((rel, e["source"], "in"))
    return adj


def _orphan_category(n: dict, edges: list[tuple[str, str, str]], ids: dict, en_cnt: Counter) -> str:
    """설계 §5.3 분류 규칙 — 위에서부터 처음 맞는 하나."""
    label = str(n.get("label", ""))
    sf = str(n.get("source_file", "") or "")
    rels = {r for r, _o, _d in edges}
    if n.get("file_type") == "concept" and re.fullmatch(r"ADR-\d+", label):
        return "docref"
    if rels == {"rationale_for"}:
        return "rationale"
    if any(r == "case_of" and d == "in" for r, _o, d in edges):
        return "ordinal_enum" if en_cnt.get(label, 0) <= 1 else "enum_member"
    owners = [ids.get(o, {}) for r, o, d in edges if r == "defines" and d == "in"]
    if owners:
        return "class_field" if str(owners[0].get("label", "")).startswith("CL_") else "struct_field"
    if any(r == "method" and d == "in" for r, _o, d in edges) and sf.endswith(".h"):
        return "method_decl"
    if sf.endswith(".js") and label in JS_LIFECYCLE:
        return "js_lifecycle"
    if sf.endswith((".js", ".cjs")):
        return "js_method"
    if not sf:
        return "external"
    if rels and rels <= {"imports", "imports_from"}:
        return "import"
    return "other"


def m_orphans(g: dict) -> dict:
    """고아(차수 <= 1) 지표.

    total   : 전체 고아
    nonmd   : .md·문서 노드를 뺀 고아(분류 대상, by_category 합계)
    code    : nonmd 중 file_type = code (Phase 0 기준선 721과 같은 정의 — 목표치는 이 값)
    symbol  : nonmd − (머리 주석·docref·import·외부 타입)
    review  : code − 의도된 잎(JS 생명주기·순서 enum; 머리 주석은 code가 아님)
    """
    adj = _adjacency(g)
    ids = {n["id"]: n for n in g["nodes"]}
    en_cnt = _fw_en_counts()
    total = 0
    by_cat: Counter = Counter()
    code_cat: Counter = Counter()
    for n in g["nodes"]:
        edges = adj.get(n["id"], [])
        if len(edges) > 1:
            continue
        total += 1
        if _is_doc_node(n) or str(n.get("source_file", "")).endswith(".md"):
            continue
        cat = _orphan_category(n, edges, ids, en_cnt)
        by_cat[cat] += 1
        if n.get("file_type") == "code":
            code_cat[cat] += 1
    nonmd, code = sum(by_cat.values()), sum(code_cat.values())
    leaf = sum(code_cat[c] for c in INTENDED_LEAF)
    return {
        "total": total,
        "nonmd": nonmd,
        "code": code,
        "symbol": nonmd - sum(by_cat[c] for c in NON_SYMBOL),
        "by_category": {c: by_cat.get(c, 0) for c in ORPHAN_CATS},
        "code_by_category": {c: code_cat.get(c, 0) for c in ORPHAN_CATS},
        "intended_leaf": leaf,
        "review": code - leaf,
    }


def _community_members(g: dict) -> dict[int, list[dict]]:
    comms: dict[int, list[dict]] = defaultdict(list)
    for n in g["nodes"]:
        c = n.get("community")
        if c is not None and not _is_doc_node(n):
            comms[c].append(n)
    return comms


def _community_name(members: list[dict]) -> str:
    names = Counter(str(m.get("community_name", "")) for m in members)
    return sorted(names.items(), key=lambda kv: (-kv[1], kv[0]))[0][0] if names else ""


def _main_file(members: list[dict]) -> str:
    files = Counter(Path(str(m.get("source_file", ""))).name for m in members if m.get("source_file"))
    return sorted(files.items(), key=lambda kv: (-kv[1], kv[0]))[0][0] if files else ""


def m_community_names(g: dict) -> dict:
    """군집 이름 지표(BL-036). mismatch_main_file: 크기 5 이상 군집 중 이름이 가리키는 노드의 파일이 주 파일과 다름."""
    node_ids = {n["id"] for n in g["nodes"]}
    comms = _community_members(g)
    names = {c: _community_name(ms) for c, ms in comms.items()}
    name_cnt = Counter(names.values())
    mismatch = big = 0
    for c, ms in comms.items():
        if len(ms) < 5:
            continue
        big += 1
        nm, main = names[c], _main_file(ms)
        if nm == main:
            continue
        hit = [m for m in ms if m.get("label") == nm]
        if not hit or Path(str(hit[0].get("source_file", ""))).name != main:
            mismatch += 1
    return {
        "communities": len(comms),
        "size5_plus": big,
        "id_like": sum(1 for v in names.values() if v.startswith("src_v0204_") or v in node_ids),
        "generic": sum(1 for v in names.values() if v in GENERIC_HUBS),
        "duplicated": sum(1 for v, k in name_cnt.items() if k > 1),
        "mismatch_main_file": mismatch,
    }


def m_extra37(g: dict) -> dict:
    """빈 라벨·파일 노드 위치·소스 없는 노드 중복(DS-02·DS-08 판정용)."""
    ext = Counter(str(n.get("norm_label") or n.get("label", "")).lower() for n in g["nodes"]
                  if not n.get("source_file") and n.get("_origin") != SYNC_ORIGIN and n.get("file_type") == "code")
    file_nodes_not_l1 = 0
    for n in g["nodes"]:
        sf = str(n.get("source_file", "") or "")
        if sf.startswith("src/v0204/fw/") and str(n.get("label", "")) == Path(sf).name and n.get("source_location") != "L1":
            file_nodes_not_l1 += 1
    # 메서드 선언 고아 중 .cpp 정의가 정확히 하나인 것(연결됐어야 함). 인라인·생성자(정의 0)·오버로드(정의 2+)는 제외
    adj = _adjacency(g)
    ids = {n["id"]: n for n in g["nodes"]}
    cpp_text = "\n".join(p.read_text(encoding="utf-8", errors="ignore") for p in sorted(FW_DIR.rglob("*.cpp")))
    decl_single = 0
    for n in g["nodes"]:
        edges = adj.get(n["id"], [])
        owner = [ids.get(o, {}) for r, o, d in edges if r == "method" and d == "in"]
        if len(edges) <= 1 and owner and str(n.get("source_file", "")).endswith(".h"):
            q = f"{owner[0].get('label', '')}::{str(n.get('label', '')).lstrip('.').removesuffix('()')}"
            if len(re.findall(r"\b" + re.escape(q) + r"\s*\(", cpp_text)) == 1:
                decl_single += 1
    return {
        "decl_single_def_unlinked": decl_single,
        "empty_label": sum(1 for n in g["nodes"] if not str(n.get("label", "")).strip()),
        "file_nodes_not_l1": file_nodes_not_l1,
        "external_dup_labels": sum(1 for _k, v in ext.items() if v > 1),
    }


def m_report(g: dict, report: Path = REPORT_MD) -> dict:
    """GRAPH_REPORT.md 정합(DS-06): Summary 노드 수·엣지 수(노드 쌍 기준), 빈 라벨 표기(백틱 2개), 금지 갱신 명령 안내."""
    if not report.is_file():
        return {"exists": False}
    text = report.read_text(encoding="utf-8", errors="ignore")
    m = re.search(r"^- ([\d,]+) nodes · ([\d,]+) edges", text, re.M)
    nodes = int(m.group(1).replace(",", "")) if m else None
    edges = int(m.group(2).replace(",", "")) if m else None
    return {
        "exists": True,
        "nodes_match": nodes == len(g["nodes"]),
        # graphify 엣지 수 = 같은 노드 쌍의 링크(양방향·관계만 다른 것)를 하나로 센 값(비방향 단순 그래프)
        "edges_match": edges == len({frozenset((e["source"], e["target"])) for e in g["links"]}),
        "empty_label_marks": len(re.findall(r"(?<!`)``(?!`)", text)),
        "forbidden_update_cmd": len(re.findall(r"Run `graphify update \.`", text)),
    }


def compute_metrics(g: dict, graph_path: Path = GRAPH_JSON, sim_missing: str | None = None) -> dict:
    deg: Counter = Counter()
    out_ref: Counter = Counter()
    for e in g["links"]:
        deg[e["source"]] += 1
        deg[e["target"]] += 1
    docs = [n for n in g["nodes"] if _is_section(n)]
    ids = {n["id"]: n for n in g["nodes"]}
    code_ref = sum(1 for e in g["links"]
                   if e.get("relation") in ("references", "defines") and _is_doc_node(ids.get(e["source"], {}))
                   and ids.get(e["target"], {}).get("_origin") != SYNC_ORIGIN)
    excluded = sum(1 for n in g["nodes"] if n.get("_origin") == SYNC_ORIGIN and n.get("source_file")
                   and any(fnmatch(n["source_file"], ex) for ex in DOC_EXCLUDES))
    fn_linked, fn_total = m_filename_refs(g)
    cd_cov, cd_total = m_cppdef(g)
    tv_cov, tv_total = m_tid_verifies(g)
    an_bad, an_total = m_anchor_mismatch(g)

    tmp = _out("metrics_graph.json")
    shutil.copyfile(graph_path, tmp)
    rep_json = _out("metrics_sync_report.json")
    rep_json.unlink(missing_ok=True)
    rc, out, sec = run_sync(tmp, rep_json)
    sync_rep = json.loads(rep_json.read_text(encoding="utf-8")) if rep_json.is_file() else {}
    hdr = sync_rep.get("headers", {"refs": 0, "resolved": 0, "files_with_field": 0})
    sim = None
    if sim_missing:
        tmp2 = _out("metrics_graph_sim.json")
        tmp2.write_text(json.dumps(_drop_file(g, sim_missing), ensure_ascii=False), encoding="utf-8")
        rc2, out2, _ = run_sync(tmp2)
        sim = {"file": sim_missing, "exit": rc2, "warnings": _warn_count(out2)}
    return {
        "graph_nodes": len(g["nodes"]),
        "graph_links": len(g["links"]),
        "doc_sections": len(docs),
        "doc_sections_isolated": sum(1 for n in docs if deg[n["id"]] == 0),
        "excluded_origin_nodes": excluded,
        "boundary_mismatch": m_boundary_tool(),
        "boundary_edge_mismatch": m_boundary_mismatch(g),
        "filename_refs": {"linked": fn_linked, "total": fn_total,
                          "ratio": round(fn_linked / fn_total, 4) if fn_total else None},
        "backtick_code_refs": code_ref,
        "anchor_mismatch": {"bad": an_bad, "checked": an_total},
        "cppdef": {"covered": cd_cov, "total": cd_total, "ratio": round(cd_cov / cd_total, 4) if cd_total else None},
        "tid_verifies": {"covered": tv_cov, "total": tv_total},
        "sync_run": {"exit": rc, "seconds": round(sec, 2), "warnings": _warn_count(out)},
        "simulate_missing": sim,
        "scale": m_scale(g),
        "update_cmd_left": m_update_cmd_left(),
        "path_probe": m_path_probe(graph_path),
        "id_lookup": m_id_lookup(graph_path),
        "idstab": m_idstab(graph_path),
        "defines": m_defines(g),
        "documented_in": {"files_with_field": hdr.get("files_with_field", 0), "refs": hdr.get("refs", 0),
                          "resolved": hdr.get("resolved", 0)},
        "adr": m_adr(g),
        "tid_dup": m_tid_dup(),
        "orphans": m_orphans(g),
        "community_names": m_community_names(g),
        "extra37": m_extra37(g),
        "report": m_report(g),
        "cppdef_overload_skipped": len(sync_rep.get("cppdef", {}).get("overload_skipped", [])),
    }


# GRAPH_CHK 단계별 기준(0204_019_30 계획서 §1) — (설명, 적용 시작 단계, 판정 함수).
# 0204_019_26 기준(P1~P4로 적혀 있던 것)은 모두 완료된 회귀 기준이므로 P1부터 적용한다(judge에서 처리).
STAGES = ["P0", "P1", "P2", "P3", "P4", "P5", "P6", "P7"]
CRITERIA = [
    ("제외 경로 출처 노드 0", "P1", lambda m: m["excluded_origin_nodes"] == 0),
    ("상수 단어 경계 불일치 0(도구 매핑·그래프 연결)", "P1",
     lambda m: m["boundary_mismatch"] == 0 and m["boundary_edge_mismatch"] == 0),
    ("파일명 참조 연결 >= 95%", "P1", lambda m: (m["filename_refs"]["ratio"] or 0) >= 0.95),
    ("정상 실행 경고 0", "P1", lambda m: m["sync_run"]["exit"] == 0 and m["sync_run"]["warnings"] == 0),
    ("--simulate-missing 경고 1", "P1", lambda m: m["simulate_missing"] is None or m["simulate_missing"]["warnings"] == 1),
    ("동기화 실행 <= 3초", "P1", lambda m: m["sync_run"]["seconds"] <= 3.0),
    ("규모: 코드 노드 +-10%, 문서 노드 > 0", "P1",
     lambda m: m["scale"]["doc_nodes"] > 0 and (m["scale"]["code_delta_ratio"] is None or abs(m["scale"]["code_delta_ratio"]) <= 0.10)),
    ("옛 갱신 안내 명령 잔존 0", "P1", lambda m: m["update_cmd_left"] == 0),
    ("연결 0개 문서 섹션 0", "P2", lambda m: m["doc_sections_isolated"] == 0),
    ("백틱 코드 참조 연결 >= 900", "P2", lambda m: m["backtick_code_refs"] >= 900),
    ("앵커 규칙 불일치 0", "P2", lambda m: m["anchor_mismatch"]["bad"] == 0),
    ("explain BL-034 -> 백로그 행", "P2", lambda m: str(m["id_lookup"]["source"]).endswith("0204_impl_backlog_01.md")),
    ("cppdef 대응률 >= 90%", "P3", lambda m: (m["cppdef"]["ratio"] or 0) >= 0.90),
    ("T-ID 시험 함수 verifies 100%", "P4",
     lambda m: m["tid_verifies"]["total"] > 0 and m["tid_verifies"]["covered"] == m["tid_verifies"]["total"]),
    ("path T-178->routeDiag <= 3단계, 시험 함수 경유", "P4",
     lambda m: (m["path_probe"]["hops"] or 99) <= 3 and m["path_probe"]["via_test"]),
]
CRITERIA_30 = [
    ("[30] 섹션 ID 안정성(문서 앞 문단 추가 후 변경 0)", "P1", lambda m: m["idstab"]["changed"] == 0 and m["idstab"]["ids"] > 0),
    ("[30] 대상 코드 줄이 있는 절 100% defines", "P3",
     lambda m: m["defines"]["target_code_sections"] > 0 and m["defines"]["with_defines"] == m["defines"]["target_code_sections"]),
    ("[30] ADR 문서 ADR 절 >= 10, 허브 전부 ADR 절과 연결", "P3",
     lambda m: m["adr"]["adr_sections"] >= 10 and m["adr"]["hubs_linked_from_adr_doc"] == m["adr"]["hubs"]),
    ("[30] 머리 주석 관련 문서 해석 100%", "P5",
     lambda m: m["documented_in"]["refs"] > 0 and m["documented_in"]["resolved"] == m["documented_in"]["refs"]),
    ("[30] T-ID 정의 중복 0", "P7", lambda m: m["tid_dup"]["duplicated"] == 0),
]


def judge(m: dict, stage: str) -> list[tuple[str, bool]]:
    upto = STAGES.index(stage)
    base = [(desc, bool(fn(m))) for desc, _st, fn in CRITERIA] if upto >= 1 else []
    return base + [(desc, bool(fn(m))) for desc, st, fn in CRITERIA_30 if STAGES.index(st) <= upto]


# 0204_019_37 단계별 기준(prd _04 §5.3 CRITERIA_37 · 계획서 0204_019_38 단계 P0~P6)
STAGES_37 = ["P0", "P1", "P2", "P3", "P4", "P5", "P6"]


def _oc(m: dict, cat: str) -> int:
    return m["orphans"]["by_category"][cat]


CRITERIA_37 = [
    ("[37] 고아 분류 합계 = 비문서 고아(nonmd) · 코드 분류 합계 = 코드 고아", "P0",
     lambda m: sum(m["orphans"]["by_category"].values()) == m["orphans"]["nonmd"]
     and sum(m["orphans"]["code_by_category"].values()) == m["orphans"]["code"]),
    ("[37] 빈 라벨 노드 0", "P0", lambda m: m["extra37"]["empty_label"] == 0),
    ("[37] ADR docref 고아 0 · 허브 3 · 허브 전부 ADR 절과 연결", "P1",
     lambda m: _oc(m, "docref") == 0 and m["adr"]["hubs"] == 3 and m["adr"]["hubs_linked_from_adr_doc"] == 3),
    ("[37] .cpp 정의가 하나뿐인 메서드 선언의 미연결 0(인라인·생성자·오버로드 제외)", "P1",
     lambda m: m["extra37"]["decl_single_def_unlinked"] == 0),
    ("[37] 군집 이름 ID형 0 · 중복 0 · 범용 허브 0", "P2",
     lambda m: m["community_names"]["id_like"] == 0 and m["community_names"]["duplicated"] == 0
     and m["community_names"]["generic"] == 0),
    ("[37] 소스 없는 노드 라벨 중복 0", "P2", lambda m: m["extra37"]["external_dup_labels"] == 0),
    ("[37] 펌웨어 파일 노드 위치 L1(익명 enum 합침 해소)", "P3", lambda m: m["extra37"]["file_nodes_not_l1"] == 0),
    ("[37] 열거자 고아 <= 30 (DEC-019-37-17 ①: 클래스 필드 기준 없음)", "P4",
     lambda m: _oc(m, "enum_member") <= 30),
    ("[37] 보고서 수치 = graph.json · 빈 라벨 표기 0 · 금지 명령 안내 0", "P5",
     lambda m: m["report"].get("exists") and m["report"]["nodes_match"] and m["report"]["edges_match"]
     and m["report"]["empty_label_marks"] == 0 and m["report"]["forbidden_update_cmd"] == 0),
    ("[37] 코드 고아 <= 510 (DEC-019-37-17 ①)", "P6", lambda m: m["orphans"]["code"] <= 510),
]


def judge37(m: dict, stage: str) -> list[tuple[str, bool]]:
    upto = STAGES_37.index(stage)
    return [(desc, bool(fn(m))) for desc, st, fn in CRITERIA_37 if STAGES_37.index(st) <= upto]


def _print_orphan_delta(base: dict, now: dict) -> None:
    """저장된 기준 대비 고아 분류 증감표(판정 없음)."""
    b, n = base.get("orphans"), now.get("orphans")
    if not b or not n:
        return
    print(f"[graph_check] 고아 증감: 전체 {b['total']}->{n['total']} · 비문서 {b['nonmd']}->{n['nonmd']} · "
          f"코드 {b['code']}->{n['code']} · 검토 대상 {b['review']}->{n['review']}")
    for c in ORPHAN_CATS:
        x, y = b["by_category"].get(c, 0), n["by_category"].get(c, 0)
        if x != y:
            print(f"  {c}: {x}->{y} ({y - x:+d})")


# ── 하위 명령 ───────────────────────────────────────────────────────────────
def cmd_metrics(a) -> int:
    g = _load(a.graph)
    m = compute_metrics(g, a.graph, a.simulate_missing)
    print(json.dumps(m, ensure_ascii=False, indent=2))
    if a.json:
        Path(a.json).write_text(json.dumps(m, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")
    rc = 0
    if a.save:
        _out(f"metrics_{a.save}.json").write_text(json.dumps(m, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")
        _out(f"links_{a.save}.json").write_text(json.dumps(_bridge_sets(g), ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[graph_check] 저장: {_rel(OUT_DIR)}/metrics_{a.save}.json, links_{a.save}.json")
    if a.compare:
        mpath = _out(f"metrics_{a.compare}.json")
        if mpath.is_file():
            _print_orphan_delta(json.loads(mpath.read_text(encoding="utf-8")), m)
        base = json.loads(_out(f"links_{a.compare}.json").read_text(encoding="utf-8"))
        now = _bridge_sets(g)
        for k in ("bridge", "adr"):
            gone, new = sorted(set(base[k]) - set(now[k])), sorted(set(now[k]) - set(base[k]))
            print(f"[graph_check] {k} 링크: 기준 {len(base[k])} / 현재 {len(now[k])} / 사라짐 {len(gone)} / 추가 {len(new)}")
            for x in gone:
                print(f"  - {x}")
            for x in new:
                print(f"  + {x}")
    if a.stage:
        for desc, ok in judge(m, a.stage):
            print(f"[{'PASS' if ok else 'FAIL'}] {desc}")
            rc |= 0 if ok else 1
        print(f"[graph_check] {a.stage} 판정: {'통과' if rc == 0 else '실패'}")
    if a.stage37:
        rc37 = 0
        for desc, ok in judge37(m, a.stage37):
            print(f"[{'PASS' if ok else 'FAIL'}] {desc}")
            rc37 |= 0 if ok else 1
        print(f"[graph_check] [37] {a.stage37} 판정: {'통과' if rc37 == 0 else '실패'}")
        rc |= rc37
    return rc


def cmd_det(a) -> int:
    g = _load(a.graph)
    if a.simulate_missing:
        g = _drop_file(g, a.simulate_missing)
    hook = _import(HOOK_TOOL, "gfy_hook")
    p1, p2 = _out("det_a.json"), _out("det_b.json")
    p1.write_text(json.dumps(g, ensure_ascii=False), encoding="utf-8")
    rev = dict(g, nodes=list(reversed(g["nodes"])), links=list(reversed(g["links"])))
    p2.write_text(json.dumps(rev, ensure_ascii=False), encoding="utf-8")
    j1, j2 = _out("det_a_report.json"), _out("det_b_report.json")
    for j in (j1, j2):
        j.unlink(missing_ok=True)
    r1, o1, _ = run_sync(p1, j1)
    r2, o2, _ = run_sync(p2, j2)
    if r1 or r2:
        print(o1, o2, sep="\n")
        print("[graph_check] det: 동기화 실행 실패")
        return 2
    g1, g2 = _load(p1), _load(p2)
    same_graph = hook._graph_key(g1) == hook._graph_key(g2)
    # _graph_key는 community·community_name을 무시하므로 군집 이름 표를 따로 비교(0204_019_37 영향도 §6.2)
    names1 = sorted((n["id"], str(n.get("community_name", ""))) for n in g1["nodes"])
    names2 = sorted((n["id"], str(n.get("community_name", ""))) for n in g2["nodes"])
    same_names = names1 == names2
    if not same_names:
        print(f"[graph_check] det: 군집 이름 다름 {sum(1 for x, y in zip(names1, names2) if x != y)}건")
    same_graph = same_graph and same_names
    same_rep = (not j1.exists() and not j2.exists()) or (
        j1.exists() and j2.exists() and j1.read_bytes() == j2.read_bytes())
    print(f"[graph_check] det: 그래프 {'동일' if same_graph else '다름'} / 보고 "
          f"{'동일' if same_rep else '다름'}{'' if j1.exists() else '(보고 기능 없음)'}")
    return 0 if same_graph and same_rep else 1


def _run_query(q: str, graph: Path) -> dict:
    cp = subprocess.run(["graphify", "query", q, "--graph", str(graph)], cwd=ROOT, capture_output=True, text=True,
                        encoding="utf-8", errors="replace", env={**__import__("os").environ, "PYTHONIOENCODING": "utf-8"})
    txt = cp.stdout or ""
    start = re.search(r"Start: (\[.*?\]) \|", txt)
    found = re.search(r"\| (\d+) nodes found", txt)
    shown = re.search(r"showing (\d+) of (\d+) nodes", txt)
    n_found = int(found.group(1)) if found else None
    return {
        "query": q,
        "start": json.loads(start.group(1).replace("'", '"')) if start else None,
        "found": n_found,
        "shown": int(shown.group(1)) if shown else n_found,
    }


def cmd_queries(a) -> int:
    res = [_run_query(q, a.graph) for q in BASE_QUERIES]
    for r in res:
        print(f"[graph_check] {r['query']!r}: start={r['start']} shown/found={r['shown']}/{r['found']}")
    if a.save:
        _out(f"queries_{a.save}.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[graph_check] 저장: {_rel(OUT_DIR)}/queries_{a.save}.json")
    rc = 0
    if a.compare:
        base = {r["query"]: r for r in json.loads(_out(f"queries_{a.compare}.json").read_text(encoding="utf-8"))}
        for i, r in enumerate(res):
            b = base.get(r["query"])
            if not b:
                continue
            same = b["start"] == r["start"]
            tag = "유지" if same else "변경(검토 필요)"
            print(f"  {r['query']!r}: 시작 노드 {tag}; 발견 {b['found']}->{r['found']}, 표시 {b['shown']}->{r['shown']}")
            if i < 3 and not same:
                rc = 1
    return rc


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--graph", type=Path, default=GRAPH_JSON, help="점검할 graph.json (기본: graphify-out/graph.json)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    pm = sub.add_parser("metrics")
    pm.add_argument("--stage", choices=STAGES)
    pm.add_argument("--stage37", choices=STAGES_37, help="0204_019_37 CRITERIA_37 단계 판정(--stage와 함께 가능)")
    pm.add_argument("--save")
    pm.add_argument("--compare")
    pm.add_argument("--simulate-missing")
    pm.add_argument("--json")
    pd = sub.add_parser("det")
    pd.add_argument("--simulate-missing")
    pq = sub.add_parser("queries")
    g = pq.add_mutually_exclusive_group()
    g.add_argument("--save")
    g.add_argument("--compare")
    a = ap.parse_args(argv)
    if not a.graph.is_file():
        print(f"[graph_check] graph.json 없음: {a.graph}")
        return 2
    return {"metrics": cmd_metrics, "det": cmd_det, "queries": cmd_queries}[a.cmd](a)


if __name__ == "__main__":
    raise SystemExit(main())
