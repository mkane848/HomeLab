# References & citations

Catalog of every external source cited in these docs, plus the convention.

## Convention

- **Any doc claim grounded in an external source** (paper, leaderboard,
  benchmark, blog, tool docs) links that source inline on **first mention**,
  with descriptive link text — never a bare URL and never a guessed URL.
- Every inline-cited source gets a row here: **short name — title, author/lab,
  date, URL**.
- A URL that exists only to check a fact (product page, registry, docs) is
  linked inline; only sources actually *cited as evidence* need catalogue
  entries.
- **Re-verify stale-able claims when editing a doc that carries them.**
  Leaderboard ranks, "best model" statements, and version facts move weekly;
  this repo's value is measured truth, so a 2026-07 leaderboard reading must be
  re-fetched before a 2026-09 doc relies on it. If you cannot re-verify, keep
  the claim but date-stamp it (e.g. "as of 2026-07").
- When you add the first citation from a new source to any doc, add the source
  row here in the same change so the page never lags the docs.

## Papers (arXiv)

| ID | Source | URL |
|---|---|---|
| saving-swebench | "Saving SWE-Bench: A Benchmark Mutation Approach for Realistic Agent Evaluation", arXiv 2025 (re-read 2026-10-23) — real developer queries "10-30 words" against 100+ in SWE-Bench; rewriting tasks that way lowers OpenHands success (Sonnet 4 on Multi-SWE-Bench TypeScript 15.6% → 7.2%) | <https://arxiv.org/html/2510.08996v2> |
| reward-hacking | "Reward Hacking Benchmark", arXiv 2026 (re-read 2026-10-23) — exploit rates 0% to 13.9% by model; higher on harder variants; 72% of episodes with an explicit rationale; "simple environmental hardening reduces exploit rates by 5.7 percentage points (87.7% relative) without degrading task success" | <https://arxiv.org/abs/2605.02964> |
| mirage-bench | "MIRAGE-Bench", arXiv 2025 | <https://arxiv.org/abs/2507.21017> |
| swe-agent | "SWE-agent: Agent-Computer Interfaces Enable Automated Software Engineering", Yang et al., Princeton NLP, arXiv 2024 (v3). Its file viewer shows at most 100 lines at a time, and Table 3 (SWE-bench Lite) puts a 100-line window at 18.0 against 14.3 for 30 lines and 12.7 for the full file | <https://arxiv.org/html/2405.15793v3> |
| dont-blame-llm | "Don't Blame the Large Language Model: How Scaffolding Evolution Shapes Coding Agent Quality", arXiv 2026 | <https://arxiv.org/pdf/2607.03691> |
| swe-edit | "SWE-Edit: Rethinking Code Editing for Efficient SWE-Agent", Microsoft, arXiv 2026-05 | <https://arxiv.org/html/2604.26102> |
| terminal-agents | "Building AI Coding Agents for the Terminal", arXiv 2026-03 | <https://arxiv.org/html/2603.05344v1> |

Where used: `saving-swebench`, `reward-hacking`, `mirage-bench`,
`dont-blame-llm` → [roadmap.md](roadmap.md) ("external research pass");
`swe-edit`, `terminal-agents` → [methodology-research.md](methodology-research.md); `saving-swebench`,
`reward-hacking` also → [roadmap.md](roadmap.md#after-the-trial) ("After the trial" items 6 and 10) and
[adversarial-review-2026-10-23.md](adversarial-review-2026-10-23.md); `saving-swebench` also →
[planner-tests-experiment.md](planner-tests-experiment.md), with `anthropic-infra-noise`.

## Leaderboards & benchmarks

| ID | Source | URL |
|---|---|---|
| swe-bench-verified | SWE-bench Verified leaderboard + methodology, official | <https://www.swebench.com/> |
| modelfit-swe | ModelFit "Local vs Cloud: SWE-Bench Verified" (raw-confirmed open-weight scores) | <https://modelfit.io/benchmark/> |

Where used: → [methodology-research.md](methodology-research.md) ("Model fits"),
and `swe-bench-verified` is the reference named throughout
[roadmap.md](roadmap.md) for the mechanical-gate methodology.

## Engineering docs & analysis

| ID | Source | URL |
|---|---|---|
| aider-edit-formats | Aider — edit formats (whole, diff, udiff) | <https://aider.chat/docs/more/edit-formats.html> |
| factory-agents-md | Factory docs, "AGENTS.md" (Customize the Harness; read 2026-11-24): one root file, nested files only where a package needs different rules; exact commands first; concrete, checkable rules; no long runbooks, secrets, stale directory inventories or temporary notes; an 80,000-character cap on the initial load, "caps, not targets". The basis of `AGENTS.md`'s 2026-11-24 restructure | <https://docs.factory.com/harness/agents-md> |
| aider-unified-diffs | Aider — "Unified diffs make GPT-4 Turbo 3x less lazy" (edit-format + flexible-apply analysis) | <https://aider.chat/docs/unified-diffs.html> |
| qcoda-bakeoff | QCoda — "We Tested Every Agentic Coding Engine Against Every Local Model" (engine × model, edit-format + round-trip analysis, 2026-06) | <https://qcoda.com/blog/engine-model-bakeoff> |
| mortar-flashback | Tom's Hardware forum — "MSI B550M Mortar - Bios Flash/boot issues" (read 2026-10-10): solid CPU LED after a BIOS settings save, Flashback never finishing across sticks, versions and CPUs | <https://forums.tomshardware.com/threads/msi-b550m-mortar-bios-flash-boot-issues.3664291/> |

Where used: → [methodology-research.md](methodology-research.md) ("Edit
reliability", "Whole-file vs search-replace", "Harness round-trip weight");
`mortar-flashback` → [server-recovery-cpu-led.md](server-recovery-cpu-led.md) (the 2026-10-10 session).

## Software & code

| ID | Source | URL |
|---|---|---|
| swe-edit-repo | SWE-Edit (Viewer/Editor edit decomposition, PR-Edit eval) | <https://github.com/microsoft/SWE-Edit> |
| metaharness-adr127 | agent-harness-generator ADR-127 — search/replace patch primitive vs whole-file on large files (2026-06, run-to-run stable) | <https://github.com/ruvnet/metaharness/blob/4db1c8f8/docs/adrs/ADR-127-darwin-searchreplace-patch-primitive.md> |
| opencode-upgrade | opencode `packages/opencode/src/cli/upgrade.ts` at commit `2fa3363` (2026-09-29) — the autoupdate routine: skipped when `autoupdate` is false or `OPENCODE_DISABLE_AUTOUPDATE` is 1/true; only patch releases install themselves, a minor or major one notifies | <https://github.com/sst/opencode/blob/2fa3363c924c5c3e367b84a87ae478296a0ed59b/packages/opencode/src/cli/upgrade.ts> |
| opencode-migrate-v1 | OpenCode docs, "Migrate from V1" (Anomaly, read 2026-11-21): breaking areas are plugins, the server API and `tui.json` → `cli.json`; v1 config is normalized at read time; `permission` → ordered `permissions` array, `bash` → `shell`; `external_directory` now allowed by default; `provider` → `providers`, `npm` → `package`; v1 plugins do not run | <https://opencode.ai/v2/docs/migrate-v1/> |
| ripgrep-14.1.1-sha256 | BurntSushi/ripgrep release 14.1.1, the `.sha256` beside `ripgrep-14.1.1-x86_64-unknown-linux-musl.tar.gz` (read 2026-11-28): `4cf9f274…eae4d8e`, which the attempt image checks | <https://github.com/BurntSushi/ripgrep/releases/download/14.1.1/ripgrep-14.1.1-x86_64-unknown-linux-musl.tar.gz.sha256> |
| opencode-core-2.3.2 | `@opencode/core` 2.3.2 on npm (Anomaly; its `dist/`, read 2026-11-27) — `ConfigMigrateV1` (`src/v1/config/migrate.ts`: `npm` → `package: "aisdk:<npm>"`, `options` → `settings`, `tool_call`/`modalities` → `capabilities.{tools,input,output}`, `cost.cache_read/write` → `cost[].cache.{read,write}`, `bash` → `shell`), `ConfigNormalize` (`src/config/normalize.ts`: `autoupdate` "notify"/false/true → `update` "notify"/"disable"/"auto", `small_model` → `agents.title.model`, `plugin` → `plugins`, `attachment`/`reasoning` dropped, a typeless `{enabled: false}` MCP entry dropped), `ConfigVariable.substitute` (a missing `{file:}` becomes "" with a warning) | <https://registry.npmjs.org/@opencode/core/2.3.2> |
| opencode-schema-2.3.2 | `@opencode/schema` 2.3.2 on npm (Anomaly; its `dist/config*.js`, read 2026-11-27) — the native 2.x config: `update` is "disable", "notify" or "auto"; `model` takes "provider/model" or `{providerID, model}`; `Config.Model.capabilities`, `limit`, `cost` (one tier or a list); `mcp.servers.<name>` needs `type`, with `disabled`; `skills` is a list | <https://registry.npmjs.org/@opencode/schema/2.3.2> |
| opencode-2-announcement | Anomaly, "OpenCode 2.0" (read 2026-11-21): one always-on background service shared by every client, rebuilt API and `@opencode/client`, code mode for MCP servers (on by default), background subagents and shell commands, plugins rebuilt and hot-reloadable | <https://anoma.ly/notes/opencode-2-0/> |
| opencode-tui-worker | opencode `packages/opencode/src/cli/tui/worker.ts` at `2fa3363` — `checkUpgrade`, the only caller of that routine (`opencode run` never calls it) | <https://github.com/sst/opencode/blob/2fa3363c924c5c3e367b84a87ae478296a0ed59b/packages/opencode/src/cli/tui/worker.ts> |
| opencode-config-docs | opencode docs source `config.mdx` at `2fa3363` — "Autoupdate": `autoupdate` is true, false or `"notify"` (the rendered page, opencode.ai, was not reachable when this was written) | <https://github.com/sst/opencode/blob/2fa3363c924c5c3e367b84a87ae478296a0ed59b/packages/web/src/content/docs/config.mdx> |
| opencode-cli-docs | opencode docs source `cli.mdx` at `2fa3363` — environment variables, incl. `OPENCODE_DISABLE_AUTOUPDATE` | <https://github.com/sst/opencode/blob/2fa3363c924c5c3e367b84a87ae478296a0ed59b/packages/web/src/content/docs/cli.mdx> |
| opencode-overflow | opencode `packages/opencode/src/session/overflow.ts` at v1.18.34 (`aec0b9a`, read 2026-10-04) — when a session compacts: the last step's tokens against `limit.context − limit.output`, or `limit.input − compaction.reserved` when `limit.input` is set | <https://github.com/sst/opencode/blob/aec0b9a6d8898f68f923aaf08b7306d931fd9d76/packages/opencode/src/session/overflow.ts> |
| opencode-compaction | opencode `packages/opencode/src/session/compaction.ts` at v1.18.34 — the hard-coded follow-up after an automatic compaction ("Continue if you have next steps, or stop and ask for clarification…") | <https://github.com/sst/opencode/blob/aec0b9a6d8898f68f923aaf08b7306d931fd9d76/packages/opencode/src/session/compaction.ts> |
| ollama-prompt | Ollama `server/prompt.go` at v0.34.3 (`6383a0f`, read 2026-10-04) — `chatPrompt` drops messages from the front until a request fits `num_ctx`, keeping system messages, logged at debug level | <https://github.com/ollama/ollama/blob/6383a0fa9cbf97494b847226e189f6e36b401a08/server/prompt.go> |
| ollama-claude-code | Ollama docs, "Claude Code" integration (read 2026-10-05) — Claude Code against Ollama's Anthropic-compatible API via `ANTHROPIC_BASE_URL`; 64k context or more advised for larger repositories | <https://docs.ollama.com/integrations/claude-code> |
| ollama-openclaw | Ollama docs, "OpenClaw" integration (read 2026-10-05) — "a personal AI assistant" bridging messaging apps to AI coding agents through a gateway; at least 64k context advised with local models | <https://docs.ollama.com/integrations/openclaw> |
| opencode-go | OpenCode docs, "Go" (read 2026-10-06) — $10/month (Go) and $40/month (Go Plus); per-model monthly dollar allowances, of which at most 20% per 5 hours and 50% per week; per-token prices; data retention per model (0 days for most, 30 for Grok and GPT Luna, Muse Spark used for training) | <https://opencode.ai/docs/go> |
| claude-pricing | Anthropic, "Pricing" (read 2026-10-06) — Claude Pro $20/month billed monthly, $17/month billed annually; Claude Code included in all paid plans | <https://claude.com/pricing> |
| hermes-agent | Nous Research, Hermes Agent home and docs (read 2026-10-07) — open-source (MIT) agent: CLI/TUI, messaging gateway, headless mode, any OpenAI-compatible endpoint | <https://hermes-agent.nousresearch.com/> |
| hermes-delegation | Hermes Agent docs, "Delegation" (read 2026-10-07) — `delegate_task` subagents on a delegation model/provider/`base_url` separate from the main session (one setting for every child); only a child's summary returns to the parent | <https://hermes-agent.nousresearch.com/docs/user-guide/features/delegation> |
| hermes-cli | Hermes Agent docs, "CLI commands" (read 2026-10-07) — `-z`/`--oneshot`, `--format stream-json` (for `-q/--query` runs), `-w/--worktree`, `--toolsets`, `--ignore-user-config`, exit codes | <https://hermes-agent.nousresearch.com/docs/reference/cli-commands> |
| hermes-faq | Hermes Agent docs, FAQ (read 2026-10-07) — 64,000-token context minimum; set the context length by hand for Ollama, whose `/api/show` reports the model's maximum | <https://hermes-agent.nousresearch.com/docs/reference/faq> |
| hermes-quickstart | Hermes Agent docs, "Quickstart" (read 2026-10-10) — "VLLM, SGLang, Ollama, or any OpenAI-compatible API"; rejects models under 64,000 tokens of context at startup | <https://hermes-agent.nousresearch.com/docs/getting-started/quickstart> |
| hermes-hooks | Hermes Agent docs, "Hooks" (read 2026-10-10) — no general stop-blocking hook; `pre_verify` can continue a run only after code edits | <https://hermes-agent.nousresearch.com/docs/user-guide/features/hooks> |
| qwen-code-repo | QwenLM, Qwen Code repository (read 2026-10-10) — Apache-2.0 CLI agent, a fork of Gemini CLI; PowerShell installer, Node 22+, MCP | <https://github.com/QwenLM/qwen-code> |
| qwen-code-headless | Qwen Code docs, "Headless mode" (read 2026-10-10) — `-p`, `-o json\|stream-json` (`system`, `assistant` with `usage`, `result` with `stats`), `--resume <id>`, exit codes 53/55/130 | <https://qwenlm.github.io/qwen-code-docs/en/users/features/headless/> |
| qwen-code-providers | Qwen Code docs, "Model providers" (read 2026-10-10) — `modelProviders.openai[]` with `baseUrl` (e.g. Ollama's `/v1`), per-model `contextWindowSize` and `max_tokens` | <https://raw.githubusercontent.com/QwenLM/qwen-code/main/docs/users/configuration/model-providers.md> |
| qwen-code-hooks | Qwen Code docs, "Hooks" (read 2026-10-10) — `Stop` with `decision: "block"` + `reason` continues the agent, in `-p` mode too; input incl. `last_assistant_message`, `context_usage`; cap of 8 consecutive blocks; PowerShell hooks | <https://raw.githubusercontent.com/QwenLM/qwen-code/main/docs/users/features/hooks.md> |
| qwen-code-settings | Qwen Code docs, "Settings" (read 2026-10-10) — `context.autoCompactThreshold`, `general.enableAutoUpdate`, approval modes | <https://raw.githubusercontent.com/QwenLM/qwen-code/main/docs/users/configuration/settings.md> |
| goose-cli | Goose docs, "CLI commands" (read 2026-10-10) — `goose run -t/-i`, `--output-format json\|stream-json`, `--max-turns`, named sessions and `--resume` | <https://goose-docs.ai/docs/guides/goose-cli-commands> |
| goose-config | Goose docs, "Config files" (read 2026-10-10) — `GOOSE_INPUT_LIMIT` (Ollama `num_ctx`), `GOOSE_MAX_TOKENS`, `GOOSE_AUTO_COMPACT_THRESHOLD`, `GOOSE_MODE` | <https://goose-docs.ai/docs/guides/config-files> |
| goose-install | Goose docs, "Installation" (read 2026-10-10) — native Windows recommended for the CLI; pin a version at install with `GOOSE_VERSION` | <https://goose-docs.ai/docs/getting-started/installation> |
| goose-hooks | Goose docs, "Hooks" (read 2026-10-10) — `Stop` with `decision: "block"` "forces the turn to keep going", capped by `GOOSE_STOP_HOOK_BLOCK_CAP`; hooks run via `sh -c` | <https://goose-docs.ai/docs/guides/context-engineering/hooks/> |
| codex-cli-ref | OpenAI Codex docs, "CLI reference" (read 2026-10-10) — `codex exec --json`, `exec resume <id>`, `--oss --local-provider ollama`, read-only sandbox by default | <https://learn.chatgpt.com/docs/cli/reference> |
| codex-hooks | OpenAI Codex docs, "Hooks" (read 2026-10-10) — `Stop` with `decision: "block"` + `reason` makes Codex continue; whether hooks fire under `exec` is not stated | <https://learn.chatgpt.com/docs/hooks> |
| codex-config | OpenAI Codex docs, "Config reference" (read 2026-10-10) — `wire_api`: "`responses` is the only supported value"; `model_context_window`, `model_auto_compact_token_limit` | <https://learn.chatgpt.com/docs/config-file/config-reference> |
| ollama-openai-compat | Ollama docs, "OpenAI compatibility" (read 2026-10-10) — `/v1/responses` since v0.13.3, stateless only | <https://docs.ollama.com/api/openai-compatibility> |
| cline-cli-ref | Cline docs, "CLI reference" (read 2026-10-10) — `--json` events (`agent_event`, `run_result`), `--id` to resume, `--compaction agentic\|basic\|off` | <https://docs.cline.bot/cline-cli/cli-reference> |
| cline-releases | Cline releases (read 2026-10-10) — CLI v3.0.70 (2026-10-08) removed options, so scripts passing them now fail | <https://github.com/cline/cline/releases> |
| kilo-cli-ref | Kilo docs, "CLI reference" (read 2026-10-10) — an OpenCode fork: `kilo run --format json --dir -m --auto`, `-s/--session` | <https://kilo.ai/docs/code-with-ai/platforms/cli-reference> |
| crush-repo | Charm, Crush repository (read 2026-10-10) — FSL-1.1-MIT licence; PowerShell and WSL | <https://github.com/charmbracelet/crush> |
| crush-hooks | Crush docs, "Hooks" (read 2026-10-10) — `PreToolUse` only; no Stop event | <https://raw.githubusercontent.com/charmbracelet/crush/main/docs/hooks/README.md> |
| aider-edit-formats | Aider docs, "Edit formats" (read 2026-10-10) — the model writes edits as text (whole, diff, udiff, architect) that Aider applies; not tool calls | <https://aider.chat/docs/more/edit-formats.html> |
| gemini-cli-repo | Google, Gemini CLI repository (read 2026-10-10) — authentication by Google login, Gemini API key or Vertex AI only | <https://github.com/google-gemini/gemini-cli> |
| continue-readme | Continue README (read 2026-10-10) — "no longer actively maintained and is read-only"; final 2.0.0 release | <https://raw.githubusercontent.com/continuedev/continue/main/README.md> |
| openhands-cli-readme | OpenHands CLI README (read 2026-10-10) — "This project is no longer actively maintained" | <https://raw.githubusercontent.com/OpenHands/OpenHands-CLI/main/README.md> |
| claude-code-headless | Claude Code docs, "Headless" (read 2026-10-10) — `-p`, `--output-format stream-json`, `--resume`, exit codes | <https://code.claude.com/docs/en/headless> |
| claude-code-hooks | Claude Code docs, "Hooks" (read 2026-10-10) — a blocking `Stop` hook "sends Claude back to keep working"; PreCompact and PostCompact | <https://code.claude.com/docs/en/hooks> |
| claude-code-llm-gateway | Claude Code docs, "LLM gateway" (read 2026-10-10) — routing Claude Code to non-Claude models through a gateway is not supported | <https://code.claude.com/docs/en/llm-gateway> |
| llama-cpp-server | llama.cpp `tools/server/README.md` on `master` (read 2026-10-10) — `llama-server` endpoints (`/v1/chat/completions`, `/v1/responses`, `/v1/messages`), `--context-shift` (default disabled), `--n-cpu-moe`, `timings`/`usage` fields, router mode (`--models-dir`, `--models-preset`, `/models/load`); re-read 2026-10-12 for the trial: preset INI (`version = 1`, `[*]` shared defaults, one `[section]` per model, keys are the flags without dashes, precedence command line > section > `[*]`), `POST /models/load` and `/models/unload` with `{"model": …}`, `autoload` per request, `GET /props?model=` in router mode, `--models-max` (default 4), `--parallel`, `-fa`, `-ctk`/`-ctv` | <https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/server/README.md> |
| llama-cpp-models-sched | llama.cpp `tools/server/server-models-sched.cpp` at `v1.1.1` (read 2026-12-17), with the v1.1.1 image's `llama-server --help` — `--models-memory-margin N` (MiB kept free per device; 0 = off): a measure child per model records its real memory; before a load the router unloads the least recently used idle model until the new one fits; busy models are never picked, the request waits; host memory is "assumed unlimited, same as --fit" | <https://github.com/ggml-org/llama.cpp/blob/v1.1.1/tools/server/server-models-sched.cpp> |
| llama-cpp-ctx-shift-test | llama.cpp `tools/server/tests/unit/test_ctx_shift.py` on `master` (read 2026-10-10) — with context shift disabled, an oversized prompt gets a non-200 reply containing "exceeds the available context size" | <https://raw.githubusercontent.com/ggml-org/llama.cpp/master/tools/server/tests/unit/test_ctx_shift.py> |
| llama-cpp-releases | llama.cpp releases (read 2026-10-10) — `b11541` (10 October) ships `llama-b11541-bin-win-vulkan-x64.zip`; re-read 2026-10-12: `b11567` (12 October) ships Windows `win-vulkan-x64`, `win-cuda-12.4-x64` and `win-cuda-13.4-x64` (plus `cudart` packs) and `win-rocm-10.0-x64`, and Linux `ubuntu-x64`, `ubuntu-vulkan-x64`, `ubuntu-cuda-12.8-x64` and `ubuntu-cuda-13.4-x64` | <https://github.com/ggml-org/llama.cpp/releases> |
| docker-iptables | Docker docs source, "Docker with iptables" and "Packet filtering and firewalls" (`docker/docs` on `main`, read 2026-11-13 as the Markdown source: docs.docker.com was not reachable from the session that read them) — `DOCKER-USER` is "a placeholder for user-defined rules that will be processed before rules in the `DOCKER-FORWARD` and `DOCKER` chains"; to match "the original IP and port in the network request, you must use the `conntrack` iptables extension" (`--ctorigdstport`); Docker and ufw are "incompatible with each other", published ports "effectively ignoring your firewall configuration". Not stated there: whether `DOCKER-USER` rules survive a Docker restart, or anything for IPv6. Used in [network-topology.md](network-topology.md) and `server/scripts/model-ports-firewall.sh` | <https://raw.githubusercontent.com/docker/docs/main/content/manuals/engine/network/firewall-iptables.md> |
| llama-swap | llama-swap repository (read 2026-10-10) — MIT, one Go binary; swaps upstream servers per model (`cmd`, `ttl`); OpenAI and Anthropic endpoints; Windows binaries | <https://github.com/mostlygeek/llama-swap> |
| unsloth-studio | Unsloth docs, "Introducing Unsloth Studio" (read 2026-10-10) — local app to run and train models: fine-tuning, chat with LLMs and GGUFs, Data Recipes, export | <https://www.unsloth.ai/docs/new> |
| unsloth-api | Unsloth docs, "How to use Unsloth as an API endpoint" (read 2026-10-10) — GGUFs served through `llama-server`; `/v1/chat/completions` and `/v1/messages` on one port; API keys; `unsloth run` passes `-c` and sampling flags | <https://unsloth.ai/docs/basics/api> |
| unsloth-readme | Unsloth README (read 2026-10-10) — Apache-2.0 core, AGPL-3.0 Studio UI; `UNSLOTH_LLAMA_CPP_BACKEND="vulkan"` at install; claims training on AMD GPUs across Windows, WSL and Linux | <https://raw.githubusercontent.com/unslothai/unsloth/main/README.md> |
| llama-cpp-docker | llama.cpp `docs/docker.md` on `master` (read 2026-10-12) — server images on `ghcr.io/ggml-org/llama.cpp`: `:server` (CPU), `:server-cuda` (CUDA 12), `:server-cuda13`, `:server-vulkan`; the CUDA image needs `--gpus all` and the nvidia-container-toolkit | <https://raw.githubusercontent.com/ggml-org/llama.cpp/master/docs/docker.md> |
| llama-cpp-cuda-dockerfile | llama.cpp `.devops/cuda.Dockerfile` on `master` (read 2026-10-12) — server stage on `nvidia/cuda:12.8.1-runtime-ubuntu24.04`; `ENTRYPOINT ["/app/llama-server"]`; `curl` installed; `HEALTHCHECK` on port 8080; `LLAMA_ARG_HOST=0.0.0.0`, `LLAMA_ARG_PORT=8080` | <https://raw.githubusercontent.com/ggml-org/llama.cpp/master/.devops/cuda.Dockerfile> |
| llama-cpp-ghcr | llama.cpp container registry `ghcr.io/ggml-org/llama.cpp` (queried 2026-10-12 through the registry API, anonymous token from `ghcr.io/token?scope=repository:ggml-org/llama.cpp:pull`) — in 2026-10 every build was tagged (`server-cuda-b11561`, `server-vulkan-b…`, `server-cuda13-b…`); `server-cuda` and `server-cuda-b11561` were both `sha256:20c6e722…`, a multi-arch index (linux/amd64, linux/arm64). Re-queried 2026-12-11: not every build is tagged any more (no `server-cuda-b12977`); the release tags are (`server-cuda-v1.1.1` = `sha256:e401af28…`, CUDA 12.8.1) | <https://ghcr.io/v2/ggml-org/llama.cpp/tags/list> |
| opencode-provider-error | opencode `packages/llm/src/provider-error.ts` at v1.18.34 (read 2026-10-12) — `isContextOverflow`: 27 message patterns (incl. `/exceeds the available context size/i`, llama.cpp's), 3 exclusions (`rate limit`, `too many requests`, `throttling error:`/`service unavailable:`), and a bodiless 400/413 fallback; `parseAPICallError` returns `type: "context_overflow"` | <https://raw.githubusercontent.com/sst/opencode/v1.18.34/packages/llm/src/provider-error.ts> |
| opencode-provider-npm | opencode `packages/opencode/src/provider/provider.ts` at v1.18.34 (read 2026-10-13) — a config-defined provider's SDK is `model.provider.npm ?? provider.npm ?? existing ?? cloudflare gateway ?? models.dev[id].npm ?? "@ai-sdk/openai-compatible"` (L1547-L1555), and that SDK gets `includeUsage` (L1806) | <https://raw.githubusercontent.com/sst/opencode/v1.18.34/packages/opencode/src/provider/provider.ts> |
| ollama-releases | Ollama releases (read 2026-10-12) — v0.40.3 (11 October) is latest; v0.40.2: "Models downloaded with earlier versions of Ollama are upgraded in the background the first time you run them" and a downgrade below 0.40 needs a re-pull; no note in 0.34.3–0.40.x on context-overflow or truncation behaviour | <https://github.com/ollama/ollama/releases> |

Where used: `llama-cpp-docker`, `llama-cpp-cuda-dockerfile`, `llama-cpp-ghcr`, `opencode-provider-error`, `opencode-provider-npm`, `ollama-releases` and the refreshed `llama-cpp-server` / `llama-cpp-releases` rows → [llamacpp-trial.md](llamacpp-trial.md) and the stack it describes (`server/docker/docker-compose.llamacpp.yml`, `tests/probe-overflow.ps1`); `swe-edit-repo` → the paper row above; `metaharness-adr127` →
independent confirmation of the whole-file-on-large-files regression documented
in [methodology-research.md](methodology-research.md); `opencode-*` → AGENTS.md / docs/reference/
Gotchas ("opencode upgrades itself…"), the addendum in
[adversarial-review-2026-09-29.md](adversarial-review-2026-09-29.md), and the
`autoupdate` comment in `opencode/global/opencode.jsonc`; `opencode-overflow`,
`opencode-compaction` and `ollama-prompt` → `docs/roadmap.md` → "Context
overflow" and `Get-ContextEvents` in `tests/test-tasks.ps1`; `ollama-claude-code`
and `ollama-openclaw` → the same section's "Is this OpenCode, or the plan?"; `hermes-*` →
`docs/roadmap.md` → "Hermes Agent: researched 2026-10-07, parked"; `qwen-code-*`, `goose-*`, `codex-*`,
`cline-*`, `kilo-*`, `crush-*`, `aider-*`, `gemini-*`, `continue-*`, `openhands-*`, `claude-code-*`,
`ollama-openai-compat`, `hermes-quickstart`, `hermes-hooks` (and `ollama-claude-code`, re-read 2026-10-10) →
`docs/roadmap.md` → "Alternatives to OpenCode: researched 2026-10-10"; `llama-cpp-*`, `llama-swap`, `unsloth-*` →
`docs/roadmap.md` → "Replacing Ollama: llama.cpp or Unsloth, researched 2026-10-10". The 2026-10-10 rows were read by three
research agents in this repo's working session, from the docs as they stood that day. Clients this young change
weekly, so re-read before acting on them
(rendered docs pages, no commit to pin: re-read before acting on them). These are read at one
commit: re-check them when opencode's major or minor version moves (Ollama's
on any upgrade).

## Lab engineering posts and technical reports

| ID | Source | URL |
|---|---|---|
| anthropic-infra-noise | "Quantifying infrastructure noise in agentic coding evals", Anthropic Engineering, 2026-02-05 (read 2026-10-21) — resource configuration alone moved Terminal-Bench 2.0 by 6 points (p < 0.01); within noise up to 3× headroom (p = 0.40); infrastructure errors 5.8% at 1×, 2.1% at 3×, 0.5% uncapped; skepticism for gaps under 3 points | <https://www.anthropic.com/engineering/infrastructure-noise> |
| anthropic-evals | "Demystifying evals for AI agents", Anthropic Engineering, 2026-01-09 (read 2026-10-21) — pass@k vs pass^k; read the transcripts; grade outcomes, not paths; isolate trials, since failures on a shared environment limit are not independent; capability vs regression evals | <https://www.anthropic.com/engineering/demystifying-evals-for-ai-agents> |
| anthropic-eval-stats | "A statistical approach to model evaluations", Anthropic, 2024-11-19 (read 2026-11-11), the summary of the paper "Adding Error Bars to Evals" — cluster standard errors on the unit sampled (they "can be over three times as large as naive standard errors"); analyse paired differences; resample within a question; size an eval by power analysis. The arXiv page it links was not reachable from the session that read it, so the paper itself is not catalogued | <https://www.anthropic.com/research/statistical-approach-to-model-evals> |
| anthropic-long-running | "Effective harnesses for long-running agents", Anthropic Engineering, 2025-11-26 (read 2026-10-21) — agents that one-shot, or "declare the job done" too early; progress file, feature list, end-to-end testing | <https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents> |
| anthropic-context | "Effective context engineering for AI agents", Anthropic Engineering, 2025-09-29 (read 2026-10-21) — context rot; compaction tuned to "maximize recall" first; tool-result clearing; note-taking; just-in-time retrieval with grep/glob | <https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents> |
| anthropic-tools | "Writing effective tools for AI agents – with agents", Anthropic Engineering, 2025-09-11 (read 2026-10-21) — truncation and pagination "with sensible default parameter values"; Claude Code caps tool responses at 25,000 tokens by default; actionable error messages | <https://www.anthropic.com/engineering/writing-tools-for-agents> |
| chroma-context-rot | "Context Rot: How Increasing Input Tokens Impacts LLM Performance", Hong, Troynikov and Huber, Chroma, 2025-07-14 (read 2026-10-21) — 18 models; reliability falls with input length even on simple tasks; distractors hurt | <https://www.trychroma.com/research/context-rot> |

Where used: `anthropic-eval-stats` → [methodology.md](methodology.md#how-many-runs-a-question-needs) only. The six read 2026-10-21 → [methodology-research.md](methodology-research.md) → "What the runs say against the research
(2026-10-21)"; `anthropic-evals` also → docs/reference/guards.md (`tests/summarize-rounds.ps1`); `anthropic-evals`,
`anthropic-infra-noise` and `anthropic-long-running` also → [roadmap.md](roadmap.md#after-the-trial) ("After the trial" items 6 and 10)
and [adversarial-review-2026-10-23.md](adversarial-review-2026-10-23.md) (all three re-read 2026-10-23). OpenAI's "Unrolling the Codex agent
loop" and "Harness engineering" (openai.com) answered 403 to the fetch tool on 2026-10-21 and are not catalogued until read.

## Statistics

| ID | Source | URL |
|---|---|---|
| wilson-interval | "Binomial proportion confidence interval", Wikipedia, section "Wilson score interval" (read 2026-11-03) — developed by E. B. Wilson (1927); asymmetric, no overshoot or zero-width intervals, safe with small samples and proportions near 0 or 1; the "rule of three" (0, 3/n) when none of n is observed | <https://en.wikipedia.org/wiki/Binomial_proportion_confidence_interval#Wilson_score_interval> |

Where used: [methodology.md](methodology.md) ("What we report", "How many runs a question needs"); `tests/summarize-rounds.ps1`
computes it (`Get-WilsonInterval`). Wilson's 1927 paper (doi 10.1080/01621459.1927.10502953) answered 403 to the fetch
tool on 2026-11-03 and is not catalogued until read. `anthropic-evals` and `anthropic-infra-noise` (above) are also cited
there.

## Thinking budgets and over-reasoning

| ID | Source | URL |
|---|---|---|
| mia-amini-overthink | "Don't Overthink, Don't Underthink: Toward Adaptive Reasoning in Agentic AI", Md Jueal Mia and M. Hadi Amini, FIU, arXiv 2608.26442, 2026-08-26 (read in full 2026-11-03) — a LangGraph agent (Qwen3.5-4B, Llama-3.1-8B, Phi-4-reasoning; 4,096-token limit) on MATH-500 and GAIA; GPT-4.1 labels over-, under- and adequate reasoning; on GAIA exhausting the limit "does not substantially improve performance" (Phi-4-reasoning 164 of 165 hits, 11.59% hit accuracy); Qwen3.5-4B hit the limit on 38% of MATH-500 (hit accuracy 73.68% against 96.13%); every under-reasoning case incorrect or incomplete; argues for adaptive controllers over fixed budgets and for metrics such as accuracy per reasoning token. Preliminary: small models, no budget ablation, averages only, model-judged labels | <https://arxiv.org/abs/2608.26442> |
| bai-agent-tokens | "How Do AI Agents Spend Your Money? Analyzing and Predicting Token Consumption in Agentic Coding Tasks", Bai, Huang, Wang, Sun, Mihalcea, Brynjolfsson, Pentland and Pei, arXiv 2604.22750, 2026-04-24, v3 2026-10-02 (abstract read 2026-11-03) — "higher token usage does not translate into higher accuracy"; "accuracy often peaks at intermediate cost and saturates at higher costs"; runs of one task differ by up to 30× in tokens | <https://arxiv.org/abs/2604.22750> |
| qwen-quickstart | Qwen docs, "Quickstart", thinking budget (read 2026-11-03) — end thinking at the budget with an early-stopping prompt, then let the model answer; tune the budget to acceptable latency and keep it "higher than 1024 for meaningful improvements across tasks"; examples use 32,768 output tokens | <https://qwen.readthedocs.io/en/stable/getting_started/quickstart.html> |
| s1-budget-forcing | "s1: Simple test-time scaling", Niklas Muennighoff et al., arXiv 2501.19393, 2025-01-31 (abstract read 2026-11-03) — budget forcing: "forcefully terminating the model's thinking process", or extending it by appending "Wait" | <https://arxiv.org/abs/2501.19393> |
| llamacpp-budget-bug | llama.cpp issue #22717 (read 2026-11-03) — from b9020 the budget message was replaced by junk, so models ran past the budget and looped (qwen3.6-35b-a3b among those affected); fixed by PR #22740, closed 2026-05-08 | <https://github.com/ggml-org/llama.cpp/issues/22717> |
| llamacpp-budget-conclusion | llama.cpp PR #21141, "common: add two-phase graceful reasoning budget termination" (read 2026-11-03, open) — `--reasoning-budget-conclusion N` would give the model N tokens to close its thinking after the message, instead of the hard cut at the budget | <https://github.com/ggml-org/llama.cpp/pull/21141> |
| qwen4-model-card | Qwen, "Qwen4-35B-A3B" model card (read 2026-12-26): `reasoning_effort` levels, preserved thinking, sampling per mode | <https://huggingface.co/Qwen/Qwen4-35B-A3B> |
| qwen4-gguf | ggml-org, "Qwen4-35B-A3B-GGUF" (read 2026-12-26): the Q4_K_M shards and MTP files | <https://huggingface.co/ggml-org/Qwen4-35B-A3B-GGUF> |
| llamacpp-v1.2.0 | llama.cpp release v1.2.0 (16 December 2026) | <https://github.com/ggml-org/llama.cpp/releases/tag/v1.2.0> |
| llamacpp-q8-attention | llama.cpp PR #33682, "CUDA: sparse flash attention decode for a q8_0 K/V cache" (merged 7 December 2026) | <https://github.com/ggml-org/llama.cpp/pull/33682> |
| llamacpp-mtp-crash | llama.cpp issue #33673, CUDA illegal memory access with draft-mtp depth >= 2 on Qwen4 (read 2026-12-26, open) | <https://github.com/ggml-org/llama.cpp/issues/33673> |
| llamacpp-qwen4-off | llama.cpp issue #33743, Qwen4 template cannot disable thinking (read 2026-12-26, open) | <https://github.com/ggml-org/llama.cpp/issues/33743> |
| llamacpp-qwen4-off-fix | llama.cpp PR #33760, disable thinking when `reasoning_effort=off` (read 2026-12-26, open) | <https://github.com/ggml-org/llama.cpp/pull/33760> |

Where used: [roadmap.md](roadmap.md) ("Why qwen3.6 fails where it does": the thinking-budget test and how to tune it);
`mia-amini-overthink` also → [methodology.md](methodology.md) ("What we report") and `tests/summarize-rounds.ps1`
(the cap split and the cost line).

## Agent harness design (vendor docs)

| ID | Source | URL |
|---|---|---|
| ms-af-harness | Microsoft Learn, Agent Framework, "Agent Harness" (C# pivot), updated 2026-11-01, marked AI-assisted (read 2026-11-04) — a harness composes a chat client, a tool-calling pipeline with per-call history and optional compaction, todos and plan/execute modes, file memory, tool approval, OpenTelemetry and optional bounded looping; an example pairs a 128k context with `MaxOutputTokens = 16_384`; default instruction "Use tools deliberately and report verified results." | <https://learn.microsoft.com/en-us/agent-framework/concepts/harness?pivots=programming-language-csharp> |
| ms-af-looping | Microsoft Learn, Agent Framework, "Agent Looping", updated 2026-10-28 (read 2026-11-04; experimental feature) — "Always bound autonomous loops. A completion condition can fail, a model can stall, and an evaluator can be probabilistic."; default 10 iterations; evaluators (marker, todos, background tasks, AI judge, delegate); the first evaluator to continue supplies feedback; `FreshContextPerIteration` restarts from the request plus a feedback log; a pending approval escapes the loop | <https://learn.microsoft.com/en-us/agent-framework/agents/looping?pivots=programming-language-csharp> |
| ms-af-compaction | Microsoft Learn, Agent Framework, "Compaction", updated 2026-11-01 (read 2026-11-04; experimental) — system messages always preserved; a tool call and its results removed as one group; trigger vs target; strategies gentlest first (tool-result collapse, summarization, sliding window, truncation backstop); harness compaction off unless the context and output limits are set | <https://learn.microsoft.com/en-us/agent-framework/agents/conversations/compaction?pivots=programming-language-csharp> |
| ms-af-tool-approval | Microsoft Learn, Agent Framework, "Using function tools with human in the loop approvals", updated 2026-11-01 (read 2026-11-04) — approval-required tools return a request instead of running; responses bind to the pending request in the same session; standing approvals persist in the session and should be reviewed when tools change; keep write approval unless the storage boundary is trusted | <https://learn.microsoft.com/en-us/agent-framework/agents/tools/tool-approval?pivots=programming-language-csharp> |
| opencode-config-compaction | OpenCode docs, "Config", `compaction` (read 2026-11-04) — `auto` (default true), `prune` ("Removes old tool outputs to save tokens", default false), `reserved` (a token buffer for compaction) | <https://opencode.ai/docs/config/> |

Where used: [methodology-research.md](methodology-research.md) → "Vetted against Microsoft Agent Framework's Harness
(2026-11-04)". Product docs, rendered pages with no version pin: re-read before acting on them.

## Model landscape (2026-10-22)

Vendor and aggregator pages: they move weekly, so re-read before acting on them.

| ID | Source | URL |
|---|---|---|
| fireworks-deepseek | "DeepSeek Models: V3.2, R1, Distills, and Production Caveats", Fireworks AI (read 2026-10-22) — R1 distills 1.5B to 70B (Qwen- and Llama-based); tool calling: R1 no, R1-0528 yes, distills "Varies; parsing issues reported" | <https://fireworks.ai/blog/deepseek-models> |
| digitalapplied-h1-2026 | "Open-Weight Models H1 2026: DeepSeek, Qwen, Llama Recap", Digital Applied (read 2026-10-22) — DeepSeek V4 Preview 2026-04-24; V4-Pro 1.6T / 49B active, V4-Flash 284B / 13B active | <https://www.digitalapplied.com/blog/open-weight-models-h1-2026-retrospective-deepseek-qwen-llama> |
| localaimaster-16gb | "Best Ollama Models for 16GB VRAM (2026)", LocalAIMaster, 2026-07-07, updated August 2026 (read 2026-10-22) — `gpt-oss:20b` first; Devstral 24B for agentic coding at short context | <https://localaimaster.com/vram/best-ollama-models-16gb-vram> |

Where used: all three → [roadmap.md](roadmap.md#after-the-trial) → "After the trial" item 9.

## Side-project tools (2026-10-22)

Project pages, read once for [fleet-side-projects.md](fleet-side-projects.md); re-read before installing anything.

| ID | Source | URL |
|---|---|---|
| comfyui | ComfyUI, GitHub README (read 2026-10-22) — NVIDIA (CUDA), AMD on Windows and Linux, Intel XPU, Apple Silicon; video models incl. Wan 2.1/2.2, LTX-Video 2, HunyuanVideo 1.5, CogVideoX, Mochi | <https://github.com/comfyanonymous/ComfyUI> |
| wan22 | Wan2.2, GitHub README (read 2026-10-22) — A14B MoE models need at least 80 GB on one GPU; TI2V-5B at least 24 GB with offload flags | <https://github.com/Wan-Video/Wan2.2> |
| sam2 | SAM 2, Meta, GitHub README (read 2026-10-22) — prompt on one frame, masks propagated through the video | <https://github.com/facebookresearch/sam2> |
| gsplat | gsplat, Nerfstudio, GitHub README (read 2026-10-22) — CUDA-accelerated Gaussian-splat rasterization | <https://github.com/nerfstudio-project/gsplat> |
| faster-whisper | faster-whisper, SYSTRAN, GitHub README (read 2026-10-22) — CTranslate2, up to 4× faster than openai/whisper; CPU int8 or CUDA; no AMD listed | <https://github.com/SYSTRAN/faster-whisper> |
| flamenco | Flamenco, Blender (read 2026-10-22) — open-source render manager, GPL 3.0, used in production by Blender Studio | <https://flamenco.blender.org/> |
| immich-ml | Immich, "Hardware-Accelerated Machine Learning" (read 2026-10-22) — CUDA, ROCm, OpenVINO, ARM NN, RKNN; smart search and facial recognition | <https://docs.immich.app/features/ml-hardware-acceleration> |

## Household assistant (2026-11-07)

Project pages and docs, read once for [household-assistant.md](household-assistant.md); re-read before installing anything. The Home Assistant pages were read from the docs' source on GitHub because home-assistant.io did not resolve from the session.

| ID | Source | URL |
|---|---|---|
| donetick | Donetick, GitHub README (read 2026-11-07) — household chores and tasks; natural-language recurrence; adaptive scheduling; assignee rotation; REST API, webhooks, Home Assistant integration; AGPL-3.0 | <https://github.com/donetick/donetick> |
| homebox | Homebox (sysadminsmedia), GitHub README (read 2026-11-07) — home inventory; document and warranty tracking; purchase and maintenance tracking | <https://github.com/sysadminsmedia/homebox> |
| grocy | Grocy, GitHub README (read 2026-11-07, re-read 2026-11-08) — groceries and household management, chores feature set, REST API ("everything you can do there is also possible via the API"); MIT; feature list deferred to grocy.info, unreachable from the session | <https://github.com/grocy/grocy> |
| open-webui | Open WebUI, GitHub README (read 2026-11-07) — self-hosted, runs offline; Ollama and OpenAI-compatible backends; custom licence requiring its branding | <https://github.com/open-webui/open-webui> |
| qwen3-vl-8b-gguf | Qwen3-VL-8B-Instruct-GGUF, Qwen (Alibaba), 2025-10-31 — official GGUF weights and vision projector; Apache-2.0; recommended vision sampling temperature 0.7, top-p 0.8, top-k 20, presence penalty 1.5 | <https://huggingface.co/Qwen/Qwen3-VL-8B-Instruct-GGUF> |
| open-webui-tools | Open WebUI docs, Tools (read 2026-11-08) — Workspace Tools run in-process and "execute arbitrary Python code on your server"; attach per model; Native function calling is the default | <https://docs.openwebui.com/features/extensibility/plugin/tools> |
| open-webui-tools-dev | Open WebUI docs, Tools development (read 2026-11-08) — `class Tools`; public methods are tools; reST `:param` docstrings and type hints form the schema | <https://docs.openwebui.com/features/extensibility/plugin/tools/development> |
| open-webui-valves | Open WebUI docs, Valves (read 2026-11-08) — per-tool settings; saved as plaintext JSON unless `ENABLE_VALVE_ENCRYPTION=true` | <https://docs.openwebui.com/features/extensibility/plugin/development/valves> |
| khoj | Khoj, GitHub README (read 2026-11-07) — self-hostable "AI second brain"; chat over own documents; scheduled automations; AGPL-3.0 | <https://github.com/khoj-ai/khoj> |
| home-llm | home-llm (acon96), GitHub README (read 2026-11-07) — Home Assistant integration plus small (<5B) device-control models; llama.cpp, Ollama, OpenAI-compatible backends | <https://github.com/acon96/home-llm> |
| ha-docs | Home Assistant docs source, GitHub (read 2026-11-07) | <https://github.com/home-assistant/home-assistant.io> |
| ha-ollama | Home Assistant, "Ollama" integration, docs source (read 2026-11-07) — since 2024.4; control of the house is experimental, needs a tool-capable model, fewer than 25 exposed entities advised | <https://github.com/home-assistant/home-assistant.io/blob/current/source/_integrations/ollama.markdown> |
| ha-mcp-server | Home Assistant, "Model Context Protocol Server", docs source (read 2026-11-07) — since 2025.2; HA's devices as tools for an outside agent; examples include OpenCode | <https://github.com/home-assistant/home-assistant.io/blob/current/source/_integrations/mcp_server.markdown> |
| ha-mcp | Home Assistant, "Model Context Protocol" (client), docs source (read 2026-11-07) — since 2025.2; Streamable HTTP then SSE; tools only | <https://github.com/home-assistant/home-assistant.io/blob/current/source/_integrations/mcp.markdown> |
| grocy-openapi | Grocy, `grocy.openapi.json` (read 2026-11-08; re-read 2026-11-19: `userentities`, `userfields`, `userobjects` are exposed entities; the `Userfield` schema) — `/calendar/ical` and its public sharing link; products with `min_stock_amount` and `shopping_location_id`; `/chores/{id}/execute` with `tracked_time`; API key in the `GROCY-API-KEY` header | <https://github.com/grocy/grocy/blob/master/grocy.openapi.json> |
| grocy-chores | Grocy, `services/ChoresService.php` (read 2026-11-08) — chore period types hourly, daily, manually, monthly, weekly, yearly, adaptive; assignment types | <https://github.com/grocy/grocy/blob/master/services/ChoresService.php> |
| grocy-chores-view | Grocy, `migrations/0185.sql` (read 2026-11-08) — the `chores_current` view: next due date per period type, using `period_interval`, `period_days`, `period_config` and `start_date`; adaptive uses the average gap | <https://github.com/grocy/grocy/blob/master/migrations/0185.sql> |
| linuxserver-grocy | linuxserver/docker-grocy, README and releases (read 2026-11-08) — image `lscr.io/linuxserver/grocy`, port 80, `/config` volume, x86-64 and arm64; newest release `v4.7.1-ls348` | <https://github.com/linuxserver/docker-grocy/releases> |
| radicale | Radicale, Kozea, GitHub README (read 2026-11-08) — CalDAV (calendars, to-do lists) and CardDAV server; stores data on the file system; GPL-3.0 | <https://github.com/Kozea/Radicale> |
| aap-well-child | American Academy of Pediatrics, HealthyChildren.org, "Well-Child Care: A Check-Up for Success", updated 2026-03-17 (read 2026-12-29) — visit ages: 3 to 5 days, 1, 2, 4, 6, 9, 12, 15, 18, 24 and 30 months, then yearly from 3 to 21 | <https://www.healthychildren.org/English/family-life/health-management/Pages/Well-Child-Care-A-Check-Up-for-Success.aspx> |
| aap-periodicity | American Academy of Pediatrics / Bright Futures, "Recommendations for Preventive Pediatric Health Care", April 2023 edition (read 2026-12-29; the AAP's page describes a 2024 edition with changes to footnotes) — the same ages, a prenatal visit for first-time parents, and the first visit "within 48 to 72 hours after discharge" | <https://downloads.aap.org/aap/pdf/periodicity_schedule.pdf> |
| grocy-userentities | Grocy, `migrations/0085.sql` (read 2026-11-19) — tables `userentities` (unique `name`, `caption`, `show_in_sidebar_menu`) and `userobjects` (`userentity_id`) | <https://github.com/grocy/grocy/blob/master/migrations/0085.sql> |
| grocy-userfields | Grocy, `services/UserfieldsService.php` (read 2026-11-19) — entity `userentity-<name>`; field types incl. `text-single-line`, `text-multi-line`; values read as every field (null when unset); an unknown field name is refused | <https://github.com/grocy/grocy/blob/master/services/UserfieldsService.php> |
| grocy-generic-api | Grocy, `controllers/Api/GenericEntityApiController.php` (read 2026-11-19) — `POST /objects/<entity>` answers `created_object_id` | <https://github.com/grocy/grocy/blob/master/controllers/Api/GenericEntityApiController.php> |
| grocy-userfield-form | Grocy, `views/userfieldform.blade.php` (read 2026-11-19) — user field and entity names match `^[a-zA-Z0-9_]*$` | <https://github.com/grocy/grocy/blob/master/views/userfieldform.blade.php> |
| ha-local-voice | Home Assistant, "Set up a fully local voice assistant", docs source (read 2026-11-07) — Whisper ~8 s on a Raspberry Pi 4, under 1 s on an Intel NUC | <https://github.com/home-assistant/home-assistant.io/blob/current/source/voice_control/voice_remote_local_assistant.markdown> |

## Homies (2026-11-19)

Read for [homies.md](homies.md).

| ID | Source | URL |
|---|---|---|
| grocy-migrations-meals | Grocy, migrations `0045.sql` (`recipes_pos`: recipe_id, product_id, amount, note), `0071.sql` (recipe `type`; Grocy's own `mealplan-day` and `mealplan-week` recipes), `0096.sql` (`meal_plan`: day, type, recipe_id, recipe_servings, note), `0249.sql` (view `recipes_pos_resolved`: need_fulfilled, missing_amount, amount_on_shopping_list, product_name), master at `146f73a` (read 2026-11-19, for [household/meals-agent.md](household/meals-agent.md)) | <https://github.com/grocy/grocy/tree/master/migrations> |
| grocy-openapi-recipes | Grocy, `grocy.openapi.json` (re-read 2026-11-19) — `/recipes/fulfillment` (`need_fulfilled`, `missing_products_count`), `/stock/shoppinglist/add-product` (`product_id`, `list_id`, `product_amount`, `note`), exposed entities `recipes`, `recipes_pos`, `recipes_pos_resolved`, `meal_plan` | <https://github.com/grocy/grocy/blob/master/grocy.openapi.json> |
| anthropic-effective-agents | Anthropic, "Building effective agents", Erik S. and Barry Zhang, 2024-12-19 (read 2026-11-19) — workflows are "LLMs and tools orchestrated through predefined code paths", agents direct their own tool use; routing "classifies an input and directs it to a specialized followup task" | <https://www.anthropic.com/engineering/building-effective-agents> |

## Engine API keys (2026-11-17)

Read for [engine-api-keys.md](engine-api-keys.md), at each project's default branch on 2026-11-17 (the files were
downloaded and searched; the GitHub pages were also loaded). The pinned llama.cpp builds are older: the runbook's
step 6 is what proves them.

| ID | Source | URL |
|---|---|---|
| llamacpp-server-http | llama.cpp, `tools/server/server-http.cpp` — with keys set, only `/health`, `/v1/health` and the web page are public; the key is read from `Authorization` (a `Bearer ` prefix is stripped) or `X-Api-Key`; anything else is 401 | <https://github.com/ggml-org/llama.cpp/blob/master/tools/server/server-http.cpp> |
| llamacpp-arg | llama.cpp, `common/arg.cpp` — `--api-key` (comma-separated, env `LLAMA_API_KEY`) and `--api-key-file` (one key per line, `#` lines skipped, env `LLAMA_ARG_API_KEY_FILE`) | <https://github.com/ggml-org/llama.cpp/blob/master/common/arg.cpp> |
| llamacpp-server-models | llama.cpp, `tools/server/server-models.cpp` — router mode removes `LLAMA_API_KEY` and `LLAMA_ARG_API_KEY_FILE` from each child's preset; the router checks the key | <https://github.com/ggml-org/llama.cpp/blob/master/tools/server/server-models.cpp> |
| openwebui-config | Open WebUI, `backend/open_webui/config.py` — `openai.api_keys` is in `DEFAULT_CONFIG`, so with persistent config on (the default) the environment seeds a new install and the database keeps the value after | <https://github.com/open-webui/open-webui/blob/main/backend/open_webui/config.py> |

## Agents in containers (2026-12-28)

Read for [agent-containers.md](agent-containers.md) on 2026-12-28.

| ID | Source | URL |
|---|---|---|
| opencode-v2-web | OpenCode docs, "Web" — `opencode serve` in Docker, sessions kept by mounting the data folder, `OPENCODE_PASSWORD`, `opencode --server <url>`, `pair --remote` through a relay | <https://opencode.ai/v2/docs/web> |
| docker-protect-access | Docker docs, "Protect the Docker daemon socket" (read 2026-12-29) — `DOCKER_HOST=ssh://user@host` and `docker context create --docker host=ssh://…` run the command line against another machine's engine | <https://docs.docker.com/engine/security/protect-access/> |
| docker-desktop-no-signin | docker/roadmap issue 515 (read 2026-12-29; open) — Docker Desktop on Windows does not start before a user signs in; only workarounds are reported | <https://github.com/docker/roadmap/issues/515> |
| docker-desktop-wsl-cve | Docker, "Docker Desktop release notes", 4.98.0 (read 2026-12-29) — CVE-2026-112917, a container on the WSL 2 backend bypassing the AF_VSOCK restriction; the fix requires WSL 3.0.3 or later | <https://docs.docker.com/desktop/release-notes/> |
| docker-resource-saver | Docker docs, "Docker Desktop's Resource Saver mode" (read 2026-12-30) — on WSL it pauses the engine after 5 idle minutes; Docker's memory use doesn't fall | <https://docs.docker.com/desktop/use-desktop/resource-saver/> |
| docker-windows-install | Docker docs, "Install Docker Desktop on Windows" (read 2026-12-30) — per-user install without administrator rights; needs virtualization on in the firmware and a current WSL | <https://docs.docker.com/desktop/setup/install/windows-install/> |
| wsl-config | Microsoft Learn, "Advanced settings configuration in WSL" (read 2026-12-30) — `.wslconfig`; by default WSL may use 50% of memory and every logical processor | <https://learn.microsoft.com/en-us/windows/wsl/wsl-config> |
| asus-virtualization | ASUS support, FAQ 1045141 (read 2026-12-30) — SVM Mode under Advanced → CPU Configuration on AMD boards | <https://www.asus.com/support/faq/1045141/> |
| bitlocker-recovery | Microsoft, "BitLocker Recovery Guide" (read 2026-12-30) — firmware changes that can start recovery, and suspending protection for a planned one | <https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2012-R2-and-2012/dn383583(v=ws.11)> |
| toms-win11-gaming | Tom's Hardware, on Microsoft's Windows 11 gaming tips (read 2026-12-30) — Memory Integrity and Virtual Machine Platform can be turned off for games; an estimated 5 to 10%, not re-tested | <https://www.tomshardware.com/news/microsoft-windows-11-gaming-boost-tips> |
| claude-code-session-hooks | Claude Code docs, "Hooks reference" (read 2026-12-29) — what a `SessionStart` hook prints is added to the session's context; managed settings in `/etc/claude-code/` can hold hooks | <https://code.claude.com/docs/en/hooks> |
| opencode-instructions | OpenCode docs, "Instructions" (read 2026-12-29) — `instructions` takes absolute paths, skips missing files, and picks up a changed local file | <https://opencode.ai/docs/instructions/> |
| github-deploy-keys | GitHub docs, "Managing deploy keys" (read 2026-12-29) — one repository per key, read-only unless write is chosen, no expiry date | <https://docs.github.com/en/authentication/connecting-to-github-with-ssh/managing-deploy-keys> |
| github-fine-grained-tokens | GitHub docs, "Managing your personal access tokens" (read 2026-12-29) — limited to chosen repositories and permissions; 30 days by default | <https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens> |
| github-rulesets-plans | GitHub docs, "About rulesets" (read 2026-12-29) — public repositories on GitHub Free; private ones need Pro, Team or Enterprise Cloud | <https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/managing-rulesets/about-rulesets> |
| claude-code-remote-control | Claude Code docs, "Remote Control" — outbound HTTPS only; needs a claude.ai sign-in, not a `setup-token` token; a stopped server's sessions return for about four hours; it exits after about 10 minutes without network | <https://code.claude.com/docs/en/remote-control> |
| claude-code-desktop-ssh | Claude Code docs, "SSH sessions" — the Desktop app runs Claude Code on another machine over ssh, installs it in `~/.claude/remote` (about 1 GB) and signs it in; a taken-over machine can act as the owner | <https://code.claude.com/docs/en/desktop-ssh> |
| claude-code-desktop-ssh-container | Claude Code docs, "Troubleshoot SSH sessions" — into a container with no published port through `ProxyCommand ssh <host> docker exec -i <container> /usr/sbin/sshd -i`; Windows needs OpenSSH 9.4 and not the Store app | <https://code.claude.com/docs/en/desktop-ssh-troubleshooting> |
| claude-code-network-config | Claude Code docs, "Enterprise network configuration" — the hosts Claude Code needs: `api.anthropic.com`, `claude.ai`, `platform.claude.com`, and `downloads.claude.ai` for native installs | <https://code.claude.com/docs/en/network-config> |
| claude-code-devcontainer | Claude Code docs, "Development containers" — a malicious project can exfiltrate what the container holds, credentials included; prefer repository-scoped tokens | <https://code.claude.com/docs/en/devcontainer> |

## Another page to cite from

If a source is new and not yet here, add a row in the matching table. If a
source has no table yet, add one — the grouping above is the current shape, not
a fixed taxonomy.