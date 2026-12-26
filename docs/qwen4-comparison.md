# Qwen4-35B-A3B against qwen3.6 (2026-12-25 and 26)

**Decision (owner, 2026-12-26): keep `qwen3.6:35b-a3b-coding` as the coding seat. The comparison is closed.** This page is
the record for reopening it. Verdict rows: [runs.tsv](../tests/results/qwen4-comparison/runs.tsv).

## In short

- **First look, same limits for both:** Qwen4 passed three of five tasks (one of them a task qwen3.6 failed) and hit the
  45-minute limit on the other two without editing a file.
- **Corrected settings for Qwen4 only:** it finished both of those. `kane-08` passed in 42.8 minutes; `wp-5b` failed.
- **Why not switch:** one run per task, many settings changed at once, qwen3.6 got no second run with better settings,
  and Qwen4 was much slower to make its first edit.

## Method

- Harness: `tests/test-tasks.ps1` at commit `bf21aa0`, run on node3 against the server's `llama-server`, OpenCode 2.5.1,
  in a detached worktree with its own results folder. One run per model per task.
- Tasks of the first look, chosen as ones qwen3.6 had failed before: `lfc-07-digest-split`,
  `kane-08-aristocrats-false-positives`, `kane-14-undo-toast-timer` (public manifest), `real-02` and `wp-5b` (private
  manifest: only verdicts and timings are recorded here).
- The corrected test reran only `kane-08` and `wp-5b`.
- A task passes on the harness's own gates (scope and suite, plus the hidden tests for `real-02` and `wp-5b`).
  `kane-08`'s acceptance tests are informational.
- Pass criteria of the corrected test, set before it ran: **better than the first Qwen4 run** if it edits files and
  finishes both tasks; **better than qwen3.6** if it passes at least one of the two within 45 minutes (qwen3.6 passed
  neither).
- This is not the paired sign test that [methodology.md](methodology.md) asks for. No significance is claimed.

## Settings

| | qwen3.6 (first look) | Qwen4 first look | Qwen4 stopped rerun | Qwen4 corrected test |
|---|---|---|---|---|
| llama.cpp | v1.1.1 (b12977) | v1.1.1 (b12977) | v1.1.1 (b12977) | v1.2.0 (b13368) |
| Context (`c`) | 65,536 | 65,536 | 65,536 | 131,072 |
| `n-cpu-moe` / batch | 20 / 4,096 | 18 / 4,096 | 18 / 4,096 | 23 / 4,096 |
| `reasoning-budget` | 8,192 | 8,192 | 4,096 | 24,576 |
| Thinking level | template default | template default (`high`) | template default (`high`) | `high` |
| Drafting | own MTP layers, depth 2 | none | none | separate MTP file, depth 1 |
| OpenCode output limit | 16,384 | 16,384 | 16,384 | 32,768 |
| Compaction summaries | session model, thinking | session model, thinking | session model, thinking | thinking off |
| Per-task time limit | 45 min | 45 min | 45 min | 90 min |

`k` and `v` caches were `q8_0`, one slot, and the model card's thinking-mode sampling in every Qwen4 run. The exact weight files are pinned in [`models/server-seats.tsv`](../models/server-seats.tsv).

## First look (2026-12-25, about 22:00 to 01:30 local)

| Task | qwen3.6 | Qwen4 |
|---|---|---|
| `lfc-07` | pass, 8.2 min | pass, 19.7 min |
| `kane-14` | pass, 2.6 min | pass, 5.2 min |
| `real-02` | fail (hidden tests), 1.3 min | **pass**, 6.0 min |
| `kane-08` | fail (scope: left a debug script), 41 min | timeout at 45 min, no edit |
| `wp-5b` | fail (hidden tests), 12.4 min | timeout at 45 min, no edit |

### Why Qwen4 timed out

From the server log, OpenCode's database and the transcripts:

- On each task about 41 of the 45 minutes were spent generating, at about 48 tokens a second.
- Each run had three replies of about 8.4k tokens: thinking that ran to the 8,192 budget.
- Compaction summaries were written by Qwen4 itself with thinking on. The four summary calls on `kane-08` generated 38.7k
  tokens together and the five on `wp-5b` 31.9k (about 13.5 and 11.2 minutes). That the tokens were mostly thinking is
  inferred from their size; the thinking was not stored.
- Qwen4's template keeps earlier thinking in the context by default, which filled the window and brought on more
  compactions. After each one the model read files again instead of editing.

## Stopped rerun (2026-12-26)

Only `reasoning-budget` changed, to 4,096. The owner stopped it about 34 minutes into `kane-08`: no file had been edited,
and the server log showed 49 requests, 88,070 generated tokens and 17 replies of 3.5k to 5k tokens, which looks like the
lower cap being hit again and again. `wp-5b` never started. **It is not a result**, only a sign that a smaller budget
alone was unlikely to help.

## Corrected test (2026-12-26, 16:01 to 17:20 UTC)

### What changed and why

| Change | Why |
|---|---|
| Thinking level `high`, budget 24,576, output limit 32,768 | The [model card](https://huggingface.co/Qwen/Qwen4-35B-A3B) controls thinking with `reasoning_effort` (`xhigh`, `high`, `low`, `off`) and expects far longer replies than the 8,192 copied from qwen3.6 |
| Summaries with thinking off | They took about a quarter of each timed-out run. The off switch sends `enable_thinking: false` as well, because of the open [llama.cpp issue 33743](https://github.com/ggml-org/llama.cpp/issues/33743) |
| Context 131,072, `n-cpu-moe` 23 | Fewer compactions; more expert layers in RAM to make room on the 16 GB card (1,298 MiB of VRAM free in the check) |
| Drafting with the separate MTP file at depth 1 | Speed. Depth 2 or more is reported to crash ([llama.cpp issue 33673](https://github.com/ggml-org/llama.cpp/issues/33673), open) |
| llama.cpp v1.2.0 | It includes [PR 33682](https://github.com/ggml-org/llama.cpp/pull/33682), faster attention for a `q8_0` cache |

Sampling for the summaries stayed at the thinking-mode values; the model card gives other values for non-thinking use.
The read-budget plugin caps a read at a share of the context, so file reads could also be larger.

### Results

| | `kane-08` | `wp-5b` |
|---|---|---|
| Verdict | **pass** (scope, suite, fails-on-old; informational acceptance also passed) | **fail** (suite and hidden tests) |
| Time | 42.8 min | 31.1 min |
| First edit | 38.9 min (qwen3.6: 4.5) | 23.6 min (qwen3.6: 2.7) |
| Compactions | 2 (qwen3.6: 6) | 2 (qwen3.6: 3) |
| Summary sizes, tokens | 2,664 and 3,319 | 3,705 and 3,228 |

- Before the tasks: with thinking off there was none, with `high` there was, and drafting was active.
- Over the whole test: about 53 tokens a second (48 before), 81% of drafted tokens accepted, and no crash or
  out-of-memory lines in the server log.
- `wp-5b` failed because the work was incomplete: the hidden tests failed and two tests in the repository's own suite
  were left failing, where qwen3.6 kept the suite passing. Details stay with the private results.
- By the criteria above: better than the first Qwen4 run, and better than qwen3.6 by one task with about two minutes to
  spare under 45.

## What this does not show

- One run per task. It cannot say how often either result repeats.
- Which change helped: level, budget, output limit, summaries, context, drafting and llama.cpp version moved together.
- qwen3.6 was not rerun with a larger context, budget or output limit, or on v1.2.0, so the corrected test is not a like
  for like comparison.
- Host RAM use on long runs was not measured.
- Nothing about quality beyond these tasks' tests; no diff was reviewed by hand.

## If it is reopened

1. Try `reasoning_effort` `low`, changing nothing else: the slow first edit is the main problem.
2. Give qwen3.6 the same context, output limit and llama.cpp version before comparing.
3. Run the paired comparison in [methodology.md](methodology.md), with the number of runs worked out first.
4. Check the two open llama.cpp issues above and the open fix for 33743
   ([PR 33760](https://github.com/ggml-org/llama.cpp/pull/33760)).
5. Use the non-thinking sampling values for summaries.

## Reproducing the corrected test

It ran on a temporary server (compose project `qwen4-test`, port 8090, with `llamacpp-server` stopped), so the deployed
preset was not changed. The router preset was the deployed `[*]` and `[qwen4-35b-a3b]` sections plus the small
`qwen2.5-coder-3b-cpu` seat, with these lines changed or added:

```ini
c = 131072
n-cpu-moe = 23
reasoning-budget = 24576
spec-type = draft-mtp
spec-draft-model = /models/mtp-Qwen4-35B-A3B-Q4_0.gguf
spec-draft-n-max = 1
```

- MTP file: `mtp-Qwen4-35B-A3B-Q4_0.gguf` from
  [ggml-org/Qwen4-35B-A3B-GGUF](https://huggingface.co/ggml-org/Qwen4-35B-A3B-GGUF), 1,087,188,640 bytes, sha256
  `a0ffbc982c16e9a51d47a1cd71259ee1aef68bcf37f1435b1d6df23949e2ae57`.
- Image: `ghcr.io/ggml-org/llama.cpp:server-cuda-v1.2.0@sha256:e9f4537d3414ae273e082ca8c75fef8f317d741d4e81a86dc43316c1b2110e33`
  ([v1.2.0](https://github.com/ggml-org/llama.cpp/releases/tag/v1.2.0)).

OpenCode overlay, passed with `OPENCODE_CONFIG`:

```json
{
  "providers": { "llamacpp-server": { "models": { "qwen4-35b-a3b": {
    "limit": { "context": 131072, "output": 32768 },
    "body": { "chat_template_kwargs": { "reasoning_effort": "high" } },
    "variants": [ { "id": "nothink", "body": { "chat_template_kwargs": { "reasoning_effort": "off", "enable_thinking": false } } } ]
  } } } },
  "agents": { "compaction": { "model": "llamacpp-server/qwen4-35b-a3b#nothink" } },
  "compaction": { "buffer": 32768, "background": false }
}
```

## Where the files are (not in the repo)

As of 2026-12-26. Transcripts and patches were not committed: two tasks are private.

| Where | What |
|---|---|
| node3 `C:\HomeLab\runs\qwen4-look\` | First look: results (`json`, `jsonl`, patches, summaries) and `q4look.ps1` |
| node3 `C:\HomeLab\runs\qwen4-look-4096\` | Stopped rerun: `STOPPED-EARLY.txt` and the partial server log |
| node3 `C:\HomeLab\runs\qwen4-test\` | Corrected test: results, the overlay, `q4test.ps1`, `monitor.py` |
| server `~/qwen4-test/` | Temporary compose file, preset and `server.log` |
| server `~/models/mtp-Qwen4-35B-A3B-Q4_0.gguf` | The MTP file (1.1 GB) |
| server Docker images | `server-cuda-v1.2.0` |

Each run folder under `runs\` holds a `repo` worktree of the node3 HomeLab clone; remove it with `git worktree remove`.
The deployed Qwen4 seat is unchanged and still in `server/llamacpp/models.ini`.
