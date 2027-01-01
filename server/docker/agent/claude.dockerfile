# The Claude Code workspace (docs/agent-containers.md, "Claude Code"): the agent image plus an ssh server, tmux and the CLI.
# No sign-in is baked in: Claude Desktop, or the owner in a terminal, signs in to the home volume.
FROM agent:1
USER root
RUN apt-get update && apt-get install -y --no-install-recommends openssh-server tmux \
    && rm -rf /var/lib/apt/lists/* /etc/ssh/ssh_host_*
# For the terminal. Claude Desktop installs its own copy in ~/.claude/remote.
ARG CLAUDE_CODE_VERSION=2.1.358
# Its own npm cache: root's files in /cache would be copied into the new volume, and `npm ci` would then fail.
RUN npm install -g --cache /tmp/npm @anthropic-ai/claude-code@${CLAUDE_CODE_VERSION} && rm -rf /tmp/npm
# The terminal server outlives its last session, so `agent.sh claude attach` never starts it from a terminal that can close.
RUN echo 'set -s exit-empty off' > /etc/tmux.conf
COPY sshd_config /etc/ssh/sshd_config
# Each session starts by saying whether the checkout is behind main.
RUN mkdir -p /etc/claude-code
COPY --chmod=0644 managed-settings.json /etc/claude-code/managed-settings.json
COPY --chmod=0755 agent-model.sh /usr/local/bin/agent-model
COPY --chmod=0755 agent-phone.sh /usr/local/bin/agent-phone
COPY claude-workspace.sh /usr/local/bin/claude-workspace
USER attempt
CMD ["claude-workspace"]
