#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
소스명   : progress_audit.py
분류     : 운영
모듈명   : 진행 현황·백로그 점검 도구(Agent SOP §8.5·§8.6)
기능 요약:
  - 진행 현황·백로그 파일을 수정하지 않고 불일치 목록과 집계값만 출력(반영은 에이전트가 근거 확인 후)
  - 그룹 누락: impl_plan/<ver>_<그룹> 폴더 ↔ 진행 현황 레지스트리 행
  - 체크박스: 그룹별 `- [ ]`/`- [x]` 집계(코드 블록 내부 제외)
  - 백로그 재판정(--run-checks): 미해소 BL 검증 명령 실행(단일 grep/ls/wc 명령 + 기대값 형식만)
  - 집계: 미해소 BL 우선순위별·DEC 건수 ↔ 대시보드 '백로그 미해소' 값, 레지스트리 BL/DEC ID가 백로그 미해소 표에 있는지
  - 표준 라이브러리만 사용
관련 문서:
  - (없음)
사용:
  python tools/progress_audit.py [--run-checks]
  python tools/progress_audit.py --check        (CI: 그룹 누락·없는 ID 참조만 경고, 항상 exit 0)
"""

import argparse
import re
import shutil
import subprocess
import sys
from pathlib import Path

try:
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
except Exception:
    pass

ROOT = Path(__file__).resolve().parent.parent
IMPL = ROOT / "src" / "v0204" / "impl_plan"
ID_RE = re.compile(r"\b(BL-\d{3}|DEC-\d{2})\b")
SAFE_HEAD = {"grep", "ls", "wc", "head", "test"}


def latest(pattern):
    files = sorted(IMPL.glob(pattern))
    if not files:
        raise SystemExit(f"[progress_audit] 파일 없음: {pattern}")
    return files[-1]


def sections(text):
    """'## N.' 헤더 기준 절 분할 → {번호: 본문}"""
    out, cur, buf = {}, None, []
    for line in text.split("\n"):
        m = re.match(r"^##\s+(\d+)\.", line)
        if m:
            if cur:
                out[cur] = "\n".join(buf)
            cur, buf = m.group(1), []
        elif cur:
            buf.append(line)
    if cur:
        out[cur] = "\n".join(buf)
    return out


def table_rows(block, prefix):
    return [[c.strip() for c in l.strip().strip("|").split("|")] for l in block.split("\n") if l.startswith(prefix)]


def strip_code(text):
    """줄 맨 앞 ``` 펜스 사이(코드 블록)를 제거. 본문 인라인 ```는 펜스로 보지 않는다."""
    out, fenced = [], False
    for line in text.split("\n"):
        if line.lstrip().startswith("```"):
            fenced = not fenced
            continue
        if not fenced:
            out.append(line)
    return "\n".join(out)


# ------------------------------------------------------------------
def audit(run_checks, ci):
    prog_path, back_path = latest("*_impl_progress_*.md"), latest("*_impl_backlog_*.md")
    prog, back = prog_path.read_text(encoding="utf-8"), back_path.read_text(encoding="utf-8")
    ps, bs = sections(prog), sections(back)
    warn = []

    # --- 레지스트리 (진행 현황 §2, (그룹, 작업 단위) 다중 행 지원)
    s2 = ps.get("2", "")
    headers = table_rows(s2, "| 그룹 ")
    bl_col = headers[0].index("BL/DEC") if headers and "BL/DEC" in headers[0] else 7
    reg = table_rows(s2, "| [`")
    reg_rows = [(re.search(r"`([^`]+)`", r[0]).group(1), r) for r in reg]
    reg_groups = {g for g, _ in reg_rows}
    dirs = sorted(p.name for p in IMPL.iterdir() if p.is_dir() and re.match(r"^\d{4}_\d{3}$", p.name))
    missing = [d for d in dirs if d not in reg_groups]
    extra = sorted(g for g in reg_groups if g not in dirs)
    print(f"[1] 그룹: 폴더 {len(dirs)} · 레지스트리 {len(reg_groups)} (행 {len(reg_rows)})")
    for d in missing:
        warn.append(f"레지스트리 누락 그룹: {d}")
    for g in extra:
        warn.append(f"폴더 없는 레지스트리 그룹: {g}")

    # --- 백로그 (§1 미해소, §2 결정 대기, §4 해소)
    open_bl = {r[0].strip("`"): r for r in table_rows(bs.get("1", ""), "| `BL-")}
    open_dec = {r[0].strip("`"): r for r in table_rows(bs.get("2", ""), "| `DEC-")}
    resolved = {r[0].strip("`") for r in table_rows(bs.get("4", ""), "| `BL-") + table_rows(bs.get("4", ""), "| `DEC-")}
    pri = {"P1": 0, "P2": 0, "P3": 0}
    for r in open_bl.values():
        if len(r) > 2 and r[2] in pri:
            pri[r[2]] += 1
    agg = f"P1 {pri['P1']} · P2 {pri['P2']} · P3 {pri['P3']} · DEC {len(open_dec)}"
    m = re.search(r"\|\s*백로그 미해소\s*\|\s*\*\*([^*]+)\*\*", ps.get("1", ""))
    dash = m.group(1).strip() if m else "(없음)"
    print(f"[8] 백로그 집계: {agg} / 대시보드: {dash}{'' if dash == agg else '   <- 다름'}")
    if dash != agg and not ci:
        warn.append(f"대시보드 미해소 집계 불일치: {dash} ≠ {agg}")

    # --- ID 참조 (레지스트리 BL/DEC 열 — 헤더 기반 자동 탐색)
    for g, r in reg_rows:
        col = r[bl_col] if len(r) > bl_col else ""
        live = re.sub(r"\([^)]*\)", "", col)  # 괄호 안(이력 설명)은 제외
        for i in ID_RE.findall(live):
            if i in open_bl or i in open_dec:
                continue
            warn.append(f"{g}: 레지스트리 참조 {i} — 백로그 미해소에 없음{' (해소 이력에 있음)' if i in resolved else ''}")
    referenced = set(ID_RE.findall(s2))
    for i in list(open_bl) + list(open_dec):
        if i not in referenced and not ci:
            print(f"    참고: 미해소 {i}는 레지스트리에서 참조되지 않음 (그룹 '—' 항목일 수 있음)")

    # --- 체크박스 (그룹 폴더별)
    if not ci:
        print("[2] 체크박스 (미체크/체크):")
        for d in dirs:
            u = c = 0
            for f in (IMPL / d).glob("*.md"):
                t = strip_code(f.read_text(encoding="utf-8"))
                u += len(re.findall(r"^\s*- \[ \]", t, re.M))
                c += len(re.findall(r"^\s*- \[x\]", t, re.M))
            print(f"    {d}: {u}/{c}{'   <- 미체크' if u else ''}")

    # --- 검증 명령 실행
    if run_checks:
        run_backlog_checks(open_bl)

    print(f"[결과] 경고 {len(warn)}건")
    for w in warn:
        print(f"  [경고] {w}")
    return 0


def run_backlog_checks(open_bl):
    bash = shutil.which("bash")
    print("[4] 백로그 검증 명령:")
    for i, r in open_bl.items():
        cell = (r[4] if len(r) > 4 else "").replace("\\|", "|")
        m = re.search(r"`([^`]+)`\s*→\s*(≥\s*)?(\d+)", cell)
        if not m:
            print(f"    {i}: 수동 (자동 판정 형식 아님)")
            continue
        cmd, ge, exp = m.group(1), bool(m.group(2)), int(m.group(3))
        heads = [seg.strip().split()[0] for seg in cmd.split("|") if seg.strip()]
        if not bash or any(h not in SAFE_HEAD for h in heads) or re.search(r"[;&>`$]", cmd):
            print(f"    {i}: 수동 (허용되지 않은 명령: {cmd[:50]})")
            continue
        out = subprocess.run([bash, "-c", cmd], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
        text = out.stdout.strip()
        if not text:
            val = 0  # 출력 없음 (grep 미일치·ls 대상 없음)
        else:
            try:
                val = int(text.split()[-1])  # grep -c / wc -l 형식
            except ValueError:
                val = len([l for l in text.splitlines() if l.strip()])  # 목록 출력(grep -rl 등) → 줄 수
        ok = val >= exp if ge else val == exp
        print(f"    {i}: {val} (기대 {'≥' if ge else '='}{exp}) → {'해소 조건 충족' if ok else '미해소 유지'}")


def main():
    ap = argparse.ArgumentParser(description="Agent SOP 진행 현황·백로그 점검 (§8.5·§8.6)")
    ap.add_argument("--run-checks", action="store_true", help="미해소 BL 검증 명령 실행")
    ap.add_argument("--check", action="store_true", help="CI 모드: 그룹 누락·없는 ID 참조만 경고, 종료 코드 0")
    args = ap.parse_args()
    return audit(args.run_checks, args.check)


if __name__ == "__main__":
    sys.exit(main())
