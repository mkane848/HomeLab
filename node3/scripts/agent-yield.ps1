# agent-yield.ps1 - node3's coding agents make way (node3/README.md, "Hosting agent workspaces").
#
# node3 is the family's gaming PC and renders video, and that use wins. While a game or a render runs, or someone else is
# signed in, this stops every agent workspace within about 15 seconds, one started in the meantime included. The checkout
# and the sessions stay in their volumes; the turn in progress is lost. Nothing starts a workspace again by itself:
# `agent <project>` does, with its checks.
#
# Run on node3, in PowerShell 7 as administrator, signed in at the machine as the account that runs Docker Desktop:
#
#   pwsh -File node3\scripts\agent-yield.ps1 -Install    # register the scheduled task HomeLab-agent-yield and start it
#   pwsh -File node3\scripts\agent-yield.ps1 -Remove     # stop it and remove the task
#   pwsh -File node3\scripts\agent-yield.ps1 -Once       # look once and act; without a switch: until it is stopped
#
# Games are found as run-window.ps1 -YieldToGames finds them: a Steam app, or a process named in -GameProcesses. For a
# game outside Steam, install again with its process name added: -Install -GameProcesses "Gw2-64,Gw2,<name>".
# Steam's registry value belongs to one Windows account, so another account signed in counts as busy, whatever it runs.
param(
    [switch]$Install,
    [switch]$Remove,
    [switch]$Once,
    [int]$PollSec = 15,
    [string[]]$GameProcesses = @("Gw2-64", "Gw2"),
    [string[]]$RenderProcesses = @("ffmpeg"),
    # The guard's seams (tests/test-agent-yield.ps1).
    [string]$SteamKey = "HKCU:\Software\Valve\Steam",
    [string]$ShellProcess = "explorer",
    [int]$Session = (Get-Process -Id $PID).SessionId,
    [string]$Docker = "docker",
    [string]$LogPath = (Join-Path ([Environment]::GetFolderPath("LocalApplicationData")) "HomeLab/agent-yield.log")
)
$ErrorActionPreference = "Stop"
$task = "HomeLab-agent-yield"

if ($Remove) {
    if (Get-ScheduledTask -TaskName $task -ErrorAction SilentlyContinue) { Stop-ScheduledTask -TaskName $task; Unregister-ScheduledTask -TaskName $task -Confirm:$false }
    "removed"; exit 0
}
if ($Install) {
    # The Store's PowerShell sits in a folder named after its version, which an update removes. Its alias stays.
    $exe = (Get-Process -Id $PID).Path
    $alias = Join-Path $env:LOCALAPPDATA "Microsoft\WindowsApps\pwsh.exe"
    if ($exe -like "*\WindowsApps\*" -and (Test-Path -LiteralPath $alias)) { $exe = $alias }
    $me = [Security.Principal.WindowsIdentity]::GetCurrent().Name
    $argLine = '-NoProfile -ExecutionPolicy Bypass -WindowStyle Hidden -File "{0}" -PollSec {1} -GameProcesses "{2}" -RenderProcesses "{3}"' -f
        $PSCommandPath, $PollSec, ($GameProcesses -join ","), ($RenderProcesses -join ",")
    # Interactive, not S4U: Steam's value and Docker Desktop both belong to the signed-in session. The second trigger
    # brings the watcher back if it ends; while it runs, IgnoreNew makes that trigger do nothing.
    $spec = @{
        Action    = New-ScheduledTaskAction -Execute $exe -Argument $argLine
        Trigger   = @((New-ScheduledTaskTrigger -AtLogOn -User $me), (New-ScheduledTaskTrigger -Once -At (Get-Date) -RepetitionInterval (New-TimeSpan -Minutes 5)))
        Principal = New-ScheduledTaskPrincipal -UserId $me -LogonType Interactive -RunLevel Limited
        Settings  = New-ScheduledTaskSettingsSet -ExecutionTimeLimit ([TimeSpan]::Zero) -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -MultipleInstances IgnoreNew
    }
    if (Get-ScheduledTask -TaskName $task -ErrorAction SilentlyContinue) { Stop-ScheduledTask -TaskName $task }
    $before = (Get-Item -LiteralPath $LogPath -ErrorAction SilentlyContinue).LastWriteTimeUtc
    Register-ScheduledTask -TaskName $task @spec -Force | Out-Null
    Start-ScheduledTask -TaskName $task
    foreach ($i in 1..15) {
        Start-Sleep -Seconds 2
        $now = (Get-Item -LiteralPath $LogPath -ErrorAction SilentlyContinue).LastWriteTimeUtc
        if ($now -and $now -ne $before) { "watching; what it stops is in $LogPath"; exit 0 }
    }
    Write-Host ("ERROR: the task is registered but wrote nothing to $LogPath in 30 s (task result 0x{0:X}). Is $me signed in at the machine?" -f (Get-ScheduledTaskInfo -TaskName $task).LastTaskResult) -ForegroundColor Red
    exit 1
}

# run-window.ps1's own test for a game, in a module so that its parameters don't replace the ones above.
$null = New-Module -ArgumentList (Join-Path $PSScriptRoot "../../tests/run-window.ps1") -ScriptBlock { param($runner) . $runner; Export-ModuleMember -Function Get-RunningGame }

New-Item -ItemType Directory -Force (Split-Path -Parent $LogPath) | Out-Null
function Write-Log([string]$text) { Add-Content -LiteralPath $LogPath -Value ("{0:yyyy-MM-dd HH:mm:ss} {1}" -f (Get-Date), $text) }

function Get-BusyReason {
    $game = Get-RunningGame -Names $GameProcesses -SteamKey $SteamKey
    if ($game) { return "a game is running ($game)" }
    $render = Get-RunningGame -Names $RenderProcesses
    if ($render) { return "a render is running ($render)" }
    if (Get-Process -Name $ShellProcess -ErrorAction SilentlyContinue | Where-Object SessionId -ne $Session) { return "someone else is signed in" }
}

function Stop-Workspaces([string]$reason) {
    $names = @(& $Docker ps --filter label=homelab.agent --format '{{.Names}}' 2>$null)
    if ($LASTEXITCODE) { return }   # Docker isn't running, so no workspace is
    foreach ($n in $names) {
        $null = & $Docker stop -t 10 $n "$n-proxy" 2>&1
        Write-Log $(if ($LASTEXITCODE) { "could not stop ${n}: $reason" } else { "stopped ${n}: $reason" })
    }
}

if (-not $Once) { Write-Log "watching" }
$lastError = ""
do {
    # One bad look must not end the watch. The same error is logged once, not every 15 seconds.
    try { $busy = Get-BusyReason; if ($busy) { Stop-Workspaces $busy }; $lastError = "" }
    catch { if ("$_" -ne $lastError) { $lastError = "$_"; Write-Log "error: $_" } }
    if (-not $Once) { Start-Sleep -Seconds $PollSec }
} until ($Once)
exit 0
