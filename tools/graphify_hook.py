#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
소스명   : graphify_hook.py
분류     : 그래프
모듈명   : graphify Git 훅 위임·그래프 수동 갱신 단일 경로
기능 요약:
  - post-checkout·post-commit 훅을 이 스크립트로 위임해 백그라운드에서
    `python -m graphify update . --force` → `python tools/graphify_sync_docs.py` → 보고서 재생성 순으로 실행(문서 노드 유지)
  - 보고서 재생성: 동기화된 graph.json으로 GRAPH_REPORT.md를 다시 만듦(Summary는 전체 그래프, God Node·Surprising·
    질문은 문서 노드를 뺀 코드 부분 그래프, 갱신 안내는 이 도구). 실패하면 기존 보고서 머리에 경고 블록을 넣음.
    graphify 내부 함수(report.generate 등)에 의존 — 확인 버전 graphifyy 0.9.132, 바뀌면 graph_check --stage37 P5로 재확인
    (대체 경로 시험: GRAPHIFY_REPORT_FAIL=1)
  - graph.json이 커밋본과 같으면 graphify-out/의 부수 변경(보고서 수치·mtime) 복원
  - install: .git/hooks/post-checkout·post-commit을 위임 훅으로 교체(원본 백업)
  - run: 동기 실행(재생성 + 문서 동기화) — update_graph.bat·AGENTS.md 원칙 2의 수동 갱신 경로
  - 건너뜀: GRAPHIFY_SKIP_HOOK=1, rebase/merge/cherry-pick 중, 보조 worktree, graphify-out 없음, 파일 체크아웃,
    커밋 변경이 graphify-out/뿐(재귀 방지), 실행 중 잠금
  - 로그: ~/.cache/graphify-rebuild.log
관련 문서:
  - (없음)
사용:
  python tools/graphify_hook.py run
  python tools/graphify_hook.py install
  (훅 내부) python tools/graphify_hook.py post-checkout <prev> <new> <flag> | post-commit
"""

import json
import os
import re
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
        regen_report()
        drop_cosmetic_churn()
        return 0
    finally:
        try:
            lp.unlink()
        except OSError:
            pass


REPORT_CMD = "- Run `python tools/graphify_hook.py run` after code or doc changes (re-sync docs; no API cost)."
REPORT_NOTE = ("> 문서 동기화(`graphify_sync_docs.py`) 후 `graphify_hook.py`가 다시 만든 보고서다. "
               "`graph.html`은 동기화 전 산출물이라 수치가 다르다.")


def _is_doc_node(d):
    return d.get("_origin") == "local_md_sync" and d.get("file_type") == "doc"


def _build_report(text_old):
    """동기화된 graph.json → GRAPH_REPORT.md 본문(prd 0204_019_37 DS-06)."""
    from graphify.analyze import god_nodes, suggest_questions, surprising_connections
    from graphify.cluster import score_all
    from graphify.paths import load_node_link_graph
    from graphify.report import generate, load_report_token_cost

    data = json.loads((OUT / "graph.json").read_text(encoding="utf-8"))
    G = load_node_link_graph(data)
    code = G.subgraph([n for n, d in G.nodes(data=True) if not _is_doc_node(d)]).copy()
    communities, labels = {}, {}
    for n, d in sorted(code.nodes(data=True)):
        cid = d.get("community")
        if cid is None:
            continue
        communities.setdefault(int(cid), []).append(n)
        if d.get("community_name"):
            labels.setdefault(int(cid), d["community_name"])
    m = re.search(r"- (\d+) files · ~([\d,]+) words", text_old)
    detection = {"total_files": int(m.group(1)) if m else len({d.get("source_file") for _, d in code.nodes(data=True)}),
                 "total_words": int(m.group(2).replace(",", "")) if m else 0}
    text = generate(G, communities, score_all(code, communities), labels, god_nodes(code),
                    surprising_connections(code, communities), detection, load_report_token_cost(OUT), ROOT.name,
                    suggested_questions=suggest_questions(code, communities, labels),
                    built_at_commit=data.get("built_at_commit"))
    # Corpus Check 절은 graphify 탐지 결과(미분류 파일 등)를 그대로 유지
    old_cc = re.search(r"## Corpus Check\n.*?(?=\n## )", text_old, re.S)
    if old_cc:
        text = re.sub(r"## Corpus Check\n.*?(?=\n## )", lambda _: old_cc.group(0), text, count=1, flags=re.S)
    text = re.sub(r"- Run `graphify update \.`[^\n]*", REPORT_CMD, text)
    first, _, rest = text.partition("\n")
    note = f"{REPORT_NOTE} 엣지 수는 같은 노드 쌍의 링크를 하나로 센 값이다(`graph.json` 링크 {len(data.get('links', []))}개)."
    return f"{first}\n\n{note}\n{rest}"


def regen_report():
    """문서 동기화 뒤 GRAPH_REPORT.md 재생성. 실패하면 기존 보고서 머리에 경고 블록(대체 경로)."""
    rp = OUT / "GRAPH_REPORT.md"
    try:
        text_old = rp.read_text(encoding="utf-8") if rp.exists() else ""
    except OSError:
        text_old = ""
    try:
        if os.environ.get("GRAPHIFY_REPORT_FAIL") == "1":  # 대체 경로 시험용
            raise RuntimeError("GRAPHIFY_REPORT_FAIL=1")
        rp.write_text(_build_report(text_old), encoding="utf-8", newline="\n")
        log("report: 재생성 (동기화 후 그래프 기준)")
    except Exception as e:  # graphify 내부 API 변경 등 — 동기화 결과는 유지하고 보고서만 경고
        try:
            g = json.loads((OUT / "graph.json").read_text(encoding="utf-8"))
            deg = {}
            for e2 in g.get("links", []):
                for k in ("source", "target"):
                    deg[e2[k]] = deg.get(e2[k], 0) + 1
            orphan = sum(1 for n in g.get("nodes", []) if deg.get(n["id"], 0) <= 1)
            nums = f"노드 {len(g.get('nodes', []))} · 링크 {len(g.get('links', []))} · 고아(차수 1 이하) {orphan}"
        except (OSError, ValueError, KeyError):
            nums = "graph.json 읽기 실패"
        warn = ("> ⚠ **이 보고서는 문서 동기화 전 산출물이다** — 보고서 재생성 실패"
                f"({type(e).__name__}). `graph.json` 기준: {nums}. 갱신은 `python tools/graphify_hook.py run`.\n\n")
        body = re.sub(r"^> ⚠ \*\*이 보고서는 문서 동기화 전 산출물이다\*\*[^\n]*\n\n", "", text_old)
        try:
            rp.write_text(warn + body, encoding="utf-8", newline="\n")
        except OSError:
            pass
        log(f"report: fallback ({type(e).__name__})")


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
