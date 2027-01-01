# protects: run-window.ps1 unattended window (gate, smoke go/no-go, deadline, STOP, server watch, games, unload, slices, report)
# run-after: run-window.ps1, run-retries.ps1 or run-tasks-batch.ps1 (their command lines), or the llama.cpp engine adapter
# test-run-window.ps1 - regression guard for tests/run-window.ps1, the unattended testing window.
#
# Why this exists: the script runs for hours with no one to read its output, so every decision it makes alone - stop
# at the gate, skip milestone 4 because the retries smoke only met infrastructure failures, end a phase when the
# server has been down for too long, cut a phase at the deadline, honour a STOP file - has to be right the first
# time and the report has to say what it decided. Nothing here needs a model, a GPU or the network: the real script
# runs in-process against stand-ins for run-retries.ps1, run-tasks-batch.ps1, summarize-rounds.ps1 and `opencode`
# (they log their arguments and play a scripted outcome), a synthetic private manifest, and a local HTTP server that
# plays llama-server's /health, /models and /props (through the real tests/engines/llamacpp.ps1).
# What it checks:
#   - the functions: Resolve-WindowTasks (retired tasks left out, a prefix names one task, -Last moves tasks to the
#     end, unknown names are reported, a regex narrows), New-TaskArgumentString (spaces, trailing backslashes,
#     arrays, switches), the generated phase commands;
#   - a full window: the four phases in order, the exact arguments each got (cap 2 for the smoke and 3 for milestone 4,
#     real-02 and wp-5b last, the shown prompt and the nudge, six reps of the 16 live mined tasks, retired ones left
#     out, opencode's auto-update off), the report's phases, falsifier lines and summarizer output;
#   - the gate: a down server, a seat the server does not serve, a seat opencode does not list, an unknown smoke task
#     each end the window with exit 2 before any phase runs;
#   - go/no-go: a retries smoke that met only infrastructure failures skips milestone 4 but not the baseline; one
#     infrastructure attempt followed by an accepted task, or plain model rejections, are GO; a batch smoke that
#     exits 1 or leaves no graded row skips the baseline but not milestone 4;
#   - the clock and the world: a phase still running at the deadline is cut and the report is written; a STOP file ends
#     the window; a server down past -ServerDownMinutes ends the phase, and the window stops if it does not return
#     and carries on if it does; a second window is refused; -Plan runs nothing and leaves no files.
# Exit 1 on any failure.
#
# Usage:  .\tests\test-run-window.ps1
param([string]$ScriptPath = (Join-Path $PSScriptRoot "run-window.ps1"))

$ErrorActionPreference = "Stop"
$repo = Split-Path -Parent $PSScriptRoot
$runner = $ScriptPath
$script:fail = 0
. (Join-Path $PSScriptRoot "lib/guard.ps1")   # Check <name> <actual> <expected>: a PASS/FAIL line, failures counted in $script:fail
function Has([string]$name, [string]$text, [string]$pattern) { Check $name ([bool]($text -match $pattern)) "True" }

$tmp = Join-Path ([IO.Path]::GetTempPath()) ("run-window-" + [guid]::NewGuid().ToString("N").Substring(0, 12))
New-Item -ItemType Directory -Force -Path $tmp | Out-Null
$fxDir = Join-Path $tmp "fx"; New-Item -ItemType Directory -Force -Path $fxDir | Out-Null
$priv = Join-Path $tmp "priv"; New-Item -ItemType Directory -Force -Path (Join-Path $priv "tasks") | Out-Null
$lock = Join-Path $tmp "window.lock"
$server = $null; $helpers = @()

try {
    # --- fixtures ----------------------------------------------------------------------------------------
    $realIds = "real-01", "real-02", "real-03", "wp-0a", "wp-1a", "wp-2b", "wp-3a", "wp-3b", "wp-4a", "wp-5a", "wp-5b", "wp-6a", "wp-6f", "wp-7a", "wp-9a"
    # large-f1: a checklist-rated task, which the window must leave out (it has no tests to show).
    $manifest = @{ tasks = @($realIds | ForEach-Object { @{ id = $_ } }) + @(@{ id = "wp-old"; retired = $true }, @{ id = "large-f1"; grading = "checklist" }) }
    $manifest | ConvertTo-Json -Depth 5 | Set-Content -LiteralPath (Join-Path $priv "tasks/manifest.json")

    $fxRetries = Join-Path $tmp "fx-run-retries.ps1"
    @'
param([string[]]$Tasks, [string]$Model, [int]$MaxAttempts, [string]$TaskManifest, [string]$ResultsDir, [hashtable]$HarnessArgs = @{})
$leaf = Split-Path -Leaf $ResultsDir
$plan = if ($env:FX_PLAN) { $env:FX_PLAN | ConvertFrom-Json } else { $null }
$h = ($HarnessArgs.Keys | Sort-Object | ForEach-Object { "$_=$($HarnessArgs[$_])" }) -join ";"
Add-Content -LiteralPath (Join-Path $env:FX_DIR "calls.log") ("retries|{0}|max={1}|tasks={2}|harness={3}|autoupdate={4}|manifest={5}|gitprompt={6}" -f $leaf, $MaxAttempts, ($Tasks -join ","), $h, $env:OPENCODE_DISABLE_AUTOUPDATE, (Split-Path -Leaf (Split-Path -Parent $TaskManifest)), $env:GIT_TERMINAL_PROMPT)
$sleep = if ($plan -and $plan.$leaf -and $plan.$leaf.sleep) { [int]$plan.$leaf.sleep } else { 0 }
if ($sleep) { Start-Sleep -Seconds $sleep }
New-Item -ItemType Directory -Force -Path $ResultsDir | Out-Null
$tsv = Join-Path $ResultsDir "retry-summary.tsv"
if (-not (Test-Path -LiteralPath $tsv)) { Set-Content -LiteralPath $tsv -Value "timestamp`ttask`tmodel`tmaxAttempts`tattempts`taccepted`tacceptedAttempt`treasons`tseconds`toutputTokens`truns" }
foreach ($t in $Tasks) {
    $spec = if ($plan -and $plan.$leaf -and $plan.$leaf.tasks -and $plan.$leaf.tasks.$t) { [string]$plan.$leaf.tasks.$t } else { "accepted" }
    $list = @($spec -split ",")
    $acc = ($list[-1] -eq "accepted")
    Add-Content -LiteralPath $tsv -Value ((@("2026-01-01T00:00:00", $t, $Model, $MaxAttempts, $list.Count, $acc, $(if ($acc) { $list.Count } else { "-" }), ($list -join ";"), 10, 100, "-")) -join "`t")
    # the harness's own graded row (a private results folder gets real-tasks-summary.tsv)
    $real = Join-Path $ResultsDir "real-tasks-summary.tsv"
    if (-not (Test-Path -LiteralPath $real)) { Set-Content -LiteralPath $real -Value "timestamp`ttaskId`tmodel" }
    Add-Content -LiteralPath $real -Value "2026-01-01T00:00:00`t$t`t$Model"
}
Write-Host ("retries: {0} task(s), mean 1.1 attempt(s) per task, cap reached on 0 (0)" -f $Tasks.Count)
$fals = [bool]($plan -and $plan.$leaf -and $plan.$leaf.falsified)
Write-Host $(if ($fals) { "falsifier: FALSIFIED - mean attempts 1.6 > 1.5" } else { "falsifier: holds - within the design's bounds" })
exit 0
'@ | Set-Content -LiteralPath $fxRetries

    $fxBatch = Join-Path $tmp "fx-run-tasks-batch.ps1"
    @'
param([switch]$SkipSetup, [string]$Mode, [string[]]$Models, [string[]]$Tasks, [int]$Reps = 0, [switch]$Yes, [int]$RunTimeout = 0, [string]$ResultsDir = "")
$leaf = Split-Path -Leaf $ResultsDir
$plan = if ($env:FX_PLAN) { $env:FX_PLAN | ConvertFrom-Json } else { $null }
Add-Content -LiteralPath (Join-Path $env:FX_DIR "calls.log") ("batch|{0}|skip={1}|mode={2}|yes={3}|reps={4}|timeout={5}|tasks={6}|autoupdate={7}|gitprompt={8}" -f $leaf, [bool]$SkipSetup, $Mode, [bool]$Yes, $Reps, $RunTimeout, ($Tasks -join ","), $env:OPENCODE_DISABLE_AUTOUPDATE, $env:GIT_TERMINAL_PROMPT)
$spec = if ($plan -and $plan.$leaf) { $plan.$leaf } else { $null }
if ($spec -and $spec.sleep) { Start-Sleep -Seconds ([int]$spec.sleep) }
New-Item -ItemType Directory -Force -Path $ResultsDir | Out-Null
$rows = if ($spec -and $null -ne $spec.rows) { [int]$spec.rows } else { $Tasks.Count * [math]::Max(1, $Reps) }
$tsv = Join-Path $ResultsDir "tasks-summary.tsv"
Set-Content -LiteralPath $tsv -Value "timestamp`ttaskId`tmodel"
for ($i = 0; $i -lt $rows; $i++) { Add-Content -LiteralPath $tsv -Value "2026-01-01T00:00:00`tt$i`tm" }
exit $(if ($spec -and $null -ne $spec.exit) { [int]$spec.exit } else { 0 })
'@ | Set-Content -LiteralPath $fxBatch

    $fxSummarize = Join-Path $tmp "fx-summarize-rounds.ps1"
    'param([string[]]$ResultsDir)' + "`n" + 'Write-Host ("SUMMARY of " + (Split-Path -Leaf $ResultsDir[0]))' | Set-Content -LiteralPath $fxSummarize

    # `opencode models llamacpp-server`: the seat on one line, or nothing.
    $seatLine = "llamacpp-server/qwen3.6:35b-a3b-coding"
    $ocGood = Join-Path $tmp $(if ($IsWindows) { "opencode-good.cmd" } else { "opencode-good" })
    $ocNone = Join-Path $tmp $(if ($IsWindows) { "opencode-none.cmd" } else { "opencode-none" })
    if ($IsWindows) {
        Set-Content -LiteralPath $ocGood -Value "@echo $seatLine"
        Set-Content -LiteralPath $ocNone -Value "@echo off"
    } else {
        [IO.File]::WriteAllText($ocGood, "#!/usr/bin/env bash`necho '$seatLine'`n"); & chmod +x $ocGood
        [IO.File]::WriteAllText($ocNone, "#!/usr/bin/env bash`nexit 0`n"); & chmod +x $ocNone
    }
    # OpenCode 2.x: `--version` is "opencode v2.3.2", `models <provider>` prints help, and the
    # gate lists everything with `--standalone models`. $ocV2 lists the seat; $ocV2Other lists
    # the same tag under another provider only, which must not count.
    $ocV2 = Join-Path $tmp $(if ($IsWindows) { "opencode-v2.cmd" } else { "opencode-v2" })
    $ocV2Other = Join-Path $tmp $(if ($IsWindows) { "opencode-v2-other.cmd" } else { "opencode-v2-other" })
    if ($IsWindows) {
        Set-Content -LiteralPath $ocV2 -Value "@echo off`r`nif `"%~1`"==`"--version`" (echo opencode v2.3.2& exit /b 0)`r`nif `"%~1`"==`"--standalone`" if `"%~2`"==`"models`" (echo llamacpp-desktop/qwen3.6:35b-a3b-coding& echo $seatLine& exit /b 0)`r`necho USAGE: opencode models [flags]`r`nexit /b 0"
        Set-Content -LiteralPath $ocV2Other -Value "@echo off`r`nif `"%~1`"==`"--version`" (echo opencode v2.3.2& exit /b 0)`r`nif `"%~1`"==`"--standalone`" if `"%~2`"==`"models`" (echo llamacpp-desktop/qwen3.6:35b-a3b-coding& exit /b 0)`r`necho USAGE: opencode models [flags] llamacpp-server/qwen3.6:35b-a3b-coding`r`nexit /b 0"
    } else {
        [IO.File]::WriteAllText($ocV2, "#!/usr/bin/env bash`n[ `"`$1`" = --version ] && { echo 'opencode v2.3.2'; exit 0; }`n[ `"`$1 `$2`" = '--standalone models' ] && { echo llamacpp-desktop/qwen3.6:35b-a3b-coding; echo '$seatLine'; exit 0; }`necho 'USAGE: opencode models [flags]'`n"); & chmod +x $ocV2
        [IO.File]::WriteAllText($ocV2Other, "#!/usr/bin/env bash`n[ `"`$1`" = --version ] && { echo 'opencode v2.3.2'; exit 0; }`n[ `"`$1 `$2`" = '--standalone models' ] && { echo llamacpp-desktop/qwen3.6:35b-a3b-coding; exit 0; }`necho 'USAGE: opencode models [flags] $seatLine'`n"); & chmod +x $ocV2Other
    }

    # llama-server, as far as the runner asks: /health, /models (router mode), /props. A bare TcpListener answering HTTP/1.1
    # with Connection: close, so it needs no URL reservation on Windows.
    $listener = [System.Net.Sockets.TcpListener]::new([System.Net.IPAddress]::Loopback, 0); $listener.Start()
    $port = $listener.LocalEndpoint.Port
    $server = [hashtable]::Synchronized(@{ Up = $true; Models = @("qwen3.6:35b-a3b-coding"); Stop = $false; Unloads = 0; Others = @(); OthersState = "loaded"; UnloadWorks = $true })
    $serverJob = Start-ThreadJob -ArgumentList $listener, $server -ScriptBlock {
        param($tcp, $st)
        try {
            while (-not $st.Stop) {
                if (-not $tcp.Pending()) { Start-Sleep -Milliseconds 25; continue }
                $client = $tcp.AcceptTcpClient()
                try {
                    $stream = $client.GetStream(); $reader = [IO.StreamReader]::new($stream)
                    $request = $reader.ReadLine()
                    while (($h = $reader.ReadLine()) -and $h -ne "") { }
                    $path = (($request -split " ")[1] -split "\?")[0]
                    $code = 200; $body = "{}"
                    switch ($path) {
                        "/health" { if ($st.Up) { $body = '{"status":"ok"}' } else { $code = 503; $body = '{"error":{"message":"down"}}' } }
                        # $st.Others: models loaded beside the seat, each with an alias (router mode rewrites a colon id).
                        "/models" { $body = (@{ data = @(@($st.Models | ForEach-Object { @{ id = $_; aliases = @(); status = @{ value = "loaded" } } }) + @($st.Others | ForEach-Object { @{ id = (($_ -split ":")[0] + ":X"); aliases = @($_); status = @{ value = $st.OthersState } } })) } | ConvertTo-Json -Depth 6 -Compress) }
                        "/props" { $body = '{"build_info":"b11561-stand-in"}' }
                        "/models/unload" { $st.Unloads++; if ($st.UnloadWorks) { $st.Others = @() }; $body = '{"success":true}' }
                        default { $code = 404 }
                    }
                    $bytes = [Text.Encoding]::UTF8.GetBytes($body)
                    $head = [Text.Encoding]::ASCII.GetBytes("HTTP/1.1 $code X`r`nContent-Type: application/json`r`nContent-Length: $($bytes.Length)`r`nConnection: close`r`n`r`n")
                    $stream.Write($head, 0, $head.Length); $stream.Write($bytes, 0, $bytes.Length); $stream.Flush()
                } catch { } finally { $client.Close() }
            }
        } finally { $tcp.Stop() }
    }
    $url = "http://127.0.0.1:$port/v1"

    # A helper that waits for the runner to start a phase (its command file appears), then acts after a short delay: the
    # scenarios no longer depend on how long the runner took to get there.
    function Start-AfterPhase([string]$Phase, [double]$DelaySec, [scriptblock]$Action, $Arg) {
        $cmdFile = Join-Path $tmp ("out-" + ($script:n + 1) + "/commands/$Phase.ps1")
        Start-ThreadJob -ArgumentList $cmdFile, $DelaySec, $Action, $Arg -ScriptBlock {
            # The action comes as text: a script block from the main thread would run inside the window under test, and
            # now and then break it ("the runner itself threw").
            param($file, $delay, [string]$action, $arg)
            $until = (Get-Date).AddSeconds(120)
            while (-not (Test-Path -LiteralPath $file) -and (Get-Date) -lt $until) { Start-Sleep -Milliseconds 50 }
            Start-Sleep -Milliseconds ([int]($delay * 1000))
            & ([scriptblock]::Create($action)) $arg
        }
    }
    $script:n = 0
    function Invoke-Window([hashtable]$Extra = @{}, [string]$Plan = "", [switch]$KeepFx) {
        $script:n++
        $out = Join-Path $tmp ("out-" + $script:n)
        Remove-Item -Recurse -Force $fxDir -ErrorAction SilentlyContinue; New-Item -ItemType Directory -Force -Path $fxDir | Out-Null
        $env:FX_DIR = $fxDir; $env:FX_PLAN = $Plan
        # The machine may already have these set (CI and cloud sandboxes do); the children must get them from the runner.
        Remove-Item Env:GIT_TERMINAL_PROMPT, Env:GCM_INTERACTIVE -ErrorAction SilentlyContinue
        $a = @{
            Name = "t$($script:n)"; ServerUrl = $url; PrivateRoot = $priv; OutDir = $out; LockPath = $lock
            ScriptRetries = $fxRetries; ScriptBatch = $fxBatch; ScriptSummarize = $fxSummarize; OpencodeCmd = $ocGood
            RequiredTools = @("pwsh"); SkipChecks = @("disk", "git"); Hours = 1
            PollSec = 0.3; ServerPollSec = 0.5; WaitServerMinutes = 0; ReportMinutes = 0.05; MinPhaseMinutes = 0.02
        }
        foreach ($k in $Extra.Keys) { $a[$k] = $Extra[$k] }
        $sw = [Diagnostics.Stopwatch]::StartNew()
        $text = & $runner @a *>&1 | Out-String
        $code = $LASTEXITCODE
        $sw.Stop()
        $report = Join-Path $out "REPORT.md"
        [pscustomobject]@{ Exit = $code; Out = $out; Text = $text; Seconds = $sw.Elapsed.TotalSeconds
            Report = $(if (Test-Path -LiteralPath $report) { Get-Content -Raw -LiteralPath $report } else { "" })
            Calls = @(if (Test-Path -LiteralPath (Join-Path $fxDir "calls.log")) { Get-Content -LiteralPath (Join-Path $fxDir "calls.log") }) }
    }
    function Phase-Row($r, [string]$id) { ([regex]::Match($r.Report, "(?m)^\| $([regex]::Escape($id)) \| ([a-z-]+) \|")).Groups[1].Value }
    function Calls-Like($r, [string]$pattern) { @($r.Calls | Where-Object { $_ -match $pattern }) }

    # --- the functions -----------------------------------------------------------------------------------
    Write-Host "-- Resolve-WindowTasks"
    & {
        . $runner
        $m = Join-Path $tmp "fn-manifest.json"
        @{ tasks = @(@{ id = "a-01-first" }, @{ id = "a-02-second" }, @{ id = "b-01-third" }, @{ id = "b-02-gone"; retired = $true }, @{ id = "c" }) } | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath $m
        $all = Resolve-WindowTasks -Manifest $m
        Check "all = every live task, retired left out" ($all.Ids -join ",") "a-01-first,a-02-second,b-01-third,c"
        Check "a unique prefix names one task" ((Resolve-WindowTasks -Manifest $m -Names "a-02").Ids -join ",") "a-02-second"
        Check "an exact id wins over prefixes" ((Resolve-WindowTasks -Manifest $m -Names "c").Ids -join ",") "c"
        $miss = Resolve-WindowTasks -Manifest $m -Names "a-01", "nope", "a"
        Check "unknown and ambiguous names are reported, the rest kept" ("{0}|{1}" -f ($miss.Ids -join ","), ($miss.Missing -join ",")) "a-01-first|nope,a"
        Check "a retired task cannot be named" ((Resolve-WindowTasks -Manifest $m -Names "b-02").Missing -join ",") "b-02"
        Check "-Match narrows by regex" ((Resolve-WindowTasks -Manifest $m -Match '^b-').Ids -join ",") "b-01-third"
        Check "-Last moves tasks to the end, in the order given" ((Resolve-WindowTasks -Manifest $m -Last "a-01", "b-01").Ids -join ",") "a-02-second,c,a-01-first,b-01-third"
        $mc = Join-Path $tmp "fn-manifest-checklist.json"
        @{ tasks = @(@{ id = "a-01-first" }, @{ id = "k-01-rated"; grading = "checklist" }, @{ id = "k-02-tested"; grading = "acceptance" }) } | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath $mc
        Check "-NoChecklist leaves a checklist-rated task out" ((Resolve-WindowTasks -Manifest $mc -NoChecklist).Ids -join ",") "a-01-first,k-02-tested"
        Check "...and lists it as skipped" ((Resolve-WindowTasks -Manifest $mc -NoChecklist).Skipped -join ",") "k-01-rated"
        Check "...even when it is named" ((Resolve-WindowTasks -Manifest $mc -Names "k-01" -NoChecklist).Skipped -join ",") "k-01-rated"
        Check "without -NoChecklist it is selected as before" ((Resolve-WindowTasks -Manifest $mc).Ids -join ",") "a-01-first,k-01-rated,k-02-tested"
        Check "a -Last name that is not there changes nothing" ((Resolve-WindowTasks -Manifest $m -Last "zzz").Ids -join ",") "a-01-first,a-02-second,b-01-third,c"
        $pub = Resolve-WindowTasks -Manifest (Join-Path $repo "tests/tasks/manifest.json") -Match '^(kane-(0[7-9]|1[0-4])|lfc-0[457]|asohav-0[3-9])-'
        Check "the default baseline pattern selects the 16 live mined tasks of the real manifest" $pub.Ids.Count 16
        Check "...with a retired one (asohav-05) left out" (@($pub.Ids | Where-Object { $_ -like "asohav-05*" -or $_ -like "asohav-06*" }).Count) 0
        Check "...and kane-07 and asohav-09 in" (@($pub.Ids | Where-Object { $_ -like "kane-07*" -or $_ -like "asohav-09*" }).Count) 2

        Write-Host "-- New-TaskArgumentString"
        $argv = New-TaskArgumentString -Parameters ([ordered]@{ Name = "w1"; OutDir = "C:\Users\a b\out\"; Run = @("smoke", "m4"); NoNudge = [switch]::new($true); Plan = [switch]::new($false) })
        Check "values quoted, a trailing backslash doubled, arrays comma-joined, switches bare" $argv '-Name "w1" -OutDir "C:\Users\a b\out\\" -Run "smoke,m4" -NoNudge'

        Write-Host "-- the generated commands"
        $cmd = New-RetriesScript -Script "C:\h\tests\run-retries.ps1" -Tasks @("x", "y'z") -Model "p/m" -Attempts 3 -Manifest "C:\p\m.json" -ResultsDir "C:\p\r" -HarnessArgs @{ NudgeOnStop = $true; RunTimeout = 2700; ShownPrompt = 2; StopClassifier = 3 }
        Has "retries: tasks as a quoted array, a quote inside an id doubled" $cmd "-Tasks @\('x', 'y''z'\)"
        Has "retries: the harness arguments, sorted" $cmd '-HarnessArgs @\{ NudgeOnStop = \$true; RunTimeout = 2700; ShownPrompt = 2; StopClassifier = 3 \}'
        Has "retries: exits with the script's code" $cmd 'exit \$LASTEXITCODE'
        $cmd = New-BatchScript -Script "C:\h\tests\run-tasks-batch.ps1" -Tasks @("x") -Model "p/m" -Reps 6 -RunTimeout 2700 -ResultsDir "C:\p\r"
        Has "batch: unassisted, no setup, no prompts, rep count" $cmd "-SkipSetup -Mode Tasks -Models 'p/m' -Tasks @\('x'\) -Reps 6 -Yes -RunTimeout 2700"
    }

    # --- a full window -------------------------------------------------------------------------------------
    Write-Host "-- a full window"
    $r = Invoke-Window
    Check "exit 0" $r.Exit 0
    Check "the report is written" ($r.Report.Length -gt 0) "True"
    foreach ($id in "gate", "smoke-retries", "smoke-batch", "m4", "baseline") { Check "phase $id is ok" (Phase-Row $r $id) "ok" }
    $order = @($r.Calls | ForEach-Object { ($_ -split "\|")[0..1] -join ":" })
    Check "the phases ran in order" ($order -join " ") "retries:smoke-retries batch:smoke-batch retries:m4 batch:baseline"
    $c = $r.Calls
    Has "smoke retries: cap 2, the two quick tasks, the private manifest" $c[0] 'max=2\|tasks=real-01,wp-0a\|.*manifest=tasks\|gitprompt=0$'
    Has "m4: cap 3 and real-02, wp-5b last of 15 tasks" $c[2] 'max=3\|tasks=real-01,real-03,wp-0a,wp-1a,wp-2b,wp-3a,wp-3b,wp-4a,wp-5a,wp-6a,wp-6f,wp-7a,wp-9a,real-02,wp-5b\|'
    Has "m4: nudged, classifier 3, 2700 s runs, shown prompt 2" $c[2] 'harness=NudgeOnStop=True;RunTimeout=2700;ShownPrompt=2;StopClassifier=3\|'
    Has "every child had opencode's auto-update off" ($c -join "`n") '(?s)autoupdate=1.*autoupdate=1.*autoupdate=1.*autoupdate=1'
    Has "...and git's prompts off, so a fetch cannot wait for a credential" ($c -join "`n") '(?s)gitprompt=0.*gitprompt=0.*gitprompt=0.*gitprompt=0'
    Has "smoke batch: one rep, no setup, no prompts" $c[1] 'skip=True\|mode=Tasks\|yes=True\|reps=1\|'
    Has "baseline: six reps of 16 tasks, kane-07 first" $c[3] 'reps=6\|timeout=2700\|tasks=kane-07-find-qualifier-type,.*asohav-09-seed-virtue-conformance\|'
    Check "baseline: 16 tasks, none of the retired" (@(($c[3] -split "tasks=")[1] -split "\|")[0] -split ",").Count 16
    Check "baseline: asohav-05 and asohav-06 are not in it" ([bool]($c[3] -match "asohav-0[56]")) "False"
    Has "the report carries the loop's own falsifier line" $r.Report 'falsifier: holds'
    Has "...and the summariser's output for m4 and the baseline" $r.Report '(?s)SUMMARY of m4.*SUMMARY of baseline'
    Has "...and the server's build" $r.Report 'llama\.cpp build b11561-stand-in'
    Has "...and nothing flagged" $r.Report '(?m)^- Nothing flagged'
    Check "...and no 'no summary line' under a summary that is there" ($r.Report -match 'no summary line from the loop') "False"
    Has "...the gate names the checklist task it left out" $r.Report 'left out, checklist-rated with no tests to show: large-f1'
    Has "...the morning section says to push from the run host" $r.Report '(?s)## In the morning.*git -C .* push'
    Check "...and no longer says to take the server down" ($r.Report -match 'llamacpp-window\.sh down') "False"
    Check "the exact commands are kept" (@(Get-ChildItem (Join-Path $r.Out "commands") -Filter "*.ps1").Count) 4
    Has "status.txt says the window is done" (Get-Content -Raw (Join-Path $r.Out "status.txt")) 'phase done'
    Check "the lock is released" (Test-Path $lock) "False"

    $r = Invoke-Window @{ Run = @("m4"); NoNudge = $true }
    Check "-Run m4 -NoNudge: only m4 ran, unnudged" ($r.Calls.Count -eq 1 -and $r.Calls[0] -match 'harness=NudgeOnStop=False;') "True"
    Has "...and the report says what was not selected" $r.Report '\| smoke \| not selected'

    # PowerShell names are case-insensitive: a script-scope $m4Tasks once reset the -M4Tasks parameter to empty,
    # which reads as "all", so a narrowed m4 ran every live task (found on node3, 2026-10-30).
    $r = Invoke-Window @{ Run = @("m4"); M4Tasks = @("wp-0a,wp-1a") }
    Has "-M4Tasks narrows m4 to the tasks named" $r.Calls[0] 'tasks=wp-0a,wp-1a\|'

    # --- the gate ---------------------------------------------------------------------------------------------
    Write-Host "-- the gate"
    $server.Up = $false
    $r = Invoke-Window
    Check "a server that does not answer /health: exit 2" $r.Exit 2
    Check "...and no phase ran" $r.Calls.Count 0
    Has "...the report says NO-GO and names the check" $r.Report 'NO-GO at the gate.*server /health'
    $server.Up = $true
    $server.Models = @("something-else")
    $r = Invoke-Window
    Check "a seat the server does not serve: exit 2" $r.Exit 2
    Has "...named in the report" $r.Report 'seat served'
    $server.Models = @("qwen3.6:35b-a3b-coding")
    $r = Invoke-Window @{ OpencodeCmd = $ocNone }
    Check "a seat opencode does not list: exit 2" $r.Exit 2
    Has "...named in the report" $r.Report 'opencode seat'
    $r = Invoke-Window @{ Run = @("baseline"); OpencodeCmd = $ocV2 }
    Check "opencode 2.x: the seat is found through --standalone models, the window runs" $r.Exit 0
    Has "...the gate says opencode lists it" $r.Report 'opencode lists llamacpp-server/qwen3\.6'
    $r = Invoke-Window @{ Run = @("baseline"); OpencodeCmd = $ocV2Other }
    Check "opencode 2.x: the tag under another provider only (or in a help line) is not the seat: exit 2" $r.Exit 2
    $r = Invoke-Window @{ SmokeTasks = @("real-01", "no-such-task") }
    Check "a smoke task the private manifest lacks: exit 2" $r.Exit 2
    Check "...and nothing ran" $r.Calls.Count 0
    $r = Invoke-Window @{ PrivateRoot = (Join-Path $tmp "nowhere") }
    Check "no private manifest: exit 2" $r.Exit 2
    $r = Invoke-Window @{ RequiredTools = @("pwsh", "no-such-tool-xyz") }
    Check "a missing tool: exit 2" $r.Exit 2

    # --- go / no-go -------------------------------------------------------------------------------------------
    Write-Host "-- go / no-go between phases"
    $r = Invoke-Window -Plan '{"smoke-retries":{"tasks":{"real-01":"infrastructure,infrastructure","wp-0a":"infrastructure,infrastructure"}}}'
    Check "a retries smoke of infrastructure failures only: exit 0 (the window ran)" $r.Exit 0
    Check "...smoke-retries is nogo" (Phase-Row $r "smoke-retries") "nogo"
    Check "...m4 is skipped" (Phase-Row $r "m4") "skipped"
    Check "...the baseline still ran" (Phase-Row $r "baseline") "ok"
    Check "...m4's loop was never started" (Calls-Like $r '^retries\|m4\|').Count 0
    Has "...and the report flags it" $r.Report 'retries smoke was NO-GO'
    $r = Invoke-Window -Plan '{"smoke-retries":{"tasks":{"real-01":"infrastructure,accepted","wp-0a":"infrastructure,infrastructure"}}}'
    Check "one infrastructure attempt, one task accepted: GO, m4 runs" ((Phase-Row $r "smoke-retries") + "/" + (Phase-Row $r "m4")) "ok/ok"
    $r = Invoke-Window -Plan '{"smoke-retries":{"tasks":{"real-01":"acceptance,acceptance","wp-0a":"suite,scope"}}}'
    Check "model rejections without infrastructure failures: GO, m4 runs" ((Phase-Row $r "smoke-retries") + "/" + (Phase-Row $r "m4")) "ok/ok"
    $r = Invoke-Window -Plan '{"smoke-batch":{"exit":1}}'
    Check "a batch smoke that exits 1: baseline skipped, m4 ran" ((Phase-Row $r "smoke-batch") + "/" + (Phase-Row $r "baseline") + "/" + (Phase-Row $r "m4")) "nogo/skipped/ok"
    $r = Invoke-Window -Plan '{"smoke-batch":{"rows":0}}'
    Check "a batch smoke with no graded row: baseline skipped" ((Phase-Row $r "smoke-batch") + "/" + (Phase-Row $r "baseline")) "nogo/skipped"
    Has "...and the report flags it" $r.Report 'batch smoke was NO-GO'

    Write-Host "-- milestone 4's report"
    $r = Invoke-Window -Plan '{"m4":{"falsified":true}}'
    Has "a tripped falsifier is flagged under 'Needs your eyes', with the 2-of-15 caveat" $r.Report '(?s)## Needs your eyes.*falsifier tripped \(mean attempts 1\.6 > 1\.5\).*2 of 15'
    Check "...and a window whose falsifier holds flags nothing" ((Invoke-Window).Report -match '(?m)^- Nothing flagged') "True"
    $r = Invoke-Window -Plan '{"m4":{"tasks":{"real-02":"acceptance,acceptance,acceptance","wp-5b":"tampered,tampered,tampered","wp-3a":"suite,accepted"}}}'
    Has "attempts and the verdict per task" $r.Report 'real-02 +3 attempt\(s\) +not accepted +\[acceptance;acceptance;acceptance\]'
    Has "...an accepted retry" $r.Report 'wp-3a +2 attempt\(s\) +ACCEPTED +\[suite;accepted\]'
    Has "...the count of tasks reached and accepted" $r.Report '15 of 15 task\(s\) reached, 13 accepted, 20 attempt\(s\)'

    # --- the clock and the world -------------------------------------------------------------------------------
    Write-Host "-- the deadline"
    $r = Invoke-Window @{ Run = @("baseline"); Hours = 0.012 } -Plan '{"baseline":{"sleep":120}}'
    Check "a phase still running at the deadline is cut: exit 0" $r.Exit 0
    Check "...its verdict is cut" (Phase-Row $r "baseline") "cut"
    Check "...in well under the stand-in's 120 s" ($r.Seconds -lt 60) "True"
    Check "...and the report was written" ($r.Report.Length -gt 0) "True"
    $r = Invoke-Window @{ Hours = 0.0005 }
    Check "no time left for a phase: each is skipped, not started" (@("smoke-retries", "m4", "baseline") | ForEach-Object { Phase-Row $r $_ } | Sort-Object -Unique) "skipped"

    Write-Host "-- STOP"
    $stopFile = Join-Path $tmp "out-$($script:n + 1)/STOP"
    $helpers += Start-AfterPhase "baseline" 2 { param($f) New-Item -ItemType File -Path $f -Force | Out-Null } $stopFile
    $r = Invoke-Window @{ Run = @("baseline") } -Plan '{"baseline":{"sleep":120}}'
    Check "a STOP file ends the window: exit 0" $r.Exit 0
    Check "...the phase did not run to its 120 s" ($r.Seconds -lt 60) "True"
    Has "...the report says why" $r.Report 'STOP file ended the window'

    Write-Host "-- the GPU to itself (a model loaded beside the seat)"
    # The household chat's model was left loaded: the gate unloads it, by the tag a client uses (its alias).
    $server.Others = @("qwen3-vl:8b"); $before = $server.Unloads
    $r = Invoke-Window @{ Run = @("baseline") }
    Check "a model loaded beside the seat is unloaded and the window runs" ("{0}|{1}|{2}|{3}" -f $r.Exit, (Phase-Row $r "baseline"), ($server.Unloads - $before), $server.Others.Count) "0|ok|1|0"
    Has "...the gate says which, in the report" $r.Report 'GPU to itself.*unloaded qwen3-vl:8b'
    Has "...and the log has the request" $r.Text "unloaded qwen3-vl:8b from"
    # It will not unload (the chat is in use): no-go, before any phase.
    $server.Others = @("qwen3-vl:8b"); $server.UnloadWorks = $false; $before = $server.Unloads
    $r = Invoke-Window @{ Run = @("baseline") }
    Check "a model that stays loaded after the request: exit 2, no phase" ("{0}|{1}|{2}" -f $r.Exit, $r.Calls.Count, ($server.Unloads - $before)) "2|0|1"
    Has "...named in the report" $r.Report 'NO-GO at the gate.*GPU to itself'
    Has "...with the model" $r.Report 'still loaded beside the seat after an unload request: qwen3-vl:8b'
    # -KeepOthers: nothing is unloaded, the window runs, and the gate warns.
    $before = $server.Unloads
    $r = Invoke-Window @{ Run = @("baseline"); KeepOthers = $true }
    Check "-KeepOthers: no unload request, the window runs" ("{0}|{1}|{2}" -f $r.Exit, (Phase-Row $r "baseline"), ($server.Unloads - $before)) "0|ok|0"
    Has "...and the report warns that the GPU is shared" $r.Report 'GPU to itself.*left there \(-KeepOthers\): qwen3-vl:8b'
    # -Plan looks and changes nothing.
    $server.UnloadWorks = $true; $before = $server.Unloads
    $r = Invoke-Window @{ Run = @("baseline"); Plan = $true }
    Check "-Plan: no unload request" ("{0}|{1}" -f ($server.Unloads - $before), $server.Others.Count) "0|1"
    Has "...and it says a window would unload it" $r.Text 'gate WARN GPU to itself: loaded beside the seat: qwen3-vl:8b; a window unloads them first'
    # A model that is still loading counts; one that is listed but unloaded does not; the CPU title model is allowed.
    $server.OthersState = "loading"; $before = $server.Unloads
    $r = Invoke-Window @{ Run = @("baseline") }
    Check "a model still loading beside the seat is unloaded too" ($server.Unloads - $before) 1
    $server.Others = @("qwen3-vl:8b"); $server.OthersState = "unloaded"; $before = $server.Unloads
    $r = Invoke-Window @{ Run = @("baseline") }
    Check "a model the router lists but has not loaded: nothing to do" ("{0}|{1}" -f $r.Exit, ($server.Unloads - $before)) "0|0"
    Has "...and the gate passes" $r.Report 'GPU to itself.*nothing loaded beside the seat'
    $server.Others = @("qwen2.5-coder-3b-cpu"); $server.OthersState = "loaded"; $before = $server.Unloads
    $r = Invoke-Window @{ Run = @("baseline") }
    Check "the CPU title model (-AllowLoaded) is left alone" ("{0}|{1}|{2}" -f $r.Exit, ($server.Unloads - $before), $server.Others.Count) "0|0|1"
    $r = Invoke-Window @{ Run = @("baseline"); AllowLoaded = @("something-else") }
    Check "...and is unloaded when -AllowLoaded does not name it" ($server.Unloads - $before) 1
    # Something used the server during the window: a model appears after the gate, and the report says so.
    $server.Others = @()
    $job = Start-AfterPhase "baseline" 0 { param($st) $st.Others = @("qwen3-vl:8b") } $server
    $r = Invoke-Window @{ Run = @("baseline") }
    $null = $job | Wait-Job -Timeout 30; Remove-Job $job -Force -ErrorAction SilentlyContinue
    Has "a model that appears during the window is in the report" $r.Report 'another model was loaded when the window ended: qwen3-vl:8b'
    Check "...and the window still ran to its end" ("{0}|{1}" -f $r.Exit, (Phase-Row $r "baseline")) "0|ok"
    $server.Others = @()
    $r = Invoke-Window @{ Run = @("baseline") }
    Check "no such line when nothing appeared" ([bool]($r.Report -match 'another model was loaded')) "False"

    Write-Host "-- games (-YieldToGames) and -UnloadAtEnd"
    # A stand-in game: a copy of a harmless long-running program under a name no real process has. -SteamKey is
    # pointed at nothing (or at a throwaway key), so the machine's own Steam never decides a case.
    $gameName = "hlfakegame" + [guid]::NewGuid().ToString("N").Substring(0, 6)
    $gameExe = Join-Path $tmp $(if ($IsWindows) { "$gameName.exe" } else { $gameName })
    if ($IsWindows) { Copy-Item (Join-Path $env:SystemRoot "System32\PING.EXE") $gameExe; $gameArgs = @("-n", "300", "127.0.0.1") }
    # Off Windows: a renamed copy of sh running `sleep 300; :`. Not a renamed sleep: on the ubuntu runner sleep is a
    # multi-call coreutils binary that picks its program from its name ("coreutils: unknown program", CI 2026-11-25).
    # The trailing `:` keeps sh from exec-ing into sleep, which would change the process name.
    else { Copy-Item (Get-Command sh).Source $gameExe; & chmod +x $gameExe; $gameArgs = @("-c", '"sleep 300; :"') }
    $games = [hashtable]::Synchronized(@{ Exe = $gameExe; Args = $gameArgs; Pids = [Collections.ArrayList]::Synchronized([Collections.ArrayList]::new()) })
    # -WindowStyle exists only on Windows' Start-Process; elsewhere it is a parameter error (it stopped this guard on Linux).
    function Start-Game { $h = if ($IsWindows) { @{ WindowStyle = "Hidden" } } else { @{} }; $p = Start-Process -FilePath $games.Exe -ArgumentList $games.Args -PassThru @h -ErrorAction Stop; [void]$games.Pids.Add($p.Id); $p }
    # The whole tree: off Windows the stand-in is sh with a sleep child, which Stop-Process alone would orphan.
    function Stop-Games { foreach ($id in @($games.Pids)) { try { (Get-Process -Id $id -ErrorAction Stop).Kill($true) } catch { } }; $games.Pids.Clear() }
    $noSteam = Join-Path $tmp "no-such-steam-key"
    & {
        . $runner
        Check "Get-RunningGame: nothing running" ($null -eq (Get-RunningGame -Names @($gameName) -SteamKey $noSteam)) "True"
        $null = Start-Game; Start-Sleep -Milliseconds 500
        Check "...a listed process running is named" (Get-RunningGame -Names @("not-this-one,$gameName") -SteamKey $noSteam) $gameName
        Stop-Games; Start-Sleep -Milliseconds 300
        if ($IsWindows) {
            $key = "HKCU:\Software\HomeLabTest-" + [guid]::NewGuid().ToString("N").Substring(0, 8)
            New-Item -Path $key -Force | Out-Null
            try {
                New-ItemProperty -Path $key -Name RunningAppID -Value 0 -PropertyType DWord | Out-Null
                Check "...Steam's RunningAppID 0 is no game" ($null -eq (Get-RunningGame -Names @() -SteamKey $key)) "True"
                Set-ItemProperty -Path $key -Name RunningAppID -Value 1245620
                Check "...RunningAppID > 0 is a game" (Get-RunningGame -Names @() -SteamKey $key) "Steam app 1245620"
            } finally { Remove-Item -Path $key -Recurse -Force -ErrorAction SilentlyContinue }
        }
    }
    $gameArgsWin = @{ YieldToGames = $true; GameProcesses = @($gameName); SteamKey = $noSteam }
    $null = Start-Game; Start-Sleep -Milliseconds 500
    $r = Invoke-Window (@{ Run = @("baseline") } + $gameArgsWin)
    Stop-Games
    Check "a game running at the gate: exit 2" $r.Exit 2
    Check "...nothing ran" $r.Calls.Count 0
    Has "...the report names the game" $r.Report "no game running.*$gameName is running"
    $helpers += Start-AfterPhase "baseline" 2 { param($g) $h = if ($IsWindows) { @{ WindowStyle = "Hidden" } } else { @{} }; $p = Start-Process -FilePath $g.Exe -ArgumentList $g.Args -PassThru @h; [void]$g.Pids.Add($p.Id) } $games
    $r = Invoke-Window (@{ Run = @("baseline") } + $gameArgsWin) -Plan '{"baseline":{"sleep":120}}'
    Stop-Games
    Check "a game that starts mid-phase ends the window: exit 0, well before the stand-in's 120 s" ("{0}|{1}" -f $r.Exit, ($r.Seconds -lt 60)) "0|True"
    # This case failed now and then with the window exiting 1 mid-phase, once on CI and once in about 18 local runs (2026-11-06), and the
    # cause could not be reproduced. CI keeps only the guard's last lines, so when it happens again, print what the window said.
    if ((Phase-Row $r "baseline") -ne "cut") {
        Write-Host "---- the window's output (exit $($r.Exit)):"; Write-Host $r.Text; Write-Host "---- its report:"; Write-Host $r.Report
        foreach ($f in Get-ChildItem -LiteralPath $r.Out -File) { Write-Host "---- $($f.Name)"; Get-Content -LiteralPath $f.FullName -Tail 15 | ForEach-Object { Write-Host $_ } }
    }
    Check "...the phase is cut, not failed" (Phase-Row $r "baseline") "cut"
    Has "...and the report says it yielded to the game" $r.Report "a game started \($gameName\); the window yielded"
    $null = Start-Game; Start-Sleep -Milliseconds 500
    $r = Invoke-Window @{ Run = @("baseline"); GameProcesses = @($gameName); SteamKey = $noSteam }
    Stop-Games
    Check "without -YieldToGames a running game changes nothing" ("{0}|{1}" -f $r.Exit, (Phase-Row $r "baseline")) "0|ok"
    $before = $server.Unloads
    $r = Invoke-Window @{ Run = @("baseline") }
    Check "without -UnloadAtEnd the seat is left loaded" ($server.Unloads - $before) 0
    $r = Invoke-Window @{ Run = @("baseline"); UnloadAtEnd = $true }
    Check "-UnloadAtEnd: one unload request when the window ends" ($server.Unloads - $before) 1
    Has "...and the log says so" $r.Text "unloaded qwen3\.6:35b-a3b-coding from"
    $null = Start-Game; Start-Sleep -Milliseconds 500
    $r = Invoke-Window (@{ Run = @("baseline"); UnloadAtEnd = $true } + $gameArgsWin)
    Stop-Games
    Check "...also when the gate said no (a game was running)" ("{0}|{1}" -f $r.Exit, ($server.Unloads - $before)) "2|2"

    Write-Host "-- slices (-FillTo / -FillFrom)"
    # Earlier slices' results: two folders, one per seat, nested like a window's output.
    $fill = Join-Path $tmp "fill"; New-Item -ItemType Directory -Force -Path (Join-Path $fill "s1-server\baseline"), (Join-Path $fill "s1-node3\baseline") | Out-Null
    $pubIds = @(& { . $runner; (Resolve-WindowTasks -Manifest (Join-Path $repo "tests/tasks/manifest.json") -Match '^(kane-(0[7-9]|1[0-4])|lfc-0[457]|asohav-0[3-9])-').Ids })
    @("timestamp`ttaskId`tmodel", "t`t$($pubIds[0])`tllamacpp-server/m", "t`t$($pubIds[1])`tllamacpp-server/m") | Set-Content -LiteralPath (Join-Path $fill "s1-server\baseline\tasks-summary.tsv")
    @("timestamp`ttaskId`tmodel", "t`t$($pubIds[2])`tllamacpp-node3/m") | Set-Content -LiteralPath (Join-Path $fill "s1-node3\baseline\tasks-summary.tsv")
    # a timeout counts as an attempt; an infrastructure failure does not
    Set-Content -LiteralPath (Join-Path $fill "s1-node3\baseline\tasks-$($pubIds[3])-llamacpp-node3_m_TIMEOUT_20261104-000000.jsonl") -Value ""
    Set-Content -LiteralPath (Join-Path $fill "s1-node3\baseline\tasks-$($pubIds[4])-llamacpp-node3_m_INFRA_20261104-000000.jsonl") -Value ""
    & {
        . $runner
        $n = Get-TaskAttempts -Dirs @("$fill,$(Join-Path $tmp 'no-such-folder')") -TaskIds $pubIds
        Check "Get-TaskAttempts: graded rows across both seats' folders, a timeout counts, infrastructure does not" (($pubIds[0..4] | ForEach-Object { $n[$_] }) -join ",") "1,1,1,1,0"
        Check "...a task with nothing anywhere is 0" $n[$pubIds[-1]] 0
    }
    $r = Invoke-Window @{ Run = @("baseline"); FillTo = 1; FillFrom = @($fill) }
    $ran = @(((Calls-Like $r '^batch\|baseline') -split '\|' | Where-Object { $_ -like "tasks=*" }) -replace '^tasks=', '' -split ',')
    Check "-FillTo 1: the four tasks with an attempt are left out, the other twelve run" ("{0}|{1}" -f $ran.Count, (@($pubIds[0..3] | Where-Object { $_ -in $ran }).Count)) "12|0"
    Has "...the gate says how many were short" $r.Report 'fill to 1.*12 of 16 task\(s\) still short'
    $r = Invoke-Window @{ Run = @("baseline"); FillTo = 1; FillFrom = @($fill); BaselineMatch = ('^(' + (($pubIds[0..1] | ForEach-Object { [regex]::Escape($_) }) -join '|') + ')$') }
    Check "...nothing short: the baseline is skipped, nothing runs, exit 0" ("{0}|{1}|{2}" -f $r.Exit, (Phase-Row $r "baseline"), (Calls-Like $r '^batch\|').Count) "0|skipped|0"
    Check "-FillTo without -FillFrom: exit 3" (Invoke-Window @{ Run = @("baseline"); FillTo = 1 }).Exit 3

    Write-Host "-- -OpencodeConfig (an experiment arm's config for this window only)"
    Remove-Item Env:OPENCODE_CONFIG -ErrorAction SilentlyContinue
    $ocfg = Join-Path $tmp "arm-prune.json"; '{"compaction":{"prune":true}}' | Set-Content -LiteralPath $ocfg
    $r = Invoke-Window @{ Run = @("baseline"); OpencodeConfig = $ocfg }
    Check "a valid file: the window runs and points its children at it (OPENCODE_CONFIG)" ("{0}|{1}" -f $r.Exit, $env:OPENCODE_CONFIG) "0|$([IO.Path]::GetFullPath($ocfg))"
    Has "...and the report shows what it merges" $r.Report 'opencode config.*"prune":true'
    Remove-Item Env:OPENCODE_CONFIG -ErrorAction SilentlyContinue
    $r = Invoke-Window @{ Run = @("baseline"); OpencodeConfig = $ocfg; OpencodeCmd = $ocV2 }
    Check "opencode 2.x ignores compaction.prune: no-go, nothing ran" ("{0}|{1}" -f $r.Exit, $r.Calls.Count) "2|0"
    Has "...and the report says why" $r.Report 'compaction\.prune, which opencode 2\.3\.2 ignores'
    Check "...and the variable was not set" ($null -eq $env:OPENCODE_CONFIG) "True"
    Remove-Item Env:OPENCODE_CONFIG -ErrorAction SilentlyContinue
    $r = Invoke-Window @{ Run = @("baseline"); OpencodeConfig = (Join-Path $tmp "no-such-config.json") }
    Check "a missing file: no-go at the gate, nothing ran" ("{0}|{1}" -f $r.Exit, $r.Calls.Count) "2|0"
    'not json {' | Set-Content -LiteralPath (Join-Path $tmp "bad.json")
    Check "a file that is not JSON: no-go" (Invoke-Window @{ Run = @("baseline"); OpencodeConfig = (Join-Path $tmp "bad.json") }).Exit 2
    Check "...and the variable was not set for it" ($null -eq $env:OPENCODE_CONFIG) "True"
    Remove-Item Env:OPENCODE_CONFIG -ErrorAction SilentlyContinue

    Write-Host "-- a seat on another host"
    Remove-Item Env:LLAMACPP_NODE3_BASE_URL -ErrorAction SilentlyContinue
    $r = Invoke-Window @{ Run = @("baseline"); Model = "llamacpp-node3/qwen3.6:35b-a3b-coding" }
    Check "a llamacpp-node3 seat: the window sets LLAMACPP_NODE3_BASE_URL to -ServerUrl for its children" ("{0}|{1}" -f $r.Exit, $env:LLAMACPP_NODE3_BASE_URL) "0|$url"
    Remove-Item Env:LLAMACPP_NODE3_BASE_URL -ErrorAction SilentlyContinue

    Write-Host "-- a slow retries smoke"
    # A retries smoke that uses its whole budget must not starve the batch smoke and, through it, the baseline
    # (window 20261102-2132: the shared budget skipped the batch smoke "for time" and the night's baseline never ran).
    $r = Invoke-Window @{ Run = @("smoke", "baseline"); SmokeMinutes = 0.05 } -Plan '{"smoke-retries":{"sleep":5}}'
    Check "a retries smoke that ran out its budget: the batch smoke still ran" ($r.Report -match '\| smoke-batch \| ok') "True"
    Check "...and so did the baseline" (@($r.Calls | Where-Object { $_ -like "batch|baseline*" }).Count) 1

    Write-Host "-- the server goes away"
    $helpers += Start-AfterPhase "smoke-retries" 2 { param($s) $s.Up = $false } $server
    $r = Invoke-Window @{ Run = @("smoke"); ServerDownMinutes = 0.05; RecoverMinutes = 0.05 } -Plan '{"smoke-retries":{"sleep":120}}'
    Check "a server down past -ServerDownMinutes ends the phase (not at the stand-in's 120 s)" ($r.Seconds -lt 70) "True"
    Has "...the report says the phase ended because the server stayed down" $r.Report 'ended because the server stayed down'
    Has "...and that the window stopped" $r.Report 'server did not come back'
    Check "...and the next step never started" ((Phase-Row $r "smoke-batch") + "|" + (Calls-Like $r '^batch\|').Count) "|0"
    Has "...with the outage in the server section" $r.Report '(?s)## Server.*Down \(as seen'
    $server.Up = $true
    $helpers += Start-AfterPhase "smoke-retries" 2 { param($s) $s.Up = $false; Start-Sleep -Seconds 7; $s.Up = $true } $server
    $r = Invoke-Window @{ Run = @("smoke"); ServerDownMinutes = 0.05; RecoverMinutes = 0.5 } -Plan '{"smoke-retries":{"sleep":120}}'
    Check "a server that comes back inside -RecoverMinutes: the next step still runs" (Phase-Row $r "smoke-batch") "ok"
    Check "...while the interrupted step is nogo (so m4 would have been skipped)" (Phase-Row $r "smoke-retries") "nogo"
    Has "...and the report records the outage" $r.Report 'stayed down'

    $helpers | Wait-Job -Timeout 30 | Out-Null
    $server.Up = $true

    Write-Host "-- one window at a time, -Plan, bad arguments"
    $sleeper = Start-Process -FilePath (Get-Process -Id $PID).Path -ArgumentList @("-NoProfile", "-Command", "Start-Sleep -Seconds 120") -PassThru -NoNewWindow
    Set-Content -LiteralPath $lock -Value $sleeper.Id
    $r = Invoke-Window
    Check "a live window's lock refuses a second one: exit 3" $r.Exit 3
    Check "...and nothing ran" $r.Calls.Count 0
    Stop-Process -Id $sleeper.Id -Force -ErrorAction SilentlyContinue
    Set-Content -LiteralPath $lock -Value 99999999
    $r = Invoke-Window
    Check "a stale lock (no such process) is ignored" $r.Exit 0
    $r = Invoke-Window @{ Plan = $true }
    Check "-Plan runs nothing" $r.Calls.Count 0
    Check "...leaves no output folder" (Test-Path $r.Out) "False"
    Has "...and prints the four commands" $r.Text '(?s)smoke-retries.*smoke-batch.*-- m4.*-- baseline'
    Check "-Run bogus: exit 3" (Invoke-Window @{ Run = @("bogus") }).Exit 3
    Check "-Hours 0: exit 3" (Invoke-Window @{ Hours = 0 }).Exit 3
    if (-not $IsWindows) { Check "-Detach off Windows: exit 3, nothing registered" (Invoke-Window @{ Detach = $true }).Exit 3 }
} finally {
    if ($games) { foreach ($id in @($games.Pids)) { Stop-Process -Id $id -Force -ErrorAction SilentlyContinue } }
    if ($server) { $server.Stop = $true }
    foreach ($j in @($serverJob) + $helpers) { if ($j) { try { Wait-Job $j -Timeout 5 | Out-Null; Remove-Job $j -Force -ErrorAction SilentlyContinue } catch { } } }
    Remove-Item Env:FX_DIR, Env:FX_PLAN, Env:OPENCODE_DISABLE_AUTOUPDATE, Env:LLAMACPP_SERVER_BASE_URL -ErrorAction SilentlyContinue
    Remove-Item -Recurse -Force $tmp -ErrorAction SilentlyContinue
}

Write-Host ""
if ($script:fail) { Write-Host "$($script:fail) FAILED"; exit 1 }
Write-Host "all passed"
exit 0
