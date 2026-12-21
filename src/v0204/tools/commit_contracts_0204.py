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


def verify_required_files(repo_root: Path, strict: bool) -> None:
    """필수 계약 문서 존재 확인. --strict 시 선택 문서도 필수."""
    missing: List[str] = [rel for rel in REQUIRED_FILES if not (repo_root / rel).is_file()]
    if missing:
        _err("필수 문서 누락:")
        for m in missing:
            print(f"  - {m}", file=sys.stderr)
        sys.exit(EXIT_MISSING)

    # 선택 문서 검증 (OPTIONAL_FILES가 빈 튜플이면 자연히 통과)
    opt_missing = [rel for rel in OPTIONAL_FILES if not (repo_root / rel).is_file()]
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
    args = parser.parse_args()
    if (args.rev_ver or args.author or args.date or args.revision_only) and not args.add_revision:
        parser.error("--rev-ver/--author/--date/--revision-only 는 --add-revision 과 함께 사용")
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
        rc = add_revision(repo_root, args.add_revision.strip(), args.date or _dt.date.today().isoformat(),
                          author, args.rev_ver, args.dry_run)
        if rc != EXIT_OK or args.revision_only:
            return rc

    # ---- 헤더 요약 -----------------------------------------
    _info("=" * 60)
    _info(f" 커밋 대상: {CONTRACTS_REL}/")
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
    status = _run(["git", "status", "--short", CONTRACTS_REL], cwd=repo_root, check=True)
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

    if args.dry_run:
        _info()
        _info("[DRY-RUN] 검증 완료. git add / commit 생략")
        return EXIT_OK

    # ---- [2/4] staging -------------------------------------
    _info()
    _info("[2/4] staging")
    try:
        _run(["git", "add", CONTRACTS_REL], cwd=repo_root, check=True)
    except subprocess.CalledProcessError as e:
        _err("git add 실패")
        if e.stderr:
            print(e.stderr.strip(), file=sys.stderr)
        return EXIT_GIT

    # ---- [3/4] staged 파일 목록 ----------------------------
    staged = _run(
        ["git", "diff", "--cached", "--name-only", "--", CONTRACTS_REL],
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
