# The everyday agent container (docs/agent-containers.md, "The container"): the harness's attempt image (node 22, git,
# a pinned OpenCode and ripgrep, uid 1001) plus the folders its volumes mount on, its settings and a start script. Nothing secret.
# Build: server/scripts/agent.sh build
FROM attempt:1
USER root
# A new named volume takes its owner from the image's folder, so these must exist and belong to the user.
RUN mkdir -p /state /etc/agent && chown attempt:attempt /state
COPY --chmod=0644 opencode.jsonc /etc/agent/opencode.jsonc
COPY --chmod=0755 --from=read-budget . /etc/agent/read-budget
COPY --chmod=0755 entrypoint.sh /usr/local/bin/agent-entrypoint
COPY --chmod=0755 agent-behind.sh /usr/local/bin/agent-behind
COPY --chmod=0755 agent-key.sh /usr/local/bin/agent-key
COPY --chmod=0755 pre-push /etc/agent/hooks/pre-push
COPY --chmod=0644 gitconfig /etc/gitconfig
USER attempt
# OpenCode starts without a config it can't read, on models it can't reach.
RUN head -c1 /etc/agent/opencode.jsonc /etc/agent/read-budget/index.js >/dev/null
ENTRYPOINT ["agent-entrypoint"]
