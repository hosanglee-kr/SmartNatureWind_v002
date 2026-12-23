---
trigger: always_on
description: Consult the graphify knowledge graph at graphify-out/ for codebase and architecture questions.
---

## graphify

This project has a graphify knowledge graph at graphify-out/.

Rules:
- For codebase or architecture questions, when `graphify-out/graph.json` exists, first run `graphify query "<question>"` (CLI) or `query_graph` (MCP). Use `graphify path "<A>" "<B>"` / `shortest_path` for relationships and `graphify explain "<concept>"` / `get_node` for focused concepts. These return a scoped subgraph, usually much smaller than `GRAPH_REPORT.md` or raw grep output.
- If graphify-out/wiki/index.md exists, navigate it instead of reading raw files
- Read graphify-out/GRAPH_REPORT.md only for broad architecture review or when query/path/explain do not surface enough context
- After modifying code or markdown doc files in this session, run `python tools/graphify_hook.py run` (or `cmd /c update_graph.bat`) to rebuild the code AST (`--force`) and re-sync markdown docs in one step (no API cost). Do not run plain `graphify update .`: it refuses to overwrite because the committed graph also holds doc nodes
- **`TRUNCATED`가 보이면** 답이 잘린 노드에 있을 수 있다: 안내된 `--budget N`으로 늘리거나 `--depth 1`·`--exclude <정규식>`·`--no-tests`로 좁힌다
- 문서 절이 필요하면 질문에 `doc`/`docs`를 넣거나 `--no-doc-demotion`을 쓴다(문서 노드는 기본 0.3배 강등)
- **ID 조회는 `explain`**: `graphify explain "BL-034"`·`"DEC-01"`·`"P-06"`(운영 문서 표의 ID 행 노드). `query "BL-034"`는 2글자 토큰 가중이 낮아 `034.util.toast.js`가 먼저 나온다
- 클래스 메서드의 **구현 라인**은 `CL_X::m() [def]` 노드(`src=*.cpp`)에서 확인한다. `.m()` 선언 노드의 위치는 헤더다(`implemented_in`으로 연결)
- `graphify path`는 기본으로 **엣지 방향을 따라** 탐색한다. 시험 ↔ T-항목 ↔ 코드처럼 방향이 섞인 질의는 `--undirected`를 붙인다(예: `graphify path "T-178" "routeDiag" --undirected`)
