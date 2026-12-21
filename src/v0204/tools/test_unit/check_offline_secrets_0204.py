#!/usr/bin/env python3
"""
check_offline_secrets_0204.py — v0204 배포·오프라인 자산 민감 키 실값 검사 (0204_017 DS-04, 읽기 전용)

[검사 대상] (LittleFS 이미지 또는 오프라인 ZIP으로 배포되는 경로)
  1. src/v0204/fe/src/html_v0204/js/998.offline_data_0204.js  (DEFAULT_CACHE)
  2. src/v0204/fe/src/json/*.json                             (주입 원천 SSOT)
  3. src/v0204/fe/dist/json/*.json                            (LittleFS 업로드 사본)
  4. src/v0204/fe/dist/html_v0204/*.gz                         (해제 후 검사)
  * src/v0204/.env/ 는 읽지 않는다 (보안 규칙).

[판정]
  - [데이터 파일: *.json, 998.offline_data_0204.js] 민감 키(apiKey, geminiApiKey, password, pass, wifiPass,
    psk, secret, token — 완전/접미 일치, 대소문자 무관)의 **문자열 값**이 허용 값
    ("" / 전부 '*' / CHANGE_ME / YOUR_*)이 아니면 FAIL
  - [코드 번들: dist *.js.gz, index.html.gz] 키-값 검사는 코드 문자열(경로·i18n 키) 오탐이 많아 생략하고
    아래 API Key 형식 검사만 적용
  - 모든 대상: 키와 무관하게 Google API Key 형식(AIza + 35자)이 있으면 FAIL
  - 위반 보고 시 값은 출력하지 않고 `파일:라인 키=<masked len=N>`만 출력

[옵션]
  --staged : Git 인덱스(staged)에 올라간 대상 파일만 staged 내용 기준으로 검사 (pre-commit 용)

[종료 코드]  0 PASS / 1 위반 / 2 실행 오류
"""
from __future__ import annotations

import argparse
import gzip
import re
import subprocess
import sys
from pathlib import Path

TAG = "[check_offline_secrets_0204]"
TOOLS_DIR = Path(__file__).resolve().parents[1]
V0204_DIR = TOOLS_DIR.parent
REPO = V0204_DIR.parents[1]

SENSITIVE_KEYS = ("apikey", "geminiapikey", "password", "pass", "wifipass", "psk", "secret", "token")
KV_RE = re.compile(r"""["']?([A-Za-z_][A-Za-z0-9_]*)["']?\s*:\s*(["'])(.*?)(?<!\\)\2""")
GOOGLE_KEY_RE = re.compile(r"AIza[0-9A-Za-z_\-]{35}")
EXCLUDED_DIR = (V0204_DIR / ".env").resolve()


def _is_sensitive(key: str) -> bool:
    k = key.lower()
    return any(k == s or k.endswith(s) for s in SENSITIVE_KEYS)


def _is_allowed(value: str) -> bool:
    v = value.strip()
    return (v == "" or set(v) == {"*"} or v == "CHANGE_ME" or v.startswith("YOUR_"))


def default_targets() -> list[Path]:
    t: list[Path] = []
    t.append(V0204_DIR / "fe" / "src" / "html_v0204" / "js" / "998.offline_data_0204.js")
    t += sorted((V0204_DIR / "fe" / "src" / "json").glob("*.json"))
    t += sorted((V0204_DIR / "fe" / "dist" / "json").glob("*.json"))
    t += sorted((V0204_DIR / "fe" / "dist" / "html_v0204").glob("*.gz"))
    return [p for p in t if p.is_file()]


def _is_target_rel(rel: str) -> bool:
    rel = rel.replace("\\", "/")
    return (rel == "src/v0204/fe/src/html_v0204/js/998.offline_data_0204.js"
            or (rel.startswith("src/v0204/fe/src/json/") and rel.endswith(".json"))
            or (rel.startswith("src/v0204/fe/dist/json/") and rel.endswith(".json"))
            or (rel.startswith("src/v0204/fe/dist/html_v0204/") and rel.endswith(".gz")))


def staged_targets() -> list[tuple[str, bytes]]:
    names = subprocess.run(["git", "diff", "--cached", "--name-only", "--diff-filter=ACMR"],
                           cwd=REPO, capture_output=True, text=True, check=True).stdout.split()
    out: list[tuple[str, bytes]] = []
    for rel in names:
        if not _is_target_rel(rel):
            continue
        data = subprocess.run(["git", "show", f":{rel}"], cwd=REPO, capture_output=True, check=True).stdout
        out.append((rel, data))
    return out


def _is_data_file(label: str) -> bool:
    return label.endswith(".json") or label.endswith("998.offline_data_0204.js")


def scan_text(label: str, text: str) -> list[str]:
    findings: list[str] = []
    check_kv = _is_data_file(label)
    for lineno, line in enumerate(text.splitlines(), 1):
        for m in (KV_RE.finditer(line) if check_kv else ()):
            key, value = m.group(1), m.group(3)
            if _is_sensitive(key) and not _is_allowed(value):
                findings.append(f"{label}:{lineno} {key}=<masked len={len(value)}>")
        for m in GOOGLE_KEY_RE.finditer(line):
            findings.append(f"{label}:{lineno} <Google API Key 형식 문자열 masked len={len(m.group(0))}>")
    return findings


def scan_bytes(label: str, data: bytes) -> list[str]:
    if label.endswith(".gz"):
        data = gzip.decompress(data)
    return scan_text(label, data.decode("utf-8", errors="replace"))


def main() -> int:
    if sys.platform == "win32":
        try:
            sys.stdout.reconfigure(encoding="utf-8")  # type: ignore[attr-defined]
        except Exception:
            pass
    ap = argparse.ArgumentParser(description="v0204 배포·오프라인 자산 민감 키 실값 검사")
    ap.add_argument("--staged", action="store_true", help="Git staged 대상 파일만 검사 (pre-commit)")
    args = ap.parse_args()

    try:
        if args.staged:
            items = staged_targets()
        else:
            items = []
            for p in default_targets():
                if EXCLUDED_DIR in p.resolve().parents:
                    continue
                items.append((str(p.relative_to(REPO)).replace("\\", "/"), p.read_bytes()))
    except (subprocess.CalledProcessError, OSError) as e:
        print(f"{TAG} [ERROR] 대상 수집 실패: {e}")
        return 2

    findings: list[str] = []
    for label, data in items:
        try:
            findings += scan_bytes(label, data)
        except (OSError, EOFError) as e:
            findings.append(f"{label} <해제 실패: {e}>")

    if findings:
        print(f"{TAG} [FAIL] 민감 값 {len(findings)}건 (값은 마스킹):")
        for f in findings:
            print(f"  - {f}")
        print(f"{TAG} 조치: 실키 제거 후 재스테이징. buildfs 중단으로 남은 경우 "
              "`git checkout -- src/v0204/fe/dist/json/cfg_system_0204.json`")
        return 1
    scope = "staged " if args.staged else ""
    print(f"{TAG} [PASS] {scope}대상 {len(items)}개 파일 — 민감 키 실값·API Key 패턴 0건")
    return 0


if __name__ == "__main__":
    sys.exit(main())
