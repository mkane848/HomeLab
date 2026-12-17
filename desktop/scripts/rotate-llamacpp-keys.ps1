# rotate-llamacpp-keys.ps1 - replace the llama-server API keys (docs/engine-api-keys.md -> "Rotating a key").
#
# Run on the desktop, as its user, from a checkout of this repo. It drives the server and node3 over ssh (the `server`
# and `node3` aliases) and needs no sudo: the server user is in the docker group.
#
#   pwsh -File desktop\scripts\rotate-llamacpp-keys.ps1 -Key household -DryRun   # checks only, changes nothing
#   pwsh -File desktop\scripts\rotate-llamacpp-keys.ps1 -Key household           # Open WebUI's key alone
#   pwsh -File desktop\scripts\rotate-llamacpp-keys.ps1 -Key both                # fleet and household
#
# fleet:     a new key on the desktop (~\.config\opencode\.secrets\llamacpp-api-key), copied to node3's same file, and
#            node3's HomeLab-llamacpp task restarted; then the first key line of the server's ~/.config/llamacpp/api-key.
# household: a new key made on the server (openssl), in the second key line and in LLAMACPP_HOUSEHOLD_KEY of
#            server/docker/.env. Open WebUI's stored connection key is set through its admin API.
# Then llamacpp-server is recreated, and household-openwebui if its key changed, and every key is proved: /props
# answers 401 without a key and 200 with the new one, and Open WebUI lists the models through its connection.
#
# No key is printed or put on a command line: the fleet key reaches the server inside the script ssh reads from stdin.
# The old files are kept as *.old until every check passes, then removed. On a failure they stay; the doc says how to
# put them back. Restart any running OpenCode afterwards: it reads the key file at start.
param(
    [Parameter(Mandatory)][ValidateSet("fleet", "household", "both")][string]$Key,
    [switch]$DryRun,
    [string]$Server = "server",
    [string]$Node3 = "node3"
)
$ErrorActionPreference = "Stop"
$fleet = $Key -in "fleet", "both"
$household = $Key -in "household", "both"
$desktopKey = Join-Path $HOME ".config\opencode\.secrets\llamacpp-api-key"
function Fail($msg) { Write-Host "ERROR: $msg" -ForegroundColor Red; exit 1 }
function Step($msg) { Write-Host "[rotate] $msg" -ForegroundColor Cyan }
function Invoke-Remote($target, $command, $stdin) {
    $ErrorActionPreference = "Continue"   # ssh's stderr is output here, not a terminating error
    $out = if ($null -ne $stdin) { $stdin | ssh -o BatchMode=yes -o ConnectTimeout=8 $target $command 2>&1 } else { ssh -o BatchMode=yes -o ConnectTimeout=8 $target $command 2>&1 }
    $out | ForEach-Object { "  $_" } | Write-Host
    return $LASTEXITCODE
}
function Get-HostIp($target) { (ssh -G $target 2>$null | Select-String '^hostname ').Line.Split(' ')[1] }
function Test-Engine($name, $ip, $headers) {
    $bare = try { Invoke-WebRequest "http://${ip}:8090/props" -TimeoutSec 10 -SkipHttpErrorCheck } catch { $null }
    $ours = try { Invoke-WebRequest "http://${ip}:8090/props" -TimeoutSec 10 -SkipHttpErrorCheck -Headers $headers } catch { $null }
    $ok = $bare -and $bare.StatusCode -eq 401 -and $ours -and $ours.StatusCode -eq 200
    $line = "$name ($ip): without a key $($bare.StatusCode), with the new fleet key $($ours.StatusCode)"
    if ($ok) { Write-Host "  [OK] $line" -ForegroundColor Green } else { Write-Host "  [FAIL] $line" -ForegroundColor Red }
    return $ok
}

# The server half: one bash script, read by `bash -s` from stdin. __FLEET__ is the new fleet key or empty.
$serverScript = @'
set -euo pipefail
umask 077
newfleet='__FLEET__'; rothh=__HOUSEHOLD__; dry=__DRY__
f=~/.config/llamacpp/api-key; envf=~/HomeLab/server/docker/.env; owk=~/.config/household/openwebui-api-key
cd ~/HomeLab
mapfile -t keys < <(grep -v '^#' "$f" | grep -v '^[[:space:]]*$')
[ "${#keys[@]}" -eq 2 ] || { echo "ERROR: $f should hold 2 key lines (fleet, household), it holds ${#keys[@]}"; exit 1; }
[ "$(grep -c '^LLAMACPP_HOUSEHOLD_KEY=' "$envf")" -eq 1 ] || { echo "ERROR: $envf should have one LLAMACPP_HOUSEHOLD_KEY line"; exit 1; }
[ -s "$owk" ] || { echo "ERROR: $owk is missing (Open WebUI's admin API key)"; exit 1; }
[ "$(docker inspect -f '{{.State.Health.Status}}' llamacpp-server)" = healthy ] || { echo "ERROR: llamacpp-server is not healthy before the change"; exit 1; }
echo "server: key file has 2 keys, .env has the household line, Open WebUI key present, llamacpp-server healthy"
[ "$dry" = 1 ] && exit 0
fleet=${keys[0]}; hh=${keys[1]}
[ -n "$newfleet" ] && fleet=$newfleet
[ "$rothh" = 1 ] && hh=$(openssl rand -hex 32)
for k in "$fleet" "$hh"; do [[ $k =~ ^[0-9a-f]{64}$ ]] || { echo "ERROR: a key is not 64 hex characters; nothing was written"; exit 1; }; done
cp -p "$f" "$f.old"; cp -p "$envf" "$envf.old"
{ echo "# fleet"; echo "$fleet"; echo; echo "# household"; echo "$hh"; } > "$f"
HH="$hh" awk '/^LLAMACPP_HOUSEHOLD_KEY=/ { print "LLAMACPP_HOUSEHOLD_KEY=" ENVIRON["HH"]; next } { print }' "$envf.old" > "$envf"
echo "server: key file and .env written (old copies: *.old)"
docker compose -f server/docker/docker-compose.llamacpp.yml up -d --force-recreate >/dev/null 2>&1
for _ in $(seq 60); do [ "$(docker inspect -f '{{.State.Health.Status}}' llamacpp-server)" = healthy ] && break; sleep 5; done
[ "$(docker inspect -f '{{.State.Health.Status}}' llamacpp-server)" = healthy ] || { echo "ERROR: llamacpp-server did not come back healthy"; exit 1; }
code=$(curl -s -o /dev/null -w '%{http_code}' -H @<(printf 'Authorization: Bearer %s\n' "$hh") http://localhost:8090/v1/models)
[ "$code" = 200 ] || { echo "ERROR: the new household key got $code from llama-server"; exit 1; }
echo "server: llamacpp-server healthy (401 without a key), the household key gets 200"
if [ "$rothh" = 1 ]; then
  docker compose -p household -f server/docker/docker-compose.household.yml up -d >/dev/null 2>&1
  for _ in $(seq 60); do curl -fs -o /dev/null http://localhost:3000/health && break; sleep 5; done
  HH="$hh" python3 - "$owk" <<'PY'
import json, os, sys, urllib.request
tok = open(sys.argv[1]).read().strip()
def call(path, body=None):
    req = urllib.request.Request("http://localhost:3000" + path, headers={"Authorization": "Bearer " + tok, "Content-Type": "application/json"},
                                 data=None if body is None else json.dumps(body).encode())
    return json.load(urllib.request.urlopen(req, timeout=60))
c = call("/openai/config")
urls = c["OPENAI_API_BASE_URLS"]
idx = [i for i, u in enumerate(urls) if ":8090" in u]
if len(idx) != 1:
    sys.exit("ERROR: expected one Open WebUI connection on :8090, found %d" % len(idx))
keys = (c.get("OPENAI_API_KEYS") or []) + [""] * len(urls)
keys = keys[:len(urls)]
keys[idx[0]] = os.environ["HH"].strip()
c["OPENAI_API_KEYS"] = keys
call("/openai/config/update", c)
n = len(call("/openai/models/%d" % idx[0]).get("data", []))
if not n:
    sys.exit("ERROR: Open WebUI lists no models through its connection with the new key")
print("server: Open WebUI connection key set; it lists %d models through it" % n)
PY
fi
# PowerShell ends what it pipes to ssh with CRLF: this comment line takes the stray CR.
'@
$serverScript = ($serverScript -replace "`r", "").Replace("__HOUSEHOLD__", [string][int]$household).Replace("__DRY__", "1").Replace("__FLEET__", "")

Step "Checking before any change"
if ($fleet) {
    if (-not (Test-Path -LiteralPath $desktopKey -PathType Leaf)) { Fail "$desktopKey is missing" }
    if ((Invoke-Remote $Node3 'pwsh -NoProfile -Command "if ((Get-ScheduledTask -TaskName HomeLab-llamacpp).State -ne ''Running'') { exit 1 }; ''node3: HomeLab-llamacpp is running''"') -ne 0) { Fail "node3's HomeLab-llamacpp task is not running (or node3 is unreachable)" }
}
if ((Invoke-Remote $Server "bash -s" $serverScript) -ne 0) { Fail "the server check failed; nothing was changed" }
if ($DryRun) { Step "Dry run: every check passed, nothing was changed."; exit 0 }

$newFleet = ""
if ($fleet) {
    Step "New fleet key: desktop, then node3"
    $newFleet = [Convert]::ToHexString([Security.Cryptography.RandomNumberGenerator]::GetBytes(32)).ToLower()
    Copy-Item -LiteralPath $desktopKey -Destination "$desktopKey.old" -Force
    Set-Content -LiteralPath $desktopKey -Value $newFleet -NoNewline
    if ((Invoke-Remote $Node3 'pwsh -NoProfile -Command "$f = Join-Path $HOME ''.config\opencode\.secrets\llamacpp-api-key''; Copy-Item -LiteralPath $f -Destination ($f + ''.old'') -Force"') -ne 0) { Fail "could not back up node3's key file" }
    scp -q -o BatchMode=yes $desktopKey "${Node3}:.config/opencode/.secrets/llamacpp-api-key"
    if ($LASTEXITCODE -ne 0) { Fail "scp of the fleet key to node3 failed" }
    if ((Invoke-Remote $Node3 'pwsh -NoProfile -Command "Stop-ScheduledTask -TaskName HomeLab-llamacpp; Get-Process llama-server -ErrorAction SilentlyContinue | Stop-Process -Force; Start-ScheduledTask -TaskName HomeLab-llamacpp; ''node3: llama-server restarted''"') -ne 0) { Fail "restarting node3's llama-server failed" }
}

Step "Server: key file, .env, containers$(if ($household) { ', Open WebUI' })"
$serverScript = $serverScript.Replace("dry=1", "dry=0").Replace("newfleet=''", "newfleet='$newFleet'")
if ((Invoke-Remote $Server "bash -s" $serverScript) -ne 0) { Fail "the server step failed; the *.old copies are kept (docs/engine-api-keys.md -> Rotating a key -> Undo)" }

Step "Proving the fleet key from the desktop"
$headers = @{ Authorization = "Bearer " + (Get-Content -LiteralPath $desktopKey -Raw).Trim() }
$ok = Test-Engine "server" (Get-HostIp $Server) $headers
if ($fleet) {
    $n3 = Get-HostIp $Node3
    foreach ($i in 1..30) {
        try { if ((Invoke-WebRequest "http://${n3}:8090/health" -TimeoutSec 5 -SkipHttpErrorCheck).StatusCode -eq 200) { break } } catch { }
        Start-Sleep 2
    }
    $ok = (Test-Engine "node3" $n3 $headers) -and $ok
}
if (-not $ok) { Fail "a check failed; the *.old copies are kept (docs/engine-api-keys.md -> Rotating a key -> Undo)" }

Step "Every check passed: removing the old copies"
if ($fleet) {
    Remove-Item -LiteralPath "$desktopKey.old" -Force
    $null = Invoke-Remote $Node3 'pwsh -NoProfile -Command "Remove-Item -LiteralPath (Join-Path $HOME ''.config\opencode\.secrets\llamacpp-api-key.old'') -Force"'
}
$null = Invoke-Remote $Server 'rm -f ~/.config/llamacpp/api-key.old ~/HomeLab/server/docker/.env.old'
Step "Done. Restart any running OpenCode$(if ($fleet) { ' on the desktop and node3' }) so it reads the new key."
