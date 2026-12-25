#!/usr/bin/env python3
"""
소스명   : tool_task_fill_0204.py
분류     : 계획 도구(0204_020 단위 10)
모듈명   : 카탈로그 `사용자 과업` 열 채우기 + 과업 × 진입점 행렬
기능 요약:
  - UF(화면 기능): 통폐합 안 `_16` §2 목표 기능 표의 "흡수하는 현행" 열(UF-xxx, 범위 UF-001~011, 묶음 G-xx)
    → 목표 기능(F/M) → 과업 코드. 묶음 G-xx는 카탈로그 §7의 "포함 ID"로 펼친다
  - ER·CF·AP: 이 스크립트의 대응표(행 내용을 보고 정한 값, P2 사용자 과업 모델)
  - 카탈로그 각 행의 `사용자 과업` 열(끝에서 두 번째 칸)을 쓴다(--write). 이미 다른 값이 있으면 덮어쓰지 않고 보고(--force면 덮어씀)
  - 과업 × 현행 진입점(UF 위치 경로 1단계) 행렬을 Markdown으로 출력(--matrix)
과업 코드: J1~J8(과업) · S1 일반 설정 · S2 기기 관리 · S3 하드웨어·진단 · D 개발 도구 · X 공통 기반(내비게이션·저장 구조·내부 코드)
사용:
  python src/v0204/impl_plan/0204_020/tools/tool_task_fill_0204.py            # 미리보기(바뀔 행 수·미대응 UF)
  python src/v0204/impl_plan/0204_020/tools/tool_task_fill_0204.py --write    # 카탈로그에 쓰기
  python src/v0204/impl_plan/0204_020/tools/tool_task_fill_0204.py --matrix   # §2.3 분포·§2.4 위치 행렬·서로 다른 위치
  python src/v0204/impl_plan/0204_020/tools/tool_task_fill_0204.py --write --force  # 대응표 보정 후 다른 값도 덮어쓰기
관련 문서: 0204_020_10_prd_03.md §2 · 0204_020_15_inventory_01.md · 0204_020_16_consolidation_01.md §2
"""
from __future__ import annotations

import argparse
import re
import sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
DOC = HERE.parent
INV = DOC / "0204_020_15_inventory_01.md"
CONS = DOC / "0204_020_16_consolidation_01.md"

TASK_ORDER = ["J1", "J2", "J3", "J4", "J5", "J6", "J7", "J8", "S1", "S2", "S3", "D", "X"]
TASK_NAME = {
    "J1": "켜기·끄기·세기", "J2": "바람 고르기", "J3": "알아서 쾌적하게", "J4": "잠잘 때",
    "J5": "정해진 때에", "J6": "나만의 바람", "J7": "상태 보기", "J8": "말로 시키기",
    "S1": "일반 설정", "S2": "기기 관리", "S3": "하드웨어·진단", "D": "개발 도구", "X": "공통 기반",
}
# 목표 기능 → 과업 (`_16` §2 절 구성: F-20 바람 실험실은 '나만의 바람', F-21 기록·분석은 '상태 보기')
F2J = {
    "F-01": "J1", "F-02": "J1", "F-03": "J1",
    "F-04": "J2", "F-05": "J2", "F-06": "J2",
    "F-07": "J3", "F-08": "J3", "F-09": "J3",
    "F-10": "J4", "F-11": "J4",
    "F-12": "J5", "F-13": "J5", "F-14": "J5",
    "F-15": "J6", "F-16": "J6", "F-20": "J6",
    "F-17": "J7", "F-21": "J7",
    "F-18": "J8",
    "F-19": "S1", "M-01": "S2", "M-02": "S3",
}
# `_16` §2 표에 없는 UF 보충(근거: `_16` §3 처리표·메뉴 밖 절)
UF_EXTRA = {
    "UF-106": "D",  # 오프라인 시연(메뉴 밖)
    "UF-103": "X",  # 사이드바 — 모든 과업의 진입 구조(목표 화면 구성은 `_16` §5)
    "UF-104": "X",  # 모바일 하단 탭 — 같음
}

# P2 재점검(2026-12-24) 보정: ER-02 판정 10단계에 프로필 단계(→J6), ER-05 래치 해제에 사용자 직접 조작(→J1),
# ER-15 정지 사유에 USER_STOP(→J1), AP-028 /control/ack는 끄기 예약 뒤 래치에도 쓴다(→J5).
# AI 비용·키·사용량(CF-038·AP-062~064)은 `_16` Q-07 A 결정대로 S2(M-01)다 — J8 아님.
ER = {
    "ER-01": "J7", "ER-02": "J1·J5·J6", "ER-03": "J7", "ER-04": "X", "ER-05": "J1·J4·J5", "ER-06": "J5",
    "ER-07": "J2·J3·J6", "ER-08": "X", "ER-09": "J7", "ER-10": "J2·J6", "ER-11": "J1", "ER-12": "J1",
    "ER-13": "J1", "ER-14": "J5", "ER-15": "J1·J4·J5", "ER-16": "J5", "ER-17": "J5", "ER-18": "J4·J5",
    "ER-19": "J5", "ER-20": "J5", "ER-21": "J5", "ER-22": "J3", "ER-23": "J5", "ER-24": "J2",
    "ER-25": "J2·J6", "ER-26": "J2", "ER-27": "J2", "ER-28": "J2", "ER-29": "J2", "ER-30": "S3",
    "ER-31": "J1·S3", "ER-32": "X", "ER-33": "J1", "ER-34": "J4·J6", "ER-35": "J3", "ER-36": "J3",
    "ER-37": "J3", "ER-38": "J3", "ER-39": "J5", "ER-40": "J2", "ER-41": "J6", "ER-42": "J5",
    "ER-43": "X",
}
CF = {
    "CF-001": "X", "CF-002": "J5·S3", "CF-003": "J5·S3", "CF-004": "J2", "CF-005": "S3", "CF-006": "X",
    "CF-007": "X", "CF-008": "X", "CF-009": "X", "CF-010": "X", "CF-011": "X", "CF-012": "J5",
    "CF-013": "J5", "CF-014": "J5", "CF-015": "J5", "CF-016": "S3", "CF-017": "S3", "CF-018": "J4·S3",
    "CF-019": "S3", "CF-020": "S3", "CF-021": "S2", "CF-022": "S2", "CF-023": "S3", "CF-024": "S3",
    "CF-025": "S2", "CF-026": "J6", "CF-027": "J4·J6", "CF-028": "S2", "CF-029": "S2", "CF-030": "S2",
    "CF-031": "J2", "CF-032": "J2·J6", "CF-033": "J2", "CF-034": "X", "CF-035": "X", "CF-036": "X",
    "CF-037": "J3", "CF-038": "S2", "CF-039": "S1",
}
AP = {
    "AP-001": "S2", "AP-002": "S2", "AP-003": "S2·S3", "AP-004": "S2", "AP-005": "S2", "AP-006": "S3",
    "AP-007": "S3", "AP-008": "S3", "AP-009": "S2", "AP-010": "S2", "AP-011": "X", "AP-012": "S2",
    "AP-013": "S2", "AP-014": "S2", "AP-015": "J7", "AP-016": "J1·J2·J3·J6", "AP-017": "J1",
    "AP-018": "J1", "AP-019": "J1", "AP-020": "J5", "AP-021": "J7", "AP-022": "J5", "AP-023": "J6",
    "AP-024": "J1", "AP-025": "J2", "AP-026": "J2", "AP-027": "J1", "AP-028": "J4·J5", "AP-029": "J6",
    "AP-030": "J5", "AP-031": "J6", "AP-032": "J7", "AP-033": "J5·S3", "AP-034": "S3", "AP-035": "J3·J7",
    "AP-036": "J3", "AP-037": "S3", "AP-038": "S3", "AP-039": "S3", "AP-040": "S2", "AP-041": "S3",
    "AP-042": "J2", "AP-043": "J2·J6", "AP-044": "J2·J6", "AP-045": "J5", "AP-046": "J5", "AP-047": "J6",
    "AP-048": "J6", "AP-049": "J6", "AP-050": "J7", "AP-051": "J7", "AP-052": "J7", "AP-053": "J4·J7",
    "AP-054": "J4·J7", "AP-055": "J7", "AP-056": "J7", "AP-057": "J8", "AP-058": "J8", "AP-059": "J8",
    "AP-060": "J8", "AP-061": "J8", "AP-062": "S2", "AP-063": "S2", "AP-064": "S2", "AP-065": "S2",
    "AP-066": "S2", "AP-067": "X", "AP-068": "J7", "AP-069": "J7", "AP-070": "J7", "AP-071": "J7",
    "AP-072": "S3",
    **{f"AP-{n:03d}": "J8" for n in range(73, 87)},  # AI 도구 14종
}


def _expand_ids(text: str, prefix: str) -> list[str]:
    """'UF-001~011', 'UF-043~045·052·092', 'UF-012·091·097' 형태를 펼친다."""
    out: list[str] = []
    for m in re.finditer(rf"{prefix}-(\d{{3}}(?:~(?:{prefix}-)?\d{{3}})?(?:·\d{{3}}(?:~\d{{3}})?)*)", text):
        for tok in m.group(1).split("·"):
            a, _, b = tok.replace(f"{prefix}-", "").partition("~")
            out += [f"{prefix}-{n:03d}" for n in range(int(a), int(b or a) + 1)]
    return out


def group_members(inv_text: str) -> dict[str, list[str]]:
    """카탈로그 §7: G-xx → 포함 UF."""
    sec = inv_text.split("## 7. 기능 묶음 (G)", 1)[1]
    res: dict[str, list[str]] = {}
    for line in sec.splitlines():
        m = re.match(r"\| (G-\d{2}) \|", line)
        if m:
            res[m.group(1)] = _expand_ids(line.split("|")[-2], "UF")
    return res


def uf_tasks(inv_text: str, cons_text: str) -> dict[str, set[str]]:
    groups = group_members(inv_text)
    sec = cons_text.split("## 2. 목표 기능 체계", 1)[1].split("## 3. ", 1)[0]
    res: dict[str, set[str]] = defaultdict(set)
    for line in sec.splitlines():
        m = re.match(r"\| ((?:F|M)-\d{2}) \|", line)
        if not m or m.group(1) not in F2J:
            continue
        task = F2J[m.group(1)]
        cells = line.split("|")
        absorb = cells[5] if len(cells) > 6 else ""  # "흡수하는 현행" 열
        ids = set(_expand_ids(absorb, "UF"))
        for g in re.findall(r"G-\d{2}", absorb):
            # "G-xx(UF-…)"처럼 괄호로 일부만 지정한 경우는 괄호의 UF만, 괄호가 없으면 묶음 전체
            if not re.search(rf"{g}[^,，]*?\(UF-", absorb):
                ids |= set(groups.get(g, []))
        for uf in ids:
            res[uf].add(task)
    for uf, t in UF_EXTRA.items():
        res[uf].add(t)
    return res


def _loc(cell: str) -> str:
    """UF 위치 칸을 '서로 다른 화면 위치' 하나로 정규화한다.
    `/home` · `/home/control`처럼 두 단계로 적힌 칸은 더 구체적인 쪽(마지막)을 쓰고, 괄호 설명은 지운다
    (예: '규칙 편집기(모달, 8곳에서 열림)' → '규칙 편집기' — 여는 곳 수는 카탈로그 §6.1 D 묶음에 있다)."""
    last = cell.split(" · ")[-1]
    last = re.sub(r"[（(].*?[)）]", "", last.replace("`", "")).strip()
    return last


def _fmt(tasks: set[str] | str) -> str:
    if isinstance(tasks, str):
        return tasks
    return "·".join(t for t in TASK_ORDER if t in tasks)


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="카탈로그 사용자 과업 열 채우기")
    ap.add_argument("--write", action="store_true", help="카탈로그에 쓰기")
    ap.add_argument("--matrix", action="store_true", help="과업별 분포(§2.3)·위치 행렬·서로 다른 위치(§2.4) 출력")
    ap.add_argument("--force", action="store_true", help="기존 값과 다른 행도 계산값으로 덮어쓴다(대응표 보정 후)")
    a = ap.parse_args()

    inv = INV.read_text(encoding="utf-8")
    uf = uf_tasks(inv, CONS.read_text(encoding="utf-8"))
    table = {**{k: _fmt(v) for k, v in uf.items()}, **ER, **CF, **AP}

    lines = inv.splitlines()
    changed, missing, conflict = 0, [], []
    entry: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))
    dist: dict[str, dict[str, int]] = defaultdict(lambda: defaultdict(int))  # 과업 → 종류(UF·ER·CF·AP) → 행 수
    locs: dict[str, set[str]] = defaultdict(set)  # 과업 → 서로 다른 현행 화면 위치
    for i, line in enumerate(lines):
        m = re.match(r"\| ((?:UF|ER|CF|AP)-\d{2,3}) \|", line)
        if not m:
            continue
        rid = m.group(1)
        cells = line.split("|")
        cur = cells[-3].strip()
        val = table.get(rid)
        if not val:
            missing.append(rid)
            continue
        for t in val.split("·"):
            dist[t][rid[:2]] += 1
        if rid.startswith("UF"):
            route = re.search(r"`(/[a-z]+)", cells[2])
            top = route.group(1) if route else "(전역)"
            loc = _loc(cells[2])
            for t in val.split("·"):
                entry[t][top] += 1
                locs[t].add(loc)
        if cur and cur != val and not a.force:
            conflict.append((rid, cur, val))
            continue
        if cur != val:
            cells[-3] = f" {val} "
            lines[i] = "|".join(cells)
            changed += 1

    print(f"[task-fill] 바뀔 행 {changed} · 미대응 {len(missing)} · 기존 값과 다름 {len(conflict)}")
    if missing:
        print("  미대응:", ", ".join(missing))
    for rid, cur, val in conflict:
        print(f"  다름: {rid} 기존='{cur}' 계산='{val}'")

    if a.matrix:
        tops = sorted({k for d in entry.values() for k in d})
        print("\n| 과업 | " + " | ".join(f"`{t}`" for t in tops) + " | 진입점 수 |")
        print("|---|" + "---:|" * len(tops) + "---:|")
        for t in TASK_ORDER:
            if t not in entry:
                continue
            row = [str(entry[t].get(k, "")) for k in tops]
            print(f"| {t} {TASK_NAME[t]} | " + " | ".join(row) + f" | {sum(entry[t].values())} |")
        print("\n| 과업 | 화면 UF | 엔진 ER | 설정 CF | API AP |")
        print("|---|---:|---:|---:|---:|")
        for t in TASK_ORDER:
            d = dist.get(t, {})
            print(f"| {t} {TASK_NAME[t]} | " + " | ".join(str(d.get(k, 0)) for k in ("UF", "ER", "CF", "AP")) + " |")
        print("\n| 과업 | 서로 다른 현행 위치 수 | 위치 |")
        print("|---|---:|---|")
        for t in TASK_ORDER:
            if t in locs:
                print(f"| {t} {TASK_NAME[t]} | {len(locs[t])} | " + " · ".join(sorted(locs[t])) + " |")
        print(f"\n(과업-위치 쌍 합계 {sum(len(v) for t, v in locs.items() if t not in ('D', 'X'))} — D·X 제외)")

    if a.write and changed and not missing:
        INV.write_text("\n".join(lines) + ("\n" if inv.endswith("\n") else ""), encoding="utf-8", newline="\n")
        print("[task-fill] 카탈로그에 썼다")
    elif a.write and missing:
        print("[task-fill] 미대응이 있어 쓰지 않았다")
        return 1
    return 0 if not missing else 1


if __name__ == "__main__":
    sys.exit(main())
