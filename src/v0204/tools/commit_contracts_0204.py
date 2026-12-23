#!/usr/bin/env python3
"""
src/v0204/docs/contracts 커밋 스크립트 (Python 3.7+ 크로스 플랫폼) - v0204 도구

기능:
  1. git 저장소 루트 자동 감지 (git rev-parse --show-toplevel)
  2. 필수 문서 존재 검증 (--strict 시 선택 문서도 필수화)
  3. staging 후 단일 커밋
  4. 커밋 후 요약 출력 (author/date, 다음 push 명령)

사용:
  python src/v0204/tools/commit_contracts_0204.py
  python src/v0204/tools/commit_contracts_0204.py -m "docs(contracts): 계약 문서 갱신"
  python src/v0204/tools/commit_contracts_0204.py --dry-run
  python src/v0204/tools/commit_contracts_0204.py --dry-run --strict  # CI gate

  # [0204_017 DS-09] CBD 6문서 개정 이력 행 일괄 추가 (최신 행 위에 삽입)
  python src/v0204/tools/commit_contracts_0204.py --add-revision "**제목**: 내용" --dry-run   # 미리보기
  python src/v0204/tools/commit_contracts_0204.py --add-revision "..." --revision-only      # 기록만 (커밋 안 함)
  python src/v0204/tools/commit_contracts_0204.py --add-revision "..." [--rev-ver v4.0] [--author "Claude Code"] [--date 2026-12-21]
    · 버전: --rev-ver 지정 시 6문서 동일, 미지정 시 문서별 최신 행 버전의 마지막 자리 +1 (v3.17 → v3.18)
    · 열 위치는 헤더 이름(날짜/버전/변경 내용·내용/작성자)으로 매핑, 하나라도 해석 실패 시 전 문서 무수정 + exit 1

  # [0204_019_30 DS-05·06] 통합 변경 이력 모드 — src/v0204/docs/CHANGELOG_0204.md가 있으면 자동 전환
  python src/v0204/tools/commit_contracts_0204.py --add-revision "요약" --targets "API §4, STATE §2" --refs 0204_0xx [--rev-ver same|CBD v4.1]
    · CHANGELOG "이력" 표 맨 위에 1행(날짜·세트 버전·대상 문서·절·요약·근거). 버전 미지정 시 첫 행 MINOR +1, same은 같은 버전
  --strict(통합 이력 모드): 스테이징된 spec·contracts·verification 문서가 있는데 CHANGELOG가 없으면 exit 3,
    변경 문서별로 변경 영향 매트릭스의 "해당 시 갱신" 문서를 안내(실패 아님 — 설계 D-10)
  문서 배치(현행 contracts/ ↔ 재편 specification/·contracts/·verification/)는 폴더 존재로 자동 판별

종료 코드: 0 정상 / 1 문서 누락·이력 해석 실패 / 2 Git 오류 / 3 CHANGELOG 행 누락(--strict)

지원 OS: Windows / macOS / Linux
인코딩 : UTF-8 강제 (Windows cp949 회피)
"""

from __future__ import annotations

import argparse
import datetime as _dt
import os
import re
import subprocess
import tempfile
import sys
from pathlib import Path
from typing import List, Sequence, Tuple

# ============================================================
# 상수
# ============================================================
REQUIRED_FILES: Tuple[str, ...] = (
    "src/v0204/docs/contracts/README_0204.md",
    "src/v0204/docs/contracts/SPEC_0204.md",
    "src/v0204/docs/contracts/CONTRACT_0204.md",
    "src/v0204/docs/contracts/STATE_0204.md",
    "src/v0204/docs/contracts/FLOW_0204.md",
    "src/v0204/docs/contracts/BUDGET_0204.md",
    "src/v0204/docs/contracts/TEST_PLAN_0204.md",
)

# 선택 문서 (--strict 시 필수화)
OPTIONAL_FILES: Tuple[str, ...] = (
    "src/v0204/docs/contracts/Ref/UI_TERMINOLOGY_0170.md",
)

# 연계 참조 문서 (미커밋 시 알림용)
RELATED_DOCS: Tuple[str, ...] = (
    "src/v0204/docs/manual/UserManual_0204_004.md",
    "AGENTS.md",
)

# 개정 이력 자동 추가 대상 (CBD 6문서, 0204_017 DS-09)
REVISION_FILES: Tuple[str, ...] = (
    "src/v0204/docs/contracts/SPEC_0204.md",
    "src/v0204/docs/contracts/FLOW_0204.md",
    "src/v0204/docs/contracts/CONTRACT_0204.md",
    "src/v0204/docs/contracts/STATE_0204.md",
    "src/v0204/docs/contracts/BUDGET_0204.md",
    "src/v0204/docs/contracts/TEST_PLAN_0204.md",
)
REV_HEADING_RE = re.compile(r"^#{1,6}\s.*(개정 이력|Revision History)")
REV_COLS = {"date": ("날짜", "date"), "ver": ("버전", "version", "ver"),
            "desc": ("변경 내용", "내용", "description", "changes"), "author": ("작성자", "author")}

DEFAULT_MSG = "src/v0204/docs/contracts: 계약 문서 갱신"
CONTRACTS_REL = "src/v0204/docs/contracts"

# ---- 재편 배치(0204_019_30 DS-01·D-8) — specification/ 폴더가 있으면 이 배치로 판별 ----
DOCS_REL = "src/v0204/docs"
CHANGELOG_REL = f"{DOCS_REL}/CHANGELOG_0204.md"
LAYOUT_V4_MARK = f"{DOCS_REL}/specification"
REQUIRED_FILES_V4: Tuple[str, ...] = (
    f"{DOCS_REL}/README_0204.md",
    CHANGELOG_REL,
    f"{DOCS_REL}/specification/SPEC_0204.md",
    f"{DOCS_REL}/specification/API_0204.md",
    f"{DOCS_REL}/specification/ADR_0204.md",
    f"{DOCS_REL}/contracts/FLOW_0204.md",
    f"{DOCS_REL}/contracts/STATE_0204.md",
    f"{DOCS_REL}/contracts/CONTRACT_0204.md",
    f"{DOCS_REL}/contracts/BUDGET_0204.md",
    f"{DOCS_REL}/verification/TEST_PLAN_0204.md",
)
STAGE_PATHS_V4: Tuple[str, ...] = (f"{DOCS_REL}/specification", f"{DOCS_REL}/contracts",
                                   f"{DOCS_REL}/verification", f"{DOCS_REL}/README_0204.md", CHANGELOG_REL)
CONTRACT_DOC_DIRS: Tuple[str, ...] = (f"{DOCS_REL}/specification/", f"{DOCS_REL}/contracts/",
                                      f"{DOCS_REL}/verification/")
# 변경 영향 매트릭스(PRD §4.2.5) — 바뀐 문서 → "해당 시 갱신" 안내
IMPACT_HINTS = {
    "API_0204.md": "CONTRACT(새 락·태스크 경계) · BUDGET(WCET·응답 크기) · FLOW(새 시퀀스) · 시험 코드 T-ID + test_catalog.py --write",
    "SPEC_0204.md": "API(노출 필드) · BUDGET(메모리)",
    "STATE_0204.md": "FLOW(전이 시퀀스) · API(상태 코드 노출) · CONTRACT(소유·락)",
    "CONTRACT_0204.md": "FLOW · BUDGET(스택)",
    "FLOW_0204.md": "STATE(전이) · CONTRACT(락 순서)",
    "ADR_0204.md": "영향받는 소유 문서",
}
EXIT_CHANGELOG = 3

EXIT_OK      = 0
EXIT_MISSING = 1
EXIT_GIT     = 2
EXIT_INT     = 130

# Windows 콘솔 UTF-8 출력 보장
if sys.platform == "win32":
    try:
        if sys.stdout and hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8")
        if sys.stderr and hasattr(sys.stderr, "reconfigure"):
            sys.stderr.reconfigure(encoding="utf-8")
    except Exception:
        pass


# ============================================================
# 헬퍼
# ============================================================
def _run(cmd: Sequence[str], cwd: Path, check: bool = True) -> subprocess.CompletedProcess:
    env = os.environ.copy()
    env.setdefault("PYTHONIOENCODING", "utf-8")
    return subprocess.run(
        cmd,
        cwd=str(cwd),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=check,
        env=env,
    )


def _err(msg: str) -> None:
    print(f"[ERROR] {msg}", file=sys.stderr)


def _info(msg: str = "") -> None:
    print(msg)


def find_repo_root(start: Path) -> Path:
    try:
        res = _run(["git", "rev-parse", "--show-toplevel"], cwd=start, check=True)
    except FileNotFoundError:
        _err("git 실행 파일을 찾을 수 없습니다. Git 설치 및 PATH 확인.")
        sys.exit(EXIT_GIT)
    except subprocess.CalledProcessError as e:
        _err("git 저장소 루트를 찾을 수 없습니다 (not a git repository).")
        if e.stderr:
            print(e.stderr.strip(), file=sys.stderr)
        sys.exit(EXIT_GIT)

    root = res.stdout.strip()
    if not root:
        _err("git 저장소 루트를 찾을 수 없습니다 (empty output).")
        sys.exit(EXIT_GIT)
    return Path(root)


def is_v4_layout(repo_root: Path) -> bool:
    return (repo_root / LAYOUT_V4_MARK).is_dir()


def is_changelog_mode(repo_root: Path) -> bool:
    return (repo_root / CHANGELOG_REL).is_file()


def verify_required_files(repo_root: Path, strict: bool) -> None:
    """필수 계약 문서 존재 확인. --strict 시 선택 문서도 필수. 재편 배치면 새 목록(선택 문서 없음 — D-3)."""
    required = REQUIRED_FILES_V4 if is_v4_layout(repo_root) else REQUIRED_FILES
    optional = () if is_v4_layout(repo_root) else OPTIONAL_FILES
    missing: List[str] = [rel for rel in required if not (repo_root / rel).is_file()]
    if missing:
        _err("필수 문서 누락:")
        for m in missing:
            print(f"  - {m}", file=sys.stderr)
        sys.exit(EXIT_MISSING)

    # 선택 문서 검증 (OPTIONAL_FILES가 빈 튜플이면 자연히 통과)
    opt_missing = [rel for rel in optional if not (repo_root / rel).is_file()]
    if opt_missing:
        if strict:
            _err("--strict: 선택 문서 누락:")
            for m in opt_missing:
                print(f"  - {m}", file=sys.stderr)
            sys.exit(EXIT_MISSING)
        else:
            for m in opt_missing:
                print(f"[WARN] 선택 문서 없음 (--strict 시 실패): {m}", file=sys.stderr)


# ============================================================
# 개정 이력 자동 추가 (0204_017 DS-09)
# ============================================================
class RevisionError(Exception):
    pass


def _cells(line: str) -> List[str]:
    body = line.strip()
    if body.startswith("|"):
        body = body[1:]
    if body.endswith("|"):
        body = body[:-1]
    return [c.strip() for c in re.split(r"(?<!\\)\|", body)]


def _plain(cell: str) -> str:
    return cell.replace("**", "").replace("`", "").strip()


def bump_version(ver: str) -> str:
    m = re.match(r"^(v?)(\d+(?:\.\d+)*)$", _plain(ver))
    if not m:
        raise RevisionError(f"버전 해석 불가: {ver!r}")
    parts = m.group(2).split(".")
    if len(parts) == 1:
        parts.append("0")
    parts[-1] = str(int(parts[-1]) + 1)
    return m.group(1) + ".".join(parts)


def plan_revision(text: str, desc: str, date: str, author: str, rev_ver: str | None) -> Tuple[str, str]:
    """문서 텍스트에 개정 이력 행을 삽입한 결과와 삽입 행을 반환. 해석 실패 시 RevisionError."""
    nl = "\r\n" if "\r\n" in text else "\n"
    lines = text.split(nl)
    heads = [i for i, ln in enumerate(lines) if REV_HEADING_RE.match(ln)]
    if not heads:
        raise RevisionError("개정 이력 제목 없음")
    i = heads[-1] + 1
    while i < len(lines) and not lines[i].lstrip().startswith("|"):
        if lines[i].startswith("#"):
            raise RevisionError("개정 이력 제목 아래 표 없음")
        i += 1
    if i + 1 >= len(lines) or not re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[i + 1]):
        raise RevisionError("개정 이력 표 헤더/구분선 해석 실패")
    header = [_plain(c).lower() for c in _cells(lines[i])]
    col = {}
    for key, names in REV_COLS.items():
        for idx, h in enumerate(header):
            if h in names:
                col[key] = idx
                break
    if set(col) != set(REV_COLS):
        raise RevisionError(f"필수 열 누락 (헤더: {header})")
    first_row = lines[i + 2] if i + 2 < len(lines) and lines[i + 2].lstrip().startswith("|") else None
    if rev_ver:
        ver = rev_ver if rev_ver.startswith("v") else "v" + rev_ver
    else:
        if first_row is None:
            raise RevisionError("기존 행이 없어 버전 자동 산정 불가 (--rev-ver 지정 필요)")
        ver = bump_version(_cells(first_row)[col["ver"]])
    row_cells = [""] * len(header)
    row_cells[col["date"]] = f"**{date}**"
    row_cells[col["ver"]] = f"**{ver}**"
    row_cells[col["desc"]] = desc.replace("|", "\\|").replace("\n", " ")
    row_cells[col["author"]] = author.replace("|", "\\|")
    row = "| " + " | ".join(row_cells) + " |"
    lines.insert(i + 2, row)
    return nl.join(lines), row


def add_revision(repo_root: Path, desc: str, date: str, author: str, rev_ver: str | None,
                 dry_run: bool) -> int:
    planned: List[Tuple[Path, str, str]] = []
    errors: List[str] = []
    for rel in REVISION_FILES:
        path = repo_root / rel
        try:
            raw = path.read_bytes().decode("utf-8")
            new_text, row = plan_revision(raw, desc, date, author, rev_ver)
            planned.append((path, new_text, row))
        except (OSError, UnicodeDecodeError, RevisionError) as e:
            errors.append(f"{rel}: {e}")
    _info()
    _info("[개정 이력] " + ("미리보기 (DRY-RUN, 파일 무수정)" if dry_run else "6문서 일괄 추가"))
    for path, _t, row in planned:
        _info(f"  {path.name}: {row[:160]}{'…' if len(row) > 160 else ''}")
    if errors:
        for e in errors:
            _err(f"개정 이력 해석 실패 — {e}")
        _err("하나 이상 실패 → 전 문서 무수정")
        return EXIT_MISSING
    if dry_run:
        return EXIT_OK
    # 원자적 교체: 전 문서 임시 파일 기록 성공 후 일괄 os.replace
    temps: List[Tuple[str, Path]] = []
    try:
        for path, new_text, _row in planned:
            fd, tmp = tempfile.mkstemp(prefix=".rev_", suffix=".md", dir=str(path.parent))
            with os.fdopen(fd, "wb") as f:
                f.write(new_text.encode("utf-8"))
            temps.append((tmp, path))
    except OSError as e:
        for tmp, _p in temps:
            try:
                os.unlink(tmp)
            except OSError:
                pass
        _err(f"임시 파일 기록 실패 → 전 문서 무수정 ({e})")
        return EXIT_MISSING
    for tmp, path in temps:
        os.replace(tmp, path)
    _info(f"  → {len(temps)}개 문서 기록 완료")
    return EXIT_OK


# ============================================================
# 통합 변경 이력 (0204_019_30 DS-05·DS-06)
# ============================================================
CL_HEAD_RE = re.compile(r"^#{2,3}\s+(?:\d+\.\s*)?이력\s*$")
CL_COLS = ("날짜", "세트 버전", "대상 문서·절", "요약", "근거")


def bump_set_version(ver: str) -> str:
    m = re.match(r"^(.*?v)(\d+)\.(\d+)$", _plain(ver))
    if not m:
        raise RevisionError(f"세트 버전 해석 불가: {ver!r}")
    return f"{m.group(1)}{m.group(2)}.{int(m.group(3)) + 1}"


def plan_changelog(text: str, desc: str, date: str, targets: str, refs: str, rev_ver: str | None) -> Tuple[str, str]:
    nl = "\r\n" if "\r\n" in text else "\n"
    lines = text.split(nl)
    heads = [i for i, ln in enumerate(lines) if CL_HEAD_RE.match(ln)]
    if not heads:
        raise RevisionError("CHANGELOG '이력' 제목 없음")
    i = heads[0] + 1
    while i < len(lines) and not lines[i].lstrip().startswith("|"):
        i += 1
    if i + 1 >= len(lines) or [_plain(c) for c in _cells(lines[i])] != list(CL_COLS):
        raise RevisionError(f"CHANGELOG 이력 표 머리가 {CL_COLS}가 아님")
    first = lines[i + 2] if i + 2 < len(lines) and lines[i + 2].lstrip().startswith("|") else None
    prev = _plain(_cells(first)[1]) if first else None
    if rev_ver and rev_ver != "same":
        ver = rev_ver
    elif rev_ver == "same":
        if not prev:
            raise RevisionError("기존 행이 없어 same 불가")
        ver = prev
    else:
        if not prev:
            raise RevisionError("기존 행이 없어 버전 자동 산정 불가 (--rev-ver 지정 필요)")
        ver = bump_set_version(prev)
    esc = lambda s: s.replace("|", "\\|").replace("\n", " ").strip()
    row = f"| {date} | {ver} | {esc(targets) or '-'} | {esc(desc)} | {esc(refs) or '-'} |"
    lines.insert(i + 2, row)
    return nl.join(lines), row


def add_changelog(repo_root: Path, desc: str, date: str, targets: str, refs: str, rev_ver: str | None,
                  dry_run: bool) -> int:
    path = repo_root / CHANGELOG_REL
    try:
        new_text, row = plan_changelog(path.read_bytes().decode("utf-8"), desc, date, targets, refs, rev_ver)
    except (OSError, UnicodeDecodeError, RevisionError) as e:
        _err(f"CHANGELOG 해석 실패 — {e}")
        return EXIT_MISSING
    _info()
    _info("[변경 이력] " + ("미리보기 (DRY-RUN, 파일 무수정)" if dry_run else "CHANGELOG 1행 추가"))
    _info(f"  {row[:200]}")
    if not dry_run:
        path.write_bytes(new_text.encode("utf-8"))
    return EXIT_OK


def check_changelog_staged(repo_root: Path) -> int:
    """DS-06: 스테이징된 계약 문서가 있는데 CHANGELOG가 없으면 실패. 영향 안내는 출력만(D-10)."""
    staged = _run(["git", "diff", "--cached", "--name-only"], cwd=repo_root, check=False).stdout.split()
    docs = [s for s in staged if s.startswith(CONTRACT_DOC_DIRS) and s.endswith(".md")]
    if not docs:
        return EXIT_OK
    for d in docs:
        hint = IMPACT_HINTS.get(Path(d).name)
        if hint:
            _info(f"  [영향 안내] {Path(d).name} 변경 → 해당 시 함께 갱신: {hint}")
    if CHANGELOG_REL not in staged:
        _err("CHANGELOG 행 누락 — 계약 문서 변경에는 CHANGELOG_0204.md 1행이 필요 "
             "(commit_contracts_0204.py --add-revision \"요약\" --targets … --refs …)")
        return EXIT_CHANGELOG
    return EXIT_OK


# ============================================================
# main
# ============================================================
def main() -> int:
    parser = argparse.ArgumentParser(
        description="src/v0204/docs/contracts 커밋 스크립트 (Python 크로스 플랫폼)",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "예시:\n"
            "  python src/v0204/tools/commit_contracts_0204.py\n"
            "  python src/v0204/tools/commit_contracts_0204.py -m 'docs(contracts): 계약 문서 갱신'\n"
            "  python src/v0204/tools/commit_contracts_0204.py --dry-run\n"
            "  python src/v0204/tools/commit_contracts_0204.py --dry-run --strict  # CI gate\n"
        ),
    )
    parser.add_argument(
        "-m", "--message",
        default=DEFAULT_MSG,
        help="커밋 메시지 (기본값: 'src/v0204/docs/contracts: 계약 문서 갱신')",
    )
    parser.add_argument(
        "-n", "--dry-run",
        action="store_true",
        help="실제 커밋 없이 검증만 수행",
    )
    parser.add_argument(
        "--strict",
        action="store_true",
        help="선택 문서(OPTIONAL_FILES 등록 시)도 필수로 검증 (CI gate)",
    )
    parser.add_argument("--add-revision", metavar="TEXT",
                        help="CBD 6문서 개정 이력 표 최신 행 위에 같은 내용의 행 추가 (0204_017 DS-09)")
    parser.add_argument("--rev-ver", metavar="VER", help="--add-revision 버전 (미지정 시 문서별 최신 버전 +1)")
    parser.add_argument("--author", help="--add-revision 작성자 (기본: git config user.name)")
    parser.add_argument("--date", help="--add-revision 날짜 YYYY-MM-DD (기본: 오늘)")
    parser.add_argument("--revision-only", action="store_true",
                        help="--add-revision 기록만 하고 staging/커밋은 생략")
    parser.add_argument("--targets", default="", help="(통합 이력 모드) 대상 문서·절 열, 예: \"API §4, STATE §2\"")
    parser.add_argument("--refs", default="", help="(통합 이력 모드) 근거 열, 예: 0204_019_30")
    args = parser.parse_args()
    if (args.rev_ver or args.author or args.date or args.revision_only or args.targets or args.refs) \
            and not args.add_revision:
        parser.error("--rev-ver/--author/--date/--revision-only/--targets/--refs 는 --add-revision 과 함께 사용")
    if args.date and not re.match(r"^\d{4}-\d{2}-\d{2}$", args.date):
        parser.error("--date 형식: YYYY-MM-DD")

    # ---- 저장소 루트 감지 -----------------------------------
    script_dir = Path(__file__).resolve().parent
    repo_root  = find_repo_root(script_dir)
    verify_required_files(repo_root, args.strict)

    # ---- [0204_017 DS-09] 개정 이력 자동 추가 ---------------
    if args.add_revision:
        author = args.author
        if not author:
            author = _run(["git", "config", "user.name"], cwd=repo_root, check=False).stdout.strip() or "unknown"
        date = args.date or _dt.date.today().isoformat()
        if is_changelog_mode(repo_root):
            rc = add_changelog(repo_root, args.add_revision.strip(), date, args.targets, args.refs,
                               args.rev_ver, args.dry_run)
        else:
            rc = add_revision(repo_root, args.add_revision.strip(), date, author, args.rev_ver, args.dry_run)
        if rc != EXIT_OK or args.revision_only:
            return rc

    stage_paths = [p for p in STAGE_PATHS_V4 if (repo_root / p).exists()] if is_v4_layout(repo_root) \
        else [CONTRACTS_REL]
    if is_changelog_mode(repo_root) and not is_v4_layout(repo_root):
        stage_paths.append(CHANGELOG_REL)

    # ---- 헤더 요약 -----------------------------------------
    _info("=" * 60)
    _info(f" 커밋 대상: {', '.join(stage_paths)}")
    _info(f" 이력 모드: {'통합 변경 이력(CHANGELOG)' if is_changelog_mode(repo_root) else '문서별 개정 이력'}")
    _info(f" 저장소   : {repo_root}")
    _info(f" 메시지   : {args.message}")
    if args.dry_run:
        _info(" 모드     : DRY-RUN (실제 커밋 없음)")
    if args.strict:
        _info(" 모드     : STRICT (선택 문서 필수)")
    _info("=" * 60)

    # ---- [1/4] 변경 사항 확인 ------------------------------
    _info()
    _info("[1/4] 변경 사항 확인")
    status = _run(["git", "status", "--short", *stage_paths], cwd=repo_root, check=True)
    if status.stdout.strip():
        print(status.stdout, end="")
    else:
        _info("  (변경 사항 없음)")

    # 연계 문서 변경 감지 안내
    rel_changed = []
    for rdoc in RELATED_DOCS:
        s = _run(["git", "status", "--short", rdoc], cwd=repo_root, check=False)
        if s.stdout.strip():
            rel_changed.append(rdoc)
    if rel_changed:
        _info()
        _info("  [참고] 연계 문서 변경 감지 (계약 외 별도 커밋 권장):")
        for rc in rel_changed:
            _info(f"    * {rc}")

    if args.strict and is_changelog_mode(repo_root):
        rc = check_changelog_staged(repo_root)
        if rc != EXIT_OK:
            return rc

    if args.dry_run:
        _info()
        _info("[DRY-RUN] 검증 완료. git add / commit 생략")
        return EXIT_OK

    # ---- [2/4] staging -------------------------------------
    _info()
    _info("[2/4] staging")
    try:
        _run(["git", "add", *stage_paths], cwd=repo_root, check=True)
    except subprocess.CalledProcessError as e:
        _err("git add 실패")
        if e.stderr:
            print(e.stderr.strip(), file=sys.stderr)
        return EXIT_GIT

    # ---- [3/4] staged 파일 목록 ----------------------------
    staged = _run(
        ["git", "diff", "--cached", "--name-only", "--", *stage_paths],
        cwd=repo_root, check=True,
    ).stdout.strip()

    if not staged:
        _info()
        _info("[INFO] staging된 변경 사항이 없습니다. 커밋을 생략합니다.")
        return EXIT_OK

    _info()
    _info("[3/4] staged 파일:")
    for line in staged.splitlines():
        _info(f"  + {line}")

    # ---- [4/4] 커밋 ----------------------------------------
    _info()
    _info("[4/4] 커밋")
    commit = _run(["git", "commit", "-m", args.message], cwd=repo_root, check=False)
    if commit.stdout:
        print(commit.stdout, end="")
    if commit.stderr:
        print(commit.stderr, end="", file=sys.stderr)

    if commit.returncode != 0:
        _err("커밋 실패 (returncode != 0)")
        return EXIT_GIT

    # ---- 요약 ----------------------------------------------
    _info()
    _info("=" * 60)
    _info(" ✅ 커밋 완료")
    _info("=" * 60)

    summary = _run(
        ["git", "log", "-1", "--pretty=format:%h %s%nauthor: %an <%ae>%ndate  : %ad",
         "--date=iso"],
        cwd=repo_root, check=True,
    ).stdout
    if summary:
        print(summary)
    _info()

    branch = _run(
        ["git", "rev-parse", "--abbrev-ref", "HEAD"],
        cwd=repo_root, check=True,
    ).stdout.strip()
    _info(" 다음 단계:")
    _info(f"   git push origin {branch}")

    return EXIT_OK


# ============================================================
# entrypoint
# ============================================================
if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        _err("사용자 중단")
        sys.exit(EXIT_INT)
