# Everyday coding agents in containers: plan

Written 2026-12-28. **LFCbot's agent container runs on the server, and Claude Code's is built.** The owner wants coding
agents to develop in containers, so that they stop working on the desktop. [container-runs.md](container-runs.md) is the
sibling design for *test-harness* runs; this page covers day-to-day work and reuses its parts. Today `/devcontainer` and
`/sandbox` (`opencode/commands/`) run single commands in a container on the desktop, while the agent itself runs there too.

## In short

- **Host: the server.** Picked by a test on 2026-12-28: real tool work in a 2-CPU, low-priority container slowed
  `qwen3.6` by 2 to 4%.
- **One long-lived container per project, one running at a time.** The checkout and the agent's sessions are in Docker
  volumes, so stopping the container loses neither.
- **One secret inside: the engine key.** No GitHub login, ssh key or `.env` in the first trial.
- **The desktop or phone is only a terminal,** over ssh. No new port is opened.
- **First trial:** one small LFCbot change, started by hand.

## Which machine

| | Server | node3 |
|---|---|---|
| CPU | Ryzen 7 3700X, 8 cores: the weakest in the fleet | Ryzen 9 5950X, 16 cores: the most in the fleet |
| Cost of tool work to `qwen3.6` | 2 to 4% in a 2-CPU, low-priority container (below) | None: the tools run on another CPU |
| Availability | Always on | A gaming PC that also renders clips |
| Docker | Running already | Not recorded as installed |
| Also there | The household chat and tracker | Nothing always-on but its llama-server |

### The server test (2026-12-28)

**Question:** how much does real tool work, in a container with a CPU limit, slow `qwen3.6` on the server? It mattered
because 4 busy threads had cost 58 to 64% of decode on 2026-10-12 ([target-setup.md](target-setup.md) → "Machine roles").

- **Load:** LFCbot (`290b58b`): its whole `vitest` suite, then `tsc`, looped without a pause in a `dev-base:1` container
  with 4 GB of memory and no network. All 1,066 tests pass in it.
- **Measure:** `tests/bench-speed.ps1` from node3, 256 tokens a reply, llama.cpp b12977, 64k context. Three rounds in
  different orders, 9 readings per cell. A guard watched for other requests, renders and containers; no round was cut.

| Condition | Decode at 3,000 tokens | Fall | Decode at 30,000 tokens | Fall | Suite alone |
|---|---|---|---|---|---|
| No load | 74.8 (71.1 to 77.2) | | 70.4 (66.5 to 71.6) | | |
| 2 CPUs | 70.7 (65.6 to 75.0) | 5.5% | 68.1 (65.7 to 70.0) | 3.3% | 82.0 s |
| **2 CPUs, `--cpu-shares 2`** | 71.5 (69.6 to 74.5) | **4.4%** | 68.7 (64.5 to 69.8) | **2.4%** | 82.6 s |
| 4 CPUs | 68.3 (63.2 to 70.0) | 8.7% | 60.0 (58.1 to 65.5) | 14.8% | 28.8 s |

Median tok/s, with the lowest and highest. "Suite alone" is `vitest` with the model silent; `tsc` took 3.5, 3.5 and 2.7 s.

**The rule, fixed before the run:** on the better 2-CPU condition, a fall of 15% or less picks the server, more than 40%
picks node3, and between them it is the owner's call. The worst fall was 4.4%, so **the server is picked**.

**What it does not show:**

- The two 2-CPU conditions overlap, so low priority is not shown to help. It costs nothing, so the plan uses it.
- It does not say why October's loss was so much larger. The engine (Ollama then), the seat's settings and the load (`yes`,
  with no CPU limit) all differed. **October's rule still holds for work with no limit, and for the test harness.**
- One project and one container. Two at once were not measured.
- The raw rows are still on the desktop, not in `tests/results/`.

**The price is slower tests:** the suite takes 82 s on 2 CPUs against 29 s on 4, and 101 s against 34 s while the model
generates (2 to 3 runs each). 4 CPUs also stayed inside 15%, just, so
the limit can be raised for a session if the suite's time hurts more than the model's.

## The container

It reuses these parts of [container-runs.md](container-runs.md), step 1 of which is merged (#277):

| Part | Reused | Changed for everyday work |
|---|---|---|
| Image | `desktop/docker/attempt/attempt.dockerfile`: `dev-base:1`, OpenCode 2.5.1, ripgrep, corepack, uid 1001 | none for Node projects |
| Limits | `--memory`, `--cpus`, `--pids-limit 1024`, `--cap-drop ALL`, `no-new-privileges`, read-only root | 4 GB, 2 CPUs and `--cpu-shares 2`, as tested |
| Checkout | a Docker volume | kept between sessions, with a normal branch and remote |
| Network | an internal network whose only exit is the squid proxy | also `isolated` (below); one allowlist: the engine, the npm registry, `nodejs.org`, `github.com` |
| Lifetime | labels, for clean-up | long-lived, so OpenCode's data folder is a volume too |

OpenCode documents this shape: `opencode serve` in a container, with the data folder mounted so that sessions survive
([OpenCode, "Web"](https://opencode.ai/v2/docs/web)). Two settings differ from `opencode/global/opencode.jsonc`: `shell`
is `bash`, and `edit` and `shell` are allowed without asking, because the container is the boundary.

**`internal` was not enough.** A container on an internal network could still open a port of its own host through the
bridge's gateway address (tried 2026-12-28), which here means the household's ports. The agent's network is also in Docker's
`isolated` gateway mode, which gives the bridge no IPv4 address. `agent.sh up` checks this before every start and starts
nothing if it doesn't hold. The bridge still has a link-local IPv6 address, so the container runs with IPv6 off and its
entrypoint refuses to start with an IPv6 address.

**What goes in, and how:**

- **The checkout:** `git clone` over https into the volume. The task repos are public, so this needs no credential.
- **The model:** port 8090 on the server itself, through the proxy. The household's Grocy (9283) and chat (3000) are on the
  same machine, so the allowlist names the port as well as the host.
- **The engine key:** `LLAMACPP_API_KEY`, read at start from the first line of the server's key file
  ([engine-api-keys.md](engine-api-keys.md)). The agent can read it, but the proxy lets it reach only the engine. A
  separate key for agents could be revoked alone; `rotate-llamacpp-keys.ps1` expects exactly two keys, so it would need a
  change first.
- **Never:** `~/.ssh`, `~/.config`, a `.env` file, `~/models`, the household's volumes, a home folder, or the Docker
  socket, which would give the agent the whole server.

**How work comes out.** In the trial, the agent commits to a branch, `git bundle` writes it to a file, and the owner
fetches that file into a normal clone and pushes it. Once that gets tiresome, use one GitHub credential per repo, limited
to that repo and made by the owner. `main` needs its ruleset first ([owner-setup.md](owner-setup.md)), so that the agent
can push branches but not `main`.

## Start, watch, resume

The container's main process is `opencode serve`, listening only inside the container, with a random `OPENCODE_PASSWORD`
in the container's environment that the client reads too. The same command starts, watches and resumes a session
(`agent.sh` also has `build`, `up`, `stop`, `remove` and `status`; none of them deletes a volume):

```bash
ssh -t server HomeLab/server/scripts/agent.sh attach lfcbot
```

- **Desktop:** in WezTerm, with the ssh access that exists today.
- **Phone:** the same command from Terminus, on the home network
  ([network-topology.md](network-topology.md) → "SSH access").
- **Not used:** `opencode pair --remote`, which would route access through an outside relay.

## Claude Code

The second agent gets a workspace of its own, `claude-<project>`: the same network, limits and hardening, with its own
checkout (`/work`) and home volume, and Anthropic's hosts on the proxy's allowlist in place of the engine. It holds no
engine key. `agent.sh claude build`, `up`, `attach`, `stop` and `remove` run it. Files: `docker-compose.claude.yml`,
`claude.dockerfile`, `squid-claude.conf`, `sshd_config` and `claude-workspace.sh` in `server/docker/agent/`.

**From the desktop: the Claude app.** Its Code tab can run a session on another machine over ssh, and Anthropic documents a
way into a container that publishes no port: an ssh server started for each connection
([Claude Code, "SSH sessions"](https://code.claude.com/docs/en/desktop-ssh);
["Sessions in a container"](https://code.claude.com/docs/en/desktop-ssh-troubleshooting#sessions-in-a-container)). Claude,
its commands and the tests then run on the server. Once per project, the owner:

1. adds this to the desktop's `~/.ssh/config`, with the `IdentityFile` of the `server` entry if that names one:

   ```text
   Host claude-lfcbot
     User attempt
     ProxyCommand ssh server docker exec -i claude-lfcbot /usr/sbin/sshd -i
     ConnectTimeout 120
   ```

2. runs `ssh claude-lfcbot` until it opens a shell with no question;
3. in the app's Code tab, adds the ssh connection `claude-lfcbot` and picks the folder `/work`.

The app installs Claude Code in the home volume (about 1 GB) and signs it in, so there is no login inside. On Windows it
needs the app from Anthropic's site, not the Microsoft Store, and OpenSSH 9.4 or later. The workspace lets in the keys in
the server user's `authorized_keys`, read when it is created: `remove`, then `up`, picks up a new one.

**In a terminal, or on the phone.** `agent.sh claude attach <project>` opens Claude Code in a tmux session that outlives the
terminal. It needs the owner's own claude.ai sign-in, once; the home volume keeps it. After that,
[Remote Control](https://code.claude.com/docs/en/remote-control) (`/remote-control`) shows the session in the phone app. A
`claude setup-token` token can't start it, a stopped server's sessions can be brought back for about four hours, and a
network outage of about 10 minutes ends it.

**What it costs:**

- **The sign-in is in the container.** Anthropic warns that someone who takes over the remote machine can act as the owner in
  Claude, and use some of Claude's tools on the desktop while the app is connected. A malicious project could take the
  sign-in ([Claude Code, "Development containers"](https://code.claude.com/docs/en/devcontainer)). Use it for the owner's
  own repos only.
- **The app brings its connectors.** They go through the desktop, not the proxy, so the allowlist doesn't cover them.
- **One agent at a time, OpenCode included.** `up` refuses while the other runs, because two at once were not measured. Stop
  one, then start the other. Each has its own checkout, so work moves between them as a branch.

## Sharing the server

- **Household chat:** it and `qwen3.6` swap on the GPU, as today. An agent and the chat used together keep swapping, so
  each waits for reloads.
- **Test windows and benchmarks:** `docker stop` the agent first. Its load and its requests would spoil the numbers.
- **After a reboot:** `restart: unless-stopped`, as the other containers. The server itself may need its power button after a
  power cut ([post-outage.md](post-outage.md)).

**If the server stops being enough,** node3 is the second choice. It would add Docker Desktop, a memory cap for WSL, and a
watcher that stops the agent when a game starts (`Get-RunningGame` in `run-window.ps1` already detects one).

## The first trial

One small change to LFCbot that is not one of the pilot's tasks. Start it when nobody else is using the coding seat. It
passes when:

1. `npm ci` and the test suite pass in the container before the agent starts, with the proxy as the only way out;
2. the agent delivers a branch the owner would merge, with no agent process on the desktop;
3. closing the terminal mid-task and reconnecting, from the desktop and then the phone, finds the session still going;
4. `docker stop` mid-task, then `docker start`, brings back the session and the uncommitted files;
5. from inside, a `git push`, the household's ports and another LAN address all fail.

## Steps

Each PR stays under about 400 changed lines. Each install, deploy or restart waits for the owner's yes.

| # | Step | Who |
|---|---|---|
| 0 | **Done 2026-12-28:** the server test, which built `dev-base:1` on the server | agent |
| 1 | **Done 2026-12-28:** `server/docker/agent/`, `server/scripts/agent.sh` and their tests | agent |
| 2 | **Installed 2026-12-28.** Next, the first trial | agent, with the owner's yes |
| 3 | Branch pushes: one credential per repo | owner |
| 4 | **Built 2026-12-28, not installed:** Claude Code's workspace. Next, the install, the ssh entry and the sign-in | agent, with the owner's yes; the owner for the last two |

## Not checked yet

Tried in a cloud session with the real OpenCode 2.5.1 and a stand-in engine: model requests go through the proxy, a turn
finishes after its client is killed, and stop then start keeps the session and uncommitted files. The first install on the
server (2026-12-28, Docker 29.1.3) built the images, then stopped itself: Docker prints a missing gateway as `invalid IP`,
which the check took for an address. The second install, the same day, passed:

- from inside, the proxy refused `example.com` and the engine's `/models`, and the server's ports 22, 3000, 8090 and 9283,
  node3, and the bridge's IPv6 address were unreachable;
- `npm ci` 5 s, `tsc` 4 s, 1,068 LFCbot tests in 83 s; `qwen3.6` answered; the session survived a stop and start;
- with OpenCode open and idle, the agent used 266 MiB and the proxy 8 MiB.

**A dropped ssh left its OpenCode screen running in the container,** because Docker doesn't end an `exec`'d process with its
terminal. `agent.sh attach` now ends its own when the terminal goes away; the agent's work is in the server process and goes
on. A connection that dies without closing is noticed only when sshd gives up on it. Still open:

- **Claude Code's workspace on the server, and with the real app.** In a cloud session, on real Docker and with an ssh client in
  the desktop's place: key login, SFTP, `npm ci` and LFCbot's tests over ssh, the allowlist, refused pushes, the sign-in page
  in the terminal, a session that outlives its terminal, and the same host key, checkout and home after `remove` and `up`.
  The ssh server there was Ubuntu's 8.9; the image installs Debian 12's 9.2. Whether the app's install needs a host that the
  proxy refuses is not known.
- What an OpenCode server uses by itself, beside the tools. The test's container ran the tools only.
- Two agents at once, and an agent beside the household chat.
