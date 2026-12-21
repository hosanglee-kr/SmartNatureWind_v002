#!/usr/bin/env python3
"""
check_js_syntax_0204.py — v0204 FE JavaScript 구문 검사 (0204_017 DS-04, 읽기 전용)

[검사 대상]
  --src  : src/v0204/fe/src/html_v0204/js/**/*.js 원본 전수 (`node --check`)
  --dist : src/v0204/fe/dist/html_v0204/*.js.gz 배포본을 해제해 `node --check`
           (해제본은 작업 폴더에 `.js` 확장자로 기록 — `.mjs`/`.cjs` 금지, 해석 모드 고정)

[종료 코드]
  0 : 전부 PASS
  1 : 구문 오류·Gzip 손상·대상 부재·node 미설치 (CI/정적 게이트에서는 node 필수)

[사용]
  python src/v0204/tools/test_unit/check_js_syntax_0204.py --src
  python src/v0204/tools/test_unit/check_js_syntax_0204.py --dist [--work-dir <path>]
"""
from __future__ import annotations

import argparse
import gzip
import shutil
import subprocess
import sys
from pathlib import Path

TAG = "[check_js_syntax_0204]"
TOOLS_DIR = Path(__file__).resolve().parents[1]          # src/v0204/tools
V0204_DIR = TOOLS_DIR.parent                              # src/v0204
SRC_JS_DIR = V0204_DIR / "fe" / "src" / "html_v0204" / "js"
DIST_HTML_DIR = V0204_DIR / "fe" / "dist" / "html_v0204"
DEFAULT_WORK_DIR = TOOLS_DIR / ".tmp" / "latest_unit" / "js_dist"


def _node() -> str | None:
    return shutil.which("node")


def _node_check(node: str, path: Path) -> tuple[bool, str]:
    proc = subprocess.run([node, "--check", str(path)], capture_output=True,
                          text=True, encoding="utf-8", errors="replace")
    msg = (proc.stderr or proc.stdout).strip()
    return proc.returncode == 0, msg


def check_src(node: str) -> int:
    files = sorted(SRC_JS_DIR.rglob("*.js"))
    if not files:
        print(f"{TAG} [FAIL] 원본 JS 없음: {SRC_JS_DIR}")
        return 1
    fails = 0
    for f in files:
        ok, msg = _node_check(node, f)
        if not ok:
            fails += 1
            print(f"{TAG} [FAIL] {f.relative_to(V0204_DIR)}\n{msg}\n")
    print(f"{TAG} --src: {len(files)}개 중 {len(files) - fails}개 PASS, {fails}개 FAIL")
    return 1 if fails else 0


def check_dist(node: str, work_dir: Path) -> int:
    files = sorted(DIST_HTML_DIR.glob("*.js.gz"))
    if not files:
        print(f"{TAG} [FAIL] 배포본 .js.gz 없음: {DIST_HTML_DIR} (pio_gzip_0204.py 선실행 필요)")
        return 1
    if work_dir.exists():
        shutil.rmtree(work_dir)
    work_dir.mkdir(parents=True, exist_ok=True)
    fails = 0
    for gz in files:
        out = work_dir / gz.name[:-3]          # app_core_0204.js
        try:
            data = gzip.decompress(gz.read_bytes())
        except (OSError, EOFError) as e:
            fails += 1
            print(f"{TAG} [FAIL] Gzip 손상: {gz.name} ({e})")
            continue
        out.write_bytes(data)
        ok, msg = _node_check(node, out)
        size = len(data)
        if ok:
            print(f"{TAG} [PASS] {gz.name} → {out.name} ({size:,} B)")
        else:
            fails += 1
            print(f"{TAG} [FAIL] {gz.name} ({size:,} B)\n{msg}\n")
    print(f"{TAG} --dist: {len(files)}개 중 {len(files) - fails}개 PASS, {fails}개 FAIL")
    return 1 if fails else 0


def main() -> int:
    if sys.platform == "win32":
        try:
            sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
        except Exception:
            pass
    ap = argparse.ArgumentParser(description="v0204 FE JS 구문 검사 (node --check)")
    ap.add_argument("--src", action="store_true", help="원본 js/**/*.js 검사")
    ap.add_argument("--dist", action="store_true", help="배포본 *.js.gz 해제 후 검사")
    ap.add_argument("--work-dir", type=Path, default=DEFAULT_WORK_DIR, help="--dist 해제본 기록 폴더")
    args = ap.parse_args()
    if not (args.src or args.dist):
        ap.error("--src 또는 --dist 중 하나 이상 지정")

    node = _node()
    if not node:
        print(f"{TAG} [FAIL] node 미설치 — 정적 게이트에서는 Node.js 필수 (https://nodejs.org)")
        return 1

    rc = 0
    if args.src:
        rc |= check_src(node)
    if args.dist:
        rc |= check_dist(node, args.work_dir)
    return rc


if __name__ == "__main__":
    sys.exit(main())
