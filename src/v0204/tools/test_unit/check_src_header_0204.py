#!/usr/bin/env python3
"""
소스명   : check_src_header_0204.py
분류     : 게이트
모듈명   : 소스 머리 주석 표준 검사 (HDRCHK)
기능 요약:
  - BE·FE·도구 소스의 머리 주석이 표준 템플릿(소스명·모듈 약어|레이어|분류·모듈명·기능 요약·관련 문서[·사용])을
    순서대로 갖췄는지, 이력 태그가 없는지, `관련 문서`의 `<문서> §<번호>`가 실제 절로 해석되는지 검사
  - --diff-base: 기준 커밋과 비교해 "주석 외 변경 0"을 검사(C/C++·JS·CSS 주석 제거 비교, Python 모듈
    docstring 제외 AST 비교, HTML·bat·ps1·sh 주석 제거 비교)
  - 머리 주석 밖 주석의 문서 절 참조가 해석되지 않으면 경고(설계 D-9)
관련 문서:
  - 0204_019_31_design DS-13·DS-10 (재편 후 .agents/rules 머리 주석 절로 이전)
사용:
  python src/v0204/tools/test_unit/check_src_header_0204.py                 # 완성 파일 목록(HDRCHK_DONE)
  python src/v0204/tools/test_unit/check_src_header_0204.py --all           # 전체 대상(진행 확인용)
  python src/v0204/tools/test_unit/check_src_header_0204.py --files A B --diff-base HEAD~1
  python src/v0204/tools/test_unit/check_src_header_0204.py --self-test

규칙 코드(오류 E / 경고 W):
  H01 E 머리 주석 블록 없음        H02 E 필수 항목 없음·순서 다름      H03 E 소스명이 파일명과 다름
  H04 E 머리 주석 안 이력 태그      H05 E 관련 문서 절 해석 실패        H06 W 본문 주석의 문서 절 참조 해석 실패
  H09 E 주석 외 변경(--diff-base)
출력: `[HDRCHK] <ERROR|WARN> <코드> <파일>:<줄> — <문제> — <고치는 법>`, 끝에 요약. 오류가 있으면 exit 1.
"""
from __future__ import annotations

import argparse
import ast
import re
import subprocess
import sys
import tempfile
from fnmatch import fnmatch
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "tools"))
import graphify_sync_docs as gsd  # noqa: E402  (대상 범위·관련 문서 해석기 공유 — DS-10)

# 완성 파일 목록(glob, 저장소 기준) — 0204_019_30 P5에서 모듈 커밋마다 추가
HDRCHK_DONE: list[str] = [
    "tools/md_links.py", "tools/test_catalog.py",  # 0204_019_30 P1 신규 도구
    "src/v0204/tools/test_unit/check_doc_format_0204.py", "src/v0204/tools/test_unit/check_src_header_0204.py",
]

ROLE_KEYS = ("모듈 약어", "레이어", "분류")
TOOL_EXTS = (".py", ".bat", ".ps1", ".sh", ".cjs")
HIST_RE = re.compile(r"\[(?:Batch|Phase|Stage|E-\d|0204_0\d\d)[^\]]*\]|\(v\d+\.\d+[^)]*\)|\bv\d+\.\d+\s*신규")
DOC_SEC_RE = re.compile(r"\b(SPEC|API|ADR|FLOW|STATE|CONTRACT|BUDGET|TEST_PLAN|TEST_MANUAL(?:_L\d+_L\d+)?|README)"
                        r"(?:_0204)?(?:\.md)?\s*§\s*(\d+(?:\.\d+)*)")


def _rel(p: Path) -> str:
    try:
        return p.resolve().relative_to(ROOT.resolve()).as_posix()
    except ValueError:
        return p.as_posix()


def is_tool(p: Path) -> bool:
    rel = _rel(p)
    return p.suffix in TOOL_EXTS and (rel.startswith(("src/v0204/tools/", "tools/")) or rel == "update_graph.bat")


# ── 머리 블록 추출 ───────────────────────────────────────────────────────────
def header_block(p: Path, text: str) -> tuple[list[str], int] | None:
    """(머리 주석 줄들(주석 기호 제거), 시작 줄 번호). 없으면 None."""
    lines = text.splitlines()
    ext = p.suffix.lower()
    if ext == ".py":
        try:
            tree = ast.parse(text)
        except SyntaxError:
            return None
        doc = ast.get_docstring(tree, clean=True)
        if not doc or not tree.body:
            return None
        return doc.splitlines(), tree.body[0].lineno
    i = 0
    skip = {".cjs": r"^#!", ".sh": r"^#!", ".bat": r"^\s*(@echo|chcp)\b", ".html": r"^\s*(<!DOCTYPE|$)"}.get(ext)
    while i < len(lines) and (not lines[i].strip() or (skip and re.match(skip, lines[i], re.I))):
        i += 1
    if i >= len(lines):
        return None
    first = lines[i].strip()
    out: list[str] = []
    if ext in (".h", ".cpp", ".css", ".js", ".cjs") and first.startswith("/*"):
        for j in range(i, len(lines)):
            s = lines[j].strip()
            out.append(re.sub(r"^/?\*+/?\s?", "", s).replace("*/", ""))
            if "*/" in (s[2:] if j == i else s):
                break
        return out, i + 1
    if ext in (".js", ".cjs", ".h", ".cpp") and first.startswith("//"):
        j = i
        while j < len(lines) and lines[j].strip().startswith("//"):
            out.append(re.sub(r"^\s*//\s?", "", lines[j]))
            j += 1
        return out, i + 1
    if ext == ".html" and first.startswith("<!--"):
        for j in range(i, len(lines)):
            out.append(lines[j].replace("<!--", "").replace("-->", ""))
            if "-->" in lines[j]:
                break
        return out, i + 1
    if ext == ".ps1" and first.startswith("<#"):
        for j in range(i, len(lines)):
            out.append(lines[j].replace("<#", "").replace("#>", ""))
            if "#>" in lines[j]:
                break
        return out, i + 1
    if ext == ".bat":
        j = i
        while j < len(lines) and re.match(r"^\s*(REM\b|::)", lines[j], re.I):
            out.append(re.sub(r"^\s*(REM\b|::)\s?", "", lines[j], flags=re.I))
            j += 1
        return (out, i + 1) if out else None
    if ext == ".sh" and first.startswith("#"):
        j = i
        while j < len(lines) and lines[j].lstrip().startswith("#"):
            out.append(re.sub(r"^\s*#\s?", "", lines[j]))
            j += 1
        return out, i + 1
    return None


def _field_line(lines: list[str], key: str) -> int | None:
    pat = re.compile(rf"^\W*{re.escape(key)}\s*:")
    return next((k for k, ln in enumerate(lines) if pat.match(ln)), None)


# ── 문서 절 번호 색인 ────────────────────────────────────────────────────────
_SEC: set[tuple[str, str]] | None = None


def sec_index() -> set[tuple[str, str]]:
    global _SEC
    if _SEC is None:
        idx: set[tuple[str, str]] = set()
        for d in gsd.collect_docs(gsd.Warnings()):
            stem = d.stem.upper()
            for r in gsd._parse_doc(d):
                if r.get("heading"):
                    m = gsd.SEC_NUM_RE.match(r["heading"][1])
                    if m:
                        idx.add((stem, m.group(1)))
                        idx.add((stem.removesuffix("_0204"), m.group(1)))
        _SEC = idx
    return _SEC


# ── 검사 ─────────────────────────────────────────────────────────────────────
def check_file(p: Path, out: list[dict]) -> None:
    rel = _rel(p)
    text = p.read_text(encoding="utf-8", errors="ignore")
    add = lambda lv, code, line, prob, fix: out.append(
        {"level": lv, "code": code, "file": rel, "line": line, "problem": prob, "fix": fix})
    hb = header_block(p, text)
    if hb is None:
        add("ERROR", "H01", 1, "머리 주석 블록 없음", "파일 맨 앞에 표준 머리 주석을 둔다(DS-13 언어별 형식)")
        return
    lines, base = hb
    role = next((k for k in ROLE_KEYS if _field_line(lines, k) is not None), None)
    keys = ["소스명", role or "모듈 약어|레이어|분류", "모듈명", "기능 요약", "관련 문서"] + (["사용"] if is_tool(p) else [])
    pos = [(k, _field_line(lines, k) if "|" not in k else None) for k in keys]
    missing = [k for k, i in pos if i is None]
    order = [i for _, i in pos if i is not None]
    if missing or order != sorted(order):
        add("ERROR", "H02", base, f"필수 항목 {'없음: ' + ', '.join(missing) if missing else '순서 다름'}",
            f"순서: {' → '.join(k for k in keys)}")
    i = _field_line(lines, "소스명")
    if i is not None:
        val = lines[i].split(":", 1)[1].strip()
        if val != p.name:
            add("ERROR", "H03", base + i, f"소스명 '{val}' ≠ 파일명 '{p.name}'", "소스명을 파일명과 같게")
    for k, ln in enumerate(lines):
        m = HIST_RE.search(ln)
        if m:
            add("ERROR", "H04", base + k, f"머리 주석 안 이력 태그 \"{m.group(0)}\"", "줄을 지우고 경위는 CHANGELOG·Git으로")
    refs = gsd.header_doc_refs("\n".join(lines), max_lines=len(lines) + 1) or []
    idx = sec_index()
    for doc, num in refs:
        if (doc, num) not in idx:
            add("ERROR", "H05", base, f"관련 문서 {doc} §{num} 해석 실패", "현행 문서·절 번호로 고친다(README 색인)")
    # H06 본문 주석의 문서 절 참조(경고)
    hdr_end = base + len(lines)
    for n, ln in enumerate(text.splitlines(), start=1):
        if n < hdr_end:
            continue
        for m in DOC_SEC_RE.finditer(ln):
            doc = m.group(1).upper()
            if (doc, m.group(2)) not in idx:
                add("WARN", "H06", n, f"주석 속 {m.group(0)} 해석 실패", "새 위치로 고친다(md_links.py where)")


# ── 주석 외 변경(--diff-base) ────────────────────────────────────────────────
def strip_c_like(src: str, line_comments: bool = True) -> str:
    """문자열 리터럴은 보존하고 /* */·// 주석을 공백으로 바꾼 뒤 공백을 정규화."""
    out, i, n = [], 0, len(src)
    while i < n:
        c = src[i]
        if c in "\"'`":
            j = i + 1
            while j < n and src[j] != c:
                j += 2 if src[j] == "\\" else 1
            out.append(src[i:j + 1])
            i = j + 1
        elif src.startswith("/*", i):
            j = src.find("*/", i + 2)
            i = n if j < 0 else j + 2
            out.append(" ")
        elif line_comments and src.startswith("//", i):
            j = src.find("\n", i)
            i = n if j < 0 else j
            out.append(" ")
        else:
            out.append(c)
            i += 1
    return re.sub(r"\s+", " ", "".join(out)).strip()


def normalized(p: Path, text: str) -> str:
    ext = p.suffix.lower()
    if ext == ".py":
        tree = ast.parse(text)
        if tree.body and isinstance(tree.body[0], ast.Expr) and isinstance(getattr(tree.body[0], "value", None),
                                                                          ast.Constant) \
                and isinstance(tree.body[0].value.value, str):
            tree.body = tree.body[1:]
        return ast.dump(tree)
    if ext in (".h", ".cpp", ".js", ".cjs"):
        return strip_c_like(text)
    if ext == ".css":
        return strip_c_like(text, line_comments=False)
    if ext == ".html":
        return re.sub(r"\s+", " ", re.sub(r"<!--.*?-->", " ", text, flags=re.S)).strip()
    if ext == ".ps1":
        t = re.sub(r"<#.*?#>", " ", text, flags=re.S)
        return "\n".join(ln.strip() for ln in t.splitlines() if ln.strip() and not ln.strip().startswith("#"))
    if ext == ".bat":
        return "\n".join(ln.strip() for ln in text.splitlines()
                         if ln.strip() and not re.match(r"^\s*(REM\b|::)", ln, re.I))
    if ext == ".sh":
        return "\n".join(ln.strip() for ln in text.splitlines()
                         if ln.strip() and (not ln.strip().startswith("#") or ln.startswith("#!")))
    return text


def check_diff(p: Path, base_ref: str, out: list[dict]) -> None:
    rel = _rel(p)
    cp = subprocess.run(["git", "show", f"{base_ref}:{rel}"], cwd=ROOT, capture_output=True)
    if cp.returncode != 0:
        return  # 새 파일
    old = cp.stdout.decode("utf-8", errors="ignore")
    new = p.read_text(encoding="utf-8", errors="ignore")
    try:
        same = normalized(p, old) == normalized(p, new)
    except SyntaxError as e:
        same = False
        old = f"구문 오류 {e}"
    if not same:
        out.append({"level": "ERROR", "code": "H09", "file": rel, "line": 0,
                    "problem": f"주석 외 변경 있음(기준 {base_ref})", "fix": "코드 변경을 되돌리고 주석만 고친다"})


# ── 대상 ─────────────────────────────────────────────────────────────────────
def all_targets() -> list[Path]:
    return gsd._src_header_files()


def targets(a) -> list[Path]:
    if a.files:
        return [Path(f) if Path(f).is_absolute() else ROOT / f for f in a.files]
    files = all_targets()
    if a.all:
        return files
    return [p for p in files if any(fnmatch(_rel(p), g) for g in HDRCHK_DONE)]


def report(items: list[dict], n: int) -> int:
    for i in items:
        print(f"[HDRCHK] {i['level']} {i['code']} {i['file']}:{i['line']} — {i['problem']} — {i['fix']}")
    e = sum(1 for i in items if i["level"] == "ERROR")
    print(f"[HDRCHK] 요약: 파일 {n} · 오류 {e} · 경고 {len(items) - e}")
    return 1 if e else 0


def self_test() -> int:
    ok = True
    samples = {
        "A10_X_0204.cpp": ("/*\n * 소스명   : A10_X_0204.cpp\n * 모듈 약어 : A10\n * 모듈명   : X\n * 기능 요약:\n"
                           " * - f : 무엇\n * 관련 문서:\n * - (없음)\n */\nint f(){return 1;} // 주석\n"),
        "010.x.js": ("// =====\n// 소스명   : 010.x.js\n// 레이어   : Layer 2\n// 모듈명   : X\n// 기능 요약:\n//  - a\n"
                     "// 관련 문서:\n//  - (없음)\n// =====\nconst a = 'http://x'; /* c */\n"),
        "_x.css": "/*\n * 소스명   : _x.css\n * 레이어   : CSS\n * 모듈명   : X\n * 기능 요약:\n *  - a\n * 관련 문서:\n *  - (없음)\n */\n.a{b:url(http://x)}\n",
        "x.py": '"""\n소스명   : x.py\n분류     : 게이트\n모듈명   : X\n기능 요약:\n  - a\n관련 문서:\n  - (없음)\n사용:\n  python x.py\n"""\nX = 1\n',
        "index.html": "<!DOCTYPE html>\n<!--\n 소스명   : index.html\n 레이어   : HTML 셸\n 모듈명   : X\n 기능 요약:\n  - a\n 관련 문서:\n  - (없음)\n-->\n<html></html>\n",
        "x.bat": "@echo off\nREM 소스명   : x.bat\nREM 분류     : 그래프\nREM 모듈명   : X\nREM 기능 요약:\nREM  - a\nREM 관련 문서:\nREM  - (없음)\nREM 사용:\nREM  x.bat\necho hi\n",
        "x.ps1": "<#\n.SYNOPSIS\n 소스명   : x.ps1\n 분류     : 시험\n 모듈명   : X\n 기능 요약:\n  - a\n 관련 문서:\n  - (없음)\n 사용:\n  x.ps1\n#>\nWrite-Host 1\n",
        "x.sh": "#!/bin/sh\n# 소스명   : x.sh\n# 분류     : 훅\n# 모듈명   : X\n# 기능 요약:\n#  - a\n# 관련 문서:\n#  - (없음)\n# 사용:\n#  sh x.sh\necho 1\n",
    }
    global is_tool
    real_is_tool = is_tool
    is_tool = lambda p: p.suffix in TOOL_EXTS  # noqa: E731  (임시 폴더에서는 경로로 판별 불가)
    with tempfile.TemporaryDirectory() as td:
        for name, body in samples.items():
            p = Path(td) / name
            p.write_text(body, encoding="utf-8")
            items: list[dict] = []
            check_file(p, items)
            errs = [i for i in items if i["level"] == "ERROR"]
            print(f"[HDRCHK] SELF-TEST {'PASS' if not errs else 'FAIL'} 표준 {name}" + (f" {errs}" if errs else ""))
            ok &= not errs
        bad = {
            "H01": ("A10_Y_0204.cpp", "int f();\n"),
            "H02": ("A10_Y_0204.cpp", samples["A10_X_0204.cpp"].replace(" * 모듈명   : X\n", "").replace("A10_X", "A10_Y")),
            "H03": ("A10_Y_0204.cpp", samples["A10_X_0204.cpp"]),
            "H04": ("A10_Y_0204.cpp", samples["A10_X_0204.cpp"].replace("A10_X", "A10_Y").replace(" * - f : 무엇", " * [Batch A-2] 이관")),
            "H05": ("A10_Y_0204.cpp", samples["A10_X_0204.cpp"].replace("A10_X", "A10_Y").replace(" * - (없음)", " * - NOPE_0204 §99")),
        }
        for code, (name, body) in bad.items():
            p = Path(td) / name
            p.write_text(body, encoding="utf-8")
            items = []
            check_file(p, items)
            hit = any(i["code"] == code for i in items)
            print(f"[HDRCHK] SELF-TEST {'PASS' if hit else 'FAIL'} {code}")
            ok &= hit
        # 주석 외 변경 판정
        for ext, a, b_same, b_diff in [
            (".cpp", "int f(){return 1;} // x\n", "/* 머리 */\nint f(){return 1;} // y\n", "int f(){return 2;}\n"),
            (".js", "const s='a//b'; // c\n", "// 머리\nconst s='a//b';\n", "const s='a/b';\n"),
            (".css", ".a{b:url(http://x)}\n", "/* m */\n.a{b:url(http://x)}\n", ".a{b:url(http://y)}\n"),
            (".py", '"""old"""\nX = 1  # c\n', '"""new doc"""\nX = 1\n', '"""new"""\nX = 2\n'),
        ]:
            p = Path(td) / f"d{ext}"
            n0 = normalized(p, a)
            r1, r2 = n0 == normalized(p, b_same), n0 != normalized(p, b_diff)
            print(f"[HDRCHK] SELF-TEST {'PASS' if r1 and r2 else 'FAIL'} H09{ext}")
            ok &= r1 and r2
    is_tool = real_is_tool
    print(f"[HDRCHK] SELF-TEST {'통과' if ok else '실패'}")
    return 0 if ok else 1


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="소스 머리 주석 표준 검사(HDRCHK)")
    ap.add_argument("--files", nargs="*")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--diff-base")
    ap.add_argument("--self-test", action="store_true")
    a = ap.parse_args()
    if a.self_test:
        return self_test()
    files = targets(a)
    if not files:
        print("[HDRCHK] 요약: 완성 파일 목록이 비어 있음(0204_019_30 P5부터 추가) — 검사 생략")
        return 0
    items: list[dict] = []
    for p in files:
        if p.is_file():
            check_file(p, items)
            if a.diff_base:
                check_diff(p, a.diff_base, items)
    return report(items, len(files))


if __name__ == "__main__":
    sys.exit(main())
