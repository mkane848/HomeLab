# agent.ps1 — `agent` in PowerShell: a project's coding agent in its container (docs/agent-containers.md)
#
# opencode-profiles.ps1 dot-sources it, so the line install-opencode-profiles.ps1 put in $PROFILE brings it too.
#
#   agent                        # in a project's folder: open OpenCode in that project's container
#   agent lfcbot                 # by name, from anywhere
#   agent lfcbot --on desktop    # on a machine you pick: server, desktop or node3
#   agent status                 # what runs where; `agent stop lfcbot` stops one
#   agent claude ssh lfcbot      # the ~/.ssh/config entry that lets the Claude app open its Claude workspace
#   agent --help                 # every command
#
# Every argument goes to server\scripts\agent.sh as it is, in Git Bash. Only PowerShell sees this function.

$global:AgentScript = Join-Path (Split-Path -Parent (Split-Path -Parent $PSScriptRoot)) "server/scripts/agent.sh"

# Git for Windows' bash, found beside git. Never the first bash on PATH: in System32 that is WSL's, which
# has no docker, no ssh keys of yours and no /m/ paths.
function Find-GitBash {
    $roots = @("$env:ProgramFiles\Git", "$env:LOCALAPPDATA\Programs\Git")
    $git = Get-Command git -CommandType Application -ErrorAction SilentlyContinue | Select-Object -First 1
    if ($git) { $roots = @(Split-Path -Parent (Split-Path -Parent $git.Source)) + $roots }
    foreach ($r in $roots) {
        $bash = Join-Path $r "bin\bash.exe"
        if (Test-Path -LiteralPath $bash) { return $bash }
    }
    return $null
}

function agent {
    $bash = Find-GitBash
    if (-not $bash) {
        Write-Host "[agent] ERROR: Git Bash not found; it comes with Git for Windows" -ForegroundColor Red
        $global:LASTEXITCODE = 1
        return
    }
    & $bash ($global:AgentScript -replace '\\', '/') @args
}
