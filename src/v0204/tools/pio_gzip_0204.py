#!/usr/bin/env python3
"""
Smart Nature Wind v0204 — SPA Web Staging + Offline Zip (54 JS + 20 CSS → 3 JS + 2 CSS 청크)

[경로 정책]
  - HTML/JS/CSS 원본 : src/v0204/fe/src/html_v0204/ (하위 폴더 구조 지원)
      ├── index.html
      ├── css/ (20개 개별 CSS)
      └── js/
          ├── core/ (기반/유틸/서비스, 145~147 AI/Live 및 AudioWorklet 포함)
          ├── app/  (페이지/부트스트랩, 290.page.ai, 999b.ai-sheet 포함)
          ├── 998.offline_data_0204.js (JSON Mock 캐시 - 배포 제외)
          └── 998.offline_0204.js (오프라인 어댑터 - 로컬 검증용, 배포 제외)
  - JSON 원본 : src/v0204/fe/src/json/ (9종)
  - 배포 스테이징 : src/v0204/fe/dist/
  - 오프라인 zip : <project>/dist/

[파이프라인 (6단계)]
  [0/6] 데이터 동기화 : i18n CI gate, C++ Enum ➔ 000.const.js, JSON ➔ 998.offline_data_0204.js
  [1/6] JS 번들       : **/*.js (54개 파일 번호순 정렬, 오프라인 2종 제외) → app_core/app_ui/app_pages_0204.js (+ .gz)
  [2/6] CSS 번들      : css/_*.css (20개 파일, CSS_CHUNKS 순서) → common_base/common_pages_0204.css (+ .gz)
  [3/6] HTML Shell    : index.html → index.html (+ .gz)
  [4/6] 기타 자산     : 이미지/폰트 등 복사 (오프라인 2종 배포 제외)
  [5/6] JSON 복사     : fe/src/json/*.json (9종) → fe/dist/json/*.json
  [5.5] 번들 예산     : lib/fe_budget_0204.py (warn|strict, BUDGET_0204.md §8.5)
  [6/6] 오프라인 zip  : fe/dist/ 전체 압축 (dist/, 최신 ZIP_KEEP개 보존, geminiApiKey·Wi-Fi pass 마스킹)
  [비밀값] buildfs/uploadfs(SCons) 에서만 .env/.gemini_key·.wifi_secrets.json 을 스테이징 사본에 주입, 빌드 후 복원

[특이사항]
  - 번들 결과물(JS, CSS raw)을 소스 폴더에도 동기화하여 Live Server 등으로 로컬 UI 즉시 검증 지원.
  - .gz 압축 파일은 실제 ESP32 LittleFS 배포 대상인 배포 스테이징 폴더(fe/dist/)에만 생성.
  - HTML 파일명은 index.html로 단일 통일.
  - 오프라인 어댑터(998.offline_0204.js)는 로컬 검증용으로만 소스에 두고 배포 폴더에는 복사하지 않음.

실행:
  # PlatformIO 훅
  pio run --target buildfs      # 스테이징 + zip 생성
  pio run --target uploadfs     # 스테이징 + zip 생성 + 업로드

  # CLI
  python src/v0204/tools/pio_gzip_0204.py              # 스테이징 + zip
  python src/v0204/tools/pio_gzip_0204.py --no-zip     # 스테이징만
  python src/v0204/tools/pio_gzip_0204.py --no-gz      # zip에서 .gz 제외
  python src/v0204/tools/pio_gzip_0204.py --zip-only   # 스테이징 스킵, zip만
  python src/v0204/tools/pio_gzip_0204.py --budget-mode strict   # 예산 초과 시 exit 1
                                       (우선순위: CLI > ENV V0204_BUDGET_MODE > 기본 warn)
"""

from __future__ import annotations

import argparse
import gzip
import json
import re
import shutil
import subprocess          # [Phase 5.7+] i18n CI gate
import sys
import zipfile
from datetime import datetime
from pathlib import Path
from typing import List, Set

# Windows 콘솔 UTF-8 강제 설정
if sys.platform == "win32":
    try:
        if sys.stdout and hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8")
        if sys.stderr and hasattr(sys.stderr, "reconfigure"):
            sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass


# ============================================================
# 상수 (v0204)
# ============================================================
JS_CHUNKS = {
    "app_core_0204.js":  lambda f: f.parent.name == "core" and f.name[:3].isdigit() and 0 <= int(f.name[:3]) < 100,
    "app_ui_0204.js":    lambda f: f.parent.name == "core" and f.name[:3].isdigit() and 100 <= int(f.name[:3]) < 200,
    "app_pages_0204.js": lambda f: f.parent.name == "app"  and f.name[:3].isdigit() and 200 <= int(f.name[:3]) <= 999,
}
CSS_CHUNKS = {
    "common_base_0204.css":  ["_reset.css", "_variables.css", "_layout.css", "_responsive.css", "_comp_ui.css", "_comp_form.css"],
    "common_pages_0204.css": ["_dashboard.css", "_comfort.css", "_eq.css", "_player.css", "_nowplaying.css", "_studio.css", "_profiles.css", "_schedule.css", "_monitor.css", "_chart.css", "_simulation.css", "_settings.css", "_onboarding.css", "_rules.css"],
}

HTML_SHELL_INPUT   = "index.html"
HTML_SHELL_OUTPUT  = "index.html"  # 배포 시에도 index.html 유지

# 번들에서 제외할 JS 파일 (배포 폴더 복사도 제외됨)
JS_BUNDLE_EXCLUDES: Set[str] = {
    "998.offline_0204.js",      # 오프라인 어댑터 로직 (로컬 검증용, ESP32 배포 제외)
    "998.offline_data_0204.js", # 오프라인 JSON 캐시 데이터 (로컬 검증용, ESP32 배포 제외)
}

# Gzip 압축 대상 확장자
GZ_EXTS: Set[str] = {".html", ".css", ".js", ".svg"}
# 단순 복사 대상 확장자
COPY_ONLY_EXTS: Set[str] = {".png", ".jpg", ".webp", ".ico", ".txt", ".json", ".woff", ".woff2"}

JSON_SRC_SUBDIR = "json"
JSON_DST_SUBDIR = "json"

FS_TARGETS_EXACT: Set[str] = {"buildfs", "uploadfs"}

# 오프라인 ZIP 보존 개수 (dist/ 누적 방지, 0204_017)
ZIP_KEEP = 5


# ============================================================
# 유틸
# ============================================================
def find_project_root() -> Path:
    cur = Path(__file__).resolve().parent
    while cur != cur.parent:
        if (cur / "platformio.ini").is_file():
            return cur
        cur = cur.parent
    return Path.cwd()

def _log(msg: str, tag: str = "") -> None:
    prefix = f"[pio_gzip_0204{'/' + tag if tag else ''}]"
    print(f"{prefix} {msg}")


# ============================================================
# [0/6] 데이터 동기화 & 인젝션 (C++ Enum -> JS 상수, JSON -> 오프라인 Mock)
# ============================================================
# ============================================================
# [Phase 3] SSOT 자동 대조 CI (validate_contracts.py 위임)
#  - 파일 부재 시 WARN 후 통과
# ============================================================
def _run_validate_contracts(project_root: Path) -> int:
    script = project_root / "src" / "v0204" / "tools" / "validate_contracts.py"
    if not script.is_file():
        _log("[WARN] validate_contracts.py 없음 → SSOT gate 스킵", tag="contracts")
        return 0

    import os
    is_strict = os.environ.get("SNW_CONTRACTS_STRICT", "1") == "1"
    args = [sys.executable, str(script)]
    if is_strict:
        args.append("--strict")
    else:
        args.append("--warn-only")

    _log(f"[contracts] validate_contracts.py {'--strict' if is_strict else '--warn-only'} 실행", tag="contracts")
    try:
        rc = subprocess.run(args, cwd=str(project_root)).returncode
    except Exception as e:
        _log(f"[ERROR] SSOT 검증 실행 실패: {e}", tag="contracts")
        return 1 if is_strict else 0

    if rc != 0:
        _log(f"[FAIL] SSOT 검증 실패 (exit={rc}) → staging 중단", tag="contracts")
    else:
        _log("[OK] SSOT 검증 통과", tag="contracts")
    return rc


# ============================================================
# [Phase 5.7+] i18n CI Gate
#  - check_i18n.py --strict 서브프로세스 실행
#  - 파일 부재 시 WARN 후 통과 (개발 초기 허용)
# ============================================================
def _run_i18n_check(project_root: Path) -> int:
    script = project_root / "src" / "v0204" / "tools" / "check_i18n.py"
    if not script.is_file():
        _log("[WARN] check_i18n.py 없음 → i18n gate 스킵", tag="i18n")
        return 0

    _log("[i18n] check_i18n.py --strict 실행", tag="i18n")
    try:
        rc = subprocess.run(
            [sys.executable, str(script), "--strict"],
            cwd=str(project_root),
        ).returncode
    except Exception as e:
        _log(f"[ERROR] i18n 검증 실행 실패: {e}", tag="i18n")
        return 1

    if rc != 0:
        _log(f"[FAIL] i18n 검증 실패 (exit={rc}) → staging 중단", tag="i18n")
    else:
        _log("[OK] i18n 검증 통과", tag="i18n")
    return rc


def sync_cpp_to_frontend(project_root: Path) -> int:
    """C++ 헤더(CT10_Ctl_0204.h 등)에서 Enum을 파싱하여 000.const.js에 동기화"""
    h_file = project_root / "src" / "v0204" / "fw" / "control" / "CT10_Ctl_0204.h"
    target_js = project_root / "src" / "v0204" / "fe/src" / "html_v0204" / "js" / "core" / "000.const.js"

    if not h_file.is_file() or not target_js.is_file():
        _log(f"  [SKIP] 파일 없음: {h_file.name} 또는 {target_js.name}", tag="sync")
        return 0

    content = h_file.read_text(encoding="utf-8")

    # 1. EN_CT10_state_t 파싱
    state_dict = {}
    m_state = re.search(r"typedef\s+enum\s*:\s*uint8_t\s*\{([^}]+)\}\s*EN_CT10_state_t;", content)
    if m_state:
        for line in m_state.group(1).splitlines():
            m = re.search(r"EN_CT10_STATE_([A-Za-z0-9_]+)\s*=\s*(\d+)", line)
            if m:
                state_dict[m.group(1)] = int(m.group(2))

    # 2. EN_CT10_reason_t 파싱
    reason_dict = {}
    m_reason = re.search(r"typedef\s+enum\s*:\s*uint8_t\s*\{([^}]+)\}\s*EN_CT10_reason_t;", content)
    if m_reason:
        for line in m_reason.group(1).splitlines():
            m = re.search(r"EN_CT10_REASON_([A-Za-z0-9_]+)\s*=\s*(\d+)", line)
            if m:
                reason_dict[m.group(1)] = int(m.group(2))

    if not state_dict or not reason_dict:
        _log(f"  [WARN] Enum 파싱 실패 (state={len(state_dict)}, reason={len(reason_dict)})", tag="sync")
        return 0

    lines_state = ",\n            ".join([f"{k}: {v}" for k, v in state_dict.items()])
    lines_reason = ",\n            ".join([f"{k}: {v}" for k, v in reason_dict.items()])

    auto_block = (
        "/* __AUTO_SYNC_CONST_START__ */\n"
        "    // [주의] 아래 AUTO_CONST 블록은 pio_gzip_0204.py에 의해 C++ 헤더에서 자동 동기화됩니다.\n"
        "    const AUTO_CONST = {\n"
        "        FSM_STATE: {\n"
        f"            {lines_state}\n"
        "        },\n"
        "        FSM_REASON: {\n"
        f"            {lines_reason}\n"
        "        },\n"
        "        WIND_PHASE: { CALM: 'CALM', NORMAL: 'NORMAL', STRONG: 'STRONG' }\n"
        "    };\n"
        "    /* __AUTO_SYNC_CONST_END__ */"
    )

    js_code = target_js.read_text(encoding="utf-8")
    marker_pattern = r"/\* __AUTO_SYNC_CONST_START__ \*/.*?/\* __AUTO_SYNC_CONST_END__ \*/"
    if re.search(marker_pattern, js_code, flags=re.DOTALL):
        new_js = re.sub(marker_pattern, auto_block, js_code, flags=re.DOTALL)
        if new_js != js_code:
            target_js.write_text(new_js, encoding="utf-8")
            _log(f"  [SYNC] C++ 헤더 -> {target_js.name} 자동 동기화 완료 (FSM {len(state_dict)}개, Reason {len(reason_dict)}개)", tag="sync")
        else:
            _log(f"  [SYNC] {target_js.name} 이미 최신 상태 (변경 없음)", tag="sync")
    else:
        _log(f"  [WARN] {target_js.name} 내 마커(/* __AUTO_SYNC_CONST_START__ */) 없음", tag="sync")

    return 0


def inject_json_to_offline_adapter(project_root: Path) -> int:
    """fe/src/json/*.json 파일들을 998.offline_data_0204.js의 DEFAULT_CACHE로 자동 주입"""
    json_dir = project_root / "src" / "v0204" / "fe/src" / "json"
    adapter_file = project_root / "src" / "v0204" / "fe/src" / "html_v0204" / "js" / "998.offline_data_0204.js"

    if not json_dir.is_dir() or not adapter_file.is_file():
        _log(f"  [SKIP] JSON 디렉토리 또는 어댑터 없음: {adapter_file.name}", tag="inject")
        return 0

    file_key_map = {
        "cfg_system_0204.json": "system",
        "cfg_wifi_0204.json": "wifi",
        "cfg_motion_0204.json": "motion",
        "cfg_schedules_0204.json": "schedules",
        "cfg_userProfile_0204.json": "userProfiles",
        "cfg_windDict_0204.json": "windDict",
        "cfg_nvsSpec_0204.json": "nvsSpec",
        "cfg_pages_0204.json": "webPage"
    }

    cache_data = {}
    for filename, key in file_key_map.items():
        fp = json_dir / filename
        if fp.is_file():
            try:
                cache_data[key] = json.loads(fp.read_text(encoding="utf-8"))
            except Exception as e:
                _log(f"  [WARN] JSON 파싱 에러: {filename} ({e})", tag="inject")
                cache_data[key] = None
        else:
            cache_data[key] = None

    cache_json_str = json.dumps(cache_data, ensure_ascii=False, indent=8)

    inject_block = (
        "/* __AUTO_INJECT_CACHE_START__ */\n"
        "    // [주의] 아래 DEFAULT_CACHE는 pio_gzip_0204.py 빌드 시 fe/src/json/*.json에서 자동 주입됩니다.\n"
        f"    const DEFAULT_CACHE = {cache_json_str};\n"
        "    /* __AUTO_INJECT_CACHE_END__ */"
    )

    adapter_code = adapter_file.read_text(encoding="utf-8")
    marker_pattern = r"/\* __AUTO_INJECT_CACHE_START__ \*/.*?/\* __AUTO_INJECT_CACHE_END__ \*/"
    if re.search(marker_pattern, adapter_code, flags=re.DOTALL):
        new_adapter = re.sub(marker_pattern, inject_block, adapter_code, flags=re.DOTALL)
        if new_adapter != adapter_code:
            adapter_file.write_text(new_adapter, encoding="utf-8")
            _log(f"  [INJECT] 최신 JSON 8종 -> {adapter_file.name} 자동 주입 완료", tag="inject")
        else:
            _log(f"  [INJECT] {adapter_file.name} 이미 최신 상태 (변경 없음)", tag="inject")
    else:
        _log(f"  [WARN] {adapter_file.name} 내 마커(/* __AUTO_INJECT_CACHE_START__ */) 없음", tag="inject")

    return 0


# ============================================================
# [1/6] JS 번들링
# ============================================================

def build_js_bundle(src_dir: Path, dst_dir: Path) -> int:
    all_files = sorted(
        [f for f in src_dir.glob("**/*.js")
         if f.name not in JS_CHUNKS and f.name not in JS_BUNDLE_EXCLUDES],
        key=lambda f: f.name,
    )
    if not all_files:
        print(f"[ERROR] JS 소스 없음: {src_dir}", file=sys.stderr)
        return 1
    
    for f in all_files:
        if not any(pred(f) for pred in JS_CHUNKS.values()):
            _log(f"[WARN] JS 청크 매칭 실패(누락): {f.relative_to(src_dir)}", tag="js")
        
    for chunk_name, pred in JS_CHUNKS.items():
        files = [f for f in all_files if pred(f)]
        if not files:
            _log(f"[1/6] JS 청크 {chunk_name}: 해당 파일 없음 — 스킵", tag="js")
            continue

        _log(f"[1/6] JS 청크 ({len(files)} 파일 → {chunk_name})", tag="js")
        parts: List[str] = []
        total_raw = 0
        for f in files:
            content = f.read_text(encoding="utf-8")
            size = len(content.encode("utf-8"))
            total_raw += size
            parts.append(f"\n/* ---- {f.name} ({size} bytes) ---- */\n")
            parts.append(content)
            parts.append("\n")

        bundle = "".join(parts)
        (src_dir / chunk_name).write_text(bundle, encoding="utf-8")

        out_gz = dst_dir / (chunk_name + ".gz")
        with gzip.open(out_gz, "wb", compresslevel=9) as f_out:
            f_out.write(bundle.encode("utf-8"))

        out_raw = dst_dir / chunk_name
        if out_raw.is_file():
            out_raw.unlink()

        gz_size = out_gz.stat().st_size
        ratio = (1.0 - gz_size / total_raw) * 100.0 if total_raw > 0 else 0.0
        _log(f"  ==> {chunk_name}: {total_raw:,} B → {gz_size:,} B (gz {ratio:.1f}% 절감)", tag="js")
    return 0


# ============================================================
# [2/6] CSS 번들링
# ============================================================
def build_css_bundle(src_dir: Path, dst_dir: Path) -> int:
    css_dir = src_dir / "css"
    if not css_dir.is_dir():
        _log("[2/6] CSS 디렉토리 없음 — 스킵", tag="css")
        return 0

    for chunk_name, file_list in CSS_CHUNKS.items():
        files = [css_dir / n for n in file_list if (css_dir / n).is_file()]
        if not files:
            _log(f"[2/6] CSS 청크 {chunk_name}: 해당 파일 없음 — 스킵", tag="css")
            continue

        _log(f"[2/6] CSS 청크 ({len(files)} 파일 → {chunk_name})", tag="css")
        parts: List[str] = []
        total_raw = 0
        for f in files:
            content = f.read_text(encoding="utf-8")
            size = len(content.encode("utf-8"))
            total_raw += size
            parts.append(f"\n/* ---- {f.name} ({size} bytes) ---- */\n")
            parts.append(content)
            parts.append("\n")

        bundle = "".join(parts)
        (src_dir / chunk_name).write_text(bundle, encoding="utf-8")

        out_gz = dst_dir / (chunk_name + ".gz")
        with gzip.open(out_gz, "wb", compresslevel=9) as f_out:
            f_out.write(bundle.encode("utf-8"))

        out_raw = dst_dir / chunk_name
        if out_raw.is_file():
            out_raw.unlink()

        gz_size = out_gz.stat().st_size
        ratio = (1.0 - gz_size / total_raw) * 100.0 if total_raw > 0 else 0.0
        _log(f"  ==> {chunk_name}: {total_raw:,} B → {gz_size:,} B (gz {ratio:.1f}% 절감)", tag="css")
    return 0


# ============================================================
# [3/6] HTML Shell
# ============================================================
def process_html_shell(src_dir: Path, dst_dir: Path) -> int:
    src_html = src_dir / HTML_SHELL_INPUT
    if not src_html.is_file():
        _log(f"[3/6] HTML Shell 없음 ({HTML_SHELL_INPUT}) — 스킵", tag="html")
        return 0

    content = src_html.read_text(encoding="utf-8")

    # [캐시 버스팅] .css.gz / .js.gz 참조에 빌드 타임스탬프 ?v=... 자동 부여 (원본 미수정)
    # import re as _re
    _ver = datetime.now().strftime("%Y%m%d%H%M%S")
    content = re.sub(
        r'((?:common_base_0204|common_pages_0204|app_core_0204|app_ui_0204|app_pages_0204)\.(?:css|js)\.gz)(?:\?v=[^"\'\s>]*)?',
        rf'\1?v={_ver}',
        content,
    )

    raw_size = len(content.encode("utf-8"))

    # [ESP32 LittleFS 배포용] 배포 폴더(dst_dir)에는 .gz 압축 파일만 배포
    out_gz = dst_dir / (HTML_SHELL_OUTPUT + ".gz")
    with gzip.open(out_gz, "wb", compresslevel=9) as f_out:
        f_out.write(content.encode("utf-8"))

    # 배포 폴더에 남아있는 비압축 raw 파일 제거
    out_raw = dst_dir / HTML_SHELL_OUTPUT
    if out_raw.is_file():
        out_raw.unlink()

    gz_size = out_gz.stat().st_size
    ratio = (1.0 - gz_size / raw_size) * 100.0 if raw_size > 0 else 0.0
    _log(f"[3/6] HTML Shell: {HTML_SHELL_INPUT} → {HTML_SHELL_OUTPUT}.gz "
         f"({raw_size:,} → {gz_size:,} B, gz {ratio:.1f}% 절감, raw는 배포 제외)", tag="html")
    return 0


# ============================================================
# [4/6] 기타 자산
# ============================================================
def process_other_assets(src_dir: Path, dst_dir: Path) -> int:
    _log("[4/6] 기타 자산 처리", tag="assets")

    handled = set(JS_CHUNKS.keys()) | set(CSS_CHUNKS.keys()) | {HTML_SHELL_INPUT, HTML_SHELL_OUTPUT}

    count = 0
    for item in sorted(src_dir.rglob("*")):
        if not item.is_file():
            continue
        rel = item.relative_to(src_dir)

        if rel.name in handled: continue
        
        # [핵심 수정] 번들 제외 파일(998.offline_0204.js 등)은 배포 폴더로 복사하지 않고 스킵
        # (소스 폴더에는 원본이 있으므로 로컬 UI 검증에는 문제 없음)
        if rel.name in JS_BUNDLE_EXCLUDES:
            _log(f"  [SKIP] {str(rel):<32} (배포 제외 대상)", tag="assets")
            continue

        if rel.suffix == ".js":  continue
        if rel.name.startswith("_") and rel.suffix == ".css": continue

        ext = item.suffix.lower()
        dst_raw = dst_dir / rel
        dst_raw.parent.mkdir(parents=True, exist_ok=True)

        if ext in GZ_EXTS:
            shutil.copy2(item, dst_raw)
            dst_gz = dst_dir / (str(rel) + ".gz")
            raw_data = item.read_bytes()
            with gzip.open(dst_gz, "wb", compresslevel=9) as f_out:
                f_out.write(raw_data)
            _log(f"  [GZ] {str(rel):<32} {len(raw_data):>7,} B → {dst_gz.stat().st_size:>7,} B", tag="assets")
            count += 1
        elif ext in COPY_ONLY_EXTS:
            shutil.copy2(item, dst_raw)
            _log(f"  [CP] {str(rel):<32} {item.stat().st_size:>7,} B", tag="assets")
            count += 1

    _log(f"  기타 자산: {count} 파일", tag="assets")
    return 0


# ============================================================
# [5/6] JSON 원본 복사
# ============================================================
def copy_json_assets(project_root: Path) -> int:
    src_dir = project_root / "src" / "v0204" / "fe/src" / JSON_SRC_SUBDIR
    dst_dir = project_root / "src" / "v0204" / "fe/dist" / JSON_DST_SUBDIR

    _log("[5/6] JSON 파일 복사", tag="json")

    if not src_dir.is_dir():
        _log(f"  JSON 원본 없음 ({src_dir}) — 스킵", tag="json")
        return 0

    dst_dir.mkdir(parents=True, exist_ok=True)

    count = 0
    total = 0
    for f in sorted(src_dir.glob("*.json")):
        dst = dst_dir / f.name
        shutil.copy2(f, dst)
        sz = f.stat().st_size
        total += sz
        _log(f"  [JSON] {f.name:<36} {sz:>7,} B", tag="json")
        count += 1

    _log(f"  JSON 총 {count} 파일, {total:,} B 복사 완료", tag="json")

    # [5.5] 로컬 src/v0204/.env/.gemini_key에서 Gemini API Key 읽어 스테이징 cfg_system_0204.json의 키 값만 교체
    src_key    = project_root / "src" / "v0204" / ".env" / ".gemini_key"
    staged_sys = dst_dir / "cfg_system_0204.json"
    if "SCons" in sys.modules and src_key.is_file() and staged_sys.is_file():
        api_key = ""
        for raw in src_key.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = raw.strip()
            if not line or line.startswith("#"):
                continue
            if "=" in line:
                k, v = line.split("=", 1)
                if k.strip().upper() == "GEMINI_API_KEY":
                    api_key = v.strip().strip('"').strip("'")
                    break
            elif line.startswith("AIza"):
                api_key = line
                break
        if api_key:
            sys_data = json.loads(staged_sys.read_text(encoding="utf-8"))
            sec = sys_data.setdefault("security", {})
            sec["geminiApiKey"] = api_key
            staged_sys.write_text(json.dumps(sys_data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            _log("  [ENV] Gemini API key injected into staged cfg_system_0204.json for LittleFS", tag="json")

    # [5.6] 로컬 src/v0204/.env/.wifi_secrets.json 의 Wi-Fi 비밀번호를 스테이징 cfg_wifi_0204.json 에만 주입 (0204_017 D-13)
    #  - 원본 fe/src/json/cfg_wifi_0204.json 은 pass 를 비워 Git 에 보관, buildfs/uploadfs(SCons) 에서만 주입
    #  - STA 는 ssid 일치 항목만 주입, AP 는 ap_pass. 값은 로그에 출력하지 않음
    if "SCons" in sys.modules:
        _inject_wifi_secrets(project_root, dst_dir)

    return 0


def _inject_wifi_secrets(project_root: Path, dst_dir: Path) -> None:
    src_sec = project_root / "src" / "v0204" / ".env" / ".wifi_secrets.json"
    staged  = dst_dir / "cfg_wifi_0204.json"
    if not (src_sec.is_file() and staged.is_file()):
        _log("  [ENV] .wifi_secrets.json 없음 → Wi-Fi 비밀번호 미주입 (AP 는 펌웨어 기본값 유지)", tag="json")
        return
    try:
        secrets = json.loads(src_sec.read_text(encoding="utf-8"))
        data = json.loads(staged.read_text(encoding="utf-8"))
    except Exception as e:
        _log(f"  [WARN] Wi-Fi 비밀번호 주입 실패 (JSON 파싱): {type(e).__name__}", tag="json")
        return
    wifi = data.get("wifi", {})
    n_ap = n_sta = 0
    ap_pass = secrets.get("ap_pass") or ""
    if ap_pass and isinstance(wifi.get("ap"), dict):
        wifi["ap"]["pass"] = ap_pass
        n_ap = 1
    sta_map = secrets.get("sta") or {}
    for net in wifi.get("sta", []) or []:
        if isinstance(net, dict) and net.get("ssid") in sta_map and sta_map[net["ssid"]]:
            net["pass"] = sta_map[net["ssid"]]
            n_sta += 1
    staged.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    _log(f"  [ENV] Wi-Fi 비밀번호 주입: AP {n_ap}건, STA {n_sta}건 (staged cfg_wifi_0204.json, 값 비표시)", tag="json")


# ============================================================
# [6/6] 오프라인 zip
# ============================================================
def build_offline_zip(project_root: Path, include_gz: bool = True) -> int:
    stage_dir = project_root / "src" / "v0204" / "fe/dist"
    if not stage_dir.is_dir():
        print(f"[ERROR] 스테이징 없음: {stage_dir}", file=sys.stderr)
        return 1

    # 필수 파일 검증 (.gz 번들 + JSON 필수 파일)
    required = [
        stage_dir / "html_v0204" / (HTML_SHELL_OUTPUT + ".gz"),
        stage_dir / "html_v0204" / "common_base_0204.css.gz",
        stage_dir / "html_v0204" / "common_pages_0204.css.gz",
        stage_dir / "html_v0204" / "app_core_0204.js.gz",
        stage_dir / "html_v0204" / "app_ui_0204.js.gz",
        stage_dir / "html_v0204" / "app_pages_0204.js.gz",
        stage_dir / "json" / "10_cfg_jsonFile.json",
        stage_dir / "json" / "cfg_system_0204.json",
    ]
    missing = [str(p) for p in required if not p.exists()]
    if missing:
        print("[ERROR] 필수 파일 누락:", file=sys.stderr)
        for m in missing:
            print(f"  - {m}", file=sys.stderr)
        print("  → 먼저 staging을 완료하세요", file=sys.stderr)
        return 1

    out_dir = project_root / "dist"
    out_dir.mkdir(parents=True, exist_ok=True)

    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    suffix = "gz" if include_gz else "raw"
    out_zip = out_dir / f"smart_nature_wind_offline_v0204_{suffix}_{ts}.zip"

    files: List[Path] = []
    for p in stage_dir.rglob("*"):
        if not p.is_file():
            continue
        if not include_gz and p.suffix == ".gz":
            continue
        files.append(p)

    _log(f"[6/6] 오프라인 zip ({len(files)} 파일 → {out_zip.name})", tag="zip")

    with zipfile.ZipFile(out_zip, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for f in sorted(files):
            rel = f.relative_to(stage_dir)
            arc = str(rel).replace("\\", "/")
            if arc == "json/cfg_wifi_0204.json":
                # [0204_017 D-13] buildfs 시 주입된 Wi-Fi 비밀번호가 ZIP 으로 배포되지 않도록 마스킹
                try:
                    wifi_data = json.loads(f.read_text(encoding="utf-8"))
                    w = wifi_data.get("wifi", {})
                    if isinstance(w.get("ap"), dict):
                        w["ap"]["pass"] = ""
                    for net in w.get("sta", []) or []:
                        if isinstance(net, dict):
                            net["pass"] = ""
                    zf.writestr(arc, json.dumps(wifi_data, ensure_ascii=False, indent=2) + "\n")
                    continue
                except Exception as e:
                    print(f"[ERROR] cfg_wifi_0204.json 마스킹 실패: {type(e).__name__}", file=sys.stderr)
                    return 1
            if arc == "json/cfg_system_0204.json":
                # [0204_017 보안] buildfs 시 스테이징 사본에 임시 주입된 실키가 ZIP으로 배포되지 않도록 마스킹
                try:
                    sys_data = json.loads(f.read_text(encoding="utf-8"))
                    sec = sys_data.get("security")
                    if isinstance(sec, dict) and sec.get("geminiApiKey"):
                        sec["geminiApiKey"] = ""
                        _log("  [ZIP] cfg_system_0204.json security.geminiApiKey 마스킹", tag="zip")
                    zf.writestr(arc, json.dumps(sys_data, ensure_ascii=False, indent=2) + "\n")
                    continue
                except Exception as e:
                    print(f"[ERROR] cfg_system_0204.json 마스킹 실패: {e}", file=sys.stderr)
                    return 1
            zf.write(f, arcname=arc)

    size = out_zip.stat().st_size
    _log(f"  ==> {out_zip} ({size:,} B)", tag="zip")

    # [0204_017] 오래된 오프라인 ZIP 정리 (최신 ZIP_KEEP개 보존)
    old_zips = sorted(out_dir.glob("smart_nature_wind_offline_v0204_*.zip"),
                      key=lambda p: p.stat().st_mtime, reverse=True)[ZIP_KEEP:]
    for z in old_zips:
        try:
            z.unlink()
            _log(f"  [ZIP] 보존 개수({ZIP_KEEP}) 초과 삭제: {z.name}", tag="zip")
        except OSError as e:
            _log(f"  [WARN] ZIP 삭제 실패: {z.name} ({e})", tag="zip")
    return 0


# ============================================================
# [5.5] 번들 용량 예산 판정 (0204_017 DS-03)
#  - 판정 모듈: src/v0204/tools/lib/fe_budget_0204.py (run_unit_0204.py 와 공용)
#  - mode: warn(초과 시 경고) | strict(초과 시 exit 1). 필수 에셋 누락은 항상 1
#  - 모듈 로드 실패 시 WARN 후 통과 (빌드 훅 중단 방지)
# ============================================================
def _resolve_budget_mode(cli_mode: str | None, project_root: Path | None = None) -> str:
    # 우선순위: CLI > ENV V0204_BUDGET_MODE > tool_config_0204.jsonc budget.mode > warn
    import os
    cfg_mode = None
    if project_root is not None:
        try:
            lib_dir = project_root / "src" / "v0204" / "tools" / "lib"
            if str(lib_dir) not in sys.path:
                sys.path.insert(0, str(lib_dir))
            import tool_common_0204  # type: ignore
            cfg_mode = tool_common_0204.load_tool_config(repo=project_root)["budget"]["mode"]
        except Exception:
            cfg_mode = None
    mode = cli_mode or os.environ.get("V0204_BUDGET_MODE") or cfg_mode or "warn"
    if mode not in ("warn", "strict"):
        _log(f"[WARN] 알 수 없는 budget mode {mode!r} → warn", tag="budget")
        mode = "warn"
    return mode


def run_bundle_budget(project_root: Path, mode: str) -> int:
    lib_dir = project_root / "src" / "v0204" / "tools" / "lib"
    try:
        if str(lib_dir) not in sys.path:
            sys.path.insert(0, str(lib_dir))
        import fe_budget_0204  # type: ignore
    except Exception as e:
        _log(f"[WARN] fe_budget_0204 로드 실패 → 예산 판정 스킵 ({e})", tag="budget")
        return 0
    _log(f"[5.5] 번들 예산 판정 (mode={mode})", tag="budget")
    dist_html = project_root / "src" / "v0204" / "fe/dist" / "html_v0204"
    limits = None
    try:
        import tool_common_0204  # type: ignore
        limits = tool_common_0204.load_tool_config(repo=project_root)["budget"].get("limits_bytes") or None
    except Exception:
        limits = None
    rc, _rows = fe_budget_0204.check_bundle_budget(dist_html, mode=mode, limits_bytes=limits)
    if rc != 0:
        _log(f"[FAIL] 번들 예산 판정 실패 (mode={mode}) → staging 중단", tag="budget")
    return rc


# ============================================================
# 메인 스테이징
# ============================================================
def run_staging(
    project_root: Path,
    make_zip: bool = True,
    include_gz: bool = True,
    skip_stage: bool = False,
    no_i18n_check: bool = False,   # [Phase 5.7+] 신규
    budget_mode: str | None = None,  # [0204_017] warn|strict (None → ENV/기본값)
) -> int:
    html_src = project_root / "src" / "v0204" / "fe/src" / "html_v0204"
    html_dst = project_root / "src" / "v0204" / "fe/dist" / "html_v0204"

    if not skip_stage and not html_src.is_dir():
        print(f"[ERROR] HTML Source dir 없음: {html_src}", file=sys.stderr)
        return 1

    # ======================================================
    # [Phase 3] SSOT 자동 대조 (i18n gate보다 먼저 — 문서 정합 선행)
    # ======================================================
    if not skip_stage:
        rc_contracts = _run_validate_contracts(project_root)
        if rc_contracts != 0:
            return rc_contracts

    # ======================================================
    # [Phase 5.7+] i18n CI gate (P-2 회귀 방지)
    #  - skip_stage(--zip-only)는 이미 검증된 staging 상태 → 스킵
    #  - --no-i18n-check 또는 custom_no_i18n_check=true로 스킵
    # ======================================================
    if not skip_stage and not no_i18n_check:
        rc_i18n = _run_i18n_check(project_root)
        if rc_i18n != 0:
            return rc_i18n

    if not skip_stage:
        html_dst.mkdir(parents=True, exist_ok=True)

    print("=" * 64)
    _log("Smart Nature Wind v0204 — SPA Web Staging + Offline Zip")
    if not skip_stage:
        print(f"  HTML SRC: {html_src}")
        print(f"  HTML DST: {html_dst}")
        print(f"  JSON SRC: {project_root / 'src/v0204/fe/src/json'}")
        print(f"  JSON DST: {project_root / 'src/v0204/fe/dist/json'}")
    if make_zip:
        print(f"  ZIP DST : {project_root / 'dist'}")
    print("=" * 64)

    rc = 0
    if not skip_stage:
        _log("[0/6] 데이터 동기화 & 인젝션 (C++ Enum -> JS, JSON -> 오프라인 Mock)", tag="stage0")
        rc |= sync_cpp_to_frontend(project_root)
        rc |= inject_json_to_offline_adapter(project_root)
        rc |= build_js_bundle(html_src, html_dst)
        rc |= build_css_bundle(html_src, html_dst)
        rc |= process_html_shell(html_src, html_dst)
        rc |= process_other_assets(html_src, html_dst)
        rc |= copy_json_assets(project_root)
        if rc == 0:
            rc |= run_bundle_budget(project_root, _resolve_budget_mode(budget_mode, project_root))

    if make_zip and rc == 0:
        rc |= build_offline_zip(project_root, include_gz=include_gz)

    if rc == 0:
        print("=" * 64)
        _log("[OK] 완료" + (" (staging + zip)" if make_zip and not skip_stage
                            else " (zip only)" if skip_stage
                            else " (staging only)"))
        print("=" * 64)
    return rc


# ============================================================
# SCons Hook + CLI
# ============================================================
try:
    Import("env")  # type: ignore
    from SCons.Script import COMMAND_LINE_TARGETS  # type: ignore
    is_scons = True
except Exception:
    is_scons = False


if is_scons:
    _targets = {t.lower() for t in COMMAND_LINE_TARGETS}
    _is_fs_target = bool(_targets & FS_TARGETS_EXACT)

    if _is_fs_target:
        _proj = Path(env["PROJECT_DIR"])  # type: ignore

        _make_zip = True
        try:
            _opt = env.GetProjectOption("custom_offline_zip", "true")  # type: ignore
            _make_zip = str(_opt).strip().lower() != "false"
        except Exception:
            pass

        _rc = run_staging(_proj, make_zip=_make_zip)
        if _rc != 0:
            print(f"[pio_gzip_0204] staging 실패 (exit={_rc})", file=sys.stderr)
            sys.exit(_rc)

        def _restore_staged_sys(source, target, env):  # type: ignore
            # 실키·Wi-Fi 비밀번호가 주입된 스테이징 사본을 원본(비밀값 없음)으로 복원
            for _name in ("cfg_system_0204.json", "cfg_wifi_0204.json"):
                src_sys = _proj / "src" / "v0204" / "fe/src" / JSON_SRC_SUBDIR / _name
                dst_sys = _proj / "src" / "v0204" / "fe/dist" / JSON_DST_SUBDIR / _name
                if src_sys.is_file() and dst_sys.is_file():
                    shutil.copy2(src_sys, dst_sys)
                    _log(f"  [ENV] Restored staged {_name} to clean state", tag="json")

        env.AddPostAction("buildfs", _restore_staged_sys)   # type: ignore
        env.AddPostAction("uploadfs", _restore_staged_sys)  # type: ignore


elif __name__ == "__main__":
    ap = argparse.ArgumentParser(
        description="Smart Nature Wind v0204 staging + offline zip"
    )
    ap.add_argument("--no-zip",   action="store_true", help="zip 생성 스킵")
    ap.add_argument("--no-gz",    action="store_true", help="zip에서 .gz 파일 제외")
    ap.add_argument("--zip-only", action="store_true", help="스테이징 스킵, zip만 생성")
    ap.add_argument("--no-i18n-check", action="store_true", help="i18n CI gate 검증 스킵")
    ap.add_argument("--budget-mode", choices=("warn", "strict"),
                    help="번들 예산 판정 모드 (기본: ENV V0204_BUDGET_MODE 또는 warn)")
    args = ap.parse_args()

    sys.exit(run_staging(
        find_project_root(),
        make_zip      = not args.no_zip,
        include_gz    = not args.no_gz,
        skip_stage    = args.zip_only,
        no_i18n_check = args.no_i18n_check,
        budget_mode   = args.budget_mode,
    ))
    