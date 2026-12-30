# Owner setup: merging and auto-merge

Repository settings only the owner can change. Contributors: see [CONTRIBUTING.md](../CONTRIBUTING.md).

`main` only moves through a pull request whose CI (`.github/workflows/checks.yml`) is green. The owner (the only account with write access, checked 2026-10-13) merges, or sets **auto-merge**. An agent sets auto-merge only when the owner asks for it on that PR.

A fork's PR runs with a read-only token and no secrets: the workflow uses `pull_request`, never `pull_request_target`, and declares `permissions: contents: read`.

| Where (GitHub web UI; names as of 2026, not re-checked against GitHub's docs) | Setting |
|---|---|
| Settings → General → Pull Requests | **Allow auto-merge** on; optionally **Automatically delete head branches** |
| Settings → Rules → Rulesets → New branch ruleset `main` | Enforcement **Active**, default branch, bypass list **empty** (in an emergency set it Disabled, then back) |
| same ruleset | **Restrict deletions**, **Block force pushes** |
| same ruleset | **Require a pull request**, **0** approvals (a lone maintainer cannot approve their own PRs; CI and the owner's merge are the gate) |
| same ruleset | **Require status checks**: `syntax (ps1, sh, python, manifest)` and `guards (Windows, pwsh 7)`. Rename a job in `checks.yml` and the ruleset in the same PR |
| Settings → Actions → General | Fork PR workflows: require approval for all outside collaborators. Workflow permissions: read contents only; leave "create and approve pull requests" off |

**Check it worked:** a new PR lists both checks as required and offers **Enable auto-merge** while they run; a direct `git push origin main` is rejected.

## A key for an agent's workspace

Lets the agent in one container push branches to one repo ([agent-containers.md](agent-containers.md) → "How work comes out"). One repo at a time, the rule first.

1. **Protect `main`.** Settings → Rules → Rulesets: edit the ruleset on the default branch, or make one. It needs **Restrict deletions**, **Block force pushes**, **Require a pull request before merging** with **0** approvals, and **Require status checks to pass**, with an empty bypass list. A private repo on GitHub Free can't have one: skip this and make the key read-only.
2. **Make the key.** Your photo → Settings → Developer settings → Personal access tokens → Fine-grained tokens → **Generate new token**. Expiration: 90 days. Repository access: **Only select repositories**, and pick this one. Permissions: **Contents**, **Read and write** (private repo: **Read-only**). Add nothing else: with **Workflows**, a pushed branch could run a workflow with more rights than the key.
3. **Hand it over.** In PowerShell on the desktop, run `agent key <project>` (`agent claude key <project>` for the Claude workspace) and paste the key there. It goes nowhere else: not in a chat, a file or an environment variable. A key that could change `main` directly is refused.

GitHub shows a key once, so paste it into both workspaces before closing the page, or make one for each. **To take it back:** delete the token on the same GitHub page. When it runs out, make a new one and repeat step 3.
