# node3: llama-server

node3 (RTX 3080 FE 10 GB, Ryzen 9 5950X) is the fleet's run host first. This folder is its model-host half on
llama.cpp: "Replacing Ollama" Phase 5 in [`docs/roadmap.md`](../docs/roadmap.md), started 2026-10-31. Since Ollama was
removed from the fleet on 2026-11-21, llama-server is node3's only engine. (Ollama is still installed on node3 until the
owner confirms its uninstall; nothing uses it. After that change lands, node3 needs a `git pull` and a llama-server
restart: [`docs/roadmap.md`](../docs/roadmap.md) → "Ollama removed (2026-11-21)".)

| File | What |
|---|---|
| [`llamacpp/models.ini`](llamacpp/models.ini) | the router preset: `qwen3:8b` (same weights and sampling as the server's seat) and, since 2026-11-03, `qwen3.6:35b-a3b-coding` as a second agent seat loaded on demand (below) |
| [`scripts/start-llama-server.ps1`](scripts/start-llama-server.ps1) | registers the scheduled task `HomeLab-llamacpp` (starts at boot) and starts it; `-Lan` to listen on the LAN, `-Stop` to remove it |
| [`scripts/agent-yield.ps1`](scripts/agent-yield.ps1) | stops the coding agents' workspaces while a game or a render runs ("Hosting agent workspaces", below); `-Install`, `-Remove` |

## Install

The build is pinned: llama.cpp **b12977** (release v1.1.1), Windows CUDA 12.4. The server runs the same commit in Docker
(`server-cuda-v1.1.1`), so both hosts share one build. The v1.1.1 release itself carries no binaries; they are on the
[b12977 release](https://github.com/ggml-org/llama.cpp/releases/tag/b12977) (marked a prerelease there). Unpack both
zips into `C:\HomeLab\llama.cpp\b12977\`, after checking them against the digests GitHub publishes for them
(read 2026-12-11):

| Asset | sha256 |
|---|---|
| `llama-b12977-bin-win-cuda-12.4-x64.zip` | `0a95aeee1a1289fb88b982f40885d9a404a5d924d127c8f8b75e6242a24a9591` |
| `cudart-llama-bin-win-cuda-12.4-x64.zip` | `8c79a9b226de4b3cacfd1f83d24f962d0773be79f1e7b75c6af4ded7e32ae1d6` |

Then, from this checkout on node3: `pwsh -File node3\scripts\start-llama-server.ps1`.

The preset's `model` path is `C:\HomeLab\models\qwen3-8b.gguf`, a byte copy of node3's former Ollama blob made on
2026-11-21 (sha256 `a3de86…`, checked): the same bytes as the server's `qwen3:8b` seat (`models/server-seats.tsv`), so
a difference in results is the engine, not the weights. To add a model here, copy its GGUF into `C:\HomeLab\models`,
add a section to `llamacpp/models.ini` (explicit `c`), restart the task (below), and probe it on node3:
`.\tests\test-toolcalls.ps1 -Engine llamacpp -EngineHost http://127.0.0.1:8090 -Model <tag>`.

## `qwen3.6` as a second seat, on demand (2026-11-03)

The server's main seat also runs here, on the 3080: same weights, sampling and thinking budget, with `n-cpu-moe 32`
and a 4,096 batch, measured best (987 to 1,227 tok/s prefill, 64 to 68 decode; `docs/roadmap.md`). The GGUF is the
server's Ollama blob copied to `C:\HomeLab\models\qwen3.6-35b-a3b-coding.gguf` (21.7 GB; sha256 `d372de8e…`, checked
at both ends), because node3's Ollama never had `qwen3.6`.

Nothing holds the card between uses: the router loads the seat at a window's first request (about 7 s) and the
window unloads it when it ends. node3 is also the family's gaming PC, and their use wins: a window started with
`-YieldToGames` will not start while a game runs and ends itself when one starts
([`docs/unattended-window.md`](../docs/unattended-window.md) → "A window on node3's own GPU"). After a change to
`models.ini`, restart the service so the router reads it: `Stop-ScheduledTask HomeLab-llamacpp; Start-ScheduledTask
HomeLab-llamacpp`.

## On the LAN (the owner's step)

The task listens on `127.0.0.1` until a firewall rule lets the LAN in. Listening on `0.0.0.0` without one makes Windows
show a firewall prompt on node3's screen. In an elevated PowerShell on node3:

```powershell
New-NetFirewallRule -DisplayName "llama-server 8090 (LAN)" -Direction Inbound -Protocol TCP -LocalPort 8090 -RemoteAddress 192.168.1.0/24 -Action Allow
```

then `pwsh -File node3\scripts\start-llama-server.ps1 -Lan`. `profiles/dev-node3.sh` already points
`LLAMACPP_NODE3_BASE_URL` at `http://<NODE3_IP>:8090/v1`.

## Hosting agent workspaces (written 2026-12-30; nothing installed yet)

Step 3 of [`docs/agent-containers.md`](../docs/agent-containers.md). Steps 1 to 5 are the owner's, at the machine, signed
in to the Windows account that will run Docker. Each ends with a check; stop at one that fails. "Admin" is PowerShell 7
opened with "Run as administrator".

**What it costs the games.** WSL needs Windows' Virtual Machine Platform, one of two features
[Microsoft tells gamers they can turn off](https://www.tomshardware.com/news/microsoft-windows-11-gaming-boost-tips) for
speed. That article guesses 5 to 10% for the two together, from tests at Windows 11's launch; nothing was measured here. So
note one game's frame rate before step 1 and look again after step 3. To undo it: "Turn Windows features on or off", untick
Virtual Machine Platform, restart.

1. **Drive encryption first.** Admin: `manage-bde -status C:`. If it says "Protection On", have the recovery key at hand
   (it is in the Microsoft account), then run `manage-bde -protectors -disable C: -RebootCount 1`, which pauses it for one
   restart. A firmware change [can make Windows ask for that key](https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-R2-and-2012/dn383583(v=ws.11)).
   **Check:** the status says "Protection Off".
2. **Virtualization.** The board is an ASUS TUF GAMING X570-PLUS (WI-FI), firmware 5003 (read 2026-11-06). Restart and tap
   Delete. If the simple screen opens, F7 switches to Advanced Mode. Then **Advanced → CPU Configuration → SVM Mode →
   Enabled**, and F10 to save ([ASUS, AMD platform](https://www.asus.com/support/faq/1045141/)). Change nothing else.
   **Check:** Task Manager → Performance → CPU says "Virtualization: Enabled".
3. **WSL,** without a Linux distribution. Admin: `wsl --install --no-distribution`, then restart. **Check:**
   `wsl --version` says 3.0.3 or later (CVE-2026-112917); if not, `wsl --update`.
4. **The memory cap,** before Docker first starts. Without it WSL may take
   [half of the PC's memory and every CPU thread](https://learn.microsoft.com/en-us/windows/wsl/wsl-config):

   ```powershell
   Set-Content "$env:USERPROFILE\.wslconfig" "[wsl2]`nmemory=8GB`nprocessors=8`ngpuSupport=false"
   ```

   A workspace is limited to 6 GB and 4 CPUs, and no container here uses the GPU. **Check:** in step 5.
5. **Docker Desktop,** from [Docker's page](https://docs.docker.com/desktop/setup/install/windows-install/): the per-user
   install, with WSL 2. Accepting its terms is the owner's. Leave "Start Docker Desktop when you sign in" off for now.
   **Check:** `docker run --rm hello-world` prints its greeting, and `docker info --format "{{.MemTotal}}"` is a little
   above 8,000,000,000, not 16,000,000,000.
6. **From the desktop** (an agent can do this): `ssh -o BatchMode=yes node3 docker version` and
   `ssh -o BatchMode=yes node3 wsl --version` both answer. If one is "not recognized", restart node3: its ssh service
   may still have the `PATH` from before the install.
7. **The watcher** (below), then the first workspace: `agent.sh --on node3 build`, then `up`. Each waits for the owner's yes.

**Making way.** Games, renders and the family win over an agent:

| When | What happens |
|---|---|
| A Steam game, Guild Wars 2 or `ffmpeg` runs, or another Windows account is signed in | `agent-yield.ps1` stops every workspace within about 15 s, and again if one is started meanwhile. Checkout and sessions are kept; the turn in progress is lost |
| It ends | Nothing starts by itself. `agent <project>` opens the workspace again |
| node3's own `qwen3.6` seat is loaded | Both run: about 15.6 GB for the seat and at most 8 GB for WSL, of 32 GB (arithmetic, not measured) |
| A test window or a benchmark | Stop the workspace by hand first, as on the server |

- **Install the watcher** at the machine, in admin: `pwsh -File node3\scripts\agent-yield.ps1 -Install`. It runs while that
  account is signed in, which is also the only time Docker Desktop runs.
- **A game outside Steam** is seen only by its process name. Add it: `-Install -GameProcesses "Gw2-64,Gw2,<name>"`.
- **Only the workspaces stop, not Docker.** Its virtual machine stays, and
  [Docker's Resource Saver doesn't shrink it on WSL](https://docs.docker.com/desktop/use-desktop/resource-saver/). On the first
  try, read what `vmmemWSL` holds in Task Manager a few minutes after a stop. If that is more than about 2 GB, have the
  watcher run `docker desktop stop` as well.
- **Not tried on Windows yet:** the scheduled task, a real game, and Docker over ssh to this machine.

## Measured (2026-10-31, `qwen3:8b`)

| Check | llama.cpp b11562 (measured 2026-10-31) | Ollama 0.40.4 (same host, same weights) |
|---|---|---|
| tool-call probe (`tests/test-toolcalls.ps1 -Engine llamacpp`) | PASS, 15.4 s | PASS (2026-09-20, on 0.34.x) |
| over-long request (`tests/probe-overflow.ps1`, ~42,600 tokens at 32,768) | **EXPLICIT-ERROR**: HTTP 400, which OpenCode classifies as a context overflow | SILENT-TRUNCATION: evaluated 16,386 tokens (38%), no error (2026-10-14) |
| prefill / decode at 3k, 16k, 30k tokens (`tests/bench-speed.ps1`, 2 reps) | 4,290 / 3,454 / 2,820 · 97.8 / 72.8 / 57.1 tok/s | 4,237 / 3,405 / 2,777 · 97.2 / 73.1 / 57.1 tok/s |

Rows: `tests/results/toolcalls-summary-llamacpp.tsv`, `tests/results/overflow-probe.tsv`,
`tests/results/bench-speed.tsv`.

## Working on node3 over ssh

Moved here from `AGENTS.md` on 2026-11-24, verbatim. Each was a real, repeated mistake.

- Its ssh shell is **cmd**. `;` does not separate commands (it reached a script as `-Apply;`), and nested quoting
  breaks. Copy a script with `scp` and run it with `pwsh -NoProfile -File <script>`. A script piped into
  `pwsh -Command -` can fail without a word.
- Use `ssh -o BatchMode=yes` (also as `GIT_SSH_COMMAND`) for anything that could prompt; give the command
  `< /dev/null`.
- A one-shot scheduled task (S4U) has none of the user's session environment. Set every variable the run needs:
  `LLAMACPP_SERVER_BASE_URL` (OpenCode's provider reads its `baseURL` from it). Without it all of `real-01`'s attempts
  were "infrastructure". Launch the **running** pwsh (`(Get-Process -Id $PID).Path`, as `run-window.ps1 -Detach`
  does): a Store update can stage a newer build that a task cannot start yet (`0x80070005`).
- Remove a one-shot task, and any worktree a session made, when its run is over; seven had piled up by 2026-11-02.
- Git there is described below, in "Git on node3".

## Git on node3 (2026-11-02)

- **`C:\HomeLab\repos\HomeLab`** (public): pulls over https with no credentials. node3 never pushes it.
- **`C:\HomeLab\repos\HomeLab-private`**: `origin` is `git@github-homelab-private:mkane848/HomeLab-private.git`, an
  alias in `~/.ssh/config` for `github.com` with `~/.ssh/id_ed25519_homelab_private` only (`IdentitiesOnly yes`). That
  key is a **deploy key on `HomeLab-private` with write access**, nothing else; node3's own `id_ed25519` is untouched.
  The key has no passphrase, so unattended windows can push. Commits are authored `mikek` (set in this repository only).
- **Why not https:** Git Credential Manager stores its login in the Windows credential vault, which an ssh session can
  neither read nor prompt for, and every unattended run reaches node3 over ssh.
- **What changed:** node3's repos were imported from git bundles on 2026-10-13 with no GitHub credentials and pushing
  disabled (`remote.origin.pushurl = https://push-disabled.invalid/`, `docs/roadmap.md`). The owner lifted that for
  `HomeLab-private` only, so a window's results are committed where they are made. Test runs still cannot push: the
  harness rewrites every push inside a run (`Set-NoPushEnv` in `tests/test-tasks.ps1`).
- **Over ssh, use `ssh -o BatchMode=yes`** for anything that might prompt (`GIT_SSH_COMMAND`), and do not chain
  commands with `;`: node3's ssh shell is `cmd`, which passed `-Apply;` to a script as one argument (2026-11-02). A
  script copied over with `scp` and run with `pwsh -File` reports its errors; one piped into `pwsh -Command -` can fail
  silently.

## Known gaps

- **The harness's GPU-placement check does not work against node3's llama-server.** `Get-EngineGpuPlacement` in
  `tests/engines/llamacpp.ps1` runs `nvidia-smi --query-compute-apps=pid,used_memory` and `ps -eo pid,args` over ssh:
  `ps` is Linux-only, and on Windows (WDDM) `nvidia-smi` reports every process's memory as `[N/A]`. A run against
  `llamacpp-node3` records placement `unchecked` (a WARN, not a grade). A Windows branch would read process command
  lines through CIM and the card's total `memory.used`.
- The two engines share the 10 GB card. Unload one before loading a seat on the other.
