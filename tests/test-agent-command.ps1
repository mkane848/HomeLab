# protects: `agent` in PowerShell reaches agent.sh in Git Bash with its arguments and folder intact
# run-after: desktop/scripts/agent.ps1 or opencode-profiles.ps1
# mutation: desktop/scripts/agent.ps1
# mutation-from: '\\', '/') @args
# mutation-to: '\\', '/') "$args"
# mutation-expect: FAIL arguments arrive as they were typed
# mutation: desktop/scripts/agent.ps1
# mutation-from: Join-Path $r "bin\bash.exe"
# mutation-to: Join-Path $r "bin\bash-gone.exe"
# mutation-expect: FAIL Git Bash is found
# test-agent-command.ps1 - regression guard for `agent` (desktop/scripts/agent.ps1)
#
# Why this exists: `agent` is the daily way into a project's container. All it does is hand over to agent.sh, so what
# can go wrong is the hand-over: another bash (System32 holds WSL's), a split argument, a lost folder (a bare `agent`
# opens the project it is run in) or a lost exit code. What agent.sh does then is in tests/test_agent_stack.py.
#
# What it does: loads the REAL opencode-profiles.ps1, as $PROFILE does, points `agent` at a stand-in script, and reads
# back what that got. Then asks the real agent.sh for its help. No Docker. One keyless request to GitHub, skipped
# with a note when GitHub can't be reached. Exit 1 on any failure.
#
# Usage:  .\tests\test-agent-command.ps1

$ErrorActionPreference = "Stop"
$repo = Split-Path -Parent $PSScriptRoot
$script:fail = 0
. (Join-Path $PSScriptRoot "lib/guard.ps1")

$tmp = Join-Path ([IO.Path]::GetTempPath()) ("agent cmd " + [guid]::NewGuid().ToString("N"))   # a space, as in many Windows paths
New-Item -ItemType Directory -Force (Join-Path $tmp "project") | Out-Null
[IO.File]::WriteAllText((Join-Path $tmp "agent.sh"), "printf '%s|' `"`$#`" `"`$@`"; basename `"`$PWD`"; exit 7`n")
$savedPath = $env:PATH
try {
    . (Join-Path $repo "desktop/scripts/opencode-profiles.ps1")
    Check "it points at this repo's agent.sh" (Test-Path -LiteralPath $global:AgentScript) "True"
    $bash = Find-GitBash
    Check "Git Bash is found" ([bool]$bash) "True"
    if ($bash) {
        $help = (agent --help 2>&1 | Out-String)
        Check "the real agent.sh runs" ($help -match 'agent\.sh status') "True"
        # On Windows this curl is a Windows program: an option it can't take ends it before it connects (7: nothing answers there).
        [IO.File]::WriteAllText((Join-Path $tmp "curl.sh"), @'
export MSYS_NO_PATHCONV=1; token=x
eval "$(grep '^github() ' "$1")"
options="$(sed -nE 's/.*\$\(github (.*) "\$2\.git.*git-receive-pack.*/\1/p' "$1")"
[ -n "$options" ] || exit 99
eval "github $options http://127.0.0.1:1/" >/dev/null 2>&1; code=$?
github -o /dev/null http://127.0.0.1:1/ >/dev/null 2>&1; echo "note: with -o /dev/null this curl exits $?"
[ $code = 7 ] || exit $code
# A real answer over HTTPS, without a key: what ends curl 8.8.0 on Windows is GitHub's certificate, not the option itself.
echo "note: $(command -v curl), $(curl --version | head -n 1)"
url='https://github.com/mkane848/HomeLab.git/info/refs?service=git-receive-pack'
curl -sS -m 20 -w x "$url" >/dev/null 2>&1; echo "note: with -w this curl exits $?"
answer="$(eval "curl -sS -m 20 $options \"\$url\"" | tr -d '\0')"
[[ "$answer" =~ ^HTTP/[0-9.]+\ 401 ]] && exit 7
curl -sS -m 20 https://github.com/robots.txt >/dev/null 2>&1 || { echo "note: GitHub can't be reached, so its answer was not checked"; exit 7; }
echo "no status from GitHub: ${answer:0:80}"; exit 98
'@.Replace("`r`n", "`n"))
        & $bash ((Join-Path $tmp "curl.sh") -replace '\\', '/') ($global:AgentScript -replace '\\', '/') | Out-Host
        Check "curl takes the options that agent.sh checks a key with, and gives GitHub's status" $LASTEXITCODE "7"
        # A bash that comes first on PATH, as WSL's can, is not the one.
        $env:PATH = (Join-Path $tmp "project") + [IO.Path]::PathSeparator + $savedPath
        Set-Content (Join-Path $tmp "project/bash.exe") "not a program"
        $global:AgentScript = Join-Path $tmp "agent.sh"
        Push-Location (Join-Path $tmp "project")
        try {
            Check "arguments arrive as they were typed" (agent lfcbot --on desktop "a b") "4|lfcbot|--on|desktop|a b|project"
            Check "a bare agent passes nothing, in this folder" (agent) "0|project"
            Check "the exit code comes back" $LASTEXITCODE "7"
        } finally { Pop-Location }
    }
} finally {
    $env:PATH = $savedPath
    Remove-Item -Recurse -Force $tmp -ErrorAction SilentlyContinue
}

Write-Host ""
if ($script:fail) { Write-Host "$($script:fail) FAILED"; exit 1 }
Write-Host "all passed"
