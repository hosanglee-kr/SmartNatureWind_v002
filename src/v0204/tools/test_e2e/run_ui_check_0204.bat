@echo off
rem ============================================================================
rem 소스명   : run_ui_check_0204.bat
rem 분류     : 시험
rem 모듈명   : 웹 UI E2E 실행기(Windows cmd)
rem 기능 요약:
rem  - 인자를 그대로 넘겨 e2e_ui_browser_check_0204.cjs를 node로 실행
rem 관련 문서:
rem  - TEST_PLAN §2.3
rem 사용:
rem  src\v0204\tools\test_e2e\run_ui_check_0204.bat [--dist] [--online] [--port N] [--headless|--no-headless]
rem ============================================================================

set SCRIPT_DIR=%~dp0
node "%SCRIPT_DIR%e2e_ui_browser_check_0204.cjs" %*

