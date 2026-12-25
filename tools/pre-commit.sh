#!/bin/sh
# ============================================================
# 소스명   : pre-commit.sh
# 분류     : 게이트
# 모듈명   : Git pre-commit 훅
# 기능 요약:
#  - .agents/ → .claude/ drift 감지 시 sync-agent-configs.py로 자동 동기화 후 스테이징
#  - 계약·스펙·시험 문서(README·CHANGELOG 포함) 스테이징 시 commit_contracts_0204.py --dry-run --strict
#  - FE JS 스테이징 시 check_i18n.py --strict
#  - 배포·오프라인 자산 스테이징 시 check_offline_secrets_0204.py --staged(민감 키 커밋 차단)
# 관련 문서:
#  - README §3
# 사용:
#  cp tools/pre-commit.sh .git/hooks/pre-commit   (git commit 시 자동 실행)
# ============================================================

set -e

# 1) drift 검사
if ! python tools/sync-agent-configs.py --check > /tmp/sync_check.log 2>&1; then
    echo "[pre-commit] .claude/ drift 감지 → 자동 sync"
    cat /tmp/sync_check.log
    python tools/sync-agent-configs.py
    git add .claude/rules .claude/skills .claude/commands 2>/dev/null || true
fi

# 2) 계약 문서 변경 감지 시 strict 검증
if git diff --cached --name-only | grep -qE "^src/v0204/docs/((specification|contracts|verification)/.*\.md|(README|CHANGELOG)_0204\.md)$"; then
    echo "[pre-commit] 계약 문서 변경 감지 → strict 검증"
    python src/v0204/tools/commit_contracts_0204.py --dry-run --strict
fi

# 3) FE 자산 변경 감지 시 i18n 검증
if git diff --cached --name-only | grep -q "fe/src/html_v0204/.*\.js"; then
    echo "[pre-commit] FE 자산 변경 감지 → i18n 검증"
    python src/v0204/tools/check_i18n.py --strict
fi

# 4) 배포·오프라인 자산 민감 키 커밋 차단 (0204_017)
#    buildfs 중단 시 fe/dist/json/cfg_system_0204.json 에 실키가 남을 수 있음
if git diff --cached --name-only | grep -qE "^src/v0204/fe/(dist/|src/json/|src/html_v0204/js/998\.offline_data_0204\.js)"; then
    echo "[pre-commit] 배포·오프라인 자산 변경 감지 → 민감 키 검사"
    python src/v0204/tools/test_unit/check_offline_secrets_0204.py --staged
fi

exit 0

