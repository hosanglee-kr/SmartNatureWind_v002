#!/usr/bin/env python3
"""
소스명   : md_links.py
분류     : 게이트·변환
모듈명   : 저장소 마크다운 링크 검사·재배선·옛 위치 찾기
기능 요약:
  - check   : 저장소 .md의 상대 링크가 가리키는 파일·앵커가 있는지 검사(깨진 링크 → 파일:줄)
  - rewrite : 이동 대응표(MOVE_MAP)의 구 위치 → 신 위치로 링크의 경로·앵커를 고침(링크 텍스트는 그대로)
  - where   : 옛 위치(`SPEC §5.1.4`·`contracts/SPEC_0204.md#…`·파일명)의 새 위치를 이동 대응표에서 찾음
관련 문서:
  - 0204_019_31_design DS-15·DS-17 (재편 후 README 색인 규칙으로 이전)
사용:
  python tools/md_links.py check [--paths P …] [--baseline FILE] [--save-baseline FILE] [--json FILE]
  python tools/md_links.py rewrite [--map FILE] [--dry-run]
  python tools/md_links.py where "SPEC §5.1.4" [--map FILE]

이동 대응표 형식(src/v0204/docs/history/MOVE_MAP_0204.md, `구 위치` 열이 있는 첫 표를 읽음):
  | 구 위치 | 구 절 | 신 위치 | 처리 | 커밋 |
  위치는 src/v0204/docs/ 기준 상대 경로, `파일` 또는 `파일#앵커`. 신 위치가 `삭제(…)`면 재배선하지 않는다.
  파일 단위 행(앵커 없음)은 그 파일 안의 모든 앵커를 함께 옮긴다(절 단위 행이 있으면 절 단위가 우선).

출력: `[MDLINKS] <등급> <코드> <파일>:<줄> — <문제> — <고치는 법>` 한 줄 한 문제, 끝에 요약.
종료 코드: 0 통과 / 1 깨진 링크(기준선 밖) / 2 실행 오류.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote, unquote

ROOT = Path(__file__).resolve().parent.parent
DOCS_ROOT = "src/v0204/docs"
DEFAULT_MAP = f"{DOCS_ROOT}/history/MOVE_MAP_0204.md"
EXCLUDE_PREFIXES = ("src_backup/", "graphify-out/", ".claude/", "src/v0204/docs/history/")  # history = 원문 보관
EXCLUDE_PARTS = ("node_modules",)

FENCE_RE = re.compile(r"^\s*(```|~~~)")
INLINE_CODE_RE = re.compile(r"`+[^`]*`+")
LINK_RE = re.compile(r"(?<!!)\[(?:[^\[\]]|\[[^\]]*\])*\]\(([^()\s]+(?:\([^()\s]*\))?[^()\s]*)\)")
HEADER_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")
EXTERNAL_RE = re.compile(r"^(?:[a-z][a-z0-9+.-]*:|//)", re.I)


def github_anchor(text: str) -> str:
    """GitHub 앵커 규칙(enhance_index_links_0204.py·graphify_sync_docs.py와 같음)."""
    return "".join("-" if ch == " " else ch for ch in text.lower() if ch == " " or ch.isalnum() or ch in "-_")


def _out(level: str, code: str, where: str, problem: str, fix: str) -> None:
    print(f"[MDLINKS] {level} {code} {where} — {problem} — {fix}")


def md_files(paths: list[str] | None = None) -> list[str]:
    if paths:
        res = []
        for p in paths:
            pp = (ROOT / p)
            if pp.is_dir():
                res += [x.relative_to(ROOT).as_posix() for x in sorted(pp.rglob("*.md"))]
            elif pp.is_file():
                res.append(pp.relative_to(ROOT).as_posix())
        return sorted(set(res))
    out = subprocess.run(["git", "ls-files", "-co", "--exclude-standard", "*.md"], cwd=ROOT,
                         capture_output=True, text=True, encoding="utf-8", check=True).stdout
    files = []
    for f in out.splitlines():
        f = f.strip()
        if not f or f.startswith(EXCLUDE_PREFIXES) or any(p in f.split("/") for p in EXCLUDE_PARTS):
            continue
        if (ROOT / f).is_file():
            files.append(f)
    return sorted(set(files))


_anchor_cache: dict[str, set[str]] = {}


def anchors_of(rel: str) -> set[str]:
    """문서의 제목 앵커 집합(중복은 -1, -2 … 접미, 코드 블록 안 제외)."""
    if rel in _anchor_cache:
        return _anchor_cache[rel]
    res: set[str] = set()
    seen: dict[str, int] = {}
    fence = False
    try:
        lines = (ROOT / rel).read_text(encoding="utf-8", errors="ignore").splitlines()
    except OSError:
        lines = []
    for line in lines:
        if FENCE_RE.match(line):
            fence = not fence
            continue
        if fence:
            continue
        m = HEADER_RE.match(line)
        if not m:
            continue
        a = github_anchor(re.sub(r"<[^>]+>", "", m.group(2)).strip())
        n = seen.get(a, 0)
        seen[a] = n + 1
        res.add(a if n == 0 else f"{a}-{n}")
        for am in re.finditer(r'<a\s+(?:name|id)="([^"]+)"', line):
            res.add(am.group(1))
    for line in lines:  # 본문 HTML 앵커
        for am in re.finditer(r'<a\s+(?:name|id)="([^"]+)"', line):
            res.add(am.group(1))
    _anchor_cache[rel] = res
    return res


def iter_links(rel: str):
    """(줄 번호, 원문 대상, 경로 부분, 앵커 부분) — 코드 블록·인라인 코드·외부 링크 제외."""
    fence = False
    try:
        lines = (ROOT / rel).read_text(encoding="utf-8", errors="ignore").splitlines()
    except OSError:
        return
    for idx, line in enumerate(lines, start=1):
        if FENCE_RE.match(line):
            fence = not fence
            continue
        if fence:
            continue
        scan = INLINE_CODE_RE.sub(lambda m: " " * len(m.group(0)), line)
        for m in LINK_RE.finditer(scan):
            raw = line[m.start(1):m.end(1)]
            if EXTERNAL_RE.match(raw):
                continue
            path, _, anchor = raw.partition("#")
            yield idx, raw, unquote(path), unquote(anchor)


def resolve(rel_from: str, path: str) -> str:
    """링크 경로를 저장소 기준 경로로. 빈 경로는 자기 문서."""
    if not path:
        return rel_from
    base = Path(rel_from).parent
    return Path(os.path.normpath((base / path).as_posix())).as_posix()


# ── check ────────────────────────────────────────────────────────────────────
def broken_links(files: list[str]) -> list[dict]:
    res = []
    for rel in files:
        for line, raw, path, anchor in iter_links(rel):
            target = resolve(rel, path)
            tp = ROOT / target
            if not tp.exists():
                res.append({"file": rel, "line": line, "target": raw, "code": "L01", "why": "파일 없음"})
                continue
            if anchor and tp.is_file() and tp.suffix.lower() == ".md":
                if anchor not in anchors_of(target) and anchor.lower() not in anchors_of(target):
                    res.append({"file": rel, "line": line, "target": raw, "code": "L02", "why": "앵커 없음"})
    return res


def _bkey(b: dict) -> str:
    return f"{b['file']}|{b['target']}"


def cmd_check(args) -> int:
    files = md_files(args.paths)
    broken = broken_links(files)
    if args.save_baseline:
        Path(args.save_baseline).parent.mkdir(parents=True, exist_ok=True)
        Path(args.save_baseline).write_text(json.dumps(sorted({_bkey(b) for b in broken}), ensure_ascii=False, indent=1),
                                            encoding="utf-8")
    known: set[str] = set()
    if args.baseline:
        known = set(json.loads(Path(args.baseline).read_text(encoding="utf-8")))
    new = [b for b in broken if _bkey(b) not in known]
    for b in new:
        _out("ERROR", b["code"], f"{b['file']}:{b['line']}", f"{b['why']} → {b['target']}",
             "대상 경로·앵커를 고치거나 MOVE_MAP으로 `md_links.py rewrite`")
    if args.json:
        Path(args.json).write_text(json.dumps({"files": len(files), "broken": broken, "new": new}, ensure_ascii=False,
                                              indent=1), encoding="utf-8")
    print(f"[MDLINKS] 요약: 문서 {len(files)} · 깨진 링크 {len(broken)}(기준선 밖 {len(new)}) · 기준선 {len(known)}")
    return 1 if new else 0


# ── 이동 대응표 ──────────────────────────────────────────────────────────────
def load_map(path: str) -> list[dict]:
    p = ROOT / path
    if not p.is_file():
        raise FileNotFoundError(path)
    rows, header = [], None
    for line in p.read_text(encoding="utf-8").splitlines():
        if not line.lstrip().startswith("|"):
            if header and rows:
                break
            header = None if not rows else header
            continue
        cells = [c.strip().strip("`").strip() for c in line.strip().strip("|").split("|")]
        if header is None:
            if "구 위치" not in cells:
                header = []  # 다른 표(메타 표 등) — 건너뜀
            else:
                header = cells
            continue
        if not header:
            continue
        if set("".join(cells)) <= set("-: "):
            continue
        row = dict(zip(header, cells))
        old, new = row.get("구 위치", ""), row.get("신 위치", "")
        if not old:
            continue
        rows.append({"old": old, "old_sec": row.get("구 절", ""), "new": new, "kind": row.get("처리", "")})
    return rows


def _split(loc: str) -> tuple[str, str]:
    f, _, a = loc.partition("#")
    return f"{DOCS_ROOT}/{f}" if f and not f.startswith(("src/", "src_backup/", "tools/")) else f, a


def build_maps(rows: list[dict]):
    file_map: dict[str, str] = {}
    sec_map: dict[tuple[str, str], tuple[str, str]] = {}
    for r in rows:
        if r["new"].startswith("삭제") or not r["new"]:
            continue
        of, oa = _split(r["old"])
        nf, na = _split(r["new"])
        if oa:
            sec_map[(of, oa)] = (nf, na)
        else:
            file_map[of] = nf
    return file_map, sec_map


def map_target(target: str, anchor: str, file_map, sec_map) -> tuple[str, str] | None:
    if (target, anchor) in sec_map:
        return sec_map[(target, anchor)]
    if target in file_map:
        return file_map[target], anchor
    return None


def cmd_rewrite(args) -> int:
    """멱등: 현재 위치에서 해석되는 링크는 그 대상을 기준으로, 해석되지 않으면 이동 전 위치에서 해석한다."""
    rows = load_map(args.map)
    file_map, sec_map = build_maps(rows)
    rev = {v: k for k, v in file_map.items()}  # 신 위치 → 구 위치(이동한 파일 안의 상대 링크 해석용)
    changed_files, changed_links = 0, 0
    for rel in md_files(args.paths):
        old_self = rev.get(rel, rel)
        text = (ROOT / rel).read_text(encoding="utf-8")
        nl = "\r\n" if "\r\n" in text else "\n"
        lines = text.split(nl)
        hits = 0
        for line_no, raw, path, anchor in list(iter_links(rel)):
            if not path:
                base = rel
                mapped = sec_map.get((rel, anchor)) or sec_map.get((old_self, anchor))
            else:
                cur = resolve(rel, path)
                base = cur if (ROOT / cur).exists() else resolve(old_self, path)
                mapped = map_target(base, anchor, file_map, sec_map)
            moved_self = old_self != rel
            if mapped is None and not (moved_self and path and not (ROOT / resolve(rel, path)).exists()):
                continue  # 대상이 옮겨지지 않았고 이 파일도 그대로면(또는 링크가 이미 맞으면) 손대지 않는다
            nf, na = mapped if mapped else (base, anchor)
            if nf == rel:
                new_raw = f"#{na}" if na else (raw if not path else Path(rel).name)
            else:
                rp = os.path.relpath(ROOT / nf, (ROOT / rel).parent).replace("\\", "/")
                new_raw = (quote(rp, safe="/._-~") if "%" in raw else rp) + (f"#{na}" if na else "")
            if new_raw != raw and (ROOT / nf).exists():
                lines[line_no - 1] = lines[line_no - 1].replace(f"]({raw})", f"]({new_raw})", 1)
                hits += 1
        if hits:
            changed_files += 1
            changed_links += hits
            print(f"[MDLINKS] 재배선 {rel}: {hits}개")
            if not args.dry_run:
                (ROOT / rel).write_text(nl.join(lines), encoding="utf-8")
    print(f"[MDLINKS] 요약: 파일 {changed_files} · 링크 {changed_links}{' (dry-run)' if args.dry_run else ''}")
    return 0


# ── where ────────────────────────────────────────────────────────────────────
def cmd_where(args) -> int:
    rows = load_map(args.map)
    q = args.query.strip()
    qn = re.sub(r"\s+", " ", q)
    hits = []
    for r in rows:
        if (qn and qn == re.sub(r"\s+", " ", r["old_sec"])) or q == r["old"] or q.endswith(r["old"]) \
                or (q in r["old"] and "#" not in q and "§" not in q):
            hits.append(r)
    if not hits and "§" in q:  # 상위 절로 물으면 하위 절 행을 모두 보여 줌
        hits = [r for r in rows if re.sub(r"\s+", " ", r["old_sec"]).startswith(qn + ".")]
    for r in hits:
        print(f"{r['old_sec'] or r['old']}  →  {r['new']}  ({r['kind']})")
    if not hits:
        print(f"[MDLINKS] '{q}'에 해당하는 행이 이동 대응표에 없음 ({args.map})")
        return 1
    return 0


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="저장소 마크다운 링크 검사·재배선·옛 위치 찾기")
    ap.add_argument("--root", help="저장소 루트(시험용, 기본: 이 파일의 상위 폴더)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check")
    c.add_argument("--paths", nargs="*")
    c.add_argument("--baseline")
    c.add_argument("--save-baseline")
    c.add_argument("--json")
    r = sub.add_parser("rewrite")
    r.add_argument("--map", default=DEFAULT_MAP)
    r.add_argument("--paths", nargs="*")
    r.add_argument("--dry-run", action="store_true")
    w = sub.add_parser("where")
    w.add_argument("query")
    w.add_argument("--map", default=DEFAULT_MAP)
    args = ap.parse_args()
    if args.root:
        global ROOT
        ROOT = Path(args.root).resolve()
    try:
        return {"check": cmd_check, "rewrite": cmd_rewrite, "where": cmd_where}[args.cmd](args)
    except FileNotFoundError as e:
        print(f"[MDLINKS] ERROR 실행 — 파일 없음: {e} — 경로 확인")
        return 2


if __name__ == "__main__":
    sys.exit(main())
