# Target setup (the "server is back" end state)

> **Status (2026-10-13).** Milestone 6, "Server back", is done (2026-10-11/12), and the server is the executor
> host and the daily default (now `dev-workflow-server-llamacpp`; [roadmap.md](roadmap.md) → "Next up"). What has changed since this doc was written:
> - **The executor seat** is `qwen3.6:35b-a3b-coding` on the server with the stop nudge: 46 of 60 on the 15 real
>   tasks over four reps, the work packages 39 of 48 (81%). It replaces the 2026-09-23 starting build below.
> - **The planning side** is still the hosted orchestrator shortlist (roadmap → "Hosted seats on the real tasks").
> - **The harness and the dispatcher do not run on the server, and no Linux port is needed.** Measured
>   2026-10-12: four busy threads on the server cost `qwen3.6` about 60% of its decode (the routing rule under
>   "Machine roles"). The harness runs where the tools run: the desktop or node3, both run hosts since
>   2026-10-21 (roadmap → step 5, "node3's control round"). This amends the "server-centric" requirement below, which is kept as written.
> - **Current state (2026-11-07):** the executor is `qwen3.6` on the server's llama.cpp, with node3 as a second seat on demand: 45 of 48 on
>   the 16 real tasks with today's settings, and 18 of 18 private tasks accepted with their own tests shown (mean 1.06 attempts). Unattended
>   work with planner-written tests runs end to end on benchmark tasks, using Opus-written lists; the pilot on real work is still to
>   come. What is measured, and how sure: [methodology.md](methodology.md). The notes below are older and dated.
> - **Milestones 3 and 4 are back on deck** after the llama.cpp trial (see "Milestones").
> - **Milestone 3 is measured (2026-10-23):** with the acceptance tests shown, `qwen3.6` on the server's llama.cpp passed
>   42 of 45 time-matched runs against 40 of 45 hidden, a difference not established (unreplicated, 15 tasks); the shown
>   test works as a gate, and editing it is the shown runs' main failure ([roadmap → After the trial](roadmap.md#after-the-trial) item 10;
>   [adversarial-review-2026-10-23.md](adversarial-review-2026-10-23.md)). Milestone 4 follows a tamper control.

What the fleet should look like once the server POSTs, derived from how the
owner actually wants to work (recorded 2026-09-22). This is the concrete shape
of the north star in [roadmap.md](roadmap.md) → "End goal". It is a plan, not
a description of what runs today; [start-here.md](start-here.md) is today.

## Requirements (from the owner, 2026-09-22)

- **Goal: offload, not replace.** Replacing Claude Code / Codex outright is
  only realistic if local agents can take *longer* and still land the same
  quality. The committed targets are:
  - **(B)** local hardware does the routine implementation work while a cloud
    model plans and does the hard parts, and/or
  - **(C)** a fully local path that works offline or on private code.
- **In the loop for planning only.** Interactive back-and-forth until a
  technical plan is approved. After that, implementation runs unattended and
  may be slow. Slow planning is also acceptable if the quality holds.
- **Task size: as large as the hardware can handle.** Full-stack web work,
  plus the personal projects in this repo's benchmark (KaneEnabler, LFCbot,
  ASoHaV). **TypeScript first.** .NET/C# later, not a priority.
- **No planning around gaming.** If the desktop or node3 is in use, no workers
  run on it. Optimising for that case is future work.
- **LAN only for now.** SSH access from Terminus is documented in
  [network-topology.md](network-topology.md) → "SSH access".
- **Current hardware only.** Upgrade ideas go in
  [hardware.md](hardware.md) → "Upgrade candidates"; nothing here depends on
  them.
- **Winners first, rigor later (2026-09-23).** Pick winners per role on thin
  samples; the N=10-per-cell backfill and further task authoring wait until a
  working setup lands and earns deeper measurement. A miss reads as "wrong job
  for this model", tracked in role-fit columns, not just pass@1.
- **TypeScript only until first real use lands.** No .NET/C# benchmark tasks
  before then.
- **Server-centric with overflow.** The dispatcher and the main executor live
  on the server once it POSTs; desktop and node3 take overflow attempts when
  available (see Machine roles for the CPU asymmetry behind that split).
- **Hosted calibration unscheduled.** The OpenCode Go key is available whenever
  the owner wants a frontier oracle arm.

## What the data says local models can do (as of 2026-09-23)

Numbers live in `tests/results/README.md` (corpus inventory) and the
per-attempt table plus pass audit in
[implementation-tasks.md](implementation-tasks.md) → "Gap-fill batch review";
what follows is the reading, not a second copy of the tables.

- **Guided-repair pass@1 now separates the field.** The 8 executor candidates
  have first task data (41 gap-fill runs, all post-fix harness): the desktop
  seats pass where `qwen3:8b` mostly didn't, led by `qwen3.5:9b`, while
  node3's small candidates do not execute (`lfm2.5:8b` 0/8, all zero-write;
  `ministral-3:8b` 0/5). All 17 gap-fill passes audited non-hollow, with
  behavioural `failsOnOld`. Timeout counts come from the per-attempt table —
  timeouts are the largest failure class for the 18–25 GB offloading seats
  under the 900 s cap, so their capability is unmeasured, not low.
- **The old 7% pooled rate is retired.** It mixed harness eras (pre/post
  INFRA split, pre/post output-cap fix) and is superseded by the per-seat,
  per-attempt numbers above.
- **`edit` succeeds 85 of 783 times (11%) in the 2026-09-22 corpus. 79% of
  the misses target code that is not in the file**, and only 0.3% are
  whitespace near-misses. 94% of `read` calls pass a small `limit` (20 lines
  most often), and 30% of edits hit a file the model never read. The models
  edit from imagination, not from what they read. (The gap-fill passes
  themselves show 0–3 failed edits each — the loop is a property of weak
  seats, not of the harness.)
- **Writing a test that fails on the old code is the gate local models miss
  most** (`failsOnOld`), even when their source fix is right.

What follows from that: a local model *must not* be asked to plan, design
tests, or judge its own completion. Give it a small, precisely scoped change
with the acceptance test already written, and grade it mechanically.

## The shape: plan with a strong model, execute locally, gate mechanically

```
 you ──▶ PLAN (interactive)  ──▶  work orders  ──▶ EXECUTE (unattended, slow) ──▶ GATE ──▶ REVIEW ──▶ you merge
         Claude Code / Codex       one file per     N attempts across the fleet,   scope     review-gate
         (B), or the server's      task: scope,     each in its own worktree       suite     (different-
         best local model (C)      acceptance test,                                 fails-    family seat)
                                   prompt                                           OnOld
```

1. **Plan (you, in the loop).** Mode B: Claude Code or Codex, fast and high
   quality. Mode C: the server's main model, slower. Output is not prose. It
   is a set of **work orders**. Each one is shaped like a
   `tests/tasks/manifest.json` entry: target repo and branch, `allowFiles`,
   `testCmd`, the prompt, and an **acceptance test the planner writes and you
   approve**. The test must fail on the current code, which is checked before
   the order is queued. That moves the step local models fail most
   (`failsOnOld`) onto the strong model. A large feature becomes many small
   orders, which is how "as large as the hardware can handle" gets handled:
   by decomposition, not by a bigger context.
2. **Execute (unattended).** A dispatcher, grown out of `test-tasks.ps1` +
   `run-tasks-batch.ps1`, runs each order as **N independent attempts** spread
   over whichever hosts are free. Each attempt gets its own worktree, and the
   first attempt that passes the gate wins. This is the "take longer, same
   quality" lever: local attempts cost nothing but time. After N misses the
   order goes back to the planner (B) or to you, never silently dropped.
3. **Gate (mechanical).** The existing gates, unchanged: scope (only
   `allowFiles` touched), suite green, the planner's acceptance test now
   passing, plus typecheck where defined. A model's claim of success is never
   an input. The 2026-09-22 `asohav-01` run is why: it said "tests now verify
   the correct behavior" having written no test.
4. **Review.** The review-gate seat (different model family, see
   [review-gate/](review-gate/README.md)) reads the winning diff. The result
   is a branch plus PR. You merge.

## Machine roles

**Since 2026-11-21 the desktop runs no models** (owner: Ollama removed, and its GPU has unresolved crashes); its
model-host seats in the table below are not in use. The server and node3 serve everything, on llama-server.

| Machine | Role | Seats (provisional) | Why |
|---|---|---|---|
| **Server** (4070 Ti Super 16 GB CUDA, 32 GB, always on) | **Main executor model host** (since 2026-10-12; the daily default since 2026-10-13; the llama.cpp twin `dev-workflow-server-llamacpp` since 2026-10-22). Serves the best executor model to every worker 24/7. In mode C it is also the local planner. **Not the dispatcher** (2026-10-13): the queue runs where the tools run, per the routing rule below. | `qwen3.6:35b-a3b-coding` @64k (13.6 of 22.7 GB in VRAM), with the CPU 3b for titles; `qwen3:8b` @32k. The llama.cpp trial ([llamacpp-trial.md](llamacpp-trial.md)) may change the engine, not the seat | The only machine built to be a server. CUDA opens llama.cpp-CUDA/vLLM. 32 GB RAM with no WSL cap or desktop apps is the best host for MoE spill. **CPU asymmetry:** its 3700X (8c/16t) is the weakest CPU in the fleet — it serves models and runs the queue, but CPU-bound work (worktrees, `pnpm install`, vitest) defaults to node3/desktop. |
| **node3** (3080 10 GB CUDA, 5950X 16c/32t, 32 GB, always on once sleep is disabled) | **Worker: parallel attempts + CPU-heavy test runs.** Runs worktrees, `pnpm install`, vitest, typecheck. Serves a small executor for extra attempts and embeddings. | `qwen3:8b`, 100% on the GPU since the 2026-10-13 settings fix (flash attention, `q8_0` KV; decode 101 / 74 / 58 tok/s at 3k / 16k / 30k). The Q4 `qwen3.5:9b` trial is dropped (2026-10-13, retired as an executor for overflow crashes). `ornith:9b` passed only the easiest task; `lfm2.5:8b` / `ministral-3:8b` are not executors. `nomic-embed-text` | The 16-core CPU is the best in the fleet: test/build execution is a big share of every attempt's wall-clock, so node3 is where worktrees run. 10 GB caps its served models at ~9B. |
| **Desktop** (6800 XT 16 GB Vulkan, 5800X3D, 32 GB) | **Where you plan and review.** Claude Code / OpenCode run here, and today so does the harness (the run host until node3 takes over). When not in use, its GPU adds attempts or hosts the review-gate seat. **Its role as a model host is decided after the llama.cpp trial's Gate G1** (owner, 2026-10-13): measured, it is the slowest host (`qwen3.6` at about half the server's speed; a dense 8B's prefill 17 to 34 times slower). | Review-gate seat. Overflow executor (gap-fill winner, once chosen) | Vulkan limits the software stack, and it is the machine you game on. Nothing in the pipeline may *depend* on it — but while idle it is a free second executor with a strong CPU. |
| **GTX 1070** (8 GB) | Spare | — | See [hardware.md](hardware.md) → "Upgrade candidates". |

**Routing rule, measured (2026-10-12): no other CPU work on the server while `qwen3.6` is seated.** `qwen3.6` has
13.6 of 22.7 GB in VRAM and reads the rest from system RAM on every token, so the 3700X sets its decode speed. With 4
unrelated busy threads beside it, decode fell from 70 / 69 / 62 tok/s to 27 / 25 / 26 (3k / 30k / 60k tokens, −58 to
−64%); with 8 busy threads, to 20 / 23 / 20 (−67 to −71%). Prefill, which runs on the GPU, did not move (within 5%).
The load was `yes` processes, one core each; a real `vitest` or `tsc` also takes memory bandwidth, so this is a floor
on the damage, from one rep per condition (`tests/results/bench-speed-contention.tsv`). It is why the harness's tools
run on the desktop or node3, never on the server. **One exception, measured 2026-12-28:** a container limited to 2 CPUs at
low priority cost `qwen3.6` 2 to 4%, so everyday agents are planned there ([agent-containers.md](agent-containers.md)).
The rule stands for unlimited work and for the harness.

**Between the desktop and node3, either will do (measured 2026-10-21).** The 15-task round with its tools on node3 scored
12 of 15 against the desktop's 47 of 60, so the run host does not change the results. On these short test suites node3's
5950X is slightly slower than the 5800X3D (1.7 against 1.5 s for most), and a round's wall-clock is set by the model on the
server, so the choice is about which machine is free, not which CPU is faster. Both are also game PCs: a round runs only on
one nobody is using. A new run host needs `core.autocrlf false` in the task repos and ripgrep where opencode finds it; the
harness checks the second before any run (roadmap → step 5, "node3's control round").

**One front door.** OpenCode (or the dispatcher) should see one endpoint, and
routing to whichever host is up happens behind it. Today that is spread over
four profiles and three provider blocks in `opencode.jsonc`, and it is the
last step, not the first. A routing proxy on the server (e.g. LiteLLM) is the
likely shape, but it only pays off once there are two executor hosts worth
routing between.

## Current build (2026-10-13)

Ollama was removed from the fleet on 2026-11-21: llama-server is the only local engine and the desktop runs no models
(it is the OpenCode client and the harness run host). Seats below that ran on Ollama are history.

| Position | Seat | Evidence |
|---|---|---|
| Planner | Claude Code (mode B) in practice; the hosted orchestrator test waits for a Go budget | roadmap → "Hosted seats on the real tasks" |
| Executor | `qwen3.6:35b-a3b-coding` @64k on the **server's llama-server** since 2026-10-22 (Ollama before), `-NudgeOnStop` | llama.cpp 54 of 60 on the 15 real tasks over four reps, Ollama 47 (read-budget plugin on); on Ollama, 9 of 15 tasks pass every run |
| Executor fallback | `qwen3.6:35b-a3b-coding` on node3's llama-server (on demand), or `qwen3:8b` there (`dev-node3`) | the desktop fallback (`dev-workflow-quality`) went with Ollama on 2026-11-21: the desktop runs no models |
| Small / fast seat | `qwen3:8b` on node3 (and on the server) | probe PASS on both; its task record predates node3's settings fix ([roadmap → After the trial](roadmap.md#after-the-trial)) |
| Run host | node3 or the desktop, whichever is free (both game PCs; since 2026-10-21) | the routing rule under "Machine roles"; node3's control round, 12 of 15 against the desktop's 47 of 60 (roadmap → step 5) |
| Retired as executors | `qwen3.5:9b` (overflow crashes in half its work-package runs, 2026-10-13); `ministral-3:8b`, `lfm2.5:8b`, `ornith:9b` (below) | roadmap → "Next up" step 7 |
| Unmeasured since the starting build | `laguna-xs-2.1`, `nemotron-3.5-lightning` | no runs on the real tasks |
| Dispatcher | manual (the owner runs the batch) | until milestone 4 |

## Starting build (Stage 1, agreed 2026-09-23, server down; superseded 2026-10-13)

Kept as the record of what was picked then. The end state above waited on the server; this is what ran,
picked winners-first off the 105-row corpus (`tests/results/README.md`):

| Position | Seat | Evidence |
|---|---|---|
| Planner (fully local) | `qwen3.6:35b-a3b-coding` (desktop) | Probe PASS 2026-09-23; slowest seat (123 s probe), 3/6 executor record with 2 timeout unknowns — first plans stay small and benchmark-shaped |
| Executor attempt 1 (desktop) | `qwen3.5:9b` Q8, as measured | 5/6, strongest record anywhere; Q8 deliberately (the record was earned on Q8, Q4 is a separate experiment) |
| Executor attempt 2 (desktop, sequential) | `laguna-xs-2.1` | 3/3, non-Qwen weights for attempt diversity |
| Parallel attempt + CPU worker (node3) | `qwen3:8b` | Only tool-reliable seat fitting 10 GB; node3's 16 cores run the CPU-heavy half (worktrees, vitest) |
| Review-side | `nemotron-3.5-lightning` | 3/4, non-Qwen; trials for the empty reviewer seat per the round-3 protocol, auditor duty meanwhile |
| Embeddings | `nomic-embed-text` | Already on both hosts |
| Autocomplete | deferred | No seat until the server is back |
| Dispatcher | manual (owner runs the batch per order) | Until milestone 4 sets N from data |

Out as executors: `ministral-3:8b` (0/7), `lfm2.5:8b` (0/8, all
zero-write), `ornith:9b` (1/7; three of its four zero-write runs were
output-cap hits, not liar mode, 2026-09-23). Planner discipline (from
the data): the planner writes the acceptance test, the test must fail on
current code before the order queues, one file per order — the loop in "The
shape" is unchanged, only the planner's name is filled in.

## Milestones (ordered; each is measurable with the existing harness)

1. **Pick executor models.** Probe the candidates in
   [hardware.md](hardware.md) with `tests/test-toolcalls.ps1`. Run the
   passers through the 8-task batch, 2 reps each, harness unchanged, beside
   `qwen3-coder:30b-a3b`. Node3 runs its small candidates in parallel.
   **Status 2026-09-23: first pass done** (gap-fill batch — all 8 candidates
   have task data; per-attempt table + audit in the "Gap-fill batch review").
   Still owed: the `qwen3` control rematch on the current harness, `qwen3.5:9b`
   to N=3, raised-timeout re-runs for the offloaders, and the unfinished
   `qwen3-coder:30b-a3b` ×8. The N=10-per-cell backfill waits until after
   milestone 5 lands.
2. **Harness fixes as A/B tests.** A local-executor agent prompt ("read the
   whole file before editing it; never put `...` in `oldString`; re-read after
   any miss") and a consecutive-miss cap on edit loops. One variable at a
   time, on the step-1 winner.
3. **Acceptance-test-supplied mode.** A `test-tasks.ps1` variant where the
   task ships the failing test and the model may change only source files.
   Measures the plan/execute split directly. **Expected to be the largest
   single jump**, since it removes the gate local models fail most.
   **Back on deck after the llama.cpp trial (owner, 2026-10-13)**, as the
   prerequisite of milestone 4: the real-use tasks grade on hidden tests the
   model never sees, but a dispatcher in real use has no hidden tests, so the
   planner's acceptance test is the only gate it could select on.
   **Measured 2026-10-22/23 (`-ShowAcceptance`, #149 and #151):** on the
   15 real tasks, 3 alternated pairs, the shown arm passed 42 of 45 runs
   against the hidden arm's 40 of 45 (53 of 57 with re-runs of 4 tasks). By
   task, 3 favoured shown and 1 hidden (unreplicated; no significance claimed), and 12 of 15
   were 3 of 3 either way, so the round is saturated and no lift is
   established. 4 of 57 shown runs edited a given test, the arm's main
   failure. The shown tests were the tasks' own hidden tests, so the selector
   was perfect by construction; a planner's tests are the open measurement
   ([roadmap → After the trial](roadmap.md#after-the-trial) item 10).
4. **Best-of-N.** Dispatcher runs N attempts across hosts and records pass@N
   as well as pass@1. Set N from the data, not in advance. **The data now
   argues for it (2026-10-13):** over four reps of the 15 real tasks on the
   server, pass@1 averaged 11.5 and 14 tasks passed at least once (only
   `wp-5b` never). **Designed 2026-10-23 as a sequential retry:** one
   attempt, accepted when the given test passes untouched and the suite is
   green, else a fresh attempt up to a cap of 2 or 3; at milestone 3's 93%
   first-attempt rate that is about 1.08 attempts per task with an oracle
   selector. Tampering is handled by a changed condition (given files
   read-only), measured first as a control. Falsifier: more than 1.5 attempts
   per task, or the cap reached on more than 15% of tasks. Parallel attempts
   across hosts come in when a real planner's tests lower the first-attempt
   rate ([roadmap → After the trial](roadmap.md#after-the-trial) item 6).
5. **First real use (TypeScript, mode B).** Plan a real change in one of the
   benchmark repos with Claude Code, emit work orders, let the fleet execute,
   review, merge. Milestone reached when a multi-order feature lands this way
   with you only in the planning and merge steps.
6. ~~**Server back.**~~ **Done 2026-10-11/12.** Probed (`qwen3:8b` and
   `qwen3.6` PASS on 0.34.3), the main executor seat moved onto it (the
   daily default since 2026-10-13, llama.cpp twin since 2026-10-22). The dispatcher did not move (see the
   status note at the top). Mode C planning on its best model is still to try.
7. **Later:** a single routing front door, .NET/C# tasks in the benchmark, and
   optimising around gaming/occupied machines.

## Gaps to close before building

- ~~**Terminus SSH access is undocumented.**~~ Documented 2026-10-12 in
  [network-topology.md](network-topology.md) → "SSH access" (hosts, key location, the server's `sudo` rule).
- ~~Free disk and LAN link.~~ Settled 2026-09-22: all hosts are wired, and
  disk is not a constraint. Per-option totals are in
  [hardware.md](hardware.md) → "Network and storage".
- ~~**node3 sleep settings.**~~ Closed 2026-10-12: sleep and hibernate are off on
  AC (roadmap → "Next up" step 5). Its 2026-09-21/22 mid-batch dropouts were
  Windows sleep, not a fault.
