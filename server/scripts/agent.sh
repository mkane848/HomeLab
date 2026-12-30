#!/usr/bin/env bash
# agent.sh - one project's coding agent in a container, on any of the three machines (docs/agent-containers.md).
#
#   agent.sh build                    build the images (dev-base:1 and attempt:1 too, if missing)
#   agent.sh up <project> <repo-url>  create or start it; clones the public repo on the first start
#   agent.sh attach <project>         open its OpenCode (from elsewhere: ssh -t server HomeLab/server/scripts/agent.sh attach <project>)
#   agent.sh stop <project>           stop it; the checkout and the sessions stay in their volumes
#   agent.sh remove <project>         remove its containers, not its volumes: after `build`, the next `up` has changed settings
#   agent.sh status                   every agent container, on all three machines
#   agent.sh claude <command> ...     the same commands for the Claude Code workspace; attach opens its terminal
#   agent.sh --on <machine> ...       any of these on server, desktop or node3, through Docker over ssh. Without it: here
#
# Nothing here deletes a volume. The engine key comes from llamacpp-auth.sh and the OpenCode password is random; both
# reach the container through the environment, never a command line. Only one agent runs on a machine
# at a time: two were not measured. On the desktop, run it in Git Bash.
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
if [ "${1:-}" = --on ]; then
  on="${2:-}"; [[ "$on" =~ ^(server|desktop|node3)$ ]] || die "--on takes one of: ${machines[*]}"
  machines=("$on"); shift 2
fi
use "$on"
# The server's limits are the ones of the 2026-12-28 test, which cost qwen3.6 2 to 4%. The others are not measured.
if [ "$on" = server ]; then AGENT_CPUS=2 AGENT_MEMORY=4g; else AGENT_CPUS=4 AGENT_MEMORY=6g; fi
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
compose() {
  [ $kind = agent ] || files+=(-f "$repo/server/docker/agent/docker-compose.claude.yml")
  "$D" compose "${files[@]}" "$@"
}
usage() { sed -n '4,12p' "$0" >&2; exit 2; }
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
name() { [[ "${1:-}" =~ ^[a-z0-9][a-z0-9-]{0,30}$ ]] || die "a project name is lower-case letters, digits and dashes"; }

case "${1:-}" in
  build)
    "$D" image inspect dev-base:1 >/dev/null 2>&1 || "$D" build -t dev-base:1 -f "$repo/dev/docker/dev.dockerfile" "$repo/dev/docker"
    "$D" image inspect attempt:1 >/dev/null 2>&1 || "$D" build -t attempt:1 -f "$repo/desktop/docker/attempt/attempt.dockerfile" "$repo/desktop/docker/attempt"
    export AGENT_PROJECT=build AGENT_REPO=- LLAMACPP_API_KEY=- OPENCODE_PASSWORD=- AGENT_SSH_KEYS=- ENGINE_SERVER=- ENGINE_NODE3=-
    "$D" compose "${files[@]}" build
    [ $kind = agent ] || compose build ;;   # on top of agent:1 and agent-proxy:1, just built
  up)
    name "${2:-}"; [[ "${3:-}" =~ ^https://github\.com/[A-Za-z0-9._-]+/[A-Za-z0-9._-]+$ ]] || die "the repo is https://github.com/<owner>/<name>"
    [ "$on" = server ] || wsl_is_safe || die "WSL on $on is $wsl; an agent needs 3.0.3 or later: run 'wsl --update' there"
    other="$("$D" ps --filter label=homelab.agent --format '{{.Names}}' | grep -vx "$kind-$2" || true)"
    [ -z "$other" ] || die "$other is running; stop it first (one agent at a time on a machine)"
    if ! "$D" container inspect "$kind-$2" >/dev/null 2>&1; then
      if [ $kind = claude ]; then   # no engine and no key for one
        # Who may ssh into the workspace: from the server, whoever may ssh to it as this user; from the desktop, its own keys.
        if [ "$me" = server ]; then keys=(~/.ssh/authorized_keys); else keys=(~/.ssh/*.pub); fi
        AGENT_SSH_KEYS="$(cat "${keys[@]}" 2>/dev/null)" || true
        [ -n "$AGENT_SSH_KEYS" ] || die "no public key in ${keys[*]} to let the desktop in"
        export AGENT_SSH_KEYS; LLAMACPP_API_KEY=unused ENGINE_SERVER=unused ENGINE_NODE3=unused
      else
        # The desktop keeps the fleet key where OpenCode reads it (docs/engine-api-keys.md).
        [ "$me" = server ] || export LLAMACPP_API_KEY_FILE="${LLAMACPP_API_KEY_FILE:-$HOME/.config/opencode/.secrets/llamacpp-api-key}"
        # shellcheck source=server/scripts/llamacpp-auth.sh
        . "$here/llamacpp-auth.sh"
        LLAMACPP_API_KEY="$(llamacpp_api_key)"
        ENGINE_SERVER="$(engine server)"; ENGINE_NODE3="$(engine node3)"
      fi
      export LLAMACPP_API_KEY ENGINE_SERVER ENGINE_NODE3
      AGENT_PROJECT="$2" AGENT_REPO="$3" OPENCODE_PASSWORD="$(openssl rand -hex 24)" compose up --no-start --no-build
    fi
    # Every start is checked, before anything runs.
    isolated "$2" || { "$D" stop "$kind-$2" "$kind-$2-proxy" >/dev/null || true; die "agent-net is not isolated ($net); not started"; }
    "$D" start "$kind-$2-proxy" "$kind-$2"
    for _ in $(seq 60); do
      s="$("$D" inspect -f '{{.RestartCount}} {{.State.Health.Status}}' "$kind-$2")"
      case "$s" in
        "0 healthy") echo "$kind-$2 is ready"; behind "$kind-$2"; exit 0 ;;
        "0 "*) sleep 2 ;;
        *) "$D" logs --tail 5 "$kind-$2" >&2; "$D" stop "$kind-$2" "$kind-$2-proxy" >/dev/null; die "$kind-$2 failed to start; stopped" ;;
      esac
    done
    die "$kind-$2 is still starting after 2 minutes (a large clone?): see docker logs $kind-$2" ;;
  attach)
    name "${2:-}"; id="$(openssl rand -hex 8)"
    [ $kind = claude ] || behind "$kind-$2" >/dev/null   # refreshes the note OpenCode reads; Claude has its own hook
    exec {hold}> >(guard "$2" "$id")   # only this script holds the pipe, so it closes when the script ends or is killed
    client=(opencode --server http://127.0.0.1:4096)
    [ $kind = agent ] || client=(tmux new-session -A -s claude -c /work claude)
    "$D" exec -it -e "AGENT_ATTACH=$id" "$kind-$2" "${client[@]}" {hold}>&- ;;
  stop)   name "${2:-}"; "$D" stop "$kind-$2" "$kind-$2-proxy" ;;
  remove) name "${2:-}"; "$D" rm -f "$kind-$2" "$kind-$2-proxy" ;;
  status)
    for m in "${machines[@]}"; do   # a machine that is off or has no Docker doesn't hide the others
      use "$m"
      if out="$(timeout 20 "$D" ps -a --filter label=homelab.agent --format '{{.Names}}: {{.Status}}' </dev/null 2>&1)"; then
        out="$(grep -E '^(agent|claude)-' <<<"$out")" || out="no workspaces"   # not ssh's own messages
      elif [[ "$out" = *"not recognized"* || "$out" = *"command not found"* ]]; then out="no Docker there"
      else out="no answer from its Docker: $(tail -n 1 <<<"${out:-timed out}")"; fi
      echo "$m"
      while IFS= read -r line; do
        echo "  $line"; [[ "$line" != *": Up "* ]] || behind "${line%%:*}" | sed 's/^/    /'
      done <<<"$out"
    done ;;
  *) usage ;;
esac
