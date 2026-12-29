"""
title: Homies saved check
author: HomeLab
version: 0.1.1
description: Reads each Homie's finished answer and corrects it when it says something was saved and no tool saved it.
"""
# Rule 2 of docs/homies.md. An Open WebUI Filter, attached to the Household, Health and Meals models by
# openwebui_push.py. The model can answer an OK with "it has been recorded" without calling the tool (2026-12-29), and
# then no tool runs that could object. Open WebUI hands every finished answer to outlet(), with what the tools returned,
# so this decides from the tools' results. The wording only picks which sentences go; the note does not depend on it.
#
# The words are on screen while they stream; the corrected answer replaces them when it ends, in the page and the chat.
import re

SAVED = re.compile(r"(Added|Took|Recorded|Undid|Saved|Planned)\b")  # how every write tool's result starts, once written
PREVIEW_END = re.compile(r"\s*(Ready to add (it|these to the shopping list)\. )?\bNothing (is )?written\b")
PREVIEW_LINE = re.compile(r"\b(?:This would|Ready to) .+\.")
NOTE = "**Nothing is saved yet.**"
ASK = NOTE + " Say OK to save this:"
NO_CHANGE = "**Nothing was saved or changed just now.**"
# A sentence that says it is done: read loosely when a change is waiting, else only in words that a look-up ("it was last
# done in May", "tacos is planned for Friday") does not use. Each part of a sentence is read on its own: "it is logged,
# and the next date will be worked out" is a claim (2026-12-29).
VERB = r"(?:saved|recorded|logged|added|removed|taken off|planned|scheduled|marked|updated|undone|done)\b"
OPENER = re.compile(r"\W*(?:(?:ok|okay|great|perfect|sure|alright|yes|thanks|got it|all set)\W+)*", re.I)
HELPER = r"\b(?:i|i.ve|have|has|is|are|was|were|now|been|successfully|(?:it|that|all|everything).s)\b"
CLAIM = re.compile(rf"^(?:{VERB}|took\b)|{HELPER}(?:(?!{HELPER}).){{0,60}}?\b{VERB}", re.I | re.S)
PLAIN_CLAIM = re.compile(r"^(?:saved|recorded|logged|added|removed|done)\b(?!.*:\s*$)"
                         rf"|\b(?:i|i.ve|i have|been|(?:is|are) now|successfully) (?:now |successfully |gone ahead and )?{VERB}"
                         r"|\b(?:was|were) (?:saved|recorded|logged|added|removed)\b", re.I)
PART = re.compile(r"[,;]\s|\s[-\u2013\u2014]\s|\u2014|\b(?:but|so|because|since|which|that)\b"
                  rf"|\band\b(?!\s+(?:\w+ly )?{VERB})", re.I)
SUBJECT = re.compile(r"(?<!of )\b(?:i|it|this|they|we|you|the|your)\b", re.I)
NOT_DONE = re.compile(r"\b(?:no|not|none|nothing|never|\w+n['\u2019]t|to be|will|would|should|could|may|might|can|cannot"
                      r"|must)\b|['\u2019]ll\b", re.I)  # between the claim's subject and its verb
IF = re.compile(r"\b(?:once|until|unless|if|when|before|after|as soon as)\b", re.I)
IS_NOW = re.compile(r"\b(?:is|are|it.s)\b(?!.*\b(?:now|been|successfully)\b)", re.I)  # "is saved", which an "if" can put off
QUESTION = re.compile(r"\W*(?:has|have|is|are|was|were|did|do|does)\b.*\?\W*$", re.I | re.S)

# Copied from the Homies' tools (each is pasted into Open WebUI on its own); a test keeps the copies the same.
APPROVE = re.compile(r"\b(ok|okay|yes|yep|yeah|confirm|confirmed|approve|approved|go ahead|looks good|sounds good"
                     r"|correct|record it|record them|do it)\b", re.I)
HOLD = re.compile(r"\b(no|not|don'?t|wait|skip|wrong|change|instead|but|missing|except|stop)\b", re.I)


def text_of(message):
    c = message.get("content") or ""
    return " ".join(p.get("text", "") for p in c if isinstance(p, dict)) if isinstance(c, list) else c


def user_said_ok(messages):
    """True when the last user message approves and asks for nothing else. None means no chat (called directly)."""
    if messages is None:
        return True
    text = next((text_of(m) for m in reversed(messages) if isinstance(m, dict) and m.get("role") == "user"), "")
    return bool(APPROVE.search(text)) and not HOLD.search(text)


def flat(text):
    return " ".join(re.sub(r"[*_`]", "", text).lower().split())


def results_of(messages):
    """What the tools returned: from an answer's recorded output, or from "tool" messages."""
    out = []
    for m in messages:
        if m.get("role") == "tool":
            out.append(text_of(m).strip())
        for item in m.get("output") or []:
            if item.get("type") == "function_call_output":
                parts = item.get("output")
                out.append((text_of({"content": parts}) if isinstance(parts, list) else str(parts or "")).strip())
    return out


def previews(results):
    """The changes the tools showed and did not write, each once, without the tool's instructions to the model."""
    ends = [(r, PREVIEW_END.search(r)) for r in results if not SAVED.match(r)]
    return list({flat(r[:m.start()]): r[:m.start()].strip() for r, m in ends if m}.values())


def shown_in_words(text):
    """The same from an answer's words, all that is left of this check's own note or of a temporary chat."""
    if ASK in text:
        return [p.strip() for p in text.split(ASK, 1)[1].split("\n\n") if p.strip()]
    lines = [PREVIEW_LINE.search(PREVIEW_END.split(line)[0]) for line in text.splitlines()]
    return [hit.group(0) for hit in lines if hit]


def missing(changes, answer):
    """The changes with a line the answer does not show."""
    return [c for c in changes if not all(flat(line).lstrip("- ") in flat(answer) for line in c.splitlines())]


def is_claim(sentence, pattern=CLAIM):
    """Whether any part of the sentence says a change was made. A tool's preview ("This would record ...") never does."""
    if PREVIEW_LINE.match(sentence.lstrip("*_`- ")) or QUESTION.match(sentence):
        return False
    sentence, start = sentence[OPENER.match(sentence).end():], 0
    for end in [m.end() for m in PART.finditer(sentence)] + [len(sentence)]:
        hit = pattern.search(sentence, start, end)
        if hit:
            subject = max([m.start() for m in SUBJECT.finditer(sentence, start, hit.start())], default=start)
            said = sentence[subject:hit.end()]
            put_off = IF.search(sentence[:end] if IS_NOW.search(said) else sentence[start:hit.start()])
            if not NOT_DONE.search(said) and not put_off:
                return True
        start = end
    return False


def review(messages):
    """(the kind of sentence to take out of the last answer, or None; the note to put under it, or "")."""
    chat = [m for m in messages if isinstance(m, dict)]
    asked = [i for i, m in enumerate(chat) if m.get("role") == "user"]
    if not asked or chat[-1].get("role") != "assistant":
        return None, ""
    answer, results = text_of(chat[-1]), results_of(chat[asked[-1] + 1:])
    saved, new = [r for r in results if SAVED.match(r)], previews(results)
    stopped = [r for r in results if r.startswith("Stopped part way")]
    if stopped:
        return is_claim, "**Not everything was saved.** " + stopped[-1]
    due = []  # what the user just said OK to
    if user_said_ok(chat):
        earlier = chat[asked[-2] + 1 if len(asked) > 1 else 0:asked[-1]]
        before = results_of(earlier)
        last_save = max((i for i, r in enumerate(before) if SAVED.match(r)), default=-1)
        due = previews(before[last_save + 1:])  # what was shown before a save may be what it saved: never offer it twice
        if not due and last_save < 0:
            due = [c for m in earlier if m.get("role") == "assistant" for c in shown_in_words(text_of(m))]
    if saved:
        if len(saved) < len(due):
            return is_claim, "**Only this was saved:**\n\n" + "\n\n".join(saved) + "\n\nAsk again for the rest."
        return (lambda s: NOTE in s or NO_CHANGE in s), ""  # an earlier note the model copied is wrong here
    waiting = list({flat(c): c for c in due + new}.values())
    if not waiting:
        return None, NO_CHANGE if any(is_claim(s, PLAIN_CLAIM) for s in sentences(answer)) else ""
    unseen = missing(waiting, answer)
    if unseen:
        return is_claim, ASK + "\n\n" + "\n\n".join(unseen)
    return (is_claim, NOTE + " Say OK to save it.") if due or any(map(is_claim, sentences(answer))) else (None, "")


def sentences(text):
    return [s for s in re.split(r"(?<=[.!?])(?=\s)|(?<=\n)", text) if s]


def without(kind, text):
    return "".join(s for s in sentences(text) if not kind(s)).strip() if kind else text


class Filter:
    def outlet(self, body: dict) -> dict:
        messages = body.get("messages") or []
        drop, note = review(messages)
        if not drop and not note:
            return body
        last = messages[-1]
        last["content"] = "\n\n".join(t for t in (without(drop, text_of(last)), note) if t)
        output = last.get("output")
        if output:  # what the next question's history is rebuilt from
            for item in output:
                for part in item.get("content") or [] if item.get("type") == "message" else []:
                    part["text"] = without(drop, part.get("text") or "")
            if note:
                output.append({"type": "message", "id": "msg_saved_check", "role": "assistant", "status": "completed",
                               "content": [{"type": "output_text", "text": note}]})
        return body
