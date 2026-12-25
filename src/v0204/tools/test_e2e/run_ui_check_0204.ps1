<#
.SYNOPSIS
    소스명   : run_ui_check_0204.ps1
    분류     : 시험
    모듈명   : 웹 UI E2E 실행기(PowerShell)
    기능 요약:
     - -Port·-Headless·-Dist·-Online 스위치를 e2e_ui_browser_check_0204.cjs 인자로 바꿔 node로 실행, 종료 코드 전달
     - 데스크톱(1280x800)·안드로이드(Pixel 7, 412x915)에서 반응형 레이아웃·대시보드 3탭·모바일 드로어/바텀내비·콘솔 에러 점검
    관련 문서:
     - TEST_PLAN §2.3
    사용:
     .\src\v0204\tools\test_e2e\run_ui_check_0204.ps1 [-Port N] [-Headless] [-Dist] [-Online]
.EXAMPLE
    .\src\v0204\tools\test_e2e\run_ui_check_0204.ps1
    .\src\v0204\tools\test_e2e\run_ui_check_0204.ps1 -Port 8899 -Headless
    .\src\v0204\tools\test_e2e\run_ui_check_0204.ps1 -Dist          # 배포본(fe/dist) + Mock API + ?prod
    .\src\v0204\tools\test_e2e\run_ui_check_0204.ps1 -Online        # Mock 세션 FSM·설정·fault·reset 시나리오 (-Dist 병용 가능)
#>
[CmdletBinding()]
param (
    [int]$Port = 0,                 # 0 = 빈 포트 자동 할당 (tool_config_0204.jsonc)
    [switch]$Headless = $true,
    [switch]$Dist,
    [switch]$Online
)

$scriptPath = Join-Path $PSScriptRoot "e2e_ui_browser_check_0204.cjs"
$argsList = @($scriptPath)
if ($Port -gt 0) { $argsList += @("--port", $Port) }
if ($Headless) { $argsList += "--headless" } else { $argsList += "--no-headless" }
if ($Dist) { $argsList += "--dist" }
if ($Online) { $argsList += "--online" }

Write-Host ">>> [SNW v0204] PC & Android Web UI E2E Playwright 테스트 시작..." -ForegroundColor Cyan
& node $argsList
exit $LASTEXITCODE

