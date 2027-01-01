#!/bin/bash
# This workspace's GitHub key: a token for one repo that the owner made (docs/agent-containers.md, "How work comes out").
# `agent.sh key` checks it and puts it here. The file's second line says whether it may push.
#   get      git's credential helper (gitconfig): signs in to github.com
#   set      save a key from stdin
#   remote   point `git push` at GitHub if the key may push, and nowhere if not
set -euo pipefail
file="${STATE:-/state}"; [ -w "$file" ] || file="$HOME"; file+=/.github-key   # the Claude workspace keeps things in its home
case "${1:-}" in
  get) [ ! -s "$file" ] || printf 'username=x-access-token\npassword=%s\n' "$(head -n 1 "$file")" ;;
  set) umask 077; cat > "$file.new"; mv "$file.new" "$file" ;;
  remote)
    cd "${WORK:-/work}"; to=https://push-disabled.invalid/
    [ "$(sed -n 2p "$file" 2>/dev/null)" != push ] || to="$(git remote get-url origin)"
    git remote set-url --push origin "$to" ;;
esac
