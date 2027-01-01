#!/bin/bash
# Lets the owner start and continue this project's Claude sessions from the phone: Claude Code's Remote Control, in the tmux
# session "phone" (docs/agent-containers.md, "From the phone"). `agent.sh claude phone` opens it, and a workspace that has had
# it once brings it back at every start (claude-workspace.sh). `agent-phone off` ends that.
set -uo pipefail
on=~/.agent-phone
if [ "${1:-}" = off ]; then
  rm -f "$on"; tmux kill-session -t =phone 2>/dev/null
  echo "Phone sessions are off"; exit 0
fi
touch "$on"; cd "${WORK:-/work}" || exit 1
while :; do
  # The sign-in is the owner's, once, and so are the two questions Claude then asks: trust /work, and turn Remote Control on.
  claude auth status >/dev/null 2>&1 || claude auth login --claudeai   # the one kind it takes
  # One folder for all: another worktree would lack the files git leaves out. At most 3 sessions, for the memory.
  # It ends after about 10 minutes without a network. Started again within about four hours, it brings its sessions back.
  if claude auth status >/dev/null 2>&1; then claude remote-control --spawn same-dir --capacity 3; fi
  echo "Remote Control stopped. Starting it again in 30 seconds"; sleep 30
done
