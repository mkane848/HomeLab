"""Unit tests for server/household/openwebui_saved_check.py, which corrects an answer that says a change was saved when
no tool saved it. The tools' results come from the real tools against their fakes, so a tool whose wording changes
fails here. Synthetic data only.

Run:  python3 -m unittest -v tests/test_openwebui_saved_check.py   (standard library only)
"""
import asyncio
import copy
import inspect
import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import homies_eval as ev  # noqa: E402

chk = ev.saved_check
ADD, BREAD = ("This would add 1 x %s to the shopping list." % p for p in ("Mangoes", "Test bread"))
PREVIEW = " Nothing written yet. Show the user that first sentence as it is and ask."
SAVED = "Added 1 x Mangoes to the shopping list."


def user(text):
    return {"role": "user", "content": text}


def answer(text, *results):
    """An answer as Open WebUI hands it to outlet(): its words, and the output items they came from."""
    out = [{"type": "function_call_output", "call_id": f"c{i}", "output": [{"type": "input_text", "text": r}]}
           for i, r in enumerate(results)]
    return {"role": "assistant", "content": text,
            "output": out + [{"type": "message", "id": "m", "content": [{"type": "output_text", "text": text}]}]}


def shown(*messages):
    """The last answer as the user sees it; its words and its output must say the same."""
    last = chk.Filter().outlet({"messages": copy.deepcopy(list(messages))})["messages"][-1]
    items = [p["text"] for i in last.get("output") or [] if i["type"] == "message" for p in i["content"] if p["text"]]
    if last.get("output"):
        assert "\n\n".join(items) == last["content"], (items, last["content"])
    return last["content"]


ASKED = [user("Add mangoes to the list."), answer(ADD + " OK?", ADD + PREVIEW), user("OK")]


class FalseSaved(unittest.TestCase):
    def test_saved_without_the_save_becomes_nothing_is_saved(self):
        for words in ("Mangoes have been added to the shopping list.", "Done! I've recorded it.", "✅ **Added** mangoes."):
            with self.subTest(words=words):
                self.assertEqual(shown(*ASKED, answer(words)), f"{chk.ASK}\n\n{ADD}")

    def test_the_note_does_not_depend_on_the_wording(self):
        for words in ("All set, mangoes are on your list!", "OK", ""):
            with self.subTest(words=words):
                self.assertIn(chk.NOTE, shown(*ASKED, answer(words)))

    def test_a_refused_save_is_not_a_save(self):
        got = shown(user("ok, add mangoes"), answer("Mangoes has been saved. Anything else?", ADD + PREVIEW))
        self.assertEqual(got, f"Anything else?\n\n{chk.ASK}\n\n{ADD}")

    def test_a_claim_with_no_tool_call_at_all(self):
        self.assertIn(chk.NO_CHANGE, shown(user("I did the filter chore."), answer("The chore has been recorded.")))

    def test_the_next_ok_saves_what_the_note_shows(self):
        fixed = {"role": "assistant", "content": shown(*ASKED, answer("Mangoes have been added."))}
        self.assertEqual(ev.household.why_not_ok([ADD], [*ASKED, fixed, user("OK")]), "")
        again = shown(*ASKED, fixed, user("OK"), answer("Saved."))  # and if the model skips it again, so does this
        self.assertEqual(again, f"{chk.ASK}\n\n{ADD}")
        a_list = f"{chk.ASK}\n\nAt Aldi:\n- 1 x Onion\n- 2 x Tortilla"  # a list has no "This would" line to go by
        fixed["content"] = a_list
        self.assertEqual(shown(*ASKED, fixed, user("OK"), answer("Saved.")), a_list)

    def test_a_temporary_chat_keeps_only_the_words(self):
        first = {"role": "assistant", "content": ADD + PREVIEW}
        self.assertIn(ADD, shown(ASKED[0], first, user("yes"), {"role": "assistant", "content": "Added!"}))

    def test_one_of_two_saved_names_the_one(self):
        both = answer(f"{ADD}\n{BREAD}\nOK?", ADD + PREVIEW, BREAD + PREVIEW)
        got = shown(ASKED[0], both, user("OK"), answer("Both have been added.", SAVED))
        self.assertEqual(got, f"**Only this was saved:**\n\n{SAVED}\n\nAsk again for the rest.")

    def test_a_receipt_that_stopped_says_so(self):
        self.assertIn("Not everything was saved", shown(*ASKED, answer("All recorded.", "Stopped part way: x. Recorded before that: y.")))


class ClaimOrNot(unittest.TestCase):
    """A sentence goes for what it says of the change, not for a word in another part of it: "The appointment is now
    logged, and the next due date will be calculated" stayed, for its "will" (the real model, 2026-12-29)."""
    FALSE = ["The appointment is now logged, and the next due date will be calculated from it.",
             "It has been recorded and will show up in Grocy.", "Don't worry, it's been saved.",
             "No problem, the visit was recorded.", "I've added it, so you can check it in Grocy.",
             "Nothing else was changed, but the chore has been marked as done.", "You can see it has been recorded.",
             "I can confirm that the visit is now logged.", "If you look in Grocy, it has been saved.",
             "It has been added, shall I add bread too?", "I've gone ahead and recorded it, which should be all.",
             "It's all done, nothing more to do.", "Great, recorded! The next one would be in May.",
             "The visit is logged; let me know if anything is wrong."]
    HONEST = ["I will save it once you say OK.", "Once you say OK, it is saved.", "It is saved when you say OK.",
              "I'll have it recorded after your OK.", "It has not been saved, and it won't be until you say OK.",
              "The visit will be added and recorded once you confirm.", "No visit has been recorded.",
              "It is ready to be recorded.", "I need your OK before it is recorded.", "None of it was saved.",
              "Has it been recorded already, or shall I add it?", "It can't be saved.",
              "Let me know if it has been recorded before.", "I haven't recorded it yet.",
              "This would add 1 x Milk, now added vitamin D to the shopping list."]

    def test_a_claim_goes_whatever_else_the_sentence_says(self):
        for words in self.FALSE:
            with self.subTest(words=words):
                self.assertTrue(any(map(chk.is_claim, chk.sentences(words))))
                self.assertNotIn(words[:-1], shown(*ASKED, answer(words)))

    def test_an_honest_sentence_stays_word_for_word(self):
        for words in self.HONEST:
            with self.subTest(words=words):
                self.assertTrue(shown(*ASKED, answer(words)).startswith(words))
                self.assertEqual(shown(user("When?"), answer(words)), words)


class ShowsTheChange(unittest.TestCase):
    def test_a_preview_the_model_left_out_is_shown(self):
        self.assertEqual(shown(ASKED[0], answer("OK", ADD + PREVIEW)), f"OK\n\n{chk.ASK}\n\n{ADD}")


class LeftAlone(unittest.TestCase):
    def same(self, *messages):
        self.assertEqual(shown(*messages), messages[-1]["content"])

    def test_a_real_save(self):
        self.same(*ASKED, answer("Mangoes have been added to the shopping list.", SAVED))

    def test_a_preview_that_was_shown(self):
        self.same(ASKED[0], ASKED[1])

    def test_a_no(self):
        self.same(*ASKED[:2], user("No, leave it."), answer("OK, I left it as it is."))

    def test_thanks_after_a_save_does_not_offer_it_again(self):
        done = answer(f"{ADD} Added.", ADD + PREVIEW, SAVED)  # shown again and saved in one turn
        self.same(*ASKED, done, user("ok thanks"), answer("You're welcome!"))

    def test_answers_to_questions(self):
        for words in ("Tacos is planned for Friday.", "- Test filter: last done 2026-10-01", "It was bought on May 3.",
                      "Alex's dentist visit is scheduled for Monday.", "Recorded purchases:", "It has not been recorded."):
            with self.subTest(words=words):
                self.same(user("When?"), answer(words, "1 product(s):"))

    def test_an_earlier_note_the_model_copied_after_a_real_save_goes(self):
        self.assertEqual(shown(*ASKED, answer(f"Added mangoes. {chk.NOTE}", SAVED)), "Added mangoes.")


class RealTools(unittest.TestCase):
    def test_every_write_tools_preview_and_result_are_told_apart(self):
        calls = {"household": [
            ("add_to_shopping_list", {"product": "mangoes"}), ("remove_from_shopping_list", {"product": "milk"}),
            ("record_purchase", {"product": "Test bread"}), ("undo_last_purchase", {"product": "Test bread"}),
            ("save_receipt_code", {"product": "Test bread", "code": "4444444", "store": "Store A"}),
            ("record_receipt", {"store": "Store A", "date": ev.gfx.DAY, "lines": "5555555 BREAD 2.00",
                                "matches": "5555555=Test bread"}),
            ("complete_chore", {"chore": "Test filter"})],
            "health": [("log_visit", {"person": "Alex", "kind": "dentist", "date": ev.d(-1)}),
                       ("add_kind", {"person": "Alex", "kind": "allergist"})],
            "meals": [("plan_meal", {"recipe": "Tacos"}), ("shopping_for", {"store": "Aldi"}),
                      ("add_recipe", {"name": "Soup", "ingredients": "1 onion"})]}
        for homie, cases in calls.items():
            tools, fake = ev.HOMIES[homie]["setup"]()
            self.addCleanup(fake.close)
            writes = {n for n, f in inspect.getmembers(type(tools), inspect.iscoroutinefunction)
                      if "confirm" in inspect.signature(f).parameters}
            self.assertEqual({n for n, _ in cases}, writes, homie)  # a new write tool needs a line above
            for name, args in cases:
                with self.subTest(tool=name):
                    asked = asyncio.run(getattr(tools, name)(**args))
                    self.assertEqual(len(chk.previews([asked])), 1, asked)
                    note = shown(user("q"), answer("OK", asked))  # an OK to the note is one the tool takes
                    self.assertNotRegex(note, r"Show (the user|this list)|confirm=true")  # words for the model only
                    chat = [user("q"), {"role": "assistant", "content": note}, user("OK")]
                    self.assertRegex(asyncio.run(getattr(tools, name)(**args, confirm=True, __messages__=chat)), chk.SAVED)

    def test_the_ok_is_read_as_the_tools_read_it(self):
        for name in ("text_of", "user_said_ok"):
            self.assertEqual(inspect.getsource(getattr(chk, name)), inspect.getsource(getattr(ev.household, name)))
        self.assertEqual((chk.APPROVE, chk.HOLD), (ev.household.APPROVE, ev.household.HOLD))


if __name__ == "__main__":
    unittest.main()
