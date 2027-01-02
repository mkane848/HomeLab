# Everyday coding agents in containers: plan

Written 2026-12-28, widened 2026-12-29. The owner's goals:

1. all three computers can host containers;
2. OpenCode sessions started on the desktop can work in one;
3. Claude coding sessions run in one instead of directly on the desktop.

**Today:** LFCbot has an OpenCode and a Claude Code workspace on the server, and a second project a Claude one. Two may run at once.
[container-runs.md](container-runs.md) is the sibling design for *test-harness* runs. `/devcontainer` and `/sandbox`
(`opencode/commands/`) run single commands in a container on the desktop, while the agent itself runs on Windows.

## In short

- **Any machine can host; the session picks one.** Server first, node3 when nobody is gaming, the desktop last.
- **The model is a separate choice.** A workspace on any machine can use the engine on the server or on node3.
- **One long-lived container per project.** The checkout and the agent's sessions are in Docker volumes, so stopping the
  container loses neither. Changing machine means pushing the branch and starting there.
- **The push key comes early.** Without it, work leaves by hand, and neither private repos nor a change of machine work.
- **Most Claude sessions can move.** Three kinds stay on Windows for now: Windows-only work, running this fleet, and video.

## Which machine

| | Server | node3 | Desktop |
|---|---|---|---|
| CPU | Ryzen 7 3700X, 8 cores | Ryzen 9 5950X, 16 cores | Ryzen 7 5800X3D, 8 cores |
| Docker | Engine, running | **None** (2026-12-29): no Docker, no WSL, and virtualization is off in the firmware. Docker Desktop was chosen on 2026-11-24 ([container-runs.md](container-runs.md) → "Decided") | Docker Desktop 29.10.1, not set to start at sign-in (2026-12-29) |
| Up when | Always | After someone signs in to Windows | When the owner opens Docker Desktop |
| Gives way to | `qwen3.6`: 2 CPUs a workspace, low priority (tested below) | Games and video renders: the workspace stops | The owner's own use |
| Memory to spare | About 16 GB beside `qwen3.6` (2026-11-06) | Tight when its own `qwen3.6` seat is loaded: that seat keeps about 15.6 GB of experts in system RAM (arithmetic, 32 layers of 0.488 GB) | WSL is capped at 12 GB, and the desktop has a crash history |
| Order | 1 | 2 | 3: only what needs this machine, or when the others are busy |
| At once | 2 workspaces, both kinds together (tested below) | 1 | 1 |

Docker Desktop has no supported way to start before a Windows sign-in
([docker/roadmap#515](https://github.com/docker/roadmap/issues/515), open), so after a reboot only the server comes back
by itself.

## Choosing the machine and the model

**Machine.** `agent.sh --on node3 up lfcbot <repo>`. The Docker command line can work on another machine's engine over ssh
([Docker, "Protect the Docker daemon socket"](https://docs.docker.com/engine/security/protect-access/)), so one script on
the desktop or the server runs all three, and no port is opened. Tried 2026-12-29 between two Linux containers: commands, a
terminal and a 3 MB binary stream came through intact, but a bind mount arrived as an empty folder, because the file is on
the wrong machine. So the settings are in the images: a change needs `build`, then `remove` and `up`. Run it in Git Bash
on the desktop, which has ssh to both others. The server has no name or key for node3 (2026-12-29), so `--on node3` fails
there.

**Model.** Both engines take the same fleet key ([engine-api-keys.md](engine-api-keys.md)). The workspace's OpenCode config
lists both, and its proxy allows port 8090 and `/v1/` on both. `qwen3.6` on the server stays the default, and
`/models` in OpenCode picks node3's, which answers the LAN (read 2026-12-29). `agent.sh` takes the engines' addresses from
`~/.ssh/config`, so none is in this repo; without one it says so and leaves that engine out.

**Docker Desktop's extra condition.** Before WSL 3.0.3, a container on it could get past its limits and reach services on the PC
and files the signed-in user can open: CVE-2026-112917, fixed by Docker Desktop 4.98.0 together with WSL 3.0.3
([Docker Desktop, "Release notes"](https://docs.docker.com/desktop/release-notes/), 4.98.0). So `up` refuses on the desktop and
node3 until `wsl --update` has run. The desktop went from WSL 2.7.14 to 3.0.5 on 2026-12-29.

**Limits.** The server keeps the tested 2 CPUs and 4 GB. The others get 4 CPUs and 6 GB, which is not measured.

**Free or busy.** `agent.sh status` shows the workspaces on the three machines. Step 3 adds a game on node3. The owner
picks at first. Picking the first free machine automatically comes later (step 6).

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
- One project and one container. Two at once: next section.
- The raw rows are still on the desktop, not in `tests/results/`.

**The price is slower tests:** the suite takes 82 s on 2 CPUs against 29 s on 4, and 101 s against 34 s while the model
generates (2 to 3 runs each). 4 CPUs also stayed inside 15%, just, so
the limit can be raised for a session if the suite's time hurts more than the model's.

### Two at once (2027-01-02)

The same load and the same measure, with one and with two containers of 2 CPUs, `--cpu-shares 2` and 4 GB each. Three rounds in
different orders, 9 readings per cell, none thrown out. The desktop sent the requests, because node3 didn't answer, so compare
only within this table.

| Containers | Decode at 3,000 tokens | Fall | Decode at 30,000 tokens | Fall |
|---|---|---|---|---|
| None | 74.4 (71.7 to 76.6) | | 70.1 (68.4 to 71.1) | |
| One | 73.8 (70.4 to 75.9) | 0.8% | 67.5 (65.6 to 68.4) | 3.7% |
| **Two** | 69.7 (67.3 to 74.6) | **6.3%** | 64.6 (62.3 to 68.6) | **7.8%** |

The rule was fixed before the run: a fall of 15% or less gives the server two, more than 40% keeps it at one, and between them it
is the owner's call. So **two may run on the server at once**. node3 and the desktop stay at one: a workspace there may use 6 GB,
and Docker has 8 GB on node3 (planned) and 12 GB on the desktop.

- **Memory:** at least 18.6 GB stayed available, and a container peaked at 370 MB of its 4 GB. Two that fill their limit would
  use 8 GB.
- **The two barely slowed each other:** a loop of the suite and `tsc` took 94 to 96 s beside the speed test, against 93 to 94 s
  for one.
- **Not covered:** heavier work than this suite, which used about 1.2 of its 2 CPUs on average; both workspaces asking the
  model at once, when one waits for the other; and the household chat, which waits for a moment when neither is asking.
- The raw rows are on the desktop, as the first test's are.

## The container

It reuses these parts of [container-runs.md](container-runs.md), step 1 of which is merged (#277):

| Part | Reused | Changed for everyday work |
|---|---|---|
| Image | `desktop/docker/attempt/attempt.dockerfile`: `dev-base:1`, OpenCode 2.5.1, ripgrep, corepack, uid 1001 | none for Node projects; `uv` and Python 3.12 for Python ones |
| Limits | `--memory`, `--cpus`, `--pids-limit 1024`, `--cap-drop ALL`, `no-new-privileges`, read-only root | 4 GB, 2 CPUs and `--cpu-shares 2`, as tested |
| Checkout | a Docker volume | kept between sessions, with a normal branch and remote |
| Network | an internal network whose only exit is the squid proxy | also `isolated` (below); one allowlist: the engine, the npm registry, PyPI, `nodejs.org`, `github.com` |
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

- **The checkout:** `git clone` over https into the volume. A public repo needs no key for it.
- **The model:** port 8090 on the server and node3, through the proxy. The household's Grocy (9283) and chat (3000) are on the
  same machine, so the allowlist names the port as well as the host.
- **The engine key:** `LLAMACPP_API_KEY`, read when the container is created from the fleet key's file on that computer
  ([engine-api-keys.md](engine-api-keys.md)). The agent can read it, but the proxy lets it reach only the engine. A
  separate key for agents could be revoked alone; `rotate-llamacpp-keys.ps1` expects exactly two keys, so it would need a
  change first.
- **Never:** `~/.ssh`, `~/.config`, a `.env` file, `~/models`, the household's volumes, a home folder, or the Docker
  socket, which would give the agent the whole machine.

**How work comes out.** With a key for that one repo, which the owner makes and `agent key <project>` puts in the workspace. The
agent pushes a branch, and the owner, or a session outside the container, opens the PR. Without a key: `git bundle`, or the diff.
The clicks are in [owner-setup.md](owner-setup.md) → "A key for an agent's workspace".

- **The key is a fine-grained token** with one permission, Contents, on one repo, and an end date ([GitHub, "Personal access
  tokens"](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens)).
  This page used to prefer a deploy key. That has no end date
  ([GitHub, "Managing deploy keys"](https://docs.github.com/en/authentication/connecting-to-github-with-ssh/managing-deploy-keys))
  and no permissions to leave out, while changing a workflow file takes a token's separate Workflows permission. A
  workflow on a pushed branch can ask for more rights than the key has. The token also works over https, so the proxy's list stays as it is.
- **Where it is.** `agent key` asks for it in the terminal and hands it to the workspace's own volume (`/state`, or the Claude
  workspace's home). It is on no command line, in no container setting and in no file on the machine. The agent can read it. The proxy
  has no `api.github.com`, so from inside it can't open or merge a PR.
- **`main` must be protected first.** `agent key` tries what the key can do, without pushing. It refuses one that can push
  unless GitHub shows rules on `main` against deletion, force pushes and changes without a PR, which the owner can't skip either.
- **Private repos on GitHub Free can't have those rules** ([GitHub, "About rulesets"](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets)).
  Their key is read-only: `agent` asks for it before the first clone, and work leaves by hand. A repo that someone else owns, where the
  owner of this one is a collaborator, can't have such a token at all.
- **A slip is stopped before it leaves:** a push to `main`, of a tag, of `agent/start`, or a deletion (`pre-push`).

**What this does not stop.** A key that can push can also change or delete other branches. GitHub accepts a push to `main` that
completes an open PR which is up to date and whose checks passed
([GitHub, "Troubleshooting required status checks"](https://docs.github.com/en/pull-requests/collaborating-with-pull-requests/collaborating-on-repositories-with-code-quality-features/troubleshooting-required-status-checks)),
so an agent that sets out to could finish such a PR before the owner does. And a `v*` tag on LFCbot publishes a release. The `pre-push`
check catches these when they are slips, and an agent can get past it.

## Start, watch, resume

The container's main process is `opencode serve`, listening only inside the container, with a random `OPENCODE_PASSWORD`
in the container's environment that the client reads too. One command starts, watches and resumes a session:

```powershell
agent                       # on the desktop, in a project's folder
agent lfcbot                # from any folder
agent lfcbot --on desktop   # on a machine you pick
agent status                # what runs where; agent stop lfcbot, agent --help
```

- **Where it opens.** `agent` asks all three machines for the project's workspace. It opens the running one, or else the first
  of server, desktop and node3 that has one, and says if there is another copy. A project with none gets one on the
  server, with nothing asked. `--on` picks another machine: picking a free one automatically is step 6.
- **The project's name** is its GitHub repo's, in lower-case letters and digits (`LFC-bot` is `lfcbot`). A workspace made for
  another repo is never opened by mistake: that stops with a message.
- **What stays behind.** The first time, `agent` counts the commits and changed files that only the folder has. For a private
  repo it asks for the key first.
- **Desktop:** the PowerShell function is in `desktop/scripts/agent.ps1`, and the line `install-opencode-profiles.ps1` puts in
  `$PROFILE` brings it. It hands everything to `agent.sh` in Git Bash. A workspace on the server
  shouldn't need Docker Desktop to be open (not tried).
- **Phone:** `ssh -t server HomeLab/server/scripts/agent.sh lfcbot` from Terminus, on the home network
  ([network-topology.md](network-topology.md) → "SSH access").
- **Not used:** `opencode pair --remote`, which would route access through an outside relay.

## Claude Code

The second agent gets a workspace of its own, `claude-<project>`: the same network, limits and hardening, with its own
checkout (`/work`) and home volume, and Anthropic's hosts on the proxy's allowlist. It has no engine and no engine key unless it
is made with `--model` (below). `agent.sh claude build`, `up`, `attach`, `stop` and `remove` run it. Files: `docker-compose.claude.yml`,
`claude.dockerfile`, `squid-claude.conf`, `sshd_config` and `claude-workspace.sh` in `server/docker/agent/`.

**From the desktop: the Claude app.** Its Code tab can run a session on another machine over ssh, and Anthropic documents a
way into a container that publishes no port: an ssh server started for each connection
([Claude Code, "SSH sessions"](https://code.claude.com/docs/en/desktop-ssh);
["Sessions in a container"](https://code.claude.com/docs/en/desktop-ssh-troubleshooting#sessions-in-a-container)). Claude,
its commands and the tests then run on the server. Once per project, the owner:

1. adds this to the desktop's `~/.ssh/config`, with the `IdentityFile` of the `server` entry if that names one
   (`agent claude ssh lfcbot` prints it, for the machine the workspace is on):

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
the server user's `authorized_keys` if `agent.sh` runs there, or the desktop's own `~/.ssh/*.pub` if it runs there. They are
read when it is created: `remove`, then `up`, picks up a new one. A workspace hosted by the desktop needs no `ssh server` in
its `ProxyCommand`: `docker exec -i claude-<project> /usr/sbin/sshd -i` (not tried yet).

The desktop's plugins don't come along: the app named two whose hooks run only once they are installed in the workspace.
Add one only where a project needs it.

**In a terminal.** `agent.sh claude attach <project>` opens Claude Code in a tmux session that outlives the terminal. It needs the
owner's own claude.ai sign-in, once; the home volume keeps it.

**From the phone.** `agent claude phone <project>` opens a window that runs
[Remote Control](https://code.claude.com/docs/en/remote-control) in the workspace. The first time, the owner signs in there and
answers two questions: trust `/work`, and turn Remote Control on. Then the window can close. In the Claude app, `claude-<project>` is
under **Code**, in the **Devices** list, and a session started there runs in the workspace. Nothing goes through the desktop.

- **It comes back** when the workspace starts, and after an outage: Remote Control ends after about 10 minutes without a network,
  and is started again every 30 seconds. Its sessions return if that is within about four hours.
- **Up to 3 sessions share `/work`.** Separate worktrees would lack the files that git leaves out, such as a data folder. So two
  sessions can edit the same file, as can the app's own over ssh.
- **Turn it off:** `agent claude phone <project> off`. The sign-in stays, until `claude auth logout` there.


**A Python project, or one whose scripts use the local model.** PublicMenace is the first (chosen 2026-12-30). In its folder:

```powershell
agent claude --model                       # makes the workspace; a private repo asks for its key
agent claude copy publicmenace data        # once, with the app closed
```

- **Python:** `uv sync` and `uv run` work as on the desktop. Python 3.12 is in the image. A project that needs another version needs
  another image, because the workspace can't download one.
- **The model:** `--model` gives the workspace the engines' addresses, port 8090 and `/v1/` only, and the fleet key in
  `LLAMACPP_API_KEY`. Each session is told the address and the model's name, and to ask before a long run, since the household's
  chat shares the GPU. It counts only when the workspace is made. LFCbot's gets neither.
- **Files git leaves out:** `copy` puts a folder in the checkout and never replaces a file there. It skips every `.env`. From then
  on there are two copies, and the one in the workspace is where the work goes on. Nothing copies it back, or backs it up, yet.
- **What PublicMenace still needs the desktop for:** reading scanned pages (`pm ocr` uses ssh to node3's GPU), and fetching new
  records, because the council's and the state's sites are not on the proxy's allowlist.

**What it costs:**

- **The sign-in is in the container.** Anthropic warns that someone who takes over the remote machine can act as the owner in
  Claude, and use some of Claude's tools on the desktop while the app is connected. A malicious project could take the
  sign-in ([Claude Code, "Development containers"](https://code.claude.com/docs/en/devcontainer)). Use it for the owner's
  own repos only.
- **The app brings its connectors.** They go through the desktop, not the proxy, so the allowlist doesn't cover them.
- **Two workspaces at once on the server, one on another machine, OpenCode's included.** `up` refuses the next one and names those
  that run. A project's OpenCode and Claude workspaces can be the two: each has its own checkout, network and volumes, so work
  moves between them as a branch.

## Which Claude sessions can move

From a look at the desktop's Claude sessions of the last ten days (2026-12-29):

| Kind of session | Moves? | What it needs |
|---|---|---|
| Public Node repos | **Now**, on the server | The app connected (above) |
| Work that ends in a push or a PR | Step 4 | The repo's key |
| Private repos | Step 4 | A key to clone with, and a one-time copy of data files that aren't in git |
| Python projects | Step 5, built | `uv` and Python 3.12 in the image, PyPI on the allowlist |
| Sessions that call a local model | Step 5, built | `agent claude --model`. Today they reach it over ssh to the server |
| Sessions started from the phone | Step 5, built | `agent claude phone`, and the owner's sign-in there, once. Today the desktop answers them |
| Video clips | Not yet | The footage is on the desktop's drives and the text reader uses node3's GPU. Needs a design of its own |
| Running the fleet (ssh to the machines, installs) | No | A container that holds those keys controls every machine, so it protects nothing |
| Windows builds, games, emulators, fixes to the PC | No | Windows itself |

**Before a project moves,** push or copy what only the desktop has. A workspace clones from GitHub, so uncommitted files and
unpushed branches stay behind.

## Sharing the server

- **Household chat:** it and `qwen3.6` swap on the GPU, as today. An agent and the chat used together keep swapping, so
  each waits for reloads.
- **Test windows and benchmarks:** `docker stop` the agent first. Its load and its requests would spoil the numbers.
- **After a reboot:** `restart: unless-stopped`, as the other containers. The server itself may need its power button after a
  power cut ([post-outage.md](post-outage.md)).

## The first trial

**Done 2026-12-28:** `qwen3.6` added "every weekday at 9am" to LFCbot's `/admin schedule` in 2.7 minutes, and closed two
review gaps in 1.4 more, with no help. It merged as LFCbot #186. Reconnecting from the phone (3) and a stop mid-task (4)
were not part of it. The test was:

1. `npm ci` and the test suite pass in the container before the agent starts, with the proxy as the only way out;
2. the agent delivers a branch the owner would merge, with no agent process on the desktop;
3. closing the terminal mid-task and reconnecting, from the desktop and then the phone, finds the session still going;
4. `docker stop` mid-task, then `docker start`, brings back the session and the uncommitted files;
5. from inside, a `git push`, the household's ports and another LAN address all fail.

## Keeping a checkout current

A workspace used to clone once and never fetch again. On the evening of 2026-12-29 Claude, asked for LFCbot's version,
answered 1.8.3 from its checkout; 1.9.0 had been tagged that morning. Now, without touching work in progress:

- **Look every time.** `up`, `attach`, `status` and the start of each Claude session run `agent-behind`: a `git fetch`, which
  changes no branch and no file, then one line such as "This checkout is 7 commits behind origin/main on GitHub".
- **Tell the agent.** Claude gets the line from a `SessionStart` hook in the image's managed settings
  ([Claude Code, "Hooks reference"](https://code.claude.com/docs/en/hooks)), OpenCode from a file its config names under
  `instructions` ([OpenCode, "Instructions"](https://opencode.ai/docs/instructions/)). Merging main stays part of the work.
- **Move only an untouched checkout.** On its first branch, with nothing uncommitted and no commits of its own, a checkout
  fast-forwards to main when the container starts, before the agent does.
- **A failed fetch stops nothing.** It gives up after 20 seconds and says that GitHub didn't answer.

## Steps

Each PR stays under about 400 changed lines and is useful without the next. Each merge, install or restart waits for the
owner's yes.

| # | Step | What it gives | Who |
|---|---|---|---|
| 0 | **Done 2026-12-28:** the server test, both workspaces on the server, the first trial | LFCbot in a container | |
| 1 | **Any host.** Settings in the images; `agent.sh --on <machine>`; limits per machine; `status` for all three. **Built 2026-12-29 and tried on the desktop.** Checkouts that say when they are behind main: built the same day, tried on the desktop | Goal 1 for the server and the desktop | agent |
| 2 | **One command on the desktop:** an `agent` PowerShell command that opens a project's OpenCode in its container, and prints the ssh entry for the Claude app. **Built 2026-12-29 and tried on the desktop** | Goal 2 | agent |
| 3 | **node3 joins.** Virtualization on in its firmware, at the machine, then Docker Desktop with WSL 3.0.3 or later; then a watcher that stops its workspaces when a game or a render starts (`Get-RunningGame` in `run-window.ps1` detects games) | Goal 1 for node3 | owner: firmware and Docker; agent |
| 4 | **Pushes and private repos:** `agent key <project>`. **Built 2026-12-30, not tried against GitHub** | Real work comes out; changing machine works | agent; the owner makes each key and LFCbot's rule |
| 5 | **More Claude sessions**, PublicMenace first: Python, the local model, a data folder, and sessions started from the phone. **Built 2027-01-01, not tried on the machines** | Goal 3 | agent; the owner signs in once |
| 6 | **Several at once.** Two on the server: **measured and built 2027-01-02**. Left: pick a free machine automatically | Flexible use of the fleet | agent |
| 7 | **Video:** a design, once 1 to 5 are in use | | agent and owner |

Step 3's install can happen at any time.

## Not checked yet

Tried in a cloud session with the real OpenCode 2.5.1 and a stand-in engine: model requests go through the proxy, a turn
finishes after its client is killed, and stop then start keeps the session and uncommitted files. The first install on the
server (2026-12-28, Docker 29.1.3) built the images, then stopped itself: Docker prints a missing gateway as `invalid IP`,
which the check took for an address. The second install, the same day, passed:

- from inside, the proxy refused `example.com` and the engine's `/models`, and the server's ports 22, 3000, 8090 and 9283,
  node3, and the bridge's IPv6 address were unreachable;
- `npm ci` 5 s, `tsc` 4 s, 1,068 LFCbot tests in 83 s; `qwen3.6` answered; the session survived a stop and start;
- with OpenCode open and idle, the agent used 266 MiB and the proxy 8 MiB.

On the desktop (2026-12-29, Docker Desktop 4.102, WSL 3.0.5, Git Bash) an OpenCode workspace passed the same checks as on the
server:

- the network is isolated, the proxy is the only way out, and both engines' `/v1/models` answered with the key;
- the images built in 55 s on an existing `dev-base:1`; `npm ci` 10 s, LFCbot's tests 30 s; `qwen3.6` on the server answered;
- the container peaked at 913 MiB, and the PC never had less than 5.8 GB of memory free.

**A closed window left its OpenCode screen running in the container,** about 150 MB each, because Docker doesn't end an
`exec`'d process with its terminal. `agent.sh` used to tidy up when it ended, but closing a window on Windows leaves it no
chance to. Now each `attach` holds a second connection to a guard in the container, which ends that window's screen, and no
other, when the connection ends. The agent's work is in the server process and goes on. Tried on Linux by killing the window's
processes, and by killing only its ssh connections. On the desktop (2026-12-29) closing a console window, a Claude app tab and
a Windows Terminal window each ended its screen within about 2 seconds, a second window stayed usable, and an idle one was
still working after 16 minutes. A connection that dies without closing is noticed only when sshd gives up on it.

**`agent` on the desktop** (2026-12-30, PowerShell 7 in Windows Terminal). In LFCbot's folder it remade the workspace on the
desktop, brought its untouched checkout to main, and opened OpenCode, which answered. By name, from another folder, it found the
running one and named the copy on the server. Asked for the server, where the Claude workspace runs, it refused in 2.6 seconds
and changed nothing there. Still open:

- **`agent` opening a workspace on the server from the desktop,** and one with Docker Desktop closed.

- **More of the Claude app.** On the server (2026-12-28) the workspace passed its isolation checks and LFCbot's 1,068 tests
  ran in 82 s. On 2026-12-29 the owner's app connected and answered a question about `/work`, so its install and
  sign-in work through the proxy. Not shown yet: an edit, the tests, or a session that outlives the app.
- **A key, against GitHub.** Tried 2026-12-30 on real Docker with a stand-in for github.com, and a stand-in for the proxy with the same
  list: a read-only, a wrong and a pushing key, a pushed branch, a refused `main`, and a private repo's first clone. GitHub's own
  answers to a token (what `agent key` reads) and its refusal of a workflow file are from its docs. An expired key shows as "GitHub didn't answer".
- **Python and the model, on the real machines.** Tried 2027-01-01 on real Docker with the real squid and a stand-in engine: PublicMenace's
  217 tests and its frontend's checks passed inside, `/v1/` answered with the key, and the engine's other paths, another port,
  `example.com`, and the engine in a workspace made without `--model` did not. The Claude image's ssh server, a private
  repo's clone and `copy` from Git Bash were not part of it.
- **Sessions from the phone.** Tried with a stand-in for `claude` and a real tmux, and the real 2.1.358 without a sign-in, which
  says it needs one. The sign-in, the two questions and the phone's own list need the owner.
- What an OpenCode server uses by itself, beside the tools. The test's container ran the tools only.
- Two agents that both use the server's model at once, and an agent beside the household chat.
- **`agent.sh --on`, on the real machines.** Tried 2026-12-29 with a container without Docker standing in for the desktop, on
  real Docker over ssh: both builds, `up`, `attach` and a closed terminal, `stop`, `status`, the Claude workspace's ssh
  login, and a stand-in engine on each of two addresses.
- **On Docker Desktop:** the Claude workspace, node3's model, and Docker over ssh to a Windows machine.
