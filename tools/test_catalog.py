#!/usr/bin/env python3
"""
소스명   : test_catalog.py
분류     : 게이트·생성
모듈명   : TEST_PLAN T-항목 카탈로그 생성·검사
기능 요약:
  - 시험 코드(T-ID docstring·check()·대상: 줄)와 시험 절차 문서(T-항목 제목·표 행·**구분**: 줄)에서
    카탈로그 표(T-ID · 제목 · 구분 · 실행 위치 · 대상 코드 · 절차)를 만든다
  - 구분: 시험 코드에 T-ID가 있으면 자동, 없고 `**구분**: 수동`이면 수동, 그 밖은 미구현
  - 절차: 수동·미구현은 TEST_MANUAL 절 링크, 자동은 `—`(TEST_MANUAL 제목 절이 남아 있으면 `[보충]` 링크)
  - --write: TEST_PLAN_0204.md의 <!-- CATALOG:BEGIN -->~<!-- CATALOG:END --> 구간을 다시 만든다
  - --check: 구간이 최신인지, 시험 코드의 T-ID가 정의(문서 절 또는 docstring 첫 줄 `T-n: 제목`)를 갖는지,
    같은 T-ID가 두 제목에서 정의되지 않았는지 검사
  - 제목: TEST_MANUAL 절 제목 우선, 없으면(본문을 지운 자동 항목) 시험 docstring 첫 줄
관련 문서:
  - 0204_019_31_design DS-11·DS-10 §10.b (재편 후 TEST_PLAN 카탈로그 절로 이전)
사용:
  python tools/test_catalog.py --check            # 구간이 없으면 생략(exit 0)
  python tools/test_catalog.py --write
  python tools/test_catalog.py --out FILE         # 카탈로그 표만 파일로(시험용)

출력: `[CATALOG] <등급> <코드> <파일>:<줄> — <문제> — <고치는 법>`, 끝에 요약. 종료 코드 0 통과 / 1 불일치 / 2 실행 오류.
"""
from __future__ import annotations

import argparse
import ast
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import graphify_sync_docs as gsd  # noqa: E402  (_tids·github_anchor·TEST_GLOBS 공유)

DOCS = ROOT / "src/v0204/docs"
BEGIN, END = "<!-- CATALOG:BEGIN -->", "<!-- CATALOG:END -->"
HEAD_TID_RE = re.compile(r"^(#{2,6})\s+\**\[?T-(\d+)([a-z]|-[A-Z]+)?(?![\w-])\]?\**\.?\s*[:.]?\s*(.*)$")
ROW_TID_RE = re.compile(r"^\|\s*\**`?T-(\d+)([a-z]|-[A-Z]+)?(?![\w-])`?\**\s*([^|]*)\|\s*([^|]*)\|")
LIST_TID_RE = re.compile(r"^\s*[-*]\s+\**\[?T-(\d+)([a-z]|-[A-Z]+)?(?:\s*~\s*T-(\d+))?(?![\w-])\]?\.?\s*(.*)$")
KIND_RE = re.compile(r"^\s*\*\*구분\*\*\s*:\s*(수동|미구현|자동)")
TARGET_RE = re.compile(r"^\s*\*\*대상 코드\*\*\s*:\s*(.+)$")
FENCE_RE = re.compile(r"^\s*(```|~~~)")


def _rel(p: Path) -> str:
    return p.relative_to(ROOT).as_posix()


def doc_paths() -> tuple[Path | None, list[Path]]:
    """(TEST_PLAN 색인, 절차 문서들). 재편 후 verification/, 재편 전 contracts/."""
    for d in (DOCS / "verification", DOCS / "contracts"):
        plan = d / "TEST_PLAN_0204.md"
        if plan.is_file():
            procs = sorted(d.glob("TEST_MANUAL*_0204.md")) or sorted(d.glob("TEST_PLAN_L*_0204.md"))
            return plan, procs
    return None, []


def _key(tid: str) -> tuple:
    m = re.match(r"T-(\d+)(.*)", tid)
    return (int(m.group(1)), m.group(2)) if m else (10 ** 9, tid)


def doc_items(plan: Path | None, procs: list[Path], errors: list) -> dict[str, dict]:
    """T-ID → {title, file, line, anchor, kind, target, heading}. 제목 정의가 표 행보다 우선."""
    items: dict[str, dict] = {}
    files = list(procs) + ([plan] if plan else [])
    for p in files:
        lines = p.read_text(encoding="utf-8", errors="ignore").splitlines()
        fence, in_cat, cur = False, False, None
        seen_anchor: dict[str, int] = {}
        for i, ln in enumerate(lines, start=1):
            if ln.strip() == BEGIN:
                in_cat = True
            if ln.strip() == END:
                in_cat = False
                continue
            if FENCE_RE.match(ln):
                fence = not fence
                continue
            if fence or in_cat:
                continue
            hm = re.match(r"^(#{1,6})\s+(.+?)\s*$", ln)
            if hm:
                a = gsd.github_anchor(hm.group(2))
                n = seen_anchor.get(a, 0)
                seen_anchor[a] = n + 1
                anchor = a if n == 0 else f"{a}-{n}"
                cur = None
                m = HEAD_TID_RE.match(ln)
                if m:
                    tid = f"T-{m.group(2)}{m.group(3) or ''}"
                    rec = {"title": m.group(4).strip(" *") or tid, "file": p, "line": i, "anchor": anchor,
                           "kind": None, "target": "", "heading": True}
                    old = items.get(tid)
                    if old and old["heading"]:
                        errors.append(("C03", p, i, f"{tid} 제목 정의 중복(첫 정의 {_rel(old['file'])}:{old['line']})",
                                       "한 곳만 제목으로 두고 나머지는 링크로"))
                    elif not old or not old["heading"]:
                        items[tid] = rec
                    cur = tid
                continue
            if cur:
                km = KIND_RE.match(ln)
                if km:
                    items[cur]["kind"] = km.group(1)
                tm = TARGET_RE.match(ln)
                if tm and not items[cur]["target"]:
                    items[cur]["target"] = tm.group(1).strip()
            lm = LIST_TID_RE.match(ln)
            if lm:
                title = re.split(r"\*\*", lm.group(4), maxsplit=1)[0].strip(" .:")[:80]
                lo, hi = int(lm.group(1)), int(lm.group(3) or lm.group(1))
                for n in range(lo, hi + 1):
                    tid = f"T-{n}{(lm.group(2) or '') if lo == hi else ''}"
                    if tid not in items:
                        items[tid] = {"title": title or tid, "file": p, "line": i, "anchor": None, "kind": None,
                                      "target": "", "heading": False}
                continue
            rm = ROW_TID_RE.match(ln)
            if rm:
                tid = f"T-{rm.group(1)}{rm.group(2) or ''}"
                title = (rm.group(3).strip(" *") or rm.group(4).strip(" *"))[:80]
                if tid not in items:
                    items[tid] = {"title": title or tid, "file": p, "line": i, "anchor": None, "kind": None,
                                  "target": "", "heading": False}
    return items


def code_items() -> dict[str, dict]:
    """시험 코드의 T-ID → {where, target}."""
    out: dict[str, dict] = {}
    for pat in gsd.TEST_GLOBS:
        for p in sorted(ROOT.glob(pat), key=_rel):
            txt = p.read_text(encoding="utf-8", errors="ignore")
            if p.suffix == ".py":
                tree = ast.parse(txt)
                for f in tree.body:
                    if not (isinstance(f, ast.FunctionDef) and f.name.startswith("test_")):
                        continue
                    doc = ast.get_docstring(f) or ""
                    first = doc.splitlines()[0] if doc else ""
                    tids = gsd._tids(first.split(":", 1)[0]) if re.match(r"^T-\d", first) else []
                    doc_tids = set(tids)
                    title = first.split(":", 1)[1].strip() if doc_tids and ":" in first else ""
                    for c in ast.walk(f):
                        if (isinstance(c, ast.Call) and isinstance(c.func, ast.Name) and c.func.id == "check" and c.args
                                and isinstance(c.args[0], ast.Constant) and isinstance(c.args[0].value, str)):
                            tids += gsd._tids(c.args[0].value.split(" ", 1)[0])
                    target = next((m.group(1).strip() for ln in doc.splitlines()[1:]
                                   if (m := re.match(r"^\s*대상:\s*(.+)$", ln))), "")
                    for tid in sorted(set(tids)):
                        base = re.sub(r"[a-z]$", "", tid)
                        rec = out.setdefault(base, {"where": [], "target": target, "title": ""})
                        loc = f"{p.name}::{f.name}"
                        if loc not in rec["where"]:
                            rec["where"].append(loc)
                        rec["target"] = rec["target"] or target
                        if tid in doc_tids and len(doc_tids) == 1:  # docstring 첫 줄이 이 T-ID 하나의 정의
                            rec["title"] = rec["title"] or title
            else:
                for tid in sorted(set(gsd._tids(" ".join(re.findall(r"\bT-\d+[^\s,)]*", txt))))):
                    rec = out.setdefault(tid, {"where": [], "target": "", "title": ""})
                    if p.name not in rec["where"]:
                        rec["where"].append(p.name)
    return out


def build_table(plan: Path, items: dict, code: dict) -> list[str]:
    esc = lambda s: s.replace("|", "\\|").strip()
    rows = ["| T-ID | 제목 | 구분 | 실행 위치 | 대상 코드 | 절차 |", "|---|---|---|---|---|---|"]
    for tid in sorted(set(items) | set(code), key=_key):
        c = code.get(tid)
        it = items.get(tid, {"title": (c and c.get("title")) or tid, "file": None, "anchor": None, "kind": None,
                             "target": ""})
        kind = "자동" if c else ("수동" if it.get("kind") == "수동" else "미구현")
        where = " · ".join(f"`{w}`" for w in c["where"]) if c else "—"
        target = (c and c["target"]) or it.get("target") or ""
        if target and "`" not in target:  # 시험 docstring `대상:` 줄(쉼표 목록) → 표기 표준 `X()` · `Y()`
            target = " · ".join(f"`{esc(t.strip())}{'' if t.strip().endswith(')') else '()'}`"
                                for t in target.split(",") if t.strip())
        else:
            target = esc(target)
        if not it.get("file") or it["file"] == plan or (kind == "자동" and not it.get("anchor")):
            proc = "—" if kind == "자동" else "없음"
        else:
            # 자동 항목에 TEST_MANUAL 절이 남아 있으면 자동 판정 밖의 보충 판정(0204_019_33 "부분")
            rp = os.path.relpath(it["file"], plan.parent).replace("\\", "/")
            label = "보충" if kind == "자동" else "절차"
            proc = f"[{label}]({rp}#{it['anchor']})" if it.get("anchor") else f"[{it['file'].name}]({rp})"
        rows.append(f"| {tid} | {esc(it['title'])} | {kind} | {where} | {target or '—'} | {proc} |")
    return rows


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="TEST_PLAN T-항목 카탈로그 생성·검사")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--check", action="store_true")
    g.add_argument("--write", action="store_true")
    g.add_argument("--out", type=Path)
    a = ap.parse_args()
    plan, procs = doc_paths()
    if plan is None:
        print("[CATALOG] ERROR C00 - — TEST_PLAN_0204.md 없음 — 경로 확인")
        return 2
    errors: list = []
    items = doc_items(plan, procs, errors)
    code = code_items()
    # 자동 항목은 시험 docstring 첫 줄(`T-n: 제목`)이 정의 — 문서에도 docstring에도 제목이 없으면 오타·누락
    for tid in sorted(t for t in set(code) - set(items) if not code[t].get("title")):
        errors.append(("C02", plan, 0, f"시험 코드의 {tid}가 문서에 없음({', '.join(code[tid]['where'])})",
                       "시험 docstring 첫 줄을 `T-n: 제목`으로 두거나 TEST_MANUAL에 절을 둔다(또는 T-ID 오타 수정)"))
    table = build_table(plan, items, code)
    text = plan.read_text(encoding="utf-8")
    nl = "\r\n" if "\r\n" in text else "\n"
    n_auto = sum(1 for r in table[2:] if "| 자동 |" in r)
    n_man = sum(1 for r in table[2:] if "| 수동 |" in r)
    summary = f"행 {len(table) - 2} · 자동 {n_auto} · 수동 {n_man} · 미구현 {len(table) - 2 - n_auto - n_man}"
    if a.out:
        a.out.parent.mkdir(parents=True, exist_ok=True)
        a.out.write_text("\n".join(table) + "\n", encoding="utf-8")
        print(f"[CATALOG] 기록: {a.out} — {summary}")
    has_block = BEGIN in text and END in text
    if a.write:
        if not has_block:
            print(f"[CATALOG] ERROR C00 {_rel(plan)}:0 — 카탈로그 구간 표시 없음 — `{BEGIN}`·`{END}` 줄을 넣는다")
            return 1
        head, rest = text.split(BEGIN, 1)
        _old, tail = rest.split(END, 1)
        plan.write_text(head + BEGIN + nl + nl.join(table) + nl + END + tail, encoding="utf-8")
        print(f"[CATALOG] 기록: {_rel(plan)} — {summary}")
    if a.check:
        if not has_block:
            print(f"[CATALOG] 요약: {_rel(plan)}에 카탈로그 구간 없음(0204_019_30 P4부터) — 검사 생략 · {summary}")
            return 0
        cur = text.split(BEGIN, 1)[1].split(END, 1)[0].strip().replace("\r\n", "\n")
        if cur != "\n".join(table):
            errors.append(("C01", plan, 0, "카탈로그 구간이 최신이 아님", "`python tools/test_catalog.py --write`"))
    for code_, p, line, prob, fix in errors:
        print(f"[CATALOG] ERROR {code_} {_rel(p)}:{line} — {prob} — {fix}")
    print(f"[CATALOG] 요약: {summary} · 오류 {len(errors)}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
