#!/usr/bin/env python3
"""로컬 마크다운 문서(.md) 섹션, 빈 라벨 보정, FE↔BE 매핑 브리지 엣지를 graphify-out/graph.json에 증분 동기화.

- `graphify update .`는 코드 AST-only이므로, 계약 문서(docs/contracts/*.md),
  AGENTS.md, README.md, 그리고 FE↔BE 상수/API/FSM 매핑 엣지를 API 비용 없이 로컬 파싱으로 보강한다.
- 빈 라벨("") 노드(예: typedef enum : uint8_t 익명 별칭)는 파일명으로 보정한다(P2).
- 기존 `_origin == "local_md_sync"` 노드/링크를 교체하므로 멱등성이 보장된다.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
GRAPH_JSON = ROOT / "graphify-out" / "graph.json"

TARGET_DOCS: list[Path] = [
    ROOT / "AGENTS.md",
    ROOT / "README.md",
    *sorted((ROOT / "src" / "v0204" / "docs" / "contracts").glob("*.md")),
]

HEADER_RE = re.compile(r"^(#{1,3})\s+(.+?)\s*$")
SEPARATOR_RE = re.compile(r"^[\-—=_\s]+$")
TOKEN_RE = re.compile(r"`([A-Za-z0-9_.:/\-]+)`")
ADR_CODE_RE = re.compile(r"^ADR-(\d{1,4})$")
ADR_DOC_RE = re.compile(r"\bADR-(\d{1,4})\b")
DOC_API_RE = re.compile(r"/api/v001/[A-Za-z0-9_/\-]+")


def _norm(s: str) -> str:
    return re.sub(r"\s+", " ", s.strip()).lower()


def _safe_id(rel_path: str, line_no: int) -> str:
    slug = re.sub(r"[^a-z0-9]+", "_", rel_path.lower()).strip("_")
    return f"doc_{slug}_l{line_no}"


def _build_file_node_map(nodes: list[dict]) -> dict[str, str]:
    """파일명(basename) → 대표 그래프 노드 ID 매핑 (결정적 선택)."""
    by_name: dict[str, list[dict]] = {}
    for n in nodes:
        if n.get("_origin") == "local_md_sync":
            continue
        sf = n.get("source_file", "")
        if not sf:
            continue
        by_name.setdefault(Path(sf).name, []).append(n)

    out: dict[str, str] = {}
    for fname, items in by_name.items():
        exact = [x for x in items if x.get("label") == fname]
        chosen = min(exact or items, key=lambda x: x["id"])
        out[fname] = chosen["id"]
    return out


def _build_uri_to_route_files() -> dict[str, set[str]]:
    """W10_Web_Const_0204.h + W10_Web_Routes*.cpp → {URI: {라우트 파일명, ...}}."""
    uri_to_files: dict[str, set[str]] = {}
    w10_const_path = ROOT / "src" / "v0204" / "fw" / "web" / "W10_Web_Const_0204.h"
    if not w10_const_path.is_file():
        return uri_to_files

    w10_txt = w10_const_path.read_text(encoding="utf-8", errors="ignore")
    base_m = re.search(r'#define\s+HTTP_API_BASE\s+"([^"]+)"', w10_txt)
    api_base = base_m.group(1) if base_m else "/api/v001"
    be_const_uri: dict[str, str] = {}
    for m in re.finditer(r'constexpr\s+const\s+char\*\s+(HTTP_API_[A-Z0-9_]+)\s*=\s*HTTP_API_BASE\s*"([^"]+)"', w10_txt):
        be_const_uri[m.group(1)] = api_base + m.group(2)

    for rpath in sorted((ROOT / "src" / "v0204" / "fw" / "web").glob("W10_Web_Routes*.cpp")):
        rtxt = rpath.read_text(encoding="utf-8", errors="ignore")
        for cname, uri in be_const_uri.items():
            if cname in rtxt:
                uri_to_files.setdefault(uri, set()).add(rpath.name)
        for uri in re.findall(r'"(/api/v001/[A-Za-z0-9_/\-]+)"', rtxt):
            uri_to_files.setdefault(uri, set()).add(rpath.name)
    return uri_to_files


def _sync_fe_be_bridges(
    file_to_id: dict[str, str],
    uri_to_route_files: dict[str, set[str]],
    links: list[dict],
) -> int:
    """FE ↔ BE 상수·API·FSM 매핑 브리지 엣지 생성."""
    added = 0
    seen: set[tuple[str, str, str]] = set()

    def add_edge(src_id: str | None, dst_id: str | None, relation: str, context: str, source_file: str) -> None:
        nonlocal added
        if not src_id or not dst_id or src_id == dst_id:
            return
        key = (src_id, dst_id, relation)
        if key in seen:
            return
        seen.add(key)
        links.append({
            "source": src_id,
            "target": dst_id,
            "relation": relation,
            "_origin": "local_md_sync",
            "confidence": "EXTRACTED",
            "confidence_score": 0.95,
            "context": context,
            "source_file": source_file,
            "weight": 1.0,
        })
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
    fe_js_dir = ROOT / "src" / "v0204" / "fe" / "src" / "html_v0204" / "js"
    if const_js_id and fe_js_dir.is_dir():
        for js_path in sorted(fe_js_dir.rglob("*.js")):
            if js_path.name in ("000.const.js", "998.offline_data_0204.js"):
                continue
            txt = js_path.read_text(encoding="utf-8", errors="ignore")
            if "SNW.C." in txt:
                add_edge(const_js_id, file_to_id.get(js_path.name), "syncs_to", "SNW.C.*", js_path.relative_to(ROOT).as_posix())

    # 4. API 경로 SSOT: W10_Web_Const_0204.h <-> 010.config.js <-> 040.api.js <-> W10_Web_Routes_*.cpp
    cfg_js_path = fe_js_dir / "core" / "010.config.js"
    api_js_path = fe_js_dir / "core" / "040.api.js"

    if uri_to_route_files and cfg_js_path.is_file():
        cfg_txt = cfg_js_path.read_text(encoding="utf-8", errors="ignore")
        fe_key_uri = dict(re.findall(r"^\s*([A-Za-z0-9_]+)\s*:\s*'(/api/v001/[A-Za-z0-9_/\-]+)'", cfg_txt, re.M))
        shared_uris = sorted(set(fe_key_uri.values()) & set(uri_to_route_files.keys()))
        if shared_uris:
            add_edge(w10_const_id, cfg_js_id, "syncs_to", f"API_PATHS({len(shared_uris)})", "src/v0204/tools/validate_contracts.py")

        if api_js_path.is_file() and api_js_id:
            api_txt = api_js_path.read_text(encoding="utf-8", errors="ignore")
            used_keys = set(re.findall(r"SNW\.CFG\.API\.([A-Za-z0-9_]+)", api_txt))
            route_uris: dict[str, list[str]] = {}
            for k in sorted(used_keys):
                uri = fe_key_uri.get(k)
                if not uri:
                    continue
                for rfile in uri_to_route_files.get(uri, ()):
                    route_uris.setdefault(rfile, []).append(uri)
            for rfile, uris in sorted(route_uris.items()):
                rnode = file_to_id.get(rfile)
                uniq = sorted(set(uris))
                ctx = ", ".join(uniq[:4]) + (f" (+{len(uniq) - 4})" if len(uniq) > 4 else "")
                add_edge(api_js_id, rnode, "calls_api", ctx, "src/v0204/fe/src/html_v0204/js/core/040.api.js")

    return added


def main() -> int:
    if not GRAPH_JSON.is_file():
        print(f"[sync_docs] SKIP: {GRAPH_JSON} 없음")
        return 0

    data = json.loads(GRAPH_JSON.read_text(encoding="utf-8"))
    nodes: list[dict] = [n for n in data.get("nodes", []) if n.get("_origin") != "local_md_sync"]
    links: list[dict] = [e for e in data.get("links", []) if e.get("_origin") != "local_md_sync"]

    # [P2] 빈 라벨("") 노드 보정 — typedef enum 익명 별칭 등이 파일 허브 ID로 병합된 경우 파일명 채움
    fixed_labels = 0
    for n in nodes:
        if not str(n.get("label", "")).strip():
            sf = n.get("source_file", "")
            if sf:
                fname = Path(sf).name
                n["label"] = fname
                n["norm_label"] = _norm(fname)
                fixed_labels += 1

    # 기존 코드 노드 인덱스 (label / source_file 매칭용)
    candidates: dict[str, set[str]] = {}
    for n in nodes:
        lbl = n.get("label", "")
        if lbl:
            candidates.setdefault(lbl, set()).add(n["id"])
        sf = n.get("source_file", "")
        if sf:
            candidates.setdefault(Path(sf).name, set()).add(n["id"])

    # [1순위] .h/.cpp 쌍 우선 해소 — 동일 stem의 헤더+소스만 있으면 .cpp(정의) 우선 선택
    id_to_file = {n["id"]: n.get("source_file", "") for n in nodes}
    label_to_id: dict[str, str] = {}
    for k, v in candidates.items():
        if len(v) == 1:
            label_to_id[k] = next(iter(v))
        elif len(v) == 2:
            pair = [(nid, Path(id_to_file.get(nid, ""))) for nid in v]
            if pair[0][1].stem and pair[0][1].stem == pair[1][1].stem:
                exts = {pair[0][1].suffix, pair[1][1].suffix}
                if exts == {".h", ".cpp"}:
                    label_to_id[k] = next(nid for nid, p in pair if p.suffix == ".cpp")

    file_to_id = _build_file_node_map(nodes)
    uri_to_route_files = _build_uri_to_route_files()
    uri_to_route_nodes: dict[str, list[str]] = {
        uri: sorted({file_to_id[f] for f in files if f in file_to_id})
        for uri, files in uri_to_route_files.items()
    }

    added_nodes = 0
    added_links = 0

    for doc_path in TARGET_DOCS:
        if not doc_path.is_file():
            continue
        rel = doc_path.relative_to(ROOT).as_posix()
        lines = doc_path.read_text(encoding="utf-8", errors="ignore").splitlines()

        cur_sec_id: str | None = None
        seen_edges: set[tuple[str, str]] = set()

        for idx, line in enumerate(lines, start=1):
            m = HEADER_RE.match(line)
            if m:
                title = m.group(2).strip()
                if not title or SEPARATOR_RE.match(title):
                    continue
                nid = _safe_id(rel, idx)
                nodes.append({
                    "id": nid,
                    "label": title,
                    "_origin": "local_md_sync",
                    "community_name": doc_path.name,
                    "file_type": "doc",
                    "norm_label": _norm(title),
                    "source_file": rel,
                    "source_location": f"L{idx}",
                })
                cur_sec_id = nid
                added_nodes += 1
                continue

            if not cur_sec_id:
                continue

            for tok in TOKEN_RE.findall(line):
                clean = tok.rstrip("()")
                target_id = label_to_id.get(tok) or label_to_id.get(clean) or label_to_id.get(f"{clean}()")
                if target_id and (cur_sec_id, target_id) not in seen_edges:
                    seen_edges.add((cur_sec_id, target_id))
                    links.append({
                        "source": cur_sec_id,
                        "target": target_id,
                        "relation": "references",
                        "_origin": "local_md_sync",
                        "confidence": "EXTRACTED",
                        "confidence_score": 0.9,
                        "context": "doc_reference",
                        "source_file": rel,
                        "source_location": f"L{idx}",
                        "weight": 0.9,
                    })
                    added_links += 1

            # [2순위] 문서 내 /api/v001/* 경로 -> BE 라우트 파일 역매핑
            for api_uri in DOC_API_RE.findall(line):
                for rnode in uri_to_route_nodes.get(api_uri, ()):
                    if (cur_sec_id, rnode) not in seen_edges:
                        seen_edges.add((cur_sec_id, rnode))
                        links.append({
                            "source": cur_sec_id,
                            "target": rnode,
                            "relation": "references",
                            "_origin": "local_md_sync",
                            "confidence": "EXTRACTED",
                            "confidence_score": 0.9,
                            "context": api_uri,
                            "source_file": rel,
                            "source_location": f"L{idx}",
                            "weight": 0.9,
                        })
                        added_links += 1

    # FE ↔ BE 상수·API·FSM 브리지 엣지
    bridge_links = _sync_fe_be_bridges(file_to_id, uri_to_route_files, links)

    # [P3] ADR-* 허브 노드 연결 (동일 ADR-xxxx 주석/문서 참조 통합)
    adr_sources: dict[str, set[str]] = {}
    for n in nodes:
        if n.get("_origin") == "local_md_sync":
            continue
        m_adr = ADR_CODE_RE.match(str(n.get("label", "")).strip())
        if m_adr and n.get("source_file"):
            f_id = file_to_id.get(Path(n["source_file"]).name)
            if f_id:
                code = f"ADR-{int(m_adr.group(1)):04d}"
                adr_sources.setdefault(code, set()).add(f_id)
    for doc_n in nodes:
        if doc_n.get("_origin") == "local_md_sync" and doc_n.get("file_type") == "doc":
            for m_doc in ADR_DOC_RE.finditer(str(doc_n.get("label", ""))):
                code = f"ADR-{int(m_doc.group(1)):04d}"
                if code in adr_sources:
                    adr_sources[code].add(doc_n["id"])
    adr_hubs = 0
    adr_links = 0
    seen_adr: set[tuple[str, str]] = set()
    for code, src_ids in sorted(adr_sources.items()):
        hub_id = f"hub_{code.lower().replace('-', '_')}"
        nodes.append({
            "id": hub_id,
            "label": f"{code} (Hub)",
            "_origin": "local_md_sync",
            "community_name": "ADR",
            "file_type": "doc",
            "norm_label": code.lower(),
            "source_file": "",
        })
        adr_hubs += 1
        for sid in sorted(src_ids):
            if (sid, hub_id) in seen_adr:
                continue
            seen_adr.add((sid, hub_id))
            links.append({
                "source": sid,
                "target": hub_id,
                "relation": "references",
                "_origin": "local_md_sync",
                "confidence": "EXTRACTED",
                "confidence_score": 0.95,
                "context": code,
                "source_file": "local_adr_hub",
                "weight": 1.0,
            })
            adr_links += 1

    data["nodes"] = nodes
    data["links"] = links
    GRAPH_JSON.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
    print(
        f"[sync_docs] 완료: +{added_nodes} nodes, +{added_links} doc links, "
        f"+{bridge_links} FE↔BE bridge links, +{adr_hubs} ADR hubs (+{adr_links} links), "
        f"{fixed_labels} empty labels fixed"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
