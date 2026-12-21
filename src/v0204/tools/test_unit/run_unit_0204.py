#!/usr/bin/env python3
"""
run_unit_0204.py — v0204 통합 단위·정적 게이트 러너 (0204_017 DS-04)

[단계] (표 순서대로 실행, 앞 단계가 실패해도 나머지는 계속 실행)
  i18n      : check_i18n.py --strict
  contracts : validate_contracts.py --strict
  js-src    : test_unit/check_js_syntax_0204.py --src      (node 필수)
  js-dist   : test_unit/check_js_syntax_0204.py --dist     (node 필수)
  secrets   : test_unit/check_offline_secrets_0204.py
  budget    : lib/fe_budget_0204.check_bundle_budget()

[옵션]
  --only <a,b>        지정 단계만 실행
  --skip <a,b>        지정 단계 제외 (--only 적용 후)
  --budget-mode M     warn|strict (우선순위: CLI > ENV V0204_BUDGET_MODE > 기본 warn)
  --json              요약을 JSON으로 출력

[산출물]  src/v0204/tools/.tmp/latest_unit/<step>.log, summary.json (gitignore)
[종료 코드]  0 전체 PASS / 1 일부 FAIL / 2 사용법 오류

[주의]  스테이징은 수행하지 않는다. js-dist·budget 은 현재 fe/dist 기준이며,
        원본이 dist 보다 새로우면 경고한다 (pio_gzip_0204.py 선실행 권장).
"""
from __future__ import annotations

import argparse
import contextlib
import io
import json
import os
import subprocess
import sys
import time
from pathlib import Path

TAG = "[run_unit_0204]"
TOOLS_DIR = Path(__file__).resolve().parents[1]
V0204_DIR = TOOLS_DIR.parent
REPO = V0204_DIR.parents[1]
UNIT_DIR = TOOLS_DIR / "test_unit"
OUT_DIR = TOOLS_DIR / ".tmp" / "latest_unit"
FE_SRC = V0204_DIR / "fe" / "src" / "html_v0204"
FE_DIST = V0204_DIR / "fe" / "dist" / "html_v0204"

STEPS: list[str] = ["i18n", "contracts", "js-src", "js-dist", "secrets", "budget"]


def _py(script: Path, *args: str) -> list[str]:
    return [sys.executable, str(script), *args]


COMMANDS: dict[str, list[str]] = {
    "i18n": _py(TOOLS_DIR / "check_i18n.py", "--strict"),
    "contracts": _py(TOOLS_DIR / "validate_contracts.py", "--strict"),
    "js-src": _py(UNIT_DIR / "check_js_syntax_0204.py", "--src"),
    "js-dist": _py(UNIT_DIR / "check_js_syntax_0204.py", "--dist",
                   "--work-dir", str(OUT_DIR / "js_dist")),
    "secrets": _py(UNIT_DIR / "check_offline_secrets_0204.py"),
}


def _run_subprocess(cmd: list[str]) -> tuple[int, str]:
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    proc = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True,
                          encoding="utf-8", errors="replace", env=env)
    return proc.returncode, (proc.stdout or "") + (proc.stderr or "")


def _run_budget(mode: str) -> tuple[int, str]:
    sys.path.insert(0, str(TOOLS_DIR / "lib"))
    import fe_budget_0204  # noqa: E402

    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        rc, _rows = fe_budget_0204.check_bundle_budget(FE_DIST, mode=mode)
    return rc, buf.getvalue()


def _dist_stale_warning() -> str | None:
    src_files = [p for p in (FE_SRC / "js").rglob("*.js")] + list((FE_SRC / "css").glob("*.css")) + [FE_SRC / "index.html"]
    dist_files = list(FE_DIST.glob("*.gz"))
    if not dist_files or not src_files:
        return None
    newest_src = max(p.stat().st_mtime for p in src_files if p.exists())
    oldest_dist = min(p.stat().st_mtime for p in dist_files)
    if newest_src > oldest_dist:
        return "dist가 원본보다 오래됨 — `python src/v0204/tools/pio_gzip_0204.py --no-zip` 선실행 권장 (js-dist·budget은 현재 dist 기준으로 판정)"
    return None


def _parse_list(value: str | None, parser: argparse.ArgumentParser, opt: str) -> list[str]:
    if not value:
        return []
    items = [s.strip() for s in value.split(",") if s.strip()]
    unknown = [s for s in items if s not in STEPS]
    if unknown:
        parser.error(f"{opt}: 알 수 없는 단계 {unknown} (가능: {', '.join(STEPS)})")
    return items


def main() -> int:
    if sys.platform == "win32":
        try:
            sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
        except Exception:
            pass
    ap = argparse.ArgumentParser(description="v0204 통합 단위·정적 게이트 러너")
    ap.add_argument("--only", help=f"실행 단계 (쉼표 구분): {','.join(STEPS)}")
    ap.add_argument("--skip", help="제외 단계 (쉼표 구분)")
    ap.add_argument("--budget-mode", choices=("warn", "strict"))
    ap.add_argument("--json", action="store_true", help="요약을 JSON으로 출력")
    args = ap.parse_args()

    only = _parse_list(args.only, ap, "--only")
    skip = _parse_list(args.skip, ap, "--skip")
    selected = [s for s in STEPS if (not only or s in only) and s not in skip]
    budget_mode = args.budget_mode or os.environ.get("V0204_BUDGET_MODE") or "warn"
    if budget_mode not in ("warn", "strict"):
        ap.error(f"V0204_BUDGET_MODE 값 오류: {budget_mode!r}")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    print("=" * 64)
    print(f"{TAG} 단계: {', '.join(selected)} | budget-mode={budget_mode}")
    print("=" * 64)

    warning = _dist_stale_warning() if {"js-dist", "budget"} & set(selected) else None
    if warning:
        print(f"{TAG} [WARN] {warning}")

    results: list[dict] = []
    for step in selected:
        t0 = time.perf_counter()
        try:
            rc, out = _run_budget(budget_mode) if step == "budget" else _run_subprocess(COMMANDS[step])
        except Exception as e:  # 실행 자체 실패도 FAIL로 집계하고 계속
            rc, out = 1, f"{TAG} [ERROR] {step} 실행 실패: {e}\n"
        ms = int((time.perf_counter() - t0) * 1000)
        (OUT_DIR / f"{step}.log").write_text(out, encoding="utf-8")
        status = "PASS" if rc == 0 else "FAIL"
        results.append({"step": step, "status": status, "exit": rc, "ms": ms})
        print(f"{TAG} [{status}] {step:<10} ({ms:,} ms)")
        if rc != 0:
            tail = [ln for ln in out.strip().splitlines() if ln.strip()][-12:]
            for ln in tail:
                print(f"    | {ln}")

    failed = [r for r in results if r["status"] == "FAIL"]
    summary = {"selected": selected, "budget_mode": budget_mode, "warning": warning,
               "results": results, "exit": 1 if failed else 0}
    (OUT_DIR / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")

    print("-" * 64)
    print(f"{TAG} {len(results) - len(failed)}/{len(results)} PASS"
          + (f" — FAIL: {', '.join(r['step'] for r in failed)}" if failed else ""))
    print(f"{TAG} 로그: {OUT_DIR.relative_to(REPO)}")
    if args.json:
        print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
