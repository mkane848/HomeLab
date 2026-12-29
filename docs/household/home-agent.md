# Household assistant: Home, one chat on top of the Homies (design)

**Home** is the overall agent of [homies.md](../homies.md): one chat for the household, where each question goes to the
Homie it belongs to (Household, Health or Meals). This page is the design for issue #291. It records what is decided,
what the code already does, and what to add before anyone uses it. Written 2026-12-29; **no code changes with it**.

**Where it stands:** routing and relaying are built and tested in the repo
([`openwebui_home_pipe.py`](../../server/household/openwebui_home_pipe.py), #303, 2026-12-18) and were tried once on
the server. Home is not installed for the household. It waits for Health and Meals to run properly (#289, #290).

## The four questions of #291

| Question | Answer | State |
|---|---|---|
| How does it hand off? | It relays the question to **one** Homie, which answers with its own prompt, its own tool and its own model | Decided (owner, 2026-12-16 and 2026-12-29); built |
| What about private areas? | **Everything runs on the household's own machines:** the model that picks, and all three Homies' models | Decided (owner, 2026-12-29); not enforced yet, see gap 1 |
| What if it picks wrong? | Every answer starts with who gave it, "(Meals)". Say "ask Health" to redirect. Nothing can be saved by mistake, because a write needs an OK to a change that was shown | The label is built; naming a Homie is gap 3 |
| How is it tested? | Routing cases in `tests/homies_eval.py`, scored on which Homie was picked | Proposed below, gap 4 |

**Not in the first version:** one answer that joins two areas ("can we cook on the evening of the dentist?"). Home asks
which Homie to use instead (owner, 2026-12-16).

## How a question travels

1. The user writes in the Home chat.
2. The house model, at temperature 0, gets **only the last message** and the name of the Homie that answered before it.
   It replies `household`, `health`, `meals`, `several: ...` or `unsure`.
3. For `several`, Home asks which one. For `unsure`, it stays with the Homie that answered last, or asks in a new chat.
4. Home loads that Homie's own tool, with its own settings, and runs the question on that Homie's model with that
   Homie's prompt. It never offers a second Homie's tool.
5. The answer goes back with its label. A change the Homie's tool showed is always in it, so the user's next "ok" is to
   something they saw.

**What it costs:** one more model call for each question. All three Homies and the picking use the same loaded model
today (`qwen3-vl:A3B`), so nothing has to be swapped in the GPU. The added seconds are **not measured yet**.

## Four gaps to close first

Each was found by reading the code on 2026-12-29.

1. **Nothing makes Home refuse a cloud model.** The installer checks that Health and Meals run on a model the server
   itself serves, but not Household (`AGENTS` in
   [`openwebui_push.py`](../../server/household/openwebui_push.py)). Home picks with Household's model unless told
   otherwise, so a question about an appointment is read by whatever Household runs on.
   **Proposed:** `--agent home` refuses to install unless the picking model and all three Homies' models are served
   locally, checked before and after writing, as Health's is. Home checks again when it runs, and says which model is
   wrong instead of answering.
2. **A Homie sees the whole chat.** Home takes its labels off and passes every earlier message on, so an appointment
   Health spoke about reaches Meals' model a few questions later. That goes against rule 4 of
   [homies.md](../homies.md): each Homie sees only its own area.
   **Proposed:** pass a Homie only its own earlier answers and the messages they replied to, plus the new question.
   When Home asked "which should I ask?", the question before it goes along, or the Homie would see only "Health".
3. **Naming a Homie is not a rule.** "Ask Health" is left to the model.
   **Proposed:** code handles it before the model is asked. A message that starts by naming a Homie goes there, and
   "ask Health" alone sends the last question again to Health.
4. **No routing cases in the eval.** The unit tests use a scripted model.
   **Proposed:** `homies_eval.py --homie home`, below.

## The routing test

One row for each case: the chat so far, the message, and the Homie that must be picked. It passes when every case is
right in **five runs out of five**, because a wrong pick is a wrong answer. Cases, at least three of each:

| Kind | Example | Expected |
|---|---|---|
| Plain, one area | "Are we out of rice?" | household |
| | "When was Alex last at the dentist?" | health |
| | "What can we make tonight?" | meals |
| Close calls | "What do we need from the store for this week's plan?" | meals |
| | "Add rice to the shopping list" | household |
| Follow-ups | "And the other one?" after a Health answer | health |
| | "ok" after Meals showed a change | meals |
| Change of subject | "What's for dinner?" after a Health answer | meals |
| Two areas | "Is Friday free, and what are we eating?" | asks which |
| Neither | "What's the capital of France?" in a new chat | asks which |

Names are made up, as in the other evals. A failing case is fixed in the prompt or in code first, before trying a
bigger model.

## Order of work

1. **Finish #289 and #290**, so there are real Homies to route to.
2. **Gaps 2 and 3**, in `openwebui_home_pipe.py`, each with a test that fails without it.
3. **Gap 4**, then run it on the server and record the result and the seconds in [homies.md](../homies.md).
4. **Gap 1:** `openwebui_push.py --agent home`, a runbook, and Home in `homies_live_check.py`. This comes last because
   it puts Home in the household's hands.

Each step is a PR of its own, under about 400 lines.

## Left for the owner

- **Who sees Home?** Proposed: both adults, as with Health.
- **Do the three separate chats stay?** Proposed: yes, because they are the way to ask one Homie directly.
