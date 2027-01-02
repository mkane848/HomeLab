#!/usr/bin/env bash
# agent.sh - one project's coding agent in a container, on any of the three machines (docs/agent-containers.md).
#
#   agent.sh [<project> [<repo-url>]] open its OpenCode wherever its workspace is; makes one on the server if it has none.
#                                     With no project: the GitHub repo of the folder it is run in
#   agent.sh build                    build the images (dev-base:1 and attempt:1 too, if missing)
#   agent.sh up <project> <repo-url>  create or start it; clones the public repo on the first start
#   agent.sh attach <project>         open its OpenCode (from elsewhere: ssh -t server HomeLab/server/scripts/agent.sh attach <project>)
#   agent.sh key <project>            give it a GitHub key you made for its repo; it asks for the key (docs, "How work comes out")
#   agent.sh copy <project> <path>    copy what git leaves out (a data folder) from this folder into its checkout; never a .env
#   agent.sh stop <project>           stop it; the checkout and the sessions stay in their volumes
#   agent.sh remove <project>         remove its containers, not its volumes: after `build`, the next `up` has changed settings
#   agent.sh status                   every agent container, on all three machines
#   agent.sh claude ...               the same for the Claude Code workspace; attach opens its terminal
#   agent.sh claude --model ...       when this makes a workspace, let its scripts use the fleet's models too
#   agent.sh claude phone <project>   start its sessions from your phone: sign in once in the window this opens, then close it.
#                                     `off` after the project turns that off
#   agent.sh claude ssh <project>     print the entry that lets the Claude app on the desktop open it
#   agent.sh ... --on <machine>       any of these on server, desktop or node3, through Docker over ssh. Without it: here
#
# Nothing here deletes a volume. The engine key comes from llamacpp-auth.sh and the OpenCode password is random; both
# reach the container through the environment, never a command line. Two workspaces may run at once on the server and one on
# another machine, both kinds together. On the desktop: `agent` in PowerShell (desktop/scripts/agent.ps1), or Git Bash.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; repo="$(cd "$here/../.." && pwd)"
D="${DOCKER:-docker}"
# Git Bash would turn a container's /work into C:/Program Files/Git/work, and docker.exe can't read /m/Projects.
export MSYS_NO_PATHCONV=1
if command -v cygpath >/dev/null; then repo="$(cygpath -m "$repo")"; fi
die() { echo "agent.sh: $*" >&2; exit 1; }
if [ "$(uname -s)" = Linux ] && [ -z "${WSL_DISTRO_NAME:-}" ]; then me=server; else me=desktop; fi
me="${AGENT_HERE:-$me}"; on="$me"; machines=(server desktop node3)
use() { if [ "$1" = "$me" ]; then unset DOCKER_HOST; else export DOCKER_HOST="ssh://$1"; fi; }
args=(); model=""
while [ $# -gt 0 ]; do
  if [ "$1" = --model ]; then model=1; shift; continue; fi
  if [ "$1" != --on ]; then args+=("$1"); shift; continue; fi
  on="${2:-}"; [[ "$on" =~ ^(server|desktop|node3)$ ]] || die "--on takes one of: server desktop node3"
  machines=("$on"); shift 2
done
set -- "${args[@]}"
use "$on"
# The server's limits, and two at once there, are the ones of the 2026-12-28 and 2027-01-02 tests: two busy ones cost
# qwen3.6 6 to 8%. The others are not measured, and their Docker has too little memory for two at 6 GB.
if [ "$on" = server ]; then AGENT_CPUS=2 AGENT_MEMORY=4g most=2; else AGENT_CPUS=4 AGENT_MEMORY=6g most=1; fi
export AGENT_CPUS AGENT_MEMORY
# A model engine's address for the proxy: this Docker's own host, or the machine's HostName in ~/.ssh/config.
engine() {
  local ip=host-gateway
  if [ "$1" != "$on" ]; then
    ip="$(ssh -G "$1" 2>/dev/null | tr -d '\r' | awk '$1 == "hostname" {print $2}')"
    if ! [[ "$ip" =~ ^[0-9]+(\.[0-9]+){3}$ ]]; then
      echo "agent.sh: no address for $1 in ~/.ssh/config; its models won't answer in this workspace" >&2; ip=127.0.0.1
    fi
  fi
  echo "$ip"
}
# Before WSL 3.0.3 a container on Docker Desktop can reach the PC's own services and files (CVE-2026-112917).
wsl_is_safe() {
  wsl="$(if [ "$on" = "$me" ]; then wsl.exe --version; else ssh "$on" wsl --version; fi </dev/null 2>/dev/null |
    tr -d '\0\r' | LC_ALL=C sed -nE '1s/^[^0-9]*([0-9]+(\.[0-9]+)+).*/\1/p')" || true   # UTF-16; its first line is WSL's version
  wsl="${wsl:-of an unknown version}"
  [[ "$wsl" = [0-9]* ]] && [ "$(printf '%s\n' 3.0.3 "$wsl" | sort -V | head -n 1)" = 3.0.3 ]
}
kind=agent; files=(-f "$repo/server/docker/agent/docker-compose.yml")
if [ "${1:-}" = claude ]; then kind=claude; shift; fi
[ $kind = claude ] || [ -z "$model" ] || die "--model is for a Claude workspace; OpenCode has the models already"
compose() {
  [ $kind = agent ] || files+=(-f "$repo/server/docker/agent/docker-compose.claude.yml")
  "$D" compose "${files[@]}" "$@"
}
usage() { sed -n '4,19p' "$0" >&2; exit 2; }
# Without isolated mode the agent reaches its host's own ports. Docker 29 prints a missing gateway as "invalid IP"
# (Go's text for an empty address). Anything else is refused, an older Docker that ignored the mode included.
isolated() {
  local f='{{.Internal}} {{index .Options "com.docker.network.bridge.gateway_mode_ipv4"}} {{.EnableIPv6}} [{{range .IPAM.Config}}{{.Gateway}}{{end}}]'
  net="$("$D" network inspect -f "$f" "$kind-$1_agent-net")" || net="no network"
  [ "$net" = "true isolated false []" ] || [ "$net" = "true isolated false [invalid IP]" ]
}
# Docker leaves an exec'd process running when its terminal goes away, and closing a window on Windows ends this script
# before it can tidy up. So each terminal holds a second connection open, to a guard in the container. When that ends, for
# whatever reason, the guard ends this terminal's client by its mark. Other terminals, the server that does the agent's
# work and Claude's tmux sessions don't carry the mark.
guard() {
  "$D" exec -i "$kind-$1" bash -c 'cat >/dev/null; sleep 1   # a client that is only starting has no mark yet
    mine() { grep -lzx "AGENT_ATTACH=$1" /proc/[0-9]*/environ | cut -d/ -f3; }
    p="$(mine "$1")"; [ -z "$p" ] || { kill $p; sleep 2; kill -9 $(mine "$1"); }' bash "$2" >/dev/null 2>&1
}
# Whether a workspace's checkout is behind main (agent-behind.sh). One made before that script says nothing:
# Docker's own error for that comes on the same stream.
behind() { timeout 30 "$D" exec "$1" agent-behind </dev/null 2>/dev/null | grep -E '^(This checkout|GitHub) ' || true; }
no_docker() { [[ "$out" = *"not recognized"* || "$out" = *"command not found"* ]]; }   # what ssh brings back from such a machine
# Where a project's workspace is: a running one first, then the first in the machines' order. All are asked at once.
find_it() {
  local all m s line f='{{.State.Running}} {{range .Config.Env}}{{$v := split . "="}}{{if eq (index $v 0) "AGENT_REPO"}}{{index $v 1}}{{end}}{{end}}'
  all="$(for m in "${machines[@]}"; do (
    use "$m"; out="$(timeout 15 "$D" container inspect -f "$f" "$kind-$1" </dev/null 2>&1)" || [[ "$out" = *"o such container"* ]] || no_docker || out=silent
    echo "$m $(tail -n 1 <<<"$out")") & done; wait)"   # the last line: ssh may put its own messages first
  at="" its_repo="" copies="" silent=""
  for s in true false silent; do for m in "${machines[@]}"; do
    line="$(grep "^$m $s" <<<"$all")" || continue
    if [ $s = silent ]; then silent+=" $m"; elif [ -n "$at" ]; then copies+=" $m"; else at="$m" its_repo="${line##* }"; fi
  done; done
}
public_repo() { [[ "$1" =~ ^https://github\.com/[A-Za-z0-9._-]+/[A-Za-z0-9._-]+$ ]] || die "the repo is https://github.com/<owner>/<name>"; }
# The owner's GitHub token for one repo goes from the terminal into the workspace's volume: it is on no command line, in no
# environment and in no file outside. A key that can push is taken only if GitHub makes everyone, the owner included, use a
# pull request for the repo's main: GitHub's answers are read here, with the key itself. $1 is the container, $2 its repo.
# On Windows curl is a Windows program and gets its options as they stand (MSYS_NO_PATHCONV), so never a path like /dev/null.
github() { printf 'user = "x-access-token:%s"\n' "$token" | curl -sS -m 20 -K - "$@"; }
take_key() {
  local token refs main rules id answer may=read api="https://api.github.com/repos/${2#https://github.com/}"
  [ ! -t 0 ] || printf 'Paste the GitHub key for %s, then Enter (it stays hidden): ' "$2" >&2
  IFS= read -rs token || true; token="${token//[[:space:][:cntrl:]]}"; echo >&2   # Ctrl+V alone arrives as a control character
  [ -n "$token" ] || die "nothing was pasted. In this terminal pasting may be Ctrl+Shift+V or a right-click; nothing was saved"
  [[ "$token" =~ ^github_pat_[A-Za-z0-9_]+$ ]] || die "what was pasted is not a whole fine-grained token (github_pat_...); nothing was saved"
  refs="$(github -f "$2.git/info/refs?service=git-upload-pack" | tr -d '\0')" || die "GitHub doesn't show $2 with that key; nothing was saved"
  main="$(grep -aom1 'symref=HEAD:refs/heads/[^ ]*' <<<"$refs")" || die "$2 has no default branch; nothing was saved"
  answer="$(github -w ' %{http_code}' "$2.git/info/refs?service=git-receive-pack" | tr -d '\0')" || true
  case "${answer##* }" in   # the status, after the page itself
    200) may=push ;;
    401|403|404) ;;
    *) die "GitHub didn't say whether that key can push; nothing was saved" ;;
  esac
  if [ $may = push ]; then
    main="${main#*refs/heads/}"
    rules="$(github -f "$api/rules/branches/$main" | tr -d ' \n')" || rules=""   # a private repo on GitHub Free has none
    for id in deletion non_fast_forward pull_request; do
      [[ "$rules" = *"\"type\":\"$id\""* ]] || die "$main of $2 has no \"$id\" rule, so this key could change it directly. Add the rule, or make the key read-only (Contents: Read-only); nothing was saved"
    done
    for id in $(grep -o '"ruleset_id":[0-9]*' <<<"$rules" | sort -u | cut -d: -f2); do
      grep -qE '"current_user_can_bypass":"(never|pull_requests_only)"' <<<"$(github -f "$api/rulesets/$id" | tr -d ' \n')" ||
        die "ruleset $id of $2 may let you, and so this key, skip its rules: empty its bypass list; nothing was saved"
    done
  fi
  # In the workspace's own image, so one from before keys says so. It has no network and needs none.
  printf '%s\n%s\n' "$token" $may | "$D" run --rm -i --network none --read-only --volumes-from "$1" --entrypoint bash \
    "$("$D" container inspect -f '{{.Image}}' "$1")" -c 'agent-key set && { [ ! -e .git/agent-ready ] || agent-key remote; }' ||
    die "$1 did not take the key. If it is from before keys, run build, remove and up, then this again"
  [ $may = push ] && echo "$1 can push branches to $2, and not to $main" || echo "$1 can read $2. That key can't push, so its work leaves by hand"
}
name() { [[ "${1:-}" =~ ^[a-z0-9][a-z0-9-]{0,30}$ ]] || die "a project name is lower-case letters, digits and dashes"; }

case "${1:-}" in
  -h|--help|help) usage ;;
  build)
    "$D" image inspect dev-base:1 >/dev/null 2>&1 || "$D" build -t dev-base:1 -f "$repo/dev/docker/dev.dockerfile" "$repo/dev/docker"
    "$D" image inspect attempt:1 >/dev/null 2>&1 || "$D" build -t attempt:1 -f "$repo/desktop/docker/attempt/attempt.dockerfile" "$repo/desktop/docker/attempt"
    export AGENT_PROJECT=build AGENT_REPO=- LLAMACPP_API_KEY=- OPENCODE_PASSWORD=- AGENT_SSH_KEYS=- ENGINE_SERVER=- ENGINE_NODE3=-
    "$D" compose "${files[@]}" build
    [ $kind = agent ] || compose build ;;   # on top of agent:1 and agent-proxy:1, just built
  up)
    name "${2:-}"; [ $# -lt 3 ] || public_repo "$3"
    [ "$on" = server ] || wsl_is_safe || die "WSL on $on is $wsl; an agent needs 3.0.3 or later: run 'wsl --update' there"
    running="$("$D" ps --filter label=homelab.agent --format '{{.Names}}')" || die "Docker on $on doesn't say what runs there; not started"
    mapfile -t others < <(grep -vx "$kind-$2" <<<"$running" | grep .)
    [ ${#others[@]} -lt $most ] ||
      die "already running on $on: ${others[*]} (at most $most at once there). Stop one first, or add --on <another machine>"
    if ! "$D" container inspect "$kind-$2" >/dev/null 2>&1; then
      [ -n "${3:-}" ] || die "$2 has no workspace on $on yet, so it needs its repo's address"
      "$D" image inspect "${kind/claude/claude-agent}:1" >/dev/null 2>&1 || die "$on has no image for it yet: run 'agent $([ $kind = agent ] || echo "claude ")build --on $on' first"
      if [ $kind = claude ]; then
        # Who may ssh into the workspace: from the server, whoever may ssh to it as this user; from the desktop, its own keys.
        if [ "$me" = server ]; then keys=(~/.ssh/authorized_keys); else keys=(~/.ssh/*.pub); fi
        AGENT_SSH_KEYS="$(cat "${keys[@]}" 2>/dev/null)" || true
        [ -n "$AGENT_SSH_KEYS" ] || die "no public key in ${keys[*]} to let the desktop in"
        export AGENT_SSH_KEYS
      fi
      # A Claude workspace gets a model engine only when asked: no address for its proxy otherwise, and no key.
      export AGENT_MODEL_KEY=""
      if [ $kind = claude ] && [ -z "$model" ]; then LLAMACPP_API_KEY=unused ENGINE_SERVER=127.0.0.1 ENGINE_NODE3=127.0.0.1
      else
        # The desktop keeps the fleet key where OpenCode reads it (docs/engine-api-keys.md).
        [ "$me" = server ] || export LLAMACPP_API_KEY_FILE="${LLAMACPP_API_KEY_FILE:-$HOME/.config/opencode/.secrets/llamacpp-api-key}"
        # shellcheck source=server/scripts/llamacpp-auth.sh
        . "$here/llamacpp-auth.sh"
        LLAMACPP_API_KEY="$(llamacpp_api_key)"
        ENGINE_SERVER="$(engine server)"; ENGINE_NODE3="$(engine node3)"
        [ $kind = agent ] || AGENT_MODEL_KEY="$LLAMACPP_API_KEY"
      fi
      export LLAMACPP_API_KEY ENGINE_SERVER ENGINE_NODE3
      AGENT_PROJECT="$2" AGENT_REPO="$3" OPENCODE_PASSWORD="$(openssl rand -hex 24)" compose up --no-start --no-build
      # A private repo can't be cloned without its key.
      [ -z "${AGENT_ASK_KEY:-}" ] || (take_key "$kind-$2" "$3") || { "$D" rm -f "$kind-$2" "$kind-$2-proxy" >/dev/null; exit 1; }
    elif [ -n "$model" ] && ! grep -q 'LLAMACPP_API_KEY=[^] ]' <<<"$("$D" container inspect -f '{{println .Config.Env}}' "$kind-$2")"; then
      die "$kind-$2 was made without the models. Run 'agent claude remove $2' first: its files and sign-in stay"
    fi
    # Every start is checked, before anything runs.
    isolated "$2" || { "$D" stop "$kind-$2" "$kind-$2-proxy" >/dev/null || true; die "agent-net is not isolated ($net); not started"; }
    "$D" start "$kind-$2-proxy" "$kind-$2"
    for _ in $(seq 60); do
      s="$("$D" inspect -f '{{.RestartCount}} {{.State.Health.Status}}' "$kind-$2")"
      case "$s" in
        "0 healthy") echo "$kind-$2 is ready"; behind "$kind-$2"; exit 0 ;;
        "0 "*) sleep 2 ;;
        *)
          log="$("$D" logs --tail 5 "$kind-$2" 2>&1)" || true; "$D" stop "$kind-$2" "$kind-$2-proxy" >/dev/null
          [[ "$log" != *"could not read Username"* && "$log" != *"Authentication failed"* ]] ||
            die "GitHub wants a working key for this repo first; stopped. Run 'agent $([ $kind = agent ] || echo "claude ")key $2', then this again"
          echo "$log" >&2; die "$kind-$2 failed to start; stopped" ;;
      esac
    done
    die "$kind-$2 is still starting after 2 minutes (a large clone?): see docker logs $kind-$2" ;;
  attach|phone)
    name "${2:-}"
    if [ "$1" = phone ]; then
      [ $kind = claude ] || die "phone sessions are Claude's: agent claude phone $2"
      [[ "${3:-off}" = off ]] || die "after the project, only 'off'"
      find_it "$2"; [ -n "$at" ] || die "$2 has no Claude workspace${silent:+ (no answer from:$silent)}; make one first"
      use "$at"; [ -z "${3:-}" ] || exec "$D" exec "$kind-$2" agent-phone off
    fi
    id="$(openssl rand -hex 8)"
    [ $kind = claude ] || behind "$kind-$2" >/dev/null   # refreshes the note OpenCode reads; Claude has its own hook
    exec {hold}> >(guard "$2" "$id")   # only this script holds the pipe, so it closes when the script ends or is killed
    client=(opencode --server http://127.0.0.1:4096)
    [ $kind = agent ] || client=(tmux new-session -A -s claude -c /work claude)
    [ "$1" = attach ] || client=(tmux new-session -A -s phone agent-phone)
    "$D" exec -it -e "AGENT_ATTACH=$id" "$kind-$2" "${client[@]}" {hold}>&- ;;
  key)
    name "${2:-}"; find_it "$2"; [ -n "$at" ] || die "$2 has no workspace${silent:+ (no answer from:$silent)}; make one first"
    use "$at"; echo "$kind-$2 is on $at${copies:+; a copy on$copies needs its own key}"; take_key "$kind-$2" "$its_repo" ;;
  copy)
    name "${2:-}"; what="${3:-}"; what="${what%/}"
    [[ "$what" != /* && "$what" != *[:\\]* && "/$what/" != */../* && "/$what/" != */.git/* ]] && [ "${what:-.}" != . ] && [ -e "$what" ] ||
      die "name a file or folder inside this one, such as data"
    find_it "$2"; [ -n "$at" ] || die "$2 has no workspace${silent:+ (no answer from:$silent)}; make one first"
    use "$at"; echo "Copying $what ($(du -sh -- "$what" | cut -f1)) to $kind-$2 on $at. A file it already has stays as it is; .env files are left out"
    # Through the volumes, so it works on a stopped workspace too, as the workspace's own user.
    tar -cf - --exclude=.git --exclude=.env --exclude='.env.*' --exclude='*.env' -- "$what" | "$D" run --rm -i --network none --read-only \
      --volumes-from "$kind-$2" --entrypoint tar "$("$D" container inspect -f '{{.Image}}' "$kind-$2")" -C /work --skip-old-files -xf - ;;
  stop)   name "${2:-}"; "$D" stop "$kind-$2" "$kind-$2-proxy" ;;
  remove) name "${2:-}"; "$D" rm -f "$kind-$2" "$kind-$2-proxy" ;;
  status)
    for m in "${machines[@]}"; do   # a machine that is off or has no Docker doesn't hide the others
      use "$m"
      if out="$(timeout 20 "$D" ps -a --filter label=homelab.agent --format '{{.Names}}: {{.Status}}' </dev/null 2>&1)"; then
        out="$(grep -E '^(agent|claude)-' <<<"$out")" || out="no workspaces"   # not ssh's own messages
      elif no_docker; then out="no Docker there"
      else out="no answer from its Docker: $(tail -n 1 <<<"${out:-timed out}")"; fi
      echo "$m"
      while IFS= read -r line; do
        echo "  $line"; [[ "$line" != *": Up "* ]] || behind "${line%%:*}" | sed 's/^/    /'
      done <<<"$out"
    done ;;
  ssh)   # for ~/.ssh/config on the desktop, where the Claude app reads it
    [ $kind = claude ] || die "only a Claude workspace takes ssh: claude ssh <project>"
    name "${2:-}"; find_it "$2"; at="${at:-${machines[0]}}"; via="ssh $at "; key="$(ssh -G "$at" 2>/dev/null | tr -d '\r' | sed -n 's/^identityfile //p')"
    [ "$at" != desktop ] || via="" key=""
    printf 'Host claude-%s\n  User attempt\n  ProxyCommand %sdocker exec -i claude-%s /usr/sbin/sshd -i\n  ConnectTimeout 120\n' "$2" "$via" "$2"
    [ -z "$key" ] || [ "$(wc -l <<<"$key")" != 1 ] || echo "  IdentityFile $key" ;;   # several are ssh's defaults
  *)
    p="${1:-}"; url="${2:-}"; folder=""
    if [ -z "$p" ]; then
      url="$(git config --get remote.origin.url)" || die "name a project, or run this in its folder (--help lists the commands)"; folder=1
    fi
    # Either form of GitHub address, without a sign-in that may be in it.
    url="$(sed -E 's#/+$##; s#\.git$##; s#^(ssh://)?([^@/]*@|https://([^@/]*@)?)github\.com[:/]#https://github.com/#' <<<"$url")"
    if [ -z "$p" ]; then p="$(tr '[:upper:]' '[:lower:]' <<<"${url##*/}" | tr -cd 'a-z0-9')"; fi   # LFC-bot is lfcbot
    name "$p"; find_it "$p"
    if [ -z "$at" ]; then
      at="${machines[0]}"
      [[ "$silent " != *" $at "* ]] || die "no answer from Docker on $at. If it is off, add --on <another machine>"
      [ -n "$url" ] || die "$p has no workspace yet${silent:+ (no answer from:$silent)}. Run this in its folder, or add its GitHub address"
      public_repo "$url"
      GIT_TERMINAL_PROMPT=0 timeout 20 git -c credential.helper= ls-remote -q "$url" HEAD >/dev/null 2>&1 || {
        echo "GitHub doesn't show $url without a sign-in, so this needs a key for it (docs/agent-containers.md, \"How work comes out\")"
        export AGENT_ASK_KEY=1; }
      echo "Making a workspace for $url on $at${silent:+ (no answer from:$silent)}"
      if [ -n "$folder" ]; then
        n="$(git log --oneline --branches --not --remotes | wc -l)"; f="$(git status --porcelain | wc -l)"
        [ $((n + f)) = 0 ] || echo "Only in this folder, so not in the workspace: $((n)) commits and $((f)) changed files"
      fi
    else
      [ -z "$url" ] || [ "${url,,}" = "${its_repo,,}" ] || die "$kind-$p on $at is for $its_repo. Give this one another name: <name> $url"
      echo "$kind-$p is on $at${copies:+, with another copy on:$copies}${silent:+ (no answer from:$silent)}"
    fi
    self=(bash "${BASH_SOURCE[0]}" --on "$at"); [ $kind = agent ] || self+=(claude); [ -z "$model" ] || self+=(--model)
    "${self[@]}" up "$p" ${url:+"$url"}
    exec "${self[@]}" attach "$p" ;;
esac
