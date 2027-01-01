#!/bin/bash
# Tells a Claude session about the fleet's own model, in a workspace made with `agent.sh claude --model` (managed-settings.json).
[ -n "${LLAMACPP_API_KEY:-}" ] || exit 0
echo "Scripts here can use the local model: OpenAI's API at http://engine-server:8090/v1, model qwen3.6:35b-a3b-coding, with" \
  "LLAMACPP_API_KEY from the environment as the bearer token (never print it). Requests go through HTTP_PROXY. The household's" \
  "chat shares that GPU, and each request for one model unloads the other, so ask before a long run."
