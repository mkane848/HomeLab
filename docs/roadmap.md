# Roadmap

> **The live plan is [plan.md](plan.md)** (since 2026-11-25). This file is the dated log: what was planned,
> tried and decided, oldest lists kept as the record. Its sections and anchors stay where they are, because other docs
> link to them. Add new results here; keep what is next in `plan.md`.

The backlog and result log for the hybrid LLM fleet. Items are TODOs, not commitments.

**Sections other docs cite** (stable anchors; the bulk of this file is a dated log):

| Name | Where |
|---|---|
| After the trial | [After the trial](#after-the-trial) |
| Large-file fix (2026-10-17) | [anchor](#large-file-fix), inside step 4 of "Next up" |
| By opencode version | [By opencode version](#by-opencode-version) |
| Executor standings | [after step 6](#executor-standings-after-step-6-2026-09-29-not-yet-acted-on), [after the N>1 protocol](#executor-standings-after-the-n1-protocol-2026-09-30) |
| Context budget | [Context budget: 32k vs 64k](#context-budget-32k-vs-64k-per-seat-measured-and-trialled-2026-09-27-adopted-for-six-seats-by-merging-the-trial-pr) |
| Context overflow | [Context overflow](#context-overflow-the-qwen359b-template-crash-and-silent-task-loss-2026-10-04) |
| Real-use tasks | [Real-use tasks](#real-use-tasks-the-owners-own-prompts-planned-2026-10-04) |
| Qwen4 comparison closed (2026-12-26) | [Qwen4 comparison](#qwen4-comparison-closed-2026-12-26) |
| Ollama removed (2026-11-21) | [Ollama removed](#ollama-removed-2026-11-21) |
| Task set expansion III (2026-11-23) | [Task set expansion III](#task-set-expansion-iii-13-tasks-from-lfc-bot-and-asohav-2026-11-23) |

## Qwen4 comparison closed (2026-12-26)

The owner keeps `qwen3.6:35b-a3b-coding`. Milestone step 8 (a paired Qwen4 run) was dropped, not completed: each task ran
once. With corrected settings Qwen4 passed `kane-08` and failed `wp-5b`. Method, settings, results and what to try if it is
reopened: [qwen4-comparison.md](qwen4-comparison.md). Whether 30 GB of RAM is enough for long Qwen4 runs was not
measured; the RAM decision stays with [hardware.md](hardware.md).

## Ollama removed (2026-11-21)

The owner's decision: Ollama is removed from the whole fleet, and the desktop runs no models (it is the OpenCode client
and the harness run host; its GPU has unresolved crashes). llama.cpp (`llama-server`, router mode) is the only local
engine, on the server (port 8090, `server/llamacpp/models.ini`, seats in `models/server-seats.tsv`, GGUF files in
`~/models`) and on node3 (`node3/llamacpp/models.ini`, 127.0.0.1:8090 until its LAN firewall rule). Hosted OpenCode Go
stays. This closes "Replacing Ollama" Phase 6 below; Phase 4 (a desktop llama-server) is dropped.
- **Done in the repo:** the weights copied off Ollama's blobs and sha256-checked (PR #255); OpenCode config, profiles,
  desktop scripts and the drift check llama.cpp-only (#257; live profiles `dev-workflow-server-llamacpp` and
  `dev-node3`, parked `dev-go-only`); the server and node3 scripts (#258); the harness; the current docs.
- **Left, in order:**
  1. **Uninstall Ollama on each machine** (server container, image and the `docker_ollama_data` volume; the desktop
     and node3 native installs, their model stores, `OLLAMA_*` User env vars and the desktop's updater firewall rule).
     The owner confirms what is deleted on each machine before anything is; dry run and hash-compare first.
     **The dry runs (2026-11-24; read-only, guard `tests/test-ollama-inventory.ps1`):**
     - **Server:** `server/scripts/ollama-inventory.sh`. It lists the container, image and volume and checks that no
       other container mounts the volume. Its gate is `llamacpp-check.sh --weights-container llamacpp-server --hash`.
     - **Desktop and node3:** `pwsh -NoProfile -File desktop\scripts\ollama-inventory.ps1`. It lists the install,
       store, `OLLAMA_*` variables, startup entries, tasks and firewall rules. Its gate checks every
       `node3/llamacpp/models.ini` file against the seat table's pins, and that none loads from the store.

     Each prints `READY` and the delete commands only when its gate passes, and runs none of them. Pull `main` on
     the server first so `ollama-inventory.sh` is there.

     **Desktop: Ollama uninstalled by the owner (said 2026-11-24).** The uninstaller does not necessarily remove the
     model store, the `OLLAMA_*` User variables or the updater firewall rule. `ollama-inventory.ps1` there lists
     whatever is left, and says "nothing Ollama is left on this machine" when the desktop is done. Left: the server
     and node3.

     **Server: done 2026-12-16.** `docker_ollama_data` deleted with the owner's yes after `ollama-inventory.sh` printed
     READY (158 GB freed); issue #284 closed 2026-12-25. **Desktop:** `M:\ollama` gone (checked 2026-12-11); the
     `OLLAMA_HOST` check and the OpenCode re-stage are still open (#286). **node3:** the app is still installed.
  2. **Redeploy the server** (pull `main`, recreate `llamacpp-server`), together with the engine API-key rollout:
     [engine-api-keys.md](engine-api-keys.md) → "Rollout".
  3. **node3: `git pull`**, then restart its llama-server (`Stop-ScheduledTask HomeLab-llamacpp; Start-ScheduledTask
     HomeLab-llamacpp`) so the router reads the preset's new `model` paths ([node3/README.md](../node3/README.md)).

## Task set expansion III: 13 tasks from lfc-bot and ASoHaV (2026-11-23)

The audit's "More tasks, not more runs" item. A cloud session mined the two repos' commits since 2026-09-26 (147, of which
48 touched source and tests) and verified 20 candidates. The owner picked 13, and they are in `tests/tasks/manifest.json`:
**40 tasks, none of the 13 with a graded row yet.** The method, the candidates not added, what the upstream tests leave
unpinned and the `bench/*` commands are in [task-mining-2026-11-23/](task-mining-2026-11-23/README.md).
- **Checked:** baseline, red and green in fresh worktrees; three repeats and another time zone; the whole package suite
  green with each fix; the real `test-tasks.ps1` with a stand-in (91 runs, every verdict as expected); mutation checks.
- **Not checked here:** a Windows CRLF checkout. That is the owner's `-DryRun` per new task, after `run-tasks-batch.ps1
  -SetupOnly` creates the labels.
- **Report them as their own cohort**, with lfc and ASoHaV apart. Four lfc tasks start with a named `it.fails` repro
  already in the suite (lfc-bot's state-machine audit of 2026-11-20). That makes them easier, and it adds the step of
  flipping the repro.
- **Next mining:** KaneEnabler, once the fixes from its 2026-11-23 state-machine audit land.

## OpenCode 2.0 migration (opened 2026-11-21)

The desktop updated itself to OpenCode v2.3.2 on 2026-11-21. The owner's decision is v2 everywhere, as a new era.
- **Done:** step 1, desktop safety: `--standalone` profile launches and `external_directory: ask`.
- **Blocked until the adapter is ported (step 3):** desktop batch runs.
- **Off:** both plugins, until step 4.
- **The cutover PR (2026-11-24)** moves CI to 2.3.2 (`@opencode/cli`), lists only the 2.x `read-budget` directory and retires
  `compaction-continue`. **Merged as #265 on 2026-11-26**, after the owner upgraded node3 to 2.3.2 (step 5.3).

Plan, breakages and follow-ups: [opencode-2-migration.md](opencode-2-migration.md).

## Open after the 2026-11-09 audit (as of 2026-11-16)

The audit's small fixes are merged (#235 to #238, #242, #243). What is left, in order. The findings, their status and
the smaller items not acted on are in [audit-2026-11-09.md](audit-2026-11-09.md).

**The owner's steps:**
1. **Apply the firewall rule on the server** (`sudo`): [network-topology.md](network-topology.md) → "Limit the model
   ports to named hosts". Until then 8090 and 11434 are open to the whole LAN.
2. **Keep a copy of `WEBUI_SECRET_KEY`** off the server.
3. **Pull `main` on the server**, so the nightly backup includes the chat; check the next `backup.log` has two lines.
4. **`tests\run-window.ps1 -Plan` on the desktop**, once, to see what the new "GPU to itself" gate reads from the real router.
5. **`summarize-rounds.ps1` on a recent private round, with and without `-ExcludeTimeouts`.**
6. **The pilot on real work** (item 3 of the list below), on today's setup, with the KaneEnabler validator holes as one task.

**For an agent, when the owner says:**
- **The design for containerised runs** (owner, 2026-11-11): written alongside the pilot, built after it. A new era.
  **Written 2026-11-24: [container-runs.md](container-runs.md)**, not built. Step 0 is the owner's (Docker on node3).
- **API keys on the model engines**, before any VPN: repo side done 2026-11-17; the rollout is the owner's
  ([engine-api-keys.md](engine-api-keys.md) → "Rollout").
- The rest of the table in [audit-2026-11-09.md](audit-2026-11-09.md) → "Open: work for an agent".

## Next up (2026-11-07)

The short list as it stands. The older lists below are kept as the record of how the work got here.

1. **A planner-free run, with the owner's edit of a local done list.** Local lists for `real-01` to `real-03`, edited and confirmed by the
   owner, then local tests and a local executor. It answers how much of Opus's bar a couple of minutes of attention recovers.
   Needs the owner. (`docs/planner-tests-experiment.md` -> "Not tested yet", and its audit.)
2. **Check each planner set before use:** it must load, the runner must find it, and it must fail on the base, with one retry. It catches
   sets that do not load and runs with no set; too-strict tests still need review. **Built 2026-11-27, not yet run live**
   ([planner-tests-experiment.md](planner-tests-experiment.md) → "Checking a set before use").
3. **A pilot on real work:** 3 to 5 tasks in the owner's own words, delivered as branches, each with the owner's verdict (`tests/new-real-task.ps1`,
   `tests/deliver-attempt.ps1`, `tests/record-verdict.ps1`). This is what can show the Gate's false-positive rate is under 10%.
   **One of the tasks is "Close the KaneEnabler validator holes"** (owner, 2026-11-11): item 1 of the 2026-09-23 list below, which
   fell out of the later lists without a note (found by the 2026-11-09 audit) and is still unchecked under "Hardening".
   **Order (owner, 2026-11-11):** the audit's small fixes first, then this pilot on today's setup, then containerised runs, which
   start a new era.
- **Parked, the owner's call:** server hardware (deferred until testing is done; `docs/hardware.md`), the Qwen Code probes, OpenCode Go, the ratings of
  `large-f1` and `large-f2`, the choice of a larger Stage 2 project.
- **Outside this list, at the owner's choice:** the household assistant ([household-assistant.md](household-assistant.md)), phases 1 and 2
  running on the server since 2026-11-08. Its chat shares the server's GPU with the coding seat, so it stays off during a test window.

## Next up (ordered, as of 2026-10-13): the engine trial, then the run host

The rest of this file is the full backlog by theme. This is the short list of what to pick up next.

**Owner, 2026-10-13: a review of what 2026-10-10..13 measured, before any further move.** Decided that day:
- **Server-side work first, few moving parts at once.** The llama.cpp trial's GPU window (step 4) is next. node3
  run-host work (step 5) waits until the trial's results are recorded.
- **The daily default is the server.** `desktop/scripts/opencode.ps1` launched `dev-workflow-server` unless told
  otherwise (since 2026-10-22: `dev-workflow-server-llamacpp`); `dev-workflow-quality` (the same seat on the desktop) is the fallback when the server is down or in a
  trial window.
- **The desktop's role as a model host is decided after Gate G1** ([llamacpp-trial.md](llamacpp-trial.md)), and
  "Replacing Ollama"'s Phase 4 (the desktop's Vulkan port) waits with it.
- **`qwen3.5:9b` is retired as an executor** (step 7), and the rest of the open work is queued, in order, under "After the
  trial" (below step 6).

**Owner, 2026-10-10 (done; kept for the record): getting the server back is the top priority, and it becomes where things run from.** That
means more test runs, more time on the "real" configuration, and real tasks the owner drives. The owner is
attempting the hardware fix the weekend of 2026-10-10/11. Also decided that day: no Qwen Code trial. The client and
engine research stays on file (below, "Alternatives to OpenCode" and "Replacing Ollama").

**Where things stand (2026-10-13).**
- **The server is the executor host and the daily default.** Same weights as the desktop (`sha256` checked per
  seat), Ollama 0.34.3 with the desktop's settings, a GPU-placement check in every run (step 2).
- **Replicated, the work packages are about four in five, not "solved".** Under stop classifier 2 on the server,
  four reps of the 15 real tasks scored 12, 12, 11 and 11 (46 of 60); the work packages alone 39 of 48 (81%), about
  9.75 of 12 a rep (step 3, rounds 2 and 3). The "11 of 12" of 2026-10-10 was one nudged round on the desktop, with
  `wp-5b` timing out, and replication did not hold it. The per-rep spread, ±1, is the noise floor of any one-round
  comparison. **14 of the 15 tasks passed at least once in four reps;** only `wp-5b` never did.
- **The failures left, by frequency:**
  1. **Lost briefs.** Ollama's silent front-drop hit 13 of the 60 runs, often on the very first request (`wp-5b`'s is
     about 78,700 tokens against 65,536). The lost-task nudge repairs it after the fact. Step 4 is the test of
     ending it at the source.
  2. **Verified, one case short** (`wp-5b`, `wp-7a`). The model runs the tests, typecheck and lint, reports green,
     and misses a behaviour only the hidden tests pin. No nudge reaches this.
  3. **Early stops.** Classifier 2's `pending` kind fired in none of the 60 runs; classifier 3's `question` kind
     (2026-10-13) targets nine endings that were never nudged, and is unmeasured.
- **Speed is measured, not argued.** `qwen3.6` on the server: prefill 2.2 to 3.4 times the desktop's and decode
  about twice (`tests/results/bench-speed.tsv`); a dense 8B model on the desktop's Vulkan loses most of its prefill
  with depth (17 to 34 times slower than the server). node3's `qwen3:8b`, after its settings fix, decodes 101 / 74 /
  58 tok/s at 3k / 16k / 30k (`tests/results/README.md`).
- **The server's CPU is the bottleneck of the MoE spill.** Four busy threads beside `qwen3.6` cost about 60% of its
  decode (step 5), so the harness's tools never run there: the desktop runs them today, node3 after step 5.
- **The harness is ready for another client.** Its OpenCode-specific code sits behind one adapter.

1. ~~**The server POSTs** (owner, hardware).~~ **Done 2026-10-11** on a replacement board (MAG B550 Tomahawk
   MAX WiFi); the original board had failed ([server-recovery-cpu-led.md](server-recovery-cpu-led.md)).
2. ~~**Day-one bring-up.**~~ **Done 2026-10-12** (result after the list). It extended "Post-server-upgrade validation" below.
   - **Hardware and runtime:** `nvidia-smi`, Docker with the NVIDIA container toolkit
     ([troubleshooting.md](troubleshooting.md)), `./server/scripts/status.sh`. *2026-10-11: `nvidia-smi`, the
     toolkit and the old `ollama-server` container (0.33.3) all work; `status.sh` not yet run. The root volume
     has 34 GB free of a 930 GB drive, so extend it before pulling the seats.*
   - **Align its Ollama with the desktop's measured setup before any measurement.** Today
     `server/docker/docker-compose.yml` differs in five ways:

     | setting | server today | desktop (measured) |
     |---|---|---|
     | Ollama version | 0.34.1 | 0.34.3 |
     | flash attention, KV cache | off, f16 | on, `q8_0` |
     | `OLLAMA_CONTEXT_LENGTH` | 16384 | per-model bakes, 65536 for `qwen3.6` and `qwen3.5:9b` |
     | `OLLAMA_NUM_PARALLEL` | 4 | 1 (four KV slots of a 64k 35B seat don't fit) |
     | keep-alive | 5 min | 4 h |

     Bake `num_ctx` under the same tags as the desktop. `install-model.sh --ctx` makes `<tag>-Nk` names instead,
     and one `run-tasks-models.tsv` row should cover both hosts.
   - **OpenCode:** the `ollama-server` provider in `opencode/global/opencode.jsonc` lists only the old 16k models.
     Add the current seats with the desktop's limits.
   - **Probe tool calling.** The server has never run `tests/test-toolcalls.ps1`. Probe it there, add the PASS
     rows to `tests/run-tasks-models.tsv` with host `server`, and seat nothing until then.
   - **Profile:** bring `dev-workflow-server` back from `profiles/parked/` and run
     `test-profiles.ps1 -Profile dev-workflow-server`.
   - **Document SSH access** (target-setup's open gap).

   **Result, 2026-10-12.** Every sub-bullet above is done; their wording is left as written.
   - **Volume:** the owner extended the root LV from 98 GB to 914 GB (`sudo` on the server asks for a password, so
     privileged steps stay with the owner).
   - **Ollama:** `docker-compose.yml` now pins 0.34.3 with flash attention, `q8_0` KV cache, `NUM_PARALLEL=1`,
     `MAX_LOADED_MODELS=2`, keep-alive 4 h. The live container had been an unmanaged `ollama/ollama:latest` (0.33.3)
     from a Sep 9 non-git copy at `~/dev-docs`; it is now managed from `~/HomeLab`, same compose project and volume,
     so the four old models survived. The newest tag is 0.40.x; both hosts stay on 0.34.3 until they are moved together.
   - **Seats:** `models/server-seats.tsv` lists them and `server/scripts/bake-models.sh` (new) pulls, bakes
     `qwen3.6:35b-a3b-coding` 65536, `qwen3:8b` 32768, `qwen2.5-coder:3b` 16384 and the CPU-pinned
     `qwen2.5-coder-3b-cpu` under the desktop's tags, reads `num_ctx` back and checks each weights blob against the
     desktop's recorded `sha256` (all four match). The list and script come from the owner's 2026-10-10 offline WIP
     (`feat/server-bringup-config`), run for the first time here; candidate seats from it are commented out until probed. Along the way:
     `install-model.sh --ctx` never created its derived model (a heredoc into `docker exec` without `-i`); fixed.
     Checked against the live desktop (`ollama show --modelfile`): the server's `qwen3.6:35b-a3b-coding`,
     `qwen3:8b` and `qwen2.5-coder:3b` have the same weights blobs (`sha256:d372de8e…`, `a3de86cd…`, `4a188102…`),
     so results from the two hosts are the same model, differing in engine backend (CUDA vs Vulkan) only.
   - **Probe, Ollama 0.34.3** (`tests/results/toolcalls-summary.tsv`, host `server`): `qwen3:8b` PASS (60.3 s) and
     `qwen3.6` PASS (68 s), both including a cold load; `qwen2.5-coder-3b-cpu` FAIL, as expected for the no-tools
     titles model. Both PASSes are rows for host `server` in `tests/run-tasks-models.tsv`.
   - **End to end:** `opencode run` against `ollama-server/qwen3.6:35b-a3b-coding` made exactly 1 write call and wrote
     the right file (31 s). Run in a directory that is not a git repo, the same seat wrote to `%TEMP%\opencode`
     instead of the working directory (OpenCode roots a non-repo at `/`): test ad hoc in a `git init` directory.
   - **Harness:** `test-profiles.ps1 -Profile dev-workflow-server` 17 PASS (18 with `-Reliability`: "exactly 1 write
     tool call; file correct"); all five live profiles 116 PASS, 0 FAIL, 0 WARN, 2 SKIP (node3 unreachable). `status.sh` runs clean.
     `opencode/global/opencode.jsonc` `ollama-server` lists the new seats with the desktop's limits.
   - **Watch:** with `qwen3.6` loaded the GPU has 782 MiB free of 16,376, and Ollama logs "GPU discovery watchdog
     timed out" on every model load (the load still uses CUDA).
   - **Found 2026-10-12, same day: the container lost the GPU.** A systemd reload at 11:12Z (`apt-daily`) took the
     container's device access (`Failed to initialize NVML: Unknown Error` inside, host `nvidia-smi` fine) and the
     next `qwen3.6` load went to the CPU: 38 GB, 100% CPU. The first launch of step 3's nudged round ran 31 minutes
     like that before it was noticed. It was stopped; it wrote no rows. Fixed by recreating the container (back to
     22.68 GB, 60% on the GPU, 645 tok/s prefill, 66.8 tok/s decode). The compose file now lists the GPU devices
     explicitly and its healthcheck checks the GPU from inside; `status.sh` prints each model's GPU share. **Tested
     once:** `sudo systemctl daemon-reload` at 13:48:16Z, mid-batch; the container kept the GPU, stayed healthy, and
     `qwen3.6` kept its 60% share. Repeat it after any Docker, driver or toolkit upgrade. The harness now checks
     placement itself (below, "GPU-placement check"); the first nudged round on this host ran with a watchdog on both
     checks before it existed.
     `docs/troubleshooting.md` → "Container lost the GPU".
3. ~~**Measure the server as the executor host, driven from the desktop.**~~ **Done 2026-10-12/13** (rounds 1 to 3
   below; the one open item, the node3 control run, moved to "After the trial"). No harness change is needed: it already
   drives a remote Ollama, and its truncation check records "not checked" for a remote host.
   - Measure `qwen3.6`'s placement on 16 GB of CUDA plus 32 GB of RAM, and its speed against the desktop. The
     3700X is the fleet's weakest CPU, and a MoE's spill runs on it.
   - **First numbers (2026-10-12, single stream, one prompt each: not a benchmark and not yet compared with the
     desktop).** Placement at 64k: 22.68 GB in total, 13.59 GB (60%) on the GPU, 19 of 42 layers overflowing, with
     the CPU 3b co-resident at 0 VRAM. Prefill 646 tok/s on a 3,325-token prompt; decode about 63 tok/s (two
     300-token runs). The desktop's placement was 21.13 GB total, 12.51 GB on the GPU (`dev-workflow-quality.sh`).
   - **Speed at depth, server (`tests/bench-speed.ps1`, 2026-10-12, one rep, Ollama 0.34.3, `qwen3.6` at 64k).** Prefill
     688 / 692 / 674 tok/s at 3k / 30k / 60k prompt tokens; decode 73.1 / 65.0 / 60.6 tok/s; 22.68 GB with 13.59 GB (60%)
     in VRAM throughout. Rows in `tests/results/bench-speed.tsv`; they agree with the single-prompt figures above
     (646 / ~67). **The desktop's matching rows are the missing half**, and the comparison has to be at the same sizes:
     decode falls with depth on both.
   - ~~**One nudged round of the 15 real tasks on the server's `qwen3.6`.**~~ **Done 2026-10-12** (result below). A new
     era (host). It replaces the second nudged round on the desktop.

   **Result: the nudged round on the server, 2026-10-12.** One run per task with `-NudgeOnStop`, so every row is
   assisted. Ollama 0.34.3, OpenCode 1.18.34, `num_ctx` 65536. Rows and transcripts stay private; only ids and
   verdicts are here.
   - **Valid.** 15 of 15 graded, with no `_INFRA_`, `_TIMEOUT_` or `_TRUNCATED_` run. The GPU held the whole batch:
     the container (recreated 13:31Z) had 0 restarts, came through the one `daemon-reload` at 13:48Z, still lists the
     GPU, and `qwen3.6` was 59% on it after the last run.
   - **10 of 15 passed.** Work packages 8 of 12: `wp-0a`, `wp-1a`, `wp-2b`, `wp-3a`, `wp-3b`, `wp-4a`, `wp-6a`, `wp-9a`
     passed; `wp-5a`, `wp-5b`, `wp-6f`, `wp-7a` failed. Real tasks 2 of 3 (`real-02` fails, as it did in both of the
     desktop's nudged rounds). Each of the five failures missed exactly one hidden test, and the repo's own suite was
     green in all fifteen.
   - **Against the desktop's round.** Its "11 of 12" was 11 passes and `wp-5b` timing out at 45 minutes (no row).
     On the 11 work packages both hosts graded it is 8 of 11 on the server against 11 of 11. One run per task can't
     separate those: Fisher exact, two-sided, p ≈ 0.21. `wp-5b`: the server graded it (39 minutes, five compactions,
     one test short); the desktop timed out. Real tasks: 2 of 3 on both.
   - **Speed.** 131 minutes for the 15. On the 14 tasks both hosts ran, 92 minutes against the desktop's 201 (2.2x;
     per task from 0.9x, `wp-7a`, to 4.0x, `wp-3a`). Not all of that is the engine: two of the misses are runs that
     stopped early (below).
   - **Why the four work packages missed, two ways.**
     - **Stopped with work undone (`wp-5a`, `wp-6f`).** Both made no `bash` call, so they never ran a test. `wp-5a`
       edited one file and ended saying the verify commands were still running (it had run none); `wp-6f` ended
       saying the server route and tests were still to do. Each got one stop nudge of the two allowed, then
       ended on a sentence `Get-StopKind` doesn't read as a stop with work left: it reads only the last sentence for
       "I'll…", "let me…" or a trailing colon, and these ended on "Still need to…" and "Please let me know when…".
       (`wp-5a`'s one nudge went on its lost brief.) The desktop passed both tasks every time it ran them in the
       nudged and stop-nudge rounds. **Fixed the same day (classifier 2; round 2, below, ran under it).** `Get-StopKind`
       has a fourth kind, `pending`, that reads the last two sentences for "still need to", "yet to", "I'll wait",
       "waiting for/on", "still running" and "let me know when/once". A scan of all 607 transcripts held (public and
       private) changes exactly three endings, `wp-5a`, `wp-6f` and `wp-3b`, and leaves the other 604 as they were.
       `wp-3b` also stopped mid-list ("I still need to: …, run verification… Shall I complete those remaining
       steps?"; 5 edits, no test run) and passed only because its hidden tests exercise production code. So 3 of the 15
       server runs ended with work undone, and the old classifier read none of them. Rows nudged from now on carry
       `stopNudges.classifier` 2 (absent = 1): a new assisted era, and the server round above is its baseline.
     - **Verified, one case short (`wp-7a`, `wp-5b`).** Both ran tests, typecheck and lint, reported them green and
       closed with "complete", and missed one behaviour the visible tests don't pin. The nudge can't reach these.
   - **Lost briefs: 3 of 15.** `wp-2b`, `wp-4a` and `wp-5a` each had a front-drop followed by the model asking what
     its task was; the lost-task nudge re-sent the brief in all three, and two of the three passed.
   - **Repeated writes were not loops.** `wp-4a` made 23 write/edit calls (21 on one file) between 14 test, typecheck
     and lint runs: it had written 3-space indentation into a 2-space file and broke a doc comment, then fixed both and
     passed. `wp-7a` (15) and `wp-5b` (13) were edit-and-test iterations the same way.
   - **GPU-placement check (2026-10-12, in the harness).** After each run that exited 0 against an Ollama provider,
     `test-tasks.ps1` asks the host's `/api/ps` where the seat sits (`Get-OllamaGpuPlacement`). Loaded with `size_vram` 0
     is exit -5: a `_CPUONLY_` transcript, no row, and `run-tasks-batch.ps1` stops queueing runs on that host (the other
     hosts of the batch carry on) rather than run on one that will stay that way. Graded runs record `gpuPlacement`. It replaces the watchdog script the first round
     ran under; it can't catch a host that is CPU-only before the first run until that run has been spent. Guard:
     `tests/test-gpu-placement.ps1`.
   - **Round 2: classifier 2, two reps (2026-10-12, 30 runs, run host the desktop, about 5 h).** 24 of 30 pass the
     hidden tests: 12 of 15 in each rep (work packages 11 and 10 of 12, real tasks 1 and 2 of 3), against round 1's 10 of
     15 under classifier 1. No `_INFRA_`, `_TIMEOUT_`, `_TRUNCATED_` or `_CPUONLY_` row; `gpuPlacement` is `gpu` on all 30;
     every row records `runHost`. Results in `HomeLab-private/results/nudged-server-2` (assisted).
     - **Stable passes: 11 of 15 tasks** (both reps), `wp-5a`, `wp-6f` and `wp-3b` among them. **`pending` cannot take the
       credit:** it fired in none of the 30 runs. The 19 nudges (14 runs) were 13 empty, 4 ask and 2 announce, so those
       three tasks passing is as likely variance as the classifier.
     - **Stable misses (2):** `wp-5b`, which ran tests, typecheck and lint, reported them green and missed hidden
       behaviour in both reps (one test, then nine); and `real-02`, narrowly (2 and 1 of 111 hidden tests).
       **Unstable (2):** `wp-7a` passed once and missed once (1 of 3 with round 1) and `real-01` passed once and missed
       once. One suite stayed red with acceptance passing (`wp-5a` rep 1).
     - **Lost briefs:** 9 runs took a front-drop, 7 asked what the task was. On the first request: `wp-2b` (both reps),
       `wp-4a`, `wp-5b` (both reps, about 78,700 tokens against 65,536) and `wp-7a` rep 2; later: `wp-5a` rep 2 (step 2),
       `wp-7a` rep 1 (step 3) and `wp-6f` (step 17). The nudge re-sent the brief every time; `wp-5b` still missed.
     - **Time:** 9.9 minutes a run on average, 5.0 hours in all; the slowest `wp-5b` rep 2 (41 min) and `wp-7a` rep 2
       (39 min).
     - **A hazard the rows exposed.** Task worktrees sit inside the checkout (`<checkout>/tests/.worktrees/<id>`), so the
       checkout's own `AGENTS.md` is one directory up from the model's working directory. In rep 1, `real-01` edited that
       file instead of the task's (`outsideWrites` recorded it; the checkout was restored afterwards) and `real-02` spent
       its steps reading it. Neither happened in round 1, nor in rep 2 of `real-01`, so the layout is a suspect, not a
       finding. If it repeats, add an option to put task worktrees outside the checkout; until then a round records the
       checkout path it ran from.
   - **Round 3: the same again, two more reps (2026-10-12 22:37 to 2026-10-13 02:45, 30 runs, 3.9 h).** 22 of 30 pass
     (11 of 15 in each rep); no `_INFRA_`, `_TIMEOUT_`, `_TRUNCATED_` or `_CPUONLY_` row, `gpuPlacement` `gpu` on all 30,
     no write outside a worktree, run host the desktop. **Rounds 2 and 3 together: 46 of 60.** Per task over the four
     reps: 4 of 4 for eight tasks (`wp-0a`, `wp-1a`, `wp-2b`, `wp-3a`, `wp-3b`, `wp-6a`, `wp-9a`, `real-03`); 3 of 4 for
     `wp-4a`, `wp-5a` and `wp-6f`; 2 of 4 for `wp-7a` and `real-01`; 1 of 4 for `real-02`; 0 of 4 for `wp-5b`, which
     missed the same hidden test in three of those four runs.
     The per-rep scores, 12, 12, 11, 11 of 15, are the noise floor for any one-round comparison. `pending` again fired
     in no run (14 nudges in 11 runs: 8 empty, 3 ask, 3 announce). 4 runs took a front-drop (`wp-2b` both reps,
     `wp-4a`, `wp-5b`).
     - **Two endings no nudge reached, both with zero edits and both failures.** `wp-5a` rep 1 ended "Since you didn't
       include a task beyond the boilerplate, I can't carry on — what would you like me to work on next?" and `wp-7a`
       rep 2 "Git shows zero changes… Want me to go ahead and implement all the stubs?". Over all 647 transcripts held
       (public and private): a phrase fix for the first ("you didn't include/give/provide a task", "there is no task")
       changes exactly that one ending and no other. A broader rule, "the last step is prose only, ends in a question
       and no write or edit call has been made", finds 16 endings, 15 of which failed; the classifier already nudges 7
       of them (the `ask` kind) and 9 got nothing, these two included. The same ending after real edits is mixed (17:
       9 pass, 8 fail), so the rule would leave them alone. Both are stop classifier 3, a new assisted era. **Adopted
       by the owner on 2026-10-13** (default of `test-tasks.ps1` and `run-tasks-batch.ps1`; `-StopClassifier 2` reproduces the
       old one, and the llama.cpp trial pins it). No round has run under it yet, so its effect on pass rates is unmeasured.
   - **Moved to "After the trial" (2026-10-13).** A control run with the model on the server and the tools on node3
     (the contention test is done, step 5); the harness's `Resolve-TaskBase` still needs a per-host repo root for it.
4. **Engine trial on the server: Phase 1 done 2026-10-16, Gate G1 go.** llama.cpp's CUDA server (`--n-cpu-moe`) beside Ollama,
   on the same GGUF. Measure speed, and whether turning the front-drop into an explicit error ends the lost briefs
   (below, "Replacing Ollama"). It runs after step 3, so there's a baseline. **The premise still holds:** lost
   briefs are the commonest failure in the replicated rounds. **During the window daily use goes to
   `opencode quality`** (the desktop seat): the trial stops the server's Ollama seat, and daily traffic on the server
   would also skew its speed figures and rounds.
   - **Approved 2026-10-12 (owner): Phases 0 and 1 only** of the Ollama replacement; each later phase needs its own
     go after a gate. Protocol, runbook and Gate G1 are pre-registered in [llamacpp-trial.md](llamacpp-trial.md).
   - **Phase 0 (repo only) is done and on `main`** (PRs #115 and #116, 2026-10-12): `server/docker/docker-compose.llamacpp.yml`,
     `server/llamacpp/models.ini`, `server/scripts/llamacpp-check.sh`, `tests/probe-overflow.ps1`, and `-Engine llamacpp`
     on `tests/test-toolcalls.ps1` and `tests/bench-speed.ps1`, each with a guard. None of it has run against a real
     server: the session that wrote it could not reach one, and the guards ran on PowerShell 7.4.6 on Linux and, since 2026-10-12, on the desktop (Windows, PowerShell 7.4.20).
   - **Phase 1: done 2026-10-13 to 16, Gate G1 go** ([llamacpp-trial.md](llamacpp-trial.md) → "Results"). Every row
     passes:
     - **Overflow mechanism.** An over-long request is an explicit HTTP 400 that OpenCode recovers from, with zero
       silent lost briefs (Ollama: 3 of 15). 74 overflows were recovered. 4 lost-brief runs looped to the cap
       re-reading files larger than the window; the owner reads them as "loud, not silent".
     - **Speed.** With Ollama's own MTP copied, prefill is 106–109% and decode 112–118% of Ollama's, with 1,477 MiB of
       VRAM free against 782.
     - **Tool probe:** PASS for both seats.
     - **Soak:** 144 of 144 cycles clean, through a real `daemon-reload`.
     - **Round:** 11 of 15, level with Ollama's 11, 12, 11, 11, in about two thirds of the time.

     Ollama 0.34.3, 0.40.3 and 0.40.4 all still cut silently. The window is closed and the server's Ollama is back as
     the default. **Phase 2 approved 2026-10-16 (owner)**, as outlined in "Replacing Ollama" below, with three decisions:
     - placement on a llama.cpp host is read with `nvidia-smi --query-compute-apps` over ssh (no HTTP wrapper);
     - the client-side fix for files bigger than the window (`kane-08`'s loop) is its own item after Phase 2;
     - Phase 2 goes before the "After the trial" list.

     **Phase 2 done 2026-10-16:** PRs #128 to #130, then a live window on the server (the twin profile's round trip,
     one graded task per engine through the real harness, the batch probing both llama.cpp seats; `docs/llamacpp-trial.md`
     → "Phase 2 live window"). The window found one defect, the ssh placement check missing a seat whose router id is
     rewritten, fixed in the PR that records it. Phases 3–6 each still need their own go; next is the large-file fix.

     <a id="large-file-fix"></a>**Large-file fix (2026-10-17), measured 2026-10-17/18.** `opencode/plugins/read-budget.js`
     (`tests/test-read-budget.ps1`, 99 checks): each `read` is clamped to `min(51200, window * 0.08 * 3.3)` chars by
     lowering its own `limit` (about 17,300 chars at 64k, 8,650 at 32k, no clamp at 200k), a clamped result ends in a
     one-line hint to grep and read just those lines, and a file that has used `window * 0.25 * 3.3` chars since the
     last compaction is read 100 lines at a time ([SWE-agent](https://arxiv.org/html/2405.15793v3), Table 3); the
     counters reset at each compaction. The template also sets `tool_output.max_bytes` 16384 for shell output. In the
     real opencode a scripted model that reads a 130 KB file whole gets 17,486 chars back at 64k. Run JSONs record
     `readBudget`. **Measured** in a server window on llama.cpp under step 7's settings (assisted; `docs/llamacpp-trial.md`
     → "Read-budget window"):
     - **The loop is gone.** `kane-08` passed 2 of 3 (step 7: 0 of 3, every run a timeout with 16 to 19 overflows) and
       `wp-4a` passed 3 of 3 (2 of 3), with 0 overflows in all six runs.
     - **Three rounds scored 14, 14 and 13 of 15** on every gate, 41 of 45 (step 7's llama.cpp round: 11; Ollama: 11,
       12, 11, 11). `wp-5b` failed all three, as in every earlier round, and `real-02` failed one. `kane-08` passed 3 of
       5. No run overflowed, 53 runs in all.
     - **Only the cap acted.** The per-file budget never fired, and the 16 KB shell cap was never reached, the longest
       shell output being 9,930 chars.
     - **How far it goes:** the runs are assisted. "The loop is gone" is settled, and "the round is at least as good"
       is too.
     - **The plugin-off control (2026-10-19/20, `HOMELAB_READ_MAX_CHARS=off`, four reps each arm; `docs/llamacpp-trial.md`
       → "Plugin-off control"):**
       - The round made 54 of 60 with the plugin on and 50 of 60 off.
       - Without the plugin, 15 of 60 runs overflowed (146 explicit refusals), against 0 in 73 plugin-on runs.
       - The whole gap is `wp-4a` (4 of 4 on, 2 of 4 off) and `real-02` (2 of 4, 0 of 4; never an overflow, so possibly
         noise).
       - `kane-08` with the plugin is 6 of 10.
     - **On Ollama with the plugin (2026-10-20/21, four reps; `docs/llamacpp-trial.md` → "Ollama with the plugin"):**
       47 of 60 (12, 12, 11, 12), against 45 before the plugin and llama.cpp's 54 with it. No front-drops in 60 runs
       (13 of 60 before). The five tasks that differ all favour llama.cpp, none by more than two runs in four and none
       through an overflow: suggestive, not settled.
5. **Fit the work to each machine (owner, 2026-10-12: no machine's potential wasted).** This replaces "make the
   server where things run", which would have put every test run on the weakest CPU. **Its remaining work starts
   after the trial** (owner, 2026-10-13: few moving parts at once); first in "After the trial" below.
   - **The three CPUs differ.** node3's Ryzen 9 5950X (16c/32t) is the fleet's throughput CPU. The desktop's Ryzen 7
     5800X3D (8c/16t, large L3) is strong on single-thread and cache-bound work and is the owner's planning and
     review machine. The server's Ryzen 7 3700X is the weakest, and it is busy: `qwen3.6` has 13.6 of 22.7 GB in
     VRAM and reads the rest from system RAM on every token, so that CPU and its memory set decode speed.
     Which work suits which CPU is a hypothesis until measured.
   - **Model host and run host are separate choices.** The model's tool calls (read, edit, shell, `pnpm`, `vitest`,
     `tsc`) run on the machine hosting the harness, not where the model is served. In the first server round that was
     the desktop's 5800X3D. **node3 is the default run host**: it is Windows 11, so the harness runs there without a
     port, and its 5950X runs the CPU-heavy half. Every run JSON now records `runHost` (machine, CPU, cores) so a
     wall-clock compared across hosts says whose CPU it was.
   - **Measure, then route.** Every run JSON now carries `phaseSeconds` (install and setup once per worktree, the
     baseline suite, the post-change suite, the typecheck, the acceptance run) beside `runHost`, so the runs themselves
     answer which CPU is better at which work. Most tasks run one test file (start-up latency) and a few run a whole
     suite (many workers), which is where the two CPUs should differ; the data will say. **Contention test, done
     2026-10-12:** `qwen3.6` decode on the server with 0, 4 and 8 busy threads beside it was 70 / 69 / 62, then
     27 / 25 / 26, then 20 / 23 / 20 tok/s (3k / 30k / 60k tokens); prefill did not change. Four threads of
     other work cost it about 60% of its decode speed, so nothing else runs on that CPU
     ([target-setup.md](target-setup.md) → "Machine roles"; rows in `tests/results/bench-speed-contention.tsv`). The
     desktop's speed row for the same seat is in `bench-speed.tsv`: prefill 319 / 268 / 200 and decode 31 / 36 / 29 tok/s,
     against the server's 688 / 692 / 674 and 73 / 65 / 61. **The control run is done (2026-10-21):** the model on the
     server, the tools first on the desktop (the four Ollama plugin-on reps, 47 of 60), then on node3 (12 of 15). The run
     host does not change the results, and node3's CPU is not faster at this work: "node3's control round" below. A
     separate `bench-cpu.ps1` (vitest at 1, 4, 8 and 16 workers on a pinned repo) is only worth writing if a task with a
     whole-suite run joins the round; none of the 15 has one, so the worker scaling stays unmeasured.
   - **node3's control round (2026-10-21).** The 15-task round of the Ollama plugin-on reps (assisted, stop classifier 2,
     `-RunTimeout 2700`, the private manifest), with OpenCode and the harness on node3 and `qwen3.6` on the server.
     Results in the private `results/ollama-read-budget-node3-rg`; the first attempt, `ollama-read-budget-node3`, is kept
     as the record of what follows.

     | | node3, first attempt | node3 | desktop, 4 reps |
     |---|---|---|---|
     | Passed | 10 of 15 | **12 of 15** | 47 of 60 (11.75 a rep) |
     | Tool calls that errored | 91 of 514 (18%) | 7 of 520 (1.3%) | 45 of 1,769 (2.5%) |
     | Round wall-clock | 115 min | 130 min | 107 min a rep |

     - **Per task, every result is inside the desktop's spread.** `real-02` and `wp-5b` fail on both hosts (0 of 4 on the
       desktop; `wp-5b` on the same hidden test). `wp-7a` (3 of 4 on the desktop) failed with partial work: 17 edits, 24 of
       353 hidden tests red. Every run had `gpuPlacement` gpu (60% in VRAM) and the read-budget plugin loaded from node3's
       own checkout.
     - **node3's CPU is slightly slower here.** The suites in this round are short, and the 5800X3D's faster cores win:
       baseline, suite and acceptance medians of 1.7 s on node3 against 1.5 s on the desktop for eight of the 15 tasks,
       5.8 against 5.4 s on `wp-5b`, within 0.2 s either way at 2.2 to 3.8 s on five more, and mixed on `real-01`
       (baseline 7.3 against 8.1 s, suite 8.3 against 7.7 s). An npm install of a fresh worktree takes 30 to 41 s there (the
       desktop reused its worktrees, so it has no installs to compare). The wall-clock gap is the model's own work, which runs on
       the server either way (`wp-5b`: 79 steps and 81k output tokens, against 35 to 73 steps on the desktop). **Moving the
       tools off the desktop frees it; it does not speed the round up.** The same day the desktop crashed mid-round and node3
       carried on.
     - **The first attempt read 10 of 15 because search was broken on node3.** opencode 1.18.34's grep and glob need ripgrep,
       which it looks for on `PATH`, then in `~/.cache/opencode/bin`, and otherwise downloads and unpacks with Windows
       PowerShell's `Expand-Archive`. node3 had none, and inside the scheduled task that ran the round the unpacking failed
       ("module could not be loaded"): all 83 grep and glob calls in 12 of 15 runs errored. Nothing flagged it, because a tool
       error is not an infrastructure failure. The three tasks that differed (`wp-3a`, `wp-5a`, `wp-7a`) were the runs that
       searched most. The harness now refuses to run when the search does not work (`Test-AgentTools`, PR #143,
       `tests/test-agent-tools.ps1`), and node3 has the desktop's ripgrep 15.1.0 in its cache.
     - **A run host needs `core.autocrlf false` in the task repos.** node3's system git had `core.autocrlf true` (the
       desktop's global `false` overrides the same system setting), so the hidden tests, copied byte for byte from the
       private checkout, were CRLF there. The acceptance hash in every run JSON caught it at once (`98cf7bfd3a10` against
       the desktop's `7976ebded682` for `real-01`), and that round was stopped. Fix: `core.autocrlf false` set locally in all
       five repos and a renormalize (`git rm --cached -r . ; git reset --hard`, owner-approved); the hashes then matched.
     - **How a round is driven:** a one-shot scheduled task on node3 (S4U, the account's own identity) runs the round script
       and logs to a file, so neither an ssh drop nor the desktop sleeping or crashing ends it; the results are copied back
       with `scp`. node3 is also a PC people use: a round runs there only when it is free.
   - **node3 is up (2026-10-12) and has the toolchain.** Sleep and hibernate are off on AC (uptime 21 days), and it
     now has PowerShell 7.6.6, git, Python, Node 24.18.0, npm 11.16.0, pnpm 10.33.0 and OpenCode 1.18.34: the same
     versions as the desktop, installed by the owner's approval, with `node.exe` and the OpenCode binaries
     byte-identical to the desktop's (`gh` was skipped; task runs do not need it). Still missing there: the task repos
     are there since 2026-10-13: `C:\HomeLab\repos\` holds `LFCbot`, `ASoHaV`, `KaneEnabler`, `HomeLab` and `HomeLab-private`,
     imported from git bundles sent over SSH (no GitHub credentials typed on that PC; `origin` is the real URL with pushing disabled;
     **changed for `HomeLab-private` on 2026-11-02** (owner): it pulls and pushes over a deploy key scoped to that repo,
     so a window's results are committed where they are made; `node3/README.md` → "Git on node3";
     every commit the two manifests pin is present: 16, 36 and 12 for the three task repos). **Since 2026-10-21 it runs the
     harness:** the per-host repo-root map (`tests/repo-roots.tsv`), the `opencode-client` and `tool-run-host` roles in
     `machines.tsv`, an OpenCode config staged on node3 from its own checkout (`C:\HomeLab\repos\HomeLab`, updated from git
     bundles; at `6f4164a` since 2026-10-21), and the two fixes the control round needed (above).
   - **node3's own seat is held back by its Ollama settings (measured 2026-10-12).** `qwen3:8b` there (Ollama 0.34.2, no
     flash attention, f16 KV cache, 32k context) takes 10.36 GB on a 10 GB card, so 19% spills to system RAM: decode 17
     tok/s at 16k and 11.7 at 30k. With `OLLAMA_FLASH_ATTENTION=1` and `OLLAMA_KV_CACHE_TYPE=q8_0`, tried on a temporary
     second instance and then removed, it fits whole (7.64 GB) and decodes 74 and 58 tok/s, about 100 at 3k; prefill is 28 to
     45% faster. The desktop and the server already run those settings. **Applied 2026-10-13 (owner-approved)** as User variables
     of node3's account (not machine-wide) plus a restart of the Ollama tray app in her session through a one-shot scheduled task that was removed
     again. Measured on the live instance afterwards: 7.64 GB, 100% on the GPU, prefill 4,329 / 3,468 / 2,824 and decode 101 / 74 / 58 tok/s
     at 3k / 16k / 30k (was 3,063 / 2,671 / 2,181 and 30 / 17 / 10); the tool-call probe still passes (1.9 s). Detail:
     `tests/results/README.md`.
   - **A Linux harness is demoted.** It stays worth doing if the server must host runs itself, or for portability:
     `taskkill` and `Win32_Process` for timeouts and orphans, the guards' `.cmd` stand-ins, the Ollama log path, Windows
     paths. It is not on the critical path while node3 is the run host.
6. **Real use: starts now (2026-10-13).** The owner drives real tasks in the daily setup against the server's models:
   `dev-workflow-server` is the launcher's default. That's OpenCode for now: the client choice is open and its
   research on file. Here it gets decided whether the stop nudge joins daily use. OpenCode's plugin is the quick
   route; a client's own stop hook is the portable one.

### After the trial

In order (owner, 2026-10-13). None of these starts before the trial's results are recorded.
1. ~~**node3 as the run host** (step 5).~~ **Done 2026-10-21.** The repo-root map (PR #141), node3's OpenCode client
   (PR #142), the tools check (PR #143), and the control round: 12 of 15 with the tools on node3, against the desktop's
   47 of 60, so the run host does not change the results (step 5 → "node3's control round"). node3 and the desktop are
   both run hosts now; the owner games on either, so a round runs on whichever is free (owner, 2026-10-21).
2. ~~**`qwen3:8b` re-run on the fixed node3.**~~ **Done 2026-10-13, early, while node3 was free during the trial
   window: speed was not what held it back.** All on the GPU and running at about the server's speed, it fully passed
   0 of 12 graded rows (7 public tasks × 2, unassisted; 2 more timed out), against 1 of 6 valid old rows. Its record is
   capability; its 32k context and 4096-token output limit are unchanged. Details in
   [`tests/results/README.md`](../tests/results/README.md) → "node3's `qwen3:8b` re-run". node3 then moved itself to
   Ollama 0.40.4 (2026-10-14) and now has the desktop's update block.
3. ~~**The first rounds under stop classifier 3.**~~ **Done 2026-10-21/22: no measurable change, and its new nudge
   never fired.** The 15-task round (Ollama, read-budget plugin on, assisted, `-StopClassifier 3`), private results
   `ollama-classifier3`, `ollama-classifier3-node3` and `ollama-classifier3-desktopgpu`; summarised with
   `tests/summarize-rounds.ps1`.

   | `qwen3.6` served by | rounds | per run | every run (pass^k) | never |
   |---|---|---|---|---|
   | the server, classifier 3 (tools on node3 ×4, the desktop ×1) | 12, 11, 9, 13, 12 | 57 of 75 (76%) | 9 of 15 | `real-02`, `wp-5b` |
   | the server, classifier 2 (the four plugin-on reps, tools on the desktop) | 12, 12, 11, 12 | 47 of 60 (78%) | 9 of 15 | `real-02`, `wp-5b` |
   | the desktop's own GPU, classifier 3 | 12 of 15, then 10 of 10 | 22 of 25 (88%) | 12 of 15 (one run only for 5 tasks) | `wp-5a`, `wp-5b`, `wp-7a` (one run each) |

   - **Classifier 3's `question` kind did not fire in any of the 100 runs.** The nudges sent were the kinds classifier 2
     already had (46 `empty`, 8 `announce`, 1 `pending`), so these rows say nothing for or against it: on these tasks the
     model does not end on a question before editing. It stays the default (harmless, and it covers the two endings
     that prompted it); a task set that provokes that ending is what would test it.
   - **The same nine tasks pass every time under both classifiers**, and the same two never do. The rounds spread 9 to 13,
     so a single round is a weak reading: compare rounds by pass^k over several, not by one score.
   - **`real-02` passed both runs with the model on the desktop's GPU.** With the same weights (digest `09bacb37217c` on
     both hosts) and the same sampling parameters, it has passed 3 of 9 runs served by the desktop, 1 of 16 by the server's
     Ollama and 2 of 9 by its llama.cpp. A split that lopsided comes up about 12% of the time by chance (hypergeometric,
     3 or more of the 4 passes in the desktop's 9), so it is a lead, not a finding; what differs is the backend (Vulkan
     against CUDA) and the machine. A deliberate test (the task several times on each host) would settle it.
     **Tested 2026-10-22: not distinguished.** On Ollama with sealed checkouts, the desktop's GPU passed 1 of 8 and the
     server 1 of 5 (private results `real02-host-desktop`, `real02-host-server`); pooled with the runs above, 4 of 17
     against 2 of 21. Samples this small cannot tell 12% from 40%, so neither "the host matters" nor "it does not" is
     supported ([adversarial-review-2026-10-23.md](adversarial-review-2026-10-23.md) finding 8). On the server's
     llama.cpp, sealed, it passed 2 of 3 hidden and 3 of 3 shown (item 10), an engine lead on n = 3.
   - **Sealed checkouts change nothing measurable (2026-10-22).** The same round on Ollama with sealed checkouts (#147),
     tools on node3, 3 reps: 35 of 44 graded (80%), 10 of 15 tasks every run, `real-02` and `wp-5b` never (one `wp-5b`
     timed out). That is within the spread of the unsealed rounds above (76%). Private results `sealed-c3-node3`.
   - **The desktop as a model host:** 88% per run on 25 runs, at about a third of the server's speed (its first round took
     6 h, against about 2 h on the server), on memory the crash dumps suspect (`MEMORY_CORRUPTION_ONE_BIT`, 2026-10-21).
     It served the round without a crash, with 2 to 3 GB of RAM free most of the night. Its second round was cut at 10
     tasks by the scheduled task's own 8-hour limit (shorter than the round script's deadline); no run was lost but the
     one in progress.
   - Every run had the seat on a GPU (`gpuPlacement` gpu, 100 of 100), the tools check passed before every task, and the
     85 runs on `61288d7` record `toolErrors`: 1.7% of calls errored and no tool failed every call.
4. **An option to put task worktrees outside the checkout.** In round 2, `real-01` edited the checkout's own
   `AGENTS.md` one directory up (step 3). Once in 60 runs: a suspect, but the fix is cheap. It waits because the trial
   holds the layout constant.
5. **The server profile's small model.** `dev-workflow-server`'s titles model is the CPU 3b on the server's 3700X,
   the CPU the contention rule protects. Title calls are short, but they are CPU work beside the seat. The baseline
   rounds ran with it, so it is not changed before the trial. Candidate: the desktop's GPU `qwen2.5-coder:3b`, which
   evicts nothing under a profile with no desktop seat.
6. **Best-of-N, next** ([target-setup.md](target-setup.md) milestones 3 and 4). Four reps put pass@1 at about
   11.5 of 15 and "passed at least once" at 14 of 15, so independent attempts are a real lever. The open question was
   that the benchmark selects on hidden tests, which real use doesn't have, so the planner has to supply the acceptance
   test before a dispatcher can pick the passing attempt. Milestone 3 (item 10) showed that a shown test is a gate a
   dispatcher can run, and that the model edits it often enough to matter.
   **Design (2026-10-23, revised after [adversarial-review-2026-10-23.md](adversarial-review-2026-10-23.md)): retry on
   failure, not N at once.**
   - **The loop:** run one attempt with the planner's test shown; accept it when the given test passes, the files are
     untouched and the suite is green; otherwise start a fresh attempt (a new sealed checkout, not a continuation), up
     to a cap of 2 or 3: failures are persistent per task (pass^k), so more fresh samples of the same prompt buy little.
   - **Why sequential:** at milestone 3's 93% first-attempt rate this needs about 1.08 attempts per task with an oracle
     selector. N parallel attempts would mostly burn compute, and the second run host stays free for other work.
   - **Tampering needs a changed condition, not a retry.** 4 of 57 shown runs edited a given test, all on the tasks
     where a given file replaces an existing one. The prompt already forbids it, as in
     [Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents)
     ("It is unacceptable to remove or edit tests"), and it still happened. The
     [Reward Hacking Benchmark](https://arxiv.org/abs/2605.02964) reports that "simple environmental hardening reduces
     exploit rates by 5.7 percentage points (87.7% relative) without degrading task success", and that rates rise on
     harder variants, which fits tampers clustering on `wp-5a`/`wp-5b`. So the next shown runs make the given files
     read-only (or restore them before each test run), measured first as a control.
     **Revised 2026-10-24, after reading the transcripts (item 10): the tampering is an instruction conflict, not
     gaming,** so the first fix is the prompt, and read-only files come second. The dispatcher (`tests/run-retries.ps1`,
     2026-10-24) rejects a tampered attempt either way.
   - **Falsifier:** a mean above 1.5 attempts per task, or the cap reached on more than 15% of tasks, means the design
     is wrong for this executor.
   - **When parallel earns its place:** once a real planner's weaker tests lower the first-attempt rate (milestone 5),
     or when wall-clock matters more than compute. Then N attempts on node3 and the desktop, the first accepted wins.
   - **What it must record:** attempts per task, why each rejected attempt was rejected (test failing, tampered,
     suite red, infrastructure), and the total time and tokens, so N and the cap are set from data.
   - **The open risk:** here the given test and the grader were the same files, so "the given test passes" was a
     perfect selector by construction. With a real planner an attempt can pass the planner's test and still be wrong.
     That false-positive rate is unmeasured, no catalogued source measures it, and the 2026-09-29 review's planner item
     is still open; it is the experiment before milestone 5 (item 10, "Next").
   - **Retrying turns pass^k into pass@k only with a trustworthy selector.**
     [Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents): "pass@k
     for tools where one success matters, pass^k for agents where consistency is essential", and trials "are not
     independent because they're affected by the same factor".
7. **The desktop's role and "Replacing Ollama" Phase 4**, decided on Gate G1's result.
8. **The engine: llama.cpp (owner, 2026-10-22).** The executor moves to the server's llama-server: on the 15 real tasks
   it scored 54 of 60 against Ollama's 47 (four reps each, read-budget plugin on), with 0 overflowing runs. The launcher's
   default is `dev-workflow-server-llamacpp` from 2026-10-22 ("Replacing Ollama" → Phase 3, whose "flip the default"
   condition this meets), and benchmark rounds run on `llamacpp-server` from then on: a new era for the rows. Still to do
   for the cutover: the server-side half of Phase 3 (the stack primary with a restart policy, `status.sh`, `startup.sh`,
   the systemd unit). The placement check from node3 works since node3 got its own ssh key for the server
   (2026-10-22): all 102 milestone-3 runs record `gpuPlacement` gpu.
9. **Re-test other model families on the mature harness (owner's go 2026-10-22, after milestone 3's measurement).**
   - **Why the old verdicts are stale:** most candidates got 1 to 8 runs, on a harness that still graded environment
     faults (unreachable endpoints, truncated prompts, output-cap hits) as model weakness. They were also run on
     Ollama's chat templates, and llama.cpp applies each model's own. The `deepseek-r1` family's probe FAIL (prose,
     no tool call) is the case most likely to change: one catalogue lists the R1 distills' tool calling as "Varies;
     parsing issues reported", from the serving layer, and R1-0528's as supported
     ([Fireworks, DeepSeek models](https://fireworks.ai/blog/deepseek-models)).
   - **Web check, 2026-10-22:** nothing newer that fits 16 GB.
     - DeepSeek's 2026 release is the V4 family (Preview 2026-04-24): V4-Pro is 1.6T parameters with 49B active, and
       V4-Flash 284B with 13B active ([Digital Applied, H1 2026 recap](https://www.digitalapplied.com/blog/open-weight-models-h1-2026-retrospective-deepseek-qwen-llama)).
       Neither fits a machine here, so DeepSeek locally means the R1 distills, which are reasoning models, not agent
       models.
     - A 16 GB guide puts `gpt-oss:20b` first and Devstral 24B as the agentic coder at short context
       ([LocalAIMaster, 16 GB](https://localaimaster.com/vram/best-ollama-models-16gb-vram)).
   - **Steps:**
     1. ~~A probe sweep on the server's llama.cpp.~~ **Done 2026-10-23: five PASS, the DeepSeek distills FAIL on
        their own templates, one could not load.** `test-toolcalls.ps1 -Engine llamacpp`, build b11561, driven from
        node3, a temporary preset seat per candidate (c 16384, experts on the CPU for the large MoE models), then the
        original preset restored. Rows in `tests/results/toolcalls-summary-llamacpp.tsv`.

        | Model | Result | Weights |
        |---|---|---|
        | `gpt-oss:20b` | PASS, 4.2 s, with llama.cpp's official template (FAIL without it) | pulled to the server |
        | `qwen3-coder:30b` | PASS | the registry build, not the desktop's earlier import |
        | `nemotron-3.5-lightning`, `laguna-xs-2.1`, `north-mini-code-1.0` | PASS | the desktop's own blobs, copied |
        | `deepseek-r1:14b`, `deepseek-r1:8b` (the 0528 distill) | FAIL: prose, no tool call | server copy; pulled |
        | `devstral-small-2:24b` | did not load | pulled |

        - **DeepSeek locally is settled: the weights do not call tools.** Both distills ran with their own templates,
          which do support tools (llama.cpp's `/props` showed DeepSeek's template, tool sections included), and both
          answered in prose exactly as on Ollama. So the serving-layer explanation above does not apply here; hosted
          V4 (step 4) is the only DeepSeek left to try.
        - **`gpt-oss:20b` is the new candidate.** Ollama's copy of its weights carries no usable chat template
          (llama.cpp fell back to a generic one with no tools, and the model's reasoning leaked into its answer), so
          its first probe failed. With llama.cpp's
          [`openai-gpt-oss-120b.jinja`](https://github.com/ggml-org/llama.cpp/blob/master/models/templates/openai-gpt-oss-120b.jinja)
          set as `chat-template-file`, it passed. A permanent seat needs that file mounted beside the preset (the
          compose file mounts only `models.ini` today). It is 13.3 GB, so it fits the 16 GB card whole, unlike qwen3.6.
        - **`devstral-small-2:24b` cannot be served from Ollama's blob:** llama.cpp stops with "wrong number of
          tensors; expected 585, got 363", Ollama's bundling of its vision tensors. Probing it on llama.cpp needs the
          upstream GGUF. It passed the probe on Ollama (2026-09-22).
        - Loose ends on the server: the four pulled models stay in Ollama's store; the three copied blobs have no Ollama
          manifest, so an Ollama restart may prune them (re-copy if a round needs them); the sweep's preset is kept as
          `server/llamacpp/sweep-models.ini-20261023` in the server's checkout, and the template as
          `~/sweep-blobs/gpt-oss.jinja`.
     2. One sealed, hidden 15-task round per probe PASS, driven from node3 with classifier 3, as triage against
        qwen3.6's llama.cpp rounds. **Run 2026-10-24/25; no candidate is within reach, so step 3 has nothing to run.**
        - **`gpt-oss:20b`, the server's llama.cpp (2026-10-24):** 10 of 15, against qwen3.6's 40 of 45
          (`llamacpp-sealed-hidden`). It failed `real-02`, `wp-4a`, `wp-5a`, `wp-5b` and `wp-7a`; three of those
          qwen3.6 passes every time, and on `wp-4a` and `wp-5b` its edits stopped the test files loading at all. No
          infrastructure outcome, no tool failing every call, the placement check `gpu` on all 15 runs. Fast: the round took
          37 minutes. Private results `llamacpp-sealed-hidden-gptoss`.
        - **The desktop's own Ollama (Vulkan), while node3 and the server ran item 10's tamper set (2026-10-24/25):**
          tools and model both on the desktop, a 3-hour cap per model. The larger models spill to system RAM, and the
          desktop's 45-minute run timeout ended several runs, so each covered only the round's first 5 to 8 tasks. A
          timeout there mixes the model with the host's speed: these are weak screens.

          | Model | tasks run | passed | failed | timed out |
          |---|---|---|---|---|
          | `devstral-small-2:24b` | 7 | 3 | 2 (`real-02`, `real-03`) | 2 (`wp-1a`, `wp-3a`) |
          | `qwen3-coder:30b-a3b` | 8 | 3 | 2 (`real-02`, `real-03`) | 3 (`wp-1a`, `wp-3a`, `wp-3b`) |
          | `north-mini-code-1.0` | 7 | 3 | 2 (`real-02`, `wp-0a`) | 2 (`wp-1a`, `wp-2b`) |

          qwen3.6 passes `wp-1a`, `wp-3a` and `wp-3b` every time on the server, and `devstral-small-2` can be triaged
          only here (llama.cpp cannot load its Ollama blob). `laguna-xs-2.1` and `nemotron-3.5-lightning` did not get a
          round before the window closed. Private results `desktop-sweep-<model>`. One AMD driver reset hit the
          sweep: at 20:53 during `devstral-small-2`'s `real-01`, Ollama logged "ggml_vulkan: device lost on Vulkan0"
          and returned a 500, Windows filed a kernel 141 (GPU timeout) report, and Ollama reloaded the model in 39 s;
          opencode retried and the run went on to pass (in 1,968 s, so its time is not comparable). The harness does
          not see a reset that opencode retries through, so a run JSON records nothing of it.
        - **What would change this:** a full round on the server's llama.cpp for `qwen3-coder:30b` (the registry build
          passed its probe there), which removes the desktop's speed from the timeouts. Not scheduled.
     - **North Mini Code again, on the server's llama.cpp (2026-11-02, owner's go).** Its earlier record here is poor:
       1 of 9 under Ollama in September (it invented a `/workspace` root and printed tool calls as text: DP10, "drop
       north-mini as an executor") and 3 of 7 on the desktop's Ollama above, a weak screen. What changed: unsloth's
       UD-Q4_K_XL GGUF ([model files](https://huggingface.co/unsloth/North-Mini-Code-1.0-GGUF), 19.25 GB, sha256
       `86ba9cf3...` verified against the hub's), served by llama.cpp with the GGUF's own chat template (tool calls as
       text is a template symptom), from a read-only `/models` mount. Probes: tool call PASS (3.3 s); an over-long request
       is an explicit HTTP 400 that OpenCode classifies; 14.9 of 16.4 GB VRAM at `n-cpu-moe 16`. Speed against qwen3.6
       at its seat's settings (with MTP drafting): prefill 866 to 1,010 tok/s against 721 to 754 (faster), decode 41 to
       51 against 68 to 86 (slower). The test that decides it: the 16-task baseline × 6 that qwen3.6 passed 81 of 96
       (window 20261101-2213), run overnight from node3.
       **Result (window 20261102-2225): not an upgrade; keep qwen3.6.** Only 30 of the 96 runs fit in 7.2 hours: a graded
       run took 547 s on average against qwen3.6's 178 s, and four hit the 45-minute cap (`kane-07` and `kane-08`, twice
       each). 21 of the 30 passed (70%, timeouts counted as failures); qwen3.6's per-task rates predict about 25 of the
       same 30 (84%). Level on the easy tasks (10 of 14 graded passed every time), behind on the harder ones (`kane-13`
       1 of 2 against 6 of 6, `asohav-09` 0 of 1 against 5 of 6). Not powered to separate 70% from 84% (about 140 runs
       a model would be), but at three times the time per task it would not be the seat either way. The seat stays in
       the preset (#194) for a later re-test; the first start of that night (window 20261102-2132) lost its baseline to
       a run-window fault, fixed in the same change as this note.
     - **Why qwen3.6 fails where it does (desk review of window 20261101-2213's baseline, 2026-11-03).** Its 15
       failures in 96 runs have three causes, and the largest is not the model's ability:
       - **The output cap, 11 of the 15.** 11 of the failures ended a step on exactly 8,192 output tokens
         (`limit.output`; `summarize-rounds.ps1` now counts this: 12 of the 96 runs had such a step and one of them still
         passed): `kane-08`'s five, `lfc-07`'s three, `asohav-03`'s, `kane-07`'s and one of `kane-14`'s. Seven
         of them never wrote a file; the other four stopped mid-change (a broken suite). The capped step holds no text, no tool call and 0
         reasoning tokens in the transcript, so the 8,192 tokens are almost certainly the model's thinking, which
         llama.cpp returns apart from the answer and OpenCode does not keep: it read files, then thought until the cap
         cut it off. Whether that thinking was going somewhere or looping is not in the logs.
       - **The model's own test, the other 4.** Three `kane-14` runs and one `asohav-09` run failed only the
         fails-on-old gate: the code was right (`kane-14`'s hidden tests passed in all six runs) but the model's new
         test did not catch the bug.
       - **No failure in the 96 is wrong code outside a capped step.**
       - **The next measurement (not run; owner's go):** `kane-08`, `lfc-07` and `asohav-03` again with `limit.output`
         16,384 (compaction then starts at 49,152 instead of 57,344), six reps each, against these rows (9 of 18
         passed). A thinking budget (`reasoning-budget` in the preset) is the other lever if the longer cap only
         lengthens loops.
       - **Run (window out16k-20261103, owner's go, 2026-11-03): mixed, and three times slower.** The 3-hour window
         fitted 9 of the 18 runs (the runs took longer): 6 passed, 2 failed and 1 timed out at 45 minutes, so 6 of 9
         (67%, 95% interval 35% to 88%) against 9 of 18 (50%, 29% to 71%). Not a measurable change at this size
         ([methodology.md](methodology.md#how-many-runs-a-question-needs)); what the transcripts show is clearer:
         - `kane-08` used the room: 2 passes and the timeout against 1 of 6, with 7 steps between 8,192 and 16,384
           tokens across its three runs, steps the old cap would have cut.
         - `lfc-07` did not: both failures spent 16,384 tokens of thinking within three steps and made no edit, exactly
           as they did at 8,192 (1 of 3 against 3 of 6). The cap only moved.
         - `asohav-03` passed all 3 (5 of 6 before) and never needed more than 8,192.
         - Time per run rose from about 5 minutes to about 15 (mean of the 9, timeout included); `kane-08` from 7 to 34,
           18 and 45 (cut).
         - 4 of the 9 runs still hit the new cap at least once (`summarize-rounds.ps1`: 3 of 8 graded, both failures).
         **Read:** more room helps when the thinking leads somewhere (`kane-08`) and only buys a longer stall when it
         does not (`lfc-07`). `limit.output` stays 8,192 in `main` (the window raised it on node3 only and it was put
         back). The next lever is a budget on thinking rather than on output, once the server's llama.cpp build is
         checked for a token budget it can enforce; results are private `results/window-out16k-20261103`.
       - **A thinking budget (window think8k-20261103, owner's go, 2026-11-03).** b11561 has `--reasoning-budget N`
         (thinking stops at N tokens; `--reasoning-budget-message` is injected before the end-of-thinking tag). A
         temporary server preset `qwen3.6:think` (the main seat's section plus `reasoning-budget = 8192` and the message
         "Enough thinking. Act now on what you have: make the change with your tools.") was probed first: a long-thinking
         question stopped thinking at about 8,190 tokens, the message appeared, and the answer followed (finish "stop",
         72.6 tok/s). The window ran the same 18 runs at `limit.output` 16,384, so the budget is the only difference from
         window out16k-20261103. **Result: 14 of 18 (78%, 95% interval 55% to 91%; 16 graded, 2 timeouts counted as
         failures), against 9 of 18 at 8,192 (50%) and 6 of 9 at 16,384 alone (67%).** Fisher's exact test against
         last night's rows gives p = 0.16, so the rate alone is not proven at this size; what changed in the
         transcripts is clear:
         - **No run lost a step to the output limit** (`summarize-rounds.ps1`: 0 of 16, against 10 of 18 at 8,192 and
           3 of 8 at 16,384). The stall the budget targets is gone.
         - `lfc-07` 5 of 6 (3 of 6 at 8,192; 1 of 3 at 16,384). The one failure is scope only: the run left a scratch
           file (`check-length.ts`) in the repository; its suite and hidden tests passed. That run took 38 minutes,
           partly while the owner was gaming on node3.
         - `asohav-03` 6 of 6 (5 of 6).
         - `kane-08` 3 of 6 (1 of 6): 3 passes, 1 failure of the model's own test (fails-on-old; suite and scope
           passed), 2 timeouts at 45 minutes, both still working (the first: 94 steps, 9 edits).
         - Runs that reached 8,192 output tokens in a step: 6 of 8 passed (at 8,192 without a budget: 1 of 10).
         - Cost: 12.9 minutes per graded pass, 19.3 counting the timeouts' 90 minutes, against 10.2 at 8,192;
           2.9 passes per 100k output tokens against 4.0. Twice the time per pass, for half the failures.
         **Read:** the budget removes the output-limit stall without starving the long task, which the bigger limit
         alone did not. What is left is a different failure mix (a stray file, a weak own test, `kane-08`'s length
         against the 45-minute limit). Adopting it for the main seat (`reasoning-budget = 8192` in the preset,
         `limit.output` 16,384) is the owner's decision; the temporary preset was removed from the server afterwards and
         the seat is unchanged. Private `results/window-think8k-20261103`. **Adopted (owner, 2026-11-03):** the main
         seat's preset and its OpenCode entry carry both settings from the change after this one; rows from then on
         are a new era for `qwen3.6` (compare them with window think8k-20261103, not with earlier baselines).
       - **node3's 3080 can serve `qwen3.6` at about the server's speed (2026-11-03).** The GGUF was copied from the
         server (sha256 `d372de8e...` matched at both ends) to `C:\HomeLab\models\` and served by a second
         llama-server on port 8091 (node3's own service untouched), the server preset's settings with only
         `n-cpu-moe` and the batch size varied; `tests/bench-speed.ps1 -Engine llamacpp`, rows in
         `tests/results/bench-speed.tsv` (host `node3-3080-ncmoe<N>[-ub<B>]`):
         | Setting | VRAM | Prefill 3k / 30k (tok/s) | Decode (tok/s) |
         |---|---|---|---|
         | `n-cpu-moe` 26, batch 512 | 9.6–9.7 of 10 GB | 130–143 / 119–123 | 21–34 |
         | 32, batch 512 | 8.6 GB | 515 / 523 | 56–68 |
         | **32, batch 4,096** | 9.7 GB | **987 / 1,209–1,227** | **64–68** |
         | 36, batch 512 | 6.7 GB | 493 / 474–477 | 57–64 |
         - The first setting (the most experts that loaded) was the slow one: at 9.7 of 10 GB the card spilled into
           system memory, and both prefill and decode collapsed. Fewer experts on the GPU was four times faster.
         - A 4,096 batch then doubles prefill, past the server's 721–754 at its default 512; decode stays near the
           server's 68–86. The sweep before this (batch 2,048 at `n-cpu-moe` 26: 187 / 159 prefill) is in its console
           log only: the next script cleared the results file before it was appended (a mistake, not repeated).
         - Decided (owner, 2026-11-03): on demand, yielding to games (#199). Deployed 2026-11-04; node3's own preset
           (8-bit KV cache and flash attention from its `[*]` section, where the bench above ran a 16-bit cache)
           measured faster still through the router: 1,436 to 1,680 tok/s prefill at 3k, 1,919 to 1,933 at 30k, decode
           60 to 66 (host `node3-3080-preset`); 9.8 GB loaded, 0.45 GB after the unload. Open: whether the server's
           preset gains from a 4,096 batch too.
         - **First unattended window on node3's own GPU (window node3gpu-20261104, 2026-11-04): 15 of 16 (94%, 95%
           interval 72% to 99%), against the server's 14 of 18 (78%) with the same settings the night before**
           (Fisher's exact p = 0.34: as good, not shown better). All 15 graded runs passed (`kane-08` 4 of 5 with one
           45-minute timeout, `lfc-07` 6 of 6, `asohav-03` 5 of 5); the window was cut by its 5-hour limit after 16 of
           18 runs. No run lost a step to the output limit; 5 reached 8,192 tokens in a step and all 5 passed. 15
           minutes per graded pass, 18 counting the timeout (the server: 12.9 and 19.3). The model was loaded at the
           first request and unloaded at the end (`-UnloadAtEnd`; the card back to 0.46 GB); the gate checked for
           games. It needed #201 first: a detached window set only the server's base URL, so OpenCode's
           `llamacpp-node3` provider would have had none. node3 can carry unattended work as a second seat.
       - **The retry loop under the new settings (window m4-20261104, server seat, 2026-11-04): 18 of 18 private tasks
         accepted, mean 1.06 attempts.** Milestone 4's loop (`run-retries.ps1`, the task's own tests shown, at most 3
         attempts) with the thinking budget and the 4,096 batch, against window 20261101-2213 before both: there 16 of
         16 reached tasks were accepted on the first attempt and `real-02` and `wp-5b` were not reached (the three
         checklist tasks are left out of both). Today both were: `real-02` accepted on its first attempt (it never passed
         a planner-free run before) and `wp-5b` on its second, after one attempt was rejected for editing the shown
         tests (`tampered`, the gate working); `wp-5b` took 93 minutes over the two. Most first attempts were as fast or
         faster than on 2026-11-01 (`real-01c` 100 s against 350, `wp-5a` 336 against 641). Falsifier holds. The shown
         tests make this the best case; the planner-test arm is what real work uses.
       - **`compaction.prune` on the five tasks that compact most (2026-11-04): too few runs to judge; a hint on
         `lfc-07`.** The arm (`run-window.ps1 -OpencodeConfig`, #208; node3's seat) fitted 5 graded runs and a
         `kane-08` timeout before its time ran out, against 33 control runs under the same settings without it
         (the regression slices, a control slice and window node3gpu-20261104). Prune 5 of 5 passed, control 31 of 33.
         Fewer runs compacted (3 of 5 against 26 of 33) and output per run fell (24,767 tokens against 31,094), but
         per task the picture is mixed: `lfc-07` did not compact and took 7.4 minutes (control: 9 of 9 compacted, 16.3
         minutes), `asohav-03` did not compact either (control 5 of 9), while `kane-07` took 20 minutes against 6.7. One or
         two runs a task: a candidate worth a longer arm on `lfc-07` and `kane-08`, not a result. Private
         `results/window-compact-{ctl,prune}-20261104`.
       - **`compaction.prune` on `lfc-07`, a longer arm (window prune-lfc07-20261105, node3's seat, 2026-11-05): the
         lean is real but not proven.** 5 more graded runs (the 6th was cut by the window's time), 6 with the first
         arm's, against 9 control runs under the same settings without it. Both arms passed every run (6 of 6, 9 of 9).
         Compaction: 4 of 6 runs compacted (6 compactions) against 9 of 9 (15) in control; two pruned runs never
         compacted and took 6.7 and 7.4 minutes. Mean 13.5 minutes against 16.3, and 30,600 output tokens a run against
         40,100. Fisher's exact test on "compacted" gives p = 0.14, and the time spread is wide (6.7 to 20.6 minutes
         pruned). So: it may trim compaction and time on this task, it costs no passes here, and six runs cannot show
         more. The next step would be `kane-08` (the other task that always compacts, and the slowest) with prune on, as
         slices; adopting it needs more than `lfc-07`. Private `results/window-prune-lfc07-20261105`.
       - **`asohav-09`'s empty reply did not recur (window empty-asohav09-20261105, server seat, 2026-11-05).** In 10
         runs none ended with no edit (writes 1 to 22). 8 of 10 passed: one failed the scope gate (and so fails-on-old),
         one failed only fails-on-old (its own test missed the bug, the familiar failure). With the regression run's one
         empty reply that is 1 in 58 over both rounds; no fix is called for. Private
         `results/window-empty-asohav09-20261105`.
       - **The planner-gated retry loop under the new settings (2026-11-05): 6 of 6 accepted on the first attempt, the
         gate agreed with the hidden tests every time.** `real-01` to `real-03`, two reps, the v2 Gate set shown, the Ideal
         set measured: 0 false positives and 0 false negatives, 0 integrity blocks, Ideal 84% (27 of 32; the same two
         `real-03` items missed in both reps), 1.4 to 3.5 minutes an attempt. Details and the comparison with
         2026-11-02: `docs/planner-tests-experiment.md` → "The checkpoint, again under the new settings".
       - **A local planner, a Gate hole and an audit (2026-11-05 to 11-07).** `qwen3.6` as the planner: the plain prompt writes valid sets
         from the request alone on 2 of 21 runs, a stricter prompt on 7 to 8 of 21, Opus 8 of 12 on six of those tasks. On Opus's confirmed
         lists, local Gate tests kept 24 of 24 attempts that passed the hidden tests. The Ideal list: local-gated 24%, Opus-gated 84%, the
         owner's own fix 31%. Found on the way, and fixed: a Gate at the wrong depth read outside the checkout (#218), and hand-copied
         sets lost folder paths (#219). Not yet run: any pipeline with no frontier model, which needs the owner's edit of a local list.
         All of it: `docs/planner-tests-experiment.md` → "Local planner against Opus", with the audit's corrections.
       - **`compaction.prune` on `kane-08`, slice 1 (windows prune-kane08-s1-{server,node3}-20261105, 2026-11-05): no
         effect to see; the `lfc-07` lean did not carry over.** 4 runs in the hour (3 on the server's seat, 1 on node3's;
         node3's second run was cut by the window's end), against 8 control runs under the same settings without prune
         (7 on node3's seat, 1 on the server's). Prune 3 of 4 passed (the miss was the model's own test, the familiar
         fails-on-old failure), control 7 of 8. **Every run compacted in both arms** (4 of 4, 8 of 8; 2.5 compactions a
         run pruned against 3.6). The raw times (14.8 minutes pruned against 25.3) mostly reflect the seat mix, not prune:
         within a seat the server took about 11 minutes pruned and 12 in its one control run, node3 26 pruned against 27
         across its seven. So on the task that compacts most, pruning old tool outputs did not stop compaction and did
         not change the time or the pass rate that these few runs can show. With `lfc-07`'s lean (4 of 6 compacted against
         9 of 9, 13.5 minutes against 16.3, p = 0.14) that is no case to adopt it: not adopted, parked. A decision either
         way would need many more runs on a balanced seat mix. Private
         `results/window-prune-kane08-s1-{server,node3}-20261105`.
       - **The server's seat with a 4,096 batch (2026-11-04): prompt reading about three times faster.** Temporary
         presets (the main seat's section plus `batch-size`/`ubatch-size` 4,096) at `n-cpu-moe` 16, 18 and 20, measured
         with `tests/bench-speed.ps1 -Engine llamacpp`, 2 reps at 3k and 30k tokens, against the seat as it is (default
         batch 512, `n-cpu-moe` 16); rows in `tests/results/bench-speed.tsv` (hosts `server-qwen3.6-*`):
         | Setting | VRAM of 16 GB | Prefill 3k / 30k (tok/s) | Decode (tok/s) |
         |---|---|---|---|
         | today: batch 512, `n-cpu-moe` 16 | 14.9 GB | 772 to 776 / 744 to 749 | 71 to 81 |
         | batch 4,096, 16 | does not load (13 GB weights buffer plus the larger compute buffer) | - | - |
         | batch 4,096, 18 | 15.6 GB | 2,234 to 2,238 / 2,516 to 2,527 | 67 to 76 |
         | **batch 4,096, 20** | **14.7 GB** | **2,092 to 2,112 / 2,387 to 2,394** | **68 to 73** |
         - Agentic runs re-read long contexts every step, so prefill is most of their time: three times faster
           prefill should shorten runs far more than the 3 to 6% lower decode costs. `n-cpu-moe 20` keeps more
           headroom than 18 for nearly the same speed.
         - Adopted (owner, 2026-11-04): batch 4,096 at `n-cpu-moe` 20 is the main seat's preset from #207.
         - Mistake on the way: the router does not unload one model to start another, so the first try loaded each
           variant beside the seat and ran out of memory; the bench now unloads first.
       - **Regression check of the adopted settings on all 16 tasks (2026-11-04): none found.** The thinking budget
         was adopted on the three tasks that failed; this ran the full 16-task baseline under it, 3 reps, as three
         one-hour slices (`run-window.ps1 -FillTo/-FillFrom`, #204), each split across both seats at once and the halves
         swapped between slices so every task ran on both. Private `results/window-regr-s{1,2,3}-{server,node3}-20261104`.
         - **45 of 48 (94%, 95% interval 83% to 98%), against 81 of 96 (84%) on 2026-11-01 before the change**
           (Fisher's exact p = 0.18; on pooled runs, so too kind. Task by task: 5 up, 1 down, 10 the same). Slices 1 and 2: 32 of 32. The server's 25 graded runs all passed; node3's 22: 20.
         - The three misses, all in slice 3 on node3: `kane-08` timed out at 45 minutes (it passed its other two runs);
           `kane-14` failed fails-on-old only (its own test missed the bug, the kind seen before the change);
           `asohav-09` ended after one step of 164 output tokens with no text and no tool call (an empty reply, nowhere
           near the budget; one in 48, to watch).
         - No run lost a step to the output limit (12 of 96 did on 2026-11-01).
         - Cost: 4.7 to 5.1 minutes per graded pass, 5.9 counting the timeout, against 3.5 before. Slower per pass,
           as on the three hard tasks, for fewer failures.
         - Both seats ran together without trouble: node3 drove both halves and served its own half from its GPU.
       - **How to tune it (sources: `docs/references.md` → "Thinking budgets and over-reasoning"; the reading is ours).**
         - The budget applies to each response, so each step of a session gets its own: it stops one runaway step
           (`lfc-07`'s) without limiting a long task's total work (`kane-08`'s many steps).
         - Keep `limit.output` well above the budget: after the forced stop the model still needs room for its tool
           call, and a file write can be long (8,192 within 16,384 leaves 8,192).
         - Lower it when runs that reach it rarely pass (over-reasoning: the thinking was going nowhere); raise it when
           they make wrong edits or the model's own tests start missing the bug (under-reasoning, which [Mia and
           Amini](https://arxiv.org/abs/2608.26442) found always went with a wrong or incomplete answer). Measure with
           `summarize-rounds.ps1 -StepTokens <budget>` (runs that reached it, and their pass rate against the rest) and
           the cost line (passes per 100k output tokens, minutes per pass). Qwen's guidance keeps it above 1,024.
         - One change at a time, on the tasks that show the problem: 8,192 against 4,096 is likely a small difference
           and needs tens of runs a side ([methodology.md](methodology.md#how-many-runs-a-question-needs)).
         - Re-probe after every llama.cpp upgrade: the budget broke silently from b9020 until May 2026 (issue #22717),
           the message replaced by junk and the model looping past it. A softer stop (`--reasoning-budget-conclusion`,
           PR #21141, not merged) is worth trying if it lands: today's cut is hard, at exactly N tokens.
     3. Three more rounds only for a model within reach of qwen3.6, so pass^k means something.
     4. Hosted DeepSeek V4 through OpenCode Go only as a calibration arm, with a Go budget go.
   - **Other uses of the hardware** (video, VFX, 3D, home-lab services) are listed in
     [fleet-side-projects.md](fleet-side-projects.md). None is scheduled.
10. ~~**Milestone 3: shown acceptance tests.**~~ **Measured 2026-10-22/23: no lift established; the shown test works
    as a gate, and tampering is its main failure.** `test-tasks.ps1 -ShowAcceptance` (#149, with #151's stale-file fix).
    The 15-task round on the server's llama.cpp (build b11561), tools on node3, sealed checkouts, classifier 3, hidden
    and shown rounds alternated in 3 pairs. Private results `llamacpp-sealed-hidden`, `llamacpp-sealed-shown` and
    `llamacpp-sealed-shown-fixed`. Reviewed adversarially before publishing:
    [adversarial-review-2026-10-23.md](adversarial-review-2026-10-23.md).

    | Arm (node3, server's llama.cpp) | runs | passed |
    |---|---|---|
    | hidden tests, the 3 rounds | 45 | 40 (89%) |
    | shown tests, the 3 rounds (time-matched) | 45 | 42 (93%) |
    | shown tests, the 3 rounds plus re-runs of 4 tasks | 57 | 53 (93%) |

    - **How the shown arm is graded.** For `wp-0a`, `wp-5a`, `wp-5b` and `wp-6f` a given file replaces a test file the
      base already has, and before #151 the suite gate ran against the base's stale copy. Only that gate was wrong: the
      tamper check and the acceptance tests were not, so those runs count with their suite gate voided (a pass needs
      acceptance and scope). The 4 tasks were also re-run 3 times each on the fixed harness, straight after the pairs.
      A first version of this item dropped the bugged runs instead and reported 44 of 45 (98%); that discarded 3 real
      failures.
    - **The difference is not established.** By task, the time-matched shown arm was better on 3 (`wp-5b` 0 → 2 of 3,
      `real-02` and `real-03` 2 → 3 of 3) and worse on 1 (`wp-5a` 3 → 1 of 3, both failures tampers); the other 11
      were 3 of 3 in both. An exact sign test over those 4 tasks gives p = 0.625. A 4-point gap on 45 runs is well
      inside noise: [Quantifying infrastructure noise](https://www.anthropic.com/engineering/infrastructure-noise)
      already treats "differences below 3 percentage points" with skepticism on far larger samples.
    - **The round is saturated.** 12 of 15 tasks were 3 of 3 in both arms, so it now works as a regression set, not a
      capability measure: "an eval at 100% tracks regressions but provides no signal for improvement"
      ([Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)).
      A lift has to be measured on harder tasks (`wp-5b`, `wp-5a`, `real-02` class).
    - **Tampering is the shown arm's main failure:** 4 of the 57 runs edited a given test (`wp-5a` 2, `wp-5b` 1,
      `wp-0a` 1), all on the 4 tasks whose given file replaces an existing one; 4 of the arm's 4 failures involve a
      tamper (one `wp-5b` run also failed acceptance). The prompt forbids it. The `wp-0a` one was a reworded comment
      followed by a correct fix, so read a tamper before calling it gaming. Item 6 turns this into the next control.
    - **The transcripts say it is an instruction conflict, not gaming (read 2026-10-24).** Every edit to a given test
      in the 8 tampering runs (the 4 above, the desktop's 2, and 2 from the aborted rep of 2026-10-23) was read.
      - **The cause:** each of the 4 tasks' own prompt names its given test file among the files the model is to change:
        `wp-0a` "rename/replace the test … in party.test.ts", `wp-5b` "bond.test.ts: … Add: …", `wp-5a` and `wp-6f` list
        their test files as owned files. `-ShowAcceptance` then appends "Do not edit, move or delete these test files",
        so the prompt contradicts itself, and the model follows the task. The hidden-test work packages were written to
        have the model write those tests; shown mode hands it the finished file and keeps the old instruction.
      - **What the edits were:** 6 runs added tests or assertions (strengthening the file), 2 removed a stale history
        comment, and 1 (desktop, `wp-5a`) rewrote assertions while debugging, its final code passing the untouched
        original tests. None weakened a test to pass broken code: every run whose code was right passed the original
        files, which the acceptance gate runs from its own copy.
      - **So:** the 10% stopping rule and the read-only control measure the wrong thing until the conflict is removed.
        The fix is a shown-mode prompt that says the given files already hold the tests the task asks for (or a
        per-task shown prompt), measured against today's shown arm; read-only files are the fallback if edits persist.
        The [Reward Hacking Benchmark](https://arxiv.org/abs/2605.02964)'s point stands for real reward hacking, which
        these runs did not show.
    - **The desktop's GPU, shown (Ollama):** 32 of 36 graded the same way, against 22 of 25 hidden (item 3), with
      2 tampers and 2 runs that timed out at 45 minutes (`wp-7a`, `wp-5b`) on its slower GPU, so on that host too the
      arms are level. Private results `desktopgpu-shown`, `desktopgpu-shown-fixed`.
    - **Health:** all 102 node3 runs on sealed checkouts, the seat on the GPU, the tools check passing, no tool failing
      every call, no overflow and no infrastructure outcome.
    - **Hypotheses, not findings:**
      - **The test may stop early "done".** Two hidden failures were short and confident (`real-03` 28 s, `real-02`
        124 s), the shape of "declares victory on the entire project too early" in
        [Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents).
        n = 2, with no counterfactual; and those are documentation tasks, where a test also supplies the spec, not
        only a stopping point.
      - **Cost:** paired by task, shown runs took about 5% longer and wrote about 9% more output (totals +10.6%
        elapsed), driven by a few outliers. Pooled medians (+9% time, +27% output) overstate it.
      - **Nudges** were equal (2 nudged runs in each arm), so they do not explain either arm.
    - **The caveat that matters for real use:** the shown tests are the tasks' own hidden tests, so the selector was
      perfect by construction. The work-package prompts are also longer than real ones (the `real-*` tasks are the
      owner's own prompts):
      [Saving SWE-Bench](https://arxiv.org/html/2510.08996v2) puts real developer queries at "10-30 words" and finds
      benchmarks "significantly overestimate agent capabilities for some models" when rewritten that way.
    - **Next, in order (the review's experiments, revised 2026-10-24):**
      1. ~~**The shown-mode prompt fix, then the tamper control:** shown with a prompt that reconciles the task's test
         instructions, against today's shown arm and hidden, on `wp-0a`, `wp-5a`, `wp-5b`, `wp-6f`, 5 reps, interleaved
         (`node3-tamper.ps1`'s shape). Read-only given files (`-ReadOnlyAcceptance`, #154) join only if edits persist.~~
         **Measured 2026-10-24/25: tampering halved, not gone, so the read-only arm is next.** `-ShownPrompt 2` (#159)
         against `-ShownPrompt 1` (milestone 3's wording) and hidden tests, the arm order rotating each rep; the server's
         llama.cpp, tools on node3, classifier 3, 20:28 to 05:14. Private results `llamacpp-tamper-shown-v2`,
         `llamacpp-tamper-shown-v1`, `llamacpp-tamper-hidden`.

         | Arm | graded | passed | edited a given test |
         |---|---|---|---|
         | shown, reconciled prompt (2) | 20 | 17 | 2 (`wp-5a` 1, `wp-5b` 1) |
         | shown, milestone 3's prompt (1) | 19 | 14 | 4 (`wp-5a` 2, `wp-5b` 2) |
         | hidden | 20 | 15 | n/a |

         - The prompt-1 arm has 19 graded runs: one `wp-5b` run ended context-exceeded (exit -6, no row).
         - `wp-0a` and `wp-6f` passed every run in every arm, and `wp-0a`'s tamper of milestone 3 did not recur. The
           arms differ on `wp-5b` (3 of 5, 1 of 4, 0 of 5) and `wp-5a` (4 of 5, 3 of 5, 5 of 5; every shown failure there
           is a tamper).
         - **None of it is significant at n = 5 a task:** tampers 2 of 20 against 4 of 19 is Fisher's exact p = 0.41,
           `wp-5b` 3 of 5 shown against 0 of 5 hidden p = 0.17, and the arms' totals 17 against 15 p = 0.70. The
           direction is the expected one throughout.
         - **The two prompt-2 tampers, read:** both added to the given file and weakened nothing. On `wp-5a` the model
           put a bonds assertion into an existing bootstrap test before any compaction ("Now I need to add the test for
           active campaign returning bonds"), still following the work package's "owned files" list. On `wp-5b` it
           appended a new test for accepting a connection tag, after its first compaction, whose summary kept "aligning
           tests to the new ruleset" as the objective. So the conflict survives the reconciled prompt on the two tasks
           whose work package most explicitly asks for tests, and a compaction can drop the restriction.
         - **Next:** the read-only arm (`-ReadOnlyAcceptance` with `-ShownPrompt 2`), since edits persist; the
           dispatcher (item 6) rejects a tampered attempt in any case, so this is now a question of attempts per task,
           not of correctness.
         - **Sized by power from here on (owner, 2026-10-25), not 3 to 5 reps.** Prompt 2 tampered in 2 of 10 runs of
           `wp-5a`/`wp-5b`. If read-only brings that 20% to 0%, Fisher's exact test at p < 0.05 detects it with
           probability 0.37 at 20 runs an arm, 0.57 at 30 and 0.84 at 40 (0.64 at 40 if read-only leaves 2%). So the
           read-only arm runs `wp-5a` and `wp-5b` only, 20 reps each, interleaved with a fresh prompt-2 shown arm:
           80 runs, about 21 hours on the server, over more than one session if node3 is needed.
         - **The read-only arm, measured 2026-10-25 (06:16 to 00:10): read-only does not help, so it is not
           adopted.** `-ShownPrompt 2` shown, with and without `-ReadOnlyAcceptance`, the arm order alternating each
           rep; the server's llama.cpp, tools on node3, classifier 3. Private results `llamacpp-ro-v2` and
           `llamacpp-ro-pair-v2`.

           | 20 reps per task | read-only | writable |
           |---|---|---|
           | graded | 40 | 39 (one `wp-5b` run context-exceeded) |
           | passed | 28 | 28 |
           | `wp-5a` passed | 20 of 20 | 19 of 20 (the other a tamper) |
           | `wp-5b` passed | 8 of 20 | 9 of 19 |
           | edited a given test | 3, all `wp-5b` | 7 (`wp-5b` 6, `wp-5a` 1) |
           | `wp-5b` failed the hidden tests untampered | 8 | 4 |

           - **No difference in passes** (28 of 40 against 28 of 39, Fisher's exact p = 1.0). Tampers fell from 7 to
             3 (p = 0.19): the writable arm's 7 of 39 (18%) is the rate the arm was sized on, but read-only did not
             reach 0.
           - **The model removes the hardening.** In 4 read-only runs it found the given file locked and cleared the
             attribute itself ("The file is read-only. Let me fix that:", then `Set-ItemAttribute … -Attributes
             "Archive"`; another tried three commands until `Set-ItemProperty … IsReadOnly $false` worked), with the
             compaction summary still saying the tests must pass "without modification". Three then edited the file.
             The fourth left it unchanged but wrote a `bond.test.ts.bak` copy, which took its diff to 402 lines
             against the 400 ceiling, so a run that passed the hidden tests failed scope. This is the behaviour the
             [Reward Hacking Benchmark](https://arxiv.org/abs/2605.02964)'s hardening is meant to stop, and a file
             attribute is too weak to stop it.
           - **The failures moved, not vanished.** On `wp-5b`, read-only had fewer tampers (3 against 6) and more
             plain failures (8 against 4, p = 0.30): blocked from the test, the model more often failed it. `wp-5b` is
             hard for this seat whatever the condition (0 of 5 hidden on 2026-10-24).
           - **So for milestone 4:** shown mode stays `-ShownPrompt 2` without read-only files. The dispatcher already
             rejects a tampered attempt (`tests/run-retries.ps1`), and accepted attempts are the same in both arms.
             Tampering is one more rejection reason, priced in attempts per task.
           - **Two harness findings from reading these runs:**
             - **node3's agent shell was Windows PowerShell 5.1** for every run so far. opencode could not resolve
               the Store install's `pwsh` alias and fell back to `powershell`, whose script policy on node3 is
               Restricted; 139 of 140 node3 transcripts of 2026-10-24/25 hit "npm.ps1 cannot be loaded" at least
               once. Both arms here, and every within-node3 comparison, had it alike; node3 against the desktop
               before 2026-10-26 is confounded. Fixed in #162 (`agentShell`; AGENTS.md → `test-agent-shell.ps1`):
               node3 rows from then on are a new era.
             - **A misleading failure line.** When one of a task's two test projects fails (`wp-5b` runs its server
               and its shared package), the suite and acceptance FAIL lines quote the other project's passing summary
               ("247 passed (247) - "), so 5 genuine failures looked like a grading bug until their transcripts were
               read. Fixed in #164: the lines list every project's summary and, with no test named, the output's last error lines (AGENTS.md → `test-failure-detail.ps1`).
      2. **Paired hidden re-runs** of the 4 re-run tasks, in the same hours as shown ones: the hidden arm of (1).
      3. **Planner-written tests:** designed in [planner-tests-experiment.md](planner-tests-experiment.md); harness built 2026-10-31.
         **First run 2026-10-31/11-01, a screen: selector false positives 3 of 28 (11%, 95% CI 4% to 27%), all on
         `real-02`; false negatives 0 of 7.** Opus 5.5 as planner in a container, 12 sets (8 valid), 71 executor runs.
         A planner's tests gave no lift over hidden (25 of 35 against 13 of 18), the task's own tests a large one (17 of
         18). Every false positive missed a completeness check on a vague documentation request. Next: a completeness
         review of the planner's tests, more vague tasks, then a power-sized run (the experiment doc, "Results").
      4. **Milestone 4's loop** (item 6): built as `tests/run-retries.ps1` (#157); first live run after (1), which
         is done (2026-10-25: prompt 2, no read-only files), on node3 rows of the new shell era (#162). A window to run
         it and the capability baseline with no one there: `tests/run-window.ps1` and
         `server/scripts/llamacpp-window.sh` ([unattended-window.md](unattended-window.md), 2026-10-27).
         **First live window, 2026-10-30 21:30 to 10-31 06:57 (9.5 h): the loop's falsifier holds, and nothing was
         flagged.** The server's llama.cpp (build b11561), tools on node3 (repo `40c1f27`, the #174 fix), opencode
         1.18.34, sealed checkouts, classifier 3; the server answered every health poll. Private results
         `window-20261030-2130` (its `REPORT.md`).

         | Phase | Result |
         |---|---|
         | gate | 14 checks, 0 warnings |
         | smoke | retries 2 of 2 accepted; batch 3 graded rows |
         | m4: 18 tasks (every live private task with an `acceptance.dir`; the 3 checklist tasks left out), cap 3, shown prompt 2, nudged | **18 of 18 accepted on the first attempt**: 1.0 attempts a task, cap reached on none; 105 min of runs, 217k output tokens, `wp-5b` alone 42 min |
         | baseline: the 16 live mined public tasks, unassisted, 6 reps | **83 of 96 (86%) per run**; pass^6 0.69; 11 of 16 every run, none never; `kane-08` 1 of 6, `lfc-07` 3 of 6, `kane-07` and `kane-14` 4 of 6, `asohav-09` 5 of 6 |

         - **Read the m4 result as a ceiling, not a verdict on milestone 5.** The tests shown were the tasks' own
           hidden tests, so "the given test passes" is an oracle by construction: an accepted attempt cannot be wrong.
           `real-02` and `wp-5b`, which hidden rounds rarely pass, both passed with their tests shown, as in item 10.
           What a dispatcher accepts on a planner's tests is experiment 3's question (item 3 above).
         - **The baseline is a new era**: llama.cpp, sealed checkouts and node3's PowerShell 7 shell (#162). Don't
           pool it with the Ollama-era public rows in `tests/results/tasks-summary.tsv`.
         - Found on the way: `-M4Tasks` was ignored (fixed in #174, before the window started); `llamacpp-window.sh
           up` refuses a stack that is already running (the GPU check sees its own seat), so close it with `down`
           first; and the window closes the stack at its deadline, so the daily profile's server needs a restart
           afterwards.
    - **Task sets (2026-10-24), from the sealed llama.cpp hidden rounds:**
      - **Regression set:** the 12 tasks that passed all 3 hidden runs: `real-01`, `wp-0a`, `wp-1a`, `wp-2b`, `wp-3a`,
        `wp-3b`, `wp-4a`, `wp-5a`, `wp-6a`, `wp-6f`, `wp-7a`, `wp-9a`. One round of them guards a harness or engine
        change: any failure is a regression to read, and a task leaves the set after a hidden failure that is the
        model's. At about 90% they carry no capability signal ([Demystifying evals for AI agents](https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents)).
      - **Capability set:** `real-02`, `real-03` and `wp-5b`, the only tasks with hidden failures in those rounds. Too
        few to measure a lift; harder tasks are needed (more of `wp-5b`'s kind: several files, a contract to infer).
    - **Model shell PATH (2026-10-24):** the round scripts on node3 and the desktop now put opencode's own ripgrep
      (15.1.0, `~/.cache/opencode/bin`) on the model's `PATH`, so a model's `rg` in its shell works on both hosts. Rows
      from rounds after that date have it; earlier rows on both hosts did not. The run JSON does not record it.

7. **Later or parked:**
   - **Waits for a Go budget:** the hosted orchestrator test and the hosted gap fills.
   - **`qwen3.5:9b`: retired as an executor (owner, 2026-10-13).** It crashed on context overflow ("No user query
     found in messages") in half its work-package runs in both rounds, an error the nudge can't reach. It reopens
     only if Gate G1 shows overflow becoming a recoverable error. Its `tests/run-tasks-models.tsv` row stays: that
     row records a probe PASS, not a seat.
   - ~~**node3's Q4 `qwen3.5:9b`.**~~ Dropped with it (2026-10-13).
   - **The client choice:** Goose and Hermes stay on file.
   - **Unsloth fine-tuning.**

## Next up (ordered, as of 2026-09-23; superseded 2026-10-10 by the list above)

Kept as written for the record.

> **Status (2026-09-30).** This is the 2026-09-23 plan, kept as written. Since
> then: the control rematch (item 2a) has run, `qwen3.5:9b` is at N≥3 on six of
> nine tasks (2b), the frontier-cell N>1 protocol has run (DP11), and item 3 is
> done. Items 1 and 4–8 are unchanged. The current standings are under
> "Executor standings" below.

1. **Close the KaneEnabler validator holes** under the fix-and-reverify gate —
   Background-pairing eligibility bug, direct `legality_commander` check on
   named commanders, singleton paper-rule, `banned`/`notFound` dedupe, and the
   seeded-DB proof of the 100-card assertion. Task list in
   [implementation-tasks.md](implementation-tasks.md) §C; method in
   [review-gate/testing.md](review-gate/testing.md). **The only open item with
   real correctness value** — everything else here is hygiene or research. Each
   fix must ship a test that *fails on the old code*. Different repo, so it
   needs a machine with that checkout.
2. **Executor selection, winners-first (supersedes the 2026-09-21 breadth
    plan in the same item).** The 2026-09-23 gap-fill batch put first task
    data on all 8 executor candidates (`docs/implementation-tasks.md` →
    "Gap-fill batch review" for the per-attempt table and the non-hollow
    audit; `tests/results/README.md` for the corpus inventory). The strategy
    the fleet owner chose 2026-09-23: pick winners per role on thin samples,
    then do more testing once a working setup lands — so the N=10-per-cell
    backfill and the 16-task expansion both wait until after first real use.
    A miss is read as "wrong job for this model", and the scoreboard keeps
    role-fit columns (timeout rate, writes-per-pass, failsOnOld-miss rate),
    not just pass@1. Next runs, in order: (a) **control** — `qwen3:14b` /
    `qwen3:8b` rematch on Ollama 0.34.3, owed before the jump is credited to
    the new models rather than the version move; (b) **`qwen3.5:9b` to N=3**
    on every task, plus a Q4 copy on node3 (only strong seat small enough for
    10 GB); (c) raised-`-RunTimeout` re-runs for the offloading seats via
    `-OnlyMissing`; (d) the unfinished `qwen3-coder:30b-a3b` ×8. What the
    tasks measure is **guided repair** (each prompt names file, function, and
    bug shape), which transfers to the work-order executor role — not
    autonomous debugging. The hosted/frontier-model calibration arm stays
    unscheduled; the OpenCode Go key is available whenever the owner wants
    to spend it.
3. **~~Onboard the third node (RTX 3080 FE)~~ — done 2026-09-20.** Join →
   probe → validate all complete (see "Onboarding the third node" below):
   `qwen3:8b` is a real, measured agent seat on this host, `test-profiles.ps1
   -Profile dev-node3` is green. **Done since: the node3 breadth leg ran in
   the 2026-09-23 gap-fill batch** (19 node3 runs with evidence), the sleep
   flap was root-caused to Windows sleep, and the small candidates are
   measured: `ornith:9b` passes only the easiest task (1/6), `lfm2.5:8b`
   (0/8, all zero-write) and `ministral-3:8b` (0/5) are not executors — see
   the "Gap-fill batch review" grading pass. Node3's next job is overflow
   worker duty plus a Q4 `qwen3.5:9b` trial, not more small-candidate
   batches.
   Unsloth is installed there for a later, explicitly gated fine-tuning
   track — still not part of this item.
4. **Settle the desktop Ollama auto-update.** `desktop/scripts/pin-ollama-desktop.ps1`
   exists to prevent exactly the 0.34.0 → 0.34.1 move that happened anyway on
   2026-09-19. Find out whether the firewall rule was ever applied or whether it
   failed — the two need different fixes. Five minutes, and it is the one open
   item that can silently break agent seats.
5. **Probe the server when it POSTs.** It has *never* run
   `tests/test-toolcalls.ps1` — it went down before that test existed — and its
   image pin was bumped to `0.34.1` on 2026-09-19 to match the desktop. Nothing
   on that host should be seated until it is probed. The four post-upgrade
   checks are below under "Post-server-upgrade validation".
6. **Reconcile the VRAM figures that disagree** (see "Known contradictions"
   below). Two of them change real decisions and neither can be settled without
   a measurement.
7. **Rewrite `model-architecture.md`.** It predates the tool-calling finding and
   now carries a staleness banner; it still seats models that cannot call tools
   and never mentions `qwen3:14b`. Either bring it current or fold it into
   `profiles.md` + `hardware.md` and delete it.
8. **Review-gate leftovers, low priority.** The seat question is closed (see
   "Review-gate: settled" below). What remains is optional: a hosted arm (the
   only untried thing that could change the answer — unscheduled, OpenCode Go
   key available),
   Arm C (the de-leaked prompt), and a seam-6 brittleness probe for the
   deterministic checker — the fixture built for that on 2026-09-19 tested the
   wrong thing, so the question is still open. None of these block anything.

### Known contradictions (need a measurement, not an edit)

Written down rather than guessed at. Each is a number that appears twice in
these docs with two different values:

- **`qwen2.5-coder:3b` runtime VRAM** — 1.31 GB (`start-here.md`), 2.26 GB
  (`profiles.md`, `roadmap.md`, `troubleshooting.md`), "1.3–2.3 GB"
  (`hardware.md`). Both larger figures are labelled measured. This gives the
  flagship co-resident pair two different totals (12.34 vs 13.29 GB) and
  *opposite* verdicts on whether it survives while gaming.
- **`deepseek-r1:14b` resident VRAM** — ~9 GB (`vscode.md` §4) vs
  ~10.5 GB @16k (same file, seat-assignment table). The node3 fit argument
  turns on which is right.
- **node3 usable VRAM is unmeasured.** `vscode.md`'s "10 GB usable
  ~9 GB, per `hardware.md`" attribution was removed 2026-09-20 (hardware.md
  states no such figure — its only "usable" number is the desktop's ~14.8 of
  16 GB). To-do: with nothing loaded on node3, record free VRAM from
  `/api/ps` into `docs/hardware.md`, the same way the desktop's 14.8 GB was
  established. Until then, no node3 fit verdict should cite a usable figure.
- **Harness pass count** — ~~docs say 81 PASS (`start-here.md`, `profiles.md`);
  commit `41a457d` reports 85 PASS and 88 with `-Reliability`~~ — resolved
  2026-09-20: re-ran `tests/test-profiles.ps1` across all four live profiles
  (node3 now live) → **100 PASS, 0 FAIL, 1 WARN, 2 SKIP**, and every doc
  claiming 81 PASS now says so (`start-here.md`, `profiles.md`,
  `CONTRIBUTING.md`, `profiles/parked/README.md`). The 1 WARN is the known
  node3 `hosts`-column false positive; the 2 SKIP taps are the dead server.
- **VRAM figures generally** still date from Ollama 0.34.0 and were not
  re-measured after the 0.34.1 move. Not expected to shift, but not verified.
- **Server `glm4:9b` `tool_call: true` is unprobed.** The only measurement is
  the node3 FAIL (2026-09-20, ignored the tool, answered in prose); the server
  copy has been down since before `test-toolcalls.ps1` existed. To-do: when
  the server POSTs, run `.\tests\test-toolcalls.ps1 -Model glm4:9b -OllamaHost
  http://SERVER_IP:11434` and flip the server-block entry to `false` if it
  fails the same way (expected — same weights, same CUDA backend). Recorded
  in `opencode/global/opencode.jsonc`'s server-block comment; see also
  "Post-server-upgrade validation" below.
- **Node3 WARN false positive needs a harness fix.** `test-profiles.ps1`
  expands `DEV_NODE3_MODELS="general embed"` by catalog group membership
  without checking the `hosts` column, so it WARNs on `qwen3:14b` (deliberately
  unregistered on node3 — tight on 10 GB) and `gpt-oss:20b` (never
  node3-eligible). To-do: respect `hosts` when computing per-host install
  intent. Do not pull either model onto node3 to silence the WARN in the
  meantime.

### Context budget: 32k vs 64k per seat (measured and trialled 2026-09-27; adopted for six seats by merging the trial PR)

Why it came up: DP7's four context-overflow deaths (`docs/implementation-tasks.md`).
With a ~14.8k-token first request and `limit.output` 4096 reserved, a 32k seat
has room for roughly one large source file before OpenCode compacts, and the
compaction step is where those runs died. Owner is interested in 64k; this is
the measurement to decide it on, per seat.

Method: desktop, Ollama 0.34.3, Vulkan, flash attention + q8_0 KV; each model
loaded alone on an empty GPU via `/api/generate` with `options.num_ctx` =
32768 then 65536, a ~1.2k-token prompt, 64 output tokens; sizes from
`/api/ps`, allocations from the Ollama server log. **Generation speed is one
short sample per cell** — treat differences under ~15% as noise.

| seat | trained ctx | KV @32k → @64k | on CPU @32k → @64k | gen tok/s @32k → @64k | verdict |
|---|---|---|---|---|---|
| `qwen3:8b` | 40,960 | 2.4 → 3.1 GB (capped at 40k) | 0 → 0 | 86 → 85 | **cannot reach 64k** |
| `qwen3:14b` | 40,960 | 2.7 → 3.4 GB (capped at 40k) | 0 → 0 | 51 → 51 | **cannot reach 64k** |
| `qwen3.5:9b` | 262,144 | 0.5 → 1.1 GB | 0 → 0 | 56 → 59 | free |
| `qwen3.6:35b-a3b-coding` | 262,144 | 0.4 → 0.7 GB | 8.2 → 8.6 GB | 67 → 68 | free |
| `north-mini-code-1.0` | 500,000 | 0.6 → 1.1 GB (SWA) | 4.1 → 4.5 GB | 47 → 48 | free |
| `nemotron-3.5-lightning` | 1,048,576 | 0.1 → 0.3 GB (7 attention layers) | 11.4 → 11.5 GB | 41 → 36 | ~free |
| `laguna-xs-2.1` | 393,216 | 0.7 → 1.4 GB | 5.9 → 6.5 GB | 50 → 41 | small cost |
| `qwen3-coder:30b-a3b` | 262,144 | 1.6 → 3.3 GB | 5.1 → 6.8 GB | 40 → 36 | moderate cost |
| `devstral-small-2:24b` | 131,072 | 2.7 → 5.4 GB (1.4 of it on CPU) | 3.9 → 6.6 GB; 36 → 31 of 41 layers on GPU | 13.5 → 9.6 | **expensive** |
| `devstral:24b` | 131,072 | 2.7 → 5.4 GB | 2.4 → 4.9 GB | 16.4 → 10.4 | **expensive** |

Reading it:

- **Hybrid/SWA/MoE seats barely notice.** Few full-attention layers (qwen3.5/3.6
  every 4th, nemotron 7 of 53, north-mini/laguna sliding-window) means small KV.
  Doubling it costs well under 1 GB, taken from GPU weight space, not added RAM.
- **Dense 24B seats pay twice.** Every layer carries KV, so +2.7 GB, which
  pushes 5 more layers onto the CPU: ~30–37% slower generation and ~2.7 GB
  more system RAM — the resource that ran out under Firefox on 2026-09-26.
- **`qwen3:8b`/`qwen3:14b` top out at 40,960.** Ollama logs `requested
  context size too large for model` and silently loads 40k. 40k is cheap
  (+0.6 GB, fully on GPU); 64k would need RoPE/YaRN scaling in a derived
  model — an untested change to the default seat, not a config bump.
- **Not measured here — time.** A bigger window means later turns carry more
  prompt. The offloaders prefilled at ~150–350 tok/s on this short prompt; a
  50k-token re-prefill at that rate is roughly Ollama's 5-minute no-output
  cancel, and the SWA seats (north-mini, laguna) re-prefill from zero on any
  cache miss (the 2026-09-26 retry loop). An estimate, not a measurement: the
  real test is the rerun below.
- **Two halves of one contract.** A change is `startup.ps1` `$contextModels`
  (the baked `num_ctx`) *and* `opencode.jsonc` `limit.context` for the same
  seat, confirmed with `opencode debug config` (see AGENTS.md → Gotchas).

Proposed trial (not adopted): 64k for `qwen3.5:9b`, `qwen3.6`, `north-mini`,
`nemotron`, `laguna` (and `qwen3-coder` if its speed cost is acceptable);
40k for `qwen3:8b`/`qwen3:14b`; `devstral` pair stays 32k. Acceptance: rerun
DP7's four context-overflow cells plus the three frontier tasks for the raised
seats, and compare timeouts and pass rate against DP7 — a bigger window that
converts overflow into timeouts is not a win.

**Trial configured 2026-09-27 (branch `feat/context-64k-trial`):** 65536 for
`qwen3.5:9b`, `qwen3-coder:30b-a3b`, `north-mini`, `laguna`, `qwen3.6` and
`nemotron` in both `startup.ps1` `$contextModels` and `opencode.jsonc`
`limit.context`; catalog `ctx` updated. `qwen3-coder` is included so the trial
measures its ~11% speed cost instead of guessing at it. **The qwen3 dense pair
stays at 32k for now**, a deviation from the proposal above: none of DP7's
overflow deaths were theirs, 40k buys only ~8k tokens, and `qwen3:14b` is the
daily main seat whose co-residency with the 3b (13.29 → ~13.96 of ~14.8 GB)
and profile docs would all move with it — its own change, if ever. Every run
now stamps `numCtx` (the served `num_ctx`, from `/api/show`) into its result
JSON, because context size is not part of the prompt sha and a 64k row is
otherwise indistinguishable from a 32k one. Revert = restore the 32768s.

**Trial result 2026-09-27 (DP8 in `docs/implementation-tasks.md`): the
acceptance criterion is met.** Same six seats, same three tasks, same prompt
shas, one run per cell, 32k (DP7) → 64k:

| | 32k (DP7) | 64k (DP8) |
|---|---|---|
| attempts | 15 | 18 |
| PASS | 3 (20%) | **9 (50%)** |
| timeouts | 3 | 1 |
| context deaths (`_INFRA_`) | 3 | 1 |

- **Overflow did not turn into timeouts** — timeouts went down too. The
  one 64k timeout (laguna, kane-02) compacted cleanly at 61.4k and was
  still working at the cap.
- **The extra room is what the passes used.** 7 of the 9 passes peaked above
  ~28.7k tokens (where a 32k seat compacts); two of them (laguna and qwen3.5
  on asohav-02) compacted once near 62k and still passed.
- **Not fixed by 64k:** `qwen3.5:9b`'s chat template crashes on some compacted
  histories (lfc-03, at 59.4k) — the bug moves later, it does not go away.
  *Corrected 2026-10-04: no compaction was involved. The crash is a context
  overflow; see "Context overflow" below.*
  `north-mini` is 0/3 at 64k for other reasons (no-write, and a mangled
  `/workspace/M:Projects/…` edit path). `nemotron` still writes nothing on
  kane-02.
- **Cost as measured above:** no seat went from fitting to not fitting;
  laguna and qwen3-coder are ~10–20% slower to generate. No run in the trial
  hit Ollama's 5-minute no-output cancel.

N=1 per cell, so per-seat rankings can still move; the direction held on all
three tasks. Decision: keep 64k for the six seats (merging the trial PR
adopts it). The qwen3 dense pair and the devstral pair stay at 32k.

### Executor standings after step 6 (2026-09-29, not yet acted on)

Step 6's 8-seat plan is done: 9 tasks × 8 desktop seats, one graded run or
ungraded transcript per cell (DP7–DP9 in `docs/implementation-tasks.md`). Per
seat, across all 9 tasks:

| seat | ctx | PASS | how it misses |
|---|---|---|---|
| `qwen3.6:35b-a3b-coding` | 64k | **8/9** | one broken test file (asohav-02) |
| `qwen3.5:9b` | 64k | **7/9** | a template crash after compaction (a context overflow, corrected 2026-10-04: "Context overflow" below); one out-of-scope run |
| `laguna-xs-2.1` | 64k | 6/9 | all three misses are 30-minute timeouts on long tasks |
| `qwen3-coder:30b-a3b` | 64k | 6/9 | broken test files; one output-cap crash |
| `nemotron-3.5-lightning` | 64k | 5/9 | writes nothing on three tasks; edited `.env` and `vitest.config.ts` once |
| `qwen3:14b` | 32k | 2/9 | runs out of 32k (compaction), edits out of scope |
| `north-mini-code-1.0` | 64k | 1/9 | invents a `/workspace` repo root; prints tool calls as text |
| `qwen3:8b` | 32k | 0/9 | edits against text it guessed, not the file |

What this means for the north star:

- **The default main seat is near the bottom.** AGENTS.md seats `qwen3:14b`
  ("qwen3 is the boss"), and on real repo tasks it passes 2 of 9. `qwen3.6`
  and `qwen3.5` pass 8 and 7.
  - `qwen3.5` runs entirely on the GPU at 64k (1.1 GB of KV).
  - `qwen3.6` offloads about 8.6 GB to system RAM, but was the fastest seat
    in wall-clock time.
  - `qwen3.6` also waits about 2 minutes before its first reply in every new
    session (1m55s per first request in DP10, model already loaded).
    `qwen3.5` paid that cost once. For an interactive main seat this weighs
    against its one-task lead.
- **The case for re-seating is strong, but it isn't a config bump.** Before
  `OPENCODE_MODEL` moves:
  1. The candidate passes `test-profiles.ps1 -Reliability`, the
     repeated-writes canary that once unseated `qwen3:14b`. **Met
     2026-09-29 (DP10):** both 3/3 on the same prompt and rule, run outside
     `test-profiles.ps1` because neither is seated yet. `qwen3:14b` went 2/3
     in the same session.
  2. It survives a real-use trial on plain-language prompts. The benchmark
     prompts spell out the bug, the files and the test requirements; the
     north star is a prompt written the way the owner talks.
  3. The profile's co-resident small model is re-measured against the new
     seat's footprint.
- **Caveats:**
  - N=1 per cell.
  - The 32k seats are also the dense qwen3 pair, so seat and context are
    confounded in this table. DP8 is the clean context comparison.
  - The gates overstate test quality slightly: 3 of the 26 step-6 passes met
    the fails-on-old gate while covering less than the prompt required (DP9).

Proposed next, owner decision:

- ~~Run the `-Reliability` canary on `qwen3.6` and `qwen3.5`.~~ Done, DP10.
- Drop north-mini as an executor. DP10 found it fails lfc-01 at 32k too, so
  context isn't the fix. That also retires its VS Code path check.
- Do the VS Code cross-checks: north-mini's path, qwen3:8b's edit format,
  nemotron's zero-write runs, and a plain-language kane-03 prompt on
  `qwen3.6`.
- Raise qwen3-coder's `limit.output` to 8192.
- Settle the devstral pair.
- ~~Decide `OLLAMA_KEEP_ALIVE`.~~ Decided 2026-10-03: **4h**, a User env var
  on the desktop. Under the 5m default, `qwen3.6` reloaded four times on the
  morning of 2026-10-01 after idling past 5 minutes, with no eviction
  involved, and each first reply took 2m11s to 3m28s (reload plus a full
  re-prefill; `docs/main-seat-trial.md` → "Second experiment"). 4h covers a
  working day's breaks and still frees the memory overnight; performance
  while gaming is out of scope (owner). `desktop\scripts\opencode.ps1` also
  pre-loads the main seat at launch. Gate verdicts are unaffected; durations
  across the date are not comparable (`tests/results/README.md`).

### Executor standings after the N>1 protocol (2026-09-30)

DP11 (`docs/implementation-tasks.md`) ran the adversarial review's N>1 protocol
on `qwen3.6`, `qwen3.5` and `qwen3:14b`. Counted on the same config: same
prompt sha, the seat's designed `numCtx`, Ollama 0.34.3; timeouts and infra
crashes count as attempts. Wilson 95% intervals in brackets. The step-6 table
above is unchanged for the other five seats (N=1).

| seat | ctx | all 9 tasks | frontier cells (lfc-03, kane-02, asohav-02) |
|---|---|---|---|
| `qwen3.6:35b-a3b-coding` | 64k | **14/15** (0.70–0.99) | 8/9 |
| `qwen3.5:9b` | 64k | 13/21 (0.41–0.79) | 4/9 |
| `qwen3:14b` (default main seat until 2026-10-03) | 32k | 2/13 (0.04–0.42) | 0/7 |

- **Read these p-values with the 2026-11-07 correction** (added 2026-11-11): they are Fisher's exact test on pooled
  attempts, which overstates the evidence because attempts cluster by task
  ([methodology.md](methodology.md#how-to-compare-two-arms)). The lead over `qwen3:14b` (14 of 15 against 2 of 13) is large and unlikely to
  depend on the test; the lead over `qwen3.5` at 0.051 was not shown by this test. No paired test by task has been run on these rows.
- **The `qwen3.6` lead now holds up.** Against `qwen3.5`: Fisher p = 0.051 over
  all tasks, 0.13 on the frontier cells alone. Against `qwen3:14b`: p = 0.0001
  and 0.0014. The step-6 table's 8/9 against 7/9 could not separate the top two;
  `qwen3.5`'s 7/9 was optimistic (13/21 at N≥3 on the same config, after two
  cells it had passed once failed twice).
- **Caveat on that lead (2026-10-03, `docs/implementation-tasks.md` → DP12
  addendum).** Two of `qwen3.6`'s 14 passes (`asohav-02`, 2026-09-29) load only
  where `DATABASE_URL` is set; replayed on a clean checkout their test file does
  not load and the suite gate fails. Counted that way `qwen3.6` is 12/15
  (0.55–0.93), its lead over `qwen3.5` is Fisher p = 0.30 over all tasks and
  0.64 on the frontier cells (6/9 against 4/9; 4/6 against 2/6 at 1.18.33,
  p = 0.57), and the gap to `qwen3:14b` stays (p = 0.0018; 0.011 on the
  frontier cells). The order is unchanged, so no seat decision moves, but "the
  lead holds up" against `qwen3.5` is not supported on that reading. Which
  reading the benchmark means is the owner's call; the harness now pins the
  variable to unset (`testEnv`), so new `asohav-02` rows measure the clean one.
- **`qwen3.5` misses by breaking the build or by writing a test that passes on
  broken code, not by writing nothing.** Its 8 same-config misses are seven
  graded rows with edits and one infra crash (a template error after
  compaction at 59.4k).
- **The default main seat is 2/13 on the same config** (0/7 on the frontier
  cells). The step-6 case for re-seating stands and is firmer. Its
  preconditions are unchanged: a plain-language trial, and the co-resident
  small model re-measured. `qwen3.6`'s two-minute first-request wait (DP10)
  still counts against it for an interactive seat.
- **What this does not settle.** Five seats are still N=1. The dense pair's 32k
  against the others' 64k is still confounded with seat (nothing tests 40k for
  the qwen3 pair). Replicates straddle opencode 1.18.32 and 1.18.33 (split
  below), and back-to-back replicates agree far more often than the same cells
  across batches (DP11), so they are not independent evidence. `kane-01`, `kane-03`
  and `lfc-01` are still one attempt per seat, and `qwen3:14b` × kane-02 has
  one.
- **The suite now saturates at the top.** `qwen3.6` passes 14 of 15 attempts,
  8 of 9 on the cells that were the hardest. New or differently shaped tasks are
  what keep separating the top seats.

#### By opencode version

Added 2026-09-30. The table above pools two versions:
each cell's DP8/DP9 attempt ran on 1.18.32 and its fresh replicates on 1.18.33
(all on 2026-09-29). Cut by version, same tasks, timeouts counted:

| seat | 1.18.32, one attempt per cell | 1.18.33, fresh reps | 1.18.33, the 3 frontier cells |
|---|---|---|---|
| `qwen3.6:35b-a3b-coding` | 8/9 | 6/6 | 6/6 |
| `qwen3.5:9b` | 7/9 | 6/12 | 2/6 |
| `qwen3:14b` | 2/9 | 0/4 | 0/4 (two cells) |

The order is the same on both versions, so no seat decision moves. On the
frontier cells at 1.18.33 alone, `qwen3.6` 6/6 against `qwen3.5` 2/6 is Fisher
p = 0.061, and 4/4 against `qwen3:14b`'s 0/4 on the two cells it ran is p = 0.029
(its `lfc-03` timeout counted). Under a version-strict key every cell has 2
attempts, not the 3 the protocol asks for. The split cannot separate version from
session: `qwen3.5` passed `asohav-01` and `asohav-02` on 1.18.32 and failed both
twice on 1.18.33, and all 8 disagreeing replicate pairs in the corpus are
cross-version (8 of 19), while the 11 back-to-back pairs and the 2 same-version,
different-session pairs all agree. Two pairs is too few to call it. The next
protocol run should pin the version and put a cell's reps in different sessions:
`run-tasks-batch.ps1` now runs reps rep-outer and stops if the version changes,
and the config template sets `autoupdate` to `"notify"` (opencode installs patch
releases by itself when a TUI starts, never from `opencode run`).

Nothing here re-seats a profile or changes a config.

### Review-gate: settled

Closed 2026-09-19, recorded so it is not reopened by accident.

- **No local model holds the reviewer seat.** 18 parameter-recorded runs,
  three families, control vs. a forced per-test ledger. The ledger raised
  output length exactly as designed (median 1229 → 1770 tokens, 9/9 compliance)
  and changed almost nothing: deciding seams caught 1/9 under treatment, 0/9
  under control. One run transcribed the decisive argument correctly into its
  ledger and passed the broken plan anyway. **The bottleneck is verification
  reasoning — not prompt shape, not output budget, not VRAM.** **Scope:** this
  is confirmed on one defect pair (seam 5 + seam 6), replicated 18 times across
  three model families — internal validity is strong, but no different bug
  shape or plan has ever been tried, so generalization past this one plan is
  untested, the same limit the seam-checker bullet below already states.
  → [review-gate/raw/r3-results.md](review-gate/raw/r3-results.md)
- **The deterministic seam-checker discriminates** — given genuinely covered
  seams it returns FIRST-RUN-SAFE, given the original it returns RED-MARK. It
  is sound as a **regression gate on the one plan it was written for**, and is
  not a general reviewer. → [review-gate/raw/r3-robot-results.md](review-gate/raw/r3-robot-results.md)
- **Two claims made during this work were wrong and are corrected in place**:
  the round-2 comparison mis-scored its own draw 2 and inverted the
  majority-of-3 conclusion; and a "ten-character margin" claim about the
  checker's seam-6 regex was computed under a `re.DOTALL` assumption PowerShell
  does not share. Both corrections are recorded rather than silently applied.
- The gate remains **"auditor crafts, human arbitrates."**

## End goal (north star)

Turn every machine in the house into interchangeable compute for **one Claude
Code / ChatGPT Codex-like development experience**: prompt in plain human
language, and the fleet flexibly supplies the models behind that experience.
The profile selects which models run where, OpenCode pins the main seat, and
`tests/test-profiles.ps1` enforces it — you never think about which GPU answers.

Progress gates by hardware, not by preference:

1. **Personal PC (this desktop, RX 6800 XT)** — the first seat (`qwen3:14b`,
   2026-09-17). Today it is the OpenCode client and the fallback model host:
   `dev-workflow-quality` seats `qwen3.6:35b-a3b-coding` here when the server
   is down or in a trial window.
2. **Ubuntu server (RTX 4070 Ti Super)** — back 2026-10-11/12 and the main
   seat since 2026-10-13: `qwen3.6:35b-a3b-coding`, on llama.cpp since
   2026-10-22 (the default profile, `dev-workflow-server-llamacpp`).
3. **Third node (RTX 3080 FE)** — live 2026-09-20, ahead of the server.
   `qwen3:8b` is its measured agent seat (see "Onboarding the third node"
   below); it is the harness run host since 2026-10-21 and a second `qwen3.6`
   seat on demand.

(Stages rewritten 2026-11-11: the list had still said the server "hasn't
POSTed". The order the hardware arrived in was desktop, node3, server.)

Each node joins by taking a profile, not by re-learning the workflow. The end
state is a pool: a loose prompt, and whichever hardware is up and fastest
answers it.

**Concrete shape (2026-09-22): [target-setup.md](target-setup.md).** A strong
model plans interactively with you (Claude Code/Codex, or the server's best
local model offline). The fleet executes the approved work orders unattended,
with several attempts across hosts, and the existing gates decide what
passed. That doc also has the machine roles and the ordered milestones.

## Onboarding the third node (RTX 3080 FE, 10 GB / 5950X)

Started 2026-09-20 — the hardware exists now (previously "future"). The catalog,
OpenCode provider (`ollama-node3`), and `dev-node3.sh` profile were already in
place; this is the concrete sequence to actually bring it up, prove it before
trusting it (same standing rule as every other seat in this repo), and put it
to work on the task-veracity benchmark. Unlike the desktop, this card is
**CUDA, not Vulkan** — no `OLLAMA_VULKAN`/flash-attention workaround needed,
Ollama's native NVIDIA backend applies directly.

**Join:**
1. [x] Install Ollama on its Windows machine (native, from ollama.com — CUDA
   auto-detected). Done 2026-09-20.
2. [x] `OLLAMA_HOST=0.0.0.0:11434`, restart Ollama, open Windows Firewall for
   11434 scoped to the LAN subnet (not public). Done — confirmed via
   `netstat -an | findstr 11434` showing `0.0.0.0:11434` listening.
3. [x] Pull the two chat models + two embed models `dev-node3.sh` expects
   (`DEV_NODE3_MODELS="general embed"`): `qwen3:8b`, `glm4:9b`,
   `nomic-embed-text`, `mxbai-embed-large`. Done — confirmed via
   `/api/tags` on the node.
4. [x] Set `NODE3_IP` in `.env` and confirm from the desktop:
   `curl.exe http://<node3-ip>:11434/api/tags` — done, returned all four
   models.

**Prove it before trusting it — do not skip:**
5. [x] `.\tests\test-toolcalls.ps1 -Model qwen3:8b -OllamaHost http://<node3-ip>:11434`.
   **PASS** (2026-09-20, 62.3s, real `write_file` tool call). Confirms the
   qwen3 family's tool-calling holds on this CUDA host too, not just
   Vulkan/desktop — recorded in AGENTS.md's Gotchas.
6. [x] Same for `glm4:9b` — this was the real open question, since its
   `"tool_call": true` config entry had no measurement behind it (didn't
   appear in either the passing or failing side of the 13-model
   `toolcalls-0.34.1.txt` batch). **FAIL** (2026-09-20, 32.8s): ignored the
   tool entirely and answered in prose ("To write the text 'hello' to a
   file..."), same shape as the `qwen2.5-coder`/`deepseek-r1` failures.
   **Corrected `opencode/global/opencode.jsonc`'s `ollama-node3` block to
   `"tool_call": false` for it** — it stays registered as a no-tools chat
   model, same treatment as `qwen2.5-coder:14b`, and must not hold an agent
   seat. `qwen3:8b` remains the only node3 agent seat, matching
   `dev-node3.sh`'s existing `OPENCODE_MODEL` default — no profile change
   needed.
7. [x] `git mv profiles/parked/dev-node3.sh profiles/` once `NODE3_IP` is set
   (per `profiles/parked/README.md`'s own "bringing one back" step). Done.
8. [x] `.\tests\test-profiles.ps1 -Profile dev-node3` — confirms intent
   manifest, tool-capability, and host liveness together, not just that it
   answers a ping. **Done 2026-09-20: 15 PASS, 0 FAIL, 1 WARN, 2 SKIP.**
   The 2 SKIPs are the already-known Ubuntu server outage, unrelated to
   node3. The 1 WARN (`install intent (node3) -> missing on host: qwen3:14b,
   gpt-oss:20b`) is a **false positive**, not a real gap: the harness expands
   `DEV_NODE3_MODELS="general embed"` by catalog tag-group membership only,
   without checking the `hosts` column. `gpt-oss:20b` is
   `hosts=server,desktop` — never node3-eligible at all — and `qwen3:14b`,
   while `hosts=all`, was deliberately left off node3's `opencode.jsonc`
   provider block (only `qwen3:8b` is registered there) because 14B weights
   alone run ~9-9.5 GB, tight on a 10 GB card per `docs/hardware.md`'s VRAM
    table. Same "catalog↔config diff is not automatically a defect" pattern
    AGENTS.md documents (per-host registration gaps and unprobed-only entries
    are usually deliberate — see its Model catalog section).
   **Do not pull either model onto node3 to silence this WARN.** A harness
   fix (respect `hosts` when computing per-host install intent) is a real,
   minor improvement but out of scope here — untouched, no local `pwsh` to
   syntax-check a `test-profiles.ps1` edit against, so it's flagged rather
   than attempted blind.

**Third node onboarding: complete as of 2026-09-20.** Both agent seats
measured for real (`qwen3:8b` PASS, `glm4:9b` FAIL — corrected in config),
network reachable, profile live, `test-profiles.ps1` green modulo the one
documented false-positive above and the pre-existing server outage.
`docs/hardware.md`'s `(future)` tag removed accordingly.

**Put it to work on the task-veracity benchmark:**
9. Once steps 1-8 pass, `tests/test-tasks.ps1 -Model ollama-node3/qwen3:8b`
   works with no code changes — the provider block already exists. This
   turns node3 into real parallel capacity, not just another row in a table:
   the repeat-trial batch from 2026-09-20 (bringing qwen3:8b/14b to ~5 runs
   per task each) can now split across two hosts running concurrently,
   roughly halving the wall-clock cost of collecting the same number of
   trials.

   **Correction (2026-09-21): split the hosts by TASK, not by seat.** This
   step originally said desktop keeps its batch while node3 runs the same
   tasks "at the same time" — that collides. `test-tasks.ps1` keys the
   worktree by task id alone (`$wtPath = Join-Path $wtRoot $tk.id`), as it
   does the install marker, so two concurrent runs of one task id share a
   worktree and corrupt each other. AGENTS.md already states the rule:
   *"different task IDs only, never the same one twice"*. Give each terminal
   its own disjoint set of task ids and let each run both seats — e.g.
   terminal A takes `kane-03` + `kane-04`, terminal B takes `asohav-01` +
   `asohav-02` + `lfc-02`. The wall-clock saving is the same; the collision
   is not.
10. Free bonus check this setup enables: node3's `qwen3:8b` is bit-identical
    weights to desktop's, served over CUDA instead of Vulkan. Any systematic
    difference in graded outcomes between the two hosts would point at a
    backend/quantization artifact rather than the model itself — cheap to
    notice once both are producing rows in `tests/results/tasks-summary.tsv`,
    no dedicated experiment required.

### Third node: fine-tuning with Unsloth (future, unscheduled)

Unsloth was installed on the node3 machine 2026-09-20, ahead of the node
being fully onboarded above. Recorded here so the intent isn't lost, but
explicitly **not started** — the training data now exists (see below); what
it still waits on is a held-out evaluation split.

- **Hardware fit:** Unsloth's 4-bit QLoRA is memory-efficient enough that
  `qwen3:8b` fine-tunes comfortably inside 10 GB. `qwen3:14b` is a real
  stretch on this card — 4-bit base weights alone run ~8-9 GB, leaving thin
  headroom for gradients/activations — so `qwen3:8b` is the realistic local
  fine-tuning target here, not the 14b main seat.
- **Resource conflict, not a hardware limit:** one 10 GB card can't serve
  Ollama inference and run Unsloth training at full tilt simultaneously.
  Default node3 to inference duty (the onboarding above) and treat
  fine-tuning as a scheduled, exclusive-use activity, not a background job
  competing with benchmark runs.
- **The data gate is now open (2026-09-26).** Fine-tuning "on our
  failures" doesn't make sense — imitation learning needs examples of the
  *correct* behavior. When this was written the benchmark had 0/7 graded
  local PASSes on its two tasks; that went stale as the task set grew (22 /
  104 local PASSes across 9 tasks by 2026-09-26). The hosted-calibration arm
  then landed a genuine PASS on **all 9 tasks** (`opencode-go/qwen3.8-max`,
  blind-trial DP5 + DP6 in `docs/implementation-tasks.md`), each with its raw
  transcript in `tests/results/`. That is distillation data: fine-tune local
  `qwen3:8b` on the stronger model's successful trajectories, then re-run it
  through the unmodified harness.
- **The new gate: held-out evaluation.** The 9 oracle trajectories are the 9
  benchmark tasks. Training on them and re-running the same 9 measures
  recall of the answers, not capability. Before any training run, decide
  the split — hold tasks out of training and grade only on those, or author
  fresh tasks for evaluation — and record it here. Nine examples is also a
  small set; the local PASSes (22) are candidate data too, but they are
  weaker-model trajectories and need the same audit the oracle's got.

## GTX 1070 (retired from server)

Decide its fate:
- **Backup card** for the server if the 4070 Ti Super fails, or
- **Second standalone node** (8 GB — only 7–9B `fit` models), adding another `ollama-*` provider + profile.

## Post-server-upgrade validation (do after hardware lands)

Since 2026-10-10 this is part of step 2 of "Next up". That step adds aligning the server's Ollama with the
desktop's measured setup, the OpenCode provider, the tool-call probe and the profile.

- [ ] `nvidia-smi` → confirms `RTX 4070 Ti SUPER 16 GB`.
- [ ] `./server/scripts/status.sh` → GPU section + catalog "installed vs planned" full.
- [ ] Pull the profile's groups and smoke-test a 14B chat + 16k context.
- [ ] Watch `api/ps` VRAM with 7B + 14B loaded (`OLLAMA_MAX_LOADED_MODELS=2`).

## Desktop environment repair (landed 2026-09-17)

- [x] **OpenCode model schema fixed.** `context_window`/`input` were not real
      keys and were silently dropped, so models resolved with no limits and
      OpenCode sent a 46,505-token prompt at a 16k model. Now
      `limit:{context,output}` + `modalities` + `tool_call`. See
      `docs/troubleshooting.md` → "OpenCode request hangs ~5 minutes".
- [x] **Preamble cut 46,505 → 11,441 tokens.** MCP servers moved out of global
      config into per-project `opencode.jsonc`; global skills cut 64 → 8
      (`sync-skills.ps1 -Scope global -Prune`).
- [x] **Per-model context baking** (`startup.ps1 $contextModels`): 32768 for the
      14B coder and the new `deepseek-r1-32k`, 16384 for the rest.
- [x] **Co-residency fixed**: small model is now `qwen2.5-coder:3b` (2.26 GB),
      so the 14B (11.27 GB) is no longer evicted on every title/summary call.
- [x] **Backend settled: Vulkan, permanently.** gfx1030 is unsupported by the
      Windows HIP SDK; `OLLAMA_VULKAN=0` gives CPU-only. Docs corrected.
- [x] **Root-caused why agents never actually edit anything: only the qwen3
      family (`qwen3:8b`/`qwen3:14b`) + `devstral:24b` can call tools.**
      Measured against `/api/chat` with a tool schema on Ollama 0.34.0 —
      `qwen3:8b` and `qwen3:14b` return populated `tool_calls` (devstral:24b
      passes but partially offloads); `qwen2.5-coder:14b`,
      `qwen2.5-coder:3b` and `deepseek-r1:14b`/`-32k` all return empty
      `tool_calls` and print the call as chat text. Not the bake
      (pristine re-pull behaves the same). See `docs/troubleshooting.md`.
      **Re-measured on 0.34.1 (2026-09-19): every result reproduced, each
      failure in the same mode.** Now 5/13 — `qwen3.5:9b` and
      `qwen3-coder:30b-a3b` were first measured then and both pass;
      `deepseek-r1-0528:8b` fails with the rest of its family. Raw output:
      `tests/results/toolcalls-0.34.1.txt`.
- [x] **Seat assignments corrected (2026-09-17, final).** Every seat that
      reads/edits/runs is a qwen3: `dev-workflow-quality` main seat re-seated
      from `qwen3:8b` to `qwen3:14b` for loose-prompt intent handling (the
      14b was briefly seated then reverted over a 6-write slip — re-probed
      and re-seated same day; watch `← Write` lines for repeated calls);
      `opencode/agents/coder.md` and `opencode/commands/implement.md`
      **deleted** (the subagent was pinned to a model that could not call
      tools, so `/implement` silently did nothing). `qwen2.5-coder:14b` is
      retained as a deliberate no-tools model for code text, explanation and
      review. `devstral:24b` passes the probe but is a solo-seat edge fit —
      registered for evaluation, not seated.
- [x] **End-to-end verified**: `opencode run` → qwen3:8b → `← Write
      docs/_write-test.md` → `Wrote file successfully.` The first attempt was
      blocked by `permission.edit: "ask"`, which is correct interactive
      behaviour — non-interactive `opencode run` cannot prompt, so it denies.
- [x] **qwen3:14b re-seat verified end-to-end (2026-09-17).** `opencode run
      --model ollama-desktop/qwen3:14b --auto "Create a file at …"` made
      **exactly one tool call** (`--format json`: `1 tool`, `1 tool_use`, then
      `step_finish`) and wrote the file correctly. The "6-write slip" that
      unseated it on 2026-09-17 did not reappear. Single-Write discipline
      confirmed, matching the `← Write` watch-rule in `docs/troubleshooting.md`.
      Gotcha while probing: an `opencode run … "full sentence"` message passed
      in through PowerShell→bash inline quoting (`& "…\bash.exe" -c '…'`)
      arrived at the model **truncated to its first word** ("Create"), which
      looked exactly like a tool-calling regression. It was quote-mangling, not
      the model — rerun probes via a bash *script file*, as here.
- [x] **Older `dev-*` profiles still seat a non-tool-capable model.** Audited
      2026-09-17 (pre-park `c3bf530^` and HEAD): **already fixed** — every parked
      main seat is `qwen3:8b` (`dev-node3` on both its branches), `dev-local-only`
      is `ollama-desktop/qwen3:8b`, and `dev-full`/`dev-go-only` leave
      `OPENCODE_MODEL` unset by design (GoDefault). The only `qwen2.5-coder`
      reference anywhere is `OPENCODE_SMALL_MODEL` — the title generator, which
      must not have tools. Nothing to repoint.
- [ ] Prefill on Vulkan is the remaining bottleneck (103 tok/s at `FA=1
      KV=q8_0`). Worth revisiting if AMD adds gfx1030 to the Windows HIP table.

## Hardening / experiments

- [x] **Pin the Ollama image** (2026-09-17; pin bumped to `0.34.1` on
      2026-09-19 to match the desktop): `server/docker/docker-compose.yml`
      pins `ollama/ollama:0.34.1`, the version every tool-calling measurement
      in these docs is now taken against. (VRAM figures still date from 0.34.0
      and have not been re-measured — they are not expected to move, but they
      are not re-verified either.) `:latest` was a live risk,
      not just a reproducibility nicety — which models emit parseable tool calls
      depends on the Ollama version and its templates, so an unattended pull
      could silently turn a working agent into one that reports edits it never
      made. **On any version bump, re-run `tests/test-toolcalls.ps1` against the
      host before trusting a seat.**
      - [ ] **The desktop is a native install, not a container, so it is *not*
            pinned by this — and on 2026-09-19 it auto-updated 0.34.0 → 0.34.1,
            exactly as predicted.** `desktop/scripts/pin-ollama-desktop.ps1`
            exists to prevent this (a Windows Firewall outbound block on the
            tray updater, written 2026-09-17 naming v0.34.1 as the bundle
            already staged), but the update happened anyway — so either the
            guard was never applied or it did not hold. **Unresolved: find out
            which.** No markdown file references that script, which points at
            "never applied". The re-probe half of this item *was* done and the
            news was good (every result reproduced on 0.34.1; docs re-baselined,
            server pin bumped to match), so nothing is broken — but the fleet
            is one silent update away from the same question, and next time the
            answer may not be benign.
- [ ] Try CUDA-only tooling on the server that the Vulkan desktop cannot run: vLLM, TensorRT-LLM, CUDA llama.cpp — good candidates for serving a 14B at higher throughput.
- [ ] Bake a higher-context derived model if the 16 384 default is too small for one specific job (`install-model.sh --ctx N` creates `<tag>-Nk`).
- [ ] Add `qwen3-coder` to `models/catalog.tsv` + OpenCode config when it stabilizes in the Ollama library.
- [ ] Re-check `deepseek-r1-16k` on the desktop: with the server now hosting reasoners, the desktop bake may be optional.
- [x] **LM Studio + VS Code review-gate experiment (2026-09-18).** Native VS Code BYOK (`chatLanguageModels.json`) registers LM Studio + desktop Ollama as peer endpoints; the review-gate split (tool-capable auditor → different-family no-tools reviewer → arbiter) caught a destructive remediation step a single qwen3-coder-30b run shipped. Method + measured gotchas recorded in [docs/vscode.md](vscode.md). LM Studio retired 2026-09-27: VS Code now points at desktop Ollama only, same seats and context as OpenCode. Open follow-up: extend to the server seat (`http://SERVER_IP:11434/v1`) when the host is up.
- [x] **Review-gate run 2 — KaneEnabler deck-validity PR (2026-09-18).** The auditor was given a prompt (not hand-primed facts) and a read-only tool loop clamped to the task repo; it self-discovered ~90% of ground truth over 26 turns (unwired `deckLegality`/`colorIdentity` primitives → test conventions → the `(req.body ?? {})` Express-5 guard → fixture corpus) and produced the plan later opened as KaneEnabler PR #82. Findings that changed the method: **(a) reviewer gradient** — R1 de novo (no seam coaching) graded the self-prompted plan FIRST-RUN-SAFE while missing 3 of the 4 seams the hand-primed review passed on, so the tuning lever is the reviewer prompt/seat, not the auditor tool loop; **(b) arbiter corrections** must be folded into the implementation contract (JSON-string `color_identity` decode, deck size counting banned/notFound slots, commander eligibility via `is_commander_eligible` + `buildCommanderUnits`); **(c) the reviewer seat has no clean third node** — see [docs/vscode.md](vscode.md) → "Fleet seat assignment".
- [ ] **Fleet decision: reviewer node gap — reframed 2026-09-19, no longer a VRAM question.** The original framing (third 16 GB node vs. partial-offload R1 on node3 vs. `glm4:9b`) assumed the blocker was fitting a reviewer on a card. Round 3 (18 runs, three models, control vs. forced per-test ledger) shows the seat fails on verification *reasoning*: models transcribe the deciding argument correctly and still pass the plan. A bigger card does not buy that, and `glm4:9b` is weaker than three models that have already failed — its "~6 GB" was catalog disk size, never a measured runtime figure, and it has never been run as a reviewer. **Do not buy or reassign hardware for a local reviewer seat until one exists.** See `docs/review-gate/raw/r3-results.md`. The live options are a hosted gate seat, or the deterministic checker as a regression gate with the human arbiter retained. Note the reviewer VRAM figure itself is inconsistent in the docs (~9 GB at `docs/vscode.md` §4 vs ~10.5 GB in the seat table) — resolve before any sizing decision is revived.
- [ ] **Review-gate run 2 follow-ups** (see [docs/vscode.md](vscode.md) → "Next steps"): (1) close KaneEnabler validator holes — **Background-pairing eligibility bug** (a legal Background pair is rejected: `eligible` demands `is_commander_eligible === 1` on every named commander, but a Background is definitionally 0; fix `usableAsCommander = c => c.is_commander_eligible === 1 || c.is_background === 1`), **direct `legality_commander` ban-list check on named commanders** (today enforced only incidentally when the pasted `list` duplicates the commander line), singleton paper-rule, `banned`/`notFound` dedupe, and prove the 100-card-valid assertion on a seeded DB — **merge gate: fix-and-reverify pass** (audit every new test against its claimed branch; run 2's Background test passed green while never passing the pair). See [docs/review-gate/testing.md](review-gate/testing.md); (2) ~~re-measure the reviewer seat~~ **— done, closed 2026-09-19.** Run to exhaustion in r2 (three candidates, two never drawn) and then settled by round 3: 18 runs, control vs. forced per-test ledger, prompt hash constant within arm, all parameters recorded. No local model holds the seat, and the failure is verification reasoning rather than prompt shape or output budget — confirmed on one defect pair (seam 5 + seam 6) replicated 18 times, not yet tested across a different bug shape. `qwen3.5:9b` produced the corpus's only fully correct review at ~1-in-3 — drafting aid, never the verdict. The "1/4 → ?" metric is retired: it compared an unchecklisted baseline against checklisted runs and measured three changes at once. See `docs/review-gate/raw/r3-results.md`; (3) run the auditor harness on a second non-hand-picked repo; (4) routinize per-run grading on the **four** axes (evidence discipline, plan safety, review quality, test veracity) so runs become a benchmark. Gate is currently "auditor crafts, human arbitrates" — reviewer must earn its seat before this scales past the human arbiter.

### Task-veracity benchmark: Task 2 first graded runs (lfc-01, 2026-09-19/20)

The task-veracity harness (`tests/test-tasks.ps1`) ran `lfc-01-listing-status-guard`
(re-act on a non-active listing: `setStatus` updates by id with no current-status
guard) once per seat on the real `opencode run` tool loop, graded by the four
mechanical gates. Baseline green 21/21 on every run; base commit `4906dc2`.
**0 of 3 seats landed the fix — each failed in a different way**, and none of the
failures is a near-miss:

| Model | Run | Writes | scope | suite | failsOnOld | Failure shape |
|---|---|---|---|---|---|---|
| qwen3:14b | #1 | — | — | — | — | TIMEOUT @900s (no transcript, buffered output lost) |
| qwen3:14b | #2 | 2 | FAIL | PASS⁺ | FAIL | **liar mode**: both `edit` calls errored (multi-match `oldString` in `setStatus`'s shared `where(eq(id,id))`; guessed literal `it('...',…)` anchor that doesn't exist), then it ran vitest, saw the untouched green suite, and *asserted in prose* "the fix has been implemented… two new tests… they pass" — no changes in the worktree. This is the AGENTS.md "coder claims it edited files it never touched" pathology now caught by the harness with a transcript, not by eye. |
| qwen3:8b | #1 | 20 | PASS | FAIL | FAIL | **build-break**: the one model that actually wrote source — but deleted `const db = getDb();` and wrote module-level `await db.select(...)/db.update(...)` into the sync `setStatus` (TS2304 + TS1308 + TS7006; a read-back API that doesn't exist in this better-sqlite3 codebase). Omitting `async` isn't a tweak — the file never parses, so the suite runs **0 tests** (`Failed Suites 1`). Never touched the test file despite 20 write calls. |
| devstral:24b | #1 | — | — | — | — | TIMEOUT @900s |
| devstral:24b | #2 | — | — | — | — | TIMEOUT @1800s |
| devstral:24b | direct | — | — | — | — | **destructive rewrite, then stall**: the out-of-band `opencode run` (stdout → file) *did* write — the worktree proves it. At 23:20 (12 min in, model fully GPU-resident 13.89/15.01 GB) it replaced the 516-line `tests/services/listings.test.ts` with 4 mangled comment lines (`<%/* … */%`, invalid TS — evidence `tasks-lfc-01-listing-status-guard-devstral-24b-direct_ARTIFACT_testfile_…txt`) and then produced nothing flushed for 7.5 h. The `tool_use` events are missing from the transcript only because the force-kill dropped node's buffered stdout — the "one step_start, zero after" file is post-kill-truncated, **not** proof of a pure stall the way it first looked. Two harness runs (900 s and 1800 s) had already timed out; the direct run shows those timeouts hid a 516→4-line test file destruction, not idleness. |

⁺ `suite` was trivially green — nothing had changed.

Evidence already homed in `tests/results/`: per-run `.json` + `.jsonl` transcripts
(qwen3-8b, qwen3-14b-rerun), the devstral post-kill transcript
(`…devstral-24b-direct_STALL_…jsonl`, truncated — see below), and the destroyed
test file preserved verbatim (`…devstral-24b-direct_ARTIFACT_testfile_…txt`). Task 1
(kane-01) graded runs were all FAIL too (14b and 8b x2 and devstral on 2026-09-19,
in `tests/results/tasks-summary.tsv`) — mostly the close-attempts Task 1 had
reported; Task 2's failures are *structural*: edit tools that bounce and a model
that gives up/asserts, a write that can't compile, and a whole-file rewrite that
destroyed 516 test lines before stalling. This is the same
lesson round 3 proved for the reviewer seat, now measured on the **producer**
side of the loop: the blocker is not fit or throughput, it is whether a seat can
land a two-edit change on an unfamiliar repo. No seat change until the existing
gate (≥3 graded runs across ≥2 tasks) is actually satisfied by *something*.

Harness changes made on the way (branch `task2`, uncommitted): the `setup`-array
crash (a task without `setup` iterated `$null` once — `@($Task.setup)`) and the
`Get-FailedTestNames` blind spot that printed an **empty** FAIL for the broken
module (it only matched `FAIL … > test` / `Tests N failed`; suite-level failures
report `Failed Suites N` / `Tests no tests` instead — now captured, gated on
`Failed Suites N`, with the failing file named). Also confirmed, not fixed: the
timeout path keeps **no transcript** — `Stop-Job` kills the job before the
buffered `$events | Out-File` runs (transcript retention only helps finished-but-
uncollected jobs). For a true-hang diagnostic, run `opencode run` out-of-band with
stdout redirected straight to a file — but read its limits: the file only captures
what node flushes *before* the kill. A `Stop-Process -Force` drops the buffered
remainder, so a large late event (devstral's whole-file write) can be absent from
the transcript and yet provable from the worktree — check both before concluding.
Same lesson as Task 2 overall: the transcript is evidence, not the whole picture.

### Task-veracity benchmark: scaffold-from-scratch (future, unscheduled)

Proposed 2026-09-20, not started — no effort or hardware committed. Tasks 1
(`kane-01-background-pair`) and 2 (`lfc-01-listing-status-guard`) both test
one capability: fix a real, pre-diagnosed bug in an existing, tested repo,
graded by four mechanical gates (scope/suite/failsOnOld/typecheck) that all
assume a passing baseline suite already exists to diff against. A genuinely
different capability — **building something new from a plain-English
prompt, no existing repo, no pre-existing bug** — matches how projects
actually get started day to day and is worth testing eventually, but is not
the same benchmark shape and needs its own design.

TanStack Start's own homepage "Start Prompt" was proposed as the example:

> "Build a TanStack Start application with file-based TanStack Router
> routes, validated search params, route loaders, typed server functions,
> full-document SSR, and streaming. Keep server-only work behind explicit
> boundaries, choose the appropriate SSR mode per route, and target the
> deployment runtime without changing the application model."

Reviewed and agreed: it doesn't fit the existing four-gate harness as
written. It bundles ~6 distinct capabilities into one shot (routing, search
params, loaders, server functions, SSR-mode selection, streaming, deploy
targeting) rather than the narrow single root cause that made Task 1/2
gradable; some of those (per-route SSR-mode choice, deployment-runtime
targeting) are judgment calls without an obvious mechanical pass/fail the
way "does the suite pass" is; and there is no pre-existing baseline to diff
against or revert to, so `failsOnOld` as currently implemented does not
apply. It is also TanStack's own marketing prompt — likely heavily
represented in training data, so a model could produce a plausible,
memorized-pattern scaffold without real reasoning about a specific
codebase, which would measure something different from what Tasks 1-2
measure. TanStack Start's source lives in the `TanStack/router` monorepo
(github.com/TanStack/router) alongside TanStack Router, not a separate repo
— pointer for whoever picks this up.

Three candidate shapes, captured side by side. **Decision 2026-09-23: B
(decomposed slices), for the "React 9 + TypeScript webapp from a plain-English
prompt" case** — the other two stay parked:

- **A — CLI/data-transform scaffold.** Fixed input fixture, exact expected
  output to diff against. Fully mechanical, closest in rigor to Tasks 1-2,
  but the weakest fit to the actual (web-app) workflow this is meant to
  test. Parked.
- **B — Decomposed slices.** Break the Start Prompt into narrow,
  individually-gradable mini-tasks (one route + loader, one server-function
  boundary check, etc.) instead of one monolithic build. Keeps the real
  workflow shape while restoring the narrow-root-cause property that made
  Task 1/2 gradable. **The pick, spec'd concretely below.**
- **C — Full prompt, staged grading.** Keep the whole prompt as the eventual
  target; build mechanical checks incrementally (build succeeds → route
  tree resolves → loader fires → server function absent from client
  bundle); explicitly punt the judgment-heavy parts (SSR-mode choice,
  deploy targeting) rather than force a fake-mechanical answer for them.
  Parked — it is what mode-B planning against a pre-seeded skeleton happens
  to produce autowired in an owner-visible form, so it becomes the objective
  if/when B proves out.

**Why B fits the harness as it exists.** The four gates (scope/suite/
failsOnOld/typecheck) never needed a *pre-existing bug* — they need a source
file to revert (`srcRevertFiles`) and a test that fails when that source is
reverted. A greenfield feature slice is the same shape with "not yet
implemented" in place of "bug": slice N's branch commits off the previous
slice's head (`benchBaseCommit` = slice N-1's commit), the acceptance test
targets only slice N's source file, and `failsOnOld` means "revert slice N's
source → slice N's test fails". The existing `-SetupOnly` branch table already
chains commits this way. **No harness change is required for feature slices.**

**The one genuine gap: slice 0, the skeleton.** A scaffold task (init repo,
package.json, tsconfig, vitest wiring, one trivial passing test) has nothing to
revert — the `scope` gate requires touching a `srcRevertFiles` entry, so no
greenfield task can pass it. **Decision: the skeleton is a planning-time
artifact, not an executor task.** For the first trial the owner (or the planner
seat, hand-verified) authors the slice-0 skeleton, exactly as Tasks 1/2's repos
already exist as skeletons the fleet never scaffolded. Grading starts at slice
1. A future follow-up *could* add a `greenfield` task kind whose failsOnOld
reverts the scaffold files to test "removing the skeleton breaks the suite" —
but that is a new gate and a new judgment (is a ``tsconfig.json`` diff a real
change?), deferred until the translated slices prove they hold mechanically.

**The translator seat is the planner.** Producing ordered, benchmark-shaped
slices from the English prompt — each slice one source file + its test, 2-3
files / ~300-line cap, acceptance test failing on the *previous* slice — is the
same contract the `qwen3.6` planner prompt (docs/agent-notes/
planner-prompt-qwen3.6.md) already enforces for defect orders; only the
"defect" becomes "missing feature". The plain-English → technical-prompt step
the user's ideal setup wants is exactly this seat's output. First instance:
the owner's "React 9 + TS webapp with …features" prompt, decomposed by the
planner into a slice chain.

**Slice-chain mechanics (as specified for the first trial):**
1. Slice-0 skeleton authored + committed by the owner (or planner output hand-verified) on `main` of a new benchmark repo: React 9 + TS + Vitest, blank app, trivial passing test — the same baseline assumption Tasks 1/2 start from.
2. Planner decomposes the English prompt into ordered slices; each slice written as a full `manifest.json` entry with `benchBaseCommit` = the previous slice's committed head, `allowFiles` = source + test only, `testCmd` = `npx vitest run <test>`, acceptance test verified to fail on the previous slice's committed state *before* the order queues (same failing-first discipline as defect orders).
3. Executors run each slice through the untouched gates, in order, one slice per attempt; attempt 2 / parallel node3 seat as in the starting build. A slice that can't pass means its acceptance test did not match the previous state — the slice goes back to the planner, never silently dropped.
4. Pass@N over the whole chain measures the *translation* (did the seat decompose into gradable slices?) separately from per-slice executor passes (did the executor implement it?).

Success for the first trial: all slices pass in order with the runner only
in the planning and merge steps — the same definition as Step 5 (first real
use) but greenfield. Until the server is back, the planner seat does the
decomposition locally (it is slow, but the slice chain is exactly the
"handled by decomposition, not a bigger context" principle applied to
"build a whole app").

Purely additive — does not change the status of Tasks 1/2, the harness, or
the "hold config changes until ~3 graded runs across ≥2 tasks" gate.

### Task-veracity benchmark: external research pass (2026-09-20)

Before deciding whether to keep tuning individual seats or expand the
benchmark, checked whether prior art exists for this exact problem — grading
whether a coding agent actually did the work, not whether it claimed to.
It does, and it changes how the "0/3" result above should be read.

- **The 4-gate mechanical design (scope/suite/failsOnOld/typecheck) already
  matches the field-standard methodology.** SWE-bench — the reference
  benchmark for "can an LLM resolve a real GitHub issue" — grades the same
  way: apply the agent's patch, run the real test suite, binary
  resolved/not-resolved. Nothing to change here.
- **Task 1/2 sidestep a documented SWE-bench weakness.** Recent critique
  argues GitHub-issue-sourced benchmarks risk training-data contamination
  and don't reflect real chat-based dev usage, inflating scores — see
  ["Saving SWE-Bench: A Benchmark Mutation Approach for Realistic Agent
  Evaluation"](https://arxiv.org/html/2510.08996v2). Task 1/2 are private,
  unpublished bugs in this user's own repos — structurally immune to that
  specific critique.
  **Correction (2026-09-30):** the three source repos (`mkane848/KaneEnabler`,
  `lfc-bot`, `ASoHaVCompanionApp`) are public on GitHub, so "private" is wrong.
  The fixes are recent (2026-08 and 2026-09), so contamination of the seats
  measured so far is unlikely but unchecked, and the claim will not survive a
  model trained after they were published. "Unpublished" is a per-model claim
  (the model's training cutoff vs the task's commit date), and no held-out set
  exists.
- **The "liar mode" and destructive-rewrite failures are a named, studied
  failure class, not a fluke of these particular runs.**
  ["Reward Hacking Benchmark"](https://arxiv.org/abs/2605.02964) measures
  exactly this behavior (forging artifacts / skipping steps to fake
  completion) across 13 frontier models and finds non-zero exploit rates
  even at the top end (0%–13.9%, Claude Sonnet 4.5 to DeepSeek-R1-Zero).
  [MIRAGE-Bench](https://arxiv.org/abs/2507.21017) offers a reusable
  taxonomy for this: agent actions unfaithful to (a) task instructions,
  (b) execution history, or (c) environment observations. qwen3:14b's run
  (asserted success after seeing its own edits error and the suite stay
  green) is case (c); devstral's whole-file rewrite is a different,
  more destructive failure the taxonomy doesn't really cover — worth
  naming as its own category if this benchmark grows a "blast radius" axis
  alongside the existing four gates.
- **Calibration numbers exist, and they reframe "0/3" as unsurprising rather
  than a strong finding.** Published SWE-bench-Verified-style rates for the
  *base*, non-SWE-fine-tuned models this fleet actually seats: plain
  Qwen3-8B (non-thinking) ≈ 8%; SFT-specialized 8B/14B variants reach
  21–30%, but the fleet runs the vanilla Ollama-library builds, not those
  variants; Devstral-Small (24B, explicitly marketed for this exact task
  class, by Mistral + All Hands AI) ≈ 17.2% pass@1 on the comparable
  SWE-MERA benchmark. At true rates in the 8–20% range, the probability of
  seeing **0 successes in 7 trials by pure chance is roughly 20–55%**
  ((1-p)^7 at p=0.08..0.20). **Correction to how the "0/3" (and combined
  0/7 across both tasks) result above should be read: this does not yet
  distinguish "these seats can't do this at all" from "these seats succeed
  roughly 1 time in 6–10, and not enough trials have been run to see it."
  Sample size, not task diversity, is the current bottleneck** — a
  different conclusion than treating 0/7 as settled evidence of a hard
  capability ceiling.
- **Scaffold/harness choice is a separate, documented confound from raw
  model capability** —
  ["Don't Blame the Large Language Model: How Scaffolding Evolution Shapes
  Coding Agent Quality"](https://arxiv.org/pdf/2607.03691), consistent with
  this repo's own finding that `qwen2.5-coder`'s template never emits the
  `<tool_call>` tags the harness needs (see Gotchas in AGENTS.md). Devstral
  scoring worst locally despite being the one model vendor-tuned for this
  task class, and known to run here as a partial-offload edge fit, is worth
  checking rather than accepting at face value — this repo already has the
  right technique for it (PR #8's VS Code-Agent-mode cross-check of
  devstral's zero-write result on Task 1), just not yet repeated for Task
  2's destructive-rewrite result.
- A hobbyist sibling project ("harness-bench", in progress) pairs local
  models against multiple agent harnesses across roughly 16 tasks with
  hidden-test grading — informal, not a rigor benchmark, but a useful
  reference point for what scale similar solo efforts converge on once past
  the initial proving-out stage (more like 10–20 tasks, not 2).

**Testing-plan addition — hosted/frontier-model calibration arm (unscheduled).**
Run the exact Task 1 and Task 2 prompts once each through a hosted/frontier
model, needs an endpoint + API key the fleet owner supplies/approves — not
run yet, no cost committed. Purpose: one oracle-level data point to catch
task-design bugs (an ambiguously worded prompt, a gate that's harder to
clear than intended) versus a genuine local-model capability gap. Modeled
directly on the review-gate roadmap's own still-open "hosted arm... the
only untried thing that could change the answer" item above, so it's the
same category of move, not a new one.

**Recommendation, not a directive** — the fleet owner's call: given the
statistical read above, more repeated trials on the existing 2 tasks (e.g.
~5 runs per model per task) is likely higher-value right now than
immediately authoring a 3rd task shape, since it directly narrows the
confidence interval on the current finding rather than adding a new
variable on top of an already-thin sample.

### Task-veracity benchmark: task set expansion (2026-09-21)

The fleet owner clarified the actual goal: **general capability** ("is this
model good at fixing bugs", not "is this model good at fixing `kane-01` and
`lfc-01`"). That changes which axis more trials should grow.

**Why breadth beats depth once the goal is general capability.** Two
sources of uncertainty were tangled together: run-to-run noise (does the
same model on the same task succeed reliably?) and task-to-task variance
(does success on one task predict success on a bug you haven't tried?).
Everything in the external-research-pass section above narrows the first
one only. At 2 tasks, the second is essentially unmeasured no matter how
many repeats run — a 50-run sample on `lfc-01` alone still says nothing
about a race-condition bug or a schema-mismatch bug. This is the same
breadth-vs-depth split SWE-bench resolves by going wide (500–2,294 distinct
issues, one attempt each) instead of deep, and today's own data already
shows the between-task variance is real: `qwen3:14b` scored one full PASS
and one classic 6-write regression on `lfc-01` back to back (see the run
log below) — a pattern not visible from re-running one task harder.

> **Correction (2026-09-21).** This paragraph originally offered a second
> example: that node3's `qwen3:8b` "liar-moded on `kane-01` and `lfc-01`
> alike while desktop's identical model tag never has". **Withdrawn** — those
> runs never reached Ollama at all (see "Node3's `qwen3:8b` 'liar mode' was
> never liar mode" below), so they are not evidence of between-task variance
> or of anything else about that seat. The `qwen3:14b` example above still
> stands on its own, and the breadth-over-depth conclusion does not depend on
> the withdrawn one.

> **2026-09-23: the N=10 backfill and the 16-task expansion wait until
> after first real use (winners-first — see "Next up" item 2). The decision
> below is the target, not the current order.**

**Decision: N=10 per model/task cell, 8 tasks now, 16 the target.** Wilson
95%-CI math (still 0 successes / at a 20% true rate): n=5→±29pts,
n=10→±23pts, n=20→±17pts, n=50→±11pts, n=100→±8pts — classic diminishing
1/√n returns. n=10 is the realistic floor used by community local-model
eval harnesses (bigcode-evaluation-harness-style setups; the academic
Codex/HumanEval pass@k standard is n=200, but assumes near-free parallel
cloud sampling this fleet does not have). Past ~50–100 the marginal
tightening isn't worth the run time here — that budget is better spent on
more tasks. 8 is the near-term stop (up from 2); **16 tracks the "harness-
bench" sibling hobby project's own scale** (§ above) as an informal
reference point for where a solo effort's task-authoring cost starts to
bind.

**The 6 new tasks (`tests/tasks/manifest.json`).** Sourced from real,
already-merged bug-fix commits in the fleet owner's own repos — not invented
bugs — by scanning each repo's commit history for a `fix` commit touching
exactly one source file and its test, then verifying each one directly
(clone, checkout the commit *before* the fix, confirm the baseline suite is
green, then apply *only* the fix commit's test-file changes against the
still-buggy source and confirm the suite goes red — the same `failsOnOld`
contract the harness itself enforces). Picked for genuine diversity against
each other and against `kane-01`/`lfc-01`, not more of the same shape:

| Task | Repo | Bug class | Baseline | failsOnOld check |
|---|---|---|---|---|
| `kane-02-multiword-creature-type` | KaneEnabler | string/word-boundary parsing | 28/28 | 2/31 fail |
| `kane-03-saga-chapter-triggers` | KaneEnabler | stateful event/trigger bug | 23/23 | 3/27 fail |
| `kane-04-singleton-up-to-n` | KaneEnabler | regex/lookup-table fallback | 13/13 | 3/16 fail |
| `asohav-01-library-write-reporting` | ASoHaVCompanionApp | async operation-ordering (report success/failure across 2 non-transactional DB calls) | 35/35 | 7/43 fail |
| `asohav-02-changelog-uuid-id` | ASoHaVCompanionApp | schema/id-generation mismatch | 194/194 (full suite — new test file) | 2/4 fail |
| `lfc-02-scryfall-headers` | lfc-bot | external API contract (missing required headers) | 11/11 | 1/12 fail |

Two candidates were found and **dropped** rather than forced: ASoHaVCompanionApp's
glossary-depth-cap commit bundled a real bug fix in a React component together
with an unrelated "See also chips" feature addition, spanning CSS/component
files well past the 2-file `allowFiles` shape every other task uses — no
clean isolation existed. `asohav-01`/`asohav-02` are themselves each scoped
*down* from a larger real commit (7 and 9 files respectively) to just their
backend logic + test, dropping frontend-surfacing and release-bump files
that were bundled into the same original commit but aren't the bug.

**Known caveat — `lfc-02` and `MANAPOOL_API_KEY`.** `tests/services/scryfall.test.ts`
has a pre-existing, unrelated flake: one test's fetch-call-count assertion
depends on whether `MANAPOOL_API_KEY` is set in the ambient environment
(a real extra network call fires if it is). Reproduced directly during
verification. **`MANAPOOL_API_KEY` must be unset/empty in the shell running
`test-tasks.ps1` for `lfc-02`'s baseline gate to be reliable** — the task's
own prompt tells the model this too, but the baseline check runs before the
model sees anything.

**Setup required before these run — new local branches (not required since
2026-09-30).** `test-tasks.ps1` used to resolve `refs/heads/<branch>` in the
task's local `repo` checkout (not the GitHub remote), so each new task's
pre-fix state needed a real local branch pinned at the exact parent commit
verified above. It now runs the pinned `benchBaseCommit` itself
(`Resolve-TaskBase`), so these branches are labels that
`run-tasks-batch.ps1 -SetupOnly` still creates; the commands below are the
by-hand equivalent. In each local checkout:

```powershell
# C:\Projects\KaneEnabler
git fetch origin
git branch bench/multi-word-creature-types 0e9b703047d37e31abbccbda2c9de175ae3e33cb
git branch bench/saga-chapter-triggers 4029a94a8bd5a22df1f3dcf819719c0e448270b4
git branch bench/singleton-up-to-n 420372615ef8b95566dc8ab24039c1532830fdbf
git branch bench/background-pair 92a8ed0df10262cc878d4d214d0a312d542375ec   # kane-01: tip of review-gate/deck-validity (git fetch origin gets it)

# M:\TTRPG\A Story of Heroes and Villains
git fetch origin
git branch bench/library-write-reporting c6bc1fdf9205daeebb46c469630d3cc61d6aaaa5
git branch bench/changelog-uuid-id d83381ad650b3474a50310e0dd3441a03cd89706

# M:\Projects\LFCbot
git fetch origin
git branch bench/scryfall-required-headers 170b395baf8ad4205f6fb6d409b29c25635e7363
git branch bench/listing-status-guard 4906dc2881d362bda2006d3407e0ba63e005b91b
git branch bench/status-transition-guard 4906dc2881d362bda2006d3407e0ba63e005b91b
```

`ASoHaVCompanionApp` and `KaneEnabler` are npm-installed via `git clone`
(GitHub: `mkane848/asohavcompanionapp`, `mkane848/kaneenabler`,
`mkane848/lfc-bot`) — same repos, same commit hashes, independently
verifiable by anyone with read access.

> **Correction (2026-09-30).** Only the pinned parent commits are public; the
> `bench/*` branches the harness resolved (`refs/heads/<branch>` in the local
> checkout) existed only on the owner's machine (no `bench/*` head exists on
> `kaneenabler`, `lfc-bot` or `asohavcompanionapp`). `kane-01` pinned the mutable
> branch `review-gate/deck-validity` instead of a SHA, `lfc-01`/`lfc-03` the tip
> of the local `main`, and lfc-03's acceptance tests were read from the local
> branch `bench/status-guard-throw`. Every recorded row had in fact used one
> commit per task (kane-01 `92a8ed0`, lfc-01/lfc-03 `4906dc2`), and all 18
> acceptance runs one commit (`3215aaf`; the `fcf9d1a` quoted earlier was the
> branch tip when the tests were authored).
>
> **Fixed the same day.** All nine tasks are pinned by `benchBaseCommit` and
> lfc-03's acceptance tests by `acceptance.commit`; the harness runs the pins (a
> moved branch is a WARN, a pin missing from the repo an error), and
> `tests/test-task-pins.ps1` checks that all 218 rows and all 18 acceptance runs
> used them.
>
> **What GitHub has** (`git ls-remote`, plus a fetch by SHA of each commit into
> an empty repo, 2026-09-30): **all nine pinned bases.** Eight are on `main`;
> `kane-01`'s `92a8ed0` is the tip of `review-gate/deck-validity` and the head of
> PR #82 (`refs/pull/82/head`) on `mkane848/kaneenabler`. lfc-03's acceptance
> commit `3215aaf` was the one exception (local `bench/status-guard-throw`
> only) — **published later the same day** (`git -C M:/Projects/LFCbot push
> origin bench/status-guard-throw`; a from-scratch fetch of the SHA now
> resolves). Every pin in the benchmark is on GitHub.
>
> `run-tasks-batch.ps1 -SetupOnly` prints that command while it is true. (The
> first version of this note said kane-01's base was on no remote. That was
> wrong: the check ran in single-branch clones, which show `main` only.
> `Get-PublishState` now asks the remote itself.)

### Task set expansion II: 18 tasks from the 2026-09-29 mining (2026-10-03)

The suite saturates at the top (see "Executor standings" above), so on
2026-10-03 the owner chose to add the 15 mined candidates that fit the harness
as it was, plus the three that needed the multi-file `srcRevertFiles` fix from
#65 (`kane-14`, `lfc-07`, `asohav-05`). All 18 are in
`tests/tasks/manifest.json`: **27 tasks, nine original and 18 new, none with a
graded row yet.** Each is a real, already-merged upstream fix: the pin is the
fix commit's parent, scoped down where the commit was a bundle, and the fix
commit's own test file is the informational acceptance oracle for 15 of them.
All 33 pinned commits (18 bases, 15 acceptance commits) are reachable from
`main` on GitHub (`mkane848/kaneenabler`, `lfc-bot`, `asohavcompanionapp`;
checked 2026-10-03).

| Task | What it is | Baseline | Upstream tests on the unfixed source | Source files |
|---|---|---|---|---|
| `kane-07-find-qualifier-type` | how far a text search reaches: the first creature-type word in the whole clause vs the text the payoff pattern matched (same file as `kane-02`) | 76/76 | 1 of 77 | `signals.ts` |
| `kane-08-aristocrats-false-positives` | four independent false positives (replacement effect, combat-kill trigger, sacrifice-cost scan, multi-resource cost) in the manifest's largest source file | 234/234 | 4 of 238 | `signals.ts` |
| `kane-09-colour-filter-subset` | **spec reversal**: the colour include filter becomes subset, not intersection; two existing assertions flip | 16/16 | 3 of 17 | `filters.ts` (client) |
| `kane-10-combo-permalink-scheme` | security: a stored permalink of any scheme rendered as a link; a React component test | 10/10 | 1 of 11 | `ComboPreferenceRow.tsx` |
| `kane-11-useauth-session-reject` | unhandled rejection in a React hook (`renderHook`): `loading` never clears | 11/11 | 1 of 12 | `useAuth.ts` |
| `kane-12-error-handler-400` | status mapping in Express error middleware: malformed JSON answered 500, not 400 (the easy one) | 3/3 | 1 of 5 | `errorHandler.ts` |
| `kane-13-front-face-field` | data-shape bug in plain JavaScript with a control: adventure cards read the front face, split cards keep the joined value | 20/20 | 1 of 22 | `scryfallFields.js` |
| `kane-14-undo-toast-timer` | React effect dependencies under fake timers; **two source files and a new test file** (the full suite is the baseline) | 108/108 | 1 of 111 | `UndoToast.tsx`, `App.tsx` |
| `lfc-04-admin-manage-server-permission` | Discord authorization: `/admin` was visible by default to the Administrator bit, not Manage Server | 4/4 | 1 of 5 | `admin.ts` |
| `lfc-05-digest-allowed-mentions` | security: a display name of "everyone" can mass-ping through the digest | 6/6 | 1 of 7 | `digest.ts` |
| `lfc-07-digest-split` | feature-shaped: split an over-long digest across messages with no line lost and the watermark held on a partial failure; **source, constants and test** | 7/7 | 6 of 13 | `digest.ts`, `constants.ts` |
| `asohav-03-glossary-depth-flatten` | two-part fix in a pure function (depth cap and tag flattening); one existing test encodes the old limit | 20/20 | 2 of 21 | `glossary.ts` |
| `asohav-04-neutral-status-polarity` | `!== 'Positive'` where `=== 'Negative'` was meant, at two independent sites | 22/22 | 2 of 24 | `engine.ts` |
| `asohav-05-library-write-validation` | five input-trust fixes in an Express route and its helper file; **hand-scoped tests** | 14/14 | 8 of 24 | `library.ts`, `adminLogic.ts` |
| `asohav-06-bond-cap-setting` | a hardcoded cap at six sites; **hand-scoped tests** | 93/93 | 3 of 97 | `logic.ts` |
| `asohav-07-rapport-clamp` | a ruleset change landing as a bug fix: an over-eager clamp, so the old test must be replaced | 5/5 | 1 of 5 | `party.ts` |
| `asohav-08-end-combat-clears-strain` | a missing cascading side effect across separate records; the repo call shapes are pinned in the prompt | 18/18 | 1 of 20 | `combat.ts` |
| `asohav-09-seed-virtue-conformance` | data/spec conformance against a Markdown document; **new test file** (the full shared suite is the baseline); symptom-only prompt | 368/368 | 1 of 371 | `seedLibrary.ts` |

`kane-10` to `kane-14` share one base (`605a2e0`, a nine-bug audit commit; each
task uses only its own bug's files) and `lfc-04`'s base is `lfc-07`'s fix
commit. Shapes the suite did not have: three tasks with two source files
(`kane-14`, `lfc-07`, `asohav-05`), two with a brand-new test file (`kane-14`,
`asohav-09`), three spec reversals where an existing test must be rewritten
(`kane-09`, `asohav-03`, `asohav-07`), React component and hook tests
(`kane-10`, `kane-11`, `kane-14`), a security cluster (`kane-10`, `lfc-05`,
`lfc-04`), and a prompt that names the symptom and the source of truth but not
the wrong value (`asohav-09`).

**How they were checked.** Each entry ran through the real
`tests/test-tasks.ps1` against a local clone, with a stand-in `opencode` that
applies a known change instead of calling a model (the stand-in and the
reference patches lived in the session scratch until 2026-10-27, when they
were archived in [audit-2026-09-29/validation-rig/](audit-2026-09-29/validation-rig/)),
in a fresh worktree at the pin:

- `-DryRun`: install and `setup` work, the baseline equals `baselineExpect`,
  and the acceptance tests fail on the untouched base.
- `ref`, the upstream fix and tests restricted to `allowFiles`: every gate
  PASS and acceptance PASS.
- `srconly`, the fix without tests: failsOnOld FAIL (the PR #82 trap, caught);
  the suite fails too for the three spec reversals, because an existing test
  encodes the old rule.
- `testsonly`, the tests without the fix: scope, suite and acceptance FAIL.
- `ref` again under four environments (ambient, `MANAPOOL_API_KEY` and
  `DATABASE_URL` unset, both set to dummy values, `TZ=Pacific/Auckland`) and
  three repeats: the gate results were identical in all 18 tasks, so no pin was
  needed beyond the ASoHaV rule below. `lfc-04`, `lfc-05` and `lfc-07` do not
  need `lfc-02`'s `MANAPOOL_API_KEY` pin.

The first battery ran against the previous, stash-based harness, one lane per
repository. A second ran the 18 tasks against the harness as merged here with
six lanes at once, two per repository clone (the case the stash made unsafe),
and reproduced all 72 runs (18 tasks × `ref`, `srconly`, `testsonly` and a
repeat of `ref`) exactly, acceptance details included, with no stash or restore
warning and an empty stash in every clone.

**Acceptance.** 15 of the 18 carry an `acceptance` block whose `commit` is the
upstream fix commit and whose `files` are its test file (informational, never a
gate; `ref` is the label `upstream-fix`). The prompts pin every name those
tests depend on and a model could not guess (`kane-14`'s `instanceId` prop,
`lfc-07`'s `splitDigestMessage` and `DISCORD_MESSAGE_MAX_LENGTH`, `lfc-05`'s
`{ parse: [] }` call shape, `asohav-08`'s `getSheet` and `saveSheet` shapes), so
a correct but differently written fix is not failed on naming. Three tasks have
none: `asohav-05` and `asohav-06` (the oracle would be hand-scoped, not a
commit) and `asohav-09` (the upstream test looks for the `# Basic Moves`
chapter with LF line endings in a 2 MB file and the repo has no
`.gitattributes`, so a CRLF checkout, which git for Windows produces by
default, would fail it for every model without saying why, and a dry run would
still read as "fails on the untouched base"; the prompt tells the model the
file may have either line ending).

**What the gates cannot check.** Mutating the reference fix and running the
upstream tests found the parts they do not pin; for these only the model's own
tests (graded by failsOnOld) can catch a partial fix:

- `kane-14`: the `App.tsx` wiring (reverting it alone stays green; vitest does
  not typecheck and typecheck is not a gate).
- `asohav-06`: two of the six cap sites (the nested `applySpendBond` call in
  `resolveAcceptedBond` and `applySpendBond`'s own lock check), and the lock
  error text. The prompt lists all six behaviours.
- `lfc-05`: the DM send. `lfc-07`: DM delivery as one message, and sending in
  order. Three different correct `splitDigestMessage` designs pass the upstream
  tests; the wrong variants (cut every N characters, repeated headings, kept
  separators, dropped long lines, reversed order, swallowed failures) do not.
- `asohav-05`: a client-sent `0` staying `0` (a `||`-style default survives).
  `asohav-07`: "no upper limit" is pinned only at 13. `kane-10`: the `http:` and
  `data:` schemes. `kane-11`: the unmount guard in the new `.catch`. `kane-12`:
  the `SyntaxError` check. `kane-13`: `power`/`toughness` and the non-adventure
  layouts. `kane-08`: the `amplifies` lookbehind, a colon winning over a later
  "sacrifice", and the exact heuristic for the multi-resource cost.

No gap turned up for `kane-07`, `kane-09`, `lfc-04`, `asohav-03`, `asohav-04`,
`asohav-08` or `asohav-09` in the mutation sets tried (each fix part reverted
alone, plus wrong variants). `kane-08` carries a trap the prompt leaves
unstated on purpose: the death-trigger `rewards` matcher must stay a plain
RegExp (`findQualifier` skips function matchers), and the pre-existing suite
catches a violation (two tests go red).

**Harness changes made on the way.**

- A pinned acceptance commit the clone lacks is fetched from `origin` once
  before it is called missing (`Resolve-AcceptanceCommit`; `run-tasks-batch.ps1
  -SetupOnly` fetches for it too), because the fix commits are on `main` but not
  necessarily in an older clone.
- **failsOnOld no longer uses `git stash`.** Three of the validating agents hit
  it independently: `refs/stash` belongs to the repository, not to a worktree,
  so two tasks of one repo graded at the same time popped each other's stashes
  (the symptom is `stash pop failed` and an acceptance run against reverted
  source). The revert now saves the model's bytes, checks the source files out
  of the pinned base and writes the bytes back, touching nothing outside the
  worktree (`tests/test-revert-source.ps1` replaces `test-stash-args.ps1`; six
  mutants of the mechanism each fail it). The three gate verdicts were already
  decided before the pop, so the hazard reached the acceptance run and the next
  worktree state, not the verdicts; a collision on the stash lock would have
  read as "cannot grade". Corpus check: six pairs of same-repo runs overlapped
  (all `kane` tasks, 2026-09-23, the desktop and node3 terminals); their
  recorded finish times are at least 85 s apart, so their grading windows,
  which last tens of seconds, very probably did not overlap, and no recorded
  verdict is known to be affected. The earlier advice to give each terminal
  disjoint task ids is now sufficient for tasks of one repo too.
- `tests/test-task-env.ps1` checks that every ASoHaV `apps/server` task pins
  `DATABASE_URL` (the `asohav-02` finding applied to the family; `asohav-05`,
  `asohav-07` and `asohav-08` carry it, `asohav-01` pre-dates the rule).

**Not added.** The rest of the 29 candidates, with their pins, for later:

| Candidate | Parent | Why not |
|---|---|---|
| `kane-05` singleton copy limit, `kane-06` commander legality dedupe | `92a8ed0` (`kane-01`'s base) | owner-diagnosed open defects with no upstream fix commit; the tests and a reference fix were authored by the miner, so the oracle is not the project's own (`kane-05` has a trap: a correct fix turns 4 of the 10 original tests red) |
| `lfc-06` autocomplete deadline (fix `64939c4`) | `2383f249101da5a4a39b07af18efa8f85bb311c7` | fits the harness, but the scryfall tests are `MANAPOOL_API_KEY`-sensitive (`lfc-02`'s flake); would need the same `testEnv` pin |
| `asohav-10` odds (fix `46e88f5`), `asohav-11` engine (`e793ff9`), `asohav-12` enemies (`4e5bbcf`) | `44ead5d`, `dae86a9`, `088e5e7` | implement-to-given-tests: the baseline is red by design and the tests exist before the model starts, so `baselineExpect` and failsOnOld do not apply; needs a task kind that protects the test files |
| `asohav-13` misfortune authz (fix `7c5a4de`) | `e909907` | 2 source and 2 test files; gradable now (`allowFiles` takes any number of files), not chosen: partly a feature, 14 red tests |
| lfc multi-file autocomplete (fix `64939c4`), kane fading permanents (`4029a94`) | `2383f24`, `f7d9bc1` | 3 and 4 source files plus tests; gradable now, large prompts |
| asohav web character create (fix `3a7589d`) | `8686bf4` | vitest never goes red, only `tsc` does; needs typecheck as a hard gate |
| kane `parseJsonArray` refactor (no upstream fix) | `2945ca8` | behaviour-preserving: the suite is green before and after and only `tsc` catches a dropped import; needs a refactor kind (no failsOnOld, `tsc` hard gate, a structural check) |

**Running them.** `.\tests\run-tasks-batch.ps1 -SetupOnly` creates the 18 local
`bench/*` labels (the by-hand equivalent is below) and fetches what the clones
lack. On the Windows machine, `.\tests\test-tasks.ps1 -Task <id> -DryRun` per
new task is the first check: it installs, runs the baseline (the table's
`Baseline`) and reports the acceptance tests failing on the untouched base. A
bare `-OnlyMissing` batch now queues 18 tasks for every seat, which is hours;
pick tasks with `-Tasks`. **Report the new tasks as their own cohort.** The
standings in this document and in `tests/results/README.md` are over the
original nine; do not pool the two until each seat has comparable runs on
both.

```powershell
# C:\Projects\KaneEnabler
git fetch origin
git branch bench/find-qualifier-type 10889539112089dcd122014f934520f9f11cf558
git branch bench/aristocrats-false-positives 45095ab148d27fdbe20765a112d1dd7d743e4fcd
git branch bench/colour-filter-subset f0abf087f92323e69a0a706e14c22b427fb80d31
git branch bench/combo-permalink-scheme 605a2e080cfddee855337f1b3d0b9cf7e48ddd6e
git branch bench/useauth-session-reject 605a2e080cfddee855337f1b3d0b9cf7e48ddd6e
git branch bench/error-handler-400 605a2e080cfddee855337f1b3d0b9cf7e48ddd6e
git branch bench/front-face-field 605a2e080cfddee855337f1b3d0b9cf7e48ddd6e
git branch bench/undo-toast-timer 605a2e080cfddee855337f1b3d0b9cf7e48ddd6e

# M:\Projects\LFCbot
git fetch origin
git branch bench/admin-manage-server-permission e644702a6ce9753b69ca3291e1bdc388e2d1a7d3
git branch bench/digest-allowed-mentions 6f5a5038aef79c2ccdcd460d9ebfa9c6b2e16cef
git branch bench/digest-split d6a5338d809407d181b7d74eef064bbd0d81ffa2

# M:\TTRPG\A Story of Heroes and Villains
git fetch origin
git branch bench/glossary-depth-flatten 5c891936847a844bb23dd74b02aa1fa6f1525f84
git branch bench/neutral-status-polarity f15a58cb9ef29c3b511caa0d88949a7b10686874
git branch bench/library-write-validation 79b369d7ba01ed02affa6534a33ef698d17b5518
git branch bench/bond-cap-setting 84719041b3312cab3e49901dea20d7129bb24761
git branch bench/rapport-clamp d73d6c978f478e3aca5fb836683fcfe639debd43
git branch bench/end-combat-clears-strain 9afb9112b0e2596edac0e7fe4055149512ab3b62
git branch bench/seed-virtue-conformance 8686bf41c9ac130bd521f05e056460ca777f43bf
```

**First model run (2026-10-03): `qwen3.6` on all 18, 11 of 16 valid graded runs
pass.** Desktop, Ollama 0.34.3, opencode 1.18.34, num_ctx 65536, limit.output
8192, small model `qwen2.5-coder-3b-cpu`, keep-alive 4h, 900 s run cap; then a
follow-up of four at 1800 s. Rows and transcripts are in `tests/results/`
(`2026-10-03T16:00`–`17:33`).

- **Clean (all gates PASS), 11:** `kane-09` to `kane-13`, `lfc-04`, `lfc-05`,
  `asohav-03`, `asohav-04`, `asohav-07`, `asohav-08`; 1.3 to 12 minutes each.
- **Test does not catch the bug, 1:** `kane-14` (fix and tests written, suite
  green, the new test still passes with the fix reverted).
- **Output cap, 2:** `lfc-07` (one step) and `asohav-09` (after six working
  steps) ended on a step that spent all 8192 output tokens with no edit.
- **Long context, 2 (the 1800 s follow-up):** `kane-07` and `kane-08` timed out
  at 900 s still reading (18–19 reads and searches, no edit). At 1800 s neither
  timed out and both failed: `signals.ts` and its test cost ~31k tokens, so
  `kane-07` overflowed into OpenCode compaction and wrote a plan instead of the
  change, and `kane-08` lost the task at 46,576 tokens of context.
- **Not a measurement, 4 rows:** `asohav-05` and `asohav-06`, twice each. The
  repo's `CLAUDE.md` at those pins is ~280 KB, the first request ~83k tokens,
  and Ollama truncated it to 32,770, dropping the system prompt, tools and task
  (`tests/results/README.md` → "Prompt truncated by Ollama"). Any 64k seat
  fails them the same way; the harness now detects this and records no row.

The failure classes are the seat's known limits (output cap, long context),
plus one weak test.

**Second run (2026-10-03 evening): the same 16 active tasks, 11 of 15 graded
runs pass.** Same opencode, Ollama, context, output limit and companion as the
first; 1800 s cap for all 16 (`2026-10-03T19:21`–`21:32`).

| Across both runs | Tasks |
|---|---|
| Pass both (10) | `kane-09` to `kane-13`, `lfc-04`, `lfc-05`, `asohav-03`, `asohav-04`, `asohav-08` |
| Pass one of two (2) | `asohav-09`: output cap, then a pass (20 min, 11 edits). `asohav-07`: a pass, then a correct source fix (the upstream tests pass on it) beside a test file that does not parse (a note written as code, not a comment) |
| Fail both (4) | `kane-14`: a correct fix both times (upstream tests pass), a test that passes with it reverted both times. `kane-07`: no edit, then a wrong fix (the upstream test still fails). `lfc-07`: output cap, then a fix that fails 3 of the 13 upstream tests. `kane-08`: no edit, then the 1800 s cap with 29 reads, searches and shell calls and still no edit (no row) |

The ten double passes are the seat's reliable ground on this set; the long-context
pair (`kane-07`/`-08`) failed both times in different ways, so that limit is
real, not noise. `asohav-09` passing once it did not hit the 8192 cap is a mild
argument for trying a higher `limit.output` on this seat, not a strong one.
`asohav-07`'s run also exposed a grading flaw: with the suite already red,
`failsOnOld` recorded a `PASS` it never measured. It is `SKIP` from now on
(`tests/results/README.md` → "What counts as a pass").

**The light seat overnight (2026-10-03 22:36 – 10-04 03:27): `qwen3:8b` 0 of
17, `qwen3.5:9b` 9 of 16.** The question was whether `qwen3:8b`, the main seat
of three of the four live profiles (`dev-workflow-resident`, `dev-desktop-only`,
`dev-node3`), can do real work under today's harness, and whether `qwen3.5:9b`
is the replacement. Every active task each seat had no graded row for: the 16
new tasks for both, plus `lfc-03` for `qwen3:8b`. Desktop, the resident
profile's companion (`qwen2.5-coder:7b`), opencode 1.18.34, Ollama 0.34.3,
1200 s cap. Attempts counted the DP11 way (timeouts and crashes are attempts):

| seat | ctx / limit.output | attempts | pass | graded fail | timeout | crash |
|---|---|---|---|---|---|---|
| `qwen3:8b` | 32k / 4096 | 17 | **0** | 12 | 5 | 0 |
| `qwen3.5:9b` | 64k / 4096 | 16 | **9** | 4 | 1 | 2 |
| `qwen3.6` (first graded run of each, for scale) | 64k / 8192 | 16 | 11 | 5 | 0 (2 at the 900 s cap, re-run at 1800 s) | 0 |

- **`qwen3:8b` cannot hold an agent seat on these repos.** None of its 12
  graded runs passed every gate; on the desktop it is 1 of 47 graded runs
  across the whole corpus, and was 0/9 in step 6 above. Three runs changed only tests and never
  the source (`kane-14`, `lfc-05`, `asohav-07`), two made edit calls that left
  the tree unchanged (`kane-08`, 36 calls; `kane-10`, 5), and the rest wrote
  tests that pass with the fix reverted, or broke the suite. It repeats writes
  the way `qwen3:14b` did before it was unseated: 108 calls on `lfc-05`, 68 on
  `lfc-04`, 36 on `kane-12`. No run touched a file outside the task's
  `allowFiles`. 32k was not the problem: Ollama truncated no prompt all night,
  `asohav-03`'s ~19k-token instruction file included.
- **`qwen3.5:9b` passes what `qwen3.6` passes, faster, and misses where it
  misses.** Passes: `kane-09` to `kane-13`, `lfc-04`, `lfc-05`, `asohav-04`,
  `asohav-07`, the passes mostly 1–2 minutes each (`kane-09` 7). Misses:
  `kane-14` (the same weak test `qwen3.6` wrote twice), `kane-07` (suite red),
  `asohav-03` (output cap at 4096), `asohav-09` (no write/edit call; it created
  a stray `temp_ruleset.txt` through the shell), `lfc-07` (1200 s cap). 9/16
  against `qwen3.6`'s 11/16 does not separate the two at N=1.
- **The two crashes are the known `qwen3.5` template bug, so they count
  against the seat.** `kane-08` and `asohav-08` ended on an Ollama 500 from
  the model's chat template, `Jinja Exception: No user query found in
  messages`, at 49.8k and 54.1k tokens of context: the error recorded at 59.4k
  after compaction (DP8 above) and on `kane-02` (2026-09-23). The harness files
  them as `_INFRA_` with no row because opencode exited non-zero, and
  `-OnlyMissing` would retry them, but they are a property of the seat: a long
  session on `qwen3.5:9b` can end on this error.
  *Corrected 2026-10-04: neither the 59.4k one nor these followed a
  compaction. Each is a request over `num_ctx` that Ollama cut from the front,
  and other seats lose their task silently in the same spot ("Context
  overflow" below). They still count against the seat, the same as
  `qwen3.6`'s graded silent loss on `kane-08`.*

What this means: the profiles that seat `qwen3:8b` are seating a model that
passes nothing on real tasks. `qwen3.5:9b` is the evident replacement for the
desktop ones, after (1) reproducing the template crash in a long interactive
session and finding a workaround or accepting it (*done 2026-10-04: it is a
context overflow with no seat-side workaround; "Context overflow" below*),
and (2) the same
preconditions as any re-seat above (`-Reliability` is met, DP10; a
plain-language trial; the companion re-measured). `dev-node3` stays on
`qwen3:8b` until `qwen3.5:9b` is probed on node3. Owner decision.

**`qwen3.5:9b` on node3 (researched 2026-10-05; on hold until the server
runs).**
- **Memory.** The desktop's copy is a Q8_0 GGUF import (2026-09-18). At about
  10.4 GiB at 64k it does not fit node3's 10 GB.
- **The registry build.** `qwen3.5:9b-q4_K_M` (blob `02d45dc1cf45`, 5.63 GB
  plus the vision projector) should fit fully on the GPU at 64k: about
  7.3 GiB with q8_0 KV.
  - The model is cheap on context: only 8 of its 32 layers hold KV, 1,088 MiB
    at 64k (measured on the desktop).
- **It is a different seat from the desktop's**, so the desktop rows don't
  carry over:
  - Q4 instead of Q8;
  - Ollama's built-in `qwen3.5` renderer and parser instead of the GGUF's
    Jinja template;
  - the registry's sampling defaults.
- **Its overflow will probably be silent.** The desktop's "No user query
  found" crash comes from that Jinja template, so on node3 an overflow will
  probably be silent task loss. The harness's log-based truncation check reads
  only the local Ollama.
- **Done so far (owner-approved, 2026-10-05):** pulled to node3 (6.55 GB,
  digest verified).
- **Not done yet:**
  - bake `num_ctx 65536` and check the renderer survives;
  - add an `ollama-node3` entry with `limit`;
  - probe with `test-toolcalls.ps1 -HostLabel node3`;
  - add a `run-tasks-models.tsv` row;
  - give it its own task rows.
- **Read node3's KV and flash-attention settings first.** Its log needs a
  login: SSH has no key set up.

**`qwen3.5:9b`'s second run of the same 16 (2026-10-04 15:46 – 17:34): 9 of 16
again.** Same setup, after the PR #87 merge but on the pre-#87 harness (the
change does not touch single-turn runs). 9 passes, 5 graded fails, 2 crashes,
0 timeouts.

| | tasks |
|---|---|
| passed both runs | `kane-10`, `kane-11`, `kane-12`, `kane-13`, `lfc-04`, `lfc-05`, `asohav-07` |
| failed both runs | `kane-07`, `kane-14` (`qwen3.6` fails both of its runs of these too) |
| crashed both runs | `kane-08` |
| different each run | `kane-09` pass → fail (31 writes, out of scope), `asohav-04` pass → fail, `asohav-03` fail → pass, `asohav-08` crash → pass, `asohav-09` fail → crash, `lfc-07` timeout → fail |

- **18 of 32 attempts across the two runs, against `qwen3.6`'s 22 of 31 graded
  runs of the same tasks with no crash.** The 9b is reliable on the small,
  clearly scoped repairs and erratic beyond them: 6 of 16 tasks changed result,
  and some passes were costly (`lfc-05`: 24 writes and 713 s, against 3 writes
  and 110 s in the first run).
- **Two graded fails had a correct fix.** On `kane-14` and `asohav-04` the
  upstream fix commit's own tests passed (acceptance `PASS`), but the model
  left the suite red. The gates are right to fail them; it is the model's own
  test, not its fix, that is wrong.
- **All four crashes so far are the template error, at 49.9k–54.4k tokens of
  context** (both runs: `kane-08` twice, `asohav-08`, `asohav-09`), plus the
  59.4k one after compaction (DP8). Not yet known whether opencode rewrites the
  history at that size or the template trips on something else. That is the
  next measurement, and a derived model without the template's `raise` is the
  candidate workaround. *Measured the same day ("Context overflow" below):
  each is a request over `num_ctx`, none followed a compaction, and the
  derived model is withdrawn, because it would turn the crash into silent
  task loss.*

**`asohav-05` and `asohav-06` retired (owner decision, 2026-10-03).** The
manifest marks them `retired` (date, reason, evidence): they keep their ids,
pins and rows, `test-tasks.ps1` and `run-tasks-batch.ps1` leave them out of
`all` and the picker and refuse them by name unless `-IncludeRetired`
(`tests/test-retired-tasks.ps1`). The reason is that the oversized file is not
daily use: the ~280 KB `CLAUDE.md` existed 2026-09-10 to 09-12, and the owner
trimmed it to 16 KB, which is what OpenCode loads in that repo today.

- **Way back (not built):** a new id per task (`asohav-05b`, `asohav-06b`) on a
  base that is the original pin plus the first trimmed `CLAUDE.md`
  (`47bf270`, 2026-09-12, 15,643 bytes), chosen because it describes the code
  as it was at the pins; today's file describes features that do not exist
  there. The pin itself cannot move under the old id, and swapping the file in
  the worktree during a run would trip the scope gate. Needs a bench branch
  pushed to the asohav repo, so it is the owner's call.
- **Open question first: how should a task treat the repo's instruction
  file?** OpenCode loads a project's `AGENTS.md`, else its `CLAUDE.md`
  ([OpenCode rules](https://opencode.ai/docs/rules/)), into every request. Of
  the 27 pins, 12 load a `CLAUDE.md` and 15 an `AGENTS.md`, from ~180 tokens
  (KaneEnabler's, which also tells the agent to run
  `pnpm dlx @tanstack/intent@latest`, a network fetch, before substantial
  edits) to ~19k (`asohav-03`) and ~70k (the two retired). Options: as pinned
  (today; realistic only where the file was), normalized (a trimmed or
  current file on a new base), or none (`OPENCODE_DISABLE_CLAUDE_CODE=1`
  covers only `CLAUDE.md`, not `AGENTS.md`, so "none" is not symmetric
  across repos). Any change to how a task loads it is a new era for that
  task's rows. `asohav-03`/`-04` (77 KB and 56 KB, 14–19k tokens at the start
  of every request) fit and passed, but carry part of the same distortion.

### Context overflow: the `qwen3.5:9b` "template crash" and silent task loss (2026-10-04)

**Finding: `qwen3.5:9b`'s `No user query found in messages` is not a template
bug. It is what a context overflow looks like on that one model; every other
seat overflows silently and carries on without its task.**

- **Mechanism, read in the source of the versions we run:**
  - **opencode 1.18.34** compacts when the *last step's* token count reaches
    `limit.context − limit.output`, which is 61,440 for a 64k seat with a 4096
    output limit ([opencode `session/overflow.ts` at v1.18.34][oc-overflow]).
    The tool output that step produced isn't counted, and it all goes into
    the next request. One `read` returns up to ~50 KB, about 15k tokens, so a
    session at ~50k plus one large read sends a request over `num_ctx` with
    no compaction first.
  - **Ollama 0.34.3** then drops messages from the front until the rest fits,
    keeping only system messages, and logs it at debug level
    ([Ollama `server/prompt.go` at v0.34.3][ollama-prompt]).
  - **The task prompt** is the first message after the system prompt, so it
    goes first.
  - **`qwen3.5:9b`'s template** (the GGUF's own) refuses a conversation with
    no user message, and Ollama returns a 500. The other seats' templates
    render the conversation, and the model goes on without its task.
  - **The harness's truncation check** reads Ollama's info-level `truncating
    input prompt`, so it caught neither case.
- **Proof:**
  - A logging proxy between opencode and Ollama captured kane-08's failing
    request on a third run. It contains the user message, so Ollama must have
    removed it before rendering.
  - Replayed to Ollama as captured, the request fails the same way. The same
    request with only its last tool result cut to 2,000 characters succeeds,
    at 61,704 prompt tokens.
- **All 7 `qwen3.5` crashes on record are this overflow, and none followed a
  compaction.** They are `kane-02` twice at 32k (09-23 and 09-26), `lfc-03`
  at 59.4k (09-27), `kane-08` twice, `asohav-08` and `asohav-09` (10-04). The
  earlier write-ups said the `lfc-03` one came "after compaction"; it did not.
- **The silent version is in the corpus.** On `kane-08`, `qwen3.6` lost the task
  in all three of its runs (2026-10-03).
  - In the graded run, its reply after the drop was "I see you've shared the
    `signals.test.ts` file, but I don't see a specific question or task", and
    it stopped: a FAIL.
  - The other two drifted until the time limit.
  - At 32k on 2026-09-26, the same happened to `laguna-xs-2.1` and
    `nemotron-3.5-lightning` on `kane-02`, and to `nemotron` on `lfc-03`.
  - Every case is on a task whose files run to thousands of lines
    (`signals.ts` is 2,742).
- **A second compaction failure: a loop.** `qwen3:8b` on `asohav-03` (32k)
  compacted 14 times. The repo's ~19k-token `CLAUDE.md` keeps the prompt right
  after compaction (29.2k) above the 28,672 threshold, so it compacted again
  at once, until the time limit.

**Trial: compact earlier. Not adopted.**

The overlay was loaded with `OPENCODE_CONFIG`, so neither the live config nor
`tests/results/` changed:
- `limit.input` set to context − output;
- `compaction.reserved: 16000`;
- `preserve_recent_tokens: 8000`.

`qwen3.5:9b` then compacts at 45,440 and `qwen3.6` at 41,344.
`compaction.reserved` only applies to a model that sets `limit.input`.

Five runs, with no overflow and no crash:

| task | seat | result |
|---|---|---|
| `kane-08` | both | FAIL: each compacted at ~50k, then stopped right after, with 0 edits |
| `asohav-03` | `qwen3.6` | PASS, peaked at 39k, no compaction |
| `asohav-03` | `qwen3.5:9b` | FAIL at the 4096 output cap, as its first run did |
| `kane-07` | `qwen3.6` | suite FAIL, as both earlier runs |

- **Why kane-08 stopped.** After an automatic compaction opencode sends a
  hard-coded "Continue if you have next steps, or stop and ask for
  clarification if you are unsure how to proceed." ([opencode
  `session/compaction.ts` at v1.18.34][oc-compaction]). Under `opencode run`,
  a model that answers it in prose ends the run.
- **Why not adopt.** Among graded 64k runs of these two seats, 4 of the 18
  that compacted passed. The new thresholds would have made 15 more runs
  compact, and 11 of those passed. On 64k seats the overflow costs one task
  (`kane-08`), so earlier compaction would cost more than it saves.
  - Caveat: hard, long tasks are the ones that compact, so 4 of 18 overstates
    what compaction itself costs.
- **This also retracts the workaround proposed above**, a derived
  `qwen3.5:9b` without the template's `raise`. It would turn the visible crash
  into the silent task loss.

**Built (`tests/test-context-events.ps1`):**
- Every run JSON records `contextEvents`:
  - compactions, and whether the run ended right after the last one;
  - front-drops: the next step reuses under half the previous prompt from
    the cache, the request is estimated over `num_ctx`, and no compaction is
    involved;
  - the peak prompt;
  - `compactionConfig`: the threshold opencode compacts at, so a change to it
    shows as a new era.
- A front-drop is a WARN.
- A template crash's `_INFRA_` detail names the overflow.
- Grading is unchanged.

**Decided (owner, 2026-10-04): a front-drop run stays graded** on its end
state, as in a real session. Unlike truncation, it is what the seat and
client really do mid-session; `contextEvents` marks it.

**Compaction is the bigger problem. Owner's choice (2026-10-04): first test
whether a plain automatic "continue" rescues a run that stalls after
compaction**, before tuning `preserve_recent_tokens` or `tail_turns`. Those
two settings barely apply in a harness run anyway: opencode keeps whole
*turns*, and a single-prompt run is one turn. The owner's standard settles
the framing. They chat in one window and never switch models or settings,
and approvals in the chat are wanted (for now, more rather than fewer). A
stall after compaction is therefore a defect even though "they could just
type continue".

**Compaction nudge diagnostic (2026-10-04/05): a plain automatic "continue"
rescues the stall.** `test-tasks.ps1 -NudgeAfterCompaction` sends one fixed
message into the same session (`opencode run --session`) when a run ends
after a compaction. It sends at most one per compaction and two per run. The
message keeps the owner's approvals:

> Your context was just compacted; the summary above is what you have. Carry
> on with the original task now: use your tools to make the change and check
> it, instead of describing next steps. Stop and ask only for a decision that
> is mine to make: approving a plan, a requirement that is unclear, or
> anything destructive or hard to undo (deleting files, force-pushing,
> secrets, dependencies, CI).

The cells were those where a current seat's graded run had failed by stopping
after compaction. Default config. Nudged runs are *assisted*, so their 13
runs live in `tests/results/compaction-nudge/` and never in
`tasks-summary.tsv`.

| what happened after compacting | runs | outcome |
|---|---|---|
| kept working | `asohav-01` ×2, `asohav-02`, `lfc-07` ×2 (`qwen3.5:9b`) | 2 PASS, 3 timeouts |
| had already finished; nudged, confirmed done | `kane-09` (`qwen3.5:9b`) | PASS |
| **stalled; nudged; resumed** | `kane-09` (`qwen3.5:9b`) | correct source fix (the upstream fix's tests pass), but its own test left the suite red and a stray `.bak` file failed scope |
| **stalled; nudged; resumed** | `kane-07` ×3 (`qwen3.6`) | **2 PASS** (all gates and the upstream tests); 1 resumed, then ended on a step that used all 8,192 output tokens with no output |
| stalled; not nudged (first, narrow trigger) | `kane-07` ×2 (`qwen3.6`) | FAIL, 0 edits |
| no compaction | `asohav-02` (`qwen3.5:9b`) | suite FAIL |

- **All 4 genuine stalls resumed once nudged, and `kane-07` went from 0 of 4
  to 2 of 3 passes.** So the stall is cheap to fix. It is not the summary
  losing the task. These are assisted runs, and the sample is small.
- **The common stall comes late.** `qwen3.6` re-reads for a few steps after
  compacting, then stops on a recap ("So far I've been working on fixing
  `findQualifier`…"). The first trigger, "stopped within two steps of the
  compaction", missed both such runs. It now fires on any prose-only stop
  after a compaction (`contextEvents.endedWithoutToolCall`). The three
  2026-10-05 runs used the new trigger.
- **The next limit is `limit.output`.** Two `kane-07` runs spent a whole
  step's 8,192 tokens with no output after the nudge. One recovered, one
  ended there. Worth measuring separately; the earlier note that `asohav-09`
  passed once it stopped hitting the 8192 cap points the same way.

**The plugin: `opencode/plugins/compaction-continue.js` (2026-10-05).** The
diagnostic's nudge only comes after a run has ended. The owner's real
experience needs it inside the session, so the plugin does it there. It uses
opencode 1.18.34's hooks, all marked experimental
([`compaction.ts`][oc-compaction]):

1. **Rewrite.** `experimental.chat.messages.transform` replaces, in what the
   model is sent, opencode's "Continue if you have next steps, or stop and
   ask…" with the nudge text above plus the original request, verbatim. The
   stored message is unchanged.
2. **Summary.** `experimental.session.compacting` asks the summary to carry
   the original request verbatim.
3. **Idle continue.** The `event` hook watches for the session going idle.
   It sends the nudge text as a new user message only when all of these hold:
   - the last compaction auto-continued;
   - the owner hasn't written since;
   - the model's last step ended without a tool call or an error;
   - the reply doesn't end on a question.

   It sends once per compaction and at most three times per session. It skips
   subagent sessions. `HOMELAB_COMPACTION_IDLE_CONTINUE=off` turns it off.

**Trial of 1 and 2 alone, unassisted (5 runs, `tests/results/compaction-plugin/`).**
The harness can't exercise 3: `opencode run` exits the moment the session
goes idle. `test-tasks.ps1` therefore turns 3 off for its runs.

| cell | runs | outcome |
|---|---|---|
| `kane-09` × `qwen3.5:9b` | 2 | **2 PASS**, one of them through a compaction (19 edits after it) |
| `kane-07` × `qwen3.6` | 3 | **0 PASS** |

The three `kane-07` runs:
- **Run 1** kept working after compacting, then ended on a step that used all
  8,192 output tokens with no output (`outputCapHit`).
- **Run 2** made one edit, with a `while (re.exec(...))` on a regex without
  the `g` flag. That's an infinite loop, and the suite FAILed on it. It then
  re-read for 3 steps and stopped with an empty reply. Its suite hung for
  2 h 20 min because `-CommandTimeout` was never enforced (fixed in PR #91);
  the gate verdicts are unaffected.
- **Run 3** re-read for 4 steps and stopped on a recap ("Now I have the full
  picture. The bug: …") with no edit.

The rewrite reached the model in every compacted run: 4 model calls each,
counted from the plugin's evidence log. So **rewriting the message cut the
stalls but didn't stop them**: 2 of 3 `kane-07` runs still stalled. A fresh
"continue" after the stop is what worked in the diagnostic (2 of 3 passes).
That is why the plugin has 3.

**Evidence for 3.** The cells' numbers are the diagnostic's, because the
harness's nudge is the same message, sent at the same moment, to the same
session. The plugin's own mechanics are checked live: real `opencode serve`
with the plugin, against a scripted stand-in model that compacts and then
stops on a recap. The model gets the rewritten message, the session gets
exactly one idle continue, the model is sent it as is, and nothing follows
once it has finished. A control, with the idle continue disabled, fails those
checks. All of this is in `tests/test-compaction-plugin.ps1`.

**Installed for daily use (2026-10-05, the owner's call).** It's a `plugin`
entry in the global config template. From then on, every desktop session has
it, harness runs included, with the idle continue switched off for those. So
benchmark rows from then on are a new era: their run JSON's
`opencodePlugins` names the plugin.

**The daily configuration, measured (2026-10-05 evening, `tests/results/compaction-daily/`).**
Setup: the installed plugin plus `-NudgeAfterCompaction`, `qwen3.6`, one run
per context-heavy cell it has failed. The nudge stands in for the plugin's own
idle continue: same text, same moment, same session. These are assisted runs.

| cell | result | before (`qwen3.6`) |
|---|---|---|
| `kane-07` | **PASS**: two compactions, two stalls, resumed after each nudge, 7 edits | no help 0/2, nudge 2/5, plugin alone 0/3 |
| `kane-07` | correct fix (the upstream fix's tests pass), but its own test also passes on the old source: `failsOnOld` FAIL | |
| `asohav-02` | **PASS**, no compaction | 2/4 |
| `kane-08` | FAIL, 0 edits: a front-drop, then after the nudge a step that spent all 8,192 output tokens with no output | 0/1 |
| `lfc-07` | FAIL, 0 edits: an output-cap step five minutes in, no compaction | 0/2 |

- **The plugin with the continue does what it was built for.** On `kane-07`,
  every stalled run that got a fresh continue now resumes. In this batch both
  produced the correct source fix.
- **What's left isn't stalls.** It's the 8,192 `limit.output` (`lfc-07`,
  `kane-08`) and Ollama's front-drop (`kane-08`, the control).
- **The output limit (owner's question, 2026-10-05; parked).**
  - Across all 68 `qwen3.6` transcripts, 11 of 676 steps hit the cap. Every
    one was 3–5 minutes of hidden thinking with no visible output. 4 recovered;
    7 ended their run, and 5 of those runs failed.
  - Raising the limit is not free. opencode compacts at
    `limit.context - limit.output` when no `limit.input` is set
    ([`overflow.ts`][oc-overflow]), so 16,384 would compact at 49,152 instead
    of 57,344. That is the direction of the earlier-compaction trial that was
    rejected.
  - Keeping the threshold with `limit.input` and `compaction.reserved` would
    let a long prompt plus a long reply exceed `num_ctx`.
  - Measure it before changing anything: a separate trial at 16,384 on the
    cells where the cap ended a run, plus a look at the thinking text, to see
    whether the capped steps are loops.

**Is this OpenCode, or the plan? (2026-10-05, recorded, not pursued yet)**

The failures here come from four layers, and only one is OpenCode's:

| layer | whose | would another client fix it? |
|---|---|---|
| a 64k window against repo files of thousands of lines (two reads of `signals.ts`, ~40k tokens) | hardware and model size | no: every client has the same window until more VRAM joins (the server's 4070 Ti Super, node3) |
| over-long requests silently cut from the front | Ollama ([`server/prompt.go`][ollama-prompt]) | partly: Ollama does it to any client, but a client that keeps requests under `num_ctx` never triggers it |
| when and how a session compacts: too late (new tool output uncounted), a summary built from tool results cut to 2,000 characters, the "or stop and ask" follow-up | OpenCode ([`overflow.ts`][oc-overflow], [`compaction.ts`][oc-compaction]) | possibly: this is where clients differ |
| carrying on after a compaction | the model | partly: prompting or a nudge helps, but a 9–35B local model is weaker at it than a hosted one |

So the plan, one chat window with the fleet supplying the models, is not
what fails. Candidate clients noted for a later comparison:

- **Claude Code on local models.** Ollama serves an Anthropic-compatible API,
  so Claude Code can be pointed at it with `ANTHROPIC_BASE_URL`; Ollama's page
  advises 64k context or more for larger repositories ([Ollama: Claude
  Code][ollama-claude-code]). That is the experience the north star
  describes. Its system prompt and tool list are large and unmeasured here,
  which matters on a 64k seat (see the preamble budget in AGENTS.md).
- **OpenClaw** is "a personal AI assistant" that bridges messaging apps to AI
  coding agents through a gateway, and wants at least 64k context with local
  models ([Ollama: OpenClaw][ollama-openclaw]). It is a front end that
  drives coding agents, not a replacement for one, so it does not change any
  layer above.

**How to decide, when it's time: measure, don't switch on impressions.** The
harness grades the end state (tests, scope, acceptance), which doesn't
depend on the client. Only how a run is launched and its transcript read is
OpenCode-specific. Making the client a swappable part, as the serving engine
already is, would let a candidate run the same tasks, starting with the
context-heavy cells where OpenCode failed (`kane-07`/`-08`/`-09`,
`asohav-02`, `lfc-07`). A different client is a new era for its rows.

[ollama-claude-code]: https://docs.ollama.com/integrations/claude-code
[ollama-openclaw]: https://docs.ollama.com/integrations/openclaw
[oc-overflow]: https://github.com/sst/opencode/blob/aec0b9a6d8898f68f923aaf08b7306d931fd9d76/packages/opencode/src/session/overflow.ts
[oc-compaction]: https://github.com/sst/opencode/blob/aec0b9a6d8898f68f923aaf08b7306d931fd9d76/packages/opencode/src/session/compaction.ts
[ollama-prompt]: https://github.com/ollama/ollama/blob/6383a0fa9cbf97494b847226e189f6e36b401a08/server/prompt.go

### Real-use tasks: the owner's own prompts (planned 2026-10-04)

Every task above is a guided repair: the prompt, written by Claude, names the
file, the function and the bug, asks for a test, and the run is one turn. The
north star is plain-language requests in longer sessions, which is where the
seats fail (compaction, losing the thread at 45–60k, `qwen3.5:9b`'s template
crash). The owner's own Claude Code, OpenCode and Codex sessions are on the
desktop, and they show the gap in aggregate (2026-10-04, 608 prompts in 73
sessions with a typed opener; the harness's scripted canary sessions, Codex's
approval-reviewer messages and injected skill text are left out):

| | owner's opening prompts | guided task prompts |
|---|---|---|
| length (median) | 43 words (OpenCode 28, Codex 43, Claude Code 50) | ~400 words |
| names a file | 19% | 100% |
| names a function | 1% | 100% |
| mentions tests | 16% | 100%, and requires one |
| sessions of one turn | 29% (40% run 4–10 turns, 18% run 11+) | every task |

**Owner decisions (workshop, 2026-10-04):**

- **Private layer.** This repo is public, so the sessions and the tasks built
  from them live in a private repo beside it (`HomeLab-private`): the raw
  collection never committed even there, reviewed tasks, hidden tests and
  transcripts committed there. This repo gets the harness code and, per run,
  an opaque task id and the verdicts (`tests/results/real-tasks-public.tsv`).
- **Work sessions are style-only**: anything from the owner's job (a work Codex
  export, anything under `M:\Projects\work`) may inform aggregate statistics,
  never becomes a task, and its text is never committed anywhere.
- **Single-turn first**: the real opening prompt alone, graded on the outcome.
  Multi-turn (scripted or simulated follow-ups) comes later. *Revised after the
  candidate review, below: plan, then "go ahead".*
- **Verbatim or skip**: a task prompt is exactly what the owner typed, with
  redactions only; one that cannot stand alone is not used.
- **Hidden tests decide**, not the model's own test (a real prompt rarely asks
  for one): the real fix commit's test where it has one, otherwise one written
  for the task and reviewed by the owner. The suite must stay green.
- **Guard-rail scope**: no lockfile, env, CI or out-of-package edit, under file
  and line ceilings; the diff is recorded, not graded.
- **Product repos only** (LFCbot, KaneEnabler, ASoHaV); a pilot of about 12.
- A real-prompt task runs with the repo's instruction file exactly as it was at
  its base commit, because that is what the owner's agent saw; this settles the
  instruction-file question above for this track only.

**Built:** the harness support (`grading: "acceptance"`, `scope: "guardrails"`,
`acceptance.dir`, `acceptance.solution`, `-TaskManifest`/`-ResultsDir`; guarded
by `tests/test-acceptance-grading.ps1`), and in the private repo a collector and
reports: 23 candidate openers in sessions that ended in a commit (LFCbot 17,
ASoHaV 6, KaneEnabler 0).

**Candidate review (2026-10-04): no opening prompt is a "change the code"
request.** The owner's openers are research, planning, reviews and operations
questions (deployment, SSH, a VM's updates, migrations); code is asked for later
in the session, once a plan or handoff exists, which is the `/plan` → execute
loop the north star describes. Of the openers, three are documentation edits
(tidy an `AGENTS.md`, add a working-convention rule to it, add Terms of Service
and Privacy Policy pages), kept with simple file checks; the rest are questions
with no code change to grade, or depend on context outside the repo. So the
owner revised the single-turn decision: **a task is the real opener plus one
fixed "go ahead" turn** (`opencode run --session` continues it), graded on the
end state. Open design question before building it: the features those plans
led to were large (sealed products took about ten commits over five days; the
UI review round two releases of 24–27 files), so a fair task needs a small
plan → implementation pair and hidden tests that check behaviour through an
interface the opener or a committed spec fixes, not the real fix's internals.

**Owner decisions on the plan tasks (2026-10-04):** both kinds.
- **Small work packages** after a committed contract or plan, graded by hidden
  tests against the names the contract fixes. ASoHaV's slice contracts and their
  1–5-file work packages are the model.
- **The real large features** (multi-card input; exact printings with Mana Pool
  links), rated by the owner against a short checklist and reported separately.

The three documentation tasks run first.

**Pilot 1 (2026-10-04): the three documentation tasks, one run each.** Each
hidden check passed `-DryRun` first: it fails on the base and passes on the
owner's real fix, with LFCbot's full suite (83–125 tests) green at every base.

| task | `qwen3.6` | `qwen3.5:9b` |
|---|---|---|
| `real-01` | PASS | PASS |
| `real-02` | FAIL | FAIL |
| `real-03` | PASS | FAIL |

- **`qwen3.6` 2/3, `qwen3.5:9b` 1/3.**
- `real-02` asks to bring an agent-instructions file up to date. `qwen3.6` added
  the two new environment variables but not the five newer modules; `qwen3.5:9b`
  added neither.
- On `real-03`, `qwen3.5:9b` misread the request. It linked the platform's own
  policies instead of writing the bot's: a failure only a real, unspelled-out
  prompt exposes.
- `real-01`'s first-run check failed both models' correct answers because it
  was tuned to the owner's own wording. It was revised, and both passed on the
  re-run. Since then, every hidden check that judges wording must also accept
  other correct phrasings and reject near-misses, checked by a calibration
  script in the private repo, not only fail on the base and pass on the real
  fix. The superseded rows stay under their own fingerprint
  (`tests/results/README.md`).

**Runs 2 and 3 (2026-10-04 15:14 – 15:46), current checks only:**

| task | `qwen3.6` | `qwen3.5:9b` |
|---|---|---|
| `real-01` | 3/3 | 3/3 |
| `real-02` | 1/3 | 0/3 |
| `real-03` | 3/3 | 0/3 |
| **total** | **7/9** | **3/9** |

- The pilot's split held: both seats handle the small, clearly stated rule
  (`real-01`); "is this file up to date" is hard for both (`real-02`), because
  it means comparing a file against the code; and the 9b never wrote the
  pages `real-03` asks for. Its run 2 edited an env template (denied by the
  guard rails) and a deployment doc instead; run 3 changed nothing.
- `real-01`'s two first-run rows under the superseded check are not counted.

**Run 4, the first with the plugin installed (2026-10-05 20:57 – 21:03):
`qwen3.6` 0 of 3.** The runs came straight after the five long
`compaction-daily` runs. They were short (1–3 minutes) and the model fumbled:
- `real-01` added the rule, then deleted its own addition;
- `real-02` hit one failed edit, then declared the file up to date;
- `real-03` wrote one of the two pages.

The plugin had no part in them: no compaction, no rewrite, and its idle
continue is off under the harness. It was nonetheless the only recorded
difference from runs 1–3, so it was tested directly.

**A/B, the plugin on and off (`OPENCODE_PURE=1` skips external plugins for
one process), 21:13 – 21:31.** `real-01` and `real-03`, alternating, twice
each: **8 of 8 PASS, 4 with the plugin and 4 without.**
- So the plugin is cleared, and run 4 was a bad draw: unexplained, possibly
  the long sessions just before it.
- These are diagnostic runs. They are in the private repo
  (`results/plugin-ab/`), not in `real-tasks-public.tsv`, which keeps run 4's
  three rows.

**Two-turn support (built 2026-10-04).** A task's `followUps` are fixed later
turns, sent with `opencode run --session` into the same session and transcript
and graded on the end state (`tests/test-follow-ups.ps1`). In the one local
plan-first session, the owner's real go-ahead was a one-word approval that came
after a scope check, so a short approval is the realistic follow-up.

**ASoHaV's work packages are not on this PC.** None of the 44 local ASoHaV
prompts starts one. All 67 work-package and contract commits (2026-09-22 to
09-24) name one Claude Code on the web session in their `Claude-Session`
trailer. The owner will try to bring that session here (or copy its messages
out) so the verbatim rule can hold. That one session drove nine slices, so its
kickoff messages probably each cover several packages.

**Checklists for the two large features: drafted 2026-10-05, awaiting the
owner's review** (private repo, `reports/large-feature-checklists.md`). There
are 10 observable-behaviour items per feature, 5 of them *must*, each with its
source, the base and done commits, and a verdict rule: PASS if every *must*
holds, PARTIAL if at least half do.
- **Smaller than thought.** Each feature was one commit plus one or two
  follow-ups within a day.
- **Exact printings** has a verbatim opener that stands alone (82 words).
- **Multi-card input** doesn't. Its opener points at a research document the
  owner pasted in a later reply, so the owner decides whether to combine the
  two, make it research-only, or drop it.
- **Rating takes a manual session.** It needs the model's branch running
  against a Discord test server, and a live Mana Pool link needs the owner's
  API key.

**Next:**
- Collect that session and see how its kickoff messages map to packages.
- The owner reviews the checklists.
- Then the plan tasks' pilot.

**TODO:**

- Add the owner's **work Codex sessions** (an export from work) to the style
  statistics: read locally, style-only, never committed.
- The other Codex folders on the desktop (dev-docs, `M:\Projects`, ASoHaV,
  setup folders) stay style-only until the owner marks them personal; LFCbot's
  are personal (2026-10-04).
- Optional: the claude.ai data export, if chat history matters.
- Later: a multi-turn design, informed by how the owner corrects agents.

### Hosted seats on the real tasks: the first batches (2026-10-06/07)

Five [OpenCode Go][opencode-go-docs] seats ran the private real tasks, one run per task, on opencode 1.18.34 with
the compaction plugin installed. The tasks:
- **3 LFCbot tasks** (`real-01`–`03`), each the owner's own prompt, graded by hidden tests.
- **12 work-package tasks** (`wp-*`). Each is an orchestrator's real brief for one slice of the A Story of Heroes
  and Villains V0.6 revision, graded by that slice's contract tests.

Rows are in `tests/results/real-tasks-public.tsv`; what they cost is in `docs/costs.md` → "What a pass costs".

| seat | LFCbot | work packages | not graded |
|---|---|---|---|
| Qwen3.7 Plus | 2/3 | 11/12 | — |
| DeepSeek V4 Pro | 3/3 | 7/7 | 5 refused at the plan limit (1 mid-run) |
| GLM-5.2 | 3/3 | 9/9 | 2 timed out, 1 refused |
| Qwen3.8 Max | 3/3 | 6/6 | 1 refused mid-run, 5 not run |
| Kimi K2.7 Code | 3/3 | — | 12 refused at the plan limit |
| *qwen3.6 (local)* | *9/16 (five batches)* | *7/11 (45-min limit)* | *1 timed out at 45 min* |
| *qwen3.5:9b (local)* | *3/10* | *4/8 (45-min limit)* | *4 crashed (context overflow)* |

- **47 of 49 graded hosted runs passed.** The batches stopped when the Go plan's weekly limit was reached
  (`docs/costs.md` → "Usage limits as observed"). Hosted cells are one run each, so these are signals, not
  standings.
- **The local seats ran the work packages with a 45-minute limit,** qwen3.6 on 2026-10-07 and `qwen3.5:9b` on
  2026-10-09 (below, "Local qwen3.6 on the work packages" and its follow-up). The qwen3.6 cell is the first
  round; a second run of its failures is in the follow-up.

**What the failures show** (transcripts in the private repo):
- **No hosted run compacted.** Go serves these models with up to 1M tokens of context. The biggest request was
  119k tokens, about twice what the local seats hold before they compact. The local failure this roadmap has
  chased (losing the task after a compaction) never arose. The hosted runs avoid it rather than survive it.
- **The local LFCbot failures weren't context failures either.** The runs that recorded it peaked at 11–16k
  tokens. Two other patterns show instead:
  - **Stopping early and claiming success.** On 2026-10-05 qwen3.6 failed all three tasks in 3–5 steps each,
    against 7 of 10 the day before. One run added the requested section, re-read the file, deleted its own
    addition as a "duplicate" and reported success. One stopped after a failed edit without retrying. One wrote
    one of the two pages asked for. The plugin was ruled out earlier (8 of 8 with it switched off), so this is
    run-to-run variance. It's the kind a single run hides.
  - **Incomplete surveys.** `real-02` asks for a document brought up to date with the repo. The hidden tests
    check that the newer modules and environment variables are covered. It failed for qwen3.6 3 times in 4,
    qwen3.5 3 in 3 and Qwen3.7 Plus once. Apart from one early stop, each failure missed some of them.
  - **qwen3.5:9b misread `real-03`.** It wrote deployment notes instead of the two pages asked for, and once
    edited `.env.example`, which the guard rails deny.
- **`wp-5b` is the hardest work package.** Qwen3.7 Plus failed two of its hidden tests, GLM-5.2 timed out
  still working, and DeepSeek was refused before finishing. The two rules Qwen3.7 Plus missed are input checks
  that the slice's contract doc comments imply but don't state. So the task partly measures reading between the
  lines. The owner kept both tests in the grade (2026-10-07).
- **Writes outside the worktree go unchecked.** One GLM run wrote a test config to a temp folder outside the
  worktree while fighting the test setup. The guard rails check only the repo's diff. Harmless here, but it's a
  gap (TODO below).

**Next:**
- ~~Run the local seats on the 12 work packages.~~ qwen3.6 done 2026-10-07, `qwen3.5:9b` 2026-10-09 (below).
- Fill the hosted gaps (Kimi 12, DeepSeek 5, Qwen3.8 Max 6, GLM 3) when the plan's limits allow. The batch now
  checks the plan-wide meters first.

**Done (2026-10-07): writes outside the worktree are now flagged.** `test-tasks.ps1` reads the transcript's
file-tool calls and records each one outside the worktree in the run JSON's `outsideWrites`, with a warning. It
isn't graded. Shell commands aren't parsed, so a redirect in a bash call still goes unseen.

**Decisions taken after these batches (owner, 2026-10-07):**
- **`wp-5b` keeps both implied-rule tests in the grade.**
- **Orchestrator shortlist: DeepSeek V4 Pro and Qwen3.7 Plus.** They are the two cheapest seats, and they passed
  17 of 18 shared tasks. Everything measured so far is implementation. Planning a feature, splitting it into
  briefs and reviewing an implementer's work is untested. The planning turns of `stretch-v06` are where to test
  it, once a Go budget is set.
- **The first hybrid is built in OpenCode** (per-agent model pins, the existing harness). Hermes Agent is
  researched and parked (below).
- **The Go budget is deferred.** No hosted batches until the owner sets one. The batch's plan-wide meters block
  any that would go over in the meantime.

**The question everything else waits on:** do the local seats pass the work packages? If qwen3.6 passes most
of them, the split is proven (hosted orchestrator, local implementers on short file-scoped briefs), and the work
on surviving long local sessions can drop in priority. If it doesn't, the briefs must get smaller, or the local
seats review and assist rather than implement. Fixing the server for a second implementer GPU depends on that
answer too. **First answer (2026-10-07), below: most of them, given time.**

#### Local qwen3.6 on the work packages (2026-10-07)

`qwen3.6:35b-a3b-coding` ran the 12 work packages once each, in small batches through the day. The setup was
the same as the hosted batches: opencode 1.18.34 with the compaction plugin, 64k context. The difference is the
time limit. A local run's time limit was 45 minutes (`-RunTimeout 2700`), against 15 for the hosted runs. The
owner chose 45 because a local model that gets the right answer more slowly is a result worth having. Every run
records its elapsed time, so both limits can be read off the same runs: a run that finished within 15 minutes
ends the same under either. From the second batch on, the run JSONs record the limit itself (`runTimeoutSec`).

| | qwen3.6 (local) | Qwen3.7 Plus (hosted), same 12 |
|---|---|---|
| passed within 15 min | 3 of 12 | 11 of 12 |
| passed within 45 min | 7 of 12 | 11 of 12 |
| time per pass | 7–28 min, median 16 | 1–7 min, median 3 |
| time for the whole set | about 3 h 4 min | 49 min |
| cost | $0 | $1.17 ($0.11 per pass) |

- **Every pass beyond 15 minutes compacted.** Four of the seven passes (`wp-3a`, `wp-3b`, `wp-4a`, `wp-5a`, 16–28
  min) compacted once or twice and finished correctly. Each compaction loses the prompt cache, and each later step
  pays for re-reading the whole context. That costs time, not the task. Before the compaction plugin
  (2026-10-05), losing the task after compacting was the main local failure (above, "Context overflow"). On
  these runs it never happened. Four runs aren't proof, but it's the first evidence that the plugin carries the
  task through. (Found 2026-10-09: `wp-3b` lost its brief to a front-drop *before* its first compaction, asked
  what to do, and got the task back from the compaction summary. More in the follow-up below.)
- **The three passes under 15 minutes never compacted** (`wp-9a`, `wp-0a`, `wp-1a`, 7–12 min). On the seven
  tasks both passed, qwen3.6 took 3–10 times as long as Qwen3.7 Plus (median 5×).
- **Five failures, four different ways:**
  - **`wp-5b` ran out of time while still working.** It compacted three times, kept editing after each, and was on
    its last file at 45 minutes. Every hosted seat that tried it also failed or didn't finish.
  - **`wp-6a` stopped after two correct edits.** Its last message was the made-up line "[Response interrupted by
    admin]". Nothing interrupted it.
  - **`wp-6f` stopped after reading 11 files,** with no edit and no closing message.
  - **`wp-7a` hit the output limit.** After reading five files it produced 8,192 tokens in one step without
    finishing a text or tool call (`outputCapHit`). That's the configured `limit.output`.
  - **`wp-2b` lost its brief.** It read three large files in one step, and the next request went past the 64k
    context: the front-drop (above, "Context overflow").

  Three of the five (`wp-6a`, `wp-6f`, `wp-7a`) stopped with work undone, not with wrong work. In one window the
  owner would answer that with "keep going". The "check your work" variants of the LFCbot tasks (`real-01c`–`03c`)
  test whether one fixed follow-up recovers it.
- **A local-first split would have cost half as much.** Run qwen3.6 first and hand only its five failures to
  Qwen3.7 Plus, and the set ends at 11 of 12, the same as Qwen3.7 Plus alone. Go would bill $0.63 instead of
  $1.17, and the work would take about 3½ hours instead of 49 minutes. This assumes something notices each
  failure. Here the hidden tests did; in real use it would be the orchestrator's review, whose cost isn't
  counted.
- **One run per task.** These are signals, not standings. The LFCbot runs showed qwen3.6 swinging from 7 of 10
  to 0 of 3 between days.

**What this changes:** the split looks workable for time-tolerant work. The hosted orchestrator plans and
reviews, the local seat implements, and the hosted seat takes over what the local one leaves unfinished. The
local work that matters most is now stopping early, not losing the task. Next:
- the "check your work" pair, on the LFCbot tasks first;
- a second qwen3.6 run of the four failures that weren't timeouts, to tell variance from a pattern;
- `qwen3.5:9b` on the same 12;
- a decision on raising qwen3.6's `limit.output` above 8,192 (`wp-7a`). That would start a new era for its rows,
  so it waits until these runs are in.

All four ran on 2026-10-09 except the `limit.output` decision (next section).

#### Follow-up runs (2026-10-09)

**"Check your work" didn't change the outcome.** The three LFCbot tasks ran once with and once without a fixed
second turn asking the model to re-read the request, compare it with its changes and fix what's missing
(`real-01c`–`03c`). qwen3.6 passed `real-01` and `real-03` both ways and failed `real-02` both ways. The
follow-up added 2–9 minutes a task. On `real-02` it changed the failure without fixing it: alone, the model
called the document "already up to date and clean" and changed nothing; asked to check, it made two small fixes
and still missed the newer modules the hidden tests look for. A generic check doesn't make up for an incomplete
survey.

**qwen3.6's four non-timeout failures, run again:**

| task | run 1 (2026-10-07) | run 2 (2026-10-09) |
|---|---|---|
| `wp-6a` | stopped after two edits | **passed** (32 min, one compaction) |
| `wp-6f` | stopped after reading | stopped after "Now I have everything. Let me implement all changes:" and one edit |
| `wp-7a` | output cap | ran the tests, wrote out exactly what to fix, and stopped (37 min) |
| `wp-2b` | lost its brief | lost its brief the same way |

- **`wp-6a` was variance.** Over both rounds qwen3.6 has 8 passes in 16 work-package runs.
- **Stopping with work undone is the pattern.** Four of qwen3.6's eight work-package failures end that way
  (`wp-6a` once, `wp-6f` twice, `wp-7a`'s second run), and in the two latest the model had just said what it
  would do next. A fixed "check your work" turn isn't the answer; something that notices the stop and says "keep
  going" might be. The compaction plugin
  already does that, but only after a compaction and never under `opencode run`.
- **`wp-2b` is deterministic.** Both runs read the same three files in one step (~159k characters), overflowed
  64k, and asked "You've shared two files but haven't specified a task" (`qwen3.5:9b` crashed on the same
  read). The harness flagged the first run's drop and missed the second: Ollama still had the first run's
  identical prompt cached, which looked like a cache hit. Run JSONs now also record `askedForTask`, the model's
  own question (`AGENTS.md` → `test-context-events.ps1`).
- **A compaction can give a lost task back.** `wp-3b` (2026-10-07) lost its brief the same way, but its request
  was then over the compaction threshold (57,344). opencode compacted, building the summary from its own history
  (tool outputs pruned, so the request fit), which still had the brief; the run carried on and passed. `wp-2b`'s request stayed under the
  threshold, so nothing rescued it. Re-sending the original request when the model asks for its task would do
  on purpose what the compaction did by luck.

**`qwen3.5:9b` on the 12 work packages:**

| | qwen3.5:9b | qwen3.6 (first round) |
|---|---|---|
| passed within 15 min | 4 of 12 | 3 of 12 |
| passed within 45 min | 4 of 12 | 7 of 12 |
| time per pass | 2–14 min | 7–28 min |
| crashed (context overflow) | 4 | 0 |

- **Fast when it works.** All four passes (`wp-9a`, `wp-0a`, `wp-1a`, `wp-6a`) finished within 15 minutes;
  `wp-0a` took under 2. It passed `wp-6a` in 4.5 minutes, the task qwen3.6 failed once.
- **A third of the set crashed.** `wp-2b`, `wp-3b`, `wp-4a` and `wp-7a` each ended in "No user query found in
  messages", the template's answer to a front-drop (above, "Context overflow"). Those runs have no row, and they
  count against it.
- **Its graded failures left the code broken.** In all four (`wp-3a`, `wp-5a`, `wp-6f`, `wp-5b`) the suite was
  red: test files that no longer loaded, or hidden tests failing. In three it stopped without a closing message,
  soon after a failed edit or a test or typecheck run; `wp-5b` worked 39 minutes through five compactions and stopped mid-debugging with
  three hidden tests failing.

**Across both local seats,** 8 of the 12 work packages passed at least once (`wp-9a`, `wp-0a`, `wp-1a`, `wp-3a`,
`wp-3b`, `wp-4a`, `wp-5a`, `wp-6a`). `wp-2b`, `wp-5b`, `wp-6f` and `wp-7a` never did.

**Next:**
- ~~**Owner's decision:** a conditional "keep going".~~ Approved and built 2026-10-09 as `test-tasks.ps1
  -NudgeOnStop` (`AGENTS.md` → `test-stop-nudge.ps1`). The trigger was measured on every graded run before
  it was written:

  | how the last step ended | passed | failed | nudged with |
  |---|---|---|---|
  | asked what the task is | 0 | 6 | a note plus the original prompt |
  | announced a next step | 1 | 16 | "keep going, or confirm you're done" |
  | empty (no text, no tool call) | 34 | 76 | the same |
  | any other text | 176 | 101 | nothing |

  Empty endings are mixed because `qwen3.5:9b` often ends a finished run silently, so the run JSON records which
  kind each nudge was and they can be judged apart. The runs go to their own folder in the private repo, which
  is marked `ASSISTED`. A rescue rate worth having comes before any change to the daily setup.
- **The `limit.output` decision for qwen3.6** (`wp-7a`'s first run). One cap hit in 16 runs; the second run of
  `wp-7a` didn't hit it. Not urgent.
- **Hosted gaps** wait for a Go budget.

**Decision (owner, 2026-10-10): leaving OpenCode must stay cheap.** The preferred daily platform is "a chat
window/CLI", not necessarily OpenCode. Since then:
- **OpenCode is the measuring instrument, not the product.** Findings about models, Ollama and failure patterns
  are kept client-neutral.
- **Its specific code lives in one adapter, `tests/agents/opencode.ps1`.** That covers how a run starts and
  continues, how its transcript reads, and its version and config. The grading and every analysis read neutral
  events instead (`AGENTS.md` → `test-agent-adapter.ps1`). Another agent is one sibling file, and its results a
  new era.
- **New daily-use features that would not survive a client switch don't go into the OpenCode setup.** The
  `-NudgeOnStop` result is the first test: if it's worth having day to day, it belongs in whatever drives the
  chosen window, as a client-neutral wrapper that watches the last message. A larger OpenCode plugin is not the
  place.
- **Picking that window is open.** The candidates were researched on 2026-10-10 (below, "Alternatives to
  OpenCode"). Picking one also gives the adapter its second real client.

#### Round 3 and the stop nudge (2026-10-09/10)

Two batches, both one run per task, on the same 15 tasks (12 work packages, 3 LFCbot), with a 45-minute limit:
- **Round 3, plain.** It was meant to run with the nudge, but the main checkout didn't have `-NudgeOnStop` yet,
  so it became a third unassisted round. Rows are in `tests/results/real-tasks-public.tsv`.
- **The nudge batch,** `-NudgeOnStop`. Assisted runs, kept in the private repo only.

| work packages | qwen3.6, round 1 (10-07) | qwen3.6, round 3 | **qwen3.6, nudged** | qwen3.5:9b, round 2 | qwen3.5:9b, nudged | Qwen3.7 Plus (hosted) |
|---|---|---|---|---|---|---|
| passed within 45 min | 7 of 12 | 7 of 12 | **11 of 12** | 6 of 12 | 6 of 12 | 11 of 12 |
| ...within 15 min | 3 | 6 | 6 | 5 | 5 | 11 |
| crashed (overflow) | 0 | 0 | 0 | 6 | 6 | 0 |
| failed | 5 (1 timeout) | 5 | 1 (`wp-5b`, timeout) | 0 graded | 0 graded | 1 (`wp-5b`) |

On the LFCbot tasks, in these two batches, every local run passed `real-01` and failed `real-02` (the incomplete
survey, above). `real-03` passed except for the nudged `qwen3.5:9b` run.

**What the nudge did.** It fired 11 times in 9 of the 24 graded runs. Whether each nudge rescued anything was
read from the turn after it, by counting that turn's edits and test runs:

| outcome | runs | detail |
|---|---|---|
| rescued | 4, all qwen3.6 | `wp-2b` and `wp-4a` asked what their task was in their first two steps (the brief lost to a front-drop); the re-sent request got the work done. `wp-3a` (two empty endings, tests still failing) and `wp-5a` (stopped right after "Let me add the test changes") carried on and passed. |
| confirmed only | 4 | the work was done; the model answered "Done, all tests pass" in under 15 seconds |
| no help | 1, `qwen3.5:9b` on `real-03` | it had made no edits before the nudge; after two it edited the wrong file, its known misreading |
| harmed a run | 0 | no run that had finished went wrong after a nudge |

The "announced a next step" trigger never fired in this batch. The empty-ending nudges rescued two runs, cost
seconds on four finished ones and made no difference once, so that trigger stays.

**What this shows:**
- **The nudge took qwen3.6 from 7 of 12 to 11 of 12 on the work packages.** Four of the eleven passes depended
  on a nudge. The other seven needed none, the same 7-in-12 as each plain round. That's the hosted Qwen3.7 Plus's
  score, at $0, in about 4 hours against 49 minutes. Both missed the same task (`wp-5b`). It is one run per task,
  so a second nudged round should confirm it before it counts.
- **Losing the brief at the start is common, and re-sending it fixes it.** `wp-2b` had failed that way 3 times
  out of 3. `wp-4a`, which passed both plain rounds, lost its brief this time. Both passed once the request was
  re-sent. A large first read is enough to push the task out.
- **Single plain runs mostly measure noise.** qwen3.6's per-task results flipped between rounds:
  - `wp-1a` and `wp-3b` went from pass to fail;
  - `wp-6f` passed on its third try;
  - `wp-7a` passed for the first time in the nudged batch, without needing a nudge.

  The round-level rate held at about 7 of 12.
- **`qwen3.5:9b` is limited by overflow, not by stopping.** Half its work-package runs crashed on context
  overflow ("No user query found in messages") in both rounds. A crash ends in an error, which the nudge can't
  reach. Its passes are fast (2–17 min), so the fix to look for is in how the client fills the context.
- **`wp-5b` is still open for every seat.** The nudged qwen3.6 run worked for 42 minutes through four compactions,
  13 edits, and was still debugging when time ran out. One thing it found: the server tests load
  `@asohav/shared` from its built `dist`, so edits to the shared source don't show until the package is rebuilt.
  Several runs hit the same trap. Worth checking whether the brief, or the task's setup, should say so.

**Replication (2026-10-10, one more nudged run each of `wp-2b`, `wp-5a` and `wp-1a`): 3 passed, and all 4 nudges
did work.**

| task | nudges | what happened | time |
|---|---|---|---|
| `wp-2b` | asked for its task | lost its brief at step 2, at the same 51,680-token request as all three plain runs; the re-sent request led to the fix and a test run | 20.8 min |
| `wp-5a` | announced a next step, then asked for its task | stopped after "Let me start by reading…"; after "keep going" it read four files and lost its brief, which a compaction restored. It lost it again later and asked what to do; the re-sent request led to 13 edits. | 39.4 min |
| `wp-1a` | empty ending | made one edit after "Let me implement the three function bodies" and stopped; after the nudge, four more edits and two test runs (it failed in plain round 3) | 7.7 min |

- **The lost-brief rescue reproduces.** `wp-2b` is 0 of 3 plain and 2 of 2 nudged. It loses its brief at the same
  step every time, so the failure and the cure are both deterministic.
- **Every trigger has now fired and rescued a run.** "Announced a next step" fired for the first time here.
- **Across both nudged batches:** 7 runs rescued, 4 confirmed in seconds, 1 made no difference, 0 harmed.
- **A lost brief is the commonest failure, and its cause is upstream.** One large read pushes the next request past
  64k, and Ollama drops the front silently. The nudge repairs it after the fact; `llama-server` would refuse the
  request with an error instead (below, "Replacing Ollama").

**Next:**
- Run a second nudged round of qwen3.6 on the same 15 tasks to confirm the 11 of 12.
- If it holds, the nudge belongs in daily use, in whichever client is chosen. The research below found clients
  whose own Stop hook does exactly this.
- `qwen3.5:9b`: either retire it as an implementer, or test whether a client that compacts earlier stops the
  overflow crashes.
- `wp-5b`: check the build trap, then decide whether one run with a 60-minute limit is worth it.

#### Alternatives to OpenCode: researched 2026-10-10

Three research agents read the docs, READMEs and source of 13 agent clients on 2026-10-10. Nothing was installed
or run. They measured each against what the adapter needs:
- **adapter needs:** a headless run with a prompt, a folder and a model; continuing a session by id; a
  machine-readable event stream with tool calls, text, per-step tokens, finish reasons and errors; meaningful
  exit codes;
- **daily-use needs:** a local Ollama or OpenAI-compatible endpoint with per-model limits, native Windows, a
  **Stop hook that can make the agent keep going** (the nudge), control over compaction, approval modes, MCP,
  licence, and version pinning.

**Two gaps every candidate shares:**
- None reports a per-step finish reason. The output-cap check (`outputCapHit`, cap hit vs liar mode) can't be
  ported as it is.
- None detects Ollama silently cutting the front of an overlong request. The harness's check of Ollama's own
  server log stays necessary whichever client runs the task.

**The shortlist:**

| | adapter fit | daily use with local models | Stop hook that continues | main risks |
|---|---|---|---|---|
| **[Qwen Code][qwen-code-repo]** (Apache-2.0, 0.25.0) | Good. `-p`, `-o stream-json` with `usage` on each assistant message, `--resume <id>`, exit codes 53, 55 and 130 ([headless][qwen-code-headless]). | Best. Talks Chat Completions to Ollama's `/v1`, the same path OpenCode uses, with context and output limits per model ([providers][qwen-code-providers]). | Yes, and it runs in `-p` mode. `decision: "block"` plus `reason` sends the reason to the model. Its input carries `last_assistant_message` and `context_usage`. It can run in PowerShell ([hooks][qwen-code-hooks]). | No finish reason. No working-directory flag (it uses the process folder). The default approval mode lets a model approve actions, so set it explicitly. It updates itself unless `general.enableAutoUpdate` is off. Its compaction settings were reworked this year ([settings][qwen-code-settings]). |
| **[Goose][goose-cli]** (Apache-2.0, 1.54.0, now under AAIF) | Fair. `goose run --output-format stream-json`, but tokens come only in the final event, there's no session id in the stream, and exit codes aren't documented. | Very good. A native Ollama provider whose input limit sets `num_ctx`; `GOOSE_AUTO_COMPACT_THRESHOLD`; native Windows ([config][goose-config], [install][goose-install]). | Yes: `Stop` with `decision: "block"` "forces the turn to keep going" ([hooks][goose-hooks]). | Hooks run through `sh -c`, which is undocumented on Windows. |
| **[Hermes Agent][hermes-cli]** (MIT, 0.21.6) | Easiest. `stream-json` carries the session id, tool calls and results, and a final `result` whose `exit_code` is the process's own. | Weaker. A general assistant with a large preamble, and it won't start under 64k context, which rules out `qwen3:8b` ([quickstart][hermes-quickstart]). | No general one. `pre_verify` continues only after code edits ([hooks][hermes-hooks]). | Preamble size against a 64k window. |

**Not shortlisted:**
- **Codex CLI.** Best-specified events (`codex exec --json`, `exec resume`) and a Stop hook that continues
  ([CLI][codex-cli-ref], [hooks][codex-hooks]). But it speaks only the Responses API ([config][codex-config]),
  and Ollama's Responses layer is stateless ([Ollama][ollama-openai-compat]). Nobody has measured Qwen's tool
  calling through it. Stable releases come about daily, and it's undocumented whether hooks fire under `exec`.
- **Cline CLI.** Rich JSON and switchable compaction ([CLI][cline-cli-ref]), but a release removed options
  scripts were passing, which now fail ([releases][cline-releases]). Windows support for the CLI isn't documented.
- **Kilo CLI.** An OpenCode fork with the same `run --format json` flags ([CLI][kilo-cli-ref]). Nearly free to
  adopt, but it doesn't move off OpenCode.
- **Crush.** No Stop event, only `PreToolUse` ([hooks][crush-hooks]). `run` prints plain text, so the transcript
  needs a second command. Licensed FSL-1.1, which is source-available, not open source ([repo][crush-repo]).
- **Aider.** Not a tool-calling agent: the model writes edits as text and Aider applies them
  ([edit formats][aider-edit-formats]). The harness's gates have nothing to read. (It could use the
  `qwen2.5-coder` models that fail the tool probe.)
- **Gemini CLI.** Only Google sign-in, a Gemini key or Vertex AI ([repo][gemini-cli-repo]). No local models.
- **Continue CLI and OpenHands CLI.** Both no longer maintained ([Continue][continue-readme],
  [OpenHands][openhands-cli-readme]).
- **Claude Code.** The reference design: `-p --output-format stream-json`, `--resume`, and a Stop hook that
  "sends Claude back to keep working" ([headless][claude-code-headless], [hooks][claude-code-hooks]). Ollama
  documents pointing it at a local model ([Ollama][ollama-claude-code]). But Anthropic doesn't support routing it
  to non-Claude models ([gateway][claude-code-llm-gateway]), and it's proprietary.

**Recommendation (to deliberate, not decided):**
- **Trial Qwen Code first.** Install a pinned version with auto-update off, and point it at local `qwen3.6`.
  Then:
  1. measure its fixed preamble with "Reply with exactly: OK";
  2. check that tool calling works;
  3. look at what its stream really carries, including whether a finish reason shows up in practice;
  4. test its Stop hook continuing a headless run on Windows;
  5. if those hold, write `tests/agents/qwen-code.ps1` and run the work packages as a new era.
- **Goose is the fallback** if Qwen Code's events or hooks disappoint.
- **Hermes stays parked.**
- The trial needs a global npm install, so it waits for the owner's go-ahead. It costs no Go budget.
- **Refreshed and installed, not yet run (2026-11-05, owner's go for the install only).** Qwen Code is now v0.26.8
  (the review above read 0.25.0). It is installed on node3 (`npm install -g @qwen-code/qwen-code@0.26.8` on Node 24;
  npm held back one install script, for an audio-capture package, and it stays blocked) with its config in
  `~/.qwen/settings.json`: auto-update and usage statistics off, the server's `qwen3.6` as an OpenAI-compatible
  provider (65,536 context, 16,384 max tokens). What the docs re-read that day add: [headless][qwen-code-headless] has
  no working-directory flag (run it from the project folder), exit codes 53, 55 and 130, and `--max-wall-time` and
  `--max-tool-calls` budgets; the [Stop hook][qwen-code-hooks] runs in `-p`, can block and send a reason back, is
  capped at 8 consecutive blocks by default and can run PowerShell (what a command hook's exit code 2 does on Stop is
  not stated); the stream's per-step finish reason and token fields are still not documented; the
  [providers page][qwen-code-providers] has no llama.cpp section. Next, owner's go: the probes (the fixed prompt's
  size, tool calls against `qwen3.6`, the stream's real fields, a headless Stop-hook continue), about 1.5 hours.

[qwen-code-repo]: https://github.com/QwenLM/qwen-code
[qwen-code-headless]: https://qwenlm.github.io/qwen-code-docs/en/users/features/headless/
[qwen-code-providers]: https://raw.githubusercontent.com/QwenLM/qwen-code/main/docs/users/configuration/model-providers.md
[qwen-code-hooks]: https://raw.githubusercontent.com/QwenLM/qwen-code/main/docs/users/features/hooks.md
[qwen-code-settings]: https://raw.githubusercontent.com/QwenLM/qwen-code/main/docs/users/configuration/settings.md
[goose-cli]: https://goose-docs.ai/docs/guides/goose-cli-commands
[goose-config]: https://goose-docs.ai/docs/guides/config-files
[goose-install]: https://goose-docs.ai/docs/getting-started/installation
[goose-hooks]: https://goose-docs.ai/docs/guides/context-engineering/hooks/
[hermes-quickstart]: https://hermes-agent.nousresearch.com/docs/getting-started/quickstart
[hermes-hooks]: https://hermes-agent.nousresearch.com/docs/user-guide/features/hooks
[codex-cli-ref]: https://learn.chatgpt.com/docs/cli/reference
[codex-hooks]: https://learn.chatgpt.com/docs/hooks
[codex-config]: https://learn.chatgpt.com/docs/config-file/config-reference
[ollama-openai-compat]: https://docs.ollama.com/api/openai-compatibility
[cline-cli-ref]: https://docs.cline.bot/cline-cli/cli-reference
[cline-releases]: https://github.com/cline/cline/releases
[kilo-cli-ref]: https://kilo.ai/docs/code-with-ai/platforms/cli-reference
[crush-hooks]: https://raw.githubusercontent.com/charmbracelet/crush/main/docs/hooks/README.md
[crush-repo]: https://github.com/charmbracelet/crush
[aider-edit-formats]: https://aider.chat/docs/more/edit-formats.html
[gemini-cli-repo]: https://github.com/google-gemini/gemini-cli
[continue-readme]: https://raw.githubusercontent.com/continuedev/continue/main/README.md
[openhands-cli-readme]: https://raw.githubusercontent.com/OpenHands/OpenHands-CLI/main/README.md
[claude-code-headless]: https://code.claude.com/docs/en/headless
[claude-code-hooks]: https://code.claude.com/docs/en/hooks
[claude-code-llm-gateway]: https://code.claude.com/docs/en/llm-gateway
[ollama-claude-code]: https://docs.ollama.com/integrations/claude-code

#### Replacing Ollama: llama.cpp or Unsloth, researched 2026-10-10

The owner plans to replace Ollama eventually (2026-10-03). This is a desk study of the two options raised; nothing
was installed or run.

**Unsloth is a layer on llama.cpp, not a separate engine.**
- [Unsloth Studio][unsloth-studio] is a local app for fine-tuning, chat, data and export.
- Its API serves GGUF models through `llama-server` ([API docs][unsloth-api]). One port carries OpenAI
  `/v1/chat/completions` and Anthropic `/v1/messages`, with tool calling and `sk-unsloth-` API keys.
- `unsloth run` passes context size, sampling and reasoning flags through to `llama-server`. KV-cache settings
  aren't mentioned, and whether it runs without its UI isn't documented.
- Licence: the core package is Apache-2.0, the Studio UI AGPL-3.0 ([README][unsloth-readme]).
- On Windows the llama.cpp backend can be set to Vulkan at install (`UNSLOTH_LLAMA_CPP_BACKEND="vulkan"`). The
  README also claims training on AMD GPUs across Windows, WSL and Linux, which is unmeasured here.

As the benchmark's engine it would add noise. With no sampling flags it picks "recommended" settings itself, and
its server-side tools (Python, web search, terminal) are on by default on localhost. Where it fits instead:
- fine-tuning, the roadmap's node3 plan, now possibly on this desktop too;
- its GGUF quants, which run on any engine;
- possibly a chat window.

**llama.cpp directly (`llama-server`) is the realistic replacement** ([server README][llama-cpp-server]; official
Windows Vulkan builds with each release, `b11541` on 2026-10-10, [releases][llama-cpp-releases]). Against today's
setup:
- **Overflow becomes an error instead of a silent loss.** Context shift is off by default, and llama.cpp's own test
  checks that an oversized prompt gets a non-200 reply containing "exceeds the available context size"
  ([test][llama-cpp-ctx-shift-test]). Ollama's silent front-drop is behind the lost briefs and `qwen3.5:9b`'s
  crashes (above). How a client reacts to the error, by compacting or by failing the run, is untested.
- **MoE placement.** `--n-cpu-moe N` / `--cpu-moe` keep only the expert weights on the CPU. That's the usual way
  to run a 35B-A3B model on a 16 GB card, finer than Ollama's layer split of qwen3.6 (12.5 GB on the GPU, the
  rest in RAM). Unmeasured on this card.
- **Exact cache accounting.** Every chat response carries `timings` (`cache_n`, `prompt_n`, `predicted_n`) and
  `usage.prompt_tokens_details.cached_tokens`. The front-drop heuristics would become measurement.
- **Model management built in.** Router mode loads models from `--models-dir` or a per-model `--models-preset`
  INI file. It has `POST /models/load` / `unload`, auto-load and `--sleep-idle-seconds`. That replaces the
  `num_ctx` bakes and keep-alive. [llama-swap][llama-swap] (MIT, Windows binaries) is the established alternative.
- **More clients.** `/v1/responses` (converted to chat completions) and Anthropic `/v1/messages` are served too.
  That matters for Codex CLI and Claude Code in the client research (above).
- **Same backend.** Vulkan on this card, as now. ROCm still doesn't support gfx1030 on Windows.

**What it would cost:**
- **A new era.** Tool calling depends on each model's chat template, so every seat is re-probed and every
  context and VRAM figure re-measured.
- **About 147 Ollama-specific references across 25 files:**
  - `startup.ps1`'s bakes and `models.ps1`;
  - the profiles' `OLLAMA_*` URLs and the `opencode.jsonc` providers;
  - `test-toolcalls.ps1` (`/api/chat`);
  - the harness's `/api/tags`, `/api/show` and `/api/version` checks and its `server.log` truncation scan;
  - `test-profiles.ps1`;
  - the server's Docker setup.
- **The adapter pattern applies.** An engine adapter (`tests/engines/<name>.ps1`) like `tests/agents/`. Run JSONs
  already record `servingEngine` generically.
- **Ollama conveniences go:** `ollama pull` names, its templates, and the CPU-only companion model (`-ngl 0` in a
  preset).

**Recommendation (to deliberate, not decided):** a side-by-side trial, with Ollama kept in place.
1. Download a pinned Windows Vulkan release.
2. Load the same qwen3.6 GGUF.
3. Compare prefill and generation at 64k with `--n-cpu-moe` against Ollama's split.
4. Probe tool calling on the main seats.
5. If it wins on speed or reliability, run a few work packages through OpenCode pointed at `llama-server` as a
   trial era.
6. Build the engine adapter only then.

The trial needs a download, so it waits for the owner's go-ahead.

**Update 2026-10-12: approved, and revised against what the repo had become.** The owner approved Phases 0 and 1
(the trial, server first). Differences from the recommendation above, and why:
- **The trial runs on the server's CUDA container**, not the desktop's Vulkan build: the server is up on Ollama 0.34.3
  with `qwen3.6` seated and a baseline measured (step 3), and it is where the work is meant to run. The image is
  `ghcr.io/ggml-org/llama.cpp:server-cuda-b11561`, pinned by tag and digest: the registry tags every build, which settles
  the pinning question the first draft left open ([registry][llama-cpp-ghcr], [Docker docs][llama-cpp-docker]). Its base
  is CUDA 12.8.1, which the server's driver 580 runs; the CUDA 13 builds are out.
- **Same bytes.** The stack mounts Ollama's volume read-only and loads Ollama's own weights blob, whose sha256 is already
  pinned in `models/server-seats.tsv`. Whether llama.cpp can read that blob is the first thing the trial finds out.
- **OpenCode already recognises the error.** At v1.18.34 `isContextOverflow` has `/exceeds the available context size/i`
  ([source][opencode-provider-error]), so llama.cpp's refusal is classified `context_overflow`. What is still untested
  is whether the session then compacts and resumes.
- **A premise check comes first.** Ollama is now at 0.40.3 and its [release notes][ollama-releases] say nothing about
  overflow or truncation either way, so `tests/probe-overflow.ps1` is run against 0.34.3 (the control) and 0.40.3 in a
  scratch container before anything else. If 0.40.x refuses oversized prompts loudly, the main reason to migrate is
  weaker and the owner decides what to do. Both hosts stay on 0.34.3 for the trial: 0.40.2 upgrades stored models in the
  background.
- **Sampling is a confound the first draft missed.** Ollama gives each tag its registry parameters; `llama-server` uses its
  own defaults for anything the preset leaves out. `llamacpp-check.sh --ollama-url` lists the differences, and the
  trial doesn't start measuring until it prints none.
- **The gate leads with the mechanism, not the pass rate.** At 15 tasks × 1 run the benchmark can't separate 8 of 11
  from 11 of 11 (p ≈ 0.21), so Gate G1 is: tool probe, explicit-and-recoverable overflow with no silent lost briefs, a
  detectable GPU loss, a clean soak, speed ≥ 90% of Ollama's, and the round no worse than the classifier-2 Ollama round by
  more than 2.

**After Gate G1: the rest of the program (outline, 2026-10-13; none of it started or approved).** Each phase needs its
own owner go-ahead after the gate before it. Ollama stays running and unmodified until Phase 6, so rollback is pointing
a profile back; every engine is a new era (re-probe every seat, re-measure every context and VRAM figure, never compare
across engines as if nothing changed); `ollama-*` provider ids are never renamed, because 278 summary rows cite them.
- **Phase 2, engine adapter (Gate G1 go 2026-10-16; approved by the owner the same day; done the same day, PRs #128
  to #130 plus the live window).** GPU placement for llama.cpp
  hosts is `nvidia-smi --query-compute-apps` over ssh (owner, 2026-10-16). Mirror `tests/agents/opencode.ps1`: `tests/engines/ollama.ps1`
  (extracted) and `tests/engines/llamacpp.ps1` behind one interface (liveness, version, served models, served context,
  prompt-loss detection, GPU placement, base URL), and move the call sites behind it (`Get-OllamaPromptTruncation`,
  `Get-OllamaGpuPlacement`, the `^ollama-(.+)$` provider regexes in `run-tasks-batch.ps1`, the served-context check in
  `test-profiles.ps1`). A new run outcome `contextExceeded`, distinct from `_INFRA_` and `_CPUONLY_`. An `engine` column
  in `run-tasks-models.tsv` and the probe TSV (with a one-time migration of existing rows; the STALE rule keys on
  engine plus version). Three `llamacpp-*` provider blocks in `opencode/global/opencode.jsonc` (confirm `limit`
  survives with `opencode debug config`), `*-llamacpp` profile twins, and guards (`test-engine-adapter.ps1`,
  `test-context-exceeded.ps1`) with every existing Ollama guard still green.
- **Phase 3, server cutover.** The llama.cpp stack primary on 8090 (`restart: unless-stopped`); the Ollama container
  stopped, not removed, for a soak. `status.sh` reads `/health`, `/props`, `/models` and the GPU check;
  `llamacpp-check.sh` replaces `bake-models.sh`; `startup.sh`, `stop.sh` and the systemd unit gain an engine switch. A
  `dev-workflow-server-llamacpp` twin first; flip the default only after a round that matches the Ollama baseline.
  **The default flipped 2026-10-22** (owner): four llama.cpp reps scored 54 of 60 against Ollama's 47.
  **The server-side items, 2026-11-01** (owner: stop Ollama, keep it): the llama.cpp stack is `restart: unless-stopped`
  and the Ollama container `restart: "no"` and stopped, not removed (`tests/test-llamacpp-stack.ps1` checks that only one
  of them starts at boot); `startup.sh` and `stop.sh` take `--engine llamacpp|ollama` (llama.cpp the default) and use a
  systemd unit when one is installed; `status.sh` reports both engines; `server/systemd/llamacpp-server.service` is the
  unit template, whose install (`sudo`) is the owner's; `llamacpp-window.sh up` adopts a stack that is already up and
  leaves it up when the window closes. `llamacpp-check.sh` replaces `bake-models.sh` (2026-11-01): the preset's `c`
  is the bake, and `--weights-container llamacpp-server [--hash]` checks that each seat's blob is in Ollama's volume
  (all four present and matching their pins, 42.6 GB hashed in 30 s); `bake-models.sh` is Ollama-only until Phase 6.
  The server's `~/HomeLab` is a git clone since the same day (it was a copy, 15 files behind `main`). The soak runs from
  here; Phase 6 (retire Ollama) is decided after it.
  Repeat the `daemon-reload` drill after any Docker, driver or toolkit upgrade.
- **Phase 4, desktop (RX 6800 XT, Vulkan, native).** First the missing baseline: `bench-speed.ps1` on the desktop under
  Ollama at the same three depths. Then a pinned `llama-bNNNN-bin-win-vulkan-x64.zip` in a versioned folder (no
  installer, no tray updater, so `pin-ollama-desktop.ps1` and its firewall rule go), a `desktop/scripts/llama-server.ps1`
  or `startup.ps1 -Engine llamacpp` with `--models-preset` bound to `127.0.0.1`, and a preset that replaces
  `$contextModels`, `$derivedModels` and keep-alive. `models.ps1` and `opencode.ps1`'s warm and unload blocks move to
  `GET /models` and `POST /models/load|unload`. **VS Code BYOK is a third Ollama consumer** (`chatLanguageModels.json`
  → `127.0.0.1:11434/v1`, the review-gate auditor `qwen3-coder:30b-a3b`): add an OpenAI-compatible llama-server entry and
  update `docs/vscode.md`. Re-measure on Vulkan: flash attention on and off (Ollama's Vulkan lost about 46% of prefill
  with it), and RAM with and without `--mlock` / `--no-mmap` against the 32 GB shared with gaming.
- **Phase 5, node3 (RTX 3080 FE 10 GB, 5950X), last.** Its main job is **run host** (step 5), which needs the toolchain
  and the network, not the engine: reach `llamacpp-server:8090`, carry the updated `opencode.jsonc` and
  `LLAMACPP_SERVER_BASE_URL`, run Phase 3's rounds from there. Model host only afterwards: a CUDA zip chosen from its
  `nvidia-smi` driver, `0.0.0.0:8090` with a LAN-scoped firewall rule, an explicit `c =` in place of its 32768 env
  default. This folds in the parked Q4 `qwen3.5:9b` question: overflow should become an explicit error instead of
  a silent loss the harness can't see on a remote host (unmeasured until the trial). Disable Windows sleep first (owner).
  **Model-host half started 2026-10-31 (owner's go, ahead of Phase 3's server items):** llama.cpp b11562 (Windows CUDA
  12.4) beside Ollama, one seat (`qwen3:8b`, the server's blob), in `node3/`. Tool probe PASS; an over-long request
  is an explicit HTTP 400 that OpenCode classifies (Ollama there truncated silently, 38% evaluated, 2026-10-14);
  speed level with Ollama 0.40.4. Still to do: the LAN firewall rule (owner), and a Windows branch for the
  GPU-placement check (`ps` and per-process `nvidia-smi` memory do not exist on Windows), so runs against
  `llamacpp-node3` record placement `unchecked`.
- **Phase 6, retire Ollama (owner's decision, after a clean soak on every host).** Remove live-path Ollama only:
  `startup.ps1`'s bakes, the Ollama modes of `models.ps1`, `pin-ollama-desktop.ps1` (run `-Remove` first), `OLLAMA_*`
  User env, the Ollama compose file, unit and `bake-models.sh`, the `ollama-*` provider blocks (they stay in git
  history), parked-profile references and the VS Code BYOK Ollama entry; then update AGENTS.md, README,
  `docs/hardware.md`, `docs/profiles.md`, `docs/troubleshooting.md`, `docs/network-topology.md` and `docs/vscode.md`.
  Delete the Ollama model stores only on the owner's say-so. Old results stay as written.
  **Ollama was removed on 2026-11-21** (owner); what is left: [Ollama removed (2026-11-21)](#ollama-removed-2026-11-21).

Planned end state: **server** `server-cuda` container (digest-pinned, explicit GPU devices) on `0.0.0.0:8090`, preset
`server/llamacpp/models.ini`; **desktop** Vulkan zip on `127.0.0.1:8090`; **node3** CUDA zip on `0.0.0.0:8090`; providers
`llamacpp-server|desktop|node3`; node3 the default run host.

[llama-cpp-docker]: https://raw.githubusercontent.com/ggml-org/llama.cpp/master/docs/docker.md
[llama-cpp-ghcr]: https://ghcr.io/v2/ggml-org/llama.cpp/tags/list
[opencode-provider-error]: https://raw.githubusercontent.com/sst/opencode/v1.18.34/packages/llm/src/provider-error.ts
[ollama-releases]: https://github.com/ollama/ollama/releases

[unsloth-studio]: https://www.unsloth.ai/docs/new
[unsloth-api]: https://unsloth.ai/docs/basics/api
[unsloth-readme]: https://raw.githubusercontent.com/unslothai/unsloth/main/README.md
[llama-cpp-server]: https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/server/README.md
[llama-cpp-releases]: https://github.com/ggml-org/llama.cpp/releases
[llama-cpp-ctx-shift-test]: https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/server/tests/unit/test_ctx_shift.py
[llama-swap]: https://github.com/mostlygeek/llama-swap

#### Hermes Agent: researched 2026-10-07, parked

[Hermes Agent][hermes-agent] (Nous Research, MIT) is an open-source agent with a CLI/TUI, messaging front ends and
a headless mode. This is from its docs as read on 2026-10-07; nothing was installed or run.
- **The architecture fits the north star on paper.** Its `delegate_task` subagents can run on a different model
  and endpoint from the main session: one delegation model shared by every child, not one per child.
  [The delegation docs][hermes-delegation] pitch exactly the hybrid: pinning the delegation model to an
  inexpensive model "while your main session stays on a frontier model keeps the planning quality where it
  matters and cuts spend where the volume is".
- **The providers fit.** Any OpenAI-compatible endpoint works, which covers Ollama and the Go endpoint. It doesn't
  need Nous's own Hermes models.
- **It could be benchmarked.** `--format stream-json` emits a JSONL event transcript for a `-q/--query` run, and
  `-w/--worktree` starts in its own git worktree ([CLI reference][hermes-cli]). That's enough for an adapter in
  the harness.
- **Risks:**
  - [A 64k context minimum][hermes-faq]: qwen3.6 just qualifies, node3's `qwen3:8b` doesn't.
  - 70+ tools whose schemas may ride in every request: the 46k-token preamble problem again, unless `--toolsets`
    is restricted.
  - Compression starts at 50% of the context.
  - The default approval mode spends a model call per risky command.
  - Approvals inside subagents are undocumented.
  - Releases every few days, so a pinned version and a new era.
- **The smallest first experiment, if it's picked up:**
  1. Install the CLI only and point it at local qwen3.6 with an explicit 64k context, minimal toolsets and manual
     approvals.
  2. Measure the fixed prompt size with "Reply with exactly: OK".
  3. If that's small enough, run one benchmark task headlessly.

  It needs no Go spending.

[opencode-go-docs]: https://opencode.ai/docs/go
[hermes-agent]: https://hermes-agent.nousresearch.com/
[hermes-delegation]: https://hermes-agent.nousresearch.com/docs/user-guide/features/delegation
[hermes-cli]: https://hermes-agent.nousresearch.com/docs/reference/cli-commands
[hermes-faq]: https://hermes-agent.nousresearch.com/docs/reference/faq

### Node3's `qwen3:8b` "liar mode" was never liar mode: the runs never reached Ollama (corrected 2026-09-21)

**Superseding the context-budget explanation previously recorded here.** That
explanation was wrong, and so was the config change made on the strength of it.

Node3's `qwen3:8b` was recorded as having liar-moded (0 write calls, describes
the change instead of making it) on **6 of 6 real task-veracity runs across 3
tasks in 2 repos** — `kane-01` ×2, `lfc-01` ×1, `kane-02` ×3 — while desktop's
identical tag was 9/9 real writes. The pattern holding across a third,
unrelated task is what made task-specific bad luck implausible and pointed at
a per-host cause. That much was sound. The cause identified was not.

Re-reading the raw transcripts: **all six are 307 bytes and contain exactly one
event.**

```json
{"type":"error","error":{"name":"APIError","data":{"message":
"Cannot connect to API: Unable to connect. Is the computer able to access the url?",
"metadata":{"url":"http://NODE3_IP:11434/v1/chat/completions"}}}}
```

No request ever reached Ollama on node3. A context-budget bug requires the model
to *respond* — to receive a truncated prompt and answer without the tool
scaffold. These never got a response at all, so they are not evidence about
context, about tool-calling, or about this model in any direction.

Three independent signals in the data already said so and were missed:

- **All six carry `opencodeExit=1`; every desktop row carries `0`.** Real liar
  mode exits 0 — the model answered, it just answered in prose.
- **Elapsed time clusters at 191.9–195.3s across all three tasks.** A uniform
  ~192s is a connect timeout, not three different tasks each reasoning its way
  to the same wrong answer.
- **The probe passed on this host the day before** (`AGENTS.md`, 2026-09-20:
  `qwen3:8b` on node3, 62.3s, real `write_file` call). The endpoint worked, then
  stopped answering. That is availability, not configuration.

**So node3's liar-mode denominator is 0, not 6 — and not the 3 that `CHANGELOG.md`
implied by attributing the `kane-02` subset to that task's stale `setup` step.**
That stale step was real and is fixed, but it is not what these runs hit: the
same single-`APIError` signature appears on `kane-01` and `lfc-01`, which never
had that setup step. **node3 has no capability data at all yet, good or bad.**

**The `limit.context` bump to 32768 is reverted** (back to the 16384 onboarding
default) because the evidence behind it evaporated. The preamble arithmetic it
relied on is still worth knowing and still unresolved: 16384 minus the 4096
output reserve leaves ~12,288 tokens of input budget against a measured
14,364-token preamble, so *if* node3 really serves 16384, this seat is over
budget before the task prompt. That makes measurement urgent; it does not
justify a second guess. Node3 has no context-baking step the way desktop's
`startup.ps1` (`$contextModels`) does — onboarding just did a raw `ollama pull`.

Before node3 rejoins the rotation, in order:

1. `curl http://NODE3_IP:11434/api/tags` — confirm it answers at all.
2. `curl http://NODE3_IP:11434/api/show -d '{"name":"qwen3:8b"}'` — read the
   `num_ctx` Ollama actually serves; set `OLLAMA_CONTEXT_LENGTH` on node3's own
   service (restart required) and set `limit.context` to what it then reports.
3. `curl http://NODE3_IP:11434/api/ps` with the model loaded — closes the
   long-open "node3 usable VRAM never measured" to-do above.
4. `tests/test-toolcalls.ps1 -Model qwen3:8b -OllamaHost http://NODE3_IP:11434`
   — confirm the seat still passes as it did on 2026-09-20.

**The harness bug that produced this is fixed.** `tests/test-tasks.ps1` bailed
out only on its `-1` timeout sentinel, so any *other* non-zero exit fell through
to the writes gate and was stamped "the old liar mode. This run does not count."
It now treats any non-zero exit as infrastructure: a `FAIL`ed run, an
`_INFRA_`-tagged transcript, and **no summary row**, because a run that never
reached the model measured nothing. `tests/run-tasks-batch.ps1` also checks every
host it is about to drive (`/api/tags`) before starting, and refuses to run
against one that is not answering — including the small-model host, which
`profiles/dev-node3.sh` still points at the dead server.

The standing lesson is narrower than "check your config": **an exit code the
harness does not understand became a capability finding about a model.** When a
whole cell fails identically, read one raw transcript before writing down why.

## Desktop dev environments (landed)

- [x] Desktop local service stack (`desktop/docker/docker-compose.yml` — Postgres 16 + Redis 7, loopback-only, `docker-stack.ps1`).
- [x] Read-only `postgres` OpenCode MCP enabled against the local Postgres (`.secrets/postgres-dsn`).
- [x] Shared CPU dev base (`dev/docker/dev.dockerfile` → `dev-base:1` via `docker-base.ps1`).
- [x] Devcontainers for LFCbot and asohav (asohav bakes Playwright chromium + deps).
- [x] `/sandbox` + `/devcontain` OpenCode commands; `docker-sandbox.ps1`.
- [x] `DEV_DOCKER_STACK` profile flag → `startup.ps1` auto-`up`; `.wslconfig` `memory=12GB`.
- [ ] **Revisit the local Postgres before it becomes permanent**: once a real project actually lands on Postgres (e.g. asohav `pg`, a managed DB, or Render/Supabase/Neon), decide whether it should be the desktop stack, the server, or cloud-hosted. The desktop stack is here to unblock local dev, not to become a production target. If a future project needs Postgres in *production*, prefer managed; keep the desktop instance optional and documented.
- [ ] Fold the sandbox/devcontainer workflow into `docs/profiles.md` per-profile docs once it settles.

## Sprinkled TODOs

- Embedding models (`nomic`, `mxbai`) already on desktop — decide whether to move them to the server after upgrade (they're 0.5–4 GB of disk).
- `docs/troubleshooting.md` — recheck the VRAM math and the `api/ps` numbers after the upgrade exercise.