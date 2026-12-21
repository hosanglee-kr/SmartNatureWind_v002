---
name: build
description: 빌드 + 플래시 — `build-and-flash` 스킬 절차 실행
---

# 빌드 + 플래시

`build-and-flash` 스킬(`.agents/skills/build-and-flash/SKILL.md`)의 절차를 그대로 따른다.

- 인자로 env(`esp32-s3-zero` 기본 / `esp32-c3-zero`)와 타깃(`upload`/`uploadfs`)을 받을 수 있다.
- 절차 본문은 스킬에만 둔다 (0204_017: 워크플로↔스킬 중복 제거).
