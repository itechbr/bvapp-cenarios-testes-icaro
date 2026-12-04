<#
.SYNOPSIS
    Executa a suíte de testes (unitários e/ou funcionais) do projeto Django BVapp - Turbinas Eólicas.
.EXAMPLE
    .\run_tests.ps1
    .\run_tests.ps1 -Headed
    .\run_tests.ps1 -Target turbinas.tests
#>
param(
    [string]$Target = "",
    [switch]$Headed,
    [string]$Browser = "chrome"
)

$ErrorActionPreference = "Stop"
$env:SELENIUM_BROWSER = $Browser
$env:HEADLESS = if ($Headed) { "0" } else { "1" }
$env:SELENIUM_HEADLESS = if ($Headed) { "false" } else { "true" }

$PythonCmd = if (Get-Command uv -ErrorAction SilentlyContinue) { @("uv", "run", "python") } else { @("python") }

$ArgsList = @("manage.py", "test")
if ($Target) {
    $ArgsList += $Target
} else {
    $ArgsList += @("turbinas", "functional_tests")
}
$ArgsList += @("-v", "2")

if ($PythonCmd.Length -gt 1) {
    & $PythonCmd[0] $PythonCmd[1] $PythonCmd[2] @ArgsList
} else {
    & $PythonCmd[0] @ArgsList
}
exit $LASTEXITCODE
