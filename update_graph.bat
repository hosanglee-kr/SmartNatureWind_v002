@echo off
chcp 65001 > nul
REM ============================================================================
REM 소스명   : update_graph.bat
REM 분류     : 그래프
REM 모듈명   : 지식 그래프 수동 갱신 실행기
REM 기능 요약:
REM  - Python 해석기 결정(graphify-out\.graphify_python 우선, 없으면 python) 후 "tools\graphify_hook.py run" 위임(Git 훅과 같은 경로)
REM  - 1) python -m graphify update . --force (코드 AST, API 비용 없음) 2) tools\graphify_sync_docs.py (문서 절·FE<->BE 브리지·ADR 허브)
REM    3) GRAPH_REPORT.md 재생성(동기화 후 그래프 기준, 실패 시 경고 블록) 4) 그래프 내용이 커밋본과 같으면 graphify-out\ 부수 변경 복원
REM  - 산출물: graphify-out\graph.json · GRAPH_REPORT.md · graph.html, 로그 %USERPROFILE%\.cache\graphify-rebuild.log
REM 관련 문서:
REM  - (없음)
REM 사용:
REM  cmd /c update_graph.bat
REM 참고:
REM  - --force 없는 "graphify update ."는 커밋된 그래프(문서 노드 포함)가 더 커서 덮어쓰기를 거부하므로 쓰지 않는다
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
