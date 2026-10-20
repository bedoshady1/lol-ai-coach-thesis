# Starts the collector DETACHED (keeps running after this window / VS Code is closed).
# Usage:  .\collector\start_collection.ps1 -Key "RGAPI-..." [-Target 20000] [-Platform euw1]
# The key is passed to the process through its environment only (not written to any file).
# Resume after a stop or reboot: run the same command again. Stop gracefully: create dataset\STOP
param(
  [Parameter(Mandatory = $true)][string]$Key,
  [int]$Target = 20000,
  [string]$Platform = "euw1"
)
$root = Split-Path -Parent $PSScriptRoot
$out = Join-Path $root "dataset"
New-Item -ItemType Directory -Force $out | Out-Null
Remove-Item (Join-Path $out "STOP") -ErrorAction SilentlyContinue
$log = Join-Path $out "collector.log"
$env:RIOT_API_KEY = $Key
$p = Start-Process python -ArgumentList @("-u", (Join-Path $PSScriptRoot "collect.py"), "--target", $Target, "--platform", $Platform, "--out", $out) `
  -WorkingDirectory $root -WindowStyle Hidden -PassThru -RedirectStandardOutput $log -RedirectStandardError (Join-Path $out "collector.err")
Remove-Item Env:\RIOT_API_KEY
"Started collector (PID $($p.Id)). Log: $log"
"Check progress:  Get-Content '$log' -Tail 5"
"Stop gracefully:  New-Item '$out\STOP'"
