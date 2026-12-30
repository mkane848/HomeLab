# protects: node3's agent workspaces stop for a game, a render or another signed-in account, and for nothing else (node3/scripts/agent-yield.ps1)
# run-after: node3/scripts/agent-yield.ps1, Get-RunningGame in run-window.ps1, or the homelab.agent label
# mutation: node3/scripts/agent-yield.ps1
# mutation-from: if ($busy) { Stop-Workspaces $busy }
# mutation-to: Stop-Workspaces "always"
# mutation-expect: FAIL nothing else running: Docker is left alone
# mutation: node3/scripts/agent-yield.ps1
# mutation-from: if ($game) { return
# mutation-to: if ($false) { return
# mutation-expect: FAIL a game stops each workspace and its proxy
# test-agent-yield.ps1 - regression guard for node3's watcher
#
# Why this exists: node3 is the family's gaming PC. A watcher that misses a game is noticed by whoever is playing, and one
# that stops workspaces for no reason loses an agent's turn each time.
#
# What it does: runs the REAL script with -Once against a stand-in docker that logs its calls. This guard's own process
# stands in for the game, the render and the other account's desktop. Not covered: -Install (it registers a scheduled
# task), and Steam's registry value, which test-run-window.ps1 checks. Exit 1 on any failure.
#
# Usage:  .\tests\test-agent-yield.ps1

$ErrorActionPreference = "Stop"
$repo = Split-Path -Parent $PSScriptRoot
$script:fail = 0
. (Join-Path $PSScriptRoot "lib/guard.ps1")

$tmp = Join-Path ([IO.Path]::GetTempPath()) ("agent yield " + [guid]::NewGuid().ToString("N"))
New-Item -ItemType Directory -Force $tmp | Out-Null
$calls = Join-Path $tmp "calls.txt"; $log = Join-Path $tmp "new folder/yield.log"
$docker = Join-Path $tmp "docker.ps1"
@'
Add-Content -LiteralPath (Join-Path $PSScriptRoot "calls.txt") -Value ($args -join " ")
if ($env:YIELD_TEST_FAIL -eq $args[0]) { exit 1 }
if ($args[0] -eq "ps") { $env:YIELD_TEST_NAMES -split "," | Where-Object { $_ } }
exit 0
'@ | Set-Content -LiteralPath $docker

$self = (Get-Process -Id $PID).ProcessName; $none = "no-such-process-9f3a"
# One look. Returns the calls docker got and the log's lines without their times, each joined with "|".
function Look([hashtable]$With = @{}, [string]$Names = "agent-lfcbot,claude-other", [string]$Fail = "") {
    Remove-Item -LiteralPath $calls, $log -ErrorAction SilentlyContinue
    $env:YIELD_TEST_NAMES = $Names; $env:YIELD_TEST_FAIL = $Fail
    $p = @{ Once = $true; Docker = $docker; LogPath = $log; SteamKey = (Join-Path $tmp "no-steam"); GameProcesses = $none; RenderProcesses = $none; ShellProcess = $none }
    foreach ($k in $With.Keys) { $p[$k] = $With[$k] }
    & (Join-Path $repo "node3/scripts/agent-yield.ps1") @p
    $read = { param($f) if (Test-Path -LiteralPath $f) { (Get-Content -LiteralPath $f) -replace '^\d{4}-\d\d-\d\d \d\d:\d\d:\d\d ', '' -join "|" } }
    @{ Calls = (& $read $calls); Log = (& $read $log) }
}
$ps = "ps --filter label=homelab.agent --format {{.Names}}"
try {
    $r = Look
    Check "nothing else running: Docker is left alone" "$($r.Calls)$($r.Log)" ""
    $r = Look @{ GameProcesses = "$none,$self" }
    Check "a game stops each workspace and its proxy" $r.Calls "$ps|stop -t 10 agent-lfcbot agent-lfcbot-proxy|stop -t 10 claude-other claude-other-proxy"
    Check "...and the log says why" $r.Log "stopped agent-lfcbot: a game is running ($self)|stopped claude-other: a game is running ($self)"
    Check "a render does too" (Look @{ RenderProcesses = $self } "agent-a").Log "stopped agent-a: a render is running ($self)"
    Check "another account's desktop does too" (Look @{ ShellProcess = $self; Session = -1 } "agent-a").Log "stopped agent-a: someone else is signed in"
    Check "...this account's own does not" (Look @{ ShellProcess = $self; Session = (Get-Process -Id $PID).SessionId } "agent-a").Calls ""
    $r = Look @{ GameProcesses = $self } ""
    Check "a game with no workspace running stops nothing" "$($r.Calls)|$($r.Log)" "$ps|"
    $r = Look @{ GameProcesses = $self } "agent-a" "ps"
    Check "...nor with Docker not running" "$($r.Calls)|$($r.Log)" "$ps|"
    Check "a stop that fails is not called stopped" (Look @{ GameProcesses = $self } "agent-a" "stop").Log "could not stop agent-a: a game is running ($self)"
    $r = Look @{ GameProcesses = $self; Docker = (Join-Path $tmp "gone") }
    Check "no docker at all is logged, not fatal" "$($r.Log -match '^error: ') $LASTEXITCODE" "True 0"
    Check "the workspaces still carry the label it looks for" ((Get-Content -Raw (Join-Path $repo "server/docker/agent/docker-compose.yml")) -match 'labels: \["homelab\.agent=') "True"
} finally {
    Remove-Item Env:YIELD_TEST_NAMES, Env:YIELD_TEST_FAIL -ErrorAction SilentlyContinue
    Remove-Item -Recurse -Force $tmp -ErrorAction SilentlyContinue
}

Write-Host ""
if ($script:fail) { Write-Host "$($script:fail) FAILED"; exit 1 }
Write-Host "all passed"
