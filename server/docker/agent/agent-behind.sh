#!/bin/bash
# Fetch, then say whether this checkout is behind GitHub's default branch. A fetch changes no file and no branch of the
# agent's. It runs when a workspace starts, on `agent.sh attach` and `status`, and at the start of each Claude session
# (managed-settings.json), whose output Claude reads. OpenCode reads /state/checkout.md (opencode.jsonc, "instructions").
# No time in the text: a changed instruction makes the model read the whole conversation again.
cd "${WORK:-/work}" 2>/dev/null && [ -e .git/agent-ready ] || exit 0
timeout "${FETCH_LIMIT:-20}" git fetch -q origin 2>/dev/null && fresh=1 || fresh=
main="$(git rev-parse --abbrev-ref origin/HEAD)" && n="$(git rev-list --count HEAD..origin/HEAD)" || exit 0
[ "$n" = 1 ] && what="1 commit" || what="$n commits"
if [ "$n" -gt 0 ]; then say="This checkout is $what behind $main on GitHub. Nothing was merged into it."
else say="This checkout has everything on $main."; fi
[ -n "$fresh" ] || say="GitHub didn't answer just now. As of the last fetch: $say"
echo "$say"
note="${STATE:-/state}"; [ ! -w "$note" ] || echo "$say" > "$note/checkout.md"
