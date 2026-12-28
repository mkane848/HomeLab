# Docs

One homelab: a server and two PCs running local LLMs, driven from OpenCode (daily client) or VS Code. New here? Start with [start-here.md](start-here.md). Unfamiliar word? [glossary.md](glossary.md).

## Use it

| Doc | What it gives you |
|---|---|
| [start-here.md](start-here.md) | Cold machine to working agent, a check at each step |
| [profiles.md](profiles.md) | Which profile turns on which machines and models |
| [tool-calling.md](tool-calling.md) | Which models can edit files; the `/plan` workflow |
| [troubleshooting.md](troubleshooting.md) | Symptom → cause → fix |
| [hardware.md](hardware.md) | Machines, measured VRAM and throughput |
| [network-topology.md](network-topology.md) | LAN layout, ports, firewall, SSH |
| [engine-api-keys.md](engine-api-keys.md) | API keys on the llama-server engines: which client sends which key, the rollout, the checks |
| [costs.md](costs.md) | Hosted-seat prices against plan limits |
| [vscode.md](vscode.md) | The same fleet from VS Code |
| [model-architecture.md](model-architecture.md) | Which models run where (partly stale; see its banner) |
| [target-setup.md](target-setup.md) | The planned end state: roles and milestones |
| [server-recovery-cpu-led.md](server-recovery-cpu-led.md) | Live log of a BIOS-flash recovery |
| [agent-containers.md](agent-containers.md) | Plan: everyday coding agents in containers on the server, off the desktop, and the test that picked the server (LFCbot's runs on the server; Claude Code's is built, not installed) |
| [unattended-window.md](unattended-window.md) | A testing window with no one there: the server's script, node3's runner, the morning report |
| [CONTRIBUTING.md](../CONTRIBUTING.md), [owner-setup.md](owner-setup.md) | How to contribute; owner-only repo settings |

## History and evidence (internal)

| Doc | What it holds |
|---|---|
| [plan.md](plan.md) | The live plan: in flight, next, the owner's steps, parked |
| [roadmap.md](roadmap.md) | The dated log: past backlogs and results, with the anchors other docs cite |
| [llamacpp-trial.md](llamacpp-trial.md) | llama.cpp engine trial: runbook and results |
| [qwen4-comparison.md](qwen4-comparison.md) | Qwen4 against qwen3.6 (2026-12-26): qwen3.6 stays; settings, results and what to try if reopened |
| [main-seat-trial.md](main-seat-trial.md) | The plain-language trial that chose the main seat |
| [adversarial-review-2026-09-29.md](adversarial-review-2026-09-29.md), [adversarial-review-2026-10-23.md](adversarial-review-2026-10-23.md) | What each harness measures, what to stop claiming (the second was written by a Claude subagent) |
| [audit-2026-09-29/](audit-2026-09-29/README.md) | Working material of the 2026-09-29 benchmark audit: the independent review, mining notes, validation rig and its runs, and the conversation |
| [audit-2026-11-09.md](audit-2026-11-09.md) | The audit of 2026-11-09: what it found, what was fixed (#235 to #243), and what is still open |
| [methodology.md](methodology.md) | How models are tested and graded, and how sure each headline number is (95% intervals, runs needed per question) |
| [methodology-research.md](methodology-research.md) | Methodology and community resources (2026-09-24; superseded in places by the reviews above) |
| [methodology-caveats.md](methodology-caveats.md) | How far the numbers can be trusted, in one page; who checked what, and what is still open |
| [planner-tests-experiment.md](planner-tests-experiment.md) | Experiment 3: planner-written acceptance tests; design, every round to date, the local planner against Opus, and the audit of 2026-11-07 |
| [review-gate/README.md](review-gate/README.md) | Can a local LLM gate code review? Answer 2026-09-19: no (n=18, with a floor effect) |
| [implementation-tasks.md](implementation-tasks.md) | Live file written by `/plan`; the latest planning pass |
| [fleet-side-projects.md](fleet-side-projects.md), [hardware-planning.md](hardware-planning.md) | Planning lists; nothing scheduled |
| [household-assistant.md](household-assistant.md), [household/](household/phase1.md), [household/health-agent.md](household/health-agent.md), [household/meals-agent.md](household/meals-agent.md), [household/CHANGELOG.md](household/CHANGELOG.md) | The household assistant: the plan, the runbooks of the two phases running on the server since 2026-11-08, the Health and Meals agents' runbooks, and its own changelog |
| [homies.md](homies.md) | Homies: the household agents' pattern written up for others to try, with its rules and system requirements |
| [archive/](archive/) | Dated narrative moved out of the pages above |
| [agent-notes/](agent-notes/) | Prompts and scratch notes from AI coding agents |
| [references.md](references.md) | Every external source cited, and the citation convention |
| [../tests/results/README.md](../tests/results/README.md) | How to read the results directory |
