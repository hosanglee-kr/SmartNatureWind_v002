#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tools/graphify_hook.py — graphify Git 훅 위임 대상 (BL-033)

문제: `graphify hook install`이 설치한 post-checkout/post-commit 훅은 "코드만" 재생성하고
      graphify_sync_docs.py(문서 노드)를 실행하지 않아, 브랜치 전환 시 문서 노드가 빠진 그래프로
      graphify-out/ 을 덮어쓴다(post-commit은 노드 감소 시 덮어쓰기 거부 + 캐시 파일만 변경).
해결: 두 훅을 이 스크립트로 위임해, 백그라운드에서
      `python -m graphify update . --force` → `python tools/graphify_sync_docs.py` 순으로 실행한다
      (적용본 §P P-06 수동 절차와 동일 결과).

사용법:
  python tools/graphify_hook.py install        # .git/hooks/post-checkout·post-commit 을 위임 훅으로 교체(원본 백업)
  python tools/graphify_hook.py run            # 동기 실행 (재생성 + 문서 동기화) — 수동 갱신의 단일 경로
                                               # (update_graph.bat·AGENTS.md 원칙 2가 이 명령을 쓴다, 0204_019_26 DS-13)
  (훅 내부) graphify_hook.py post-checkout <prev> <new> <flag> / post-commit

건너뛰는 경우: GRAPHIFY_SKIP_HOOK=1, rebase/merge/cherry-pick 중, 보조 worktree, graphify-out 없음,
              파일 체크아웃(브랜치 전환 아님), 커밋 변경이 graphify-out/ 뿐(재귀 방지), 실행 중 잠금.
로그: ~/.cache/graphify-rebuild.log
"""

import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / os.environ.get("GRAPHIFY_OUT", "graphify-out")
LOG = Path.home() / ".cache" / "graphify-rebuild.log"
HOOKS = ("post-checkout", "post-commit")
ECHO = False  # `run`(수동 실행)에서는 로그를 콘솔에도 출력
MARK = "# SmartNatureWind: tools/graphify_hook.py 위임 (BL-033)"


def git(*args):
    r = subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace")
    return r.stdout.strip() if r.returncode == 0 else ""


def git_dir():
    return Path(git("rev-parse", "--absolute-git-dir") or (ROOT / ".git"))


def lock_path():
    return git_dir() / "graphify_hook.lock"


def log(msg):
    LOG.parent.mkdir(parents=True, exist_ok=True)
    with LOG.open("a", encoding="utf-8") as f:
        f.write(f"[graphify_hook {time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}\n")
    if ECHO:
        print(f"[graphify_hook] {msg}", flush=True)


def should_skip(event, args):
    if os.environ.get("GRAPHIFY_SKIP_HOOK", "0") == "1":
        return "GRAPHIFY_SKIP_HOOK=1"
    if not OUT.is_dir():
        return "graphify-out 없음"
    gd = git_dir()
    if any((gd / p).exists() for p in ("rebase-merge", "rebase-apply", "MERGE_HEAD", "CHERRY_PICK_HEAD")):
        return "rebase/merge/cherry-pick 중"
    if git("rev-parse", "--git-dir") != git("rev-parse", "--git-common-dir"):
        return "보조 worktree"
    if event == "post-checkout":
        prev, new, flag = (list(args) + ["", "", ""])[:3]
        if flag != "1":
            return "파일 체크아웃"
        if prev == new:
            return "트리 변화 없음"
    if event == "post-commit":
        files = [f for f in git("diff-tree", "--no-commit-id", "--name-only", "-r", "HEAD").splitlines() if f]
        out_prefix = OUT.name + "/"
        if files and all(f.startswith(out_prefix) for f in files):
            return "graphify-out 만 변경된 커밋"
    lp = lock_path()
    if lp.exists() and time.time() - lp.stat().st_mtime < 900:
        return "다른 재생성 실행 중(잠금)"
    return None


def rebuild():
    """동기 실행: 코드 그래프 재생성(--force) → 문서 노드 동기화."""
    env = dict(os.environ, PYTHONHASHSEED="0", PYTHONIOENCODING="utf-8")
    env.setdefault("GRAPHIFY_MAX_WORKERS", "1")
    lp = lock_path()
    lp.write_text(str(os.getpid()), encoding="utf-8")
    try:
        steps = (
            ("graphify update --force", [sys.executable, "-m", "graphify", "update", ".", "--force"]),
            ("graphify_sync_docs", [sys.executable, str(ROOT / "tools" / "graphify_sync_docs.py")]),
        )
        for name, cmd in steps:
            r = subprocess.run(cmd, cwd=ROOT, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace")
            tail = (r.stdout.strip().splitlines() or [""])[-1]
            log(f"{name}: exit={r.returncode} {tail[:160]}")
            if r.returncode != 0:
                log(f"{name} 실패 — 이후 단계 중단: {r.stderr.strip()[-300:]}")
                return r.returncode
        drop_cosmetic_churn()
        return 0
    finally:
        try:
            lp.unlink()
        except OSError:
            pass


_DERIVED = {"community", "community_name"}


def _graph_key(g):
    """그래프 내용 비교 키: 노드·링크·하이퍼엣지 집합 (순서·군집 번호/이름·built_at_commit 무시).

    군집(community)은 실행마다 배정이 흔들리고 built_at_commit 은 커밋마다 바뀌는 파생 값이다.
    """
    def items(xs):
        return sorted(json.dumps({k: v for k, v in x.items() if k not in _DERIVED}, sort_keys=True, ensure_ascii=False)
                      for x in xs)
    return items(g.get("nodes", [])), items(g.get("links", [])), items(g.get("hyperedges", []))


def drop_cosmetic_churn():
    """graph.json 이 커밋본과 같으면(그래프 내용 불변) graphify-out/ 을 커밋본으로 되돌린다.

    graphify 재생성은 내용이 같아도 GRAPH_REPORT.md(근사 중심성 수치)·.graphify_build_state.json(mtime)·
    graph.json(built_at_commit, 군집 배정·순서)이 실행마다 달라져, 내용 변화 없는 브랜치 전환에도
    작업 트리가 더러워진다(BL-033 실측). 노드·링크 내용이 바뀐 경우에는 손대지 않는다.
    """
    rel = f"{OUT.name}/graph.json"
    if not git("ls-files", rel):
        return
    committed = subprocess.run(["git", "show", f"HEAD:{rel}"], cwd=ROOT, capture_output=True,
                               text=True, encoding="utf-8", errors="replace")
    try:
        same = committed.returncode == 0 and _graph_key(json.loads(committed.stdout)) == \
            _graph_key(json.loads((ROOT / rel).read_text(encoding="utf-8")))
    except (ValueError, OSError):
        same = False
    if same:
        subprocess.run(["git", "checkout", "--", OUT.name + "/"], cwd=ROOT, capture_output=True)
        log("graph.json 커밋본과 동일 — graphify-out 부수 변경(보고서 수치·mtime) 복원")
    else:
        log("graph.json 변경됨 — 재생성 결과 유지 (커밋 대상: chore(graphify), Refs: none)")


def launch_background(event):
    """git 명령을 막지 않도록 분리 프로세스로 rebuild 실행."""
    cmd = [sys.executable, str(Path(__file__).resolve()), "run"]
    kw = {"cwd": ROOT, "stdin": subprocess.DEVNULL, "stdout": subprocess.DEVNULL, "stderr": subprocess.DEVNULL}
    if os.name == "nt":
        kw["creationflags"] = 0x00000008 | 0x00000200  # DETACHED_PROCESS | CREATE_NEW_PROCESS_GROUP
    else:
        kw["start_new_session"] = True
    subprocess.Popen(cmd, **kw)
    print(f"[graphify_hook] {event}: 백그라운드 그래프 재생성+문서 동기화 시작 (log: {LOG})")


def install():
    hooks_dir = git_dir() / "hooks"
    hooks_dir.mkdir(parents=True, exist_ok=True)
    for h in HOOKS:
        p = hooks_dir / h
        if p.exists() and MARK not in p.read_text(encoding="utf-8", errors="replace"):
            bak = hooks_dir / f"{h}.graphify-orig"
            if not bak.exists():
                p.replace(bak)
                print(f"[graphify_hook] 원본 백업: {bak.name}")
        p.write_text(
            "#!/bin/sh\n"
            f"{MARK}\n"
            "# 재설치: python tools/graphify_hook.py install  |  끄기: GRAPHIFY_SKIP_HOOK=1\n"
            '_GFY_HOOK="$(git rev-parse --show-toplevel)/tools/graphify_hook.py"\n'
            '[ -f "$_GFY_HOOK" ] || exit 0  # 도구가 없는 이전 브랜치에서는 아무것도 하지 않음\n'
            f'exec python "$_GFY_HOOK" {h} "$@"\n',
            encoding="utf-8", newline="\n")
        try:
            p.chmod(0o755)
        except OSError:
            pass
        print(f"[graphify_hook] 설치: {p}")
    return 0


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass
    if len(sys.argv) < 2:
        print(__doc__)
        return 1
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == "install":
        return install()
    if cmd == "run":
        global ECHO
        ECHO = True
        log("run: 그래프 재생성(--force) + 문서 동기화 시작")
        return rebuild()
    if cmd in HOOKS:
        why = should_skip(cmd, args)
        if why:
            log(f"{cmd}: 건너뜀 ({why})")
            return 0
        launch_background(cmd)
        return 0
    print(f"알 수 없는 명령: {cmd}")
    return 1


if __name__ == "__main__":
    sys.exit(main())
