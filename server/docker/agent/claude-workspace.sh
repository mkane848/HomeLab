#!/bin/bash
# The Claude Code workspace's main process, after agent-entrypoint has checked the network and the checkout.
set -euo pipefail
install -d -m 700 ~/.ssh
[ -s ~/.ssh/host_ed25519 ] || ssh-keygen -q -t ed25519 -N '' -C '' -f ~/.ssh/host_ed25519
printf '%s\n' "$AGENT_SSH_KEYS" > ~/.ssh/authorized_keys
umask 077   # the next file may hold the engine key
env | grep -E '^(PATH|LLAMACPP_API_KEY|UV_[A-Z_]+|[A-Za-z]+_(PROXY|proxy)|GIT_[A-Z_]+|DISABLE_[A-Z_]+|npm_config_[a-z_]+|COREPACK_[A-Z_]+)=' > ~/.ssh/environment
tmux start-server
[ ! -e ~/.agent-phone ] || tmux new-session -d -s phone agent-phone
exec sleep infinity
