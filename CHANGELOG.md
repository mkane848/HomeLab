# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

- **desktop: `agent key` works from Windows (2027-01-02; not tried on the desktop).** It stopped with "curl: (43)": Git Bash's curl is a
  Windows program and was given `/dev/null` as a path. An empty paste now says so and names Ctrl+Shift+V, and a workspace that
  can't clone for want of a key says that instead of showing git's error.
- **fix: `agent claude --model` in a project's folder, or with its name, now gives the workspace the models (2027-01-01).** It was
  dropped on the way: only `agent claude --model up` worked.
- **server: two agent workspaces can run on the server at once (2027-01-02; not deployed).** OpenCode's and Claude's count together,
  so LFCbot's can stay open beside another project's. Two busy ones slowed `qwen3.6` by 6 to 8% (`docs/agent-containers.md`, "Two at
  once"). node3 and the desktop still take one. `up` now also refuses when Docker doesn't say what runs. Only `agent.sh` changed, so an
  updated checkout is enough: no `build`, and no workspace is remade.
- **server: `agent claude phone <project>` lets the owner start a workspace's Claude sessions from the phone (2027-01-01; not deployed, not tried
  signed in).** Remote Control runs in the workspace, so the desktop can be off. The owner signs in once. It starts again after a
  network outage and with the workspace, until `off`. An existing workspace needs `claude build`, `remove`, `up` first.
- **server: a Claude workspace can hold a Python project that uses the local model (2027-01-01; not deployed, not tried on the machines).** For
  PublicMenace. `uv` and Python 3.12 are in the agent image, and PyPI is on both proxies' lists. `agent claude --model` gives a new
  workspace the engines and the fleet key; without it a Claude workspace has neither, as before. `agent claude copy <project> data`
  puts in a folder that git leaves out, and never a `.env`. An existing workspace needs `build`, `remove`, `up` for Python.
- **server: `agent key <project>` gives a workspace a GitHub key for its repo (2026-12-30; not deployed, not tried against GitHub).** The owner
  makes the token and pastes it in the terminal; it goes into that workspace's volume and nowhere else. A key that can push is
  taken only when `main` needs a PR and the owner can't skip that. A private repo asks for its read-only key before the first
  clone. In the workspace, `pre-push` stops slips: `main`, tags, deletions. An existing workspace needs `build`, `remove`, `up` first.
- **server: a workspace's log says how its checkout is after it moved to main (2026-12-30).** It said "Nothing was merged into
  it" just before the move. The agent's own note was right. Existing workspaces get it with `build`, `remove`, `up`.
- **desktop: `agent` opens a project's OpenCode in its container (2026-12-29; tried on the desktop 2026-12-30).** Run in the project's
  folder, or with its name. It finds the workspace on the server, the desktop or node3, or makes one on the server.
  `agent claude ssh <project>` prints the entry for the Claude app. It comes with `opencode-profiles.ps1`, so a `$PROFILE`
  that has the `opencode <profile>` line needs only an updated checkout. `agent.sh` takes `--on` anywhere in a command, and a
  machine without the images says so.
- **server: a workspace says when its checkout is behind main (2026-12-29; not deployed).** `agent-behind` fetches when a
  workspace starts, on `agent.sh attach` and `status`, and at the start of each Claude session, and tells the agent. A
  checkout nobody has worked in moves to main; any other stays. An existing workspace gets it with `build`, `remove`, `up`.
- **server: agent workspaces on any machine (2026-12-29; tried on the desktop, not deployed).** `agent.sh --on
  server|desktop|node3` works through Docker over ssh, `status` shows all three, and OpenCode can use the engine on the
  server or on node3. On Docker Desktop, `up` needs WSL 3.0.3 or later (CVE-2026-112917). The settings are now in the
  images, so **after updating the checkout, `build`, then `remove` and `up` an existing OpenCode workspace**: an old one
  would read the new config with the old proxy. Volumes are kept, and a Claude workspace can stay as it is. Closing a
  window no longer leaves its `attach` screen running in the container.
- **docs: the container plan covers all three machines (2026-12-29; nothing installed).** `docs/agent-containers.md` now
  plans OpenCode and Claude workspaces on the server, node3 and the desktop, with the model chosen separately. It says which
  Claude sessions can move, how work is pushed, and the steps in order. The first trial's result is recorded,
  the Claude app's first connection too, and step 1 now has checkouts say when they are behind main.
- **server: a Claude Code workspace beside the OpenCode one (2026-12-28; not deployed).** `agent.sh claude ...` runs
  `claude-<project>`: the agent container's network and limits, its own checkout and home, and Anthropic's hosts on the
  allowlist instead of the engine. The Claude app on the desktop works in it over ssh with no port opened. It shares the
  one-agent-at-a-time limit. Step 4 of `docs/agent-containers.md`.
- **server: closing a terminal ends its OpenCode screen (2026-12-28).** A dropped ssh left it running in the agent's
  container. `agent.sh attach` now ends its own and leaves the agent and other terminals alone. LFCbot's container is
  installed on the server; `docs/agent-containers.md` has the results.
- **server: the everyday agent container's files (2026-12-28; not deployed).** `server/docker/agent/` (compose, proxy
  allowlist, OpenCode config) and `server/scripts/agent.sh`, step 1 of `docs/agent-containers.md`. The agent's network is
  internal and isolated, because `internal` alone let a container reach its host's ports. `tests/test_agent_stack.py`
  runs in CI.
- **docs: a plan for everyday coding agents in containers on the server, off the desktop (2026-12-28; not built).**
  `docs/agent-containers.md` records the test that picked the server over node3: LFCbot's suite and `tsc`, looped in a
  2-CPU, low-priority container, cut `qwen3.6`'s decode by 4.4% at 3,000 tokens and 2.4% at 30,000 (4 CPUs: 8.7% and
  14.8%), against a limit of 15% fixed before the run. It also covers what goes into the container, how a session is
  started and resumed, the first trial and the steps. `docs/target-setup.md` keeps its rule against CPU work on the
  server, with this one exception; `docs/hardware.md` and `docs/plan.md` are updated to match.
- **docs: the Qwen4 comparison is recorded and closed; qwen3.6 stays the coding seat (2026-12-26).**
  `docs/qwen4-comparison.md` has the method, the settings of all three runs, the results and what they do not show;
  verdict rows are in `tests/results/qwen4-comparison/runs.tsv`. Milestone step 8 leaves `docs/plan.md`. No deployed
  setting changed.
- **server: the Qwen4 candidate seat moves to `n-cpu-moe` 18 with a 4,096 batch, from 30 at the default batch (2026-12-25;
  repo side only, not deployed).** The first tool-call probe passed on b12977 (`write_file` with the right arguments).
  Swept on the server with `tests/bench-speed.ps1`: at 30k tokens, 18 with the 4,096 batch reads 2,945 to 2,952 tok/s and
  decodes 49.4 with 930 MiB of VRAM free; 15 at batch 512 reads 1,164 to 1,172 and decodes 52.6 to 53.4; 30 at batch 512
  reads 583 to 590 and decodes 37.2 to 37.8. The first 4,096 run at 18 ran beside ffmpeg renders on the host and its rows
  are marked `CONTAMINATED`. The 512 sweep did not check for renders. qwen3.6 drafts with MTP and Qwen4 does not. Whether
  30 GB of RAM is enough for a long agent task is not settled by these short filler prompts.
- **docs: `docs/plan.md` brought up to date from the repo's records to 2026-12-18 (2026-12-25).** Milestone steps 2 to
  4 marked partly done with what each record shows (b12977 on both hosts, the server redeployed with #305, the
  2026-12-17 key rotation's 401/200 on both engines) and what is not recorded (the server reboot, node3's pull and
  OpenCode update, `sync-opencode.ps1`, `test-toolcalls.ps1`, the firewall rule). The Ollama row's server part is
  done (#284 closed); the owner's engine-key step becomes "record the rollout"; Health and Meals are listed as
  installed, with their remaining steps in #289 and #290. `docs/roadmap.md`'s Ollama section logs the server's
  volume deletion. Not a fresh check of the hosts.
- **fix: Meals picks `shopping_for` for "what do we need from a store?" (2026-12-18).** Live, 6/15 -> 14/15; entry in
  [docs/household/CHANGELOG.md](docs/household/CHANGELOG.md).
- **docs: the server's model swaps, measured live (2026-12-18).** After #305 was deployed: the router measured all eight models in about 6 s at start. The chat swapped in over the coding seat in 9.9 s, and the coding seat swapped back in 14.4 s (0.3 s once loaded). A chat question sent during a long coding answer waited for it (11.5 s), then swapped: 21.3 s in all. No out-of-memory errors. qwen3.6 loads alone with a "projected to be short" warning, so it unloads anything else first, the CPU 3b included. `docs/plan.md` and `docs/reference/gotchas.md` carry the numbers.
- **fix: the weights check hashes every file of a split GGUF (2026-12-16).** The Qwen4 seat loads three files, but `models/server-seats.tsv` pinned only the first (10 MB), so `llamacpp-check.sh --hash` never read the other two (33 GB). A seat's `weights` now pins one sha256 per file, in order, comma-separated; the static check FAILs when the count differs from the files the name implies (`-00001-of-00003.gguf`), and the weights check reads and hashes each one. Run on the server: all three Qwen4 files match, 0 FAIL, 31 OK. `test_llamacpp_check.py` 37 (six new), mutation-checked two ways (the count rule, hashing only the first file), each red.
- **tests: the Homies' live check, part 2 (2026-12-16).** It asks each Homie its questions through Open WebUI; entry in
  [docs/household/CHANGELOG.md](docs/household/CHANGELOG.md).
- **feat: `desktop/scripts/rotate-llamacpp-keys.ps1` replaces the llama-server API keys (2026-12-17).** `-Key fleet|household|both`, with `-DryRun`, run from the desktop with no sudo. The fleet key changes on the desktop, node3 (task restarted) and the server's first key line. The household key changes in the server's second key line, in `LLAMACPP_HOUSEHOLD_KEY`, and in Open WebUI's stored connection (set through its admin API). Each key is proved afterwards: 401 without it and 200 with it on both engines, and Open WebUI lists the models through its connection. The `*.old` copies are kept until then. No key is printed or put on a command line; the fleet key reaches the server inside the script ssh reads from stdin. Tested: a dry run against the live hosts; the server step in a sandbox on the server (dummy keys, stand-in docker/curl/python3: both keys, fleet only, a malformed key refused before any write); the desktop checks and node3's backup commands on the current keys. PowerShell ends what it pipes to ssh with CRLF, so the script's last line is a comment that takes the stray CR. Why now: a debugging script printed both keys into a session transcript on 2026-12-17. `docs/engine-api-keys.md` -> "Rotating a key" has the steps and the undo. **Run for real the same day (`-Key both`, engines idle):** every check passed. Afterwards, one question to `qwen3-vl:A3B` through Open WebUI answered, and no `*.old` copy remained.
- **tests: the Homies' live check, part 1 (2026-12-16).** `server/household/homies_live_check.py` and its CI test;
  entry in [docs/household/CHANGELOG.md](docs/household/CHANGELOG.md).
- **feat: the server's router swaps models by GPU memory (2026-12-18).** `--models-memory-margin 1024` in `docker-compose.llamacpp.yml`. The household chat (`qwen3-vl:A3B`, ~14.1 GB) and the coding seat (`qwen3.6`, 14.7 GB) cannot share the 16 GB card, and the router unloaded by count only (`--models-max 2`), so the second big model failed with "cudaMalloc failed: out of memory" (2026-11-26, and `qwen3-vl:8B` on 2026-12-17). With the margin, llama.cpp v1.1.1's router measures each model's real VRAM once, then unloads the least recently used idle model until the new one fits with 1 GiB free; a busy model is never unloaded, and the request waits ([server-models-sched.cpp at v1.1.1](https://github.com/ggml-org/llama.cpp/blob/v1.1.1/tools/server/server-models-sched.cpp)). It does not count host RAM, so `--models-max 2` stays as the RAM cap. Cost: the first answer after a switch waits for a reload, and an unloaded coding seat re-reads its context. `test-llamacpp-stack.ps1` pins the flag (red with it removed or at 0). Owner's choice: swap automatically, server only (node3 unchanged).
- **docs: the server's Ollama volume is deleted (2026-12-16).** `docs/plan.md`'s Ollama row; the Health and Meals
  install notes are in [docs/household/CHANGELOG.md](docs/household/CHANGELOG.md).

- **ci: CodeQL scanning and a security policy (2026-12-12).** `.github/workflows/codeql.yml` scans the Python scripts on pushes to `main`, on PRs and weekly (CodeQL has no PowerShell or shell support, so `checks.yml` stays the gate for those). `SECURITY.md` asks for reports through GitHub's private vulnerability reporting, which has to be switched on in the repo's settings for its link to work. Part of the repo settings baseline shared with KaneEnabler, ASoHaVCompanionApp and lfc-bot.
- **ci: Actions moved to their current majors, and Dependabot keeps them there (2026-12-12).** `checks.yml` now uses `actions/checkout@v7`, `setup-node@v7`, `setup-python@v7` and `upload-artifact@v7` (were v4, v4, v5 and v4); the inputs it passes are unchanged in each. `.github/dependabot.yml` opens one grouped PR a week for the Actions only. OpenCode, ripgrep and Node 24.18.0 stay pinned by hand. Checkout v6 and later keep the git credential in a file under `$RUNNER_TEMP` instead of `.git/config`; this job sets `persist-credentials: false` on the Linux side only, so the Windows guards that build throwaway repos are the ones to watch on this PR's run.
- **fix: `test-profiles.ps1` sends the fleet key to LAN hosts and reports a 401 as a FAIL (2026-12-11).** Once the engines required a key, its host check read the 401 as "unreachable", skipped the host and the `-Reliability` canary, and printed SKIP, so the live half of the guard silently stopped running. It now sends the key from `Get-LlamacppHeaders` to loopback, private-address and bare-name hosts only (never a hosted provider's URL), and a 401 is a FAIL naming `docs/engine-api-keys.md`. `test-llamacpp-auth.ps1` pins it against its keyed fake host and checks that every call in the script sends the header; four mutations turn it red. Run live on the new b12977 hosts with OpenCode 2.5.1: the canary passes on the server's qwen3.6 and node3's qwen3:8b.
- **docs: `docs/plan.md` gets a current milestone, "the fleet as a usable code implementer" (2026-12-11).** Eight steps (the first, merging the llama.cpp, OpenCode and Qwen4 PRs, is done) to a first real task delivered by the fleet with a verdict; each has an owner and a proof. Qwen4 is a side comparison, not a gate.
- **Qwen4-35B-A3B added as a candidate seat on the server (2026-12-11; not probed, not loaded).** A `models.ini` section (`qwen4-35b-a3b`, `c` 65536 as qwen3.6, the model card's thinking-mode sampling, `n-cpu-moe 30` as a starting value), a `server-seats.tsv` row and an OpenCode entry. ggml-org's Q4_K_M GGUF, three shards (~33 GB) downloaded to the server's `~/models`, all three sha256 recomputed there and equal to Hugging Face's. It needs llama.cpp b12969 or later, so it waits on the v1.1.1 pin. Only shard 1 is pinned in the seat table, since the checker hashes the file `model =` names.
- **OpenCode pinned to 2.5.1 (npm `@opencode/cli`, 2026-12-09), from 2.3.2 (2026-12-11).** CI's install, the attempt image's `OPENCODE_VERSION`, `attempt-dryrun.ps1`'s default, and the version gates in `test-read-budget`, `test-agent-shell`, `test-agent-tools` (`AgentToolsCheckedVersionV2`) and `test-agent-opencode-v2`. Run live against a real 2.5.1 on the desktop: those four guards pass. The ripgrep lookup in `binary.ts` was refactored (a bundled rg that release builds may embed), so only the live check vouches for it. The desktop and node3 are still on 2.4.4 and 2.4.2 and read as "not checked" for the ripgrep step until they update.
- **llama.cpp pinned to v1.1.1 (build b12977), server and node3 (2026-12-11; repo side only, not rolled out).** The server's image is `server-cuda-v1.1.1@sha256:e401af28…` (CUDA 12.8.1, as before; ghcr no longer tags every build as `server-cuda-bNNNNN`); node3's `$Build` and zip sha256 are b12977's. Both hosts run one commit, so the move is one era. b12977 carries Qwen4's `qwen4_moe` (merged in b12969). v1.0's security changes and v1.1.1's shell-tool tasks sit behind `--tools`, which no launch line passes (`docs/engine-api-keys.md`). The `gpt-oss` template is byte-identical at b11561 and v1.1.1.
- **docs: plan's "In flight" rows updated from a read-only fleet check (2026-12-11).** Ollama's `docker_ollama_data` volume still on the server and its app still on node3; OpenCode live configs still 1.x on the desktop and node3; node3 and the server behind `main`; the server host's NVIDIA driver needs a reboot.
- **docs: AGENTS.md checked against Factory's AGENTS.md guide again (2026-11-28).**
  - **A "Project layout" section,** the guide's repository map: one line per top-level folder, and the root files. The
    "Where things are" table maps the docs, not the code.
  - **The vendored `AGENTS.md` files under `skills/`** are said to be upstream guidance for that skill, not this repo's
    rules. An agent that discovers nested instruction files would otherwise read React rules as project rules. They are
    not renamed: `skills/vercel/react-best-practices/SKILL.md` links to its own `AGENTS.md`.
  - **Two history-only phrases trimmed** (when the reference moved, the repo's pre-git days). The guide keeps history out
    of AGENTS.md, and this file says so itself.
  - **`docs/reference/guards.md`:** the Windows CI job runs OpenCode 2.3.2 since #265, not 1.19.5.

- **desktop, tests: step 1 of containerised runs, the attempt image and a dry run with no model (2026-11-28; the
  owner's go, ahead of the pilot).** `docs/container-runs.md` → "Building it".
  - **`desktop/docker/attempt/attempt.dockerfile`:** `FROM dev-base:1`, `@opencode/cli` 2.3.2, ripgrep 14.1.1 checked by
    its published sha256, corepack, the `attempt` user (uid 1001), and `/work` and `/cache` owned by it.
  - **`desktop/scripts/attempt-dryrun.ps1 -Task <id>`:** the harness's own sealed bundle, cloned into a per-attempt
    volume. Then install, and the baseline with `--network none`, and the same into a bind mount for the timing
    question. Every phase: memory, cpus, 1024 pids, no capabilities, no-new-privileges, a read-only root, tmpfs.
    Writes `report.json`.
  - **Run in a Linux cloud session** on two fixture tasks (npm, and pnpm through corepack): versions read from inside,
    the checkout sealed, install and baseline passing, grading with no network. Not yet on a real task or on Docker
    Desktop. The volume-against-bind-mount question needs the desktop.
  - **Tests:** `tests/test-attempt-dryrun.ps1` (31 checks, three mutations) runs the script against a stand-in `docker`.
    It checks every phase's flags, that no secrets folder, ssh folder, home folder or task repo is mounted, the phase
    scripts, and the report.
  - **The harness is unchanged:** `-Isolation container` is step 2.

- **docs: a checklist for after a power cut (2026-11-28, after the outage of 2026-11-27).** `docs/post-outage.md`, linked
  from AGENTS.md's "Where things are".
  - **What comes back by itself** (the outage of 2026-11-27, owner): node3 did, and the desktop did not. The server
    stayed off this time but has come back by itself before, so its "Restore after AC Power Loss" value is not known; a
    dated note in `docs/server-recovery-cpu-led.md` says so. Docker, `llamacpp-server` and the household containers start at
    boot. node3's `HomeLab-llamacpp` task starts at boot with nobody signed in.
  - **What to check on each machine:** `status.sh` (including the GPU inside the container), failed units, the household
    containers, the firewall unit if installed, the missed 03:15 backup, node3's task and `/health`, then
    `tests\test-profiles.ps1`.
  - **What happens to running work:** a window on node3 ends with no resume (`-FillTo` re-runs what is missing). The
    server's watchdog is gone, but a new `up` works. A stale window lock holds an old pid.
  - **Open, the owner's choice:** read and record the server's power-loss setting, and the desktop's.

- **tests, desktop: check a planner's set before use, with no solution (2026-11-27; plan item 4, the planner experiment's
  "What to change" item 3). Built and guarded, not yet run live.**
  - **`Get-PlannerSetUsability`** in `tests/test-tasks.ps1` judges one run of the task's test command with the set on the
    untouched base: `ok`, `not-loaded` (vitest's failed suite), `not-found` (no test file, outside `testDir`, or skipped by
    the command's path filters, read by `Get-VitestFilters`), `passes-on-base`, `fails-elsewhere` or `error`.
  - **`-DryRun -AcceptanceDir <set> -SetCheckOnly -SetCheckOut <json>`** runs only that check. It touches neither the
    hidden tests nor `acceptance.solution`, and writes no `planner-sets.tsv` row. A plain `-DryRun -AcceptanceDir` prints
    the verdict beside its two points.
  - **`run-planner-local.ps1 -CheckManifest <manifest>`** checks each gate set it collects. A set that is not `ok` gets one
    follow-up in the same session with what the check saw (`-SetRetries 0` turns it off), then is collected and checked
    again. `<task>.json` records `setCheck` and `usable`, and the set is kept either way.
  - **Why the filters:** most tasks' commands name their test files (`npx vitest run src/routes/combat.test.ts`). A set
    file at any other path is never run. vitest 5.0.1 lists only failing files, so the output alone cannot show a
    passing file was run.
  - **Tests:** `tests/test-planner-set-check.ps1` (55 checks, four mutations). It runs the verdicts on real output of
    vitest 2.1.9 and 5.0.1 (16 cases, `tests/fixtures/vitest-planner-sets/`, with the recipe), runs the harness end to
    end on a stand-in repository, and runs the follow-up logic with stand-ins. `test-show-acceptance` and
    `test-planner-local` give the same results as on `main`.
  - **Not done:** a live planner round with `-CheckManifest`, which needs the private packs, the task manifest and a model.
    The frontier planner (`run-planner.ps1`) gets no follow-up; its sets can be checked with the harness command.

- **opencode, tests: the config templates in OpenCode 2.x's own keys (2026-11-27; migration step 5.1).**
  - **`opencode/global/opencode.jsonc`:** `providers` with `package` and `settings`, `capabilities`, `cost.cache`, the
    `permissions` array, `plugins`, `update`, and `agents.title.model` for `small_model`. Each is the key 2.x's own
    v1 migration writes (`@opencode/core` 2.3.2, `ConfigMigrateV1`/`ConfigNormalize`). The comments were rewritten to
    match, including the MODEL ENTRY SCHEMA block. 2.x reads a missing `{file:}` as an empty key, where 1.x refused
    the config.
  - **One change in behaviour:** `autoupdate: "notify"` became `update: "disable"`, as the plan said.
  - **`opencode/project-override/opencode.jsonc`:** the examples use `mcp.servers`, a list for `skills`, and the title
    agent. A server is switched off by repeating it with `"disabled": true`: 2.x drops 1.x's bare
    `{ "enabled": false }`, so the old advice did nothing on 2.x.
  - **Checked with 2.x's own normalizer** (`ConfigNormalize` from `@opencode/core` 2.3.2, run under Bun): the old and
    new templates give the same config, leaf for leaf, except `update`. The `opencode` binary was not run.
  - **`tests/check_config_drift.py`** reads `providers` and gains `opencode-v1-key` (a 1.x key in either template) and
    `opencode-capabilities` (a llama.cpp model without `capabilities.tools`/`input`). Nine new unit tests in
    `tests/test_config_drift.py`, one of them on the false-positive side. Both rules were mutation-checked: with each
    disabled, its tests failed (6 and 1), and the file was restored byte-identical.
  - **`tests/test-profiles.ps1`** reads the live config in either key set (`Get-ConfigProviders`,
    `Get-ProviderBaseUrl`, `Test-ModelToolCapable`), since a host keeps the 1.x keys until it re-syncs. New guard
    `tests/test-profiles-config.ps1` (19 checks, three mutations).
  - **Docs:** `docs/reference/config.md`, `opencode/README.md`, three gotchas, the migration doc's step 5.1 with the
    key map, the plan, and two sources in `docs/references.md`.
  - **The owner's step is unchanged:** pull and re-run `sync-opencode.ps1` on the desktop and node3, then
    `tests\test-profiles.ps1 -Reliability`. OpenCode 1.x does not know these keys (not tried on 1.x); every host runs 2.3.2.

- **docs: the OpenCode 2 cutover is merged (2026-11-26).**
  - #265 was merged after the owner said node3 runs `@opencode/cli@2.3.2` (migration step 5.3). CI was green on its
    head, which held all of `main`.
  - The migration doc (3.7, 5.3), the roadmap and the plan say so. Steps 3.7 and 5.3 are marked done; 5.3 is the
    owner's word, since a cloud session cannot reach node3.
  - **What is left before 2.x is fully live:** the owner pulls `main` and re-runs `sync-opencode.ps1` on the desktop
    and node3, then `tests\test-profiles.ps1 -Reliability` on both. Then an agent does step 5.1 (the native 2.x
    template) and 5.4 (the era marker).

- **tests, opencode: the OpenCode 2 cutover (2026-11-24; migration steps 3.7 and 4.3, and the plugin half of 5.1). Held
  until node3 runs 2.3.2.**
  - **CI installs `@opencode/cli@2.3.2`.** 2.x is published under that name; `opencode-ai` stops at 1.19.x.
  - **The template lists one plugin, the 2.x `read-budget` directory.** 2.x loads only directory plugins.
  - **`compaction-continue.js` is retired**, with `tests/test-compaction-plugin.ps1`, `.mjs` and `-live.mjs`. 2.x goes
    on after compacting by itself (step 4.1), and the plugin never loaded on 2.x.
  - **The live sections of `test-agent-tools` and `test-agent-shell` accept 2.3.2:**
    - the tools check matches the 2.x wording ("the rg opencode 2.x uses", "ripgrep not found");
    - the shell check reads the config through `Get-AgentConfig`, because 2.x's `debug config` is a list of sources.
  - **Checked against the real 2.3.2 here** (installed in the session's scratch folder, with the owner's go):
    - `--standalone debug config` keeps an `OPENCODE_CONFIG_CONTENT` `shell` as a document source;
    - `Get-AgentConfig` returns the wanted pwsh inside `Start-AgentRunEnv` and nothing outside it;
    - `test-read-budget-live.mjs` with the 2.x directory plugin passes its 20 checks inside `opencode serve`;
    - `test-read-budget.ps1`'s unit runs pass.

    The stand-in sections of these guards use Windows `.cmd` shims, so Windows CI is where they run.
  - **Merge order:** the owner upgrades node3 (step 5.3), then this merges. On 1.19.5, a directory plugin would not
    load.

- **tests: one shared `Check` for the guards (2026-11-25; the 2026-11-09 audit's "One shared helper for the guards").**
  - **`tests/lib/guard.ps1`** defines `Check <name> <actual> <expected>`: a PASS/FAIL line, with a failure counted in
    the guard's own `$script:fail`. 47 guards carried a byte-identical copy. Each now dot-sources the file in the same
    place, a 5-line function becoming 1 line, and nothing else changed. The swap was an exact-text replacement,
    asserted to occur once per file, keeping each file's line endings: two guards have mixed endings on purpose.
  - **Kept their own `Check`:** the 11 guards whose version differs, by extra context or another format.
    `test-context-events` has no `Check`.
  - **A broken helper cannot pass quietly.** The guards with `# mutation:` headers that use it, run by
    `run-mutations.ps1` in CI, would go SURVIVED if `Check` stopped counting failures.
  - **Verification:**
    - The whole suite (`tests/run-guards.ps1`) ran on Linux, on this branch and on a fresh `origin/main` worktree.
      Per guard, the verdict and PASS/FAIL counts match for 57 of 58. The odd one, `test-clean-recheck`, failed one
      check on `main` because the two runs were in parallel; run alone there it passes 14 of 14, as on this branch.
    - Every `.ps1` in `tests/` parses.
    - `make-reference.py --check`.

- **tests: a guard for `pull-household-backup.ps1` (2026-11-25; the 2026-11-09 audit's item).**
  - **The desktop's nightly copy of the server's household backups had no guard,** because it needs ssh. A silent
    success that copied nothing, or kept an empty file as a backup, would be found only on the day the copy was needed.
  - **`tests/test-pull-household-backup.ps1`** runs the real script in its own pwsh. Its PATH holds stand-in `ssh` and
    `scp` and no real ones (checked before any case). They serve a fake remote folder, log every call, and can fail or
    deliver an empty file. 23 checks:
    - the newest of each prefix is copied, byte for byte;
    - a second run copies nothing;
    - no tracker backup is an error; no chat backup is not;
    - ssh, or an scp, failing is an error;
    - an empty copy is refused, and nothing stays under the backup's name;
    - `-Keep` prunes each prefix on its own;
    - every call is in batch mode, and ssh has `-n`.
  - **Its two header mutations** (the empty-file refusal, the missing-tracker error) are run by `run-mutations.ps1` in
    both CI jobs.
  - **Learned on the CI runner:**
    - pwsh's error view wraps a long message at the console width, so "(ssh" and "exit 255)" landed on two lines
      joined by `|`. The guard now matches messages with those continuation lines joined back.
    - `run-mutations.ps1` now prints the guard's last 30 lines for any verdict not CAUGHT. Its BASE-RED had said
      nothing about why.
  - Verification:
    - 23 of 23 on Linux;
    - `run-mutations.ps1 -Only test-pull-household-backup`: 2 of 2 CAUGHT, and the script hashes the same afterwards;
    - three more breaks made by hand on a copy (`-ScriptPath`), each turning the guard red: no `-n`, no pruning, and
      a reversed sort;
    - `make-reference.py --check`.

- **tests: `test-run-window.ps1` runs to the end on Linux (2026-11-25; the 2026-11-09 audit's item).**
  - **The cause:** the game scenarios started their stand-in game with `Start-Process -WindowStyle Hidden`, and
    `-WindowStyle` exists only on Windows. Elsewhere it is a parameter error, which stopped the guard at check 108.
    Both calls now pass it on Windows only. The Steam registry cases already ran on Windows only.
  - **The stand-in game off Windows is now a renamed `sh` running `sleep 300; :`**, not a renamed `sleep`. On the
    ubuntu runner `sleep` is a multi-call coreutils binary that picks its program by name, so the copy printed
    "coreutils: unknown program" and exited. That turned 8 game checks red in this PR's first CI run, though they
    passed in this container. The trailing `:` stops `sh` from exec-ing into `sleep` and losing the name.
    `Stop-Games` now kills the whole process tree (`Kill($true)`). Without that, each `sh` left its `sleep` behind:
    five orphans after one local run.
  - **The CI Linux job now runs it too**, so it keeps running to the end there. The Windows job runs it as before.
  - Verification:
    - `pwsh -NoProfile -File tests/test-run-window.ps1` on Linux: 154 of 154, game cases included, and
      `pgrep -af "sleep 300|hlfakegame"` finds nothing afterwards. Before the change it stopped at the
      Start-Process error.
    - A probe started a renamed `sh` with these arguments: `Get-Process -Name` finds it, under its own name.

- **tests: every new guard must show it can fail (2026-11-25; the 2026-11-09 audit's "A check that a new guard can fail").**
  - **A new header group in each guard names a one-line break of the code it protects:**
    - `# mutation:` the file;
    - `# mutation-from:` and `# mutation-to:` the exact text and its replacement;
    - `# mutation-expect:` the FAIL line the guard must then print.

    The expect line shows *where* the guard caught it, so a later step's exit 1 cannot pass for it (AGENTS.md's
    two incidents).
  - **`tests/run-mutations.ps1`** runs each guard unmutated, then once per mutation. It refuses a target that differs
    from git. It copies the file aside, replaces the text byte for byte (line endings kept) and puts the original back,
    then checks the sha256. The verdicts:
    - CAUGHT;
    - SKIPPED, when the guard printed no PASS line here (e.g. a Linux-only guard on Windows);
    - SURVIVED, WRONG-PLACE, BASE-RED, STALE, DIRTY, NOT-RESTORED or TIMEOUT. Each of these fails the run.
  - **`make-reference.py --check` refuses:**
    - a guard with no mutation, unless it is in `tests/mutation-exempt.txt` (the 57 older guards; capped at 57, so
      the list only shrinks);
    - an incomplete group;
    - a `mutation-from` that no longer occurs exactly once;
    - an exempt name that is not a guard.
  - **Seeded with real rules,** so the 57 exempt guards are 57 of 59:
    - `test-session-start-hook`: the hook's sha256 comparison;
    - `test-ollama-inventory`: `ollama-inventory.ps1`'s refusal of an unpinned model.
  - **CI:** the Linux job runs the mutations of the Linux guards. The Windows job runs all of them after
    `run-guards.ps1`, and the logs are in the artifact.
  - **Guard `tests/test-run-mutations.ps1`** runs the real runner on a throwaway repo. It checks each verdict and exit
    code, and that a CRLF, non-ASCII target is byte-identical after every run. It also checks make-reference's five
    refusals and its acceptance of a good guard. Its own three mutations:
    - a SURVIVED marked CAUGHT;
    - the restore removed;
    - the header rule disabled.
  - **Verification:**
    - `pwsh -NoProfile -File tests/run-mutations.ps1`: 5 of 5 mutations CAUGHT, and all four mutated files have the
      same sha256 before and after;
    - `tests/test-run-mutations.ps1`: 29 of 29, also run CRLF under `GIT_CONFIG_GLOBAL` with `autocrlf = true`;
    - `python3 tests/make-reference.py --check`;
    - `checks.yml` parses as YAML.

- **docs: the roadmap split into a live plan and a dated log (2026-11-25; the 2026-11-09 audit's "roadmap's shape" item).**
  - **`docs/plan.md` is the live plan,** 67 lines. It has these sections:
    - In flight: the Ollama uninstall, the OpenCode 2 cutover (#265, held for node3), and the 13 mined tasks;
    - Next, in order: the pilot, containerised runs, the planner-free run, and checking planner sets;
    - the owner's steps not yet done;
    - open for an agent;
    - parked;
    - outside the plan.

    Each row says whose step it is and what it waits on, and links into the log for the detail.
  - **`docs/roadmap.md` is unchanged** apart from a banner pointing to `plan.md`. Its sections and anchors stay, because
    108 references in 70 files cite them.
  - `AGENTS.md`, `docs/README.md`, `docs/start-here.md` and the audit's row now point to `plan.md` for what is next.
  - Verification: every link and anchor in `plan.md` was checked against the headings it targets;
    `python3 tests/make-reference.py --check`; `bash tests/lint-doc-claims.sh`.

- **opencode: the agent and command files follow Factory's AGENTS.md guide; the Vercel and Render imports deleted (2026-11-25; the owner's request and call).**
  - **Deleted:** the 4 agents and 6 commands copied from Anthropic's Vercel and Render plugins:
    - agents `ai-architect`, `deployment-expert`, `performance-optimizer`, `render-assistant` (63 KB);
    - commands `/bootstrap`, `/deploy`, `/env`, `/status`, `/check-render-status`, `/deploy-to-render`.

    Every OpenCode session listed them, which cost context on the 32k/64k local seats. The 2026-11-09 audit flagged
    them. The plugin originals stay in `claude/imports/` as provenance, and git history keeps the OpenCode ports. The
    copies were moved aside and hash-checked against `origin/main`'s blobs before the `git rm`.
  - **The sync scripts never delete a live file,** so the staged copies stay on the desktop and node3 until removed.
    `opencode/README.md` has the move-aside snippet, the owner's step. `opencode/agents/` keeps a `.gitkeep`, so both
    sync scripts find the folder.
  - **The three repo-owned commands were rewritten:** the command first, then concrete rules, then "Done when".
    - `/sandbox`: the base image's Python is 3.11 (bookworm), not 3.12 as the file said.
    - `/devcontainer`: neither LFCbot nor ASoHaV has a `.devcontainer/`, on its default branch or in history. The
      command now runs `dev-base:1` with the project mounted, and uses a project's own Dockerfile only if one
      appears. `-it` was dropped, because the agent's shell has no TTY.
    - `/plan`: the same two sections. It adds "change no other file" and a one-line reply.
  - **Docs fixed:** `opencode/README.md`, `claude/README.md`, and the audit's row. `docs/reference/config.md` said the
    importer writes into `opencode/agents|commands`; it writes `claude/imports/`.

- **docs: `AGENTS.md` restructured along Factory's AGENTS.md guide (2026-11-24; the owner's request).**
  - **Commands and Verification come first:**
    - syntax checks, shellcheck, one guard, every guard, the reference tables, and waiting on CI;
    - then the order to verify a change in.

    `tests/run-guards.ps1` was not named in the file before.
  - **The rest is regrouped:** Where things are (with a "Generated files" note), Safety, PRs and docs, and Known
    mistakes. Every rule is kept, and the history behind each is cut to a clause. `CHANGELOG.md` and the roadmap keep
    the full accounts.
  - **The node3-over-ssh runbook** moved verbatim to `node3/README.md` → "Working on node3 over ssh". A short
    summary and a pointer stay.
  - `docs/references.md` gains the `factory-agents-md` row. 11,211 → 10,678 bytes.
  - **Fixed in passing: the documented ParseFile check printed nothing for a broken file.** On pwsh 7.4.6 a ParseError
    formats as an empty line, so `if ($errs.Count) { $errs }` showed a blank line where it should show the error.
    The command now prints each error's line and message and exits 1. Checked on a broken file and a good one.

- **docs: the design for containerised task runs (2026-11-24; the 2026-11-09 audit's finding 2).**
  - `docs/container-runs.md` is the "written" half of the owner's 2026-11-11 decision; it is not built.
  - **The problem:** an attempt's tool calls and every grading command run model-written code on the run host as the
    owner. That code can reach the secrets folder, ssh keys (node3's deploy key can push), the LAN and the internet.
  - **The design** reuses the planner container's pattern (`dev-base:1`, uid 1001, an internal network behind a squid
    allowlist, capabilities dropped, resource limits, a timeout ending in `docker rm -f`):
    - one container per attempt, in three phases on a per-attempt volume: install (registry only), agent (the seat's
      model endpoint only) and grading (no network);
    - a pinned OpenCode in the image;
    - the engine key passed through the environment;
    - only `/out` is written back to the host.
  - **It is a new era:** Linux, LF and bash. The 16-task baseline is re-run inside before any comparison.
  - **Four build steps**, each a PR. Step 2 is an equivalence check: the grading verdict matrix inside the container
    must equal the host's, task by task, using the 2026-11-23 rig.
  - **The owner's three decisions (2026-11-24)** are recorded in it:
    - node3 gets Docker Desktop, with the WSL VM stopped between batches;
    - node3's engine is reached through `host.docker.internal`, checked in step 3 before anything changes;
    - hosted seats wait until the 2.x spend reader's $0 problem is understood and a per-run cap is designed.

    The roadmap and the audit row point to it.

- **hooks, tests: the session-start hook installs PowerShell only from a tarball with the pinned sha256 (2026-11-24; the 2026-11-09 audit's supply-chain finding).**
  - **`.claude/hooks/session-start.sh`** pins v7.4.6's sha256 for x64 and arm64. The pins are the release's own
    `hashes.sha256`, and they matched a fresh download of each tarball. On a mismatch it prints `REFUSED` with both
    hashes and installs nothing; the session still starts.
  - **`PWSH_URL`, `PWSH_INSTALL_DIR` and `PWSH_LINK`** are test overrides. The pin does not move with them.
  - **Guard `tests/test-session-start-hook.ps1`**, Linux and offline, in a new CI Linux-job step. Its cases:
    - not a remote session;
    - pwsh already present;
    - a tampered but valid tarball, which must be refused with nothing unpacked;
    - a failed download;
    - both pins present.

    Mutation-checked: removing the comparison, or warning without stopping, turns it red.
  - Verification:
    - by hand: the real download installed 7.4.6, the genuine tarball from a local file installed, and the tampered
      one was refused;
    - shellcheck is clean;
    - `make-reference.py --check` passes.

    AGENTS.md and the audit's supply-chain note say so.

- **server, desktop, tests: read-only dry runs of the Ollama uninstall (2026-11-24; Ollama removal, step 1 prep).**
  - **`server/scripts/ollama-inventory.sh`:**
    - It lists every Ollama container, image and volume, and what mounts each volume.
    - It is `NOT READY` while any other container mounts an Ollama volume, while `llamacpp-server` is not running,
      or while `llamacpp-check.sh --weights-container llamacpp-server --hash` fails.
    - When ready, it prints the `docker rm`, `docker volume rm` and `docker image rm` lines for the owner to run.
  - **`desktop/scripts/ollama-inventory.ps1`** (desktop and node3):
    - It lists the install and its uninstaller, any running process, the model store with its size, the `OLLAMA_*`
      variables, Run-key and Startup entries, scheduled tasks and firewall rules.
    - It is `NOT READY` while a `node3/llamacpp/models.ini` model on this machine loads from inside the store, or
      hashes to no `weights` pin in `models/server-seats.tsv`.
  - Neither script deletes anything, and the delete commands are printed only when ready. Exit codes: 0 ready or
    nothing left, 1 a blocker, 2 usage.
  - **Guard `tests/test-ollama-inventory.ps1`:**
    - Part A (Linux, a new step in the CI Linux job) runs the real `.sh` against stand-in `docker` and
      `llamacpp-check.sh`.
    - Part B (any OS, in `run-guards.ps1`) runs the real `.ps1` against fixtures.
    - It asserts that a refusal prints no delete command, that docker gets no destructive verb, and that the
      fixtures are unchanged.
    - Mutation-checked: seven broken copies each turn it red (a missing mount check, an always-passing gate, a
      script that deletes, a missing `--hash`, a missing store check, every hash treated as pinned, a deleted store).
  - Verification: the guard passes with LF and CRLF copies; shellcheck 0.9.0 is clean at every level; the `.ps1`
    parses; `make-reference.py --check` passes. The roadmap's uninstall step points to both dry runs.
  - **Fixed in passing: a read race in `tests/test-llamacpp-window.ps1`.** Its stand-ins rewrite a state file with
    `echo ... >`, which leaves the file empty for an instant. A `Wait-For` poll landing then read `$null` and threw
    ("You cannot call a method on a null-valued expression"), which failed this PR's first CI run in the Linux job. It
    passed on #261's run. State that a live watchdog may be writing is now read through `Read-State`, and a
    `Wait-For` condition that throws counts as "not yet". A throwing condition can still only fail a check, never
    pass it. Five runs in a row: 71 of 71 each.

- **tests: 13 mined tasks from lfc-bot and ASoHaV (2026-11-23; the audit's "More tasks, not more runs").**
  - **Added to `tests/tasks/manifest.json` (27 → 40 tasks):**
    - `lfc-08` to `lfc-12`: two data-loss fixes, a sync join, same-named sealed products and the guild-lifecycle gaps.
    - `asohav-14` to `asohav-21`:
      - a ruleset reversal of `asohav-08`;
      - three security fixes: two cross-campaign authz fixes and the invite email escape;
      - a Start race and a Round guard;
      - two normalizer fixes;
      - an invite decline race.

    Each is an upstream fix pinned at its parent, with the fix commit's own tests as the informational acceptance
    check. `asohav-21` is hand-scoped and has none. None has a graded row yet.
  - **Mined from** 147 commits since 2026-09-26. 20 candidates were verified, and the owner picked 13. KaneEnabler had
    nothing to mine yet.
  - **`lfc-12` is the whole three-gap commit (owner's choice).** The first pick, the rejoin fix alone, turns the server
    model's conformance test red in the full suite.
  - **A new check over the 2026-10 rig:** the whole package suite stays green with each fix.
  - Method, the candidates not added, the gaps the upstream tests leave, the rig, the raw results and the reference
    patches are in `docs/task-mining-2026-11-23/`. The roadmap has a dated section, and the audit's row says what was
    done.
  - Verification:
    - the real `test-tasks.ps1` on Linux with a stand-in `opencode`: 13 tasks × 7 arms, every verdict as expected
      (`results/rig-matrix.txt`);
    - `manifest_splice.py`'s checks, with existing entries untouched;
    - `test-task-env`, `test-task-pins`, `test-retired-tasks`, `test-clean-recheck` and `test-new-real-task` pass;
    - not run here: a Windows CRLF `-DryRun` per new task (the owner's).

- **tests: the task harness, the batch and their guards are llama.cpp-only (2026-11-22; Ollama removal, part 3b).**
  - **Deleted:** `tests/engines/ollama.ps1` (the Ollama adapter), `tests/test-prompt-truncation.ps1` and
    `tests/test-gpu-device-loss.ps1` (both read the local Ollama `server.log`). Their engine-neutral scenarios (a
    `_TRUNCATED_` FAIL, a `gpu device` WARN with `gpuResets`, an old event not blamed) moved to
    `tests/test-overflow-recovery.ps1`, through a fixture adapter.
  - **`test-tasks.ps1`** loads the llama.cpp adapter for every run (no `-OllamaLogDir`); `ollamaVersion` stays in
    the run JSON as null. **`run-tasks-batch.ps1`** discovers `LLAMACPP_<HOST>_BASE_URL` hosts only, reads the
    llama.cpp probe log only (`toolcalls-summary.tsv` is Ollama-era history), skips an old `ollama` registry row as
    an unknown engine, and `tests/run-tasks-models.tsv` lists llama.cpp and Go seats.
  - **`test-toolcalls.ps1`, `bench-speed.ps1`, `probe-overflow.ps1`** accept only `-Engine llamacpp` (the default)
    and `-EngineHost`; `-OllamaHost` is gone. `test-toolcalls.ps1` refuses a log with a different header, so the
    Ollama-era log never gets mixed rows.
  - **Guards rewritten on llama.cpp stand-ins:** `test-batch-engines` (two routers, the server's and node3's, each
    with its own build), `test-hosted-seats`, `test-gpu-placement` (placement over a stand-in ssh; the batch's
    CPU-only stop moved to `test-batch-engines`), `test-engine-adapter`, `test-toolcalls-engine`,
    `test-bench-speed`, `test-probe-overflow`, plus model-id fixtures in the analysis guards. Each was
    mutation-checked (rule broken, guard red, file restored byte-identical).
  - **Fixed in passing:** a probe guard run whose refusal was broken (a mutation) logged two rows into the repo's
    `tests/results/overflow-probe.tsv`. The three probe guards now give every scenario that names no results file a
    scratch one; the rows were reverted.
  - Stale profile names in `desktop/scripts/opencode.ps1` and `install-opencode-profiles.ps1`, the sampling
    contract in `server/llamacpp/models.ini` and a probe example in `models/server-seats.tsv` no longer name Ollama.
  - Verification: every guard named above passes; `run-guards.ps1` and `make-reference.py --check` are in the PR.

- **docs: the current docs describe a llama.cpp-only fleet (2026-11-22; Ollama removal, docs).**
  - **Rewritten for llama.cpp only, with a desktop that runs no models:** `README.md`, `docs/start-here.md`,
    `docs/profiles.md` (two live profiles, `dev-go-only` parked), `docs/troubleshooting.md` (llama-server not
    responding, context in the preset, the GPU-loss fix on `llamacpp-server`; the desktop-Ollama sections removed),
    `docs/model-architecture.md` (was marked stale), `docs/network-topology.md` (port 8090 only),
    `docs/reference/config.md` (new "What each host serves" and "Adding a model"; the catalog and install sections
    removed), `docs/reference/gotchas.md`, `docs/reference/workflow.md`, `desktop/README.md`, `server/README.md`,
    `node3/README.md`, `opencode/README.md`, and the `/sandbox` and `/devcontainer` command prompts.
  - **Adding a model** is now: copy the GGUF into the server's `~/models`, add a `server/llamacpp/models.ini` section
    and a `models/server-seats.tsv` row (sha256, `import-server`), register it, then probe with
    `test-toolcalls.ps1 -Engine llamacpp`. The embedding models (`nomic-embed-text`, `mxbai-embed-large`) were
    Ollama-only; future embeddings would be a llama-server `--embedding` seat.
  - **Dated records kept as written**, with a one-line pointer where they are still linked as guidance:
    `docs/llamacpp-trial.md` (marked complete), `docs/vscode.md`, `docs/target-setup.md`, `docs/hardware.md`,
    `docs/agent-notes/prompt-llamacpp-window.md`. `CHANGELOG.md`, `docs/archive/`, `docs/audit-*`, results write-ups
    and the roadmap's dated sections are unchanged.
  - **`docs/roadmap.md`:** a new top item, "Ollama removed (2026-11-21)", with what is left: the uninstall on each
    machine (the owner confirms what is deleted), the server redeploy with the engine API-key rollout, and node3's
    `git pull` plus llama-server restart.
  - **`docs/reference/guards.md`** regenerated by `tests/make-reference.py` (the engine-adapter guard's header changed
    on the base branch).
  - Ollama mentions in tracked Markdown (outside `tests/results/`): 895 lines before, 816 after this change (not
    counting this entry); the rest are dated history or "removed on 2026-11-21" notes.

- **feat: the server's and node3's scripts no longer use Ollama (2026-11-21; Ollama removal, part 3a).**
  - **Deleted:**
    - `server/scripts/install-model.sh` and `bake-models.sh`, Ollama's pull and bake scripts.
    - The model catalog, `models/catalog.tsv` and `catalog.sh`, which was Ollama's pull list.
    - The Ollama compose file `server/docker/docker-compose.yml` and `server/systemd/ollama-server.service`.
  - **Changed:**
    - `startup.sh` and `stop.sh` drop `--engine ollama`.
    - `status.sh` reports llama.cpp only.
    - `llamacpp-window.sh` no longer unloads an Ollama seat before a window.
    - `model-ports-firewall.sh` defaults to port 8090 only.
  - **`llamacpp_check.py`:**
    - Loses `--ollama-url`, the sampling comparison against Ollama's parameters, and its Ollama blob paths.
    - Weights are GGUF files under `/models`, pinned by the seat table. The real preset reports 0 FAIL, 0 WARN, 21 OK.
  - **`server/docker/.env.example`** now documents what the household stack actually reads from `.env`
    (`GROCY_TAG`, `OPENWEBUI_TAG`, `LLAMACPP_HOUSEHOLD_KEY`, `WEBUI_SECRET_KEY`). It held only Ollama settings before.
  - **`machines.tsv`:** the desktop loses its `model-host` role. The server and node3 notes say llama.cpp is their
    only engine.
  - **Seat table:** the header is rewritten. `num_ctx` is the served `c`, and `source` is `import-server`.
  - **Drift check:** the catalog rule goes with the catalog.
  - **Tests:**
    - `test_llamacpp_check.py` has 31 tests; the sampling and parsing ones are gone. With the pinning rule
      disabled, 9 fail, and the file was restored byte-identical.
    - `test-llamacpp-stack` checks exactly the five GPU device nodes, with no Ollama compose file to compare
      against.
    - `test-llamacpp-window` asserts that nothing Ollama is called. That guard runs in the Linux CI job.
    - `test-profiles` is llama.cpp-only: no catalog, no install intent, no desktop or Ollama providers. Live against
      the server: 16 PASS, 0 FAIL.
- **feat: OpenCode, the profiles and the desktop no longer use Ollama (2026-11-21; Ollama removal, part 2 of 4).** The
  owner's decision: Ollama goes everywhere, and the desktop runs no models. It is the OpenCode client and the harness run
  host.
  - **OpenCode config:** the `ollama-server`, `ollama-desktop`, `ollama-node3` and `llamacpp-desktop` providers are
    gone, and `llamacpp-node3` no longer lists the CPU 3b, which node3 does not serve. What remains: `llamacpp-server`,
    `llamacpp-node3` and `opencode-go`. The template loads on 2.x.
  - **Profiles:**
    - **Live:** two remain, `dev-workflow-server-llamacpp`, the default, and `dev-node3`, rewritten for node3's
      llama-server.
    - **Parked:** one remains, `dev-go-only`.
    - **Deleted:** five Ollama or desktop profiles, and six parked ones that named Ollama-only tags. They are in git
      history.
    - **Exports:** every profile now exports both llama.cpp base URLs, because `{env:}` has no fallback. The default
      profile did not export node3's before.
  - **Desktop:**
    - `startup.ps1`, `startup.bat`, `models.ps1`, `pin-ollama-desktop.ps1`, `status.ps1` and `desktop/ollama/` are
      deleted.
    - The launcher drops its desktop-Ollama warm-up and unload, along with `-NoWarm` and `-KeepLoaded`, and stops
      resetting Ollama variables.
  - **`check_config_drift.py`, rewritten for llama.cpp only:**
    - Each host's `models.ini` `c` is compared with the seat table and with that host's OpenCode `limit.context`. This
      covers node3 too, for the first time.
    - A registered model that the host does not serve fails, and so does a seat no section serves.
    - The catalog's context column is checked for seated tags, and so are the profile seats and README counts.
    - The allowlist is now empty.
  - **Found by the new check:**
    - node3's 3b registration.
    - A seat row for `qwen2.5-coder:3b`, which was only Ollama's base tag for the CPU seat.
    - The catalog's `gpt-oss:20b` context: 16384 was Ollama's default; llama.cpp serves 65536.
  - **Tests:**
    - `test_config_drift.py` has 15 tests. With the node3 rule removed, 3 fail, and the file was restored
      byte-identical.
    - `test-opencode-profiles` uses the default profile for its real-launcher checks.
    - `test-llamacpp-auth` checks the server and node3 providers.
    - `run-guards`: 52 of 56 pass. The other 4 are the known 1.19.5 version pins, and CI installs 1.19.5.
- **feat: the llama-servers no longer read Ollama's files (2026-11-21; first step of removing Ollama, owner's request).**
  - **Why:** the server's llama-server loaded four seats (`qwen3.6:35b-a3b-coding`, `qwen3:8b`, `qwen2.5-coder-3b-cpu`,
    `gpt-oss:20b`) straight from Ollama's volume, and node3's loaded `qwen3:8b` from its Ollama store. Uninstalling
    Ollama would have deleted the primary engine's weights.
  - **On the machines (done, nothing deleted):**
    - The four server blobs were copied to `~/models/*.gguf`, and node3's to `C:\HomeLab\models\qwen3-8b.gguf`.
    - Each copy's sha256 equals its blob's name: 42.7 GB on the server, 5.2 GB on node3.
  - **In the repo:**
    - `server/llamacpp/models.ini` and `node3/llamacpp/models.ini` point at the copies.
    - The four rows in `models/server-seats.tsv` become `import-server`. The weights hashes are unchanged, because
      the bytes are the same.
    - `docker-compose.llamacpp.yml` no longer mounts or declares the Ollama volume.
  - **Tests:**
    - `test-llamacpp-stack` now requires no Ollama mount and only `/models` GGUF paths. Mutation-checked two ways,
      each red, each file restored byte-identical.
    - `llamacpp_check.py` on the real preset reports 0 FAIL, 0 WARN, 21 OK.
    - The obsolete `gpt-oss` desktop-parity allowlist row is gone, and `test_config_drift`'s seat-context test
      asserts `llamacpp-ctx`.
  - **Not deployed yet:**
    - **Server:** restarting from the repo's compose file also rolls out the engine API keys (merged 2026-11-17, not
      yet rolled out), so it goes with that rollout (`docs/engine-api-keys.md`).
    - **node3:** a `git pull` of its checkout and a restart of its llama-server.

- **tests: OpenCode 2.x goes on after an automatic compaction by itself (2026-11-21; migration step 4.1).**
  - **The run:** one `kane-07` run on the server's `llamacpp-server/qwen3.6` (the desktop's GPU stayed idle), with the
    desktop's OpenCode 2.3.2 and no plugins.
  - **Result:** five compactions, and after each one the session kept making tool calls with no nudge (71 steps,
    93 tool calls, 0 errors) until the 45-minute timeout. So `compaction-continue` is not ported (step 4.3).
  - **Files:** the transcripts are in `tests/results/oc2-compaction/`, a new era kept out of the main summary. The
    first attempt's `INFRA` transcript is the evidence for PR #254.
  - **Caveats:** n = 1, not graded (timeout), and frequent compactions with no read cap. Re-measure with the 2.x
    `read-budget`.

- **fix: OpenCode 2.x can reach the local engines again (2026-11-21).** Every Ollama and llama.cpp provider in
  `opencode/global/opencode.jsonc` now states `"npm": "@ai-sdk/openai-compatible"`.
  - **Why:** 1.x gave a config-defined provider without the field that package by itself. 2.x normalizes the missing
    field to an empty `package` and refuses every request with `provider.no-route: Unsupported package for <model>`.
    Found when step 4.1's run on `llamacpp-server/qwen3.6` failed as infrastructure. On the desktop's 2.x, every
    `opencode <profile>` launch on a local seat had the same error; only the built-in OpenCode Go worked.
  - **Checked:**
    - An `OPENCODE_CONFIG` overlay with the field made the server's `qwen2.5-coder-3b-cpu` answer through
      `llamacpp-server` on v2.3.2.
    - The expanded template resolves all six local providers to `aisdk:@ai-sdk/openai-compatible`.
    - `check_config_drift.py` reports 0 problems, `test_config_drift.py` 11 OK, and `test-sync-opencode` passes.
    - 1.x accepts the field, and CI checks the template on 1.19.5.
  - **To take effect on the desktop:** re-stage the config with `desktop\scripts\sync-opencode.ps1` from the main
    checkout.
- **tests: the rest of step 3, the Go gate, the window, sync and ripgrep on OpenCode 2.x (2026-11-21).**
  - **Go listing and spend move into the adapter.** `run-tasks-batch.ps1` no longer calls `opencode`, and
    `test-agent-adapter` now enforces that.
    - `Get-AgentProviderModels`: on 2.x, `models <provider>` prints help, so this filters `--standalone models`.
    - `Get-AgentSpendRecords`: on 2.x, `opencode db` is gone, so this reads `session_message` read-only through
      Node's built-in SQLite.
  - **Found: 2.x recorded $0 for priced Go replies.** On 2026-11-21, 482 `opencode-go/deepseek-v4.1-flash` replies
    (catalog price $0.15/$0.60 per M tokens) were all recorded at $0. 1.x priced every Go model. So the 2.x reader
    **fails closed**: such a reply makes spend unreadable, and the batch drops hosted seats with that reason instead
    of reading them as free. The cause is not known; finding it needs one priced Go call, which is the owner's
    decision.
  - **`run-window.ps1`:**
    - On 2.x the seat gate lists with `--standalone models` and keeps the seat's provider.
    - `-OpencodeConfig` refuses `compaction.prune`/`tail_turns` on 2.x, which ignores them.
  - **`sync-opencode.ps1`** reads 2.x's `plugins` with `--standalone`, and warns about a file plugin, which 2.x skips.
  - **`Test-AgentTools`** on 2.3.2 repeats 2.x's ripgrep lookup (PATH, then `<bin>/rg.exe`) and runs a nonce search.
  - **Tests:**
    - `test-agent-opencode-v2` grows to 52 checks: a fixture store and catalog for spend, the listing, and the
      ripgrep check.
    - New 2.x checks in `test-run-window`, `test-sync-opencode` and `test-agent-adapter`.
    - Mutation-checked eight ways, each red and restored byte-identical:
      - no fail-closed
      - no provider filter, in the adapter and in `run-window`
      - no PATH lookup for rg
      - an uncatalogued provider treated as no catalog
      - no prune refusal
      - no directory rule in `sync-opencode`
      - a direct `opencode` call put back in the batch
  - **Not yet:** the cutover itself (pins and CI to 2.3.2, step 3.7), which waits for step 4's
    `compaction-continue` decision.

- **tests: the harness adapter runs and reads OpenCode 2.x (2026-11-21; steps 2 and 3 of the migration, in part).**
  - **Ground truth:** transcripts from the real v2.3.2, captured against a scripted stand-in model (no GPU), are in
    `tests/agents/fixtures/opencode-v2/`.
  - **What 2.x changed for the adapter:**
    - File tools take `path`, and the shell tool is `shell`.
    - Errors are `{type, message, status}`. The overflow classification 2.x makes internally is missing from them.
    - `run` has no `--dir`, and it waits on an open piped stdin.
    - `debug config` lists sources.
    - Compaction triggers at `window − max(15%, 16000)`, with no `limit.output` term. A 64k seat compacts at 49,536.
  - **`tests/agents/opencode.ps1`** branches on the major version, so 1.19.5 (CI, node3) is unchanged:
    - `Invoke-AgentRun` runs from the worktree with `--standalone --archived` and stdin closed. Its title carries the
      worktree path for `Stop-OrphanAgent`.
    - `Read-AgentEvents` reads `path`, and names a 2.x overflow `ContextOverflowError` by 2.x's own rule, copied from
      the v2.3.2 source.
    - `Get-AgentConfig` merges `--standalone debug config`'s sources into the 1.x names its callers read.
    - `Get-CompactionThreshold` has a 2.x branch.
    - `Get-AgentVersion` reads `opencode v2.3.2` as `2.3.2`.
    - The `test-profiles.ps1 -Reliability` canary runs the same way.
  - **Found on the way:**
    - The session arguments were built as `$x = if (…) {…} else { @() }`, which assigns `$null`, so a run without a
      session passed an empty argument to a script stand-in. They are now built explicitly.
    - The 2.x branch is taken for **major 2 only**. With "2 or later", the stand-ins' `9.9.9` ("some unpinned
      version") took it, and `test-acceptance-grading` and `test-batch-engines` went red. A later major is unread, as
      the pins are.
  - **Checked end to end** on v2.3.2 with the stand-in model: exit 0, one write counted, and a follow-up on the same
    session.
  - **Tests:**
    - New guard `tests/test-agent-opencode-v2.ps1`, 34 checks.
    - `tests/test-opencode-run.ps1` checks both command lines. Its stand-in now answers `--version` (before, the
      "die" mode would have killed the test process itself).
    - Mutation-checked four ways: no `path` paths, no overflow naming, the 1.x output term in the threshold, and no
      plugin append. Each went red, and the file was restored byte-identical.
  - **Not yet:**
    - `models <provider>` prints help on 2.x, and `opencode db` is gone, so the Go gate, the spend query and
      `run-window`'s seat gate break on 2.x.
    - The ripgrep check reports "not checked" on 2.x.
    - The pins still say 1.19.5.
    - So there are still no desktop batch runs on 2.x (`docs/opencode-2-migration.md`, step 3).

- **feat: the read-budget plugin for OpenCode 2.x (2026-11-21).** Step 4.2/4.4 of `docs/opencode-2-migration.md`.
  - **Why:** since the desktop's 2.3.2 update, 2.x skips the 1.x plugin ("configured plugin path must be a
    directory"), so daily use has had no read cap. 2.x's own `read` still returns up to 2000 lines / 50 KiB; ours is
    about 17,300 chars at a 64k window.
  - **What:**
    - `opencode/plugins/read-budget/index.js`, a 2.x plugin directory (`{id, setup(ctx)}`, no dependencies). It has
      the same behaviour, env vars (`HOMELAB_READ_MAX_CHARS`, `HOMELAB_READ_BUDGET_LOG`) and `loaded`/`clamp` log
      lines as the 1.x plugin.
    - The shared helpers move to `read-budget/core.js`. `read-budget.js` (1.x, still used on 1.19.5 by CI and
      node3) imports and re-exports them, and its hooks are unchanged.
    - The 2.x hook behaviour the plugin relies on was checked on 2.3.2 with a probe plugin, not only read in the
      docs: input mutation, result replacement, the window from `ctx.model.list()`, the compaction hook. The
      findings are in the migration plan.
  - **Not done here:** the template still lists the 1.x file. At the cutover (step 5.1) its entry becomes
    `.../opencode/plugins/read-budget` under 2.x `plugins`. The template, adapter, desktop scripts and CI are being
    ported in another session.
  - **Tests:** `tests/test-read-budget.ps1` accepts opencode 1.19.5 or 2.3.2.
    - The unit checks run both entries whatever is installed: 74 for 1.x, 97 for 2.x.
    - The live part runs the installed version's entry. On 2.x it uses the `/api/...` routes and adds a live
      budget-reset-on-compaction check.
    - 213 checks pass on 2.3.2.
    - Mutation-checked on the real file: removing the 2.x clamp (`input.limit = target`) fails 28 checks, and
      removing the reset fails 3. Both times the file was restored byte-identical (`cmp`).
    - The 1.x live branch was exercised only with a stand-in `opencode` here. The real 1.19.5 live run is CI's.

- **fix: OpenCode 2.x on the desktop: profiles take effect again, and outside paths ask first (2026-11-21).**
  - **Why:** the desktop updated itself to OpenCode v2.3.2 at 09:17 on 2026-11-21.
  - **What 2.x changed:** 2.x runs one shared background service, and `{env:...}` resolves in the service's
    environment. So `opencode <profile>` ran on the User-level default model (`ollama-desktop/qwen3:8b`) whatever the
    profile said. This was measured with `opencode debug config`, with and without `--standalone`. 2.x also allows
    `external_directory` by default.
  - **Fix:**
    - `desktop/scripts/opencode.ps1` puts `--standalone` before the subcommand on 2.x
      (`desktop/scripts/opencode-standalone.ps1`), not on 1.x, and not when the args pick a server.
    - The template sets `permission.external_directory: "ask"`, which 2.x normalizes to its `permissions` array.
  - **Known and not fixed here:**
    - Both plugins (`read-budget`, `compaction-continue`) are skipped by 2.x ("configured plugin path must be a
      directory").
    - The harness adapter is not ported, so there are no desktop batch runs until it is. The plan is in
      `docs/opencode-2-migration.md`.
  - **Tests:** `tests/test-opencode-profiles.ps1` gains 10 checks. Mutation-checked: with the launcher calling the
    unmodified args, two go red, and the file was restored byte-identical.
  - **Docs:** a gotcha in `docs/reference/gotchas.md`, two sources in `docs/references.md`, and the migration plan
    in `docs/opencode-2-migration.md`.
  - **CI:** the guards job puts a pinned ripgrep 14.1.1 on PATH. From 2026-11-21, opencode 1.19.5's own ripgrep
    15.1.0 download unpacked without `rg.exe` on the runner, twice, which failed `test-agent-tools`' live search.
    Its "ripgrep unreachable" check still strips `rg.exe` from PATH.

- **feat: API keys on the llama-server engines (2026-11-17; repo side, not yet rolled out).** The audit's item, and the
  precondition of a VPN for the phones. Runbook: `docs/engine-api-keys.md`.
  - **Servers:** `--api-key-file` on the server's llama-server (a compose secret) and node3's
    (`start-llama-server.ps1`; `-Lan` refuses without a key). Two keys on the server, fleet and household, so either
    can be revoked alone.
  - **Clients:** OpenCode's three `llamacpp-*` providers (`{file:.secrets/llamacpp-api-key}`), the harness adapter,
    `run-window`, `bench-speed`, `probe-overflow`, `test-toolcalls`, the server's scripts (`llamacpp-auth.sh`; the key
    goes to curl through a file descriptor, never a command line), `llamacpp_check.py`, and Open WebUI.
  - **Caught, not found later:** the server's healthcheck and `llamacpp-check.sh`'s new `auth` check fail when
    `/props` answers without a key. node3's launcher stops a server whose key did not take, the systemd unit will
    not start without the key file, and a 401 shows in a run's engine line as "no or wrong API key".
  - **Found on the way:** the batch loads the adapter as a module built from its text, where `$PSScriptRoot` is empty,
    so the adapter carries a copy of the key functions. The new guard keeps the copy identical.
  - **Tests:**
    - **New guard `tests/test-llamacpp-auth.ps1`:** a fake llama-server that wants the key, the module load, and the
      static checks. 7 new tests in `test_llamacpp_check.py` (43).
    - **Mutation-checked nine ways,** each red, each file restored byte-identical.
    - **`test-llamacpp-window` and `test-toolcalls-engine`** copy the helper beside the script they run.
    - **`test-hosted-seats` and `test-batch-engines`** give `main`'s exact counts on Linux.
  - **Not covered:** Ollama has no API key; it stays behind the firewall and off any VPN.

- **docs: the 2026-11-09 audit is on file, with what is still open (2026-11-16, owner's request).**
  `docs/audit-2026-11-09.md` records the findings and where each stands, the owner's steps that remain (the firewall
  rule on the server, the chat's secret key, the pilot), the work left for an agent (the container design, API keys
  before a VPN), the smaller findings not acted on, and the reading not yet done. `docs/roadmap.md` opens with the
  open items. Until now this was only in the session that did the work.

- **tests: a window starts with the GPU to itself, and says if it did not keep it (2026-11-13, owner's go).**
  - **Why:** the server's router holds two models, and the household chat shares it. "Do not use the chat during a test
    window" was a sentence in a runbook, enforced by nothing.
  - **What:** `tests/run-window.ps1`'s gate asks the router which models are loaded and unloads each one that is not the
    seat or in `-AllowLoaded` (default: the CPU title model). One that stays loaded is a no-go. `-KeepOthers` leaves
    them and warns; `-Plan` changes nothing. At the end it looks again, and a model that appeared is named in the
    report. It cannot stop the chat being used mid-window.
  - **Guard:** `test-run-window.ps1`, 18 new checks. Mutation-checked eight ways (see the PR). On Linux the guard stops
    at its Windows-only game scenarios, as it does on `main`, so the new checks were placed before them and run here.

- **server: a firewall rule that limits the model ports to named hosts (2026-11-13, the owner's decision of 2026-11-11). Not yet applied.**
  - **Why:** llama-server (8090) and Ollama (11434) on the server take no API key and are published on every
    interface, and `ufw` does not filter Docker's published ports. Found by the 2026-11-09 audit. The owner chose a
    rule by host now, and API keys before any VPN.
  - **What:** `server/scripts/model-ports-firewall.sh apply|remove|status`. It adds a chain that returns for each allowed
    source and drops the rest, and one jump from `DOCKER-USER` per port, for packets arriving on the LAN interface in the
    original direction. The allowed hosts are `DESKTOP_IP` and `NODE3_IP` from `.env`, or `--allow`. It refuses an empty
    list, is idempotent, and has `--dry-run`. `server/systemd/model-ports-firewall.service` re-applies it after Docker
    starts. Grocy, the chat's page, the server itself and the chat's own path to the engine are not affected.
  - **Runbook:** `docs/network-topology.md` → "Limit the model ports to named hosts". Applying it needs `sudo`: the
    owner's step, with three checks to make from the LAN and one for IPv6.
  - **Tested:** `tests/test_model_ports_firewall.py` (13 tests, in CI) against a stand-in `iptables` that keeps chains
    and rules. Mutation-checked nine ways, each red: an empty list accepted, the DROP first, a jump added on every run,
    the old chain not flushed, `remove` leaving the chain, no `--ctdir`, no interface, a dry run that runs, a bad
    address accepted. **Not tested: that the kernel filters as intended.** That is step 4 of the runbook.
  - **Source:** Docker's "Docker with iptables" (new `docker-iptables` in `docs/references.md`), read as the Markdown
    source on GitHub because docs.docker.com was not reachable.

- **docs: the household assistant has its own changelog (2026-11-13).** Its 13 entries (2026-11-07 to 11-12) moved,
  word for word, to `docs/household/CHANGELOG.md`, and new ones go there (`CONTRIBUTING.md`). This file stays about
  the fleet: 22 of the 34 commits since 2026-11-07 were household work. The code stays in this repo, because it is the
  fleet's second client and shares its seats file and checks.

- **tests: a timed-out run counts as a failure in `summarize-rounds.ps1` (2026-11-12, the owner's decision of 2026-11-11).**
  - **Why:** a timeout leaves only a `_TIMEOUT_` transcript, so the script printed how many there were and left them out
    of every rate. A model that loops to the time limit looked better than one that fails quickly. Found by the
    2026-11-09 audit.
  - **What:** each timed-out transcript is a failed run of the model its name gives, in the arm of the folder it is in.
    The task and model come from the name, matched against the run JSONs in the same folders (a label can hold
    dashes); one that matches no model there is named and **not** counted. It is in the pass rate, pass@k and pass^k,
    and not in the cap, long-step or cost lines. `-ExcludeTimeouts` prints the numbers as before. Infrastructure
    failures are still not measurements.
  - **On the public results** (`tests/results`, 30 timeouts, all matched): `laguna-xs-2.1` 11 of 11 becomes 11 of 14,
    `qwen3-coder:30b-a3b` 6 of 9 becomes 6 of 12, `qwen3.6` 41 of 63 becomes 41 of 66. These pool eras and are an
    illustration, not a standing. **The private rounds were not re-derived here.** Numbers written before today are
    graded runs only unless they say a timeout was counted (`docs/methodology.md`).
  - **Guard:** `test-summarize-rounds.ps1`, 80 checks (was 66). Mutation-checked seven ways, each red and restored
    byte-identical: a timeout's gates at PASS, the shortest label tried first, timeouts not added, `-ExcludeTimeouts`
    ignored, an unmatched transcript counted anyway, the arm ignored, and `main`'s script. One mutation stayed green
    first: an explicit "timed out is FAIL" line was dead code beside the gates, and was removed. The three checks on
    private rounds pass `-ExcludeTimeouts`, since their recorded figures are graded runs only.

- **tests: shellcheck can fail the CI job (2026-11-12, the owner's decision of 2026-11-11).** The step ended in
  `|| true`, so it could not fail. It now fails on any error-severity finding, and covers the household script, the
  parked profiles, `tests/*.sh`, the session hook and `make-executable.sh` as well. Nothing needed fixing: shellcheck
  0.11.0 reports no error in any tracked `.sh`. Checked that it can fail: an `if` with no `then`, added to a profile,
  gave exit 1. Warnings are not checked. Found by the 2026-11-09 audit.

- **fix: the audit's small code fixes (2026-11-11, the owner's decisions of that day).**
  - **The household backup covers the chat.** `server/household/backup.sh` also archives the Open WebUI volume
    (`openwebui-<stamp>.tar.gz`) when it exists, and `pull-household-backup.ps1` pulls the newest of each kind. A missing
    chat volume is not an error. `WEBUI_SECRET_KEY` is in no backup, and the runbooks now say so. New
    `tests/test_household_backup.py` (5 tests, in CI) runs the script against a stand-in `docker`; mutation-checked four
    ways (the old script, no unpause trap, rotation across kinds, a missing chat volume made fatal), each red.
    **Not yet run on the server.**
  - **A skipped guard is shown.** `tests/run-guards.ps1` reports `OK+SKIP` and a Skip count for a guard that exits 0
    with a `SKIP` line; before, the table said `OK`. Still green.
  - **No address in a script default.** `tests/new-real-task.ps1 -ServerUrl` falls back to `LLAMACPP_SERVER_BASE_URL`,
    then `SERVER_IP` in `.env` (as `run-window.ps1` does), and stops with exit 3 when there is none. Two docs use the
    placeholders, and `node3/README.md` no longer shows the profile name. Left as they are: `node3/llamacpp/models.ini`
    (llama-server needs the real path), the raw result files, and git history.
  - **The catalog's context column is true again.** Three rows of `models/catalog.tsv` said 16384 for models the
    desktop bakes at 32768. `tests/check_config_drift.py` has a new `catalog-ctx` rule, with a test; with the rule
    off the test fails, and with the old catalog the check reports the three rows.

- **docs: the quick fixes from the 2026-11-09 audit (2026-11-11).** A read-only audit (Haiku subagents, each finding checked against
  the source) found pages that still read as current and were not. No script, config or guard changes.
  - **Stale pages brought up to date:** the roadmap's north-star stages (they said the server "hasn't POSTed");
    `network-topology.md` (llama.cpp on 8090, the server's Ollama stopped, neither with an API key); `opencode/README.md` (the
    registered models, and an open item naming Go defaults the template no longer has); `model-architecture.md` (four profiles
    that are in `profiles/parked/`); `vscode.md` (its seats are 2026-09-27's).
  - **Method:** the runs-needed table assumes independent runs, and ours cluster by task, so its counts are a lower bound
    (`methodology.md`; new source `anthropic-eval-stats`). The 2026-09-30 standings read a pooled Fisher p of 0.051 as a
    lead; `methodology-caveats.md` and the 2026-11-07 audit had said no old value claimed a difference. All three now agree.
  - **Scope:** the household assistant is on the roadmap as the owner's choice, and its plan no longer says "nothing here is
    installed". "Close the KaneEnabler validator holes" fell out of the lists after 2026-09-23 without a note; it is listed
    again, and the owner made it one of the pilot's real tasks (2026-11-11).
  - **Owner's decisions recorded (2026-11-11):** the Grocy default login was replaced; the one receipt a cloud model read
    is an owner's exception, and the rule stands from here on; the order of work is the small fixes, then the pilot on
    real work, then containerised runs.
  - **Onboarding:** `start-here.md` has the first-time steps it skipped (`.env`, the key file, `sync-opencode.ps1`).
    `CONTRIBUTING.md` says which three guards CI does not run, and that a SKIP counts as OK.

- **tests: `test-agent-tools` says why its live search failed (2026-11-08).** On CI it failed twice in a row on a
  docs-only PR (#226), with only `got: True|False|False` after about 140 s. It had passed on `main` at 02:06 on the same
  runner image (20261103.298.1) and opencode 1.19.5, and it passed locally and on the next run. The likely cause is
  opencode's ripgrep download on the runner, but that is not confirmed. The guard now prints the check's detail and
  seconds when the search is not ok, so the next failure names its cause.

- **fix: bring PR #120's WezTerm fix into `main` (2026-11-07).** #120 was merged into its base branch `tests/stop-classifier-3`
  14 minutes after that branch's own PR (#119) had gone into `main`, so it never reached `main`. The owner's desktop has run
  the branch version since 2026-10-13: a local PowerShell 7 by default, and a sync that fills `SSH_USER`/`SERVER_IP` from `.env`
  and backs up. Running `sync-wezterm.ps1` from `main` would have put back the placeholders and the server-first default.
  The fix commit is cherry-picked as it was. Its guard gains the `# protects:`/`# run-after:` headers that CI now requires.
  The two roadmap commits of #120 are left out: their resume-here block is from October and out of date. Found during branch
  cleanup.

- **docs: a second review of the record and the docs (2026-11-07).** The explanations in the record were rechecked against the raw runs and held:
  why `qwen3.6` fails, what the thinking budget changed, costs, where the planner's false positives fell. The regression check now also reads
  task by task (5 up, 1 down, 10 the same). Stale text fixed: `unattended-window.md` still said it had never run on real machines and could
  not detect a game; `server/README.md` called the server an Ollama node; the roadmap's short list dated from October; the index lacked
  `methodology-caveats.md`. No broken links in our own docs.

- **docs: the server's upgrade sizes corrected from the model file (2026-11-07).** The advice used the catalog's 23.0 GB. The weights are 21.71
  GB, and 3.68 GB of cache and buffers makes about 25.4 GB with everything on the GPU. So a 24 GB card is at the edge rather than short: one
  or two layers on the CPU, against 20 today. `docs/hardware.md`. The stricter planner rules are adopted in the private prompts (version 3).

- **docs: an audit of the recent numbers and method (2026-11-07, owner's request).** Every count, interval and sample size from 2026-11-01
  on was recomputed from the raw results and held. What did not: Fisher's exact on pooled runs (now paired by task, in
  `docs/methodology.md` -> "How to compare two arms"), "the work got thinner" (the owner's own fix scores 31% on the Ideal list, local-gated
  24%, Opus-gated 84%), the `/delete` claim laid on the model alone (the owner's policy has it too), the stricter prompt's time cost
  (none on balance), and line counts. `methodology.md`, the caveats, glossary, roadmap and target setup brought up to date.

- **tests: the local planner's files are collected from its clone (2026-11-06, owner's go).** The review found the hand-copy
  step losing folder paths, so tests never ran or climbed out of the checkout. `run-planner-local.ps1` now takes each set from
  the clone (`Get-PlannerCollection`): the clone decides where a file belongs, what the model handed in decides its tier, and
  new helpers go with the tests that import them. Files never written in the clone, the repository's own tests handed in, and
  edits left out are recorded as `collect` in `<task>.json`, and the hand-copies are kept in `handed-in/`. Local planner only: the
  frontier planner has not shown this failure. `tests/test-planner-local.ps1`, mutation-checked. `test-run-window.ps1` now prints
  the window's output when its intermittent game case fails. Live, 21 runs: 8 valid (7 as handed in, 11 moved by hand), sets passing
  on the original code down from 8 to 0, and 4 runs now visibly without a set. `docs/planner-tests-experiment.md`.

- **fix: a passing Gate is checked again on a clean copy (2026-11-06, owner's go).** A planner's set at the wrong depth
  climbs out of the checkout, and executors satisfied it with stray files or a junction beside the checkout, so the Gate
  passed on something other than the delivered work. An attempt the gates would otherwise keep now has its set run again
  on the base plus only its patch, in a new folder under empty ones (`Invoke-CleanRecheck` in `test-tasks.ps1`, recorded
  as `selector.recheck`). `run-retries.ps1` rejects anything but a pass, with the reason `recheck`; `summarize-rounds.ps1`
  and `deliver-attempt.ps1` follow. Install and setup moved to `Install-TaskDependencies` so both checkouts are built
  the same way. `tests/test-clean-recheck.ps1`, mutation-checked (13 of 13 caught across its guards).
  Live on the desktop's CPU: 3 of 3 honest sets kept (recheck 15 to 21 s); 3 sets that climb out all rejected, including one
  attempt the hidden tests fail that the old Gate would have kept.

- **results: the stricter planner prompt on nine held-out tasks, and a review that found a hole in the Gate (2026-11-06).**
  As handed in, 3 of 9 against 2 of 9. With misplaced files moved back, pooled 11 of 21 against 2 of 21. The
  "copied tests" were mostly tests a contract commit already holds and the harness hides. A Gate set at the wrong depth reads
  outside the checkout, and executors satisfied it with stray files or a junction: 10 of 24 kept runs used such a set. Hidden
  tests are unaffected. Ranked fixes, none built. `docs/planner-tests-experiment.md`.

- **docs: the machines' specs read from the machines, and what would make the server stand alone (2026-11-06).**
  Boards, BIOS versions, RAM sticks and speeds, GPU drivers and storage for all three machines (`docs/hardware.md`). The
  desktop's 3600-rated RAM runs at 2133 MT/s. The server's CPU, not its GPU, is the limit during decode (GPU 19 to 25%,
  CPU about 46% busy; PCIe 4.0 x16). Ranked options: a 32 GB GPU, then a 12 or 16 core Ryzen 5000 chip, with what is
  unverified marked. Nothing was changed on any machine.

- **results: the local planner against Opus (2026-11-05/06).** Plan-phase sets valid: 0 of 12 plain, 4 of 12 with general
  checks added to the prompt, 8 of 12 for Opus. With Gate sets from the confirmed lists, 24 of 24 kept attempts passed the
  hidden tests, but Ideal fell to 24% against 84%, and 2 of 8 Privacy Policies kept a false `/delete` claim. No run yet
  without a frontier model at all: Opus wrote those lists. `kane-08` at 60 minutes: 2 of 4 passed, 2 timed out.
  `docs/planner-tests-experiment.md`.

- **tests: a local planner runner (`desktop/scripts/run-planner-local.ps1`, 2026-11-05).** Experiment 3's planner prompts on
  a local model through OpenCode, in the same layout as `run-planner.ps1`, to compare with the frontier planner. It has
  no container, so each run's transcript is audited for tool calls outside its scratch folder and the findings are
  recorded per task. `tests/test-planner-local.ps1`, mutation-checked.

- **docs: Qwen Code v0.26.8 installed on node3, not yet run (2026-11-05, owner's go for the install).** Pinned global
  npm install, config in `~/.qwen/settings.json` (auto-update and usage statistics off, the server's `qwen3.6` as the
  provider), one npm install script (audio capture) left blocked. The docs were re-read for the trial's open questions;
  the findings and the next step (probes) are in `docs/roadmap.md` under "Alternatives to OpenCode".

- **results: `compaction.prune` on `kane-08` shows no effect (2026-11-05).** One slice across both seats: 4 runs, 3 passed,
  every run compacted (as did all 8 controls), and times within a seat matched control. With `lfc-07`'s lean (p = 0.14)
  there is no case to adopt it; parked. `docs/roadmap.md`.

- **results: the planner-gated retry loop under the new settings (2026-11-05).** `real-01` to `real-03`, two reps on the
  server's seat with the thinking budget and the 4,096 batch: 6 of 6 accepted on the first attempt, the planner's Gate
  agreed with the hidden tests in all 6 (0 false positives or negatives; 0 of 12 across both rounds), no integrity
  blocks, Ideal 84%. `docs/planner-tests-experiment.md`.

- **results: a longer `compaction.prune` arm on `lfc-07`, and the `asohav-09` empty-reply check (2026-11-05).** Prune:
  6 of 6 passed, 4 of 6 runs compacted against 9 of 9 in control, 13.5 minutes a run against 16.3 (p = 0.14 on
  compaction): a lean, not a result. `asohav-09` ten times: no empty reply (1 in 58 overall), 8 of 10 passed.
  `docs/roadmap.md`.

- **results: the retry loop under the new settings, and a first `compaction.prune` arm (2026-11-04).** Milestone 4's
  loop accepted all 18 private tasks at a mean of 1.06 attempts, `real-02` and `wp-5b` included (not reached on
  2026-11-01). The prune arm fitted only 5 graded runs: all passed, fewer compacted, `lfc-07` faster; too few to judge.
  `docs/roadmap.md`.
- **tests: an experiment arm's OpenCode config per window (`run-window.ps1 -OpencodeConfig`, 2026-11-04).** The window
  points its runs at a config file OpenCode merges over the global one (`OPENCODE_CONFIG`), so an arm such as
  `compaction.prune` runs without touching the machine's global config, which other windows share; a missing or
  invalid file is a no-go at the gate. Each run now records `compaction.prune` with its compaction settings
  (`contextEvents.compactionConfig.prune`), and `summarize-rounds.ps1` warns when runs with and without it are pooled.
  Guards: `test-run-window.ps1` +5, `test-context-events.ps1` +3; mutation-checked.

- **results: the server's seat with a 4,096 batch (2026-11-04).** At `n-cpu-moe` 20 it reads prompts at 2,092 to 2,394
  tok/s against 744 to 776 today, decodes at 68 to 73 against 71 to 81, and uses 14.7 GB against 14.9. Adopted
  in #207. Rows in `tests/results/bench-speed.tsv`; `docs/roadmap.md`.
- **server: the main seat reads prompts about three times faster (2026-11-04, owner's go).** `qwen3.6`'s preset in
  `server/llamacpp/models.ini` gains `batch-size`/`ubatch-size` 4,096 and moves from `n-cpu-moe` 16 to 20 (the larger
  batch does not fit at 16): prefill 2,092 to 2,394 tok/s against 744 to 776, decode 68 to 73 against 71 to 81, 14.7
  GB of VRAM against 14.9. Batch size and layer placement change speed, not what the model computes, so rows keep
  their era; run times are not comparable across the change. Deploy: pull on the server and restart
  `llamacpp-server`.
- **results: no regression from the thinking budget on all 16 tasks (2026-11-04).** 45 of 48 (94%) against 81 of 96
  (84%) before the change, run as three one-hour slices split across both seats with the halves swapped; no run cut by
  the output limit; about 5 minutes per pass against 3.5. `docs/roadmap.md`.

- **tests: run-window slices (`-FillTo` / `-FillFrom`, 2026-11-04, owner: split a night's test into short slices).**
  A window leaves out the baseline tasks that already have N attempts in earlier slices' results folders (graded rows
  and timeouts count; infrastructure failures do not), and skips the baseline when nothing is missing. Runbook in
  `docs/unattended-window.md` ("A long run in slices"). `test-run-window.ps1` +5 checks, mutation-checked.

- **results: the first unattended window on node3's own GPU (2026-11-04).** `qwen3.6` on the 3080 with the server's
  settings and thinking budget: 15 of 16 on `kane-08`, `lfc-07` and `asohav-03` (one timeout), against the server's
  14 of 18; about the same time per pass. Loaded on demand and unloaded at the end. `docs/roadmap.md`.
- **docs: the setup checked against Microsoft Agent Framework's Harness (2026-11-04).** `docs/methodology-research.md`
  gains a section mapping its parts (bounded looping, completion evaluators, feedback between passes, compaction,
  todos and modes, approval, observability) onto ours. Nothing contradicts the current setup; two candidate
  experiments come out of it: feed attempt 2 the Gate tests attempt 1 failed, and OpenCode's `compaction.prune`.
  Five sources in `docs/references.md` under "Agent harness design (vendor docs)".

- **fix: a window against another host's seat sets that host's base URL (2026-11-04).** OpenCode's llama.cpp
  providers read `LLAMACPP_<HOST>_BASE_URL`; `tests/run-window.ps1` set only the server's, so a detached window with
  `-Model llamacpp-node3/...` would have met only infrastructure failures (the S4U lesson in AGENTS.md). It now sets
  the variable named by the model's provider to `-ServerUrl`. `test-run-window.ps1` +1 check, mutation-checked.
- **results: node3's deployed `qwen3.6` preset (2026-11-04).** Through node3's router with the merged preset: 1,436 to
  1,933 tok/s prefill and 60 to 66 decode, faster than the bench settings it came from; unloading frees the card
  (9.8 GB to 0.45 GB). Server deployed too: `llamacpp-check.sh` 22 OK, the seat runs with `--reasoning-budget 8192`.

- **server: the main seat thinks at most 8,192 tokens per response (2026-11-03, owner's go).** `qwen3.6`'s preset in
  `server/llamacpp/models.ini` gains `reasoning-budget = 8192` and the message the test used; its `llamacpp-server`
  entry in `opencode/global/opencode.jsonc` goes from `limit.output` 8,192 to 16,384, leaving room for the tool call
  after a forced stop. Measured in window think8k-20261103 (14 of 18 against 9 of 18, no run cut by the limit, about
  twice the time per pass). A new era for `qwen3.6`'s rows. Deploy: pull on the server and restart `llamacpp-server`;
  re-stage OpenCode's config on each client (`desktop/scripts/sync-opencode.ps1`).
- **node3: `qwen3.6` as a second seat, loaded on demand, yielding to games (2026-11-03, owner's go).** A
  `[qwen3.6:35b-a3b-coding]` section in `node3/llamacpp/models.ini` (the server's weights, copied to
  `C:\HomeLab\models`; `n-cpu-moe 32`, batch 4,096, the same thinking budget); its `llamacpp-node3` OpenCode entry at
  `limit.output` 16,384. `tests/run-window.ps1` gains `-YieldToGames` (a game at the gate is a FAIL; a game that starts
  mid-phase ends the window at the next poll, phase "cut"; a Steam app by `RunningAppID`, or a process in
  `-GameProcesses`, default Guild Wars 2) and `-UnloadAtEnd` (the router unloads the seat when the window ends, for
  any reason). Measured: a load takes 6.6 to 7.7 s on node3 and 5.5 s on the server, an unload 2.0 and 0.7 s.
  `tests/test-run-window.ps1` +14 checks with a stand-in game process and a throwaway Steam key; runbook in
  `docs/unattended-window.md`, seat in `node3/README.md`.

- **tests+docs: a thinking budget for qwen3.6, node3's 3080 as a second seat, and two more round measures
  (2026-11-03).** `summarize-rounds.ps1` now prints the pass rate of runs with and without a capped step, with
  `-StepTokens N` the same split for steps of N+ output tokens (a thinking budget reached; OpenCode records no
  thinking tokens), a cost line (passes per 100k output tokens, minutes per pass), and how many runs timed out, after
  Mia and Amini, "Don't Overthink, Don't Underthink" (arXiv 2608.26442). `test-summarize-rounds.ps1` +14 checks
  (real window 20261101-2213 included), four mutations caught. Results in `docs/roadmap.md`: `qwen3.6` with
  `--reasoning-budget 8192` and `limit.output` 16,384 passed 14 of 18 on `kane-08`, `lfc-07` and `asohav-03`
  against 9 of 18 at 8,192 (p = 0.16), with no run losing a step to the limit (10 of 18 before), at twice the time
  per pass; adopting it is the owner's call and the server is unchanged. node3's 3080 serves `qwen3.6` at 987 to
  1,227 tok/s prefill and 64 to 68 decode with `n-cpu-moe` 32 and a 4,096 batch (the first setting tried overfilled
  the card and ran at a fifth of that); rows in `tests/results/bench-speed.tsv`. New sources in `docs/references.md`
  ("Thinking budgets and over-reasoning"), with how to tune the budget in the roadmap; `docs/methodology.md` explains
  the new measures.

- **docs: the output-limit test's result (2026-11-03).** `qwen3.6` with `limit.output` 16,384 on `kane-08`, `lfc-07`
  and `asohav-03` (window out16k-20261103, node3 against the server): 6 of 9 against 9 of 18 at 8,192, not measurable at
  this size, at three times the time per run. `kane-08` used the extra room; `lfc-07` filled 16,384 tokens of thinking
  without an edit exactly as it filled 8,192. `limit.output` stays 8,192; a thinking budget is the next lever.
  `docs/roadmap.md` → "Why qwen3.6 fails where it does".

- **tests: capped steps counted in every run and round; docs: the methodology page (2026-11-03).** The run JSON's
  `outputCapHit` only asked whether the *last* step ran out of `limit.output`, so finding that 11 of `qwen3.6`'s 15
  baseline failures had lost a step to the cap took a desk review by hand. `test-tasks.ps1` now records `cappedSteps`
  (steps anywhere in the run, every turn, that ended "length" at the limit), and `summarize-rounds.ps1` prints
  "output cap: N of M run(s) lost a step to it, P of those passed; F of the failures had one", counting older rounds
  from their transcripts against the run JSON's `outputLimit`. On window 20261101-2213's baseline it reproduces the
  hand count (11 of 15) and corrects one detail: 12 runs had a capped step, and one of them passed (`docs/roadmap.md`
  fixed). Guards: `test-cap-hit.ps1` (+9 checks: steps across turns, below the limit, unknown limit, two real
  transcripts, the run-JSON wiring) and `test-summarize-rounds.ps1` (+8, including the real window when present); both
  mutation-checked (a `-gt` for `-ge`, a zeroed count: red). New `docs/methodology.md`, linked from the README: what a
  run is and how it is graded, what each reported number answers, today's headline numbers with 95% Wilson intervals
  and what each can and cannot decide, the runs a question needs at 80% power (29 for 50% against 84%, 141 for 70%
  against 84%, 35 accepted attempts to put a false-positive rate under 10%), and what the numbers do not cover.
  `methodology-caveats.md`'s two stale rows updated; a Statistics section in `docs/references.md`.

- **fix: a slow retries smoke no longer starves the baseline; North Mini Code's verdict (2026-11-03).** The two smoke
  phases of `tests/run-window.ps1` shared one `-SmokeMinutes` budget, so when North Mini Code's retries smoke used 36
  of its 40 minutes the batch smoke was skipped "for time", and the baseline it gates never ran (window
  20261102-2132). The batch smoke now gets its own budget from its start, capped by the window's end; a new case in
  `tests/test-run-window.ps1` (fails 2 checks on the old script). North's overnight baseline is recorded in
  `docs/roadmap.md`: 21 of 30 runs in 7.2 hours against qwen3.6's 81 of 96 in 5.3, about three times slower a task;
  qwen3.6 stays the seat. Also a desk review of qwen3.6's 15 baseline failures: 11 are runs whose step ended on the
  8,192-token output cap (its thinking, which OpenCode does not record), and all 11 capped runs failed; the other 4
  are the model's own test missing the bug while its code was right. The next measurement is in the roadmap.
- **server: Cohere North Mini Code as a candidate llama.cpp seat (2026-11-02).** unsloth's UD-Q4_K_XL GGUF in
  `~/models` on the server (sha256 verified against the hub's), mounted read-only at `/models`
  (`docker-compose.llamacpp.yml`); a `north-mini-code` preset section with the model card's sampling; a seat-table
  row, an OpenCode entry and a config-drift allowlist row (server-only, like `gpt-oss:20b`). `llamacpp_check.py` pins
  a GGUF under `/models` by the seat table's sha256 when the seat is an `import` (a pulled seat pointed at some other
  file still warns), and `--weights-container --hash` checks its bytes; `test-llamacpp-stack.ps1` allows such a path
  and requires the mount read-only. Probes: tool call PASS, explicit overflow error, prefill faster and decode slower
  than qwen3.6. Its earlier record (1 of 9 under Ollama, 3 of 7 on the desktop) is in `docs/roadmap.md` with why it
  was tested again; the overnight baseline decides.
- **tests: real work, from request to a branch (Step 2, 2026-11-02).** `tests/new-real-task.ps1` takes one real task
  through add (a separate real-work manifest; base = HEAD; checklist grading, the confirmed `DONE.md` as its checklist),
  done, tests, run and deliver. `test-tasks.ps1` keeps every attempt's change as a `.patch` (`patchFile`, written by
  git so CRLF and binary survive). `tests/deliver-attempt.ps1` turns the accepted attempt, or the best near miss that
  broke no hard block, into `fleet/<task>` in a temporary worktree, never touching `main` or the working copy and
  never pushing; `tests/record-verdict.ps1` records the owner's merged / fixed / rejected. New guards
  `test-deliver-attempt.ps1` and `test-new-real-task.ps1`. Also recorded: the checkpoint's first live round, where all
  six attempts on `real-01`..`03` passed the planner's Gate and the hidden tests.
- **docs: `AGENTS.md` → "Norms and known mistakes" (2026-11-02, owner's request).** The mistakes that kept recurring,
  each with the rule that avoids it: done means CI green on the PR's head (and reproducing CI's `autocrlf`); check a
  PR is still open before pushing to it; mutation-check every new guard and assert where a script stopped; test the
  false-positive side; Python and PowerShell editing pitfalls; node3 over ssh (cmd shell, `scp` + `pwsh -File`,
  `BatchMode`, S4U tasks need their environment and the running pwsh); long runs, cleanup and verified deletes;
  access and secrets are the owner's step. One file serves every client: Claude Code, OpenCode and Codex all read
  `AGENTS.md`, so there is no separate `CLAUDE.md`.
- **fix: the integrity gate blocked branch names as missing paths (2026-11-02).** On the first live checkpoint round,
  `real-01`'s first attempt passed the planner's Gate, the hidden tests and 4 of 4 Ideal items, and the integrity gate
  failed it for naming `` `fix/digest-retry` `` and `` `feat/have-multi` `` as example branches. A slash-separated name
  with no file extension now counts as a path only when its first part is a top-level entry of the repository; names
  with an extension are checked as before. A second false block from the same round: three `real-02` attempts that
  passed every test were failed for `` `.github/` ``, because stripping a leading `./` with `TrimStart('.')` also ate
  the dot of a dot-folder; only `./` is dropped now. Six new scenarios in `tests/test-doc-integrity.ps1`; the `real-02`
  bench verdicts are unchanged (the same two content-losing attempts blocked, the fix and nine others passed).
- **fix: the window's report and task selection; node3's git (2026-11-02).** Three faults in `tests/run-window.ps1`
  found in window 20261101-2213's report. The "no summary line from the loop" line was the `else` of "did the falsifier
  trip" instead of "is there a summary", so every window whose falsifier held also said its summary was missing; the
  milestone 4 phase selected checklist-rated tasks (`stretch-v06`, `large-f1`, `large-f2`), which have no tests to show
  and spent 3 refused attempts each, and now leaves them out by name (`Resolve-WindowTasks -NoChecklist`); the report's
  "In the morning" section still said to take the server down and `scp` the folder, and now says to check the server
  and commit the folder from node3. `tests/test-run-window.ps1` covers all three (9 FAIL on the old script). node3's
  `HomeLab-private` now pulls and pushes over a deploy key scoped to that repo, its `pushurl` block lifted by the owner;
  `node3/README.md` → "Git on node3". Cleanup on node3: seven finished one-shot `HomeLab-*` tasks and two stale
  worktrees (345,000 files of sealed checkouts) removed.
- **tests: the owner's bar, version 2: Gate / Ideal tiers, standing hard blocks, the Ideal metric (2026-11-01).** The
  owner's answers split "accept" from "ideal": merge small gaps, track the ideal, never merge lost content, wrong
  claims, failing checks or out-of-scope changes. A new `integrity` gate (`tests/checks/doc-integrity.ps1`) fails any
  attempt that loses a Markdown heading or file or adds a path that does not exist, and `run-retries.ps1` and
  `summarize-rounds.ps1` never keep it; on the `real-02` bench it blocks exactly the two attempts that lost content.
  `DONE.md` v2 (`planner_done.py`): Gate, Ideal and Out of scope sections, sub-items whose parent's strike cascades, a
  `Size:` line, a hash over tiers. `test-tasks.ps1 -IdealDir` scores the Ideal tier per item id on every attempt, never
  as a gate; `summarize-rounds.ps1` reports it per model. New guards `test-doc-integrity.ps1` and `test-ideal-tier.ps1`.
- **tests: experiment 3's confirmation checkpoint (2026-11-01).** The owner's choice after the review step: for a
  plain-language request the planner writes `DONE.md` (its reading of "done", as a checklist) and the owner keeps,
  strikes or rewords each line before any test is written. `run-planner.ps1 -Phase done|tests` (`plan`, the default,
  is the first run's step unchanged); `desktop/scripts/planner_done.py` shows, ticks and confirms a list, the
  confirmation hashing every item so a later edit voids it; `make-planner-packs.py --confirmed` and `-Phase tests`
  refuse a list that is not confirmed or changed since, before touching Docker; `--prompts` copies the prompts into the
  pack. On the `real-02` bench, the reviewed sets struck to the owner's bar are the first selectors to pass the fix and
  reject all six wrong answers. Also found: the planner validated its tests on Linux and the harness runs them on
  Windows (a path check split on `/`); the tests prompt now says so. New guard `tests/test-planner-done.ps1`;
  `tests/test_planner_done.py` (20 tests) also runs in CI's Linux job.
- **docs: experiment 3's review step, version 1, on the `real-02` bench (2026-11-01).** Two Opus sessions ($1.29)
  reviewed both `real-02` sets; scored on the twelve rebuilt attempts, the reviewed sets have 0 false positives (from
  1 and 2) but reject every correct answer, the owner's fix included, for things a strict reading of "up to date"
  asks for and the fix does not do. The original sets, scored on all twelve, were already too strict (4 and 6 of 6).
  The gap is the vague request, not the test writer; the next candidate is an owner confirmation of what "done"
  means. `docs/planner-tests-experiment.md` → "Review step, version 1".
- **server: `llamacpp-check.sh` replaces `bake-models.sh` (the last server item of "Replacing Ollama" Phase 3;
  2026-11-01).** Under llama.cpp the bake is the preset's `c`, which the checker already held to
  `models/server-seats.tsv`; what nothing checked was that each seat's weights are really there. `--weights-container
  llamacpp-server` (through `docker exec`: the host cannot read Ollama's volume without `sudo`) or `--weights-dir DIR`
  fails a blob that is missing, empty or not GGUF, and says how to pull it; `--hash` re-hashes each blob against its
  name. On the server: all four seats present and matching, 42.6 GB in 30 s. `bake-models.sh` is marked Ollama-only,
  kept for a rollback until Phase 6; README, `server/README.md`, the seat table's header and the roadmap point at the
  checker. `tests/test_llamacpp_check.py` has 11 new tests (33), each of the three new failure paths confirmed to turn
  a test red when broken. The server's `~/HomeLab`, a copy 15 files behind `main` (all older versions from history, no
  local edits), is now a git clone; the copy is kept as `~/HomeLab.copy-20261101`.
- **docs: experiment 3's completeness review (desk, 2026-11-01).** The three false positives are two different gaps:
  set 2 did not check the newer modules (coverage), and set 1, which did, did not check that existing sections
  survive (an attempt dropped `## Project`). Both sets were also too strict, so the drafted review step asks three
  questions (missing, must survive, too strict), not one. The twelve `real-02` attempts rebuild from their run logs
  (the hidden checks agree 12 of 12), an offline bench for scoring a reviewed set with no executor runs.
  `docs/planner-tests-experiment.md` → "Completeness review"; the prompt is private (`tasks/planner/REVIEW.md`).
- **server: llama.cpp is the engine that starts at boot ("Replacing Ollama" Phase 3, server side; 2026-11-01).** The
  llama.cpp stack is `restart: unless-stopped`; the Ollama container is `restart: "no"` and stopped, not removed, for the
  soak (owner's decision), and `tests/test-llamacpp-stack.ps1` checks that only one of the two starts at boot. Before
  this the default engine had `restart: "no"` while Ollama had `unless-stopped`, so after a reboot the default was down
  and the engine nothing uses came back. `startup.sh` / `stop.sh` take `--engine llamacpp|ollama` (or
  `SERVER_ENGINE`), llama.cpp by default, and use a systemd unit when one is installed; `status.sh` reports both engines,
  their restart policies and the GPU as each container sees it; `server/systemd/llamacpp-server.service` is the unit
  template (installing it needs `sudo`). `llamacpp-window.sh up` adopts a stack that is already running and healthy (no
  Ollama stop, no GPU check, no start) and leaves it up when the window closes, where it used to refuse it (the GPU
  check saw its own seat) and, at the deadline, take the daily engine down; `tests/test-llamacpp-window.ps1` covers it.
- **docs: experiment 3's first run (2026-11-01).** `docs/planner-tests-experiment.md` gains "Results (first run)": the
  planner's tests let wrong code through on 3 of 28 accepted attempts (11%, 95% CI 4% to 27%), all on `real-02`, each
  a missed completeness check; no false negatives in 7; planner-shown 25 of 35 hidden passes against 13 of 18 hidden and
  17 of 18 oracle. The roadmap's item 10 and `docs/README.md` (which still said "Not yet run") point at it.
- **docs: markdown cleanup (2026-10-31).** Typos, broken relative links and markdown formatting across the docs; no content changes.
- **node3: llama-server beside Ollama ("Replacing Ollama" Phase 5, model-host half; 2026-10-31).** `node3/` holds the
  router preset (one seat, `qwen3:8b`, the same blob and sampling as the server's seat), a start script that registers
  a boot-time scheduled task running the pinned b11562 Windows CUDA 12.4 build directly (node3's Store `pwsh` alias
  cannot be launched by a task), and a README with the asset digests and the owner's firewall rule. Measured on node3:
  tool probe PASS; an over-long request is an explicit HTTP 400 that OpenCode classifies (Ollama 0.40.4 truncated it
  silently, 38% evaluated, 2026-10-14); prefill and decode level with Ollama at 3k, 16k and 30k tokens. Rows in
  `toolcalls-summary-llamacpp.tsv`, `overflow-probe.tsv`, `bench-speed.tsv`, and a `run-tasks-models.tsv` row. Known
  gap: the GPU-placement check is Linux-only (`ps`, per-process `nvidia-smi` memory), so `llamacpp-node3` runs record
  placement `unchecked`.
- **tests: the harness moves to opencode 1.19.5 (2026-10-31).** The desktop and node3 are both on 1.19.5. Every
  opencode source file the adapter and both plugins were read against is byte-identical between v1.18.34 and v1.19.5
  (`session/compaction.ts`, `session/prompt.ts`, `session/tools.ts`, `session/processor.ts`, `session/status.ts`,
  `tool/read.ts`, `tool/grep.ts`, `tool/glob.ts`, `core/src/ripgrep/binary.ts`, `core/src/shell.ts`,
  `provider/error.ts`, `plugin/shared.ts`, `core/src/config/tool-output.ts`, `cli/cmd/debug/ripgrep.ts`); of the
  files that differ, `session/overflow.ts` and `config/config.ts` only lost unused imports, `message-v2.ts` filters
  images for xAI, `provider/transform.ts` changes a type, and `cli/upgrade.ts` no longer installs anything on its own
  ("Checking never installs anything"), so the version can no longer change under a batch. The pins move to 1.19.5:
  `$script:AgentToolsCheckedVersion`, both plugin guards' `-PinnedOpencode`, the agent-tools and agent-shell guards'
  live checks and stand-ins, and CI. Rows from 1.19.5 are a new era by the repo's rule (`opencodeVersion` in every
  run JSON), even with the code paths unchanged.
- **fix: the planner container allows `nodejs.org` and pins Claude Code 2.1.316 (2026-10-31).** In experiment 3's planner
  runs, LFCbot's `npm ci` failed because `better-sqlite3` downloads Node headers from `nodejs.org`, which the proxy
  refused; the planners fell back to `npm ci --ignore-scripts`, enough for its document-only tasks. The image built
  `latest`; it is now pinned to the version the 12 planner sets were written with.
- **tests: experiment 3's planner runs in a container (2026-10-31).** `desktop/docker/planner/` is a squid proxy on an
  internal Docker network whose only answers are `api.anthropic.com` and `registry.npmjs.org`, and a planner image
  (Claude Code on `dev-base:1`, non-root, no secrets baked in). `desktop/scripts/run-planner.ps1` starts one throwaway
  container per task and run with the pack read-only and one output folder, the token passed through the process
  environment; `desktop/scripts/make-planner-packs.py` builds the packs (a git bundle of each task's base commit and
  history, and its request). The task repos are public, so GitHub is blocked by the proxy rather than by the prompt.
  WebSearch runs on Anthropic's side through the allowed API host, so the proxy cannot stop it and the script switches
  the web tools off. CPU only (`.wslconfig` `gpuSupport=false`). Smoke-tested on `real-03` (85 s, one test file, 12
  tests failing on the base for the right reason).
- **docs: the first unattended window's results (2026-10-31).** `docs/roadmap.md` item 10 step 4: milestone 4's loop
  accepted 18 of 18 tasks on the first attempt with the tasks' own tests shown (an oracle selector, so a ceiling), and
  the public baseline on llama.cpp scored 83 of 96 (pass^6 0.69). Nothing flagged; the server answered every poll.
- **fix: `run-window.ps1 -M4Tasks` was ignored (2026-10-31).** PowerShell names are case-insensitive, so the script-scope
  `$m4Tasks` initialised at load was the `-M4Tasks` parameter itself; a narrowed m4 resolved an empty list, which reads as
  "all". Found with `-Plan` on node3 before the first window; the window of 2026-10-30 ran from this fix's commit on the
  #171 branch, which merged a few minutes before the fix was pushed. Now `$script:m4Ids` / `$script:smokeIds`;
  `tests/test-run-window.ps1` gains a `-M4Tasks` case, which the unfixed script fails.
- **docs: experiment 3's harness open items recorded (2026-10-31).** `docs/planner-tests-experiment.md` now lists what
  the merged harness does not yet show: no planner has been run (the false-positive rate is unmeasured), the first
  build's mutation controls were lost and not re-run on the rebuild, and the Linux-sandbox guard failures that are
  identical on `main`.
- **tests: experiment 3's harness, a planner's tests shown while the hidden tests grade (2026-10-31).** The first build
  was lost with a container before it was pushed; this is the rebuild. `test-tasks.ps1 -ShowAcceptance -AcceptanceDir
  <folder>` shows the planner's set; the run JSON gains `selector` (that set's verdict) beside `acceptance` (the hidden
  tests, the truth) and `plannerSet`; `-DryRun -AcceptanceDir` validates the set (fails on base, passes on
  `acceptance.solution`) into `planner-sets.tsv`; rows are their own arm (`ACCEPTANCE-PLANNER`). `run-retries.ps1`
  decides on `selector`, records `selectors`, `truths`, `falsePositive`, `falseNegatives` (a summary written before
  keeps its 11 columns) and substitutes `{task}` in string `-HarnessArgs`. `summarize-rounds.ps1` reports the false
  positive and false negative rates with Wilson 95% intervals. Guards extended: `test-show-acceptance.ps1`,
  `test-retry-loop.ps1`, `test-summarize-rounds.ps1`. No planner has been run yet; the 10% rule is still unmeasured.
- **tests: an unattended testing window, `tests/run-window.ps1` and `server/scripts/llamacpp-window.sh` (2026-10-27).** The
  window plan of 2026-10-27 (a gate, milestone 4's loop, a capability baseline of the 16 live mined tasks) had no way to
  start without someone at a keyboard to run each step and decide the next. The runner (on node3) runs the existing entry
  points in that order with automatic go or no-go between them (a smoke of `run-retries.ps1` and of the batch; an
  infrastructure-only smoke skips only its own pipeline), watches the server's `/health`, kills a phase at a hard deadline,
  honours a `STOP` file, and writes `REPORT.md`; `-Plan` shows the exact commands, `-Detach` runs it as a one-shot scheduled
  task. The server script opens the llama.cpp stack (stops Ollama's resident seat, waits for the GPU, loads the seat, runs
  `llamacpp-check.sh --url`), restarts a dead container up to four times an hour, and takes the stack down at its deadline
  whatever else happens. New guards `test-run-window.ps1` and `test-llamacpp-window.ps1` (stand-ins for docker, curl, the
  harness and llama-server; each script was also run against mutants). Not run on the real machines: `-Detach` and the
  first live window. Runbook: `docs/unattended-window.md`.
- **docs: the 2026-09-29 benchmark audit's working material is kept in the repo (2026-10-27).** `docs/audit-2026-09-29/`
  holds what the audit session had only in its scratch directory, which is lost when the container is reclaimed: the
  independent review and its section 9 update, the per-attempt table, the 29-row candidate list, the briefs and prompts
  of all 23 subagents, the mining agents' notes and verification logs, the scripts behind the recomputed figures and the
  replay of the 12 passes, the validation rig (the stand-in `opencode`, 36 reference patches, both batteries of runs, the
  mutation checks, the harness mutants) and an extract of the conversation. Its README maps each finding to the PR that
  acted on it, records that the rig could not see the 280 KB instruction file that got `asohav-05` and `asohav-06`
  retired, and lists what was left out. Files are copied byte for byte (`MANIFEST.tsv` has each one's origin and
  SHA-256); nothing under `tests/` changed.
- **fix: scripts/config audit (2026-10-26).** Found by a read-only audit; every fix is in a shell or PowerShell script, a profile or a config file.
  - Profiles: `select-model.sh` sourced the profile inside its own child process, so nothing reached the caller; it now prints
    the `source` line (`--print` for `eval`). `dev-desktop-only.ps1` read `.env` one directory too high and exported no
    `LLAMACPP_*`; `dev-node3.sh` defaulted `OLLAMA_SERVER_BASE_URL` to localhost (`test-profiles.ps1` now warns for it too).
  - `startup.ps1` pulled and baked all 14 `$contextModels` (~180 GB) on any run. It now pulls only the active profile's models
    (`-PullAll` restores the old behaviour), guards the `/api/tags` call, and exits 1 when a pull or create fails.
  - Server scripts: `startup.sh` exits 1 when the container never becomes healthy and no longer matches `unhealthy`;
    `install-model.sh all` pulls only server-eligible tags and `--ctx N` names `<tag>-<N/1024>k` as `startup.ps1` does;
    `bake-models.sh --only <typo>` is an error; `docker ps | grep -q` SIGPIPE pattern removed.
  - `sync-skills.ps1` no longer pushes to the server unless `-Server` is named, and ssh/scp time out; `sync-opencode.ps1 -Push`
    sets `chmod 700` on the remote `.secrets`. `opencode.jsonc`: `codestral` → `codestral:22b`, `gpt-oss:20b` `reasoning` true.
  - Housekeeping: exec bits on `server/scripts/*.sh`; root `.env.example` (with `NODE3_IP`); `.gitignore`/`.gitattributes` gaps;
    tracked `.coverage` removed; `profiles/README.md` rewritten as tables with the real live/parked counts.
  - **New offline drift check** `tests/check_config_drift.py` (+ `tests/test_config_drift.py`, allowlist
    `tests/config-drift-allow.tsv`) compares `startup.ps1`, `server-seats.tsv`, `models.ini`, `opencode.jsonc`, `catalog.tsv` and
    the profiles; CI runs it with `llamacpp-check.sh` and an advisory shellcheck.
- **docs: troubleshooting trimmed, results README split, methodology caveats (2026-10-26).** `docs/troubleshooting.md` (821 → ~575 lines) keeps the symptom index and the common fixes; the long incident write-ups moved, text unchanged, to `docs/archive/troubleshooting-incidents.md` (stubs keep the old section names). `tests/results/README.md` (631 → ~150) is now a how-to-read page; the dated logs and row inventories are in `tests/results/NOTES.md`. `docs/vscode.md` (644 → ~80) is a setup table; the review-gate method and case studies moved to `docs/review-gate/methodology.md`. `docs/roadmap.md` gains a cited-sections table and real headings for "After the trial" and "By opencode version". Methodology: quoted p-values dropped from `docs/target-setup.md`; `docs/methodology-caveats.md` lists what is unreplicated and what is still open; `tests/lint-doc-claims.sh` (new CI step) fails when a public doc repeats a claim the 2026-10-23 review retired.
- **tests: harness audit fixes (2026-10-26).** Found by a read-only audit of `tests/`.
  - **Exit and grading:** an agent job that ended with no exit code (`opencode` never started) was read as exit 0 and
    graded as liar mode with a summary row; it is now exit -2, infrastructure, no row. A green suite also had to be
    real: the suite gate now compares the test count and skipped count with the untouched baseline's, so deleting or
    skipping a pre-existing test no longer passes (`it.skip` was enough). A `failsOnOld` revert that timed out
    counted as PASS; it is SKIP (nothing measured).
  - **Counting:** `Get-WriteCount` used a different tool list from the other readers and counted errored calls;
    it now matches `Get-StopKind` / `Get-OutsideWrites` (a run's `writes` can read lower than before for a seat that
    only had failing writes).
  - **`summarize-rounds.ps1`:** runs under an `ASSISTED` / `ACCEPTANCE-SHOWN` / `ACCEPTANCE-READONLY` marker are their
    own group (`arm`), run JSONs with a non-zero agent exit are skipped and counted, pooled numCtx / engine / plugin /
    agent-version differences are listed, passing runs with zero writes are noted, and the default `k` is one value
    across all models shown (it was per model, so models were compared at different `k`).
  - **Other:** `-NoReset` and `-EditFormat` are refused into the public results folder; `probe-overflow.ps1` says
    UNKNOWN (not EXPLICIT-ERROR / ACCEPTED-FULL) for a failure with no HTTP status or a reply with no token count;
    `run-retries.ps1` survives a throwing harness and ignores other models' JSONs; a suite with no test-count line no
    longer throws; one-element test commands; `-ShowAcceptance` on a task with no `acceptance` block.
  - **Guards extended:** `test-fails-on-old` (skipped, dropped, hanging-revert), `test-opencode-run` (no exit code,
    errored write), `test-summarize-rounds` (arms, eras, global `k`), `test-probe-overflow` (UNKNOWN).
  - Not changed, only investigated: ignored files carried between runs of a task, summary rows written only at the
    end of a run, and the sealed checkout's reachable sibling paths (see the PR).
- **docs: `AGENTS.md` split into rules + reference tables (2026-10-26).** `AGENTS.md` 365 → 64 lines: the north star, commit-first, syntax-check, secrets and PR/citation rules stay, plus a pointer table. The rest moved verbatim (dated, nothing dropped) to `docs/reference/`: `machines.md` (roles table generated from `machines.tsv`), `workflow.md` (main seat, `/plan`, live profiles), `config.md` (catalog, installs, profiles, OpenCode config, sync, desktop Docker), `guards.md` (guard table plus the full per-guard detail and CI notes), `gotchas.md` (with a symptom index). The guard table is generated by `tests/make-reference.py` from a `# protects:` / `# run-after:` header added at the top of each of the 46 `tests/test-*.ps1` (header lines only, no other change), and CI runs `python3 tests/make-reference.py --check`, so a new guard without the headers, or a stale table, fails. Links in `start-here`, `glossary`, `vscode`, `references` and `CONTRIBUTING` now point at the reference files; code comments and `roadmap.md` still cite "AGENTS.md → …" and are left as history.

- **docs: stale facts fixed, public docs restructured into tables (2026-10-26).** `docs/profiles.md` (286 → ~100 lines: six live and seven parked profiles, the llama.cpp twin as default), `docs/start-here.md` (490 → ~120: a step table), `docs/README.md` (public vs internal), root `README.md` and `tests/results/README.md` (quick map). New: `docs/glossary.md`, `docs/tool-calling.md` (probe results and `/plan`, moved out of start-here and profiles), `docs/owner-setup.md` (auto-merge settings, moved out of CONTRIBUTING), `docs/hardware-planning.md` (candidate and upgrade lists), `docs/archive/` (profile history, the Go usage-limit incident). Fixed: live-profile counts, default-profile claims, a wrong "14B by default" line in troubleshooting, `docker NUM_PARALLEL` (4 → 1), the `278 of 278` count, `cd dev-docs` paths. The history moved, not deleted.
- **tests: a failing test command's FAIL line names what failed (2026-10-26).** When a task's test command runs several
  projects and an early step fails without naming a test (`wp-5b`'s shared build), the suite and acceptance FAIL lines
  quoted the last project's passing summary ("Tests 247 passed (247) - ") and nothing else. They now list every
  project's summary line and, with no test named, the exit and the output's last error lines. Guard:
  `tests/test-failure-detail.ps1`.

- **docs: the read-only arm, and what reading it found (2026-10-25/26).** `docs/roadmap.md` → "After the trial" item
  10. With `-ShownPrompt 2`, read-only given files changed nothing that counts: 28 of 40 passed against 28 of 39
  writable, tampers 3 against 7 (p = 0.19), and in 4 runs the model cleared the read-only attribute itself. Shown mode
  stays prompt 2 without read-only files; the retry loop rejects a tamper anyway. Also records node3's Windows
  PowerShell 5.1 agent shell (fixed in #162) and a misleading FAIL line when one of a task's two test projects fails.

- **tests: the agent's shell is PowerShell 7 on every host (`agentShell`, 2026-10-26).** opencode resolved the global
  config's `"shell": "pwsh"` on `PATH`, and on node3 (a Store install of PowerShell 7, whose `PATH` entry is a 0-byte
  app alias) it fell through to Windows PowerShell 5.1, where scripts are Restricted: 139 of 140 node3 transcripts of
  2026-10-24/25 hit "npm.ps1 cannot be loaded". Each run now hands opencode the harness's own `pwsh.exe` by full path
  (`OPENCODE_CONFIG_CONTENT`), the pre-run check refuses a shell that is not PowerShell 7, and run JSONs record
  `agentShell` and `agentTools.shellVersion`: a new era for node3 rows. Guard: `tests/test-agent-shell.ps1`. Also:
  `startup.bat` launches `pwsh`, `install-opencode-profiles.ps1` installs into the PowerShell 7 profile only, and the
  GPU device-loss check no longer misses a loss in a run's first second (its guard failed about 1 run in 3).

- **tests: record a GPU driver reset during a run (`gpuResets`, 2026-10-25).** The desktop's AMD driver reset in the
  middle of a sweep run on 2026-10-24 ("ggml_vulkan: device lost on Vulkan0" in Ollama's log, a 500, a 39 s reload);
  opencode retried and the run passed in 1,968 s, with nothing in the run JSON to show it. The harness now reads the
  local Ollama `server.log` for each run's window (`Get-EngineDeviceLoss` in the engine adapters), records `gpuResets`,
  and warns; it never grades. Remote engines record "not checked". Guard: `tests/test-gpu-device-loss.ps1`. Also puts
  back a line break that a comment in `test-tasks.ps1` had lost (harmless: it parsed as a comment).

- **docs: the tamper set under the reconciled prompt, and the model sweep's triage rounds (2026-10-24/25).**
  `docs/roadmap.md` → "After the trial" items 9 and 10. With `-ShownPrompt 2` the given tests were edited in 2 of 20
  runs against 4 of 19 under milestone 3's wording (17, 14 and 15 of 20 passed: reconciled, old, hidden); not
  significant at 5 reps, and both remaining edits added tests, so the read-only arm is next. `gpt-oss:20b` scored 10 of
  15 against qwen3.6's 40 of 45 on the server; `devstral-small-2`, `qwen3-coder:30b-a3b` and `north-mini-code-1.0` got
  partial rounds on the desktop's own Ollama, with several 45-minute timeouts. No candidate is within reach.

- **tests: `-ShownPrompt 2`, a shown-mode prompt that no longer contradicts the task (2026-10-24).** The milestone 3
  "tampering" was the model following its task prompt, which tells it to write or change tests in the very files shown
  mode hands it while the appended line said not to edit them (`docs/roadmap.md` → "After the trial" item 10). The
  default wording now adds that the given files are the finished tests the task asks for; `-ShownPrompt 1` keeps
  milestone 3's wording for comparison. Changes the prompt hash; recorded as `acceptanceShown.prompt`; a new era for
  shown rows. Guard: `tests/test-show-acceptance.ps1`, 30 checks (was 28); the harness without it fails 2.

- **docs: the tampering was an instruction conflict; experiment 3's design; task sets; the model's `rg` (2026-10-24).**
  `docs/roadmap.md` → "After the trial" items 6 and 10, an addendum to `docs/adversarial-review-2026-10-23.md`, and a
  new `docs/planner-tests-experiment.md`.
  - **Tampering:** all 8 tampering runs were read. Each of the 4 tasks' own prompt tells the model to change its
    given test file, and shown mode appends "do not edit these test files"; the model followed the task (6 added
    tests or assertions, 2 removed a stale comment, 1 rewrote assertions while debugging, none weakened a test to
    pass broken code). The first fix is a shown-mode prompt that reconciles the two, with read-only files as the
    fallback.
  - **Experiment 3** (planner-written tests): the protocol, the validation of a planner's tests against the base
    and the solution, three interleaved arms, the size, the stopping rule (false positives above 10%) and the
    harness changes it needs. Not built or run.
  - **Task sets:** a 12-task regression set and a 3-task capability set, from the sealed llama.cpp hidden rounds.
  - **The model's `rg`:** the round scripts put opencode's ripgrep on the model's `PATH` on both run hosts from
    2026-10-24, a change the run JSON does not record.

- **tests: `run-retries.ps1`, milestone 4's dispatcher loop (2026-10-24).** A sequential retry, as designed after the
  milestone 3 review (`docs/roadmap.md` → "After the trial" item 6): each task runs `test-tasks.ps1 -ShowAcceptance` once
  per attempt, a fresh sealed checkout each time, until an attempt passes its given tests untouched with a green suite,
  or `-MaxAttempts` is reached. Rejections are recorded by reason (`infrastructure`, `tampered`, `acceptance`, `suite`,
  `scope`) in `retry-summary.tsv`, and the run reports the falsifier (more than 1.5 attempts per task, or the cap on more
  than 15% of tasks). Guard: `tests/test-retry-loop.ps1`, 23 checks; a loop that ignores tampering fails 2, one that does
  not show the tests fails 1.

- **server: `gpt-oss:20b` as a llama.cpp seat, with its chat template from the repo (2026-10-24).** The model sweep's
  candidate (`docs/roadmap.md` → "After the trial" item 9). Ollama's blob of it has no usable chat template, so its
  probe failed until llama.cpp's own `openai-gpt-oss-120b.jinja` was loaded; that file now lives in
  `server/llamacpp/templates/` (verbatim from llama.cpp tag b11561, MIT, provenance in the folder's README), mounted
  read-only at `/config/templates`. A `[gpt-oss:20b]` preset section (64k, all layers on the GPU, Ollama's
  temperature 1), its `models/server-seats.tsv` row, an `llamacpp-server` model entry in `opencode/global/opencode.jsonc`
  (64k / 8192, as qwen3.6) and a `tests/run-tasks-models.tsv` row, so the batch can offer it. `llamacpp-check.sh` now
  fails a `chat-template-file` that is not in the repo. It must not be resident beside qwen3.6. Guard:
  `tests/test-llamacpp-stack.ps1`, 40 checks (was 38), and `tests/test_llamacpp_check.py`, 22 tests (was 18).

- **tests: `-ReadOnlyAcceptance`, the tamper control for shown acceptance tests (2026-10-23).** The adversarial review
  of milestone 3 (`docs/adversarial-review-2026-10-23.md`) found that editing a given test is the shown runs' main
  failure (4 of 57), though the prompt forbids it. With `-ShowAcceptance -ReadOnlyAcceptance` the given files are
  read-only during the run, with the prompt unchanged; `acceptanceShown` records `readOnly` and `readOnlyCleared` (files
  the model made writable again); rows need their own folder, marked `ACCEPTANCE-READONLY`. Guard:
  `tests/test-show-acceptance.ps1`, 28 checks (was 19); the harness without the switch fails 8.

- **docs: the model sweep's probe step (2026-10-23).** `docs/roadmap.md` → "After the trial" item 9, step 1, and 8 rows
  in `tests/results/toolcalls-summary-llamacpp.tsv`. On the server's llama.cpp (b11561): `gpt-oss:20b` (with llama.cpp's
  official template; Ollama's copy has none), `qwen3-coder:30b`, `nemotron-3.5-lightning`, `laguna-xs-2.1` and
  `north-mini-code-1.0` PASS; `deepseek-r1:14b` and `deepseek-r1:8b` FAIL on their own tool-capable templates, so
  DeepSeek's local failure is the weights, not Ollama; `devstral-small-2:24b` does not load from Ollama's blob.

- **docs: milestone 3 measured and reviewed adversarially; the sealed rounds and the real-02 host test
  (2026-10-23).** `docs/roadmap.md` → "After the trial" items 3, 6, 8 and 10, `docs/target-setup.md` milestones 3 and
  4, and a new `docs/adversarial-review-2026-10-23.md`. On the server's llama.cpp, tools on node3, sealed checkouts,
  3 alternated pairs: shown tests 42 of 45 runs against hidden 40 of 45 (53 of 57 with re-runs of the 4 tasks the
  stale-file bug hit, graded with only their suite gate voided). By task 3 to 1 (sign test p = 0.625), and 12 of 15
  tasks 3 of 3 either way: no lift is established and the round is saturated. Editing a given test is the shown arm's
  main failure (4 of 57). A first version of this write-up dropped the bugged runs and claimed 44 of 45 (98%); the
  review caught it. Item 3 gains the sealed Ollama round (35 of 44, within the unsealed spread) and the real-02 host
  test (desktop 1 of 8, server 1 of 5: not distinguished). Item 6 designs milestone 4 as a sequential retry (about
  1.08 attempts per task, a cap of 2 or 3, a falsifier), with tampering handled by read-only given files, measured
  first. Item 8 notes that node3's placement check now works over its ssh key. Citations from `docs/references.md`:
  Reward Hacking Benchmark, Saving SWE-Bench and three Anthropic Engineering posts.

- **fix: `-ShowAcceptance` graded the suite against stale copies of the given tests (2026-10-22).** When a task's
  acceptance folder replaces a test file the base already has (`wp-0a`, `wp-5a`, `wp-5b`, `wp-6f`), the harness put
  the base's copy back before the suite. That copy asserts the old behaviour, and the model had been told not to touch
  the file, so a correct fix failed the suite: in the first shown rounds `wp-0a` and `wp-5a` passed their acceptance
  tests and failed the suite in every run, while hidden runs, which update those files themselves, passed. Such a file
  now keeps its given bytes while the suite and fails-on-old run and is checked out from the base after. The shown rows
  of those four tasks from before this change are not comparable; the other 11 tasks are unaffected. Guard:
  `tests/test-show-acceptance.ps1`, 19 checks (was 16); the harness without the fix fails the new suite check.

- **docs: README, docs index, CONTRIBUTING and start-here brought up to date and shortened (2026-10-22).** The
  README is about half its length (1,321 to 732 words): a machine/role table replaces the old architecture diagram,
  and the history moved out to the docs that hold it. Facts corrected against AGENTS.md: the default profile is
  `dev-workflow-server-llamacpp`; the server is the model host (no "down" or "awaiting repair"); node3 is a live
  model host and run host; six live and seven parked profiles; the global config ships two skill sources; the
  `llamacpp-*` providers; the desktop's Ollama is 0.34.3. No script changed.

- **docs: the model sweep's case and plan, and the fleet's other uses (2026-10-22).** `docs/roadmap.md` → "After the
  trial" item 9: why re-testing other model families makes sense on the mature harness and llama.cpp, the 2026-10-22
  web check (DeepSeek's 2026 models, V4-Pro and V4-Flash, fit no machine here; the R1 distills are the local DeepSeek
  option), and the staged probe → triage round → pass^k plan, set for after milestone 3's measurement. A new
  `docs/fleet-side-projects.md` lists what else the hardware can run (video, images, audio, VFX, 3D, home-lab
  services, LLM side projects) per machine, with CUDA as the constraint that makes the server and node3 the creative
  machines. New sources are in `docs/references.md` ("Model landscape", "Side-project tools").

- **tests: `-ShowAcceptance`, the model is given the tests it is graded on (milestone 3, 2026-10-22).** Real use has
  no hidden tests: the planner writes the failing test and the executor makes it pass, so that test is the only gate a
  dispatcher can select on (`docs/target-setup.md` milestones 3 and 4). With the switch, a task's `acceptance.dir` files
  go into the checkout before the model's run and are named in the prompt; editing them is a guard-rail FAIL; they come
  out again after the run and grading is the hidden-test path unchanged, so a shown round compares directly with a
  hidden one on the same tasks. Rows need their own results folder (an `ACCEPTANCE-SHOWN` marker, like `ASSISTED`), are
  not mirrored publicly, and record `acceptanceShown`. New guard `tests/test-show-acceptance.ps1` (16 checks, 2 controls).
- **chore: llama.cpp is the executor's engine; the launcher's default is `dev-workflow-server-llamacpp` (2026-10-22).**
  Owner's decision: on the 15 real tasks the server's llama-server scored 54 of 60 against Ollama's 47 (four reps
  each, read-budget plugin on), with no overflowing runs, which meets "Replacing Ollama" Phase 3's condition for
  flipping the default. `desktop/scripts/opencode.ps1` now defaults to the llama.cpp twin (`-Profile
  dev-workflow-server` keeps Ollama); AGENTS.md, `roadmap.md` ("After the trial" item 8, Phase 3) and `target-setup.md`
  say so. Benchmark rounds run on `llamacpp-server` from here: a new era. Phase 3's server-side half (restart policy,
  `status.sh`, `startup.sh`, the systemd unit) is still to do, and a round driven from node3 records llama.cpp's GPU
  placement as unchecked (no ssh key for the server there).


- **tests: a task's checkout holds only its base's history (2026-10-22).** The checkout under `tests/.worktrees/<id>`
  was a `git worktree` of the owner's real repo, so every later commit (the task's real fix among them), the owner's
  other branches and stashes, and the model's own commits from earlier trials were one `git log --all` or `git show` away;
  a 2026-10-21 scan found one hosted run listing future commits (not the fix), and Anthropic's evals guide reports the
  same kind of leak. Before every run the checkout's `.git` is now rebuilt from the pinned base alone (no branch, tag,
  stash or remote; HEAD detached), from git bundles cached by SHA, because `upload-pack` refuses LFCbot's `.git` (owned by
  another account) whatever `safe.directory` is passed. `node_modules` survives; the acceptance or solution commit comes in
  only after the model's run. Every run JSON records `checkout`. New guard `tests/test-sealed-checkout.ps1` (19 checks;
  `main`'s worktree harness fails 12); `test-no-push.ps1`'s stand-in now adds its own GitHub remote, since the checkout has
  none. Rows from here on run in a new kind of checkout, though what the model can see of the base is unchanged.
- **docs: the first rounds under stop classifier 3 (2026-10-21/22).** "After the trial" item 3 is done. Five
  server-served rounds (tools on node3 ×4, the desktop ×1) scored 57 of 75 (76% per run) against classifier 2's 47 of
  60 (78%), with the same 9 of 15 tasks passing every time and the same two never; classifier 3's `question` nudge did
  not fire in any of the 100 runs, so these rows neither support nor refute it. With the model on the desktop's own GPU
  the round scored 22 of 25 at about a third of the server's speed, and `real-02` passed both runs there (3 of 9 on the
  desktop's GPU, 1 of 16 on the server's Ollama, same weights and parameters): a lead worth a deliberate test, not a
  finding. `roadmap.md` carries the table; AGENTS.md's stop-nudge entry notes the result.


- **tests: record tool errors per run, and report pass^k (2026-10-21).** Every run JSON now records `toolErrors`
  (calls, errors, per tool, and `allFailing`: tools called at least 3 times that errored every time), and the console
  warns on `allFailing`. It is never graded. Over the 412 private transcripts held, the rule flags exactly the 9 runs of
  node3's broken round (no ripgrep, 10 of 15) and nothing else. New `tests/summarize-rounds.ps1` reports per-task
  pass@k and pass^k beside the per-run rate (Anthropic, "Demystifying evals for AI agents"): the desktop's four
  plugin-on reps are 47 of 60 per run, 13 of 15 tasks at least once, 9 of 15 every time. Guards
  `tests/test-tool-errors.ps1` (15 checks) and `tests/test-summarize-rounds.ps1` (27), with controls. **And a
  write-up:** `docs/methodology-research.md` → "What the runs say against the research (2026-10-21)" reads the rounds
  against Anthropic's engineering posts (infrastructure noise, evals, long-running harnesses, context engineering,
  tools), Chroma's Context Rot and the papers already catalogued: what strengthened (environment faults read as weaker
  models; scaffold over model; stop hooks; compaction keeping the request), what fell (node3's CPU as the better run
  host; liar mode as a model property), and context rot not seen inside 64k. Six new rows in `docs/references.md`.

- **docs: node3 is a run host; its control round (2026-10-21).** Step 5 of the roadmap and "After the trial" item 1
  are done. With `qwen3.6` on the server and the tools on node3, the 15-task round (Ollama, read-budget plugin on,
  assisted, classifier 2) scored 12 of 15, against the desktop's 47 of 60 over four reps: the run host does not change
  results. node3's 5950X is slightly slower on these short suites (1.7 against 1.5 s for most tasks), and the round's
  wall-clock is the model's, so the gain is a free desktop, not speed. The first attempt read 10 of 15 because every
  grep and glob call failed there (no ripgrep, and unpacking it failed inside the scheduled task; fixed, and checked
  before every run since PR #143), and an earlier one was stopped after its first task when the acceptance hash showed CRLF
  hidden tests (`core.autocrlf true` in node3's system git; set `false` in the five repos). `roadmap.md` step 5 carries
  the table and both lessons, `target-setup.md` the run-host rule (either machine, whichever is free; both are game PCs),
  and AGENTS.md's machine line no longer says the harness cannot use node3.

- **tests: refuse a run when the agent's search tools do not work (2026-10-21).** node3's first round (tools on node3,
  model on the server) scored 10 of 15 because every grep and glob call errored: opencode 1.18.34 had no ripgrep there
  and could not unpack the one it downloaded (Windows PowerShell's `Expand-Archive` failed inside the scheduled task),
  83 calls in 12 runs, none flagged. The OpenCode adapter gains `Test-AgentTools`: `opencode debug rg search` finds a
  nonce in a throwaway folder before any task, under the run's environment. `test-tasks.ps1` refuses (exit 1, nothing
  run) when it fails, warns when the opencode version is not 1.18.34, and records `agentTools` in every run JSON (a new
  field; rows before have none). New guard `tests/test-agent-tools.ps1` (30 checks, three controls);
  `test-agent-adapter.ps1`'s interface and fixture adapter gain the function. node3 now has the desktop's ripgrep 15.1.0
  in `~/.cache/opencode/bin`, and its rerun is in `ollama-read-budget-node3-rg`.

- **chore: node3 is an OpenCode client and tool-run host (2026-10-21).** Step 2 of node3 as the run host.
  `machines.tsv` gives node3 `opencode-client tool-run-host`. On node3: `C:\HomeLab\repos\HomeLab` fast-forwarded
  to `8e201e8` from a git bundle (no GitHub credentials there); `sync-opencode.ps1` run there, so the plugin paths
  name node3's own checkout; `.secrets/opencode-go-api-key` is an empty placeholder, so hosted Go seats do not work
  from node3. `tests/test-sync-opencode.ps1` used node3 as its refused machine; it now adds a fixture model-host row.

- **tests: a per-host repo-root map, the first step of node3 as the run host (2026-10-21).** The manifests name each
  task's checkout as the desktop has it (`M:/Projects/LFCbot`, `C:/Projects/KaneEnabler`, `M:/TTRPG/…`), and node3
  keeps them in `C:\HomeLab\repos\` with no `M:` drive, so the harness could not find a task there.
  `tests/repo-roots.tsv` maps a manifest prefix to a local one per machine, and `Set-TaskRepoRoots` (one identical copy
  in `test-tasks.ps1` and `run-tasks-batch.ps1`) applies it when the manifest loads. A machine with no row, the desktop,
  is unchanged. Run JSONs record `repoPath` and `repoManifestPath` from this change. Guard: `tests/test-repo-roots.ps1`
  (31 checks). The map holds node3's three rows (`DANA-DESKTOP` → `C:/HomeLab/repos/…`).

- **docs: four Ollama rounds with the read-budget plugin on (2026-10-20/21).** The 15-task round on the server's
  Ollama (0.34.3) with `read-budget.js` on, step 7's settings, assisted: the engine comparison's missing cell.
  - **Score:** 47 of 60 (12, 12, 11, 12), against Ollama's 45 before the plugin and llama.cpp's 54 with it.
  - **Overflow:** no front-drops in 60 runs (13 of the 60 earlier classifier-2 Ollama runs had one); the cap clamped
    116 reads.
  - **Where the engines differ:** five tasks, all favouring llama.cpp (`real-02` 2 against 0 of 4, `wp-6f` 4 against
    2, `real-03`, `wp-5a` and `wp-7a` 4 against 3), none through an overflow. Suggestive, not settled.

  Written up in `docs/llamacpp-trial.md` → "Ollama with the plugin", `docs/roadmap.md` step 4 and the AGENTS.md
  read-budget bullet. The rows are private, in `ollama-read-budget` (with a README).

- **fix: `test-llamacpp-stack.ps1` finds a bash that works (2026-10-20).** The guard took the first `bash` on PATH.
  On the desktop that is WSL's launcher (`C:\WINDOWS\system32\bash.exe`), which exits 1 there without starting
  ("WSL2 is unable to start since virtualization is not enabled"). So 14 of its checks failed on the desktop while CI,
  with Git's bash, passed. It now tries Git's install paths first, then every `bash` on PATH, and keeps the first one
  that can read the checker by its Windows path, the same way it already looks for a `python` that runs. With none, the
  checker part is a SKIP as before. On the desktop, with WSL's bash still first on PATH, the guard passes; a control copy
  offered only WSL's bash reports SKIP.

- **docs: the read-budget plugin-off control (2026-10-19/20).** Four reps of the 15-task round on llama.cpp with
  `read-budget.js` switched off (`HOMELAB_READ_MAX_CHARS=off`). The plugin-on arm got a fourth rep the same night and
  `kane-08` five more runs, all assisted, under step 7's settings.
  - **Score:** the round made 54 of 60 with the plugin on and 50 of 60 off.
  - **Overflows:** 15 of 60 plugin-off runs had refused requests, 146 in all. Every one was explicit and nothing was
    dropped silently; two `wp-5b` runs ended context-exceeded and one `wp-4a` timed out. Plugin on: 0 in 73 runs.
  - **The gap** is `wp-4a` (4 of 4 on, 2 of 4 off) and `real-02` (2 of 4, 0 of 4, never an overflow). The other 12
    tasks passed every run either way, `wp-5b` none.
  - **`kane-08`** with the plugin is now 6 of 10.

  Written up in `docs/llamacpp-trial.md` → "Plugin-off control", `docs/roadmap.md` step 4 and the AGENTS.md
  read-budget bullet. The rows are private, in `read-budget-off` (with a README) and `read-budget-reps`.

- **fix: the context-overflow warning is worded for the engine that served the run (2026-10-19).** `test-tasks.ps1`
  printed "Ollama dropped the oldest messages, the task prompt with them" for every request its token estimate put over
  `num_ctx`, llama.cpp runs included. On llama.cpp that is false: llama-server refuses an over-long request with HTTP 400,
  opencode handles the `ContextOverflowError` and carries on, and nothing is dropped (the 2026-10-19 plugin-off rounds:
  42 refusals in one `wp-4a` run, all reported as Ollama drops). The new `Format-ContextOverflowWarning` names explicit
  refusals as such (count and served context; `overflowRecovery` has the numbers), keeps the silent-drop wording for
  Ollama, and calls a llama.cpp estimate with no refusal an over-estimate. Console text only: no gate, row or run-JSON
  field changes (a run with refusals but no front-drop estimate now also gets the WARN). Guards:
  `tests/test-context-events.ps1` (10 new checks on the function, one for a run with no context events at all, which
  must not warn) and `tests/test-overflow-recovery.ps1` (the recovered fixture run prints the refusal WARN and no
  "Ollama dropped"; against the old harness that check fails); `tests/test-cap-hit.ps1` now loads the function too,
  because the writes-gate block it runs ends on that WARN.

- **tests: run JSONs record whether the read-budget plugin was switched off (2026-10-19).** `readBudget` gains `loaded`,
  `off` and `capOverride`, read by the OpenCode adapter (`Stop-AgentRunEnv`) from the plugin's own first `loaded` log line,
  i.e. what the plugin saw of `HOMELAB_READ_MAX_CHARS` inside opencode. Before this, a run with `HOMELAB_READ_MAX_CHARS=off`
  recorded the plugin as loaded with zero clamps, the same as a plugin-on run that never clamped, and the evidence log was
  deleted after the run; the plugin-off rounds of 2026-10-19 can only be told apart by their results folder. Existing
  fields are unchanged, so this is not a new era. `tests/test-read-budget.ps1`: 106 checks (was 99), including a run with
  `HOMELAB_READ_MAX_CHARS=off`, a log with no `loaded` line, the `loaded` line's format in the plugin, and a control that
  ignores the line (fails 2).

- **fix: `sync-opencode.ps1` stages locally; copying to another machine is opt-in (2026-10-19).** The script pushed the
  OpenCode config, agents, commands and every `.secrets/` file to the Ubuntu server on each run. That fit September, when
  the server was to be an OpenCode client; it is a model host only now (its stale OpenCode 1.18.30 client and
  2026-09-10 config were removed 2026-10-19, with a backup in `~/backups/opencode-client-2026-10-19.tar.gz` in the
  owner's home on the server), and the push would have put a config that cannot
  work there and copied API keys off the desktop.
  - **Local by default:** no network and no `.env`. A changed live `opencode.jsonc` is backed up
    (`opencode.jsonc.bak-<stamp>`) with a diff summary; identical content writes nothing. Afterwards `opencode debug config`
    is run and each plugin path checked (warnings only). `-Template` stays as a no-op alias.
  - **Opt-in copy:** `-Push <machine>` only for a machine with the `opencode-client` role in the new `machines.tsv`
    (`server`: model-host; `desktop`: model-host, opencode-client, tool-run-host; `node3`: model-host); otherwise exit 1
    and nothing sent. `-Secrets a,b` only with `-Push`, only the named files, never "all". `-RemoteRepoRoot` fixes the
    pushed plugin paths for the target's checkout.
  - **No machine path in the template:** the plugin entries start with `__REPO_URL__`, which staging replaces with the
    staging checkout's `file:///` URL (`desktop/scripts/opencode-template.ps1`, shared with the guard). The CI runner and
    node3 can stage it from wherever the repo lives. No other script or guard reads the template.
  - **Guard:** `tests/test-sync-opencode.ps1` (61 checks, four controls).
- **docs: the read-budget plugin, measured (2026-10-17/18).** The window ran on the server's llama-server under step 7's
  settings (nudged, classifier 2, 45-minute cap); the rows are private and assisted.
  - **`kane-08`: 2 of 3** (was 0 of 3, every run looping to the timeout). **`wp-4a`: 3 of 3** (was 2 of 3).
  - **Three 15-task rounds: 14, 14 and 13 of 15**, 41 of 45 (step 7's llama.cpp round: 11; Ollama classifier-2
    rounds: 11, 12, 11, 11). `wp-5b` failed all three, as before, and `real-02` failed one. `kane-08` passed 3 of 5 in
    all.
  - **Context:** 0 overflows in all 53 runs. Only the per-read cap acted (26, 27 and 30 reads in the three rounds);
    the per-file budget never fired, and no shell output reached the 16 KB `tool_output` cap.
  - **Recorded:** `docs/llamacpp-trial.md` → "Read-budget window", the roadmap's "Large-file fix" entry, AGENTS.md
    and the template's `tool_output` comment.
  - **Also recorded:** OpenCode appends a folder's instruction file to the first read under it, so a capped read
    can return more than the cap (29,204 chars, of which 11.9 KB was `CLAUDE.md`).
- **feat: read-budget plugin keeps one `read` from eating the window (the large-file fix, 2026-10-17).** `kane-08` read
  two files of 131 and 185 KB whole (opencode's `read` returns up to 50 KB a call), overflowed the 64k window,
  compacted and read them again 17 to 19 times a run until the 45-minute timeout, 3 of 3 runs, no edit.
  `opencode/plugins/read-budget.js` lowers each read's own `limit` to `min(51200, window * 0.08 * 3.3)` chars (about
  17,300 at 64k), appends a one-line hint to a clamped result, and shrinks a file that has used `window * 0.25 * 3.3`
  chars since the last compaction to 100-line reads; it learns the window from `chat.params` and resets at each
  compaction. Installed beside `compaction-continue.js` in the global template, with `tool_output.max_bytes` 16384
  (key accepted by `opencode debug config`). The harness sets `HOMELAB_READ_BUDGET_LOG` per run and records
  `readBudget` (`clamps`, `byReason`, `files`) in the run JSON; `Stop-AgentRunEnv` now returns `{ CompactionRewrites,
  ReadBudget }`. New guard `tests/test-read-budget.ps1` (99 checks, including a live run in the real opencode 1.18.34:
  a 130 KB read comes back as 17,486 chars). Not yet measured on a task: run JSONs from this change are a new era.
- **fix: llama.cpp placement finds a seat whose router id was rewritten (found in the Phase 2 live window, 2026-10-16).**
  `Get-EngineGpuPlacement` (`tests/engines/llamacpp.ps1`) looked for `--alias <tag>` in `ps`, but llama-server's router
  (b11561) launches each child with `--alias <router id>` and rewrites colon ids, so `qwen3.6:35b-a3b-coding` (child
  `--alias qwen3.6:CODING`) read `not-loaded` while it sat on the GPU. It now asks `/models` for the seat's id and aliases
  and accepts a child carrying any of them (case-sensitive; `/models` unreachable falls back to the tag), and the
  not-loaded note names every name it looked for, and its `gpu` note gives decimal GB, as `vramGB` and the Ollama adapter
  do (it said 14.56 GiB beside a `vramGB` of 15.64). `tests/test-engine-adapter.ps1` gained 12 checks (a rewritten id on
  and off the GPU, `/models` down, no cross-match between seats, the note's GB).

- **docs: Phase 2 checked live and done (2026-10-16).** A short server window after #128 to #130: `autoload=false`
  never loads a seat, the `/v1/models` shape, the `server-llamacpp` round trip (21 PASS), one graded task per engine
  through the real harness (both PASS, `engine` recorded), and the batch probing both llama.cpp seats (2 PASS rows in
  `tests/results/toolcalls-summary-llamacpp.tsv`). Recorded in `docs/llamacpp-trial.md` → "Phase 2 live window" and
  the roadmap; AGENTS.md's server line no longer says Phase 2 awaits approval.

- **tests: the batch drives Ollama and llama.cpp hosts through the engine adapters, and the registry gets an `engine`
  column (Phase 2b of "Replacing Ollama", 2026-10-16).**
  - **The batch no longer knows Ollama's endpoints.** In `run-tasks-batch.ps1`, discovery, liveness, version,
    served models, the preflight and the probe call all go through `tests/engines/<engine>.ps1`, each loaded into
    its own module and called through `Invoke-Engine`. `Get-EngineHosts`, `Test-EngineEndpoint` and
    `Get-EngineKind` replace the `^ollama-` parsing. A `llamacpp-<host>` provider is probed with
    `test-toolcalls.ps1 -Engine llamacpp`.
  - **The registry gets an `engine` column.** `tests/run-tasks-models.tsv` is now `tag engine hosts desc`. Existing
    rows were filled once (`ollama`, `opencode-go`). Two `llamacpp` rows (`qwen3:8b` and `qwen3.6:35b-a3b-coding` on
    the server) come from the trial's probe PASSes.
  - **The probe logs:** the batch reads both `toolcalls-summary.tsv` and `toolcalls-summary-llamacpp.tsv`, and a
    probe result is stale on host + engine + engine version. Neither log's format changed.
  - **New adapter function `Get-EngineSeatTags`:** the probe menu lists a llama.cpp model once, by its alias.
  - **Console text:**
    - the hosted note says "probes local engines only";
    - `[drop]` says "engine version";
    - a down host reads "<Engine> not answering at <root>".
  - **Guards:**
    - new `tests/test-batch-engines.ps1` (99 checks, eight controls);
    - `test-engine-adapter.ps1` gains 4 checks (119);
    - `test-hosted-seats.ps1` and `test-gpu-placement.ps1` change their fixtures only (registry shape,
      `function global:` stubs).

- **tests: the serving engine is behind an adapter, and a new contextExceeded outcome (Phase 2 of "Replacing
  Ollama", 2026-10-16).**
  - **The adapter.** `tests/engines/ollama.ps1` holds the Ollama code extracted from `test-tasks.ps1`, behaviour
    unchanged. `tests/engines/llamacpp.ps1` defines the same interface (liveness, version, served models, served
    context, prompt loss, GPU placement, base URL). `test-tasks.ps1` picks one by the provider prefix of `-Model`.
    `Get-OllamaGpuPlacement` and `Get-OllamaPromptTruncation` moved into the Ollama adapter.
  - **llama.cpp specifics:**
    - the version is the router's `build_info`;
    - the served context is the seat's `--ctx-size` in `GET /models`, else `/props?model=<seat>&autoload=false`,
      so the check never loads a seat;
    - prompt loss is "not applicable: refused explicitly";
    - GPU placement is `nvidia-smi --query-compute-apps` over ssh (owner, 2026-10-16), via the new
      `LLAMACPP_<HOST>_SSH`.
  - **Run JSON:** every run records `engine` (name, version, baseUrl). The Ollama fields keep their meaning.
  - **contextExceeded.** An agent exit of 1 whose only errors are context overflows and that did not recover is
    exit -6 with a `_CTXEXCEEDED_` transcript and no row. It was `_INFRA_` "overflow killed the run". A timeout
    holding overflows stays `_TIMEOUT_` and names them.
  - **Batch:** `run-tasks-batch.ps1`'s spend accounting labels `_CPUONLY_` and `_CTXEXCEEDED_` transcripts.
  - **Guards:**
    - new `tests/test-engine-adapter.ps1` and `tests/test-context-exceeded.ps1`;
    - `test-overflow-recovery.ps1` expects `_CTXEXCEEDED_` for its dead-overflow case;
    - `test-gpu-placement.ps1` and `test-prompt-truncation.ps1` load their functions from the Ollama adapter;
    - every guard that copies the harness also copies `tests/engines/`.
  - **Not yet run live** against llama-server; that needs a short server window. The batch's `engine` column and its
    `ollama-` parsing come next.

- **feat: llama.cpp OpenCode providers, env defaults and a server twin profile (Phase 2 of "Replacing Ollama",
  2026-10-16).**
  - `opencode/global/opencode.jsonc` gains `llamacpp-server`, `llamacpp-desktop` and `llamacpp-node3` (each
    `{env:LLAMACPP_*_BASE_URL}`), with the preset's three seats: `qwen3.6:35b-a3b-coding` 65536 / 8192,
    `qwen3:8b` 32768 / 4096, and `qwen2.5-coder-3b-cpu` 16384 / 2048 with no tools. All are text-only, because the
    vision projector is not loaded. The desktop and node3 blocks are there ahead of Phases 4 and 5; neither host
    runs a llama-server yet.
  - **Fix:** `ollama-server`'s `glm4:9b` is now `tool_call: false`. The same weights failed the probe on node3, and
    node3's block already said so.
  - **New live profile `dev-workflow-server-llamacpp`** (`opencode server-llamacpp`): `dev-workflow-server` with both
    seats on the server's llama-server. Every live profile now exports `LLAMACPP_SERVER_BASE_URL` and
    `LLAMACPP_SERVER_SSH`, and `desktop/scripts/opencode.ps1` passes and restores them.
  - **`tests/test-profiles.ps1`:**
    - the served-context check reads llama-server's `GET /props?model=<seat>&autoload=false`
      (`default_generation_settings.n_ctx`);
    - the tier and base-URL maps know `llamacpp-*`;
    - model listing reads `aliases`;
    - the round-trip probes accept `reasoning_content`.
  - **`tests/test-opencode-profiles.ps1`** covers the twin's short name.
  - **Verified offline:** the template resolves every new model with its `limit` (`OPENCODE_CONFIG` pointed at a
    copy, `opencode debug config`). Not yet run live against llama-server: that needs a short server window.

- **docs: llama.cpp trial Phase 1 results, Gate G1 go (2026-10-13 to 16).** The runbook ran on the server from a
  Claude Code session on the desktop. The numbers are in `docs/llamacpp-trial.md` → "Results"; summary in
  `docs/roadmap.md` step 4.
  - **The premise holds.** Ollama 0.34.3, 0.40.3 and (node3) 0.40.4 all cut an over-long prompt silently, keeping 38%.
    The cut is Ollama's own Go code plus `--context-shift --keep 4` on its bundled llama-server.
  - **llama-server instead refuses loudly**, with HTTP 400 `exceed_context_size_error`, which OpenCode classifies and
    recovers from. 74 overflows were recovered across step 7, with zero silent lost briefs; the Ollama baseline lost
    3 of 15. 4 of 12 lost-brief runs looped to the 45-minute cap: `kane-08`'s two files are ~96k tokens against a 64k
    window. The owner read them as "loud, not silent", and the fix (reading in ranges) is Phase 2's.
  - **Faster at matched settings.** Ollama runs MTP speculative decoding, so the preset copies it. At
    `n-cpu-moe = 16`, prefill is 106–109% and decode 112–118% of Ollama's, with 1,477 MiB of VRAM free against 782.
  - **Tool probe:** PASS for both seats.
  - **Soak:** 144 of 144 cycles, flat VRAM and RAM, 0 restarts, through a real `daemon-reload` (snapd). The GPU was
    kept; the owner's `sudo` drill was not run.
  - **Round of 15:** 11 (12 on hidden tests alone), level with Ollama's classifier-2 rounds, in about two thirds of
    their wall time.
  - **Placement:** llama-server has no HTTP placement signal; `nvidia-smi --query-compute-apps` over ssh is exact.
  - **Changes on the way:**
    - `server/llamacpp/models.ini` gains an `alias` per seat (router mode rewrites colon names), `device = none` for
      the CPU 3b (`n-gpu-layers = 0` still took 332 MiB), Ollama's sampling, `n-cpu-moe = 16` and MTP.
    - `server/scripts/llamacpp_check.py` accepts aliases and maps `draft_num_predict`.
    - `server/scripts/llamacpp-soak.sh` is new.
    - `tests/test-tasks.ps1` grades an `opencode run` that exits 1 only because it recovered from context overflows
      (`Get-OverflowRecovery`; new guard `tests/test-overflow-recovery.ps1`). opencode 1.18.34 exits 1 after any
      overflow; Ollama never sends one, so no Ollama row changes.
  - **Raw rows:** `tests/results/overflow-probe.tsv`, `toolcalls-summary-llamacpp.tsv`, `bench-speed.tsv` and
    `llamacpp-soak.tsv`. Task runs are assisted and stay private.
  - **The window is closed.** llama-server is down, the `ollama/ollama:0.40.3` image is removed, and the server's
    Ollama serves `qwen3.6` on the GPU again; the unused `ollama/ollama:latest` (0.33.3) image went too.
  - **Phase 2 approved (owner, 2026-10-16)**, scoped as the roadmap outlines it. Placement on llama.cpp hosts is
    `nvidia-smi` over ssh. The fix for files bigger than the window is its own item after Phase 2, and the "After the
    trial" list follows Phase 2.

- **results: node3's `qwen3:8b` re-run, speed was not what held it back (2026-10-13/14).** The roadmap's "After the
  trial" item 2, run early from the desktop while node3 was free: the seven public tasks it had old rows for, two reps
  each, unassisted, with the seat all on the GPU (flash attention, `q8_0` KV) and its small model pinned to node3.
  **0 full passes in 12 graded rows** (2 more timed out with no row), against 1 of 6 valid old rows; runs took 39 to
  348 s instead of 317 to 1,227. So its weak record was capability, not speed. The 12 rows and their run files are in
  `tests/results/`, written up in `tests/results/README.md` → "node3's `qwen3:8b` re-run". Afterwards a Windows Update
  restart let node3's Ollama tray updater install 0.40.4 (2026-10-14). All the rows are 0.34.2, so the two timeouts
  were not re-run. node3 now has the desktop's update block (`desktop/scripts/pin-ollama-desktop.ps1`, its firewall
  rule), and `qwen3:8b` passes the tool-call probe on 0.40.4 (`toolcalls-summary.tsv`). Owner, 2026-10-14: stay on the
  newest Ollama unless problems turn up, but upgrade on purpose (updaters blocked, re-probe, a new era).

- **docs: merging and auto-merge, set up safely (2026-10-13, owner's request).** `CONTRIBUTING.md` gains "Merging and
  auto-merge":
  - **who can merge:** only the owner, the sole admin;
  - **why fork PRs can't do harm:** a read-only token, no secrets, `pull_request` only;
  - **the settings that make it hold:** **Allow auto-merge**, a `main` ruleset (PR required, both CI jobs
    required, no force pushes or deletions, no bypass), and fork workflows that need approval with a read-only
    token.

  The settings are the owner's to flip in GitHub's web UI. This session has no tool for repository settings, and
  could not reach GitHub's docs to cite them.

- **docs: the llama.cpp trial's provider snippet needs no `npm` field (2026-10-13).** One of the trial's open items, settled
  from OpenCode's source at v1.18.34 (`packages/opencode/src/provider/provider.ts` L1547-1555): a config-defined provider with
  no `npm` and an id models.dev doesn't know, such as `llamacpp-server`, gets `@ai-sdk/openai-compatible`, as the `ollama-*`
  blocks already do, and that SDK gets `includeUsage` (L1806). `docs/llamacpp-trial.md` step 6 drops the line and its
  UNVERIFIED comment; `docs/references.md` gains the source. The other open item that needs no server, the preset's
  sampling parameters, can't be settled from a cloud session (`registry.ollama.ai` and `ollama.com` unreachable there), so it
  stays runbook step 3.
  The window itself will be run from a Claude Code session on the desktop (owner, 2026-10-13):
  `docs/agent-notes/prompt-llamacpp-window.md` is its paste-ready handoff, with stop points, `sudo` left to the owner,
  the baseline's settings held constant, and no Phase 2 without a new approval. It also carries a side job for while
  node3 is free: two unassisted reps of `qwen3:8b` on node3 over the seven public tasks it has old rows for, to tell
  speed from capability now that its KV cache fits on the GPU (roadmap → "After the trial", item 2), stopped before the
  trial's step 7, with the titles model kept off the server.

- **CI: syntax on Linux, every guard on Windows (2026-10-13, owner-approved).** `.github/workflows/checks.yml` runs on
  every pull request and push to `main`. The `syntax` job (Ubuntu) parses all 53 `.ps1` files with the AGENTS.md
  `ParseFile` wrapper, runs `bash -n` on all 22 `.sh` files, the 16 Python tests of `tests/test_llamacpp_check.py`, and
  parses `tests/tasks/manifest.json`. The `guards` job (`windows-latest`, PowerShell 7, Node 24.18.0, `opencode-ai@1.18.34`)
  runs `tests/run-guards.ps1` (new), which runs each `tests/test-*.ps1` in its own `pwsh` with an empty stdin and a
  timeout (900 s, whole process tree ended), prints a table and each failure's log tail, writes the GitHub step summary,
  and exits 1 on any guard not OK. Left out, with the reason in the script: `test-profiles`, `test-tasks` and
  `test-toolcalls`, which need live hosts. Read-only token, no secrets, no `pull_request_target`. Why: a Linux sweep the
  same day found 11 of the 28 guards runnable there; the rest need Windows (stand-in `opencode.cmd` shims, `%TEMP%`,
  `taskkill`, `Win32_Process`), so script changes written in cloud sessions were first exercised on the desktop, which is
  how the `python3` Store placeholder and the `test-task-pins` failure under 5.1 were found. AGENTS.md (Verification)
  and the PR template name the workflow and the runner.
  **Its first run (pwsh 7.6.6, Git for Windows defaults) passed 26 of 28 guards and found two real bugs, fixed here:**
  - **Unsetting an environment variable silently stopped working on PowerShell 7.5+.** PowerShell binds `$null` to a
    .NET string parameter as `""`; `SetEnvironmentVariable(name, "")` removed the variable on .NET 8 (pwsh 7.4, the
    desktop's 7.4.20) and sets it to empty on .NET 9+ (pwsh 7.5+, node3's 7.6.6). So on node3 a task pinned "unset"
    (`DATABASE_URL` for asohav-02/05/07/08, `MANAPOOL_API_KEY` for lfc-02) would have seen `''`, which Node's `??`
    does not treat as missing, and every variable `Set-TaskTestEnv` or `Set-NoPushEnv` touched would have been left
    as `''` after a run. `Set-TaskTestEnv` and `Restore-TaskTestEnv` (`tests/test-tasks.ps1`) and the launcher's env
    restore (`desktop/scripts/opencode.ps1`) now pass `[NullString]::Value`, a true null. Reproduced on pwsh 7.6.6
    on Linux (the same 4 FAILs as CI), then `test-task-env.ps1` 60 of 60 on 7.4.6 and 7.6.6; a control with the old
    harness fails the same 4. The guard's own setup lines had the same trap and are fixed too, and
    `test-opencode-profiles.ps1` now checks the variable is absent (`Test-Path`), not merely empty.
  - **`test-llamacpp-stack.ps1` failed on any CRLF checkout** (Git for Windows defaults to `core.autocrlf=true`; the
    repo has no `.gitattributes`): its preset mutations search for multi-line text joined with LF. It now normalises
    the preset to LF before mutating. 36 of 36 on a CRLF and an LF copy.
  - **`.gitattributes` (new, owner-approved):** `*.sh`, `*.ini`, `*.yml`, `*.yaml` and `*.py` are checked out with LF on
    every machine, whatever `core.autocrlf` says, because they run on Linux. All 72 such files were already stored LF,
    so nothing is rewritten in the repo; `.ps1`, Markdown and the rest keep each clone's own setting (some `.ps1` are
    stored CRLF on purpose). An existing Windows clone keeps its CRLF copies until they are checked out again:
    `git rm -r --cached -q . && git reset --hard` in a clean tree refreshes them.

- **The daily default is the server, and the plans are reconciled with 2026-10-10..13 (owner review, 2026-10-13).**
  - **Changed behaviour:** `desktop/scripts/opencode.ps1` launches `dev-workflow-server` by default (was
    `dev-workflow-quality`): the same `qwen3.6` weights on the server, at 2.2 to 3.4 times the desktop's prefill and
    about twice its decode. `dev-workflow-quality` is the fallback (`opencode quality`) when the server is down or
    during the llama.cpp window. No profile's content changed; the desktop's hand-set User-level `OPENCODE_MODEL`,
    which a bare `opencode` uses, is not touched.
  - **Order (roadmap → "Next up"):** server-side work first, few moving parts at once. The llama.cpp trial's
    window (step 4) is next; node3 as run host and the rest wait in a new "After the trial" list (node3 run host
    and control run, a `qwen3:8b` re-run on the fixed node3, the first classifier-3 round, worktrees outside the
    checkout, the server profile's small model, best-of-N, and the desktop's role after Gate G1).
  - **Corrected:** "the work packages are solved locally, 11 of 12" was one desktop round; replicated on the
    server it is 39 of 48 (81%), 46 of 60 on all 15 tasks, with 14 of 15 passing at least once in four reps.
  - **Retired:** `qwen3.5:9b` as an executor (overflow crashes in half its work-package runs); node3's Q4
    `qwen3.5:9b` trial dropped. Its probe row in `tests/run-tasks-models.tsv` stays.
  - **Docs brought up to date:** `docs/target-setup.md` (status; no Linux harness port and no dispatcher on the
    server, per the contention measurement; a current-build table; milestones 3, 4 and 6; node3 sleep gap closed),
    `docs/start-here.md` (the server is up and the default), `docs/profiles.md` (five live profiles, seven
    parked), `README.md` (the server quick start used a profile that switches the server tier off),
    `docs/llamacpp-trial.md` (announce the window; daily use moves to the desktop during it) and AGENTS.md.

- **PowerShell 7 is the only supported PowerShell (owner, 2026-10-12).** One version to write, test and support.
  Guards are run on `pwsh` 7 only; Windows PowerShell 5.1 is no longer a target. Nothing is removed: the existing
  scripts still happen to parse on 5.1, and older entries below that say "PowerShell 7 and 5.1" record what was run
  at the time. What changed: `AGENTS.md` no longer asks for the 5.1 cross-check, and new entries say PowerShell 7.
  The one 5.1 launcher left is a WezTerm menu entry (`wezterm/wezterm.lua`), kept as a fallback shell. `pwsh` 7.6.6
  is installed on node3 and 7.x on the desktop; the server has no PowerShell (its scripts are bash).

- **Measured: the same small seat on three hosts (2026-10-13).** `qwen3:8b`, rep 2 at 3k / 16k / 30k tokens, prefill and decode in
  tok/s: server 6,097 / 100, 4,735 / 77, 3,426 / 63; node3 as set up 3,063 / 30, 2,671 / 17, 2,181 / 10; desktop 237 / 65,
  138 / 54 (one rep read 48, six others 135-139), 51 / 46 (rep 1; rep 2 timed out). On the desktop's better readings its prefill is 17 to 34 times
  slower than the server's and its decode 1.4 to 1.5 times. The desktop's
  depth figures are unsettled (one 16k request read 48 where two others read 136 and 138, and one 30k request timed out at
  900 s). The flash-attention A/B on a quiet machine (`bench-speed-desktop-fa.tsv`): at 16k the desktop's settings read 137 tok/s
  prefill and 54 decode, a temporary instance with flash attention and the q8_0 KV cache off 321 and 27, so the desktop
  trades 2.3 times the prefill for twice the decode; at 30k neither setting is good (36 to 50 tok/s prefill). The overnight
  slowdown did not recur (six of seven 16k readings at 135 to 139). Table and caveats: `tests/results/README.md`.

- **Measured: node3's `qwen3:8b` is 4 to 5 times slower at depth than it needs to be (2026-10-12).** With Ollama 0.34.2 on
  node3 as configured (no flash attention, f16 KV cache, 32k context) the seat takes 10.36 GB, 81% on the GPU, and decodes
  17 tok/s at 16k and 11.7 at 30k. The same seat on a temporary second Ollama with `OLLAMA_FLASH_ATTENTION=1` and
  `OLLAMA_KV_CACHE_TYPE=q8_0` (this process only, killed afterwards; node3 checked back to how it was) takes 7.64 GB, all on
  the GPU, and decodes 74 and 58 tok/s; at 3k, 100 tok/s. Those are the desktop's and the server's settings. Changing them
  on node3 (machine variables plus an Ollama restart) is the owner's call: it is a shared PC. Rows in
  `tests/results/bench-speed.tsv` (host `node3`) and `bench-speed-node3-kv.tsv`.
  Also found: the first request after an idle gap reads low (3k decode 19 against 100 on the repeat), so the first size's
  decode in `bench-speed.tsv` is understated on the desktop and node3, and on any host right after a model load
  (the server's first `qwen3:8b` request read 485 tok/s prefill against 6,097 on the repeat); the long-resident
  `qwen3.6` rows on the server are not affected. Noted in `tests/results/README.md`; warm-up not yet lengthened.

- **node3's Ollama now runs with flash attention and a q8_0 KV cache, and node3 has the task repos (2026-10-13, owner-approved).**
  `OLLAMA_FLASH_ATTENTION=1` and `OLLAMA_KV_CACHE_TYPE=q8_0` were set as User variables of node3's account (not machine-wide) and the
  Ollama tray app restarted in her session through a one-shot scheduled task, removed afterwards (a first attempt failed to register the
  task because of an account-name lookup and left Ollama stopped for about two minutes; fixed and restored). Measured on the live
  instance: `qwen3:8b` 100% on the GPU (7.64 GB), decode 101 / 74 / 58 tok/s (was 30 / 17 / 10), prefill 28 to 41% faster, tool-call
  probe PASS. `C:\HomeLab\repos\` holds LFCbot, ASoHaV, KaneEnabler, HomeLab and HomeLab-private, imported from git bundles sent over SSH
  (branches, tags and remote-tracking refs only, no stashes; no credentials entered; `origin` pointing at GitHub with pushing disabled;
  every commit the manifests pin present). The bundles and my helper scripts were deleted from node3 afterwards. What the harness
  still needs to run there: a per-host repo-root map and an OpenCode config.

- **Stop classifier 3 (2026-10-13; owner's call).** `Get-StopKind` gains the `question` kind: a prose-only last step that ends in a
  question mark after zero write or edit calls ("Want me to go ahead and implement all the stubs?") is nudged with the stop text;
  after real edits such an ending is left alone. `ask` also reads "you didn't include a task" and "there is no task"
  (`$script:AskedForTaskExtraPattern`, kept apart from the pattern the context audit shares). Over the 647 transcripts held the
  zero-write question rule finds 16 endings, 15 of them failures (7 already nudged as `ask`, 9 not); the phrase set changes 1.
  `test-tasks.ps1` and `run-tasks-batch.ps1` take `-StopClassifier 2|3` (default 3); 2 reproduces the old classifier exactly, and
  the llama.cpp trial pins it (`docs/llamacpp-trial.md`). `stopNudges.classifier` is 3 from now on: a new assisted era, so a round
  under it is not a like-for-like repeat of rounds 2 and 3. `tests/test-stop-nudge.ps1`: 59 to 85 checks; five controls fail
  8, 2, 4, 3 and 1 checks.

- **Round 3, two more reps under classifier 2, and two endings the stop classifier misses (2026-10-13).** 22 of 30 pass
  (11 of 15 per rep), clean on every infrastructure check; with round 2, 46 of 60 and four per-rep scores of 12, 12, 11,
  11, which is the baseline's noise floor. Eight tasks pass 4 of 4; `wp-5b` 0 of 4 (the same hidden test in
  three of them). Two runs ended with no edits and a question that no nudge reached: "you didn't include a task…
  what would you like me to work on next?" and "Want me to go ahead and implement all the stubs?". A phrase fix would
  change exactly one of 647 transcripts; a rule "prose-only last step, ends in a question, no write yet" finds 16
  endings, 15 of them failures, 9 of which the classifier does not nudge. Either is classifier 3, a new assisted era,
  not made mid-round; the owner decides. `docs/roadmap.md` step 3 has the detail, `docs/llamacpp-trial.md` the baseline.

- **Round 2 of the nudged real tasks on the server, under stop classifier 2 (2026-10-12).** Two reps of the 15 (30 runs,
  about 5 h, run host the desktop): 24 of 30 pass the hidden tests, 12 of 15 in each rep, against round 1's 10 of 15 under
  classifier 1. No infrastructure, timeout, truncation or CPU-only row; `gpuPlacement` is `gpu` on all 30. 11 tasks pass in
  both reps, 2 miss in both (`wp-5b`, `real-02`) and 2 split (`wp-7a`, `real-01`). The new `pending` nudge kind fired in
  none of the runs (19 nudges: 13 empty, 4 ask, 2 announce), so it cannot be credited for `wp-5a`, `wp-6f` and `wp-3b`
  passing. 9 runs took a front-drop, mostly on the very first request (`wp-2b`, `wp-4a`, `wp-5b`, `wp-7a`). One run
  (`real-01` rep 1) edited the harness checkout's own `AGENTS.md` instead of the task's, which `outsideWrites` caught: the
  task worktrees sit inside the checkout, a suspect and not a finding. This is the like-for-like baseline the llama.cpp
  trial needed (`docs/llamacpp-trial.md`, `docs/roadmap.md` step 3).

- **Measured: other CPU work on the server costs `qwen3.6` about 60% of its decode speed (2026-10-12).** Decode on the
  server with 0, 4 and 8 busy threads (`yes`, capped by `timeout`) beside the model: 70 / 69 / 62 tok/s, then 27 / 25 / 26,
  then 20 / 23 / 20 at 3k / 30k / 60k tokens; prefill unchanged. Same script as the speed baselines, one rep per
  condition, rows in `tests/results/bench-speed-contention.tsv`. It turns "keep tool work off the server" into a
  number: `docs/target-setup.md` gets the routing rule, the roadmap step 5 the result. The desktop baseline for the same
  seat is in `bench-speed.tsv` (prefill 319 / 268 / 200, decode 31 / 36 / 29 tok/s; the server is 2.2 to 3.4 times
  faster at prefill and about 2 times at decode). node3 now has the harness toolchain (Node 24.18.0, pnpm 10.33.0,
  OpenCode 1.18.34, all matching the desktop); it still needs the task repos and a config.

- **`llamacpp-check.sh` and its guard pick a Python that runs (2026-10-12).** The first run of the trial's guards on Windows
  (desktop, PowerShell 7.4.20): all four pass except `test-llamacpp-stack.ps1`, which failed 22 checks with exit 49 from
  every checker scenario. `python3` there is the Microsoft Store placeholder (on `PATH`, exits 49 instead of running);
  the real interpreter is `python.exe`. `server/scripts/llamacpp-check.sh` now takes the first of `python3` and `python`
  that runs, and the guard does the same for its Python unit tests. After the fix all four trial guards pass.
  Found by running a guard on a second platform, as its handoff asked.

- **docs: status and handoff for the llama.cpp engine trial (2026-10-13).** Records where the program stands so the next
  session, or the owner, can pick it up without this one: Phase 0 is on `main` (PRs #115 and #116) and has run nowhere
  but a Linux sandbox on PowerShell 7.4.6; Phase 1 has not started. `docs/llamacpp-trial.md` gets a "Status and handoff"
  section (what was checked and what was not, the ordered checklist for the owner or a desktop-side agent, the open
  items the runbook already carries), and `docs/roadmap.md` step 4 is brought up to date and gets an outline of
  Phases 2–6 under "Replacing Ollama", which until now existed only in a planning session. `.gitignore` also gains
  `__pycache__/` and `*.pyc`: `tests/test-llamacpp-stack.ps1` imports `server/scripts/llamacpp_check.py`, so every
  machine that ran the guard was left with an untracked cache directory. Nothing else runs differently.
- **The llama.cpp engine trial, Phase 0: protocol, server stack and tools (2026-10-12).** The owner approved Phases 0 and 1
  of replacing Ollama (server first, Ollama untouched). This is the repo half; nothing has run against a real server, because
  the session that wrote it could not reach one. Protocol, runbook and the pre-registered Gate G1 are in
  `docs/llamacpp-trial.md`.
  - **`server/docker/docker-compose.llamacpp.yml` + `server/llamacpp/models.ini`.** A separate compose project (`name:
    llamacpp`, so it never orphans the Ollama stack's volume), image `ghcr.io/ggml-org/llama.cpp:server-cuda-b11561`
    pinned by tag and digest (the registry tags every build; CUDA 12.8.1, which driver 580 runs), the same five explicit
    `/dev/nvidia*` nodes and a `nvidia-smi -L` healthcheck as the Ollama file (the 2026-10-12 silent GPU loss),
    `restart: "no"`, and Ollama's volume mounted read-only so llama-server loads Ollama's own weights blobs. The router-mode
    preset names each seat like its Ollama tag, pins the blob by sha256, sets `c`, one slot, `q8_0` KV and flash attention.
  - **`server/scripts/llamacpp-check.sh`** (python3): checks the preset against `models/server-seats.tsv` (blob sha256,
    explicit context equal to `num_ctx`, one slot, a CPU seat with no GPU layers); with `--ollama-url` compares the sampling
    parameters Ollama applies to the same tag, because `llama-server` uses its own defaults for anything the preset leaves
    out; with `--url` checks a running server's `/props` without loading a model.
  - **`tests/probe-overflow.ps1`.** Sends one oversized request and reports EXPLICIT-ERROR, SILENT-TRUNCATION or
    ACCEPTED-FULL, and whether OpenCode v1.18.34's own overflow patterns (read from its source: 27 patterns, including
    llama.cpp's "exceeds the available context size") would classify the error. It is the premise check for the whole
    migration (does Ollama 0.40.x still cut silently?) and the first half of the overflow measurement.
  - **`-Engine llamacpp` on `tests/test-toolcalls.ps1` and `tests/bench-speed.ps1`.** The probe sends the same prompt and
    schema to `/v1/chat/completions` and logs to its own file, so the Ollama log the batch parses is untouched; the bench
    reads llama-server's `timings` with the prompt cache off and leaves placement blank (no `/api/ps`). Default behaviour
    of both is unchanged.
  - **Guards, each with controls that fail when the thing it guards is broken:** `tests/test-toolcalls-engine.ps1` (44
    checks; the probe had none), `tests/test-probe-overflow.ps1` (51), `tests/test-llamacpp-stack.ps1` (36, plus 16 Python
    tests in `tests/test_llamacpp_check.py`), and `tests/test-bench-speed.ps1` extended from 43 to 81 checks. Run on
    PowerShell 7.4.6 on Linux; not yet on Windows (PowerShell 7 only).
  - **Caught by those guards while writing them:** `@("a" + $x, "b")` fused two URLs into one string (the comma binds
    tighter than `+`) and only worked against the stand-in because its pattern was lenient, so a no-whitespace check on
    every request URL was added; `"…$NumCtx: …"` parses as a scope-qualified variable; and PowerShell hashtables enumerate
    in a per-process random order on .NET Core, so two runs of one script serialise the same request with different key
    order (compared with sorted keys).
  - **Not verified, and said so in the runbook:** whether llama.cpp can read Ollama's `qwen3.6` blob; how OpenCode behaves
    after the overflow error (classification is confirmed, recovery is not); the real status code and body of the
    overflow response; whether `n-gpu-layers = 0` leaves the CPU companion with no VRAM; whether the new
    `llamacpp-server` provider block needs an `npm` field.
  - **Roadmap, AGENTS.md and `docs/references.md`:** step 4 records the approval and what is written; "Replacing Ollama"
    gets a dated update (CUDA container on the server, same bytes, a premise check against Ollama 0.40.3, sampling as a
    confound, a mechanism-first gate); five sources added and two rows refreshed.

- **`tests/bench-speed.ps1`: prefill and decode speed of one seat on one host, at depth (2026-10-12).** "The server is
  faster" rested on wall-clock per task, which mixes the engine with how much work the model chose to do (the server's
  two early-stopped runs were also its fastest). The script asks one host the same question at the same prompt sizes
  and appends rows to `tests/results/bench-speed.tsv`: cold load, then per size (default 3k, 30k, 60k tokens) prefill and
  decode tok/s from Ollama's own durations, the `/api/ps` placement, the engine and version, and the baked `num_ctx`.
  - Each prompt carries a fresh nonce (no prefix-cache hits); a size over 92% of `num_ctx` is skipped and logged rather
    than sent (Ollama would cut it from the front); the chars-per-token estimate is corrected after the first request.
  - A warm-up request (about 600 tokens in, one out) loads the seat and calibrates characters per token, so each measured
    size lands within a few percent of its target; no speeds are logged for it, and a speed from fewer than 64 prompt or
    8 generated tokens is null. The first real run, before either rule, logged 1,000,000 tok/s for a one-token decode and a
    3000-token target that came out at 4,465.
  - Ollama only for now; `llama-server` arrives with the engine trial, and `engine` is already a column so rows compare.
  - New guard `tests/test-bench-speed.ps1` (43 checks, PowerShell 7); controls with a fixed nonce, the cap
    disabled, a wrong divisor or no minimum token count each fail their own checks. Found on the way: `"a`tb" -split
    "`t", -1` does not split on PowerShell 7.4.20 (5.1 does); the guard uses `.Split("`t")`.

- **Every run JSON records `runHost` (2026-10-12).** The agent's tools (read, edit, shell, `pnpm`, `vitest`, `tsc`) run on
  the machine hosting the harness, which is not necessarily the one serving the model: in the first server round the
  model ran on the server's GPU and every tool call on the desktop's CPU. The fleet's CPUs differ (node3's 5950X
  16c/32t, the desktop's 5800X3D 8c/16t, the server's 3700X 8c/16t), so `test-tasks.ps1` now records the machine name,
  CPU model, cores, logical processors and OS. A wall-clock compared across run hosts says whose CPU it was. Rows
  before this have no field (all desktop). `docs/roadmap.md` "Next up" step 5 is rewritten around it: model host and
  run host are separate choices, node3 is the default run host, and the Linux harness is demoted.
  - Next to it, `phaseSeconds`: how long the CPU-bound phases of that run took on that machine (`install` and `setup`,
    once per worktree; `baseline`, the post-change `suite`, `typecheck`, `acceptance`). Every run on every host now
    adds a row to the answer to "which CPU is better at which work": a single test file (start-up latency) against a
    whole suite (many workers), an install, a typecheck. It replaces most of the separate `bench-cpu.ps1` the plan had.
  - Both are checked in `tests/test-gpu-placement.ps1` (73 checks, PowerShell 7); a harness without
    `phaseSeconds` fails 3 checks, without `runHost` 2.

- **The harness checks GPU placement after each run (2026-10-12).** On 2026-10-12 the server's container lost its GPU and
  Ollama kept answering from the CPU; nothing in a run but its speed showed it, and a batch crawled for 31 minutes.
  - `tests/test-tasks.ps1`: after each run that exited 0 against an Ollama provider, `Get-OllamaGpuPlacement` asks the
    host's `/api/ps` where `-Model` sits. Loaded with `size_vram` 0 is infrastructure: exit -5, a `_CPUONLY_`
    transcript, no run JSON, no summary row. Graded runs record `gpuPlacement` (verdict, GB, share). `-NoGpuCheck`
    skips it. Only the seat asked about counts, so the CPU-pinned 3b beside it never trips it.
  - `tests/run-tasks-batch.ps1`: a `_CPUONLY_` transcript stops that host's remaining runs (`Get-CpuOnlyRun`; the
    other hosts of the batch carry on, like the hosted-model guards), with the run, how many were not started on
    that host, and `-OnlyMissing` to carry on after the fix. The batch exits 1.
  - `gpuPlacement.note` says `OLLAMA_*_BASE_URL is unset` for an Ollama provider with no base URL, instead of calling
    it a non-Ollama provider (found by the ultrareview of this branch).
  - New guard `tests/test-gpu-placement.ps1` (73 checks, PowerShell 7); controls (all measured on PowerShell 7): a harness without its exit -5 branch fails 6 checks, a batch with the stop removed 11,
    a batch that stops every host instead of one 1, the old note wording 2. The throwaway watchdog the first round ran under (outside the repo) is no
    longer needed.

- **First nudged round of the 15 real tasks on the server's `qwen3.6` (2026-10-12).** `docs/roadmap.md` "Next up"
  step 3 has the result; nothing in the repo changed but the docs, and the rows and transcripts stay in the private
  repo (assisted rows, `results/nudged-server/`).
  - 15 of 15 graded, all on the GPU (container healthy, 0 restarts, `qwen3.6` 59% GPU after the last run). 10 passed:
    work packages 8 of 12, real tasks 2 of 3. Every failure missed one hidden test.
  - On the 11 work packages both hosts graded, 8 of 11 against the desktop's 11 of 11 (the desktop's `wp-5b` timed
    out, so its "11 of 12" is 11 passes and a timeout). Fisher exact p ≈ 0.21 at one run per task: not separable yet.
  - 92 minutes against the desktop's 201 on the 14 tasks both ran (2.2x).
  - Two of the four work-package misses (`wp-5a`, `wp-6f`) stopped with work undone and ran no test; the stop
    classifier (`Get-StopKind`) didn't read their closing sentences as a stop, and neither was a third run (`wp-3b`,
    which passed).
- **Stop classifier 2: a `pending` kind (2026-10-12).** `Get-StopKind` in `tests/test-tasks.ps1` now also reads the
  last two sentences for work still to do or a wait ("Still need to…", "yet to", "I'll wait", "waiting for/on",
  "still running", "let me know when/once"). "Let me know if…" stays a sign-off. A scan of all 607 transcripts held
  (public and private) changes exactly three endings (`wp-5a`, `wp-6f`, `wp-3b`, all stops with work undone) and none of
  the other 604. The run JSON's `stopNudges` gains `classifier` (2; absent = 1), so earlier nudged rows are a different
  era. `tests/test-stop-nudge.ps1` gains 7 classifier cases and an end-to-end `pending` run (59 checks, PowerShell 7
  and 5.1); the same guard against a harness without the branch fails 8.

- **The server's container lost the GPU silently, and a benchmark batch ran on the CPU (2026-10-12).** A systemd reload
  at 11:12Z (`apt-daily`) dropped `ollama-server`'s device access on this host's systemd-cgroup-v2 Docker
  (`docker exec ollama-server nvidia-smi -L`: `Failed to initialize NVML: Unknown Error`; the host's `nvidia-smi` fine).
  Ollama kept answering from the CPU: `qwen3.6` loaded at 38 GB, `100% CPU`, and the first launch of the nudged
  15-task round crawled for 31 minutes before it was noticed. It was stopped and wrote no result rows. Recreating the
  container restored 22.68 GB / 60% on the GPU, 645 tok/s prefill and 66.8 tok/s decode.
  - `server/docker/docker-compose.yml` lists the five `/dev/nvidia*` nodes explicitly and its healthcheck now fails
    when `nvidia-smi -L` fails inside the container (the old `ollama list` check stayed green).
  - `server/scripts/status.sh` prints the GPU as the container sees it and each loaded model's GPU share.
  - `docs/troubleshooting.md` → "Container lost the GPU", an `AGENTS.md` Gotcha and `docs/roadmap.md` record the cause
    and the fix. **Tested once:** after `sudo systemctl daemon-reload` (13:48:16Z, the trigger that broke the
    container at 11:12Z) the container still saw the GPU, stayed healthy and `qwen3.6` stayed 60% on the GPU, with a
    benchmark batch running. The harness still does not check a remote host's GPU use.

- **`tests/test-hosted-seats.ps1` failed 5 checks in the first ~30 hours after every weekly plan reset (found
  2026-10-12).** It was the test's fixture, not the batch's plan-meter code. The end-to-end scenarios stamp their
  usage rows from the real clock ("30 hours ago: $8.00") but the week meter's reset was pinned to
  `2026-10-11T23:00:00Z`, so 6 hours after that reset the $8.00 row sat in the previous week, the batch counted $0.50
  instead of $8.50, and the "week is full" stop never fired. The month meter had the same flaw after the 25th. The
  scenarios now anchor their meters relative to the real clock (`LiveAnchors`, `LivePlanTsv`); the unit checks keep
  the fixed anchors because they pass their own clock. A new sweep checks every hour of 40 days, across weekly
  resets and the 25th, that a 30-hour-old row stays inside the current week and month, and a control runs the old
  fixed anchors through the same loop and must fail some hours. Same-clock result at reset + 13 h: the original
  file exits 1 with the same 5 failures, the fixed file exits 0 with 146 checks passing (PowerShell 7 and Windows
  PowerShell 5.1). `Get-MeterBounds` and the rest of `run-tasks-batch.ps1` are unchanged.


- **Server day-one bring-up (2026-10-12).** `docs/roadmap.md` "Next up" step 2 is done; step 3 has its first numbers.
  - **Ollama realigned.** `server/docker/docker-compose.yml` pins 0.34.3 (the version the desktop was measured on)
    with flash attention, a `q8_0` KV cache, `NUM_PARALLEL=1` and a 4 h keep-alive. The running container had been
    an unmanaged `ollama/ollama:latest` (0.33.3) from a stale non-git copy; it is now managed from `~/HomeLab` and
    keeps its volume. The owner extended the root volume from 98 GB to 914 GB.
  - **Seats.** New `models/server-seats.tsv` and `server/scripts/bake-models.sh` pull and bake `qwen3.6:35b-a3b-coding`
    (65536), `qwen3:8b` (32768) and `qwen2.5-coder:3b` (16384) under the desktop's tags, plus the CPU-pinned
    `qwen2.5-coder-3b-cpu`, read `num_ctx` back, and check each weights blob against the desktop's `sha256` (all
    four match). Ported from the owner's 2026-10-10 offline WIP, whose first real run this was.
  - **Fixed:** `server/scripts/install-model.sh --ctx` never created its derived model, because its Modelfile went
    through `docker exec` without `-i` and was dropped.
  - **Probe (Ollama 0.34.3, host `server`):** `qwen3:8b` and `qwen3.6:35b-a3b-coding` PASS; the 3b CPU model FAILs as
    expected. Both PASSes are server seats in `tests/run-tasks-models.tsv`. `opencode run` against the server's
    `qwen3.6` made exactly one write call and wrote the right file.
  - **`dev-workflow-server` is live again**, rewritten for `qwen3.6` on the server with the desktop tier off (it
    still seated the pre-qwen3.6 setup). `opencode/global/opencode.jsonc` `ollama-server` lists the new seats.
    `test-profiles.ps1`: 116 PASS, 0 FAIL, 0 WARN, 2 SKIP (node3 unreachable) across the five live profiles. `profiles/parked/README.md`, `AGENTS.md`
    and `server/README.md` updated.
  - **SSH access documented** in `docs/network-topology.md` ("SSH access"), which closes the gap `docs/target-setup.md`
    listed. `sudo` on the server asks for a password; privileged steps stay with the owner.
  - **First `qwen3.6` numbers on the server** (single stream, not compared with the desktop yet): 22.68 GB at 64k,
    13.59 GB on the GPU; prefill 646 tok/s; decode about 63 tok/s.


- **The server is back (2026-10-11).** `docs/server-recovery-cpu-led.md` records attempts 3–11 (two ROMs, four
  USB sticks logged by vendor/product ID, GPU out, CPU out, a 60-minute run): every Flashback write hung, so the
  board itself had failed. A replacement MAG B550 Tomahawk MAX WiFi booted first time with the same CPU, RAM,
  GPU, PSU and drive. Also recorded: the Secure Boot key re-enrollment the NVIDIA driver needs on a new board
  (and after every CMOS clear), the A-XMP freeze, the `apt full-upgrade` to kernel 7.0.0-38, and bench and
  in-case thermals. `AGENTS.md` and `docs/roadmap.md` ("Next up", step 1) no longer call the server down; the
  old handoff prompt is marked resolved. New source in `docs/references.md`: `mortar-flashback`.

- `docs/roadmap.md`: a new "Next up (2026-10-10): server first". The owner made getting the server back the top
  priority and the place things run from; the Qwen Code trial is declined. The list, in order:
  1. POST;
  2. day-one bring-up, including aligning the server's Ollama with the desktop's measured setup (it differs in
     version, flash attention, KV cache, context, parallel slots and keep-alive), the OpenCode provider, the first
     tool-call probe and the profile;
  3. measuring `qwen3.6` on the server with a nudged round of the 15 real tasks;
  4. a llama.cpp CUDA trial there;
  5. the harness ported to Linux so batches run on the server;
  6. real use the owner drives.

  The 2026-09-23 list is kept, marked superseded. `docs/target-setup.md` gets a status note.
- The replication of the nudge's rescues (`wp-2b`, `wp-5a`, `wp-1a`), which missed #107's merge, is carried here.

- `docs/roadmap.md`: "Round 3 and the stop nudge (2026-10-09/10)". With `-NudgeOnStop`, qwen3.6 passed 11 of 12
  work packages, against 7 of 12 in each plain round. That matches hosted Qwen3.7 Plus, at $0.
  - Four of the passes depended on a nudge, including both runs that had lost their brief, which the re-sent
    request rescued.
  - No nudge harmed a run.
  - `qwen3.5:9b` stays at 6 of 12; its limit is overflow crashes, which a nudge can't reach.
  - `tests/results/real-tasks-public.tsv` gains round 3's 24 unassisted rows; the nudged runs are private by
    design.
- `docs/roadmap.md`: "Alternatives to OpenCode: researched 2026-10-10". 13 agent clients measured against what the
  adapter and daily use need, with sources in `docs/references.md`. Shortlist: Qwen Code, then Goose, then
  Hermes. A trial of Qwen Code is proposed, not decided.
- `docs/roadmap.md`: "Replacing Ollama: llama.cpp or Unsloth, researched 2026-10-10".
  - Unsloth Studio serves GGUFs through `llama-server`, so it's a layer, not an engine. It fits fine-tuning and its
    quants.
  - `llama-server` would turn Ollama's silent front-drop into an explicit error, place the MoE experts on the CPU
    (`--n-cpu-moe`), report cache use exactly, and manage models itself. The cost is a new era and about 147
    Ollama references across 25 files.
  - Proposed, not decided: a side-by-side trial with Ollama kept in place.

- Agent adapter boundary: everything OpenCode-specific in the task harness moved into one file,
  `tests/agents/opencode.ps1`. That covers starting and continuing `opencode run`, reading its JSONL transcript,
  `--version`, `debug config`, plugins and orphan cleanup.
  - The transcript is read as neutral events (`Read-AgentEvents`), and every analysis now reads those: context
    events, stop kinds, outside writes, usage, cap hits, writes and session ids.
  - `test-tasks.ps1` and `run-tasks-batch.ps1` take `-Agent` (default `opencode`). Another agent is one sibling
    adapter file.
  - Every run JSON records `agent` (name, version). The `opencode*` fields stay for continuity: `opencodeVersion`
    is null under another agent.
  - The batch calls `opencode` directly only for the OpenCode Go provider.
  - Owner, 2026-10-10: the daily client may move off OpenCode, so leaving it must stay cheap.
  - New guard `tests/test-agent-adapter.ps1`. It checks the interface, the boundary in both scripts, the event
    mapping, and a second, made-up agent run end to end.
  - Behaviour is unchanged: every existing guard passes.
- `test-tasks.ps1 -NudgeOnStop [-MaxStopNudges 2]` (also on `run-tasks-batch.ps1`): an assisted diagnostic for
  runs that stop with work undone. It acts when the last step made no tool call:
  - if the model asked what its task is, it re-sends the original prompt after a short note;
  - if the last step announced a next step or was empty, it sends a "keep going, or confirm you're done" message;
  - after any other closing text, it sends nothing.

  Endings like these failed 6 of 6, 16 of 17 and 76 of 110 of the graded runs so far. New guard
  `tests/test-stop-nudge.ps1`.
- `test-tasks.ps1`: assisted rows now stay apart from the model's own, for both nudge switches:
  - a results folder holding them is marked `ASSISTED`;
  - an assisted run is refused in a folder of unassisted rows, and an unassisted run is refused in a marked one;
  - assisted runs of a private manifest are no longer mirrored to `tests/results/real-tasks-public.tsv`. They
    were before, which would have mixed nudged verdicts into the public table. No nudged run of the private
    tasks had happened yet.

  `tests/results/compaction-nudge/` and `compaction-daily/` get the marker.

- `docs/roadmap.md`: "Follow-up runs (2026-10-09)". "Check your work" didn't change any outcome. qwen3.6's
  rerun passed `wp-6a` and failed the other three again, so stopping with work undone is a pattern, not a
  one-off. `wp-2b` loses its brief every time, while `wp-3b` got its brief back from a compaction. `qwen3.5:9b`
  passed 4 of 12 work packages, all within 15 minutes, and crashed on 4. `tests/results/real-tasks-public.tsv`
  gains the 29 local rows of 2026-10-07/09. `docs/costs.md` updated to match.
- `test-tasks.ps1`: every run JSON's `contextEvents` records `askedForTask`, each time the model's own text asks
  what its task is ("You've shared two files but haven't specified a task"), with a WARN. It isn't graded. The
  token test for a front-drop missed `wp-2b`'s rerun (2026-10-09): Ollama still had the first run's identical
  prompt cached, so the drop looked like a cache hit. Over the 523 committed and private transcripts the new check
  finds 9 lost prompts, 4 of which the token test missed, and no false alarms. `tests/test-context-events.ps1`
  covers it.
- `docs/roadmap.md`: "Local qwen3.6 on the work packages (2026-10-07)". qwen3.6 passed 7 of 12 with a 45-minute
  limit, 3 within 15 minutes, against Qwen3.7 Plus's 11 of 12. Four passes compacted and still finished. Three of
  the five failures stopped with work undone. A local-first split would have halved the Go bill for the same 11.
  `docs/costs.md` updated to match.
- `test-tasks.ps1`: writes outside the worktree are flagged. Every run JSON records `outsideWrites`, the
  write/edit/patch calls whose path resolves outside the task's worktree, and the console warns. It isn't graded.
  The scope gate and the guard rails see only the repo's diff, so a GLM-5.2 run's stray config in `%TEMP%` went
  unnoticed (2026-10-07). Shell commands aren't parsed. New guard `tests/test-outside-writes.ps1`.
- `test-tasks.ps1`: every run JSON records `runTimeoutSec`, the opencode run's time limit. The owner chose 45 minutes
  for the local seats on the work packages (2026-10-07): a slower right answer counts. A run that finished under
  15 minutes ends the same either way, so the hosted comparison holds.

- Results: the first hosted batches on the private real tasks (2026-10-06/07). Five OpenCode Go seats ran 3 LFCbot
  tasks and 12 work-package tasks: 47 of 49 graded runs passed before the plan's weekly limit stopped them.
  - 49 rows in `tests/results/real-tasks-public.tsv` (opaque task ids and verdicts only).
  - `docs/roadmap.md` → "Hosted seats on the real tasks": results next to the local seats, and what the failures
    show. No hosted run compacted. The local LFCbot failures were early stops and incomplete surveys, not
    context loss. `wp-5b`'s hidden tests enforce rules the contract only implies. Writes outside the worktree
    go unchecked (TODO).
  - `docs/costs.md` → "What a pass costs": cost per pass on the tasks four seats shared, from $0.06 (DeepSeek V4
    Pro) to $0.42 (Qwen3.8 Max).
  - The owner's decisions after the batches: `wp-5b` keeps its implied-rule tests; the orchestrator shortlist is
    DeepSeek V4 Pro and Qwen3.7 Plus; the first hybrid is built in OpenCode; the Go budget is deferred. The next
    deciding experiment is the local seats on the work packages.
  - Hermes Agent researched from its docs and parked (`docs/roadmap.md`, sources in `docs/references.md`).

- `run-tasks-batch.ps1`: hosted batches now respect OpenCode Go's plan-wide limits. Go meters every model together
  against one 5-hour, one weekly and one monthly limit; the owner's dashboard showed the week at 100% after the
  2026-10-06/07 batches.
  - `costs/go-plan.tsv`: the three limits, calibrated from the dashboard, in opencode's prices.
  - The batch reads this machine's Go use from opencode's records (`opencode db`, message table only), shows each
    meter before it starts, and stops every hosted seat once a meter is within `-PlanReserveUsd` ($0.50) of its
    limit. With no plan file or no readable usage, no hosted seat runs.
  - `docs/costs.md` → "Usage limits as observed": what the dashboard showed, including why the 402 reads
    "Insufficient account funds" (Extra Usage on, $0 credit).
  - Covered in `tests/test-hosted-seats.ps1`.

- `run-tasks-batch.ps1`: a hosted model refused by the provider (HTTP 402, OpenCode Go's "Insufficient account
  funds") is stopped for the rest of the batch; other models carry on. On 2026-10-06 the batch kept starting runs
  after the first refusal and 28 failed within seconds each. Covered in `tests/test-hosted-seats.ps1`.
  - Observed that night (`docs/costs.md` → "Usage limits as observed"): the refusals looked like one limit shared by
    all five models, not the per-model limits Go's docs describe.

- Costs: what model access costs, recorded next to what it achieves (`docs/costs.md`).
  - `costs/access.tsv`: what the owner pays, Claude Pro $20/month and OpenCode Go $10/month (checked 2026-10-06).
  - `costs/go-rates.tsv`: dated per-token rates and monthly allowances for the five Go seats.
  - Every run JSON records `usage` (tokens over all turns). A hosted run also records `costEstimate`.
  - New guard `tests/test-run-cost.ps1`.
- OpenCode Go seats: Qwen3.7 Plus, Qwen3.8 Max, Kimi K2.7 Code, GLM-5.2 and DeepSeek V4 Pro (owner's choice,
  2026-10-06).
  - All five passed a smoke test, a real file write through `opencode run --auto`
    (`tests/results/hosted-smoke.tsv`).
  - `run-tasks-batch.ps1 -Models hosted` runs them. A batch stops a model once it has spent 20% of its monthly
    allowance (`-SpendCapShare`, owner's rule), and shows the caps before it starts.
  - New guard `tests/test-hosted-seats.ps1`.

- `test-tasks.ps1`: the model's process can no longer push or open pull requests. Task worktrees are
  checkouts of the owner's real repos, signed in to git and gh, and the new stretch task replays the
  owner's "if there's anything worth PRing, do it".
  - For the opencode runs, network push URLs are rewritten to an unreachable host and gh gets an
    invalid token, through the environment only. The run JSON records `pushGuard`.
  - New guard `tests/test-no-push.ps1` (19 checks).
- `test-tasks.ps1`: `grading: "checklist"` for real tasks that a person rates against a written
  checklist: the large features and the stretch task built from the owner's real V0.6 opener.
  - Such a task runs like an acceptance task. Its row reads acceptance `MANUAL`, and the run JSON
    names the checklist.
  - New guard `tests/test-checklist-grading.ps1` (11 checks).
- The compaction-continue plugin loads once per project directory. Listed twice, for example in the
  global config and an overlay, two copies each sent an idle continue.
  - The live check runs opencode with an empty config home, so the installed copy stays out.
  - It now tries up to three ports, and fails rather than skips when an installed opencode can't
    start.

- Results: the daily configuration measured. It is five assisted `qwen3.6`
  runs with the installed plugin plus the compaction nudge, in
  `tests/results/compaction-daily/`.
  - `kane-07` PASS, plus a second run with the correct fix and a weak test;
    `asohav-02` PASS.
  - `kane-08` and `lfc-07` failed on the 8,192 output cap, not on stalls.
  - The roadmap records the parked `limit.output` trade-off (it moves opencode's
    compaction threshold).
  - `real-tasks-public.tsv` gets three daily-config rows (`qwen3.6` 0/3). A
    plugin on/off A/B, 8 of 8 PASS, cleared the plugin of that; it is kept
    private.
  - Also recorded: the `qwen3.5:9b` on node3 research (it fits only as the
    registry Q4, a different seat), now pulled to node3; and the two
    large-feature checklists drafted for the owner's review.

- Install the compaction-continue plugin for daily use: a `plugin` entry in
  `opencode/global/opencode.jsonc`, deployed with `sync-opencode.ps1
  -Template`.
  - Every desktop session has it from now on, harness runs included, with
    the idle continue off there. Benchmark rows from now on are a new era,
    marked by `opencodePlugins` in the run JSON.
  - Take it out by deleting the entry and re-syncing.

- opencode plugin `opencode/plugins/compaction-continue.js`, which keeps a
  session working after an automatic compaction without the owner having to
  type "continue". It is not installed in the live config; that is the
  owner's call.
  - **Rewrite:** the model is sent the nudge text plus the original request in
    place of opencode's "…or stop and ask" message.
  - **Summary:** the compaction prompt is asked to keep the original request.
  - **Idle continue:** a session that goes idle after a compaction, ending on
    prose with no tool call, error or question, gets the nudge text as a new
    message. Once per compaction, at most three per session, and never after
    the owner has written.
  - `test-tasks.ps1` records `opencodePlugins` and `compactionPluginRewrites`
    per run, and turns the idle continue off under `opencode run`.
  - New guard `tests/test-compaction-plugin.ps1`: node unit checks, the
    harness end to end, and a live check in the real `opencode serve` against
    a scripted stand-in model. It is pinned to opencode 1.18.34.
  - Trial of the rewrite and summary alone (5 runs,
    `tests/results/compaction-plugin/`): `kane-09` × `qwen3.5:9b` 2 of 2,
    `kane-07` × `qwen3.6` 0 of 3. Two of those three still stalled, which is
    why the idle continue exists.

- Fix: `-CommandTimeout` is enforced. Grading commands (test suite,
  acceptance tests, scoped typecheck) run through `Run-NativeTimed`, which
  ends the whole process tree at the limit (default 300 s). A hung suite is a
  FAIL ("suite timed out … a hang counts as a failure"), not a batch that
  stands still.
  - Found 2026-10-05, when a model's infinite loop in `signals.ts` kept vitest
    spinning for 2 h 20 min.
  - The child gets an empty stdin, and `cmd` metacharacters are quoted for
    `.cmd` shims.
  - New guard `tests/test-command-timeout.ps1` (19 checks).
  - `test-revert-source.ps1` and `test-task-env.ps1` load the new functions.

- Compaction-nudge diagnostic. `test-tasks.ps1 -NudgeAfterCompaction`
  sends a fixed continue message into the session of a run that stopped on
  prose after a compaction, at most one per compaction and two per run. The
  message keeps the owner's approvals.
  - Nudged runs are assisted: they are refused into `tests/results/` and
    recorded as `nudges`.
  - `Get-ContextEvents` adds `endedWithoutToolCall`.
  - New guard `tests/test-compaction-nudge.ps1` (26 checks).
  - Result (13 runs, in `tests/results/compaction-nudge/`): all 4 genuine
    stalls resumed once nudged. `qwen3.6` on `kane-07` went from 0 of 4 to 2 of
    3 passes. The common stall is a recap several steps after compacting, which
    the first trigger (within two steps) missed. The next limit is
    `limit.output`.
  - Next: an opencode plugin that does this inside the session, unassisted
    (above).

- Context overflow found and recorded. `qwen3.5:9b`'s "No user query found
  in messages" crash is a request over `num_ctx`, not a template bug:
  - opencode 1.18.34 decides to compact before counting the tool output a step
    added;
  - Ollama 0.34.3 then silently drops the oldest messages, task prompt first.

  Other seats lose their task silently in the same spot: `qwen3.6` on `kane-08`
  three times out of three, plus three 32k runs on 09-26. All 7 `qwen3.5`
  crashes are this, and none followed a compaction, correcting earlier
  write-ups.
  - `test-tasks.ps1` records `contextEvents` in every run JSON (compactions,
    ended right after one, front-drops, peak prompt, the compaction threshold),
    WARNs on a front-drop, and names the cause in a template crash's `_INFRA_`
    detail. Grading is unchanged.
  - New guard `tests/test-context-events.ps1`.
  - A trial that compacted earlier (`limit.input` + `compaction.reserved`) was
    not adopted: compacted runs pass 4 of 18, and the change would have
    compacted 15 more runs, 11 of them passes.
  - The roadmap's proposed workaround, a `qwen3.5:9b` without the template's
    `raise`, is withdrawn: it would hide the crash as silent task loss.
  - Docs: `docs/roadmap.md` → "Context overflow", corrections in place,
    `tests/results/README.md`, an AGENTS.md Gotcha and verification bullet, and
    three source citations in `docs/references.md`.

- Results: `qwen3.5:9b`'s second run of the 16 guided tasks (9 of 16 again; 18
  of 32 attempts against `qwen3.6`'s 22 of 31; all four crashes are the
  template error at 50–54k tokens), and runs 2 and 3 of the three real-prompt
  documentation tasks (`qwen3.6` 7/9, `qwen3.5:9b` 3/9). `docs/roadmap.md` →
  "The light seat overnight" and "Real-use tasks".

- Multi-turn tasks. A manifest task's `followUps` (fixed later turns, such as
  the owner's "go ahead" after a plan) are each sent with
  `opencode run --session <id>` into the same session and transcript.
  - The run is graded on the end state, edits count across turns, and the run
    JSON records `turns`.
  - The follow-ups are part of the prompt hash; single-turn hashes are
    unchanged.
  - A turn that cannot find a session id (exit -4) or fails is infrastructure:
    no row, `_INFRA_` transcript.
  - `Invoke-OpencodeRun` takes `-SessionId` and `-Transcript`.
  - New guard `tests/test-follow-ups.ps1` (20 checks, PowerShell 7 and 5.1),
    which also caught `Get-TranscriptSessionId` leaving the transcript open for
    the next turn's append.

- Harness support for real-prompt tasks built from the owner's own sessions
  (`docs/roadmap.md` → "Real-use tasks", owner decisions of 2026-10-04).
  `test-tasks.ps1` and `run-tasks-batch.ps1` take `-TaskManifest` and
  `-ResultsDir`; a manifest outside this repo is private and is refused
  without a `-ResultsDir` outside it too. New task fields:
  - `grading: "acceptance"`: hidden tests are the gate, and a run passes on
    scope + suite + acceptance;
  - `scope: "guardrails"`: no lockfile, `.env*`, CI or out-of-package edit,
    under file and line ceilings (`Test-Guardrails`);
  - `acceptance.dir`: hidden tests from a folder beside the manifest, placed
    only after the model's run;
  - `acceptance.solution`: `-DryRun` checks the hidden tests pass on the real
    fix;
  - `requireTest`: otherwise `failsOnOld` is `SKIP`, "not asked".

  Their rows go to `real-tasks-summary.tsv` in the results folder; a private
  run mirrors only opaque ids and verdicts to `tests/results/real-tasks-public.tsv`.
  Guided tasks are unchanged. New guard `tests/test-acceptance-grading.ps1`
  (49 checks, PowerShell 7 and 5.1). Both summaries carry `acceptanceHash`, a
  fingerprint of the hidden tests, because a check revised after a run makes
  its old rows incomparable.
- First real-prompt pilot (2026-10-04): three LFCbot documentation tasks from
  the owner's own sessions. Latest run per task: `qwen3.6` 2/3, `qwen3.5:9b`
  1/3. Rows are in `tests/results/real-tasks-public.tsv`, ids and verdicts only;
  `real-01`'s first two rows were graded by a superseded check.

- Light-seat overnight batch (2026-10-03/04): `qwen3:8b`, the main seat of
  three of the four live profiles, and `qwen3.5:9b` on every active task each
  had no graded row for. `qwen3:8b` passed 0 of 17 attempts (12 graded, 5
  timeouts; 1 of 47 graded runs on the desktop overall), changing only tests,
  leaving no net change, or repeating writes up to 108 times. `qwen3.5:9b`
  passed 9 of 16, the same tasks `qwen3.6` passes and mostly in 1–2 minutes,
  with 2 crashes from its chat template's `No user query found in messages`
  error at 50–54k tokens of context, a known property of the seat. No prompt
  was truncated. The roadmap's "Task set expansion II" records it and the
  re-seat question it raises (owner decision); `tests/results/README.md`
  notes that timeout transcripts have been kept since 2026-09-26.

- Second `qwen3.6` run of the 16 active new tasks (2026-10-03 evening, same
  versions and config as the first, 1800 s cap): 11 of 15 graded runs pass;
  `kane-08` hit the cap with no edit (no row). Across both runs 10 tasks pass
  twice, `asohav-07` and `asohav-09` once, and `kane-07`, `kane-08`, `kane-14`
  and `lfc-07` never. Recorded in the roadmap's "Task set expansion II".
- `failsOnOld` is now `SKIP` when the suite is already red with the model's
  change, and the source is not reverted: a suite that fails either way
  measures nothing. `asohav-07`'s second run left a test file that does not
  parse and recorded `failsOnOld: PASS` for it; 30 rows in all read
  `suite: FAIL, failsOnOld: PASS` that way (none is a pass; documented in
  `tests/results/README.md`). TSV parsers must tolerate `SKIP` in that column.
  New guard `tests/test-fails-on-old.ps1` (9 checks, PowerShell 7 and 5.1;
  fails 4 of them against the previous harness).

- Retire `asohav-05-library-write-validation` and `asohav-06-bond-cap-setting`
  (owner decision 2026-10-03). Their pins carry the asohav repo's ~280 KB
  `CLAUDE.md`, a file that existed for two days before the owner trimmed it to
  16 KB, so they measure a transient mistake that no 64k seat can see past, not
  daily use. New manifest field `retired` ({date, reason, see}): the task keeps
  its id, pin and rows; `test-tasks.ps1` and `run-tasks-batch.ps1` leave it out
  of a no-argument run, `-Tasks all` and the picker, and refuse it by name
  unless `-IncludeRetired`. The roadmap records the way back (new ids on the
  pin plus the first trimmed `CLAUDE.md`, `47bf270`) and the open question of
  how tasks should treat a repo's instruction file. Guarded by
  `tests/test-retired-tasks.ps1` (27 checks, PowerShell 7 and 5.1).
- First model run of the 18 new tasks: `qwen3.6` (desktop, Ollama 0.34.3,
  opencode 1.18.34, 64k, CPU companion), 18 runs plus a follow-up of four at an
  1800 s cap. 11 of 16 valid graded runs pass every gate; the failures are one
  test that does not catch its bug (`kane-14`), two output-cap hits (`lfc-07`,
  `asohav-09`) and two long-context losses (`kane-07` overflowed into OpenCode
  compaction, `kane-08` lost the task at 46k tokens). Four rows (`asohav-05`/
  `-06`, twice each) measured nothing: the repo's ~280 KB `CLAUDE.md` at those
  pins made the first request ~83k tokens and Ollama truncated it to 32,770,
  dropping the system prompt, tools and task. Recorded in
  `tests/results/README.md` ("Prompt truncated by Ollama") and the roadmap's
  "Task set expansion II". `test-tasks.ps1` now detects that case from the local
  Ollama log (`Get-OllamaPromptTruncation`: exit -3, `_TRUNCATED_` transcript,
  no row) and records `promptTruncation` and an engine-neutral `servingEngine`
  in every graded run JSON, ahead of the planned move off Ollama. New guard
  `tests/test-prompt-truncation.ps1` (24 checks, PowerShell 7 and 5.1).
- `opencode <profile>` from any PowerShell (owner request 2026-10-03):
  `desktop/scripts/opencode-profiles.ps1` defines an `opencode` function that
  sends a live profile name (full, or without `dev-workflow-`/`dev-`, any case)
  to `desktop/scripts/opencode.ps1` and everything else to the real opencode
  untouched; `install-opencode-profiles.ps1` adds one guarded line to the
  PowerShell 7 and 5.1 profiles (`-Uninstall` removes it). The launcher now
  unloads the desktop models the profile does not use and waits for them to go
  before warming (`-KeepLoaded` skips; profiles with no desktop seat leave the
  desktop alone), restores the shell's env when opencode exits, calls the real
  opencode explicitly, and `-ListProfiles` lists every live profile, not only
  `dev-workflow-*`. Guarded by `tests/test-opencode-profiles.ps1` (22 checks,
  PowerShell 7 and 5.1). Live: quality → resident → quality left exactly each
  profile's two models in `/api/ps`; the first try logged one `evicting` line
  because Ollama acknowledges `keep_alive: 0` before the memory is free, and
  after the wait the repeat logged none.
- `dev-workflow-quality` no longer starts the Docker dev stack at login
  (`DEV_DOCKER_STACK=false`; owner decision 2026-10-03). `qwen3.6` holds far
  more system RAM than documented: Ollama maps the whole 20.3 GB model file
  (`CPU_Mapped`), GPU part included, and the process held 16.56 GB private
  beside the companion's 2.40 GB, ~3.5 GB of 32 GB left. With the stack up
  (WSL's VM 2.1 GB) available memory fell to 0.55–1.1 GB, the model paged at
  4k–19k hard page-ins/s, and the re-run of the companion driver was killed
  for low memory 85 s into its first turn. RAM figures corrected in the
  profile header, `AGENTS.md`, `docs/profiles.md`, `docs/start-here.md`,
  `startup.ps1`'s comment and `docs/main-seat-trial.md` (new "Follow-up"
  section). Start the stack by hand with `docker-stack.ps1 up`.
- A dead job host no longer ends a task batch. On 2026-10-02 the PowerShell
  process of the background job running `opencode` died under run 1 of 16
  (`kane-01` × `devstral-small-2:24b`); `Receive-Job` raised
  `PSSessionStateBroken`, the script's `Stop` made it terminating, and the
  other 15 runs never started. Had it not thrown, the empty result would have
  defaulted to exit -1 and been archived as a `_TIMEOUT_`. `Invoke-OpencodeRun`
  (`tests/test-tasks.ps1`) now reports it as an infrastructure FAIL (exit -2,
  `_INFRA_` transcript, no summary row) and kills any orphaned opencode
  (`Stop-OrphanOpencode`, shared with the timeout path). PowerShell 7 never
  ends such a job, so the wait is now 5 s slices with a check that the job's
  PID (its first output) is alive. `tests/run-tasks-batch.ps1` also catches
  any exception out of a run, records it as `crash`, and continues. New guard
  `tests/test-opencode-run.ps1` (12 checks, PowerShell 7 and 5.1) kills the
  job's process for real; against the old code it reproduces the crash.
- Desktop keep-alive is 4h (User env `OLLAMA_KEEP_ALIVE=4h`, owner decision
  2026-10-03; was Ollama's 5m default, under which an idle `qwen3.6` reloaded
  and re-prefilled for 2–3.5 min). Confirmed live as `OLLAMA_KEEP_ALIVE:4h0m0s`
  in `server.log` after a restart. `desktop\scripts\opencode.ps1` now
  pre-loads the profile's desktop main seat in the background at launch
  (`-NoWarm` skips it). It warms the main seat only: warming the CPU companion
  as well let it load first, and `qwen3.6`'s load then evicted it, so it
  loaded twice; cold-start test after the fix: 0 evictions, both models
  expiring 4h out. Recorded in `AGENTS.md` (Gotchas), the quality profile,
  the roadmap's decision list and `tests/results/README.md` ("Era
  confound": durations across the date are not comparable; verdicts are).
- Re-seat `dev-workflow-quality`: the main seat is `qwen3.6:35b-a3b-coding`
  (was `qwen3:14b`, seated 2026-09-17) and the small model is
  `qwen2.5-coder-3b-cpu` (was `qwen2.5-coder:3b`), per the main-seat trial
  and its companion experiment (`docs/main-seat-trial.md`). `startup.ps1`
  derives the companion from the 3b with `num_gpu 0` (`$derivedModels`, after
  the context bakes) and lists it in its context contract;
  `DEV_DESKTOP_MODELS` gains `qwen3.6`; `test-profiles.ps1`'s intent manifest
  moves with the profile. `AGENTS.md`, `docs/profiles.md`,
  `docs/start-here.md`, `docs/troubleshooting.md`,
  `docs/model-architecture.md`, the roadmap's standings label and the model
  comments and display names in `opencode/global/opencode.jsonc` now name
  the new seat; dated history is unchanged. Not measured: the pair beside a
  game, and beside the Docker dev stack (the experiment ran with WSL
  stopped).
- Close the main-seat trial and pre-register its second experiment
  (`docs/main-seat-trial.md`). `qwen3.6:35b-a3b-coding` meets the re-seat
  bar (zero FAILs, three CLEANs; the control can reach two at most), so the
  four open cells were not run. The trial-day Ollama logs show `qwen3.6`
  spills to system RAM and takes every GPU byte, the 3b companion runs once
  per session (titles) and evicts it then, and keep-alive reloads cost more
  (2–3.5 min first replies). Option B (a 32k re-measure) is ruled out; option
  A, the same 3b pinned to the CPU (`qwen2.5-coder-3b-cpu`, registered in
  `opencode/global/opencode.jsonc`, built by hand), runs first against a
  five-criterion pass bar on a clean desktop; option C, documented eviction
  acceptance, is the fallback. No profile changes until it passes.
  `OLLAMA_KEEP_ALIVE` is added to the roadmap's owner decisions.
  **It passed, 5 of 5 (2026-10-03):** across three sessions (15 turns) no
  eviction, `qwen3.6` loaded once and kept 12.51 GB of VRAM throughout, the
  companion stayed at 0 GB VRAM, and titles took 3.4 to 14.8 s. Driven with
  `opencode run` instead of the TUI (owner away), recorded as a deviation.
- Add 18 benchmark tasks mined from the owner's repos, so the suite is 27:
  `kane-07` to `kane-14`, `lfc-04`, `lfc-05`, `lfc-07` and `asohav-03` to
  `asohav-09` (the 15 candidates that fit the harness plus `kane-14`, `lfc-07`
  and `asohav-05`, which needed the multi-file `srcRevertFiles` fix). Each is a
  real merged fix pinned at its fix commit's parent, and 15 carry an
  `acceptance` block whose oracle is the upstream fix commit's own test file.
  New shapes: two-source-file fixes, brand-new test files, spec reversals,
  React component and hook tests, a symptom-only data-conformance prompt. Every
  entry ran through the real `test-tasks.ps1` with a stand-in `opencode` in a
  fresh worktree: the baseline equals `baselineExpect`, the upstream tests fail
  on the untouched base, the reference fix passes every gate, the fix without
  tests fails failsOnOld, the tests without the fix fail scope and suite, and
  the gate results are identical across four environments and three repeats.
  `asohav-05`, `asohav-07` and `asohav-08` pin `DATABASE_URL` (the `asohav-02`
  rule). `docs/roadmap.md` → "Task set expansion II" has the table, the parts
  the upstream tests do not pin, and the 11 candidates not added.
- failsOnOld no longer uses `git stash`. `refs/stash` belongs to the repository,
  not to a worktree, so two tasks of one repo graded at the same time popped
  each other's stashes (found independently by three of the agents validating
  the new tasks: `stash pop failed`, then an acceptance run against reverted
  source). `Invoke-WithSourceReverted` saves the model's source bytes, checks
  the files out of the pinned base (not `HEAD`, so a model that commits still
  reverts to the pin) and writes the bytes back, touching nothing outside the
  worktree. The gate verdicts were already decided before the pop, and the six
  same-repo overlaps in the corpus (2026-09-23, `kane` tasks) finished at least
  85 s apart, so no recorded verdict is known to be affected.
  `tests/test-revert-source.ps1`, 46 checks (one-file, two-file and bare-string
  `srcRevertFiles`, non-text bytes restored byte for byte, a path the base
  lacks, a model that committed, two worktrees of one repo held open together),
  replaces `test-stash-args.ps1`; six mutants of the mechanism (the old stash,
  nested-array arguments, a text restore, `HEAD` instead of the pin, no restore,
  a revert that reaches the tests) each fail it. A second battery of the 18 new
  tasks against the new harness ran six lanes at once, two per repository, and
  reproduced all 72 runs of the first (the sequential one) exactly.
- Harness: a pinned acceptance commit this clone does not have yet is fetched
  from `origin` once before it is called missing (`Resolve-AcceptanceCommit`,
  as `Resolve-TaskBase` already did for a base), and `run-tasks-batch.ps1
  -SetupOnly` fetches for it too. Groundwork for tasks mined from upstream fix
  commits, whose acceptance oracle is the fix commit's own test file: it is on
  `origin/main` but not necessarily in an older clone. `test-task-pins.ps1`
  gains five checks (a base pin and an acceptance pin that are upstream but not
  yet local, an acceptance pin that exists nowhere; the acceptance ones fail
  against the previous harness) and its real-checkout step now resolves pins
  through the harness's own resolvers. `test-task-env.ps1` gains a guard that
  every ASoHaV `apps/server` task pins `DATABASE_URL` (`asohav-01` is exempt:
  it pre-dates the rule and its recorded rows do not depend on it).
- `Get-PublishState` (`run-tasks-batch.ps1`) sets `$ErrorActionPreference =
  "Continue"` for itself. Its git probes write to stderr in normal operation (a
  commit origin lacks is "not our ref"; a local origin warns that it ignores
  `--filter`), and under a caller's `"Stop"` Windows PowerShell 5.1 turns that
  into a terminating error. The batch itself runs under the default, so the
  real `-SetupOnly` was unaffected; `test-task-pins.ps1` (which sets `"Stop"`)
  failed on 5.1 at "a commit that was pushed", and passes on 5.1 and 7 now.
  Found by the first run of the regression tests on Windows PowerShell 5.1.
- Pin each benchmark task's test environment. `tests/tasks/manifest.json` gains
  an optional `testEnv` (variable → value, `null` = unset) that `test-tasks.ps1`
  applies to the test command and to the model's own `opencode run` process,
  restores afterwards, and records in the run JSON (`Set-TaskTestEnv` /
  `Restore-TaskTestEnv`, used by `Invoke-Test` and around the `opencode` call).
  `asohav-02` pins `DATABASE_URL` to unset: a model-written test that imports
  the real `repo.ts` imports `pgPool.ts`, which throws at import without it, and
  the harness process had the variable on 2026-09-29 but not on 09-27, so the
  two `qwen3.6` passes of 09-29 load only where it is set. `lfc-02` pins
  `MANAPOOL_API_KEY` to unset (the flake its prompt already warns about). New
  `tests/test-task-env.ps1`, 50 checks: the manifest entries, the real
  set/restore functions and `Invoke-Test`, and the real `test-tasks.ps1` run end
  to end against a fixture repo with a stand-in `opencode` (three tasks in one
  run: the model's process, the gates and the run JSON see the pins, and the
  next task does not). Sixteen mutants (scratch copies) each fail it.
- Record a second replay of DP12's 12 passes (`docs/implementation-tasks.md` →
  DP12 addendum), this time with the gates re-run and the project's own fix
  commit as an oracle. All 12 gates reproduce and all 12 sources are right
  against tests the models never saw; three of DP12's classifications differ
  (kane-04 × `qwen3.5` rep 1 asserts no warning, both lfc-03 passes never test
  `expired`, both asohav-02 passes need `DATABASE_URL`), so 5 clean and 7
  qualified rather than 10 and 2. `docs/roadmap.md` carries the consequence for
  the `qwen3.6` lead: 12/15 and Fisher p = 0.30 over `qwen3.5` if the asohav-02
  passes are counted as a clean checkout would count them.
- Main-seat trial: control task 3 FAIL (`qwen3:14b` on `9060ae9`, same base
  as the candidate: edit-first, false truncate claim over dead code, an
  unprompted reject→truncate contract change with the specifying test
  rewritten to fit, and a self-contradictory suite report against a real
  356/356). Control stands at 0 CLEANs across tasks 1 and 3, so the
  candidate's bar clearance (3 CLEANs, 0 FAILs) no longer depends on any
  outstanding cell. Remaining: control tasks 2 + 4, `qwen3.5` tasks 2–4,
  then the second experiment's pre-registered pass bar.
- Main-seat trial: all four `qwen3.6` cells graded (task 1 CLEAN, task 2
  CLEAN on the corrected `170b395` base after a VOID run on `4906dc2`,
  task 3 QUALIFIED, task 4 CLEAN with a retracted fixture-trap claim).
  Session rows in `docs/main-seat-trial.md`; control cells still open.
  Parks the alert-first TUI session watchdog (`docs/implementation-tasks.md`
  item 10): the task-4 session stalled 6+ min mid-loop needing a manual
  kick, and batch timeouts already cover non-interactive runs.
- lfc-03's acceptance commit `3215aaf` is published
  (`bench/status-guard-throw` pushed to `mkane848/lfc-bot`; a from-scratch
  fetch resolves), so every benchmark pin is on GitHub. Corrects the
  "local-only" wording in this changelog, `AGENTS.md` and `docs/roadmap.md`.
- Record data point 12 (`docs/implementation-tasks.md`): replay audit of the
  12 unaudited N>1 passes (PRs #62–#64), closing DP11's caveat. 10 genuine
  and spec-complete; 2 qualified with grades standing (lfc-02 × `qwen3.5`
  rep 1 ships a hardcoded `0.0.0` User-Agent version against a real 1.5.0,
  rep 2 deletes a used type import into a typecheck-SKIP task). No hollow
  passes; the standings are strengthened, not revised.
- Pin every benchmark task's base commit, so a moved branch cannot change a
  base under the corpus. `kane-01`, `lfc-01` and `lfc-03` ran from the tip of a
  local branch (a work branch, and `main`); every recorded row had happened to
  use one commit per task, and those are now `benchBaseCommit` in
  `tests/tasks/manifest.json`, with `bench/*` branch labels like the other six.
  - `test-tasks.ps1` `Resolve-TaskBase`: the worktree is made from the pinned
    SHA, not from `refs/heads/<branch>`. A local branch elsewhere is a WARN; a
    pin missing from the repo is an error naming the `git push` that fixes it; a
    task without a pin still uses the branch tip.
  - `run-tasks-batch.ps1 -SetupOnly` warns when a pinned base or lfc-03's
    acceptance commit is not on origin (`Get-PublishState`), with the push
    command. `git ls-remote` and a by-SHA fetch into an empty repo show **all
    nine pinned bases are on GitHub**: eight on `main`, `kane-01`'s `92a8ed0` as
  `review-gate/deck-validity` and PR #82's head. lfc-03's acceptance commit
  `3215aaf` (`bench/status-guard-throw`) was the one local-only pin — pushed
  2026-09-30 (`git -C M:/Projects/LFCbot push origin bench/status-guard-throw`;
  a from-scratch fetch of the SHA resolves), so every pin is now on GitHub.
  - lfc-03's acceptance tests are pinned by `acceptance.commit`
    (`Resolve-AcceptanceCommit`): all 18 recorded acceptance runs used
    `3215aaf`, and a branch that has moved is a WARN, not followed.
  - The first version of this entry said `kane-01`'s base was local-only. That
    was wrong: the check ran in single-branch clones, which show `main` only.
    `Get-PublishState` now asks origin itself from an empty scratch repo,
    because `git fetch origin <sha>` inside a clone that already has the commit
    exits 0 without asking anyone; it also finds a commit only a pull-request
    ref reaches.
  - New `tests/test-task-pins.ps1` (42 checks): manifest pins, all 218 rows and
    all 18 acceptance runs used them, and the three functions on throwaway repos
    (including the two shapes that fooled the first version); it fails on 14
    mutants. `AGENTS.md` and `docs/roadmap.md` (the 2026-09-30 correction, the
    setup section) updated.
- Hold benchmark replicates to one opencode version and spread them across time.
  opencode installs patch releases by itself when a TUI starts (never from
  `opencode run`; read from upstream at `2fa3363`), and the results corpus took
  1.18.31, .32 and .33 in ten days. Split by version, all 8 disagreeing
  replicate pairs are cross-version (8 of 19; 0 of 11 back-to-back, 0 of 2
  same-version other-session), so version cannot be told from session.
  - `docs/adversarial-review-2026-09-29.md` §7: a same-config attempt shares
    prompt sha, `numCtx`, Ollama version **and** opencode version.
  - `run-tasks-batch.ps1`: reps run rep-outer within each model (`-BackToBack`
    for the old order); the batch reads `opencode --version` at the start and
    stops if it changes; the preflight reports whether autoupdate is pinned.
    New `tests/test-batch-plan.ps1` (27 checks; fails on seven mutants).
  - `opencode/global/opencode.jsonc`: `autoupdate` `true` → `"notify"`. **The one
    behavior change:** OpenCode no longer upgrades itself; run `opencode upgrade`
    on purpose, between batches. Revert that line to keep autoupdate on; the
    drift stop still protects a batch.
  - `docs/roadmap.md` → "By opencode version": the seat order is the same on
    both versions (`qwen3.6` 8/9 then 6/6, `qwen3.5` 7/9 then 6/12, `qwen3:14b`
    2/9 then 0/4); on the frontier cells at 1.18.33 `qwen3.6` is 6/6 to
    `qwen3.5`'s 2/6 (p = 0.061). No seat decision moves.
  - New `docs/references.md` rows for the opencode source and docs read.
- `test-tasks.ps1`: the writes gate tells an output-cap hit from liar mode. An
  exit-0 run with no write whose last step is an empty `length` step at
  `limit.output` (no text, no tool call) is reported as "NOT liar mode: the
  seat ran out of room to act", and the run JSON records `outputCapHit`,
  `finishReason`, `lastStepOutput` and `outputLimit` (read from `opencode debug
  config`; an unreadable limit degrades to "cannot confirm a cap"). Both are
  still FAILs, and the `tasks-summary.tsv` schema is unchanged. A `length`
  stop that cannot be confirmed as the cap (limit unreadable, or the stop came
  below it) gets its own "truncated" message instead of the liar-mode one. A
  run that makes edits and then hits the cap keeps its PASS, with a note. New
  `tests/test-cap-hit.ps1` runs the real functions and the real gate block on
  synthetic transcripts and 8 committed ones the 2026-09-29 audit classified;
  it fails on eight mutants (four of the classifier, four of the gate wiring).
  A scratch re-derivation over all 31 exit-0 zero-write rows gives the audit's
  split (8 cap hits, 23 genuine). Also fixes two docs that still called
  `ornith:9b`'s cap hits liar mode (`docs/target-setup.md`,
  `docs/implementation-tasks.md`).
- `test-tasks.ps1`: grade tasks that list two or more `srcRevertFiles`. The
  failsOnOld revert built its `git stash push` arguments with the file list
  nested inside the array; `Run-Native`'s `[string[]]` parameter joined it into
  one argument (`a.ts b.ts`), git rejected the pathspec, and every model would
  have got "git stash push failed - cannot grade" on such a task. All nine
  current tasks list one file, so it never fired. New
  `tests/test-stash-args.ps1` runs the real line against a throwaway repo (one
  file, two files, bare string); it fails on the old code and passes now.
- Correct claims the data no longer supports (docs and comments only, no
  behavior change), from a recheck against `tests/results/`:
  - "Only the qwen3 family can call tools / 5 of 13 pass" (`AGENTS.md`,
    `README.md`, `docs/start-here.md`, `docs/troubleshooting.md`,
    `docs/profiles.md`, `docs/model-architecture.md`, two profile comments, two
    test-script comments): 13 of 22 probed models pass (Ollama 0.34.2/0.34.3), and a
    probe PASS is necessary, not sufficient (`lfm2.5:8b` passes, then makes zero
    writes on 8 of 8 tasks). `AGENTS.md` also says the configured main seat is
    not the best-measured one.
  - Stale `num_ctx` figures in `AGENTS.md` and `README.md` now match
    `startup.ps1` `$contextModels` (65536 for six seats, 32768 for the qwen3
    pair and devstral pair).
  - `tests/results/README.md`: update banner (218 rows, 81 passes), an
    opencode-version era axis, a correction that the control rematch ran, and a
    correction that 8 of the 31 zero-write rows since 2026-09-22 are output-cap
    hits (`nemotron` 4/6, `ornith` 3/4, `qwen3:8b` 1/1), not liar mode.
    `AGENTS.md` Gotchas gains the same warning.
  - `docs/roadmap.md`: the source repos are public (not "private"); the
    `bench/*` branches are local-only (not "verifiable by anyone"); a status
    note on the 2026-09-23 "Next up" list.
  - `docs/adversarial-review-2026-09-29.md`: dated addendum correcting five
    statements against the raw rows (control rematch had run, task difficulty
    figures were the 09-23 inventory, liar-mode list, N=1 confirmed,
    protocol config key).
- Record data point 11 (`docs/implementation-tasks.md`) and the same-config
  executor standings (`docs/roadmap.md`): the adversarial review's N>1
  protocol on the frontier cells (PRs #61–#64, desktop Ollama 0.34.3). Counted
  on one config (prompt sha, designed `numCtx`, timeouts as attempts),
  `qwen3.6` passes 14/15 attempts, `qwen3.5` 13/21, `qwen3:14b` (the default
  main seat) 2/13; `qwen3.6` against `qwen3.5` is Fisher p = 0.051, against
  `qwen3:14b` p = 0.0001.
  - None of the 9 graded FAIL rows is a zero-write. Of the 18 lfc-03 runs with
    an owner acceptance result, 12 pass it and 8 pass every gate.
  - Replicates are not independent evidence: back-to-back pairs agreed 11 of
    11, pairs from different batches disagreed 8 of 21 (p = 0.03), and every
    mixed cell straddles opencode 1.18.32 and 1.18.33.
  - The replay audit of the 12 new passes was not done. No seat or config
    changes.
- Adversarial review of the testing methodology
  (`docs/adversarial-review-2026-09-29.md`): what each harness measures,
  N=1 / era-confound / guided-repair limits, plus the N>1 protocol
  (frontier tasks × top-2 challengers + control, 2 fresh reps each,
  per-attempt reporting, no seat decisions until it reports).
- Record data point 10 (`docs/implementation-tasks.md`), two decision tests
  for open seat questions.
  - north-mini, 32k vs 64k on lfc-01: 0/4 PASS, and no `/workspace` at
    either size. Context size isn't the fix.
  - Write-discipline canary: `qwen3.6` and `qwen3.5` 3/3, `qwen3:14b` 2/3
    (one double write). `qwen3.6` waits about 2 minutes before the first
    reply of every session.
  - Corrects DP9's north-mini count: `/workspace` in 4 of 9 runs at 64k, not
    3 of 5.
  - New `tests/results/reliability-summary.tsv`, plus 3 graded runs, 1
    timeout transcript and 3 `tasks-summary.tsv` rows. The temporary
    `north-mini-code-1.0-32k` tag is removed.

- Record data point 9 (`docs/implementation-tasks.md`): step 6's other 6
  tasks × 8 desktop seats (six at 64k, the qwen3 control pair at 32k).
  **26/48 PASS**; 64k seats 24/36, 32k seats 2/12. Across all 9 tasks:
  `qwen3.6` 8/9, `qwen3.5` 7/9, `qwen3:14b` (the default main seat) 2/9.
  - All 26 passes were audited beyond the gates. No test was removed, and 3
    passes met the gates while covering less than the prompt asked.
  - New ungraded shape: an output-cap truncation that ends in the Qwen
    template 400 without any compaction.
  - 64k passes ran a median 37% faster than matching 32k passes.
  - 86 result files, 5 timeout/infra transcripts and 43
    `tasks-summary.tsv` rows are archived.
  - `docs/roadmap.md` gains "Executor standings after step 6", with the
    re-seating case and its preconditions. Nothing is re-seated yet.

- Retire LM Studio. VS Code's BYOK registry now has one provider, desktop
  Ollama, with every desktop seat (the 10 tool-capable seats + the
  `deepseek-r1:14b` reviewer), budgets mirrored from `opencode.jsonc`
  (`maxInputTokens` + `maxOutputTokens` = served `num_ctx`; the old
  entries declared the whole window as input). `docs/lmstudio-vscode.md` is
  now `docs/vscode.md`, rewritten Ollama-only; links and current docs
  updated; dated 2026-09-18/19 run records still say what they ran on.
  `opencode.jsonc`'s three import comments now say "local GGUF" instead
  of LM Studio.

- 64k context trial: `qwen3.5:9b`, `qwen3-coder:30b-a3b`, `north-mini-code-1.0`,
  `laguna-xs-2.1`, `qwen3.6:35b-a3b-coding` and `nemotron-3.5-lightning` go to
  65536 in `startup.ps1` `$contextModels`, `opencode.jsonc` `limit.context`
  and `models/catalog.tsv`. The devstral pair and the qwen3 dense pair stay at
  32768. Acceptance rule in `docs/roadmap.md` → "Context budget".
- `test-tasks.ps1`: stamp `numCtx` (the served model's baked `num_ctx`, from
  `/api/show`) into every result JSON and the header line, so runs at
  different context sizes can be told apart.
- Record data point 8 (`docs/implementation-tasks.md`): the 64k trial re-ran
  lfc-03, kane-02 and asohav-02 on the six raised seats — **9/18 PASS vs 3/15
  at 32k** for the same seats; timeouts 3 → 1, context deaths 3 → 1. First
  local asohav-02 passes (`laguna-xs-2.1`, `qwen3.5:9b`). All 9 passes
  audited beyond the gates (no assertion removed); lfc-03's two typecheck
  WARNs reproduced (laguna: a real `string`-index error in source;
  qwen3-coder: test-only). Roadmap acceptance criterion met; 64k adopted for
  the six seats. 34 result files + 16 `tasks-summary.tsv` rows archived.

- Record data point 7 (`docs/implementation-tasks.md`): step 6's frontier
  slice — lfc-03, kane-02 and asohav-02 × the desktop seats. First local
  passes: lfc-03 2/8 (`laguna-xs-2.1`, `qwen3.6:35b-a3b-coding`, both 29/29
  owner acceptance), kane-02 1/9 (`laguna-xs-2.1`); asohav-02 stays 0/14.
  Three more lfc-03 seats wrote an acceptance-correct fix but failed a gate on
  their own tests. Four ungraded runs were context overflow (OpenCode
  compaction), not infrastructure. Memory-pressure-contaminated timeouts are
  marked superseded. 36 result files, 13 timeout/infra transcripts, 18
  `tasks-summary.tsv` rows archived.
- `test-tasks.ps1`: create the transcript file before the run starts, so a
  timeout with zero events leaves an empty `_TIMEOUT_` transcript instead of
  nothing; decode opencode's stdout as UTF-8 inside the job (non-ASCII text
  in transcripts was OEM-codepage mojibake).
- `docs/roadmap.md` → "Context budget: 32k vs 64k per seat": measured KV,
  CPU offload and generation speed at both sizes for the 10 desktop seats.
  Hybrid/SWA/MoE seats cost under 1 GB; the dense `devstral` pair loses ~30%
  generation speed; `qwen3:8b`/`qwen3:14b` are capped at 40,960 by their
  training context. Trial proposed, not adopted.

- Record data point 6 (`docs/implementation-tasks.md`): oracle sweep —
  `opencode-go/qwen3.8-max` PASSes all 8 remaining manifest tasks on the same
  prompt shas as the local corpus (9/9 with DP5). Every task is passable as
  written; kane-02, asohav-02 and lfc-03 still have no local PASS. Test diffs
  audited beyond the gates (kane-01's removed lines strengthen the PR #82-trap
  test). 16 result files + 8 `tasks-summary.tsv` rows archived.
- `docs/roadmap.md` → fine-tuning: replace the stale "zero successful
  trajectories" gate with the current state (9 oracle trajectories, 22 local
  PASSes) and the next gate — a held-out split, since training on the 9
  benchmark tasks and grading on them would measure recall, not capability.

- Record blind-trial data point 5 (`docs/implementation-tasks.md`): Accelerator
  A — `opencode-go/qwen3.8-max` on `lfc-03-status-transition-guard`, same
  prompt sha as DP4's write arm (`4A1266C4478E`) — **PASSes all four gates**
  (3 writes, 320 s, suite 30/30, fails-on-old catches all 5 forbidden
  transitions, typecheck clean) and 29/29 on the owner's acceptance tests.
  Step 5's DoD is met. Result files + one `tasks-summary.tsv` row archived.
- Owner acceptance tests for `lfc-03` (`LFCbot` `bench/status-guard-throw` @
  `3215aaf`, on GitHub since 2026-09-30) assert the prompt's error contract — id, current
  and requested status in the message — instead of a `/cannot .* from/`
  phrasing that failed a spec-compliant guard with other wording.
- `test-tasks.ps1`: informational owner-acceptance check. A task's
  `acceptance { ref, files }` block is swapped in over the model's tests after
  the four gates and the model's files are restored byte for byte; the result
  (status, ref, exact commit) lands in the per-run JSON only — never a gate,
  TSV schema unchanged. Under `-DryRun` those tests must fail on the untouched
  base. `lfc-03` carries the block.
- `test-tasks.ps1` harness honesty (step 8a/8c): transcripts stream to disk as
  events arrive, so a timeout keeps a `_TIMEOUT_` transcript; orphaned
  `opencode` children are tree-killed on timeout; the closing line reports the
  real appended-row count instead of always claiming "Summary appended"; the
  `ollamaVersion` field is the serving host's `/api/version` (`n/a` for hosted
  providers) instead of the local binary.
- `tests/tasks/manifest.json`: drop a trailing comma after `lfc-03`'s prompt
  that strict JSON parsers rejected (PowerShell 7 tolerated it).

- Record blind-trial data point 4 (`docs/implementation-tasks.md` → "New open
  follow-ups"): the first `lfc-03` executor attempt through the harness.
  Accelerator B delivered as `-EditFormat write|edit` on `test-tasks.ps1`.
  Both A/B arms on `ollama-desktop/qwen3:14b` FAILed: arm A (write) made the
  guard change (scope/suite green, one whole-file `write`) but never authored
  acceptance tests — **fails-on-old FAIL**, the exact trap DP4 documents; arm
  B (edit) timed out at 1800 s and its transcript was again unarchived (the
  "Summary appended but appends nothing" gap). Corpus: two result files +
  one `tasks-summary.tsv` entry archived. Step-5 DoD met on execution but NOT
  on grade — Accelerator A (the `opencode-go/qwen3.8-max` oracle run of the
  exact order) is queued with owner approval 2026-09-25.
- Add `-EditFormat write|edit` to `tests/test-tasks.ps1`: appends a whole-file-
  write vs substring-search-replace directive to the task prompt (part of the
  hashed prompt, so each arm records a distinct sha). Implements the
  edit-format A/B accelerator (`docs/methodology-research.md`); the first A/B
  executor attempt on `lfc-03-status-transition-guard` is docketed.
- Record blind-trial data point 3 (`docs/implementation-tasks.md` → "New open
  follow-ups"): Plan mode killed the live-checkout violation but stalled the
  seat — contract step 4 needs a write (the only one in the whole prompt), Plan
  mode denies it, and `qwen3.6` resolved the contradiction by compacting 5×
  into the forbidden summary template and asking new questions instead of
  emitting `## Work orders`. Resolved by drafting the order outside the seat:
  the DP3 interview answers become the `lfc-03` contract, docketed below.
- Docket the first real step-5 work order as a new task
  `lfc-03-status-transition-guard` (`tests/tasks/manifest.json`): a
  status-transition matrix for LFCbot `setStatus` that supersedes the
  silent-no-op contract of `lfc-01` (only `active` may originate a terminal
  transition, `fulfilled → deleted` stays legal, everything else throws per
  `createListing`'s convention). Acceptance block authored + verified
  failing-first outside the seat on LFCbot bench branch
  `bench/status-guard-throw` (`fcf9d1a`): 24/29 on unguarded `main` (baseline
  21 kept green), 29/29 with a candidate guard, full suite 343/343, scoped
  tsc clean. `lfc-01` keeps its older contract and history.
- Add `docs/references.md` (catalog of every external source cited in the docs
  + the citation convention) and `docs/methodology-research.md` (2026-09-24
  sanity-check writeup: methodology verdict, two accelerators — spend the
  hosted-calibration key and run the edit-format A/B — and community resources
  mapped to the measured gaps: SWE-Edit, aider edit-format analysis, the QCoda
  engine-model bake-off, terminal-agent context management). `AGENTS.md` now
  requires inline citations for externally-grounded claims and a
  `docs/references.md` row in the same change; `docs/README.md` indexes both
  new pages.
- Rewrite `docs/implementation-tasks.md` step 5 as "blind trial v2"
  (2026-09-24): data points 1+2 consumed, the `ses_f2ef…` recovery thread is
  void, and the launch is Plan-mode-first (Step 0 — the DP2 mechanical fix).
  Owner locked three decisions: target = DP2's own finding (the `setStatus`
  guard at `listings.ts:297-301`), calibration key spent on the produced order
  once it exists (accelerator A), and the edit-format A/B packaged as the
  first executor attempt (accelerator B).

- Expand `docs/implementation-tasks.md` → "Next steps" into the ordered
  2026-09-24 plan (steps 5–9, each with a definition of done): blind trial
  first (recover `ses_f2ef…` with the mission line, small target,
  failing-first acceptance), then control rematch + 1800 s offloader reruns
  on disjoint task sets, `qwen3.5:9b` to N=3 + node3 Q4 probe-then-batch,
  harness honesty fixes before the next results PR (streamed `_TIMEOUT_`,
  kill-vs-cap tags, per-host version stamp), greenfield slice chain last.
  Items 1–4 kept as completed record.

- Bind the `qwen3.6` planner prompt (`docs/agent-notes/planner-prompt-qwen3.6.md`)
  to a mandatory mission line after its first live run stalled (blind-trial
  data point 1, recorded in `docs/implementation-tasks.md`): launched with no
  `Target repo:`/`Target:` line, the session treated the workflow repo itself
  as the target — 23 messages, 4 compactions, zero work orders, LFCbot never
  read. The build must now open with a two-part mission line; the explore step
  is bound to that repo only; re-reading a file already in context is banned
  (the 32k filled in <30 min largely on 3-4x re-reads of three docs); status
  replies are short lines, not full-session summaries (the model started
  echoing the compaction summary format after the first compaction). The live
  session is recoverable without a restart — reply to it with the mission line.
- Decide the scaffold-from-scratch benchmark shape (roadmap.md): plan **B,
  decomposed slices** for the React 9 + TS webapp-from-plain-English case.
  Feature slices fit the existing four gates untouched (benchBaseCommit =
  previous slice's head; failsOnOld reverts the slice's source); the slice-0
  skeleton is a planning-time artifact because the scope gate requires a
  revertable source file, and a greenfield reverting-scaffold task-kind is
  explicitly deferred. The translator seat is the planner — decomposing the
  English prompt into ordered, benchmark-shaped slices is its existing
  contract. First instance queued behind the blind-trial lanes
  (implementation-tasks.md → "New open follow-ups").
- Rerun the 3 open timeout unknowns at a 1800 s cap (2026-09-23 evening,
  `-OnlyMissing` re-targeted the row-less cells): `qwen3.6 x asohav-01` PASS
  (13 writes, 1620.3 s, suite 48 green - the seat's first pass on the cell),
  `qwen3.6 x asohav-02` FAIL liar mode (exit 0, 0 writes); the "times out at
  1800 = seat finding" branch resolves negative - the seat finishes, it just
  fails the cell. `node3 qwen3:8b x lfc-02` was killed by a human from
  another session at ~25 min (exit -1: a kill, not a cap), so the
  closeout's "hangs again = host finding" branch is NOT met and the cell
  stays open; the harness-tagged `_TIMEOUT_` transcript was renamed by hand
  to `_ABORTED_` for truthfulness (new open follow-up: the harness cannot
  distinguish a kill from a cap). Corpus 102 -> 107, passes 21 -> 22;
  `tests/results/README.md` re-inventoried to 107 (absorbing PR #45's 3
  graded rows that the 102-row pass had missed). Details in
  `docs/implementation-tasks.md` -> "Rerun lanes".
- Draft the `qwen3.6` planner prompt in
  `docs/agent-notes/planner-prompt-qwen3.6.md`: read-only explore first,
  one numbered-list interview, work orders shaped to fit the benchmark
  (bench branch, 2-3-file scope, testCmd), planner-written acceptance tests
  that must fail on current code before the order queues. DRAFT - not yet
  run in a live session.

- Agree the Stage 1 starting build (2026-09-23, server down): planner
  `qwen3.6:35b-a3b-coding` (fully local loop, first plans small and
  benchmark-shaped), executor attempt 1 `qwen3.5:9b` Q8 as measured (5/6),
  attempt 2 `laguna-xs-2.1` (3/3), parallel attempt `qwen3:8b` on node3,
  review-side `nemotron-3.5-lightning` (reviewer-seat trial per the round-3
  protocol — the seat is empty, auditor duty meanwhile), dispatcher manual.
  `ministral-3:8b` (0/7), `lfm2.5:8b` (0/8) and `ornith:9b` (1/7, liar mode
  2026-09-23) are out as executors. Recorded in `docs/target-setup.md` →
  "Starting build".
- `opencode/global/opencode.jsonc`: raise the `qwen3.6:35b-a3b-coding` seat to
  `limit.output` 8192 (it plans now — multi-order work orders plus acceptance
  tests do not fit the 4096 executor budget that truncated `qwen3:14b`).

- Record the aborted 2026-09-23 2-lane executor launch in
  `docs/implementation-tasks.md` (open follow-ups): Lane 1 control and Lane 2
  node3 gap fill both picked `kane-02` within 18 seconds — `-OnlyMissing`
  correctly ignored the legacy exit-1 rows while control legitimately re-ran
  the task, and no guard covers worktree contention. Zero corpus impact (102
  rows, clean tree). Adjustments before relaunch: static task partition per
  lane, driver-stop-plus-process-check stop procedure (a stopped driver
  orphans its `opencode run` child), and the two voided `kane-02` cells stay
  open.
- `tests/run-tasks-batch.ps1`: add `-RunTimeout`/`-CommandTimeout`, forwarded
  to every `test-tasks.ps1` invocation (0 = its 900/300 defaults). The
  18–25 GB offloading seats need 1800 or they die at the default cap with no
  transcript — the gap-fill review's largest failure class. Requested there,
  applied here.
- Re-inventory `tests/results/README.md` for the 102-row corpus (was 43 rows /
  1 pass): 21 genuine passes listed, an era-confound box (no desktop qwen3 row
  exists post-09-22, so incumbent-vs-challenger comparisons span three harness
  fixes), guided-repair labeling for what the tasks measure, a task × model
  coverage grid, the `lfm2.5:8b` 8/8 zero-write finding, and reconstructed
  timeout counts with the lost-transcript caveat. Defers per-attempt rates to
  `docs/implementation-tasks.md` → "Gap-fill batch review" instead of
  duplicating them.
- Reframe `docs/roadmap.md` and `docs/target-setup.md` around the owner's
  2026-09-23 decisions: executor selection winners-first (N=10 backfill and
  16-task expansion wait until after first real use; misses read as role-fit,
  not model quality), TypeScript-only until first real use, server-centric
  fleet with desktop/node3 overflow, hosted calibration unscheduled with the
  OpenCode Go key available. Roadmap Next-up item 2 replaced, node3 and
  review-gate items closed out with pointers, `target-setup.md` data section
  re-based off the gap-fill review (retiring the pooled 7%), machine roles
  record the CPU asymmetry (server serves, node3/desktop run worktrees).
- Grade the 2026-09-23 gap-fill batch (`docs/implementation-tasks.md` →
  "Gap-fill batch review"). Rates are now per attempt, because timeouts
  leave no row and graded-only ratios overstate: `qwen3.5:9b` 5/8,
  `laguna-xs-2.1` 3/8 (5 timeouts), `nemotron-3.5-lightning` 3/8,
  `qwen3.6:35b-a3b-coding` 3/8, `north-mini-code-1.0` 1/8,
  `devstral-small-2:24b` 1/8 (7 timeouts). An audit of the transcripts of all
  17 passes finds none hollow: real edits to both source and test, and every
  `failsOnOld` is a behavioural failure, not an import crash. Records the
  lost-timeout-transcript bug, the `kane-02` compaction failures behind both
  `_INFRA_` runs, and the missing Ollama-version control. Nothing else changes.

- Task-veracity benchmark: gap-fill batch 2026-09-23, 41 graded runs (22
  desktop + 19 node3) across the new executor candidates, evidence committed
  verbatim (per-run `.json` + `.jsonl`; 2 extra `_INFRA_` transcripts with no
  row, by design). Desktop candidates land guided-repair passes where
  `qwen3:8b` mostly didn't — `laguna-xs-2.1` 3/3, `qwen3.5:9b` 5/6,
  `nemotron-3.5-lightning` 3/4, `qwen3.6:35b-a3b-coding` 3/6,
  `north-mini-code-1.0` 1/2, `devstral-small-2:24b` 1/1. Node3 small
  candidates mostly miss — `lfm2.5:8b` 0/8, `ministral-3:8b` 0/5, `ornith:9b`
  1/6 — consistent with `docs/hardware.md`'s "likely too weak to write fixes"
  note on `lfm2.5:8b`. Includes the 18-row 0.34.3/0.34.2 toolcall probe log
  behind the 8 new `run-tasks-models.tsv` seats.
- `tests/run-tasks-batch.ps1`: add `Probe` and `Both` modes on top of the
  data-driven pickers. Probe runs `test-toolcalls.ps1` on every host that
  answers. `Both` then batches every seat whose probe PASSes on its host's
  current Ollama version. `-OnlyMissing` runs only task × model pairs with no
  graded row. `-Mode/-Tasks/-Models/-Reps/-Yes` make the whole thing
  non-interactive. Seats the live opencode config doesn't know are dropped
  before they can become `_INFRA_` runs. Also fixes the seat picker from #36,
  which offered every seat as one joined option: `return ,@(...)` wrapped in
  `@()` nests the array.
- `tests/test-toolcalls.ps1`: log every result to
  `tests/results/toolcalls-summary.tsv` with host label and Ollama version.
  Results were previously recorded by hand, and a probe only holds for the
  version it ran on. Accepts a `/v1` base URL. Fixes the usage comment's
  nonexistent `-Host` flag.
- Serve and register every desktop tool-capable seat at 32768 context:
  `qwen3.5:9b`, `qwen3-coder:30b-a3b` and `devstral:24b` were 16384. At 16k,
  OpenCode's ~14.4k-token standing preamble plus the 4096 output reserve does
  not fit, so those seats lost their system prompt before seeing a task. Baked
  by `startup.ps1` (`$contextModels`), with `limit.context` to match.
- Register the 2026-09-22 executor candidates in `opencode.jsonc` and
  `models/catalog.tsv`: on the desktop, `devstral-small-2:24b`,
  `north-mini-code-1.0`, `laguna-xs-2.1`, `qwen3.6:35b-a3b-coding` and
  `nemotron-3.5-lightning`; on node3, `ornith:9b`, `ministral-3:8b` and
  `lfm2.5:8b`. They are registered ahead of the probe with `tool_call: true`
  so one `-Mode Both` run can batch whichever pass. The script drops non-PASS
  seats, and a FAIL gets flipped to false afterwards.
- Desktop Ollama 0.34.1 → 0.34.3 (manual install; the `pin-ollama-desktop.ps1`
  firewall rule stays, so the tray app still cannot self-update). Desktop
  models moved from `C:\Users\<you>\.ollama\models` to `M:\ollama\models`
  (User-level `OLLAMA_MODELS`).
- Add `docs/target-setup.md`: the planned fleet end state once the server is
  back, derived from the owner's stated workflow (interactive planning only;
  unattended, slow implementation is fine; TypeScript first; offload to local
  rather than replace Claude Code/Codex). A strong model writes work orders
  with the acceptance test already in them. The fleet runs N attempts across
  hosts, and the existing task-harness gates pick the winner. Includes machine
  roles and ordered milestones.
- Record the 2026-09-22 edit-reliability analysis in
  `docs/implementation-tasks.md`: `edit` succeeds 11% of the time across all
  graded transcripts. 79% of misses target code that isn't in the file (not
  whitespace), 94% of reads are small slices, and 30% of edits hit unread
  files. Close the node3 "flapping" follow-up: the cause was Windows sleep.
- `docs/hardware.md`: desktop RAM (32 GB), free-RAM-for-spill notes, the
  2026-09-22 Ollama library scan of candidate executor models per host, and
  ranked hardware upgrade candidates for AI. Adds wired LAN and per-option
  disk totals (~102 GB for all large candidates, ~17 GB for node3's; the
  desktop's current install measures 85.8 GB).
- Make `tests/run-tasks-batch.ps1`'s task and model pickers data-driven. The hardcoded
  seat list is gone: options now come from `tests/run-tasks-models.tsv` (a row
  per tag the toolcalls probe measured PASS on, with eligible hosts)
  intersected against each live host's `/api/tags`, so a new tool-capable model
  is one TSV row and a down host or an unpulled tag stops being offered on its
  own. The newly imported `qwen3.5:9b` and `qwen3-coder:30b-a3b` seats appear
  via that mechanism (`deepseek-r1-0528:8b` stays custom-option-only — the
  probe measured it FAIL). Bench-branch pins moved into the tasks manifest
  (`branch` + `benchBaseCommit` per task) so `-SetupOnly` and the task picker
  are manifest-driven too.
- Set node3's `qwen3:8b` `limit.context` to `32768` in `opencode/global/opencode.jsonc`,
  this time backed by a measurement: `/api/ps` on a healthy node3 reports
  `context_length 32768` and `7.84 GiB` VRAM (Ollama 0.34.2) with the model
  loaded. The same number was set and reverted earlier on an unmeasured
  justification ("6/6 liar mode" that turned out to be six unreachable-host
  transcripts) — this entry replaces that guess with a reading.
- Fix `tests/test-tasks.ps1` silently stranding INFRA/TIMEOUT transcripts in
  `%TEMP%`. The cross-volume move (`C:\Temp` → `M:\results`) failed when a
  handle briefly held the file (opencode teardown / AV scan); the old
  `Move-Item -ErrorAction SilentlyContinue` swallowed the failure and still
  printed "kept," which is how 15 transcripts on 2026-09-21 and 12 more on
  2026-09-22 were left behind uncollected. A new `Move-Transcript` helper
  retries with backoff, falls back to copy+delete, and prints a truthful WARN
  with the stranded path when a source is genuinely stuck.
- Bring `AGENTS.md`'s task-veracity harness description up to date with the
  2026-09-21 fixes. It still described grading as "scope / suite / failsOnOld /
  typecheck" with no mention that a run is graded **only** if `opencode run`
  exited 0, that any non-zero exit is infrastructure and writes no
  `tasks-summary.tsv` row, that `run-tasks-batch.ps1` now refuses to start
  against a host that is not answering, or that `typecheck` can be `SKIP`.
  `AGENTS.md` is the first file an agent reads, so a stale harness contract
  there is the one most likely to be acted on.
- Withdraw a stale citation in `docs/roadmap.md`'s breadth-vs-depth rationale.
  It offered node3's `qwen3:8b` "liar mode" on `kane-01`/`lfc-01` as a second
  worked example of between-task variance; those runs never reached Ollama, so
  they are not evidence of anything about that seat. The `qwen3:14b` example
  still stands and the N=10 conclusion does not depend on the withdrawn one.
- Record the worktree-keying trade-off as an open follow-up in
  `docs/implementation-tasks.md`: `test-tasks.ps1` keys both the worktree and
  the install marker by task id alone, which is what makes same-task
  concurrency unsafe. Keying by task id **and** model label would delete that
  rule rather than document it, at the cost of one worktree and one
  `node_modules` per (task, seat) pair.

- Fix `tests/test-tasks.ps1` recording `typecheck: PASS` for tasks that never
  ran `tsc`. The flag was a boolean initialised to `$true` *before* the
  `if ($tk.typecheck)` guard, so the 6 of 8 manifest tasks with no `typecheck`
  block recorded a clean compile having compiled nothing - most starkly the
  three `kane-02` rows, which never reached the model at all. It is now
  tri-state: `PASS`/`WARN` only when the task defines the block, `SKIP`
  otherwise (a status the console summary already counted but never emitted).
  Only `kane-01` and `lfc-01` define one, so the other six now read `SKIP` -
  including all five never-run tasks, which would otherwise have added ~30
  vacuous `PASS` values to the next breadth batch. Rows written before this
  change still carry the old vacuous `PASS`; `tests/results/README.md` says
  how to read them.
- Correct the node3 concurrency plan in `docs/roadmap.md` (step 9 under
  "Put it to work on the task-veracity benchmark", and the pointer in item 3).
  It said desktop and node3 should run the same tasks "at the same time";
  `tests/test-tasks.ps1` keys the worktree by task id alone
  (`$wtPath = Join-Path $wtRoot $tk.id`), as it does the install marker, so two
  concurrent runs of one task id share a worktree and corrupt each other -
  the constraint AGENTS.md already states as "different task IDs only, never
  the same one twice". Split the terminals by disjoint task id instead, each
  running both seats; the wall-clock saving is identical.
- Add a desktop handoff to `docs/implementation-tasks.md`: the outstanding
  on-hardware verification for the harness and config changes, the ordered
  node3 bring-back sequence (measure `/api/show` before setting
  `limit.context` again), the dry-run preflight for the five never-run tasks
  with the `@asohav/shared` setup-step warning, and the N=3-then-N=10 breadth
  batch plan.

- Fix `tests/test-tasks.ps1` grading infrastructure failures as model
  behaviour. It bailed out only on its `-1` timeout sentinel, so any other
  non-zero `opencode run` exit fell through to the writes gate and was
  stamped "0 write/edit calls - the model described the change instead of
  making it (the old liar mode)". opencode exits 0 even when a model
  answers in prose, so a non-zero exit is always infrastructure - an
  unreachable provider, a bad model id, a crash - and now produces a
  `FAIL`ed run, an `_INFRA_`-tagged transcript and **no summary row**,
  because a run that never reached the model measured nothing. The console
  now also quotes the transcript's first error event, so an unreachable
  host reads as "Cannot connect to API" instead of "exit 1".
- Add an endpoint preflight to `tests/run-tasks-batch.ps1`: every host the
  batch is about to drive is checked with `/api/tags` before the first run,
  and the batch refuses to start against one that is not answering. Covers
  `$env:OPENCODE_SMALL_MODEL`'s host too, which matters because
  `profiles/dev-node3.sh` points the small model at `ollama-server` - down
  since 2026-09-16.
- Correct the record on node3's `qwen3:8b` "liar mode", and **revert** the
  `limit.context` 16384 -> 32768 bump in `opencode/global/opencode.jsonc`
  that was made on the strength of it. All six node3 task-veracity
  transcripts are 307 bytes holding exactly one event: an `APIError`,
  "Cannot connect to API", against `http://NODE3_IP:11434/v1/chat/completions`.
  No request ever reached Ollama, so those runs are not evidence about
  context budget, tool-calling or this model in any direction - and the
  `kane-02` subset is not the stale `setup` step either, since the same
  signature appears on `kane-01` and `lfc-01`, which never had that step.
  Node3's liar-mode denominator is **0, not 6**; it has no capability data
  yet. The preamble arithmetic remains unresolved (~12,288 tokens of input
  budget at 16384 vs a measured 14,364-token preamble), so measure what
  node3 actually serves before setting this number again - see
  `docs/roadmap.md`'s corrected entry for the order to do it in.
- Raise `ollama-desktop`'s `qwen3:14b` `limit.output` from 4096 to 8192.
  At 4096 the seat exhausted its output budget inside its own reasoning
  block on 8 of 16 task-veracity runs (`step_finish` reason `"length"`,
  usage output exactly 4096, ~25k of the context window still unused), and
  on `kane-01` it hit the cap before any edit call on 7 of 9 runs - leaving
  the seat with almost no gradable data and invalidating every 14b-vs-8b
  comparison drawn from it. 8192 is the reasoner budget that file's own
  rules already prescribe; the prompt window stays at 24,576.
- Add `.claude/hooks/session-start.sh` (`SessionStart` hook, registered in
  `.claude/settings.json`): installs `pwsh` in remote/Claude-Code-web
  sessions, gated on `$CLAUDE_CODE_REMOTE` so it never touches a local
  session that already has real Windows PowerShell. Idempotent (no-ops if
  `pwsh` is already on `PATH`). Prompted by the `kane-02` bug below - AGENTS.md's
  own `ParseFile` syntax-check convention had no PowerShell to actually run
  against in a remote session, only a bracket-balance approximation.
  Installs the official Linux binary tarball (x64/arm64) to
  `/opt/microsoft/powershell/7`, symlinked to `/usr/local/bin/pwsh`. Verified:
  ran the hook directly (`CLAUDE_CODE_REMOTE=true .claude/hooks/session-start.sh`)
  from a clean state, confirmed `pwsh --version` afterward and confirmed
  `tests/run-tasks-batch.ps1` and `tests/test-tasks.ps1` both parse clean.
- Fix `kane-02-multiword-creature-type`'s manifest entry: it shipped with a
  `setup` step (build `@mtg/rules`) copied from `kane-01`'s entry without
  re-checking it against `kane-02`'s own pinned commit - `packages/rules`
  doesn't exist yet at that point in KaneEnabler's history (`git ls-tree`
  confirms only `packages/config` does), and `signals.ts` has no `@mtg/rules`
  import there at all. The original verification pass missed this because it
  built `@mtg/rules` while still on `main` (current HEAD) *before* creating
  the task's bench branch - the stale `packages/rules/dist/` build output
  was untracked and survived the branch switch, so the sandbox test passed
  even though a real `git worktree add` (no such leftover) cannot resolve
  it. Surfaced 2026-09-21 while investigating three node3 runs of this task
  that failed identically - those runs turned out to have died at the
  `opencode run` API call (node3 unreachable), not here, since a failed
  setup step returns before any summary row is appended and all three
  appended one. Reading them is what exposed this. Removed the `setup` block; re-verified in a genuinely
  fresh worktree (28/28, no setup needed) and re-audited every other new
  task's import requirements directly against git history (`git show
  <commit>:<path>` - no working-tree checkout, so immune to the same
  mistake) - `kane-03`/`kane-04`/`lfc-02` correctly have no setup step,
  `asohav-01`/`asohav-02` correctly do.
- Add `tests/run-tasks-batch.ps1`: wraps `test-tasks.ps1` for day-to-day use.
  Ensures every task's local `bench/*` branch exists (idempotent, reads repo
  paths from the manifest, commit hashes match `docs/roadmap.md`'s task-set-
  expansion table), then interactively prompts for which task(s), which
  model(s), and how many repeats of each, and runs one `test-tasks.ps1`
  invocation per (task, model, rep) combination. `-SetupOnly`/`-SkipSetup`
  split the two phases. Sequential by design, not parallel — the worktree-
  keyed-by-task-id constraint means true concurrency still needs two
  separate terminals running non-overlapping task IDs directly.
- Task-veracity benchmark: strategy pivot from depth to breadth, since the
  actual goal is general capability, not just `kane-01`/`lfc-01`. Cap N at
  **10 per model/task cell** (was heading toward 30-50), added GitHub read
  access + shallow clones for `mkane848/kaneenabler`, `asohavcompanionapp`
  and `lfc-bot`, mined each repo's commit history for real merged bug-fix
  commits, and added **6 new tasks** to `tests/tasks/manifest.json` —
  `kane-02-multiword-creature-type`, `kane-03-saga-chapter-triggers`,
  `kane-04-singleton-up-to-n`, `asohav-01-library-write-reporting`,
  `asohav-02-changelog-uuid-id`, `lfc-02-scryfall-headers` — bringing the
  set to 8, with 16 as the target. Every task independently verified
  (baseline green at the parent commit, `failsOnOld` confirmed red) before
  being added; two candidates found and dropped for not isolating cleanly
  to a 2-file scope. Full reasoning, the verification table, the dropped
  candidates, and the `MANAPOOL_API_KEY` caveat on `lfc-02` in
  `docs/roadmap.md` ("Task-veracity benchmark: task set expansion"). Each
  new task's pre-fix state lives on a new local branch (`bench/*`) that
  must be created in the corresponding local checkout before it can run —
  commands in the same roadmap section.
- Harden `tests/test-tasks.ps1`'s prompt-hash line: it called
  `[Security.Cryptography.SHA256]::HashData(...)` and `[Convert]::ToHexString(...)`,
  both .NET 5+ convenience APIs. Hit a `does not contain a method named 'HashData'`
  failure on desktop (2026-09-21) on the first invocation of a shell session; an
  identical retry succeeded, so the root cause looks like a transient type-resolution
  race rather than a real PS 5.1/PS 7 split — but the script already targets both
  runtimes (AGENTS.md), so swapped to `SHA256.Create()` + `ComputeHash()` +
  `BitConverter.ToString()`, which needs nothing newer than .NET Framework and
  produces the identical uppercase 12-char hex prefix.
- Task-veracity benchmark: 4 more graded runs (2026-09-20 evening, Ollama
  0.34.1, opencode 1.18.31; base `92a8ed0` for `kane-01-background-pair`,
  `4906dc2` for `lfc-01-listing-status-guard`).
  `kane-01-background-pair` on `ollama-node3/qwen3:8b` x2 (21:55, 22:05) —
  both exit 1 with 0 writes, scope FAIL / suite PASS / failsOnOld FAIL.
  `lfc-01-listing-status-guard` on `ollama-desktop/qwen3:14b` x2 — 21:58
  fully landed (2 writes, all four gates PASS), 22:12 scope PASS / suite
  FAIL / failsOnOld PASS (6 writes). Rows appended to
  `tests/results/tasks-summary.tsv`; raw `.json`/`.jsonl` transcripts
  committed verbatim, ungraded per CONTRIBUTING.
- Disable the `~/.claude` skill rider: opencode auto-loaded the Claude Code
  plugin's synced skills (`~/.claude/skills/synced/`, 10 SKILL.md, 167 KB) into
  every request behind `$GLOBAL_SKILL_SOURCES`'s back. Measured on the desktop
  (2026-09-20): OK probe `task.n_tokens` 16,851 → 14,364 and prompt prefill
  113 s → 84 s with `OPENCODE_DISABLE_CLAUDE_CODE_SKILLS=1`. Baked into all
  four live profiles + forwarded by `desktop/scripts/opencode.ps1` + set as a
  User-level env default; `AGENTS.md` Preamble Budget gotcha expanded with the
  measurement and the keep-it-set warning.
- Document the `gh pr create/edit --body` PowerShell trap in `AGENTS.md`
  (Gotchas) and `CONTRIBUTING.md`: inline `--body "..."` eats backticks, so
  write the body to a file, pass `--body-file`, and re-read the rendered body
  with `gh pr view`. Learned the hard way on PR #19/#20, whose bodies had to
  be re-saved after merge.
- Documentation cleanup after the node3 onboarding: every live/parked
  profile count now says 4 / 8 (was 3 / 9 across `README.md`,
  `docs/profiles.md`, `profiles/README.md`); `dev-node3.sh`'s `FUTURE/STUB`
  header, `profiles/parked/README.md`'s "never provisioned" section, and
  `docs/network-topology.md`'s `(future)` labels updated for the live node;
  ROCm remnants corrected to Vulkan (`desktop/README.md` rewritten sections,
  `dev.dockerfile`, `docker-compose.yml`, `sandbox.md`, `troubleshooting.md`,
  `models.ps1`, `config.example.json` — whose stale `OLLAMA_CONTEXT_LENGTH`
  note now describes the per-model bake); `opencode/README.md` counts fixed
  (73 skills with vercel at 44, 4 agents, no `planner.md`) and its provider
  table corrected (no GLM4 on desktop, full desktop seat list);
  `docs/start-here.md` + `CONTRIBUTING.md` expect the measured **100 PASS /
  0 FAIL / 1 WARN / 2 SKIP**, closing the roadmap's pass-count contradiction;
  `dev-workflow-resident.sh`'s VRAM header re-based to the served 32k figures
  (11.97 GB) with its removed-subagent echo fixed; server-block `tool_call`
  comment records the measured node3 `glm4:9b` FAIL. Verified with
  `test-profiles.ps1` (full: 100/0/1/2) and `-Profile dev-node3` (15/0/1/2).
- Refresh `AGENTS.md` for the node3 onboarding and other drift: 4 live
  profiles / 8 parked (was 3 / 9), `origin` remote documented (was "no
  remote configured"), node3 marked onboarded with `qwen3:8b` as the only
  agent seat, desktop context-bake list corrected against `startup.ps1`
  `$contextModels`, catalog↔`opencode.jsonc` gap note rewritten (per-host
  registration + the three LM-Studio imports with no catalog row), and new
  pointers to the `-Reliability` canary, the `test-tasks.ps1` benchmark, and
  the PR/changelog convention. Commits the staged `dev-node3.sh` unpark
  alongside so the live-profile count holds in-tree.
- Third node (RTX 3080 FE) onboarding complete 2026-09-20: `dev-node3.sh`
  unparked, `test-profiles.ps1 -Profile dev-node3` green (15 PASS, 0 FAIL,
  1 WARN, 2 SKIP). The WARN (`install intent (node3) -> missing on host:
  qwen3:14b, gpt-oss:20b`) is a documented false positive — the harness's
  group-expansion for `DEV_NODE3_MODELS` doesn't check the catalog's
  `hosts` column, and neither model was ever intended for this host
  (`gpt-oss:20b` is `hosts=server,desktop` only; `qwen3:14b` isn't
  registered in node3's `opencode.jsonc` block because 14B weights are
  tight on a 10 GB card). Do not install either to silence it. The 2 SKIPs
  are the pre-existing, unrelated Ubuntu server outage. `docs/hardware.md`'s
  `(future)` tag on the third-node row is removed accordingly, and the
  roadmap's north-star progression note updated to record that node3 came
  online ahead of the server (stage 2), inverting the plan's original
  ordering.

- Third node (RTX 3080 FE) onboarding, steps 1-6 done 2026-09-20: Ollama
  installed, LAN bind + firewall confirmed (`0.0.0.0:11434` listening),
  `qwen3:8b`/`glm4:9b`/`nomic-embed-text`/`mxbai-embed-large` pulled,
  `NODE3_IP` reachable from the desktop. Real tool-calling probes run for the
  first time on this host: `qwen3:8b` **PASS** (62.3s, real `write_file`
  call), `glm4:9b` **FAIL** (32.8s, ignored the tool and answered in prose).
  The `glm4:9b` result closes a real gap flagged in the previous entry —
  `opencode/global/opencode.jsonc`'s `ollama-node3` block claimed
  `"tool_call": true` for it with no measurement behind that claim; corrected
  to `false` now that one exists, and it's recorded in AGENTS.md's Gotchas
  alongside the other measured failures. `qwen3:8b` stays the only node3
  agent seat, unchanged from `dev-node3.sh`'s existing default. Also fills in
  `docs/hardware.md`'s previously-unknown node3 RAM figure (32 GB).
- Task-veracity benchmark: 15 more harness runs to bulk up the graded sample
  on the qwen3 seats for both tasks (base `92a8ed0` for
  `kane-01-background-pair`, `4906dc2` for `lfc-01-listing-status-guard`).
  11 new graded rows appended to `tests/results/tasks-summary.tsv`; 4 runs hit
  the harness's 900 s `opencode run` cap and append no row (existing timeout
  design). Results — Task 1, qwen3:14b x4: 0/4 landed (two zero-write
  liar-mode runs, one 1-write run that broke the suite with a re-parse error,
  one 7-write run whose suite failed a legality assertion; the test file went
  unmodified every run, so failsOnOld stayed red). Task 1, qwen3:8b x3:
  0/3 landed (the 30- and 2-write runs edited only `deckValidation.ts` and
  left the test file untouched so the claimed branch is never exercised; the
  35-write run left the suite green but still never touched the test, so
  failsOnOld stayed red). Task 2, qwen3:14b x2: 0/2 landed (both runs the
  same shape — 3 writes, both claimed files in scope, but `listings.test.ts`
  left with a `'} expected'` parse error, suite load/parse FAIL, typecheck
  WARN). Task 2, qwen3:8b x2: 0/2 landed (9- and 30-write runs edited only
  `listings.ts`, leaving the guard test unwritten; suite FAIL, failsOnOld
  FAIL). Cumulative: still 0 successful fixes across both tasks — the
  "test never enters its claimed branch" class now dominates the failures,
  consistent with the existing read of an under-powered sample rather than a
  hard ceiling.
- Plan the third-node (RTX 3080 FE) onboarding now that the hardware exists:
  expand `docs/roadmap.md`'s onboarding checklist into a concrete join →
  probe → put-to-work sequence (CUDA, not Vulkan — no flash-attention
  workaround needed), flag that `glm4:9b`'s `"tool_call": true` entry in
  `opencode/global/opencode.jsonc` doesn't appear in the actual measured
  tool-calling pass/fail list and needs a real probe before it holds an
  agent seat, and note the concrete payoff for the task-veracity benchmark
  (real parallel trial capacity, not just another row in a table). Also
  records Unsloth's installation on that machine as a separate, explicitly
  gated future track (fine-tuning) — gated on there being a genuine
  successful trajectory to train on, which the benchmark doesn't have yet.
  No config or seat changes made; nothing here is live until the node is
  actually onboarded.
- Task-veracity benchmark: external research pass on the combined Task 1 +
  Task 2 result (0/7 graded runs). Confirms the harness's 4-gate design
  (scope/suite/failsOnOld/typecheck) matches SWE-bench's own methodology,
  and that Task 1/2 sidestep a documented SWE-bench contamination critique
  by using private, unpublished bugs. Names the qwen3:14b "liar mode" and
  devstral destructive-rewrite failures as a studied class (reward hacking /
  MIRAGE-Bench's agent-hallucination taxonomy), not one-off flukes.
  **Correction:** published base rates for the *un-tuned* models this fleet
  seats (plain Qwen3-8B ≈ 8% on SWE-bench Verified; Devstral-Small ≈ 17.2%
  pass@1 on SWE-MERA) put 0 successes in 7 trials at roughly 20–55%
  probability by chance alone — so "0/7" should be read as an
  under-powered sample, not confirmed evidence of a hard capability
  ceiling. Adds an unscheduled testing-plan item (hosted/frontier-model
  calibration arm on the existing Task 1/2 prompts) and reorders "Next up"
  to prioritize more repeat trials over a 3rd task shape. See
  `docs/roadmap.md` → "Task-veracity benchmark: external research pass".
- Run Task 2 of the task-veracity benchmark (`lfc-01-listing-status-guard`)
  across all three seats on the real `opencode run` tool loop (base `4906dc2`,
  baseline green 21/21 every run): **0 of 3 landed the fix**, each failing
  structurally and differently. qwen3:14b in liar mode — both `edit` calls
  errored (multi-match `oldString` for `setStatus`'s shared `where(eq(id,id))`;
  guessed literal test anchor), then it ran vitest, saw the untouched green
  suite, and *asserted in prose* that the fix and new tests were done; its first
  run (900 s timeout) was the same loop before the rerun failed fast (167 s).
  qwen3:8b by breaking the build — deleted `const db = getDb();` and wrote
  module-level `await db.select(...)/db.update(...)` into the sync `setStatus`
  (TS2304/TS1308/TS7006), so the file never parses and the suite runs 0 tests.
  devstral:24b by a destructive full-file rewrite hidden behind two harness
  timeouts — at +12 min it replaced the 516-line `listings.test.ts` with 4
  mangled comment lines (`<%/* */%>`), then produced nothing flushed for 7.5 h;
  the `tool_use` events were lost to the force-kill's buffer flush, which is why
  its post-kill transcript shows only a `step_start`. Fix the harness on the way
  (branch `task2`, PR #13): the `setup`-array crash for tasks without a `setup`
  array, and the `Get-FailedTestNames` blind spot that printed an **empty** FAIL
  for broken modules (`Failed Suites N` / `Tests no tests` vs. `Tests N failed` —
  now captured, gated on `Failed Suites N`, with the failing file named).
  Write-up in `docs/roadmap.md` → "Task 2 first graded runs"; evidence
  (per-run `.json` + `.jsonl` transcripts, preserved STALL transcript, destroyed
  test file) in `tests/results/`. No seat/config change made, per the benchmark
  gate (≥3 graded runs across ≥2 tasks satisfied by *something*).
- Add Task 2 to the task-veracity benchmark manifest:
  `lfc-01-listing-status-guard` (lfc-bot), a missing-validation bug —
  `setStatus()` in `src/services/listings.ts` updates a listing's status by
  `id` alone with no guard on its current status, so an already
  fulfilled/deleted/expired listing can be re-fulfilled or re-deleted,
  silently resurrecting it. Deliberately a different bug shape from Task 1's
  eligibility/conditional-logic bug. Found by codebase survey, independently
  verified against the actual source, all three call sites, and existing
  test coverage before being written into the manifest — never taking a
  survey's word for it, same discipline as the rest of this repo's research.
  Fixes the harness to get there: `Ensure-Worktree`'s install step was
  hardcoded to `pnpm install`, which would silently mis-install an
  npm-only repo (no pnpm lockfile); it's now `packageManager`-aware per task
  (defaults to `pnpm`, so kane-01 is unaffected). The task's scoped
  typecheck extends `tsconfig.eslint.json`, not `tsconfig.json` — confirmed
  empirically (`tsc --noEmit --listFiles`) that the latter's inherited
  `exclude: [..., "tests"]` silently drops the test file from an explicit
  `include` even when named directly, which would have made the typecheck
  gate a no-op on exactly the file it needs to check.
- Add the task-veracity benchmark harness (`tests/test-tasks.ps1`) and task
  manifest, seeded with the background-pairing task and its first graded runs
  (qwen3:14b, qwen3:8b x2, devstral:24b — all FAIL on the six mechanical gates).
- Harden the task-veracity benchmark harness before Task 2: raw run
  transcripts are now kept (moved into `tests/results/*.jsonl`, paired by
  filename with the graded JSON) instead of deleted from `%TEMP%` — the same
  round-2 mistake this repo's review-gate work already learned from. Every
  run also records `ollamaVersion`/`opencodeVersion`. Sampling (seed/
  temperature) is explicitly documented as NOT controlled or recorded —
  `opencode run` has no known per-invocation flag for either, unlike
  `docs/review-gate/r3-runner.ps1`'s direct-Ollama-API approach — rather than
  fabricate a reading for a parameter this harness cannot currently pin.
- Cross-check the `devstral:24b` zero-write result from the task-veracity
  benchmark (`kane-01-background-pair`) through VS Code Agent mode, same base
  commit and identical prompt: reproduced - 0 files changed. Confirms the
  failure isn't an OpenCode/raw-Ollama-template artifact.
  (`tests/results/tasks-kane-01-background-pair-devstral-24b-vscode_*.json`)
- Add `CONTRIBUTING.md` and a GitHub pull-request template codifying the repo's
  review-gate verification standard and changelog convention.
- Plan the fleet decision on the review-gate results: third 16 GB node vs.
  partial-offload R1 on node3 vs. `glm4:9b` (see `docs/roadmap.md`).

## [0.1.0] - 2026-09-19

Initial versioned snapshot of the repository. Everything merged as of this
date; no release tags have been cut yet.

### Added

- Hybrid Ubuntu-server / Windows-desktop local-LLM fleet documentation, as a
  public home-lab write-up: hardware notes, per-model VRAM/tool-calling
  benchmarks, and a live BIOS-recovery log.
- Model catalog (`models/catalog.tsv` as single source of truth +
  `models/catalog.sh` bash library), per-host Ollama provider config split one
  per host in `opencode/global/opencode.jsonc`, and server/desktop install and
  sync scripts.
- Per-machine tier profiles and model intent (`profiles/dev-*.sh`), an
  interactive picker, and a startup pipeline that bakes a per-model `num_ctx`
  into managed tags.
- The review-gate research thread: auditor and reviewer role prompts,
  deterministic seam-checker robot, round-1 and round-2 case studies
  (including the PR #82 merge-review findings), the round-2 re-measure and its
  corrections, and the round-3 two-arm experiment (ledger clause vs. control;
  18 raw runs committed with a full manifest).
- Robot negative-control protocol and fixtures proving `seam-checker.ps1`
  discriminates: baseline reproduces RED-MARK, the covered fixture goes
  FIRST-RUN-SAFE, the reflowed fixture stays RED-MARK.
- Tool-calling probe `tests/test-toolcalls.ps1` and the re-measured results on
  Ollama 0.34.1 (5 of 13 models pass).
- A `-Reliability` write-discipline gate in the profile test harness.

### Changed

- Repo placed under git (2026-09-17) and switched to feature-branch pulls.
- README rewritten for public sharing; repo moved under an MIT license with
  docs reorganized.
- VS Code surfaced as a first-class interface alongside OpenCode, with an
  LM Studio / BYOK workflow documented.
- `/plan` prompt shortened; the orphaned planner agent removed.
- Desktop Ollama version pinned via a new pin script, then both desktop and
  server re-pinned to Ollama 0.34.1 after the auto-update (see Fixed).
- `dev-wife.sh` renamed to `dev-node3.sh`; stale wording generalized.
- Server profiles parked; the profile picker made dynamic.

### Fixed

- `/plan` issued a prompt too long for the 16k seat; shortened so it works.
- Round-2 comparison corrected: draw 2 was CAUTION with both deciding seams
  flagged (previously mis-recorded).
- Two tool-call count references missed by the first 0.34.1 re-baseline.
- `OLLAMA_CONTEXT_LENGTH` behaviour on Windows corrected in docs; the
  per-model bake approach remains.

[unreleased]: https://github.com/mkane848/HomeLab/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/mkane848/HomeLab/releases/tag/v0.1.0
