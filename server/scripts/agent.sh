#!/usr/bin/env bash
# agent.sh - one project's coding agent in a container on this server (docs/agent-containers.md).
#
#   agent.sh build                    build the images (dev-base:1 and attempt:1 too, if missing)
#   agent.sh up <project> <repo-url>  create or start it; clones the public repo on the first start
#   agent.sh attach <project>         open its OpenCode (from elsewhere: ssh -t server HomeLab/server/scripts/agent.sh attach <project>)
#   agent.sh stop <project>           stop it; the checkout and the sessions stay in their volumes
#   agent.sh remove <project>         remove its containers, not its volumes: the next `up` reads changed settings
#   agent.sh status                   every agent container
#
# Nothing here deletes a volume. The engine key comes from llamacpp-auth.sh and the OpenCode password is random; both
# reach the container through the environment, never a command line. Only one agent runs at a time: two were not measured.
set -euo pipefail
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; repo="$(cd "$here/../.." && pwd)"
D="${DOCKER:-docker}"
compose() { "$D" compose -f "$repo/server/docker/agent/docker-compose.yml" "$@"; }
die() { echo "agent.sh: $*" >&2; exit 1; }
usage() { sed -n '4,9p' "$0" >&2; exit 2; }
# Without isolated mode the agent reaches this server's own ports. Docker 29 prints a missing gateway as "invalid IP"
# (Go's text for an empty address). Anything else is refused, an older Docker that ignored the mode included.
isolated() {
  local f='{{.Internal}} {{index .Options "com.docker.network.bridge.gateway_mode_ipv4"}} {{.EnableIPv6}} [{{range .IPAM.Config}}{{.Gateway}}{{end}}]'
  net="$("$D" network inspect -f "$f" "agent-$1_agent-net")" || net="no network"
  [ "$net" = "true isolated false []" ] || [ "$net" = "true isolated false [invalid IP]" ]
}
# Docker leaves an exec'd process running when its terminal goes away, so end this terminal's OpenCode by its mark.
# Other terminals and the server, which does the agent's work, don't carry the mark.
detach() {
  trap '' HUP INT TERM
  "$D" exec "agent-$1" bash -c 'p="$(grep -lzx "AGENT_ATTACH=$1" /proc/[0-9]*/environ | cut -d/ -f3)"
    [ -z "$p" ] || { kill $p; sleep 2; kill -9 $p; }' bash "$2" </dev/null >/dev/null 2>&1 || true
}
name() { [[ "${1:-}" =~ ^[a-z0-9][a-z0-9-]{0,30}$ ]] || die "a project name is lower-case letters, digits and dashes"; }

case "${1:-}" in
  build)
    "$D" image inspect dev-base:1 >/dev/null 2>&1 || "$D" build -t dev-base:1 -f "$repo/dev/docker/dev.dockerfile" "$repo/dev/docker"
    "$D" image inspect attempt:1 >/dev/null 2>&1 || "$D" build -t attempt:1 -f "$repo/desktop/docker/attempt/attempt.dockerfile" "$repo/desktop/docker/attempt"
    AGENT_PROJECT=build AGENT_REPO=- LLAMACPP_API_KEY=- OPENCODE_PASSWORD=- compose build ;;
  up)
    name "${2:-}"; [[ "${3:-}" =~ ^https://github\.com/[A-Za-z0-9._-]+/[A-Za-z0-9._-]+$ ]] || die "the repo is https://github.com/<owner>/<name>"
    other="$("$D" ps --filter label=homelab.agent --format '{{.Names}}' | grep -vx "agent-$2" || true)"
    [ -z "$other" ] || die "$other is running; stop it first (one agent at a time)"
    if ! "$D" container inspect "agent-$2" >/dev/null 2>&1; then
      # shellcheck source=server/scripts/llamacpp-auth.sh
      . "$here/llamacpp-auth.sh"
      AGENT_PROJECT="$2" AGENT_REPO="$3" LLAMACPP_API_KEY="$(llamacpp_api_key)" OPENCODE_PASSWORD="$(openssl rand -hex 24)" \
        compose up --no-start --no-build
    fi
    # Every start is checked, before anything runs.
    isolated "$2" || { "$D" stop "agent-$2" "agent-$2-proxy" >/dev/null || true; die "agent-net is not isolated ($net); not started"; }
    "$D" start "agent-$2-proxy" "agent-$2"
    for _ in $(seq 60); do
      s="$("$D" inspect -f '{{.RestartCount}} {{.State.Health.Status}}' "agent-$2")"
      case "$s" in
        "0 healthy") echo "agent-$2 is ready"; exit 0 ;;
        "0 "*) sleep 2 ;;
        *) "$D" logs --tail 5 "agent-$2" >&2; "$D" stop "agent-$2" "agent-$2-proxy" >/dev/null; die "agent-$2 failed to start; stopped" ;;
      esac
    done
    die "agent-$2 is still starting after 2 minutes (a large clone?): see docker logs agent-$2" ;;
  attach)
    name "${2:-}"; id="$(openssl rand -hex 8)"
    trap 'detach "$2" "$id"' EXIT; trap 'exit 129' HUP; trap 'exit 143' TERM
    "$D" exec -it -e "AGENT_ATTACH=$id" "agent-$2" opencode --server http://127.0.0.1:4096 ;;
  stop)   name "${2:-}"; "$D" stop "agent-$2" "agent-$2-proxy" ;;
  remove) name "${2:-}"; "$D" rm -f "agent-$2" "agent-$2-proxy" ;;
  status) "$D" ps -a --filter label=homelab.agent --format 'table {{.Names}}\t{{.Status}}' ;;
  *) usage ;;
esac
