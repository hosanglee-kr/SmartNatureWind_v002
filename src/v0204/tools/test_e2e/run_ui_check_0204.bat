@echo off
rem ============================================================================
rem SmartNatureWind v0204 - PC / Android Web UI Playwright E2E Runner
rem Usage: src\v0204\tools\test_e2e\run_ui_check_0204.bat [--dist] [--online] [--port N] [--headless|--no-headless]
rem ============================================================================

set SCRIPT_DIR=%~dp0
node "%SCRIPT_DIR%e2e_ui_browser_check_0204.cjs" %*

