# Everyday coding agents in containers: plan

Written 2026-12-28. **A plan: nothing here is built or installed.** The owner wants coding agents to develop in
containers, so that they stop working on the desktop. [container-runs.md](container-runs.md) is the sibling design for
*test-harness* runs; this page covers day-to-day work and reuses its parts. Today `/devcontainer` and `/sandbox`
(`opencode/commands/`) run single commands in a container on the desktop, while the agent itself runs on the desktop.

## In short

- **Host: the server or node3, settled by a test on the server first** (owner, 2026-12-28; "The server test"). On the
  evidence so far it is node3, and the sections below are written for node3. Either way agents use `qwen3.6` on the server.
- **One long-lived container per project.** The checkout and the agent's sessions are in Docker volumes, so stopping the
  container loses neither.
- **One secret inside: the engine key.** No GitHub login, ssh key or `.env` in the first trial.
- **The desktop or phone is only a terminal,** over ssh. No new port is opened.
- **On node3, a game wins:** the agent stops, the memory is freed, and the work resumes later.
- **First trial:** one small LFCbot change, started by hand.

## Which machine

| | Server | node3 |
|---|---|---|
| CPU | Ryzen 7 3700X, 8 cores: the weakest in the fleet | Ryzen 9 5950X, 16 cores: the most in the fleet |
| Cost of tool work to `qwen3.6` | Decode fell 58 to 64% with 4 busy threads beside it, 67 to 71% with 8 | None on the server: the tools run on another CPU |
| RAM | 32 GB; about 16 GB free with `qwen3.6` generating (2026-11-06) | 32 GB, shared with games, renders and its own seats |
| Availability | Always on | A gaming PC that also renders clips |
| Docker | Running; Linux, so nothing to port | Not recorded as installed; Docker Desktop was decided on 2026-11-24 |
| Also there | The household chat and tracker | Nothing always-on but its llama-server |

**The second row points to node3.** `qwen3.6` keeps a little under half its weights in system RAM, so the server's CPU
sets its speed. The numbers are in [target-setup.md](target-setup.md) → "Machine roles", with rows in
`tests/results/bench-speed-contention.tsv`. That page already sets the rule: no other CPU work on the server while
`qwen3.6` is seated.

**How far that evidence goes.** It is one run per condition, on Ollama, with `yes` processes as the load. A single agent
mostly alternates between waiting for the model and running tools, so it would overlap less than the test did. A second
agent, a background command or the household chat brings the overlap back. The server also needs no new install, is always
on, and never stops for a game. So it is measured with real work before Docker Desktop goes on node3.

**The desktop** has Docker and is the fallback only when the owner picks it for a session.

## The server test

**Question:** how much does real tool work, in a container with a CPU limit, slow `qwen3.6` on the server?

- **Load:** LFCbot's test suite (`vitest`) and `tsc`, repeated without a pause in one `dev-base:1` container on the server
  (4 GB of memory), after an `npm ci`. No agent and no secret inside.
- **Conditions:** no load; 2 CPUs; 4 CPUs; 2 CPUs at the lowest priority (`--cpu-shares 2`). Three rounds, each running
  all four, so a drift during the test does not land on one condition.
- **Measure:** `tests/bench-speed.ps1` against the server, from node3, at 3,000 and 30,000 tokens, one label per condition,
  into its own TSV through `-ResultsFile`. Also the time the suite takes with and without the model generating.
- **When:** only while the server is idle: no coding request, household chat or render. Nothing is restarted and no setting
  changes. The container and its volume are removed afterwards; the image stays only if the server is picked.

This is the worst case, because the load never pauses. The rule is proposed here, before the run, on the median decode speed of the
best 2-CPU condition against no load:

| Decode falls by | Host |
|---|---|
| 15% or less | The server |
| 15 to 40% | The owner's call, with the numbers: one agent overlaps far less than this load does |
| More than 40% | node3 |

**If the server is picked,** the container design below stays the same and these parts change: no Docker Desktop, no
`.wslconfig` and no game steps; the command goes to `ssh server`; the CPU limit is the one that passed. Its containers would
sit beside the household services, so the proxy's allowlist has to keep them out of reach.

## The container

It reuses these parts of [container-runs.md](container-runs.md), step 1 of which is merged (#277):

| Part | Reused | Changed for everyday work |
|---|---|---|
| Image | `desktop/docker/attempt/attempt.dockerfile`: `dev-base:1`, OpenCode 2.5.1, ripgrep, corepack, uid 1001 | none for Node projects |
| Limits | `--memory`, `--cpus`, `--pids-limit 1024`, `--cap-drop ALL`, `no-new-privileges`, read-only root | 8 GB and 6 CPUs to start with |
| Checkout | a Docker volume, not a Windows folder | kept between sessions, with a normal branch and remote |
| Network | an internal network whose only exit is the squid proxy | one allowlist: the engine, the npm registry, `nodejs.org`, `github.com` |
| Lifetime | labels, for clean-up | long-lived, so OpenCode's data folder is a volume too |

OpenCode documents this shape: `opencode serve` in a container, with the data folder mounted so that sessions survive
([OpenCode, "Web"](https://opencode.ai/v2/docs/web)). Two settings differ from `opencode/global/opencode.jsonc`: `shell`
is `bash`, and `edit` and `shell` are allowed without asking, because the container is the boundary.

**What goes in, and how:**

- **The checkout:** `git clone` over https into the volume. The task repos are public, so this needs no credential.
- **The model:** `http://<SERVER_IP>:8090/v1` through the proxy, which allows that one LAN address and port.
- **The engine key:** `LLAMACPP_API_KEY`, set from the key file node3 already has
  ([engine-api-keys.md](engine-api-keys.md)). The agent can read it, but the proxy lets it reach only the engine. A
  separate key for agents could be revoked alone; `rotate-llamacpp-keys.ps1` expects exactly two keys, so it would need a
  change first.
- **Never:** `~/.ssh`, `~/.config/opencode/.secrets`, a `.env` file, the Docker socket or a home folder.

**How work comes out.** In the trial, the agent commits to a branch, `git bundle` writes it to a file, and the owner
fetches that file into a normal clone and pushes it. Once that gets tiresome, use one GitHub credential per repo, limited
to that repo and made by the owner. `main` needs its ruleset first ([owner-setup.md](owner-setup.md)), so that the agent
can push branches but not `main`.

## Start, watch, resume

The container's main process is `opencode serve`, listening only inside the container, with a random `OPENCODE_PASSWORD`
in the container's environment that the client reads too. The same command starts, watches and resumes a session:

```bash
ssh -t node3 docker exec -it agent-lfcbot opencode --server http://127.0.0.1:4096
```

- **Desktop:** in WezTerm, with the ssh access that exists today.
- **Phone:** the same command from Terminus, on the home network. The phone's key has to be added on node3 (the owner).
- **Not used:** `opencode pair --remote`, which would route access through an outside relay.

**Claude Code** is the second agent, after OpenCode works. It gets its own container and volume. Its
[Remote Control](https://code.claude.com/docs/en/remote-control) shows sessions in the Claude app on the phone and makes
only outbound HTTPS requests. It has three costs:

- **It needs the owner's full claude.ai sign-in inside the container.** A `claude setup-token` token, which the planner
  uses, can't start Remote Control. Anthropic warns that a malicious project could take credentials kept in a dev
  container ([Claude Code, "Development containers"](https://code.claude.com/docs/en/devcontainer)), so use it for the
  owner's own repos only.
- **It has a time limit.** A stopped server's sessions can be brought back for about four hours, and a network outage of
  about 10 minutes ends the server.
- **Its proxy needs Anthropic's hosts** on the allowlist.

## When node3 is needed

| What starts | What happens to the agent | Why |
|---|---|---|
| A game | `docker stop`, then `docker desktop stop` and `wsl --shutdown` | Frees the CPU and all the memory. Docker's own Resource Saver [does not lower its memory use on WSL](https://docs.docker.com/desktop/use-desktop/resource-saver/) |
| A clip render | `docker pause`, then `docker unpause` | Frees the CPU at once and keeps the session in memory |
| node3's own `qwen3.6` seat | Do not start both | The seat keeps 32 expert layers in RAM (about 15.6 GB at 0.488 GB each), and WSL may take 12 GB more, of 32 GB |

`run-window.ps1` already detects a game (`Get-RunningGame`: a Steam app, or a named process). A small watcher on node3
would reuse that function and run the stop. A model reply in progress is lost; the files and the session are not. Until
the watcher exists, stopping is by hand and no agent is left running unattended.

Set `memory=12GB` in node3's `.wslconfig`, as on the desktop. The default is
[half of the machine's RAM](https://learn.microsoft.com/en-us/windows/wsl/wsl-config).

## The first trial

One small change to LFCbot that is not one of the pilot's tasks: it runs on Node 22, which the image has. Start it when
node3 is free and nobody else is using the server's coding seat. It passes when:

1. `npm ci` and the test suite pass in the container before the agent starts;
2. the agent delivers a branch the owner would merge, with no agent process on the desktop;
3. closing the terminal mid-task and reconnecting, from the desktop and then the phone, finds the session still going;
4. `docker stop` mid-task, then `docker start`, brings back the session and the uncommitted files;
5. the game steps above give node3 its memory back, and the time that takes is recorded;
6. from inside, a `git push` and a request to another LAN address both fail.

## Steps

Each PR stays under about 400 changed lines. Each install, deploy or restart waits for the owner's yes.

| # | Step | Who |
|---|---|---|
| 0 | The server test: build `dev-base:1` there, run it, record the rows and the pick here | agent, with the owner's yes |
| 1 | Only if node3 is picked: Docker Desktop there, including accepting its terms, and `.wslconfig`. It is also step 0 of [container-runs.md](container-runs.md), which needs it whichever host is picked here | owner |
| 2 | PR: the compose file, proxy allowlist, OpenCode config and guard, in the picked host's `docker/` folder | agent |
| 3 | Build the image on the picked host and run the first trial | agent, with the owner's yes |
| 4 | Only if node3 is picked: a PR with the game watcher and its guard, before any unattended use | agent |
| 5 | Branch pushes: one credential per repo | owner |
| 6 | Claude Code's container, and its sign-in | agent; the owner signs in |

## Not checked yet

- Whether node3 has Docker or WSL 2 today; no record says so.
- Whether `docker exec -it` works through node3's ssh, whose shell is `cmd`.
- Whether Docker Desktop comes back after a reboot before someone signs in to Windows. If not, agents wait for that.
- Whether OpenCode sends its plain-HTTP model requests through the proxy (container-runs.md assumes the same).
- Whether a session keeps working with no terminal attached. OpenCode's pages describe separate servers and clients but
  don't say; trial check 3 answers it.
- What a clip render and a capped container cost each other on node3.
