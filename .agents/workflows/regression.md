---
name: regression
description: 회귀 테스트 실행 — `regression-run` 스킬 절차 실행
---

# 회귀 테스트 실행

`regression-run` 스킬(`.agents/skills/regression-run/SKILL.md`)의 절차를 그대로 따른다.

- 인자로 대상(`ui` / `device <IP>` / `T-<번호>`)을 받을 수 있다. 인자가 없으면 UI E2E와 계약 게이트를 실행한다.
- 절차 본문은 스킬에만 둔다 (0204_017: 워크플로↔스킬 중복 제거).
