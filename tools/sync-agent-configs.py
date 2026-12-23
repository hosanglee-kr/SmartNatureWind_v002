#!/usr/bin/env python3
"""
소스명   : sync-agent-configs.py
분류     : 운영
모듈명   : .agents/ → .claude/ 설정 미러 동기화
기능 요약:
  - .agents/를 원천으로 rules·skills·workflows(commands)를 .claude/로 변환·생성(frontmatter globs 변환, 고아 파일 정리)
  - --check: drift만 감지(drift 시 exit 1) — CI·pre-commit 훅이 사용
관련 문서:
  - (없음)
사용:
  python tools/sync-agent-configs.py [--check]
"""
from __future__ import annotations

import argparse
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
AGENTS = ROOT / ".agents"
CLAUDE = ROOT / ".claude"

FRONTMATTER_RE = re.compile(r"^---\r?\n(.*?)\r?\n---\r?\n(.*)$", re.DOTALL)


def split_frontmatter(text: str) -> tuple[str, str]:
    m = FRONTMATTER_RE.match(text)
    return (m.group(1), m.group(2)) if m else ("", text)


def extract_globs(fm_raw: str) -> list[str]:
    m = re.search(r'^globs:\s*"?([^"\n]+)"?', fm_raw, re.MULTILINE)
    if not m:
        return []
    return [g.strip() for g in m.group(1).split(",") if g.strip()]


def convert_rule(agents_text: str) -> str:
    """Antigravity(trigger/globs) → Claude Code(paths)."""
    fm_raw, body = split_frontmatter(agents_text)
    if "trigger:" not in fm_raw:
        return body

    trigger_m = re.search(r"^trigger:\s*(\S+)", fm_raw, re.MULTILINE)
    trigger = trigger_m.group(1) if trigger_m else ""

    if trigger == "glob":
        globs = extract_globs(fm_raw)
        if not globs:
            return body
        paths_yaml = "\n".join(f'  - "{g}"' for g in globs)
        return f"---\npaths:\n{paths_yaml}\n---\n{body}"

    # model_decision / always_on → frontmatter 생략 (Claude Code는 항상 로드)
    return body


def convert_workflow(agents_text: str, fallback_desc: str) -> str:
    fm_raw, body = split_frontmatter(agents_text)
    if fm_raw:
        return agents_text
    m = re.search(r"^#\s+(.+)$", body, re.MULTILINE)
    desc = m.group(1).strip() if m else fallback_desc
    return f"---\ndescription: {desc}\n---\n\n{body}"


class SyncStats:
    def __init__(self) -> None:
        self.written = 0
        self.drift = 0
        self.removed = 0
        self.expected: set[Path] = set()


def _prune_orphans(check: bool, stats: SyncStats) -> None:
    """`.agents/` 원본이 사라진 `.claude/` 생성 미러를 감지(--check)·삭제한다.

    대상: `.claude/rules/*.md`, `.claude/commands/*.md`, 그리고 `.agents/skills/`에
    원본 폴더가 존재하는 스킬 폴더 내부 파일. 원본이 없는 스킬 폴더 자체는
    사용자가 직접 설치한 스킬일 수 있으므로 삭제하지 않고 경고만 출력한다.
    `.claude/settings*.json` 등 비생성 파일은 검사하지 않는다.
    """
    candidates: list[Path] = []
    for sub_dir in ("rules", "commands"):
        d = CLAUDE / sub_dir
        if d.is_dir():
            candidates.extend(sorted(d.glob("*.md")))
    skills_dst = CLAUDE / "skills"
    if skills_dst.is_dir():
        for skill_dir in sorted(skills_dst.iterdir()):
            if not skill_dir.is_dir():
                continue
            if not (AGENTS / "skills" / skill_dir.name).is_dir():
                print(f"[WARN] 원본 없는 스킬 폴더(유지): {skill_dir.relative_to(ROOT)}")
                continue
            candidates.extend(f for f in sorted(skill_dir.rglob("*")) if f.is_file())

    for f in candidates:
        if f in stats.expected:
            continue
        if check:
            print(f"[ORPHAN] {f.relative_to(ROOT)}")
            stats.drift += 1
        else:
            f.unlink()
            print(f"[remove] {f.relative_to(ROOT)}")
            stats.removed += 1


def _write_or_check(target: Path, content: str, check: bool, stats: SyncStats) -> None:
    stats.expected.add(target)
    if target.exists() and target.read_text(encoding="utf-8") == content:
        return
    if check:
        print(f"[DRIFT] {target.relative_to(ROOT)}")
        stats.drift += 1
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(content, encoding="utf-8")
    print(f"[write] {target.relative_to(ROOT)}")
    stats.written += 1


def sync_rules(check: bool, stats: SyncStats) -> None:
    src_dir = AGENTS / "rules"
    if not src_dir.is_dir():
        return
    for src in sorted(src_dir.glob("*.md")):
        converted = convert_rule(src.read_text(encoding="utf-8"))
        _write_or_check(CLAUDE / "rules" / src.name, converted, check, stats)


def sync_skills(check: bool, stats: SyncStats) -> None:
    src_dir = AGENTS / "skills"
    if not src_dir.is_dir():
        return
    for skill_dir in sorted(src_dir.iterdir()):
        if not (skill_dir / "SKILL.md").is_file():
            continue
        dst_dir = CLAUDE / "skills" / skill_dir.name
        for f in skill_dir.rglob("*"):
            if not f.is_file():
                continue
            target = dst_dir / f.relative_to(skill_dir)
            stats.expected.add(target)
            if check:
                if not target.exists() or target.read_bytes() != f.read_bytes():
                    print(f"[DRIFT] {target.relative_to(ROOT)}")
                    stats.drift += 1
            else:
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(f, target)
                stats.written += 1


def sync_workflows(check: bool, stats: SyncStats) -> None:
    src_dir = AGENTS / "workflows"
    if not src_dir.is_dir():
        return
    for src in sorted(src_dir.glob("*.md")):
        converted = convert_workflow(
            src.read_text(encoding="utf-8"), fallback_desc=src.stem
        )
        _write_or_check(CLAUDE / "commands" / src.name, converted, check, stats)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true", help="drift만 감지 (CI/pre-commit)")
    args = ap.parse_args()

    stats = SyncStats()
    sync_rules(args.check, stats)
    sync_skills(args.check, stats)
    sync_workflows(args.check, stats)
    _prune_orphans(args.check, stats)

    if args.check:
        print(f"\nCheck: {stats.drift} drift(s)")
        return 1 if stats.drift else 0

    print(f"\nSync complete: {stats.written} file(s) written, {stats.removed} orphan(s) removed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
