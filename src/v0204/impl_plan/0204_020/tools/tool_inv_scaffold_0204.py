"""
소스명   : tool_inv_scaffold_0204.py
분류     : 운영
모듈명   : 0204_020 카탈로그 표 골격 생성
기능 요약:
  - tool_inv_extract_0204.py가 만든 sources.json을 읽어, 카탈로그(0204_020_15_inventory_01.md)에
    옮겨 붙일 마크다운 표 골격을 만든다
    (API 경로별 표 + 화면 클라이언트 메서드 연결, 설정 JSON 키 묶음, NVS 키, 제어 엔진 열거자, AI 도구, 화면 라우트)
  - 사람이 채울 열(하는 일·같은 효과 묶음·사용자 과업·목표 대응)은 비워 둔다
  - 구현 후 재조사 때 다시 돌려 현행·목표를 비교하는 데 재사용한다
관련 문서:
  - src/v0204/impl_plan/0204_020/0204_020_13_approach_01.md §6 1단계
사용:
  python src/v0204/impl_plan/0204_020/tools/tool_inv_scaffold_0204.py [--src sources.json] [--out scaffold.md]
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import OrderedDict, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_SRC = HERE / "out" / "sources.json"
DEFAULT_OUT = HERE / "out" / "scaffold.md"

METHOD_ORDER = ["GET", "POST", "PUT", "PATCH", "DELETE", "WS"]


def _client_index(clients):
    """경로 → [메서드명(화면 사용처 수)] — 직접 경로가 없는 메서드는 내부 호출(calls)로 연결."""
    by_name = {c["method"]: c for c in clients}
    idx = defaultdict(list)

    def targets_of(c, seen=()):
        if c["targets"]:
            return c["targets"]
        out = []
        for callee in c.get("calls", []):
            if callee in by_name and callee not in seen:
                out += targets_of(by_name[callee], seen + (c["method"],))
        return out

    for c in clients:
        for t in targets_of(c):
            path = t["path"].replace("/{id}", "")
            label = f"`{c['method']}`({c['use_count']})" if c["use_count"] else f"`{c['method']}`(✕)"
            if label not in idx[path]:
                idx[path].append(label)
    return idx


def ap_table(d):
    clients = _client_index(d["api_client"])
    groups = OrderedDict()
    for e in d["api_doc"]:
        g = groups.setdefault(e["path"], {"methods": set(), "section": e["section"], "src": e["src"]})
        g["methods"].add(e["method"])
    lines = ["| ID | 메서드 | 경로 | API 문서 절 | 화면 클라이언트(사용 화면 수, ✕=미사용) | 같은 효과 묶음 | 사용자 과업 | 목표 대응 |",
             "|---|---|---|---|---|---|---|---|"]
    for i, (path, g) in enumerate(groups.items(), 1):
        meth = "·".join(m for m in METHOD_ORDER if m in g["methods"])
        sec = g["section"].split(" ", 1)[0].rstrip(".")
        cl = ", ".join(clients.get(path, [])) or "—"
        lines.append(f"| AP-{i:03d} | {meth} | `{path}` | API §{sec} | {cl} |  |  |  |")
    return "\n".join(lines), len(groups)


def client_orphans(d):
    doc_paths = {e["path"] for e in d["api_doc"]}
    rows = []
    for c in d["api_client"]:
        paths = [t["path"].replace("/{id}", "") for t in c["targets"]]
        missing = [p for p in paths if p not in doc_paths]
        if missing:
            rows.append(f"| `{c['method']}` | {', '.join('`'+p+'`' for p in missing)} | {c['use_count']} |")
    if not rows:
        return "(없음)"
    return "\n".join(["| 클라이언트 메서드 | API 문서에 없는 경로 | 사용 화면 수 |", "|---|---|---|"] + rows)


def cf_table(d):
    """파일별로 깊이 2 이하의 '묶음 노드'(하위 키가 있는 노드)마다 1행. 하위 키는 묶음 기준 상대 경로."""
    by_file = OrderedDict()
    for e in d["cfg"]:
        by_file.setdefault(e["file"], set()).add(e["key"])
    lines = ["| ID | 파일 | 키 묶음 | 하위 키 | 용도 | 편집 화면 | 사용자 과업 | 목표 대응 |", "|---|---|---|---|---|---|---|---|"]
    n = 0
    for f, keys in by_file.items():
        def is_container(k):
            return any(o.startswith(k + ".") or o.startswith(k + "[].") for o in keys)
        rows = OrderedDict()
        for k in sorted(keys):
            segs = k.split(".")
            if len(segs) == 1:
                rows.setdefault(k if is_container(k) else "(최상위)", [])
                if not is_container(k):
                    rows["(최상위)"].append(k)
                continue
            node2 = ".".join(segs[:2])
            if is_container(node2):
                rows.setdefault(node2, [])
                if k != node2:
                    rows[node2].append(k[len(node2):].lstrip("."))
            else:
                rows.setdefault(segs[0], []).append(".".join(segs[1:]))
        for node, leaves in rows.items():
            if not leaves:
                continue  # 하위 키가 모두 다른 묶음 행에 들어간 중간 노드
            n += 1
            sub = ", ".join(f"`{x}`" for x in leaves) if leaves else "—"
            lines.append(f"| CF-{n:03d} | `{f}` | `{node}` | {sub} |  |  |  |  |")
    return "\n".join(lines), n


def nvs_table(d):
    lines = ["| 키 | 상수 | 근거 |", "|---|---|---|"]
    for e in d["nvs"]:
        lines.append(f"| `{e['key']}` | `{e['const']}` | `{e['src']}` |")
    return "\n".join(lines)


def enum_table(d):
    by = OrderedDict()
    for e in d["engine_enums"]:
        by.setdefault(e["enum"], []).append(f"{e['name']}={e['value']}")
    lines = ["| 열거형 | 값 |", "|---|---|"]
    for k, v in by.items():
        lines.append(f"| `{k}` | {', '.join(v)} |")
    return "\n".join(lines)


def ai_table(d):
    return ", ".join(f"`{t['name']}`" for t in d["ai_tools"])


def route_table(d):
    nav = {n["path"] for n in d["nav"]}
    tabs = {t["path"] for t in d["bottom_tabs"]}
    lines = ["| 경로 | 페이지 | 탭 | 레벨 | 사이드바 | 하단 탭 |", "|---|---|---|---|:-:|:-:|"]
    for r in d["routes"]:
        lines.append(f"| `{r['path']}` | {r['page']} | {r['tab'] or '—'} | {r['level']} | "
                     f"{'●' if r['path'] in nav else ''} | {'●' if r['path'] in tabs else ''} |")
    return "\n".join(lines)


def main() -> int:
    # 파이프·리디렉션 시 Windows 기본 인코딩(cp949)으로 한글·기호 출력이 실패하지 않게 고정
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--src", default=str(DEFAULT_SRC))
    ap.add_argument("--out", default=str(DEFAULT_OUT))
    a = ap.parse_args()
    d = json.loads(Path(a.src).read_text(encoding="utf-8"))
    ap_md, n_ap = ap_table(d)
    cf_md, n_cf = cf_table(d)
    parts = [
        f"<!-- tool_inv_scaffold_0204.py 생성 — 기준 {d['meta']['base_commit']} -->",
        "## 라우트", route_table(d),
        f"## API ({n_ap}개 경로)", ap_md,
        "### API 문서에 없는 클라이언트 경로", client_orphans(d),
        f"## 설정 JSON 키 묶음 ({n_cf})", cf_md,
        "## NVS 키", nvs_table(d),
        "## 제어 엔진 열거자", enum_table(d),
        "## AI 도구", ai_table(d),
    ]
    out = Path(a.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text("\n\n".join(parts) + "\n", encoding="utf-8", newline="\n")
    print(f"[tool_inv_scaffold] 저장 {out.name} — API 경로 {n_ap}, 설정 키 묶음 {n_cf}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
