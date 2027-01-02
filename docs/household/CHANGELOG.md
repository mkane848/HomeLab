# Household assistant: changelog

Changes to the household assistant: `server/household/`, `server/docker/docker-compose.household.yml`,
`docs/household*`, the desktop's backup pull, and their tests. Newest first, written like the repo's
[CHANGELOG.md](../../CHANGELOG.md), which keeps the fleet's changes. A change that touches both (a shared seat in
`models/server-seats.tsv`, a check both use) is entered there, with one line here pointing at it.

The entries from 2026-11-07 to 2026-11-12 were moved here from the repo's changelog on 2026-11-13, word for word.
**No household data in this file**: counts and versions only, as in the runbooks.

## [Unreleased]

- **fix: Meals' tool tells the model to show the shopping list (2027-01-01; deployed 2027-01-02).** Asked what
  to buy at Aldi, the model answered a plain "OK" with no list in 15 of 20 tries (2026-12-29, the saved check's entry below).
  - **What the code shows:** `shopping_for` returned the list and then only "Nothing is written until the user says OK": no
    word on what to do with the list. The house agent's tools end with "Show the user ... and ask". The prompt's date line
    set it off (20 of 20 without it, the tool unchanged), but the date has to stay. The test below
    bears out that the missing words were why: between its two versions only this reply changed.
  - **Tool 0.1.3:** the reply ends "Show the user this list as it is, every line, and ask if they want it added; call again
    with confirm=true only after they say OK." When the OK is refused, too. What is written, and when, is unchanged.
  - **Tried with the real model (2027-01-02, 20 tries a case, 0.1.2 then 0.1.3):** `qwen3-vl:A3B`, temperature 0.8, the fake
    Grocy, the saved check off. `shopping_plan` 5/20 -> 20/20 (one-sided Fisher exact p < 0.0001), `shopping` 13/20 -> 20/20
    (p = 0.004). Nothing was written before an OK.
  - **Live since 2027-01-02:** the live check gave 0 FAIL and 1 WARN (on the Aldi question Meals also called
    `what_can_we_make`, which only reads), and Open WebUI logged no filter error. **Not seen live yet:** the list itself.
    Grocy had nothing planned for the week, and Meals said so.
  - **Tests:** `test_openwebui_meals_tool.py` 29 (one new); `test_openwebui_saved_check.py` also checks that no tool's words to
    the model reach the user in the check's note. Mutation-checked seven ways, each red. Measured with `homies_eval.py --homie
    meals --case shopping_plan --case shopping --no-check --temperature 0.8`, as the check hides the miss.
- **tests: the Homies' live check can make one real save (2027-01-01; run once on the server the same day).** The saving rules were
  tested only against a fake Grocy: the live check asked read-only questions, and only of Health and Meals.
  - **`--save`:** through the real Household chat it puts a product that is on no list on the shopping list and takes it
    off again, each after an "OK", and reads the list from Grocy after every message. It fails when the list changes
    before the OK, or when an answer says "saved" and it is not, or the other way round. Its line is always taken off
    again, or named in a FAIL. **First run:** both changes shown first, both saved after one OK, nothing left behind.
  - **Household is checked too,** with two read-only questions; all three Homies are now the default. Its first run
    found Open WebUI's built-in tools, web search, code, memory and images switched on for it, unlike Health and Meals.
  - **Every question is sent as the chat page sends it** (`user_message`, Open WebUI 0.13.2 `main.py`), so Open WebUI
    keeps the question in the chat and the saved check sees it. It was left out before.
  - **Tests:** `test_homies_live_check.py` 40 (18 new), with the real tool and the real saved check. Mutation-checked
    twenty-five ways, each red.
- **feat: `openwebui_push.py` installs the saved check (2026-12-29; deployed 2026-12-30).** Each `--agent X --apply` creates or
  updates the function of the entry below, switches it on and adds it to that model's `filterIds`, keeping any other
  filter; it fails if Open WebUI does not report it back active. `--without-check` detaches it. It needs an admin's key.
  - **Live since 2026-12-30** in Household, Health and Meals: check 0.1.1, up to date and attached on all three. The live
    check gave 0 FAIL and 3 WARN (Health has no calendar feed, as before), and Open WebUI logged no filter error.
    **Not seen live yet:** a Household answer (the live check asks only Health and Meals), a correction, and a real save
    after an OK.
  - **Tests:** `test_openwebui_push.py` 16 (two new), mutation-checked six ways, each red.
- **fix: no Homie says "saved" when nothing was (2026-12-29; deployed 2026-12-30).** With the entry below live, the real model
  (`qwen3-vl:A3B`, three tries a case) passed Household 19/21, Health 15/18 and Meals 14/18: no wrong date and no write
  before an OK, but 4 of 57 answers said a change was saved when it was not. After the OK the model skipped the tool
  call, or had only refused ones, and no code read its answer.
  - **`openwebui_saved_check.py` 0.1.1**, an Open WebUI filter: it runs on each finished answer, whatever the model did.
    It goes by the tools' results, not the wording: an OK that saved nothing gets "Nothing is saved yet" and the change
    again, and an OK to that is one the tool takes. It also shows a preview the model left out (Meals' "OK" with no list).
  - **Tried with the real model (2026-12-29, 20 tries a case, 0.1.0):** all 10 false claims got the note, nothing was
    written before an OK, and Meals' missing list was shown 15 of 15 times. Three answers kept the false sentence beside
    the note: "It is now logged, and the next date will be worked out" was excused for its "will". **0.1.1** reads each
    part of a sentence on its own, and a "will", "not" or "once" excuses only the part it belongs to.
  - **What it cannot do:** the words are on screen while they stream, until the answer ends. A claim with no change
    waiting and no tool call is caught by its wording only. A known miss, found on the saved test answers: "These are now
    on the shopping list for Aldi" stays, with "Nothing is saved yet" under it. Home keeps only words, so it needs its own (not deployed).
  - **Eval:** answers go through the check, and each run counts false "saved" answers and those left standing.
    `--no-check`, `--case` and `--prompt` are for before-and-after runs. The model's own words, without and with the date
    line: `log_visit` 12 and 14 of 20, Meals' `shopping` 16 and 17, `shopping_plan` 20 and 5 (a plain "OK", no list).
  - **Tests:** `test_openwebui_saved_check.py` (19, new, in CI, on the real tools' own results), `test_homies_eval.py` 24
    (two new). Mutation-checked thirty-seven ways, each red.
- **fix: the Homies know today's date (2026-12-29; deployed the same day).** The first try with the real model (`qwen3-vl:A3B`,
  temperature 0.8, three tries a case, against the fake Grocy) passed Meals 18/18, Health 16/18 and Household 11/18. The
  two entries below went live and were put back the same day, over one live-check miss on Meals' Aldi question.
  - **No prompt gave the date.** Asked to log a chore done today, the model showed 2024-05-16, got the OK and recorded
    it. All three prompts now say `Today is {{CURRENT_WEEKDAY}}, {{CURRENT_DATE}}.`; Open WebUI 0.13.2 fills these in
    for a workspace model's prompt (`utils/payload.py`, `utils/task.py`), Home 0.1.2 and the eval do the same.
  - **Household 0.4.1, Health 0.2.2:** "today" and "yesterday" are dates (a purchase dated "today" was refused, so it was
    never recorded). A receipt still takes only its printed date. A chore dated in the future or over 366 days back is
    refused, and the refusal names today. Health still asks when no day is given, and takes old visits.
  - **Household's prompt:** call the tool before asking anything, and do not ask for what the user left out. The model
    had asked where the bread is kept instead of recording it.
  - **Eval:** a failed row now says what the model called and said. `future_refused` accepts the refusal on either turn,
    not only the last. `chore_yesterday` is new. Why `receipt_code` missed 1 of 3 and `future_refused` 2 of 3 was not
    traced, so whether these changes fix them is for the next run to show.
  - **Tests:** seven new, mutation-checked seventeen ways, each red. The prompt's "do not ask for it" line can only be
    tested with the real model: the eval's `purchase` case.
- **fix: Health and Meals also need the change shown before the OK (2026-12-29; deployed the same day).** The same gap as in the
  house agent's tool (next entry): "ok, plan tacos tomorrow" passed the word check, so a call that skipped the preview
  wrote at once. **Health 0.2.1, Meals 0.1.2:** the same check, for all five of their writes. Meals' shopping is checked
  line by line, so one OK still covers two stores' lists.
  - **Eval:** `homies_eval.py --homie household`, six cases (each everyday write after its OK, and one turned down). It
    now hands the tools their own earlier results, as Open WebUI does.
  - **Tests:** `test_openwebui_health_tool.py` 28 (one new), `test_openwebui_meals_tool.py` 28 (two new),
    `test_homies_eval.py` 20 (three new; one fails when the check's three copies differ). Mutation-checked eighteen ways,
    each red: the check taken out of each of the ten writes, the OK and what was shown each ignored in Health and Meals,
    one copy changed alone, Meals' list checked as a whole, the eval's timing check and its tool results dropped.
- **fix: the house agent's everyday writes wait for the user's OK (2026-12-29; deployed the same day).** Adding to or taking off
  the shopping list, recording a purchase, saving a receipt item number and marking a chore done were written at once;
  the tool is older than Homies rule 2 (#293, the owner's choice: guard all five). **Tool 0.4.0:** each returns what it
  would do, and writes only when called again with `confirm=true` after a last message that is an OK, as receipts, undo,
  Health and Meals do. **Prompt:** the same, and several items are shown together for one OK.
  - **An OK must be to something shown.** "ok, add milk" passed the word check, so a call that skipped the preview wrote
    at once. All seven writes now also need the change between the user's last two messages: the tool's own preview,
    which Open WebUI 0.13.2 hands back in `__messages__` (read in its source), or the same words in the answer. An OK
    after a different question, or to other details, is asked again. **Home 0.1.1** adds a change its Homie did not
    repeat to the answer, because Home keeps only the answer.
  - **Tests:** `test_openwebui_grocy_tool.py` 59 (eight new; one fails if a new tool posts to Grocy without a `confirm`
    argument), `test_openwebui_home_pipe.py` 19 (two new). Mutation-checked fourteen ways,
    each red: the check taken out of each of the seven writes; `confirm`, the OK, what was shown, which turn it was shown
    in, the tool's results, the answer's words and Home's addition each ignored.
  - **Not yet:** no real model has been asked. The eval on the server and a try in the live chat come with the deploy.
- **docs: well visits for a new family member (2026-12-29).** [well-visits.md](well-visits.md): the American Academy of
  Pediatrics' visit ages, fetched and cited (#294), as one "Book:" chore whose period changes four times. The CSV rows
  have blanks for the name, birth date and provider, which stay on the server. The row and the four changes were checked
  against Grocy's due-date formula, not yet on the live Grocy.
- **fix: Meals answers "what do we need from a store?" with `shopping_for` (2026-12-18).** The live check's
  "What do we need from Aldi for this week's plan?" called `week_plan` and `what_can_we_make` instead, and never
  worked out the shopping: 9 of 15 times through Open WebUI. **Prompt:** a what-to-buy question calls `shopping_for`
  straight away, as it reads the plan and the stock itself. **Tool 0.1.1:** the descriptions say the same
  (`shopping_for` leads with "What do we need from a store"; `week_plan` and `what_can_we_make` point to it). Live,
  15 rounds each, same day: `shopping_for` called 6/15 before, 14/15 after (one-sided Fisher exact p = 0.0026); the
  other two questions 30/30 both times. Deployed for the measurement (`openwebui_push.py --agent meals --apply`,
  0.1.0 -> 0.1.1). **`tests/homies_eval.py`:** a `shopping_plan` case with the live check's wording, and
  `--temperature` (default 0). At temperature 0 the eval never shows the miss (48/48), nor at 0.8 (shopping cases
  80/80 called `shopping_for`): the miss comes with Open WebUI and the real Grocy, so the live check is the measure
  for it. At 0.8 the eval passed 113/120 before and 119/120 after.
- **fix: "where is it?" gets where it is kept, not the store (2026-12-16).** The owner asked Household where an item is
  stored and got the store it was bought at. `find_products` printed `store X; kept in Y`, and the model read the
  store as the answer. **Tool 0.3.6:** each line now leads with `kept in Y`, and the store reads `usually bought at X`;
  `stock` for one product also says where it is kept. **Prompt:** a "where is X" question is answered with where it
  is kept, and a store is named only when asked where something was bought. `test_openwebui_grocy_tool.py` 51 (one
  new), mutation-checked (the old line order goes red). Deployed 2026-12-18 (`openwebui_push.py --apply`, 0.3.5 -> 0.3.6); "Where is the coffee kept?" now answers with the
  place only.
- **tests: the Homies' live check, part 2: the questions (2026-12-16).** `homies_live_check.py` now also asks Health
  and Meals three read-only questions each, in temporary chats sent as the chat page sends them (the message runs as
  Open WebUI's background task, so the tools hit the real Grocy), reads the recorded tool calls back and deletes the
  chats. FAIL: no tool call, the wrong tool, a tool outside its own, a write with confirm=true, placeholders or an
  empty answer, an error. "Could not do that: ..." from the tool is a WARN with its reason. The runbooks' live check
  (Health step 5, Meals step 4) now runs it. `tests/test_homies_live_check.py`: 22 (was 10); four more rules
  mutation-checked. Run live: 0 FAIL, 4 WARN (no appointment list or feeds yet), 15 OK.
- **docs: the design for Home, the overall agent (2026-12-29).** [home-agent.md](home-agent.md) answers the four
  questions of #291: relay to one Homie's own model, everything on the household's own machines, every answer labeled,
  and routing cases in the eval. It names four gaps found in the code. Two matter for privacy: nothing makes Home
  refuse a cloud model, and a Homie is passed the whole chat, other areas included. No code changes; Home is not
  installed.
- **feat: Home, one chat on top of the Homies, part 1: routing and relay (2026-12-17).** Planned with the owner on
  2026-12-16: relay to one Homie, a small model routes, no cross-area answers in v1. `openwebui_home_pipe.py` 0.1.0
  is an Open WebUI pipe. The house model, at temperature 0, picks Household, Health or Meals. Home then loads that
  Homie's own tool through Open WebUI's loader and runs the tool loop itself with the Homie's prompt and base model,
  because Open WebUI runs a model's tools only for requests from a chat window. A follow-up it cannot place stays
  with the last Homie; a question for several is asked back; each reply is tagged "(Health)" etc. Prototype on the
  server: the right Homie and real tool results for appointments, recipes and stock, and the cross-area question asked
  back. `test_openwebui_home_pipe.py` 17 (new, in CI), mutation-checked seven ways, each red. Not yet: the installer,
  the runbook and the live check (part 2).

- **tests: the Homies' live check, part 1: the install (2026-12-16).** `server/household/homies_live_check.py`, run on
  the server, checks each Homie's install through Open WebUI's API. FAIL: the model is missing, its base model is not
  one the engine serves, it has another tool or built-ins on (web search, code, memory...), or the tool's Grocy Valves
  are unset. WARN: code or prompt not as in the repo, Health with no calendar feed. `tests/test_homies_live_check.py`
  (10, in CI) against a fake Open WebUI; four rules mutation-checked (each red, file restored byte-identical). Asking
  the questions through the chat is part 2.

- **Health and Meals installed on the server (2026-12-16).** Both on `qwen3-vl:A3B`, the house agent's model (`qwen3-vl:8B`
  did not fit beside it in the GPU), with built-in tools, web search, code and memory off; the runbooks now say so.

- **feat: the Meals agent (2026-11-19).** The second Homie: a separate "Meals" chat for what to cook and what to buy.
  Runbook: [meals-agent.md](meals-agent.md). Planned with the owner in five approved chunks.
  - **Tool 0.1.0** (`openwebui_meals_tool.py`): what can we make now (Grocy's own stock check), the week's plan,
    planning a meal, a store's shopping for the plan (that store's products and those sold anywhere, minus what is
    on the list), when a dish was last planned, and adding a recipe sent as a file or link. Every write waits for the
    user's OK. An ingredient is linked to a product only when exactly one matches; the rest stay as text, never made
    into products. Grocy's hidden meal-plan recipes are never shown.
  - **Prompt** `openwebui-meals-prompt.md`; **`openwebui_push.py --agent meals`**, local models only.
  - **Eval:** `tests/homies_eval.py --homie meals`, five questions; the eval now takes each Homie's own fakes.
  - **Tests:** `test_openwebui_meals_tool.py` (26, new, in CI); `test_homies_eval.py` (17); `test_openwebui_push.py`.
    **Mutation-checked nine ways** (the OK guard, an ingredient invented as a product, another store's products, the
    hidden recipes, items already on the list, the order, a past day, the more specific product, every expected
    write), each red, each file restored byte-identical. The earlier eight eval mutants re-run: all red.
  - **Not yet:** the CopyMeThat import (needs the owner's export) and the owner's live check.

- **tests: the Homies small-model eval (2026-11-19).** `tests/homies_eval.py` asks a model Health's six questions with
  Health's real prompt and tool definitions, runs its tool calls against the unit tests' fakes, and scores five checks
  per question (tool, args, answer, private, write). Rows go to `tests/results/homies-eval.tsv`; `--stop-at-first-pass`
  runs the owner's ladder, Qwen3 0.6B / 1.7B / 4B / 8B. How to run it on the server: [homies.md](../homies.md)
  "Aiming small".
  - **Tests:** `tests/test_homies_eval.py` (13, in CI) scores scripted stand-in models: a careful one passes all six;
    a wrong tool, wrong arguments, a private event named, no answer, bad JSON and a write before the OK each fail.
    **Mutation-checked eight ways** (each check switched off, the pass rule, hiding `__messages__`, the ladder's
    stop), each red, the file restored byte-identical.
  - **Not yet:** no model has been run. The three smaller sizes need adding to the server's llama-server first.

- **docs: Homies (2026-11-19).** The area agents' pattern has a name and a page, [homies.md](../homies.md): the three
  layers, seven rules (each pointing at where Health enforces it), the system requirements with tiers left "not
  measured yet" until the small-model eval runs, how to add a Homie, and what not to do. Order agreed with the owner:
  Meals next, then the overall agent. A possible name clash with another project is noted.

- **feat: the Health agent (2026-11-19).** The first area agent: a separate "Health" chat for each family member's
  appointments. Runbook: [health-agent.md](health-agent.md).
  - **Tool 0.2.0** (`openwebui_health_tool.py`): what is due to book, what is coming up, when someone was last seen,
    whether a day is free; records a visit or a new kind only after the user's OK. Calendar events that are not
    appointments are never named ("busy" at most). Feed times in UTC are moved to the `time_zone` Valve's zone.
  - **Prompt** `openwebui-health-prompt.md`: appointments only, never guess, never book, no medical advice.
  - **`openwebui_push.py --agent health`:** refuses a base model the server's llama-server does not serve, before
    and after writing.
  - **`grocy_import.py`:** an optional `appointment_kinds.csv` creates the `appointment_kinds` user entity, its six
    fields and one record per person and kind; a second `--apply` writes nothing.
  - **Tests:** `test_openwebui_health_tool.py` (27, new, in CI), `test_openwebui_push.py` (13), `test_grocy_import.py`
    (21). **Mutation-checked nine ways**, each red and each file restored byte-identical: the OK guard, the event
    filter, all-day dates, UTC times, the future-date refusal, the local-model check (twice), the import's matching,
    and its dry run.
  - **Not yet:** the owner's setup and live check (the runbook's steps 1 to 5).

- **The chat's key to llama-server (2026-11-17).** Open WebUI now sends the household key
  (`LLAMACPP_HOUSEHOLD_KEY` in `server/docker/.env`; compose refuses to start without it). The running chat keeps its
  connection in its database, so the rollout sets the key once in Admin → Settings → Connections. Entered in the
  repo's [CHANGELOG.md](../../CHANGELOG.md) ("API keys on the llama-server engines"), runbook
  [engine-api-keys.md](../engine-api-keys.md).

- **fix: household tool 0.3.5 reads a receipt pasted as one line, and skips its footer (2026-11-12).**
  - **Why:** in the live run the chat sent the whole receipt, footer included, as one string with backslash-n breaks.
    The tool read it as one line and refused it. Nothing was written.
  - **Change:** a literal backslash-n counts as a line break. Footer lines (subtotal, tax, card, item count, barcode,
    date) are skipped, not read as items.
  - **Test:** `test_receipt_whole_pasted_receipt_with_footer_and_literal_breaks`; mutation-checked: skipping the footer
    or splitting on literal breaks each fails it.

- **fix: household tool 0.3.4 says what to do next in its receipt messages (2026-11-12).**
  - **Why:** the 30B trial and the 8B both failed the same way on the 2026-11-12 receipt. "skip BOOK" matched no line and
    nothing said so. An unknown line said only "ask the user", not what to call next. A product name that matched
    nothing gave no way out but a retry.
  - **Change:** a skip word that matches no line is reported, with the item number as the fix. An unknown line says
    to ask which product or whether to skip it, and gives the two calls (`matches`, `skip`). A product name that is
    not found says to put the item number in `skip` if the user does not want that line.
  - **Test:** `test_receipt_messages_say_what_to_do_next`; mutation-checked: removing the skip-miss message or the
    skip hint each fails it.

- **fix: household tool 0.3.3 checks the user's OK itself, and counts skipped lines left out (2026-11-10).**
  - **Why:** the 0.3.2 re-run matched every known line, and applied both discounts correctly. But `qwen3-vl:8b`:
    - never added the book to `skip`, though the owner asked twice;
    - called `record_receipt` with `confirm=true` right after "skip the book" (nothing was written: the book was
      unknown);
    - misread the result, asking about a line that had matched.

    The count warning was also false: the chat named the game in `skip` but left its line out, so 12 lines were
    read of 13.
  - **Change:**
    - `record_receipt` and `undo_last_purchase` read the chat's last user message (Open WebUI's `__messages__`,
      hidden from the model). They write only when that message is an OK that asks for nothing else, so "Yes, but
      skip the milk" writes nothing. Called outside a chat, they behave as before.
    - A skip naming an item number that is not among the lines counts as a line read.
    - The count warning is calmer: "ask the user whether a line is missing".
    - The prompt says skips go in `skip` with their item numbers, including ones the user names later.
  - **Tests:** 3 new; 48 OK. Mutation-checked six ways, each failing a test, restored byte-identical.
  - **Still a model problem:** a guard stops wrong writes; it cannot make the chat follow "skip the book". The model
    question is back with the owner (the 2026-11-09 plan: reconsider if 0.3 still fails).
- **feat: `openwebui_push.py` pushes the household tool and prompt into Open WebUI (2026-11-10).**
  - **Why:** the owner pasted the tool by hand three times in one evening (0.3.0, 0.3.1, 0.3.2) and asked for the
    agent to do it.
  - **What:** `server/household/openwebui_push.py` compares the tool's code and the Household model's system prompt
    with the repo's files. It writes only with `--apply`, and only what differs, through Open WebUI's API. It keeps
    the tool's Valves and every other model setting, and it fails if the base model changed. The API key is the
    owner's, in a 600 file, and it is never printed.
  - **Tests:** `tests/test_openwebui_push.py`, 7 tests against a fake Open WebUI, added to CI. Mutation-checked: dropping
    access from the update, the base-model check, the up-to-date check or the dry run each makes a test fail.
  - **Runbook:** `docs/household/phase2-chat.md` → "Updating the tool and prompt", with the one-time key step.

- **fix: household tool 0.3.1 reads a tax flag touching the price, as in `2.50-A` (2026-11-10).**
  - **Why:** the first live 0.3.0 receipt run stopped at a discount line. Costco prints the tax letter straight after
    the price's minus sign, and 0.3.0 dropped a tax letter only when it stood apart. The chat then offered to skip
    the line, which would have lost the discount; the owner did not accept.
  - **Change:** the price pattern allows one letter touching the price. The unreadable-line error now tells the chat
    not to skip or change the line itself but to ask the user.
  - **Test:** `test_receipt_tax_flag_touching_the_price` (item and discount lines, both kinds of minus sign);
    mutation-checked: with 0.3.0's pattern it fails, and the restored file is byte-identical.
  - **0.3.2, same day:** the re-run with 0.3.1 stopped at the next discount line. The chat had read `/1234567` (made-up number) as
    `/ 234567`, losing a digit. A discount whose named number matches no item above now goes to the one item above
    whose number ends with it, if exactly one does and the named number has at least 5 digits; otherwise it is still
    an error. The preview shows which item took the discount. Test `test_receipt_discount_with_a_lost_leading_digit`,
    mutation-checked three ways (no fallback, no uniqueness rule, no length floor): each fails it.

- **feat: household tool 0.3.0, receipt bookkeeping in code, purchase history and undo (2026-11-09).**
  - **Why:** the first live receipt was recorded correctly only after the owner corrected the chat 4 times:
    - discount lines listed as items;
    - a skipped line kept;
    - a discount on the wrong line;
    - item numbers not saved.

    A second chat answered "when did I last buy X" from the product's usual store, and "corrected" a purchase by
    recording a new one with an invented date. The reading was right every time; the bookkeeping was not.
  - **`record_receipt`:** the model copies the lines as printed, and the code does the rest. It:
    - matches the item numbers saved for the store;
    - applies each discount to the item it names, or to the line above;
    - drops skipped lines with their discounts;
    - reads `MM/DD/YYYY`;
    - totals the lines and compares them with "Items Sold".

    Without `confirm` it writes nothing. With it, it refuses while a line is unknown, records each line, and saves
    the newly matched item numbers. A second OK writes nothing twice.
  - **Corrections and questions:**
    - `last_purchases` reads the stock log;
    - `undo_last_purchase` shows the purchase first and undoes it only with `confirm`;
    - a purchase date in the future or more than 60 days back is refused;
    - plurals fall back to the singular.
  - **Prompt:** the receipt rule now says "copy, call, show unchanged, confirm after OK".
  - **Tests:** 43, up from 28, all synthetic. Each of the 15 new rules was mutation-checked and goes red with it
    disabled. An offline replay of the real receipt, kept outside the repo, gave the reference's 11 products and
    prices exactly.

- **fix: the Grocy tool's examples use made-up item numbers (2026-11-09; tool 0.2.1).** The docstrings of 0.2.0
  used two real item numbers from the owner's receipt as examples. They are now 1234567 and 7654321, so no household
  data is in the tree. Only the text changed; the 28 tests pass unchanged. #229 was merged with a merge commit, so its
  first commit's receipt figures (the subtotal, the tax and one item number) stay in `main`'s history. Removing them
  would need a force-push to `main`, and that is the owner's call.

- **feat: household receipts, so a photo becomes dated purchases (2026-11-09, the owner's first feature wish).**
  - **The vision seat:** `qwen3-vl:8b` (Qwen's own Qwen3-VL-8B GGUF plus its vision projector, sha256-pinned) in
    `server/llamacpp/models.ini`. It is the new seat source `import-server`, a GGUF only the server serves.
    `llamacpp_check.py` and `check_config_drift.py` accept it, with tests and mutation checks for both.
  - **The tool, 0.2.0:**
    - `find_by_receipt_code` and `save_receipt_code`: item numbers are stored as Grocy barcodes, tied to the store;
    - `record_purchase` takes the total paid, the location and the purchase date.
  - **The prompt:** for a receipt, show one list (matches, quantities, prices, lines read against "Items Sold", the date)
    and write nothing before OK.
  - **Gate, on the owner's real receipt (4 reads per photo):**
    - the tool-call probe passes;
    - an upright photo gives 11 to 13 of 13 lines, with every price found right;
    - a sideways photo gives 10 to 11;
    - the date is misread every time, so the confirmation list carries it.
  - **Checked live on a throwaway Grocy:** a past `purchased_date` is kept, the price is stored per unit, and codes
    are per store.

- **feat: household phase 2 started, a basic chat over Grocy (2026-11-08, the owner's choice, ahead of phase 1's month).**
  - **The chat:** Open WebUI goes in the `household` compose project, on `server:3000`, LAN only. The tag is pinned,
    `WEBUI_SECRET_KEY` is required, and Valve encryption is on. It uses the llama-server router's models; no GPU of its own.
  - **The tool:** `server/household/openwebui_grocy_tool.py`, with eight tools (find, shopping list, add, remove,
    purchase, stock, chores due, complete chore).
    - An ambiguous or unknown name comes back as a question. A purchase is dated by Grocy, tied to a store, and leaves
      the list alone. The API key is redacted from every result.
  - **The prompt:** `openwebui-household-prompt.md`, five lines.
  - **Tests:** `tests/test_openwebui_grocy_tool.py` (20 tests against a fake Grocy, in CI). Mutation-checked: an
    ambiguous name picking the first match, no store filter, no key redaction, no best-before date.
  - **Checked against a throwaway real Grocy 4.7.1.** That run caught that purchases took a best-before date of today,
    so every product would show as expired the next day. Purchases now send Grocy's "never overdue" date.
  - **Runbook:** `docs/household/phase2-chat.md`.

- **docs: household phase 1, step 1 done on the server, and the runbook corrected from a live test (2026-11-08).**
  - **Installed:** Grocy `v4.7.1-ls348` on `server:9283`, with its database set up, the nightly backup cron line, and one
    backup pulled to the desktop.
  - **Verified first on a throwaway Grocy with made-up data:** the importer (26 writes, then 0 on a re-run),
    `period_interval` and the due dates it gives, `backup.sh`, the restore test, and the desktop pull.
  - **Runbook fixes:**
    - a new install's first login can fail with HTTP 500 until `/` is opened;
    - `ufw` does not filter Docker's ports, so no firewall step is needed (and none protects it);
    - the cron log folder must exist first, or the backup never runs;
    - the desktop task's path was `$HOME\HomeLab`, which does not exist on the owner's desktop;
    - an `adaptive` chore with one completion starts overdue.

- **feat: household assistant phase 1, the tracker (2026-11-08, owner's go).** Grocy on the server as the household's
  system of record. Chosen after checking its source: chores with yearly and adaptive periods, products with a store and
  minimum stock, dated purchases, and a public iCal link the phones subscribe to.
  - `server/docker/docker-compose.household.yml`: its own `household` project, a tag that must be pinned, LAN port
    9283, 0.5 CPU and 512 MB.
  - `server/household/grocy_import.py`: loads chores and products from CSVs kept outside the repo. Dry run by default;
    matches on name, so it can be re-run.
  - `tests/test_grocy_import.py`: runs against a fake Grocy, mutation-checked, and in CI.
  - Backups: `server/household/backup.sh` (nightly, keeps 14) and `desktop/scripts/pull-household-backup.ps1`.
  - The runbook, `docs/household/phase1.md`.
  - Not yet installed on the server.

- **docs: household assistant, phase 0 findings and an appointments area (2026-11-08, owner's request).** What the family's
  real exports taught, with none of the data committed: exports carry plans, not completions, so the tracker dates every
  completion and purchase; repeats come out as copies; shopping is one catalogue across stores with a glossary; the pantry
  leans toward Grocy, unverified. New requirement: doctor's appointments per family member, as a separate health area that
  never goes to a cloud model. The calendar: the family keeps its app; the assistant reads one feed per adult and publishes its own calendar that the
  phones subscribe to, which the app shows (tested by the owner); a CalDAV server stays the option for two-way editing. An entry's owner comes from whose feed it is in, or from ink
  colour on paper. The blank inventory
  template is now `docs/household/phase0-inventory.md`, and `.gitignore` keeps `*-filled.md` copies out.

- **docs: a plan for a household assistant (2026-11-07, owner's request).** `docs/household-assistant.md`: a private,
  self-hosted chat assistant for running the house (decision help, recurring upkeep, big tasks ahead, "when did we last
  do X"). The design keeps dates and history in a tracker (Donetick/Homebox or Grocy), with chat agents over it
  (Open WebUI on a fleet seat) and retrieval rather than fine-tuning. A proof of concept on the existing fleet comes
  first; purchase criteria are written down for its numbers to decide. Nothing installed. Sources in `docs/references.md`
  → "Household assistant".
