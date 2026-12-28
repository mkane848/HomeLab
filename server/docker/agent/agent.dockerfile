# The everyday agent container (docs/agent-containers.md, "The container"): the harness's attempt image (node 22, git,
# a pinned OpenCode and ripgrep, uid 1001) plus the folders its volumes mount on and a start script. Nothing secret.
# Build: server/scripts/agent.sh build
FROM attempt:1
USER root
# A new named volume takes its owner from the image's folder, so these must exist and belong to the user.
RUN mkdir -p /state && chown attempt:attempt /state
COPY --chmod=0755 entrypoint.sh /usr/local/bin/agent-entrypoint
USER attempt
ENTRYPOINT ["agent-entrypoint"]
