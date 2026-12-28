#!/bin/bash
# Clone the project on the first start, then serve OpenCode inside the container only. Sessions are in /state.
set -euo pipefail
cd /work
if [ ! -d .git ]; then
  git clone "$AGENT_REPO" .
  git checkout -q -B agent/start   # never work on the default branch
fi
# Work leaves by hand until the owner makes a per-repo key (docs/agent-containers.md, "How work comes out").
git remote set-url --push origin https://push-disabled.invalid/
exec opencode serve --hostname 127.0.0.1 --port 4096
