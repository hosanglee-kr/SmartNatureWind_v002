#!/usr/bin/env python3
"""
fe_budget_0204.py — v0204 FE 배포 번들 용량 예산 판정 (0204_017 DS-03)

[목적]
  - fe/dist/html_v0204/ 의 gzip 에셋 6종과 합계를 바이트 상한과 대조한다.
  - pio_gzip_0204.py 스테이징 말미와 test_unit/run_unit_0204.py 가 공용으로 호출한다.

[상한 SSOT]
  - BUDGET_0204.md §8.5 (본 파일의 DEFAULT_LIMITS_BYTES 는 그 사본 — 변경 시 같은 커밋으로 갱신)
  - P2 기준선: P0 실측(2026-12-21) × 1.10 올림, mode=warn
  - P4 재기준선(현행): esbuild Minify 후 실측(2026-12-21) × 1.10 올림, mode=strict
    (Minify 폴백·우회 실행은 pio_gzip_0204.py 가 warn으로 강등 — NFR-02)

[모드]
  - warn   : 상한 초과 시 경고만, exit 0
  - strict : 상한 초과 시 exit 1
  - 공통   : 필수 에셋 누락 시 exit 1

[CLI]  (lib/ 배치 규칙상 자가 진단 용도)
  python src/v0204/tools/lib/fe_budget_0204.py [--mode warn|strict] [--json] [--dist-dir <path>]
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path

TAG = "[fe_budget_0204]"

REQUIRED_ASSETS: tuple[str, ...] = (
    "app_core_0204.js.gz",
    "app_ui_0204.js.gz",
    "app_pages_0204.js.gz",
    "common_base_0204.css.gz",
    "common_pages_0204.css.gz",
    "index.html.gz",
)
TOTAL_KEY = "_total_fe_gz"

# SSOT: BUDGET_0204.md §8.5.1 — P4 Minify 실측 × 1.10 (올림)
DEFAULT_LIMITS_BYTES: dict[str, int] = {
    "app_core_0204.js.gz":      34_921,   # P4 31,746  (P0 42,838)
    "app_ui_0204.js.gz":        23_263,   # P4 21,148  (P0 31,227)
    "app_pages_0204.js.gz":     73_399,   # P4 66,726  (P0 86,395)
    "common_base_0204.css.gz":   7_624,   # P4  6,930  (P0 11,126)
    "common_pages_0204.css.gz":  5_839,   # P4  5,308  (P0  8,297)
    "index.html.gz":             2_731,   # P4  2,482  (P0  2,496)
    TOTAL_KEY:                 147_774,   # P4 134,340 (P0 182,379)
}

VALID_MODES = ("warn", "strict")


def _fmt(n: int) -> str:
    return f"{n:,}"


def check_bundle_budget(
    dist_html_dir: Path,
    mode: str = "warn",
    limits_bytes: dict[str, int] | None = None,
    quiet: bool = False,
) -> tuple[int, list[dict]]:
    """번들 예산 판정.

    반환: (exit_code, rows)
      rows: [{"asset", "bytes", "limit", "ratio", "ok", "missing"}...] (마지막 행은 합계)
      - 필수 에셋 누락: mode 무관 exit 1
      - 상한 초과: strict → 1, warn → 0
    """
    if mode not in VALID_MODES:
        raise ValueError(f"mode must be one of {VALID_MODES}, got {mode!r}")
    limits = dict(DEFAULT_LIMITS_BYTES)
    if limits_bytes:
        limits.update(limits_bytes)

    rows: list[dict] = []
    total = 0
    missing = 0
    over = 0
    for name in REQUIRED_ASSETS:
        path = dist_html_dir / name
        if not path.is_file():
            rows.append({"asset": name, "bytes": None, "limit": limits.get(name), "ratio": None, "ok": False, "missing": True})
            missing += 1
            continue
        size = path.stat().st_size
        total += size
        limit = limits.get(name)
        ok = limit is None or size <= limit
        over += 0 if ok else 1
        rows.append({"asset": name, "bytes": size, "limit": limit,
                     "ratio": (size / limit) if limit else None, "ok": ok, "missing": False})

    t_limit = limits.get(TOTAL_KEY)
    t_ok = missing == 0 and (t_limit is None or total <= t_limit)
    if missing == 0 and not t_ok:
        over += 1
    rows.append({"asset": TOTAL_KEY, "bytes": total if missing == 0 else None, "limit": t_limit,
                 "ratio": (total / t_limit) if (t_limit and missing == 0) else None,
                 "ok": t_ok, "missing": missing > 0})

    if missing:
        rc = 1
    elif over and mode == "strict":
        rc = 1
    else:
        rc = 0

    if not quiet:
        for r in rows:
            if r["missing"] and r["asset"] != TOTAL_KEY:
                print(f"{TAG} {r['asset']:<26} MISSING")
                continue
            if r["bytes"] is None:
                print(f"{TAG} {r['asset']:<26} (누락 에셋으로 합계 생략)")
                continue
            state = "OK" if r["ok"] else ("FAIL" if mode == "strict" else "WARN")
            pct = f"{r['ratio'] * 100:5.1f}%" if r["ratio"] is not None else "  -  "
            print(f"{TAG} {r['asset']:<26} {_fmt(r['bytes']):>9} / {_fmt(r['limit'] or 0):>9} B ({pct}) {state}")
        verdict = "PASS" if rc == 0 and not over else ("PASS(경고)" if rc == 0 else "FAIL")
        print(f"{TAG} mode={mode} missing={missing} over={over} → {verdict}")
    return rc, rows


def baseline_limits(p0_bytes: dict[str, int], factor: float = 1.10) -> dict[str, int]:
    """P0 실측치에서 상한을 산출한다 (ceil(bytes × factor))."""
    out = {k: math.ceil(v * factor) for k, v in p0_bytes.items()}
    out[TOTAL_KEY] = math.ceil(sum(p0_bytes.values()) * factor)
    return out


def _default_dist_dir() -> Path:
    # src/v0204/tools/lib/ → src/v0204/fe/dist/html_v0204
    return Path(__file__).resolve().parents[2] / "fe" / "dist" / "html_v0204"


def main() -> int:
    if sys.platform == "win32":
        try:
            sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
        except Exception:
            pass
    ap = argparse.ArgumentParser(description="v0204 FE 번들 용량 예산 판정")
    ap.add_argument("--mode", choices=VALID_MODES, default="warn")
    ap.add_argument("--json", action="store_true", help="판정 행을 JSON으로 출력")
    ap.add_argument("--dist-dir", type=Path, default=_default_dist_dir())
    args = ap.parse_args()

    rc, rows = check_bundle_budget(args.dist_dir, args.mode, quiet=args.json)
    if args.json:
        print(json.dumps({"mode": args.mode, "exit": rc, "rows": rows}, ensure_ascii=False, indent=2))
    return rc


if __name__ == "__main__":
    sys.exit(main())
