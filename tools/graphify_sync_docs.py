#!/usr/bin/env python3
"""로컬 마크다운 문서(.md) 섹션, 빈 라벨 보정, FE↔BE 매핑 브리지 엣지를 graphify-out/graph.json에 증분 동기화.

- `graphify update . --force`는 코드 AST만 만든다. 이 도구는 계약 문서·AGENTS.md·README.md 섹션과
  FE↔BE 상수/API/FSM 매핑 엣지를 API 비용 없이 로컬 파싱으로 보강한다.
- 빈 라벨("") 노드(예: typedef enum : uint8_t 익명 별칭)는 파일명으로 보정한다.
- 기존 `_origin == "local_md_sync"` 노드/링크를 지우고 다시 만들므로 멱등이다.
- 그래프 갱신은 `python tools/graphify_hook.py run`(재생성 → 본 도구 → 부수 변경 복원)으로 한다.

사용법:
  python tools/graphify_sync_docs.py [--graph PATH] [--report] [--json PATH]
  종료 코드는 항상 0이다(그래프 파일이 없으면 SKIP). 연결 대상이 없으면 WARN 줄을 남기고 계속한다.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import time
from fnmatch import fnmatch
from pathlib import Path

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
MAX_HEADING = 3  # P2에서 5로 확장(DS-02)

W10_DIR = ROOT / "src" / "v0204" / "fw" / "web"
FE_JS_DIR = ROOT / "src" / "v0204" / "fe" / "src" / "html_v0204" / "js"

HEADER_RE = re.compile(rf"^(#{{1,{MAX_HEADING}}})\s+(.+?)\s*$")
SEPARATOR_RE = re.compile(r"^[\-—=_\s]+$")
TOKEN_RE = re.compile(r"`([A-Za-z0-9_.:/\-]+)`")
SPAN_RE = re.compile(r"`([^`\n]+)`")
SPAN_SPLIT_RE = re.compile(r"[\s,]+")
FILE_EXTS = (".h", ".cpp", ".c", ".js", ".cjs", ".mjs", ".css", ".py", ".json", ".html", ".csv", ".bat", ".ini", ".md")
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


def _node_id(kind: str, rel_path: str, line_no: int) -> str:
    """새 노드 ID의 유일한 생성 지점. kind ∈ doc·docf·cppdef (0204_019_30 REQ-08은 여기만 바꾼다)."""
    slug = re.sub(r"[^a-z0-9]+", "_", rel_path.lower()).strip("_")
    return f"{kind}_{slug}_l{line_no}" if line_no else f"{kind}_{slug}"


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
    for pat in OPS_DOCS:
        if not sorted(ROOT.glob(pat)):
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


def _build_label_map(nodes: list[dict]) -> dict[str, str]:
    """라벨 → 노드 ID (유일 일치만). 같은 라벨이 .h/.cpp 한 쌍뿐이면 .cpp(정의)를 고른다.

    파일명(basename)은 넣지 않는다 - 파일명 표기는 _build_file_node_map으로 따로 해석한다(BL-037).
    """
    by_label: dict[str, set[str]] = {}
    id_to_file: dict[str, str] = {}
    for n in nodes:
        id_to_file[n["id"]] = n.get("source_file", "")
        lbl = n.get("label", "")
        if lbl:
            by_label.setdefault(lbl, set()).add(n["id"])
    out: dict[str, str] = {}
    for k, v in sorted(by_label.items()):
        if len(v) == 1:
            out[k] = next(iter(v))
        elif len(v) == 2:
            pair = sorted((nid, Path(id_to_file.get(nid, ""))) for nid in v)
            a, b = pair[0][1], pair[1][1]
            if a.stem and a.stem == b.stem and {a.suffix, b.suffix} == {".h", ".cpp"}:
                out[k] = next(nid for nid, p in pair if p.suffix == ".cpp")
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


# ── 문서 섹션 ───────────────────────────────────────────────────────────────
def _file_tokens(line: str) -> list[str]:
    """백틱 span 안의 파일명 표기(경로 포함, 쉼표·공백 구분) → basename 목록."""
    out: list[str] = []
    for span in SPAN_RE.findall(line):
        for part in SPAN_SPLIT_RE.split(span.strip()):
            part = part.split("#", 1)[0].strip("()[]:;'\"")
            base = part.rsplit("/", 1)[-1]
            if base.endswith(FILE_EXTS) and "." in base[:-1]:
                out.append(base)
    return out


def sync_doc_sections(docs: list[Path], nodes: list[dict], links: list[dict], label_to_id: dict[str, str],
                      file_to_id: dict[str, str], uri_to_route_nodes: dict[str, list[str]], stats: dict) -> None:
    for doc_path in docs:
        rel = _rel(doc_path)
        cur: list[str | None] = [None]  # 현재 섹션 노드 ID
        seen_edges: set[tuple[str, str]] = set()

        def ref(target_id: str | None, context: str, idx: int) -> None:
            sec = cur[0]
            if not target_id or not sec or (sec, target_id) in seen_edges:
                return
            seen_edges.add((sec, target_id))
            links.append(_link(sec, target_id, "references", context, rel, loc=idx))
            stats["ref"] += 1

        for idx, line in enumerate(_read(doc_path).splitlines(), start=1):
            m = HEADER_RE.match(line)
            if m:
                title = m.group(2).strip()
                if not title or SEPARATOR_RE.match(title):
                    continue
                cur[0] = _node_id("doc", rel, idx)
                nodes.append({
                    "id": cur[0],
                    "label": title,
                    "_origin": SYNC_ORIGIN,
                    "community_name": doc_path.name,
                    "file_type": "doc",
                    "norm_label": _norm(title),
                    "source_file": rel,
                    "source_location": f"L{idx}",
                })
                stats["sections"] += 1
                # 제목 줄의 표기도 그 섹션의 참조로 해석한다(아래로 계속)
            if not cur[0]:
                continue

            # 해석 1: 파일명 표기 → 파일 노드 (BL-037 ⓐ)
            for base in _file_tokens(line):
                ref(file_to_id.get(base), "doc_reference", idx)
            # 해석 5: 일반 심볼 (P2에서 DS-08 해석기로 대체)
            for tok in TOKEN_RE.findall(line):
                clean = tok.rstrip("()")
                ref(label_to_id.get(tok) or label_to_id.get(clean) or label_to_id.get(f"{clean}()"), "doc_reference", idx)
            # 해석 6: /api/v001/* 경로 -> BE 라우트 파일
            for api_uri in DOC_API_RE.findall(line):
                for rnode in uri_to_route_nodes.get(api_uri, ()):
                    ref(rnode, api_uri, idx)
        stats["docs"] += 1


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
                adr_sources.setdefault(f"ADR-{int(m_adr.group(1)):04d}", set()).add(f_id)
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


# ── 실행 ────────────────────────────────────────────────────────────────────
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

    docs = collect_docs(warn)
    label_to_id = _build_label_map(nodes)
    file_to_id = _build_file_node_map(nodes)
    uri_to_route_files = _build_uri_to_route_files(warn)
    uri_to_route_nodes = {uri: sorted({file_to_id[f] for f in files if f in file_to_id})
                          for uri, files in sorted(uri_to_route_files.items())}

    stats = {"docs": 0, "sections": 0, "ref": 0, "cites": 0, "contains": 0, "cppdef": 0, "cppdef_skip": 0, "tests": 0}
    sync_doc_sections(docs, nodes, links, label_to_id, file_to_id, uri_to_route_nodes, stats)
    stats["bridges"] = sync_fe_be_bridges(file_to_id, uri_to_route_files, links, warn)
    stats["adr_hubs"], stats["adr_links"] = sync_adr_hubs(nodes, links, file_to_id)
    stats["fixed_labels"] = fixed_labels

    data["nodes"] = nodes
    data["links"] = links
    graph_path.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    stats["seconds"] = round(time.perf_counter() - t0, 2)
    stats["warnings"] = [{"code": c, "msg": m} for c, m in warn.items]
    return stats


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
    s = run(a.graph)
    for w in s["warnings"]:
        print(f"[sync_docs] WARN: {w['code']} {w['msg']}")
    links_total = s["ref"] + s["cites"] + s["contains"]
    print(
        f"[sync_docs] 완료: docs {s['docs']}(sections {s['sections']}) · links {links_total}"
        f"(ref {s['ref']}/cites {s['cites']}/contains {s['contains']}) · cppdef {s['cppdef']}(skip {s['cppdef_skip']})"
        f" · tests {s['tests']} · bridges {s['bridges']} · ADR {s['adr_hubs']}({s['adr_links']})"
        f" · labels {s['fixed_labels']} · warn {len(s['warnings'])} · t={s['seconds']:.2f}s"
    )
    report = {"schema": 1, "totals": {k: v for k, v in s.items() if k not in ("seconds", "warnings")},
              "warnings": s["warnings"]}
    if a.report or a.json:
        for k, v in sorted(report["totals"].items()):
            print(f"  {k:<14} {v}")
    if a.json:
        a.json.parent.mkdir(parents=True, exist_ok=True)
        a.json.write_text(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True), encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
