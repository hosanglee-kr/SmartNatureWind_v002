"""
소스명   : check_inv_coverage_0204.py
분류     : 게이트
모듈명   : 0204_020 카탈로그 누락·대응 검사
기능 요약:
  - sources.json(원천 목록)과 카탈로그(0204_020_15_inventory_01.md)를 대조해 빠진 항목을 보고한다
    · 라우트·사이드바·하단 탭 → UF 행 / API 경로·메서드·화면 클라이언트 메서드·AI 도구 → AP 행
    · 설정 JSON 키·NVS 키 → CF 행 / 제어 엔진 열거자 → ER 행
  - --task: 모든 UF·ER·CF·AP 행의 `사용자 과업` 열(끝에서 두 번째)이 채워졌고 과업 코드(J1~J8·S1~S3·D·X)인지 검사(P2 이후)
  - --trace: 모든 행의 `목표 대응` 열(마지막)이 채워졌고 `유지`·`흡수→`·`이동→`·`삭제(`로 시작하는지 검사(P5 이후, C10·C12)
  - ID 중복도 검사한다. 오류가 있을 때만 exit 1
관련 문서:
  - src/v0204/impl_plan/0204_020/0204_020_12_plan_checklist_01.md §2 INV_COVERAGE
사용:
  python src/v0204/impl_plan/0204_020/tools/check_inv_coverage_0204.py [--inventory PATH] [--src PATH] [--task] [--trace]
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
DEFAULT_SRC = HERE / "out" / "sources.json"
DEFAULT_INV = HERE.parent / "0204_020_15_inventory_01.md"
TAG = "[check_inv_coverage]"
PREFIXES = ("UF", "ER", "CF", "AP")
ENUM_FAMILY = re.compile(r"^EN_(?:CT10_)?(?:SESSION|TRIGGER|RUN|STATE|PAUSE|REASON|RC_UNIT|RC_ACTION)_")


def parse_rows(md: str):
    """ID로 시작하는 표 행 → {prefix: [(id, cells, line_no, raw)]}"""
    rows = defaultdict(list)
    for no, line in enumerate(md.split("\n"), 1):
        m = re.match(r"^\|\s*((UF|ER|CF|AP)-[\w-]+)\s*\|", line)
        if not m:
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        rows[m.group(2)].append((m.group(1), cells, no, line))
    return rows


def has_token(text: str, token: str) -> bool:
    return re.search(r"(?<![\w/.-])" + re.escape(token) + r"(?![\w-])", text) is not None


TASK_CODES = {"J1", "J2", "J3", "J4", "J5", "J6", "J7", "J8", "S1", "S2", "S3", "D", "X"}  # prd §2.2


def main() -> int:
    # 파이프·리디렉션 시 Windows 기본 인코딩(cp949)으로 한글·기호 출력이 실패하지 않게 고정
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--src", default=str(DEFAULT_SRC))
    ap.add_argument("--inventory", default=str(DEFAULT_INV))
    ap.add_argument("--task", action="store_true", help="사용자 과업 열 채움 검사")
    ap.add_argument("--trace", action="store_true", help="목표 대응 열 채움 검사")
    a = ap.parse_args()

    src = json.loads(Path(a.src).read_text(encoding="utf-8"))
    inv_path = Path(a.inventory)
    md = inv_path.read_text(encoding="utf-8")
    rows = parse_rows(md)
    blob = {p: "\n".join(r[3] for r in rows[p]) for p in PREFIXES}
    errs, stats = [], Counter()

    def miss(code, cat, item, where, fix):
        errs.append(f"{TAG} ERROR {code} {cat} {item} — {where}에 없음 — {fix}")

    # 1) 화면 라우트·사이드바·하단 탭 → UF
    for cat in ("routes", "nav", "bottom_tabs"):
        for r in src[cat]:
            stats[cat] += 1
            if not has_token(blob["UF"], f"`{r['path']}`"):
                miss("C01", cat, r["path"], "UF 행", "해당 화면 기능 행에 경로를 `…`로 적는다")

    # 2) API 경로·메서드 → AP (메서드 열 = 2번째 셀, 경로 열 = 3번째 셀)
    ap_cells = [(c[1], c[2]) for _, c, _, _ in rows["AP"] if len(c) > 2]
    for e in src["api_doc"]:
        stats["api_doc"] += 1
        ok = any(f"`{e['path']}`" in pc and e["method"] in re.split(r"[·,\s]+", mc) for mc, pc in ap_cells)
        if not ok:
            miss("C02", "api_doc", f"{e['method']} {e['path']}", "AP 행(메서드·경로)", "AP 표에 메서드·경로를 적는다")
    for c in src["api_client"]:
        stats["api_client"] += 1
        if not has_token(blob["AP"], f"`{c['method']}`"):
            miss("C03", "api_client", c["method"], "AP 행", "화면 클라이언트 열에 메서드를 적는다")
    for t in src["ai_tools"]:
        stats["ai_tools"] += 1
        if not has_token(blob["AP"], f"`{t['name']}`"):
            miss("C04", "ai_tools", t["name"], "AP 행", "AI 도구 행을 추가한다")

    # 3) 설정 JSON 키 → CF (같은 파일 행에서 묶음 기준 상대 경로로 대조)
    cf_by_file = defaultdict(list)
    for _, c, _, raw in rows["CF"]:
        fm = re.search(r"`([\w.-]+\.json)`", c[1] if len(c) > 1 else "")
        node = re.search(r"`([^`]+)`", c[2]).group(1) if len(c) > 2 and "`" in c[2] else ""
        if fm:
            cf_by_file[fm.group(1)].append((node, raw))
    for e in src["cfg"]:
        stats["cfg"] += 1
        k = e["key"]
        found = False
        for node, raw in cf_by_file.get(e["file"], []):
            if node == "(최상위)":
                rel = k
            elif k == node:
                found = True
                break
            elif k.startswith(node + ".") or k.startswith(node + "["):
                rel = k[len(node):].lstrip(".")
            elif node.startswith(k + ".") or node.startswith(k + "[]"):
                found = True  # 상위 컨테이너 키는 하위 묶음 행이 대표
                break
            else:
                continue
            if f"`{rel}`" in raw:
                found = True
                break
        if not found:
            miss("C05", "cfg", f"{e['file']}:{k}", "CF 행", "해당 파일 묶음 행의 하위 키 열에 적는다")
    for n in src["nvs"]:
        stats["nvs"] += 1
        if not has_token(blob["CF"], f"`{n['key']}`"):
            miss("C06", "nvs", n["key"], "CF 행", "NVS 키 행을 추가한다")

    # 4) 제어 엔진 열거자 → ER (_NONE 제외, 접미 이름 또는 전체 이름)
    for e in src["engine_enums"]:
        name = e["name"]
        if name.endswith("_NONE"):
            continue
        stats["engine_enums"] += 1
        suffix = ENUM_FAMILY.sub("", name)
        if not (has_token(blob["ER"], name) or has_token(blob["ER"], suffix)):
            miss("C07", "engine_enums", name, "ER 행", f"관련 규칙 행에 `{suffix}`를 적는다")

    # 5) ID 중복
    ids = Counter(r[0] for p in PREFIXES for r in rows[p])
    for i, cnt in ids.items():
        if cnt > 1:
            errs.append(f"{TAG} ERROR C08 id {i} — {cnt}회 중복 — ID를 고친다")

    # 6) 사용자 과업·목표 대응 열
    for flag, col, code, label in ((a.task, -2, "C09", "사용자 과업"), (a.trace, -1, "C10", "목표 대응")):
        if not flag:
            continue
        for p in PREFIXES:
            for rid, cells, no, _ in rows[p]:
                if len(cells) < 3 or not cells[col] or cells[col] in ("—", "-"):
                    errs.append(f"{TAG} ERROR {code} {rid} {inv_path.name}:{no} — {label} 열이 비어 있음 — 값을 채운다")
                elif code == "C10" and not cells[col].startswith(("유지", "흡수→", "이동→", "삭제(")):
                    errs.append(f"{TAG} ERROR C12 {rid} {inv_path.name}:{no} — 목표 대응 형식이 아님 — "
                                f"`유지`·`흡수→`·`이동→`·`삭제(`로 시작한다(카탈로그 §0.2)")
                elif code == "C09":
                    bad = [t for t in cells[col].split("·") if t.strip() not in TASK_CODES]
                    if bad:
                        errs.append(f"{TAG} ERROR C11 {rid} {inv_path.name}:{no} — 알 수 없는 과업 코드 {bad} — "
                                    f"J1~J8·S1~S3·D·X 중에서 쓴다(prd §2.2)")

    for e in errs:
        print(e)
    total_rows = sum(len(rows[p]) for p in PREFIXES)
    print(f"{TAG} 요약 — 원천 {sum(stats.values())}건 대조(" + ", ".join(f"{k} {v}" for k, v in stats.items())
          + f"), 카탈로그 행 {total_rows}(" + ", ".join(f"{p} {len(rows[p])}" for p in PREFIXES)
          + f"), 오류 {len(errs)}")
    return 1 if errs else 0


if __name__ == "__main__":
    sys.exit(main())
