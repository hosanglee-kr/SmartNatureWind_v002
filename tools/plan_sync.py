#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tools/plan_sync.py — Agent SOP §7.2 / §7.5 지원 도구 (0204_019_23 DS-07, BL-022)

사용법:
  python tools/plan_sync.py <plan_checklist.md>              # §0 커밋 열 생성 결과 출력 (파일 무변경)
  python tools/plan_sync.py <plan_checklist.md> --write      # §0 커밋 열 갱신
  python tools/plan_sync.py <plan_checklist.md> --check      # 불일치만 보고 (불일치 시 종료 코드 1)
  python tools/plan_sync.py --lint-range <A..B>              # 커밋 trailer 검사 (오류 시 종료 코드 1)

trailer 파싱:
  - git 내장 %(trailers)는 trailer 블록과 Co-Authored-By 사이 빈 줄이 있으면 인식하지 못하므로
    커밋 본문의 줄(`^Refs:` 등)을 직접 파싱한다 (SOP §7.2 조회 명령 `--grep='^Refs:'`와 동일 기준).
  - Refs : 쉼표·공백 구분 목록 (예: `0204_019_10, 0204_019_20`) 또는 `none`
  - Phase: `Pk` · `Pa-Pb`(범위) · `Pa, Pb` · `—`(없음) · 문서 단계 `prd`·`design`·`plan`(SOP §3 Phase 1·2, P0 이전 — §0 집계 제외)
           — 적용본 §P P-12. `Refs: none` 커밋은 Phase 검사를 하지 않는다(SOP §7.1 Phase는 그룹 커밋 필수).

검사 시작점·예외 (lint):
  - 적용본 §0 `trailer_since` 값(커밋 해시) 이전 커밋은 검사하지 않는다 (SOP 도입 이전 이력).
  - tools/trailer_lint_allow.txt 의 `<해시> <사유>` 줄에 있는 커밋은 제외한다.
표준 라이브러리만 사용, git CLI 필요.
"""

import argparse
import re
import subprocess
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

ROOT = Path(__file__).resolve().parent.parent
SOP_APPLIED = ROOT / "src" / "v0204" / "impl_plan" / "Impl_method" / "0204_Impl_method_R007.md"
IMPL_PLAN = ROOT / "src" / "v0204" / "impl_plan"
ALLOW_FILE = Path(__file__).resolve().parent / "trailer_lint_allow.txt"

TRAILER_RE = re.compile(r"^(Refs|Phase|Design|Req|Doc-Rev):[ \t]*(.*?)\s*$", re.M)
REFS_VALUE_RE = re.compile(r"^(none|\d{4}_\d{3}(_\d{2})?)$")
PHASE_TOKEN_RE = re.compile(r"^P(\d+)(?:\s*[-~]\s*P(\d+))?$")
NO_PHASE = {"—", "-", "–", "none", ""}
DOC_STAGES = {"prd", "design", "plan"}  # SOP §3 Phase 1·2 문서 단계 (P0 이전)


# ------------------------------------------------------------------
# git
# ------------------------------------------------------------------
def git(*args):
    r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if r.returncode != 0:
        raise RuntimeError(f"git {' '.join(args)} 실패: {r.stderr.strip()}")
    return r.stdout


def read_commits(rev_args):
    """rev_args 범위의 무병합 커밋 → [{hash, short, subject, refs[], phases[], raw_phase}] (오래된 순)."""
    out = git("log", "--reverse", "--no-merges", "--format=%H%x1f%h%x1f%s%x1f%B%x1e", *rev_args)
    commits = []
    for rec in out.split("\x1e"):
        rec = rec.strip("\n")
        if not rec.strip():
            continue
        h, short, subject, body = (rec.split("\x1f", 3) + ["", "", "", ""])[:4]
        tr = {}
        for k, v in TRAILER_RE.findall(body):
            tr.setdefault(k, v)  # 첫 값 사용
        commits.append({
            "hash": h.strip(), "short": short.strip(), "subject": subject.strip(),
            "has_refs": "Refs" in tr, "refs_raw": tr.get("Refs", ""), "refs": split_list(tr.get("Refs", "")),
            "has_phase": "Phase" in tr, "raw_phase": tr.get("Phase", ""),
        })
    return commits


def split_list(v):
    return [x for x in re.split(r"[,\s]+", v.strip()) if x]


def parse_phases(raw):
    """'P1-P4' → ['P1','P2','P3','P4'], 'P3, P4' → ['P3','P4'], '—' → []. 형식 오류 시 None."""
    raw = (raw or "").strip()
    if raw in NO_PHASE or raw.lower() in DOC_STAGES:
        return []
    phases = []
    for tok in [t.strip() for t in raw.split(",") if t.strip()]:
        m = PHASE_TOKEN_RE.match(tok)
        if not m:
            return None
        a = int(m.group(1))
        b = int(m.group(2)) if m.group(2) else a
        phases += [f"P{i}" for i in range(min(a, b), max(a, b) + 1)]
    return phases


# ------------------------------------------------------------------
# plan_checklist §0
# ------------------------------------------------------------------
def plan_refs_key(path, text):
    m = re.search(r"^\|\s*Refs 키\s*\|\s*`([^`]+)`", text, re.M)
    if m:
        return m.group(1)
    m = re.match(r"^(\d{4})_(\d{3})_(\d)(\d)_plan_checklist", path.name)
    if m:
        return f"{m.group(1)}_{m.group(2)}_{m.group(3)}0"
    m = re.match(r"^(\d{4})_(\d{3})_plan_checklist", path.name)
    if m:
        return f"{m.group(1)}_{m.group(2)}"
    raise ValueError(f"Refs 키를 결정할 수 없음: {path.name}")


def section0_rows(text):
    """§0 표의 단계 행 → [(line_index, phase_key, cells)]"""
    lines = text.split("\n")
    rows, in0 = [], False
    for i, line in enumerate(lines):
        if line.startswith("## "):
            in0 = line.startswith("## §0")
            continue
        if in0 and re.match(r"^\|\s*P\d+", line):
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            key = re.match(r"P\d+", cells[0]).group(0)
            rows.append((i, key, cells))
    return lines, rows


def commit_cell(cs):
    if not cs:
        return "—"
    if len(cs) == 1:
        return f"`{cs[0]['short']}` (1건)"
    return f"`{cs[0]['short']}`..`{cs[-1]['short']}` ({len(cs)}건)"


def run_plan(path, write, check):
    text = path.read_text(encoding="utf-8")
    key = plan_refs_key(path, text)
    commits = [c for c in read_commits(["--all", f"--grep=^Refs:.*{key}"]) if key in c["refs"]]
    lines, rows = section0_rows(text)
    if not rows:
        print(f"[plan_sync] §0 단계 표를 찾지 못함: {path}")
        return 1
    plan_phases = {k for _, k, _ in rows}
    by_phase = {k: [] for k in plan_phases}
    unknown = []
    for c in commits:
        ph = parse_phases(c["raw_phase"])
        if ph is None:
            unknown.append((c, f"Phase 형식 오류 '{c['raw_phase']}'"))
            continue
        for p in ph:
            if p in by_phase:
                by_phase[p].append(c)
            else:
                unknown.append((c, f"§0에 없는 Phase {p}"))
    print(f"[plan_sync] {path.name} — Refs 키 `{key}`, 커밋 {len(commits)}건")
    mismatch = 0
    for i, k, cells in rows:
        new = commit_cell(by_phase[k])
        cur = cells[-1]
        same = cur == new
        mismatch += 0 if same else 1
        print(f"  {k:<3} 현재: {cur or '(빈칸)'}\n      생성: {new}{'' if same else '   <- 다름'}")
        if write and not same:
            cells[-1] = new
            lines[i] = "| " + " | ".join(cells) + " |"
    for c, why in unknown:
        print(f"  [경고] {c['short']} {why}: {c['subject'][:60]}")
    if write:
        path.write_text("\n".join(lines), encoding="utf-8", newline="")
        print(f"[plan_sync] --write: {mismatch}행 갱신")
        return 0
    if check and (mismatch or unknown):
        print(f"[plan_sync] --check: 불일치 {mismatch}행, 경고 {len(unknown)}건")
        return 1
    return 0


# ------------------------------------------------------------------
# lint
# ------------------------------------------------------------------
def trailer_since():
    if not SOP_APPLIED.exists():
        return None
    m = re.search(r"^\|\s*`trailer_since`\s*\|[^|]*\|\s*`([0-9a-f]{7,40})`", SOP_APPLIED.read_text(encoding="utf-8"), re.M)
    return m.group(1) if m else None


def allow_list():
    if not ALLOW_FILE.exists():
        return {}
    out = {}
    for line in ALLOW_FILE.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            h, _, why = line.partition(" ")
            out[h] = why.strip()
    return out


def find_plan_phases(ref):
    """Refs 값 → 해당 plan_checklist §0 단계 집합 (없으면 None)."""
    m = re.match(r"^(\d{4})_(\d{3})(?:_(\d{2}))?$", ref)
    if not m:
        return None
    gdir = IMPL_PLAN / f"{m.group(1)}_{m.group(2)}"
    for p in sorted(gdir.glob("*plan_checklist*.md")):
        try:
            text = p.read_text(encoding="utf-8")
            if plan_refs_key(p, text) == ref:
                return {k for _, k, _ in section0_rows(text)[1]}
        except Exception:
            continue
    return None


def run_lint(rng, since_arg):
    since = since_arg or trailer_since()
    a, _, b = rng.partition("..")
    rev = [b or "HEAD", f"^{a}"] if a else [b or "HEAD"]
    if since:
        rev.append(f"^{since}^")
    allow = allow_list()
    commits = read_commits(rev)
    errors, warns, skipped = [], [], []
    for c in commits:
        if any(c["hash"].startswith(h) for h in allow):
            skipped.append(c)
            continue
        tag = f"{c['short']} {c['subject'][:60]}"
        if not c["has_refs"]:
            errors.append(f"{tag}: Refs 없음")
            continue
        bad = [v for v in c["refs"] if not REFS_VALUE_RE.match(v)]
        if bad or not c["refs"]:
            errors.append(f"{tag}: Refs 형식 오류 {bad or '(빈 값)'}")
            continue
        group = [v for v in c["refs"] if v != "none"]
        if not group:
            continue  # Refs: none — Phase 검사 대상 아님
        ph = parse_phases(c["raw_phase"])
        if not c["has_phase"]:
            errors.append(f"{tag}: 그룹 커밋에 Phase 없음")
            continue
        if ph is None:
            errors.append(f"{tag}: Phase 형식 오류 '{c['raw_phase']}'")
            continue
        for ref in group:
            plan = find_plan_phases(ref)
            if plan is not None:
                for p in ph:
                    if p not in plan:
                        warns.append(f"{tag}: Phase {p}가 {ref} plan §0에 없음")
    print(f"[plan_sync] lint {rng} (시작점 {since or '없음'}) — 검사 {len(commits) - len(skipped)}건, 예외 {len(skipped)}건")
    for e in errors:
        print(f"  [오류] {e}")
    for w in warns:
        print(f"  [경고] {w}")
    print(f"[plan_sync] 오류 {len(errors)} · 경고 {len(warns)}")
    return 1 if errors else 0


def main():
    ap = argparse.ArgumentParser(description="Agent SOP plan_sync (§7.2 커밋 열 생성 · §7.5 trailer 검사)")
    ap.add_argument("plan", nargs="?", help="plan_checklist 경로")
    ap.add_argument("--write", action="store_true", help="§0 커밋 열 갱신")
    ap.add_argument("--check", action="store_true", help="불일치만 보고 (종료 코드 1)")
    ap.add_argument("--lint-range", metavar="A..B", help="커밋 trailer 검사 범위")
    ap.add_argument("--since", help="검사 시작 커밋 (기본: 적용본 §0 trailer_since)")
    args = ap.parse_args()
    if args.lint_range:
        return run_lint(args.lint_range, args.since)
    if not args.plan:
        ap.error("plan 경로 또는 --lint-range 필요")
    path = Path(args.plan)
    if not path.is_absolute():
        path = (Path.cwd() / path).resolve()
    return run_plan(path, args.write, args.check)


if __name__ == "__main__":
    sys.exit(main())
