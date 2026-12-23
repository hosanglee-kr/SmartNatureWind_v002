#!/usr/bin/env python3
"""
소스명   : check_doc_format_0204.py
분류     : 게이트
모듈명   : 계약·스펙·시험 문서 형식 검사 (DOCFMT)
기능 요약:
  - 표준 양식(제목·메타 표·고정 제목·절 번호·개정 이력 절·정형 문구), 시점 태그, 정의 절 대상 코드,
    표준 목차, ADR·T-항목 템플릿, 크기 상한, 문구 중복, README↔AGENTS 문서 집합 일치를 검사
  - 검사 대상은 "완성 문서 목록"(DOCFMT_TARGETS) — 문서 재편이 끝난 문서부터 늘려 간다
관련 문서:
  - 0204_019_31_design DS-02·DS-04·DS-07·DS-08·DS-09·DS-17 (재편 후 .agents/rules/contracts.md 규칙 코드표로 이전)
사용:
  python src/v0204/tools/test_unit/check_doc_format_0204.py            # 완성 문서 목록 검사
  python src/v0204/tools/test_unit/check_doc_format_0204.py --paths <md …> [--json OUT]
  python src/v0204/tools/test_unit/check_doc_format_0204.py --all      # docs/ 아래 L0~L3 전부(재편 진행 확인용)
  python src/v0204/tools/test_unit/check_doc_format_0204.py --self-test

규칙 코드(오류 E / 경고 W):
  F01 E 제목(H1 1개·1행·태그 없음)      F02 E 메타 표 필수 항목          F03 E 고정 제목(AI 빠른 참조 → 목차)
  F04 E 절 번호·제목 단계 일치, H5 이상 금지   F05 E 개정 이력 절 금지   F06 E "버전:" 안내 줄 금지
  F07 W 정의 절(표가 있는 ### 절)에 **대상 코드**: 없음                 F08 E 제목의 시점 태그
  F09 E 본문의 시점 태그(코드 제외)       F10 W 표준 목차와 다름           F11 E ADR·T-항목 템플릿 필수 줄
  S01 W 문서 40KB 초과                   S02 W ## 절 12KB 초과
  D01 E 40자 이상 같은 문장이 2개 문서 이상  D02 E README 문서 목록 ↔ AGENTS.md §2 문서 집합 불일치
출력: `[DOCFMT] <ERROR|WARN> <코드> <파일>:<줄> — <문제> — <고치는 법>`, 끝에 요약. 오류가 있으면 exit 1.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
DOCS = ROOT / "src/v0204/docs"
EXCLUDE_DIRS = ("history", "manual", "introduce", "spec")  # spec = 재편 전 이전 스펙(백업 예정)

# 완성 문서 목록(재편이 끝난 문서만, docs/ 기준 상대 경로) — 0204_019_30 P3·P4에서 문서를 완성할 때마다 추가
DOCFMT_TARGETS: list[str] = [
    "README_0204.md", "CHANGELOG_0204.md",
    "specification/SPEC_0204.md", "specification/API_0204.md", "specification/ADR_0204.md",
    "contracts/FLOW_0204.md", "contracts/STATE_0204.md", "contracts/CONTRACT_0204.md", "contracts/BUDGET_0204.md",
    "verification/TEST_PLAN_0204.md", "verification/TEST_MANUAL_L1_L5_0204.md",
    "verification/TEST_MANUAL_L6_L8_0204.md", "verification/TEST_MANUAL_L9_L11_0204.md",
]

DOC_MAX_KB = 40
H2_MAX_KB = 12
DUP_MIN_LEN = 40

META_KEYS = {"L0": ["계층", "목적"], "L1": ["계층", "목적", "소유 대상", "세트 버전"]}
META_KEYS["L2"] = META_KEYS["L3"] = META_KEYS["L1"]
FIXED_H2 = ["AI 빠른 참조", "목차"]
OWNER_DOCS = {"SPEC_0204.md", "API_0204.md", "FLOW_0204.md", "STATE_0204.md", "CONTRACT_0204.md", "BUDGET_0204.md"}
# 표준 목차(DS-02 §2.a) — 번호 뗀 ## 제목. L2는 현행 번호 유지(D-7)라 검사하지 않음
STANDARD_OUTLINE = {
    "README_0204.md": ["문서 목록·역할·소유 대상", "정의 소유 표", "변경 영향 매트릭스", "계층·폴더 규칙",
                       "모듈↔파일 지도", "기능 → 관련 절 지도", "용어집"],
    "SPEC_0204.md": ["시스템 개요", "하드웨어·핀맵", "모듈 구성", "설정·NVS 스키마", "FE 자산·화면 구성", "명명 규칙"],
    "API_0204.md": ["공통", "System", "Network", "State·Session·Control", "Config·CRUD", "Monitor", "AI",
                    "Upload·OTA·UI", "WebSocket"],
    "TEST_PLAN_0204.md": ["검증 계층", "환경·사전 준비", "게이트·릴리스 게이트", "회귀 매트릭스", "T-항목 카탈로그",
                          "장애 진단"],
}
ADR_ROWS = ["상태", "결정", "근거", "결과·영향", "관련 코드"]

FENCE_RE = re.compile(r"^\s*(```|~~~)")
HEAD_RE = re.compile(r"^(#{1,6})\s+(.+?)\s*$")
NUM_RE = re.compile(r"^(\d+(?:\.\d+)*)\.?\s+(.+)$")
INLINE_CODE_RE = re.compile(r"`+[^`]*`+")
EMOJI_RE = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF\u2B50\u2705\u274C]")
TAG_RES = [
    re.compile(r"\(v\d+\.\d+[^)]*\)"),
    re.compile(r"\bv\d+\.\d+\s*신규"),
    re.compile(r"\((?:Phase|Stage|Batch)\s?[\w.~\-]+[^)]*\)"),
    re.compile(r"\(\s*0204_0\d\d[^)]*\)"),
    re.compile(r"\([0-9a-f]{7}\s*반영\)"),
    re.compile(r"\(신규\)"),
]
VERSION_LINE_RE = re.compile(r"^\s*>?\s*\**\s*버전\s*\**\s*[:：]")
REV_HEAD_RE = re.compile(r"(개정 이력|Revision History)", re.I)
TARGET_CODE_RE = re.compile(r"^\s*\*\*대상 코드\*\*\s*:")


class Findings:
    def __init__(self) -> None:
        self.items: list[dict] = []

    def add(self, level: str, code: str, rel: str, line: int, problem: str, fix: str) -> None:
        self.items.append({"level": level, "code": code, "file": rel, "line": line, "problem": problem, "fix": fix})

    def errors(self) -> int:
        return sum(1 for i in self.items if i["level"] == "ERROR")

    def warns(self) -> int:
        return sum(1 for i in self.items if i["level"] == "WARN")


def layer_of(p: Path) -> str:
    rel = p.resolve().relative_to(DOCS.resolve()).as_posix() if _under(p, DOCS) else p.name
    top = rel.split("/")[0]
    if p.name in ("README_0204.md", "CHANGELOG_0204.md") and "/" not in rel:
        return "L0"
    return {"specification": "L1", "contracts": "L2", "verification": "L3"}.get(top, "L2")


def _under(p: Path, base: Path) -> bool:
    try:
        p.resolve().relative_to(base.resolve())
        return True
    except ValueError:
        return False


def _rel(p: Path) -> str:
    try:
        return p.resolve().relative_to(ROOT.resolve()).as_posix()
    except ValueError:
        return p.as_posix()


def parse(p: Path):
    """(lines, headings[(idx, level, text)], in_code[bool per line])"""
    lines = p.read_text(encoding="utf-8", errors="ignore").splitlines()
    heads, code, fence = [], [], False
    for i, ln in enumerate(lines):
        if FENCE_RE.match(ln):
            fence = not fence
            code.append(True)
            continue
        code.append(fence)
        if not fence:
            m = HEAD_RE.match(ln)
            if m:
                heads.append((i, len(m.group(1)), m.group(2).strip()))
    return lines, heads, code


def _sections(heads, nlines, level):
    out = []
    for k, (i, lv, txt) in enumerate(heads):
        if lv != level:
            continue
        end = next((h[0] for h in heads[k + 1:] if h[1] <= level), nlines)
        out.append((i, end, txt))
    return out


def check_doc(p: Path, f: Findings) -> None:
    rel = _rel(p)
    lines, heads, code = parse(p)
    layer = layer_of(p)
    name = p.name
    # F01
    h1 = [h for h in heads if h[1] == 1]
    if len(h1) != 1 or h1[0][0] != 0:
        f.add("ERROR", "F01", rel, (h1[0][0] + 1) if h1 else 1, f"H1 {len(h1)}개·첫 줄 아님",
              "문서 첫 줄에 `# 제목` 하나만 둔다")
    for i, _, txt in h1:
        if EMOJI_RE.search(txt) or any(r.search(txt) for r in TAG_RES):
            f.add("ERROR", "F01", rel, i + 1, f"제목에 태그·이모지: {txt}", "버전·시점 태그·이모지를 뺀다")
    # F02 메타 표
    keys = META_KEYS[layer]
    meta = set()
    for ln in lines[1:20]:
        m = re.match(r"^\|\s*([^|]+?)\s*\|", ln)
        if m:
            meta.add(m.group(1).strip("* "))
        elif meta and not ln.strip():
            break
    missing = [k for k in keys if k not in meta]
    if missing:
        f.add("ERROR", "F02", rel, 2, f"메타 표 항목 없음: {', '.join(missing)}", "제목 아래 메타 표에 항목을 추가한다")
    h2 = [h for h in heads if h[1] == 2]
    # F03 고정 제목(L1~L3)
    if layer != "L0":
        names = [t for _, _, t in h2]
        idx = [names.index(x) if x in names else -1 for x in FIXED_H2]
        if -1 in idx or idx != sorted(idx) or idx[0] != 0:
            f.add("ERROR", "F03", rel, (h2[0][0] + 1) if h2 else 1, "고정 제목 순서(## AI 빠른 참조 → ## 목차)가 아님",
                  "본문 앞에 `## AI 빠른 참조`, `## 목차`를 이 순서로 둔다(이모지 없음)")
    # F04 절 번호·단계
    if name != "CHANGELOG_0204.md":
        for i, lv, txt in heads:
            if lv >= 5:
                f.add("ERROR", "F04", rel, i + 1, f"H{lv} 제목", "H4까지만 쓴다")
                continue
            if lv == 1 or (lv == 2 and txt in FIXED_H2):
                continue
            m = NUM_RE.match(txt)
            if lv in (2, 3, 4) and m:
                depth = m.group(1).count(".") + 1
                if depth != lv - 1:
                    f.add("ERROR", "F04", rel, i + 1, f"절 번호 {m.group(1)}와 제목 단계 H{lv} 불일치",
                          f"번호 깊이 {depth} → H{depth + 1}로")
            elif lv == 2 and layer != "L0" and not txt.startswith(("ADR-", "T-")):
                f.add("ERROR", "F04", rel, i + 1, f"번호 없는 ## 제목: {txt}", "`## N. 제목` 형식으로")
    # F05·F06
    for i, lv, txt in heads:
        if REV_HEAD_RE.search(txt):
            f.add("ERROR", "F05", rel, i + 1, "개정 이력 절", "이력은 CHANGELOG_0204.md·history/로 옮긴다")
    for i, ln in enumerate(lines):
        if not code[i] and VERSION_LINE_RE.match(ln):
            f.add("ERROR", "F06", rel, i + 1, "\"버전:\" 안내 줄", "삭제(메타 표 `세트 버전`이 대신함)")
    # F08·F09 시점 태그
    head_idx = {h[0] for h in heads}
    for i, ln in enumerate(lines):
        if code[i]:
            continue
        scan = INLINE_CODE_RE.sub(" ", ln)
        m = next((r.search(scan) for r in TAG_RES if r.search(scan)), None)
        if m:
            c = "F08" if i in head_idx else "F09"
            f.add("ERROR", c, rel, i + 1, f"시점 태그 \"{m.group(0)}\"", "태그를 지우고 경위는 CHANGELOG에")
    # F07 정의 절 대상 코드(경고)
    if name in OWNER_DOCS:
        for s, e, txt in _sections(heads, len(lines), 3):
            body = lines[s + 1:e]
            if any(b.lstrip().startswith("|") for b in body) and not any(TARGET_CODE_RE.match(b) for b in body):
                f.add("WARN", "F07", rel, s + 1, f"표가 있는 절에 대상 코드 줄 없음: {txt}",
                      "정의 절이면 `**대상 코드**: …` 줄을 추가")
    # F10 표준 목차(경고)
    if name in STANDARD_OUTLINE:
        got = [NUM_RE.match(t).group(2) for _, _, t in h2 if NUM_RE.match(t)]
        if got != STANDARD_OUTLINE[name]:
            f.add("WARN", "F10", rel, (h2[0][0] + 1) if h2 else 1, f"표준 목차와 다름: {got}",
                  f"표준 목차 {STANDARD_OUTLINE[name]}")
    # F11 템플릿
    if name == "ADR_0204.md":
        for s, e, txt in _sections(heads, len(lines), 3):
            if not txt.startswith("ADR-"):
                continue
            rows = {re.match(r"^\|\s*([^|]+?)\s*\|", b).group(1).strip("* ") for b in lines[s + 1:e]
                    if re.match(r"^\|\s*([^|]+?)\s*\|", b)}
            miss = [r for r in ADR_ROWS if r not in rows]
            if miss:
                f.add("ERROR", "F11", rel, s + 1, f"ADR 템플릿 행 없음: {', '.join(miss)}", "ADR 표에 행을 추가")
    if name.startswith("TEST_MANUAL"):
        for s, e, txt in _sections(heads, len(lines), 3):
            if not re.match(r"T-\d+", txt):
                continue
            body = lines[s + 1:e]
            need = [k for k, r in (("구분", r"^\s*\*\*구분\*\*\s*:"), ("대상 코드", TARGET_CODE_RE.pattern))
                    if not any(re.match(r, b) for b in body)]
            if need:
                f.add("ERROR", "F11", rel, s + 1, f"T-항목 템플릿 줄 없음: {', '.join(need)}",
                      "`**구분**: 수동|미구현` · `**대상 코드**:` 줄을 추가")
    # S01·S02
    if layer != "L0":
        kb = p.stat().st_size / 1024
        if kb > DOC_MAX_KB:
            f.add("WARN", "S01", rel, 1, f"문서 {kb:.1f}KB > {DOC_MAX_KB}KB", "분할 검토")
        for s, e, txt in _sections(heads, len(lines), 2):
            skb = len("\n".join(lines[s:e]).encode("utf-8")) / 1024
            if skb > H2_MAX_KB:
                f.add("WARN", "S02", rel, s + 1, f"\"## {txt[:30]}\" {skb:.1f}KB > {H2_MAX_KB}KB", "분할 검토")


def check_dup(paths: list[Path], f: Findings) -> None:
    seen: dict[str, tuple[str, int]] = {}
    for p in paths:
        lines, heads, code = parse(p)
        head_idx = {h[0] for h in heads}
        reported = set()
        for i, ln in enumerate(lines):
            s = ln.strip()
            if code[i] or i in head_idx or s.startswith("|") or len(s) < DUP_MIN_LEN:
                continue
            key = re.sub(r"\s+", " ", s)
            if key in seen and seen[key][0] != _rel(p) and key not in reported:
                f.add("ERROR", "D01", _rel(p), i + 1, f"같은 문장이 {seen[key][0]}:{seen[key][1]}에도 있음",
                      "한 곳(소유 문서)에만 두고 다른 곳은 링크로")
                reported.add(key)
            seen.setdefault(key, (_rel(p), i + 1))


def check_map_sync(f: Findings, readme: Path, agents: Path) -> None:
    if not readme.is_file() or not agents.is_file():
        return
    rt = readme.read_text(encoding="utf-8", errors="ignore")
    m = re.search(r"^## 1\.[^\n]*\n(.*?)(?=^## )", rt, re.S | re.M)
    at = agents.read_text(encoding="utf-8", errors="ignore")
    m2 = re.search(r"^## 2\.[^\n]*\n(.*?)(?=^## )", at, re.S | re.M)
    if not m or not m2:
        return
    pat = re.compile(r"([A-Z][A-Z_0-9]*_0204\.md)")
    a, b = set(pat.findall(m.group(1))), set(pat.findall(m2.group(1)))
    if a != b:
        f.add("ERROR", "D02", _rel(readme), 1, f"README만: {sorted(a - b)} · AGENTS만: {sorted(b - a)}",
              "README 문서 목록과 AGENTS.md §2 라우팅 표의 문서 집합을 맞춘다")


def targets(args) -> list[Path]:
    if args.paths:
        return [Path(x) if Path(x).is_absolute() else ROOT / x for x in args.paths]
    if args.all:
        return sorted(p for p in DOCS.rglob("*.md")
                      if not any(part in EXCLUDE_DIRS for part in p.relative_to(DOCS).parts[:-1]))
    return [DOCS / t for t in DOCFMT_TARGETS]


def run(paths: list[Path], with_map: bool = True) -> Findings:
    f = Findings()
    for p in paths:
        if p.is_file():
            check_doc(p, f)
    check_dup([p for p in paths if p.is_file()], f)
    if with_map:
        check_map_sync(f, DOCS / "README_0204.md", ROOT / "AGENTS.md")
    return f


def report(f: Findings, n: int) -> None:
    for i in f.items:
        print(f"[DOCFMT] {i['level']} {i['code']} {i['file']}:{i['line']} — {i['problem']} — {i['fix']}")
    print(f"[DOCFMT] 요약: 문서 {n} · 오류 {f.errors()} · 경고 {f.warns()}")


def self_test() -> int:
    """규칙마다 위반 문서를 만들어 검출되는지, 표준 문서가 오류 0인지 확인."""
    global DOCS
    good = """# API 명세

| 항목 | 값 |
|---|---|
| 계층 | L1 스펙 |
| 목적 | 시험 |
| 소유 대상 | 엔드포인트 |
| 세트 버전 | CHANGELOG |

## AI 빠른 참조
| 이럴 때 | 볼 절 |
|---|---|

## 목차
- 1

## 1. 공통
### 1.1 오류
**대상 코드**: `W10_Web_Util_0204.cpp`

| 코드 | 뜻 |
|---|---|
"""
    cases = {
        "F01": good.replace("# API 명세", "# API 명세 (v2.3)"),
        "F02": good.replace("| 소유 대상 | 엔드포인트 |\n", ""),
        "F03": good.replace("## AI 빠른 참조", "## 🔍 AI 빠른 참조"),
        "F04": good.replace("### 1.1 오류", "## 1.1 오류"),
        "F05": good + "\n## 9. 개정 이력\n",
        "F06": good.replace("## 1. 공통", "> 버전: 개정 이력 첫 행\n\n## 1. 공통"),
        "F07": good.replace("**대상 코드**: `W10_Web_Util_0204.cpp`\n", ""),
        "F08": good.replace("### 1.1 오류", "### 1.1 오류 (Stage 10)"),
        "F09": good.replace("| 코드 | 뜻 |", "본문 (Phase 3) 설명\n\n| 코드 | 뜻 |"),
        "F10": good,
        "S01": good + ("가" * 15000),
        "S02": good + "\n" + ("나" * 4500),
    }
    ok = True
    with tempfile.TemporaryDirectory() as td:
        DOCS = Path(td)
        spec = Path(td) / "specification"
        spec.mkdir()
        p = spec / "API_0204.md"
        p.write_text(good, encoding="utf-8")
        f = run([p], with_map=False)
        errs = [i for i in f.items if i["level"] == "ERROR"]
        if errs:
            ok = False
            print(f"[DOCFMT] SELF-TEST FAIL 표준 문서에 오류: {errs}")
        for code, text in cases.items():
            p.write_text(text, encoding="utf-8")
            f = run([p], with_map=False)
            hit = any(i["code"] == code for i in f.items)
            print(f"[DOCFMT] SELF-TEST {'PASS' if hit else 'FAIL'} {code}")
            ok &= hit
        adr = spec / "ADR_0204.md"
        adr.write_text(good.replace("## 1. 공통\n### 1.1 오류", "## 1. 결정\n### ADR-1 위임 모델\n| 상태 | 유효 |"),
                       encoding="utf-8")
        hit = any(i["code"] == "F11" for i in run([adr], with_map=False).items)
        print(f"[DOCFMT] SELF-TEST {'PASS' if hit else 'FAIL'} F11(ADR)")
        ok &= hit
        q = Path(td) / "B.md"
        line = "이 문장은 두 문서에 똑같이 들어 있어 중복으로 검출되어야 하는 충분히 긴 정형 문구입니다."
        p.write_text(good + "\n" + line + "\n", encoding="utf-8")
        q.write_text(good + "\n" + line + "\n", encoding="utf-8")
        hit = any(i["code"] == "D01" for i in run([p, q], with_map=False).items)
        print(f"[DOCFMT] SELF-TEST {'PASS' if hit else 'FAIL'} D01")
        ok &= hit
        rd = Path(td) / "README_0204.md"
        ag = Path(td) / "AGENTS.md"
        rd.write_text("# R\n\n## 1. 문서 목록\n| `API_0204.md` |\n| `SPEC_0204.md` |\n\n## 2. x\n", encoding="utf-8")
        ag.write_text("# A\n\n## 2. 문서 맵\n| `API_0204.md` |\n\n## 3. y\n", encoding="utf-8")
        f = Findings()
        check_map_sync(f, rd, ag)
        hit = any(i["code"] == "D02" for i in f.items)
        print(f"[DOCFMT] SELF-TEST {'PASS' if hit else 'FAIL'} D02")
        ok &= hit
    print(f"[DOCFMT] SELF-TEST {'통과' if ok else '실패'}")
    return 0 if ok else 1


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="계약·스펙·시험 문서 형식 검사(DOCFMT)")
    ap.add_argument("--paths", nargs="*")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--json")
    ap.add_argument("--self-test", action="store_true")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    paths = targets(args)
    if not paths:
        print("[DOCFMT] 요약: 완성 문서 목록이 비어 있음(0204_019_30 P3부터 추가) — 검사 생략")
        return 0
    f = run(paths)
    report(f, len(paths))
    if args.json:
        Path(args.json).write_text(json.dumps(f.items, ensure_ascii=False, indent=1), encoding="utf-8")
    return 1 if f.errors() else 0


if __name__ == "__main__":
    sys.exit(main())
