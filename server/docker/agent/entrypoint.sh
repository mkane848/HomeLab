#!/bin/bash
# Clone the project on the first start, then serve OpenCode inside the container only. Sessions are in /state.
set -euo pipefail
# An IPv6 address here could reach the server's own ports through the bridge (docker-compose.yml, sysctls).
if grep -qvw lo "${IF_INET6:-/proc/net/if_inet6}" 2>/dev/null; then echo "agent: this container has IPv6; not starting" >&2; exit 1; fi
cd "${WORK:-/work}"
# The proxy starts at the same moment and needs a second or two before it answers.
for _ in $(seq 30); do (exec 3<>"/dev/tcp/${PROXY_HOST:-proxy}/3128") 2>/dev/null && break; sleep 1; done
if [ ! -e .git/agent-ready ]; then   # written last, so an interrupted first start is finished by the next one
  git init -q .
  git remote add origin "$AGENT_REPO" 2>/dev/null || git remote set-url origin "$AGENT_REPO"
  git remote set-url --push origin https://push-disabled.invalid/
  git fetch -q origin
  git remote set-head origin -a >/dev/null
  git checkout -q -f --no-track -B agent/start origin/HEAD   # never work on the default branch
  touch .git/agent-ready
fi
say="$(agent-behind)" || true   # fetches, and leaves the note OpenCode reads
# A checkout nobody has worked in moves to the newest main before an agent starts. Any other is left as it is.
if [ "$(git branch --show-current)" = agent/start ] && [ -z "$(git status --porcelain)" ] && git merge-base --is-ancestor HEAD origin/HEAD; then
  git merge -q --ff-only origin/HEAD && say="$(agent-behind)" || true
fi
echo "$say"   # once, after the move, so the log says how the checkout is now
# Work leaves by hand until the owner makes a per-repo key (docs/agent-containers.md, "How work comes out").
git remote set-url --push origin https://push-disabled.invalid/
[ $# -eq 0 ] || exec "$@"   # the Claude Code workspace (claude.dockerfile)
exec opencode serve --hostname 127.0.0.1 --port 4096
