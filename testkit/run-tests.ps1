<#
  Trainer Log verification runner (Windows PowerShell 5.1 or PowerShell 7).
  Runs the complete automated test suite against the apps in this folder.
  Everything runs on THIS computer with mocked data in throw-away browser profiles. A network guard blocks every
  request that is not to 127.0.0.1, so the tests cannot reach (or change) any real Supabase project.

  Usage (from the folder that contains this file):
    powershell -ExecutionPolicy Bypass -File .\run-tests.ps1                 # everything (about 20-30 minutes)
    powershell -ExecutionPolicy Bypass -File .\run-tests.ps1 -Suite lib122_test,lib122_sync_test
    powershell -ExecutionPolicy Bypass -File .\run-tests.ps1 -Quick          # only the Library 1.2.2 suites plus the safety checks (about 3 minutes)
    powershell -ExecutionPolicy Bypass -File .\run-tests.ps1 -List
    powershell -ExecutionPolicy Bypass -File .\run-tests.ps1 -SkipSetup      # reuse the existing .venv
#>
param([string[]]$Suite=@(),[switch]$Quick,[switch]$List,[switch]$SkipSetup,[switch]$NoCountCheck)
$ErrorActionPreference='Stop'
Set-Location -LiteralPath $PSScriptRoot
$env:PYTHONUTF8='1'; $env:PYTHONIOENCODING='utf-8'
function Find-Python {
  $cands=@(@('py','-3.13'),@('py','-3.12'),@('py','-3.11'),@('py','-3'),@('python'),@('python3'))
  foreach($c in $cands){
    try{
      $exe=$c[0]; $extra=@(); if($c.Count -gt 1){ $extra=@($c[1]) }
      $v=& $exe @extra -c "import sys;print('%d.%d'%sys.version_info[:2])" 2>$null
      if($LASTEXITCODE -eq 0 -and $v){ $m=([string]$v).Trim().Split('.'); if([int]$m[0] -ge 3 -and [int]$m[1] -ge 11){ return @{Exe=$exe;Extra=$extra} } }
    }catch{}
  }
  return $null
}
$venv=Join-Path $PSScriptRoot '.venv'; $py=Join-Path $venv 'Scripts\python.exe'
if(-not $SkipSetup -or -not (Test-Path $py)){
  $base=Find-Python
  if(-not $base){ Write-Host 'Python 3.11 or newer was not found. Install it from https://www.python.org/downloads/ (tick "Add python.exe to PATH"), then run this script again.' -ForegroundColor Red; exit 2 }
  Write-Host ('Using Python: '+$base.Exe+' '+($base.Extra -join ' '))
  if(-not (Test-Path $py)){ & $base.Exe @($base.Extra) -m venv $venv; if($LASTEXITCODE -ne 0){ Write-Host 'Could not create the virtual environment.' -ForegroundColor Red; exit 2 } }
  & $py -m pip install --disable-pip-version-check -q -r requirements.txt; if($LASTEXITCODE -ne 0){ Write-Host 'pip install failed (is the internet reachable?).' -ForegroundColor Red; exit 2 }
  Write-Host 'Installing the Chromium browser used by the tests (first run only, about 150 MB)...'
  & $py -m playwright install chromium; if($LASTEXITCODE -ne 0){ Write-Host 'Chromium download failed.' -ForegroundColor Red; exit 2 }
}
$quickSet=@('isolation_audit','guard_selftest','lib126_test','lib125_test','lib124_test','lib123_test','lib122_test','lib122_sync_test','lib122_isolation_test','lib121_roundtrip_test','lib121_test','lib12_test')
$runArgs=@('tests\run_all.py')
if($List){ & $py @runArgs --list; exit 0 }
if($NoCountCheck){ $runArgs+='--no-count-check' }
if($Quick -and $Suite.Count -eq 0){ $Suite=$quickSet }
if($Suite.Count -gt 0){ $runArgs+=$Suite }
$t0=Get-Date
& $py @runArgs
$code=$LASTEXITCODE
Write-Host ''
Write-Host ('Finished in {0:N0} minutes. Exit code {1}.' -f ((Get-Date)-$t0).TotalMinutes,$code)
Write-Host 'Results:  results\summary.txt   results\failures.txt   results\results.json   results\raw\<suite>.txt'
if(Test-Path 'results\summary.txt'){ Get-Content 'results\summary.txt' | Select-Object -Last 8 }
exit $code
