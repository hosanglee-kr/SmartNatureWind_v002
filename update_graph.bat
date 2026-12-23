@echo off
chcp 65001 > nul
REM ============================================================================
REM File   : update_graph.bat
REM Goal   : Rebuild SmartNatureWind_v002 Graphify knowledge graph (code AST + markdown docs)
REM Flow   : Delegates to "python tools\graphify_hook.py run" (same path as the Git hooks):
REM   1. python -m graphify update . --force   (AST-only for C++/Python/JS, no API cost)
REM   2. python tools\graphify_sync_docs.py     (doc sections, FE<->BE bridges, ADR hubs)
REM   3. If graph content equals the committed graph.json, restore cosmetic churn in graphify-out\
REM   Plain "graphify update ." (without --force) refuses to overwrite because the committed graph
REM   also holds doc nodes and is always larger (0204_019_26 DS-13).
REM Outputs:
REM   - graphify-out\graph.json      : Raw graph data for agent queries
REM   - graphify-out\GRAPH_REPORT.md : Architecture/community summary report
REM   - graphify-out\graph.html      : Interactive web visualization
REM Log    : %USERPROFILE%\.cache\graphify-rebuild.log
REM ============================================================================
setlocal

REM [1] Resolve Python interpreter (.graphify_python first, fallback: python)
set "PYTHON_CMD="
if exist "graphify-out\.graphify_python" (
    set /p PYTHON_CMD=<"graphify-out\.graphify_python"
)
if "%PYTHON_CMD%"=="" (
    set "PYTHON_CMD=python"
)
echo [Graphify] Using Python: %PYTHON_CMD%

REM [2] Rebuild + doc sync (synchronous)
"%PYTHON_CMD%" tools\graphify_hook.py run %*
if errorlevel 1 (
    echo.
    echo [Graphify] [ERROR] Rebuild failed with errorlevel %errorlevel%. See %USERPROFILE%\.cache\graphify-rebuild.log
    exit /b %errorlevel%
)

echo [Graphify] Knowledge graph update complete.
exit /b 0
