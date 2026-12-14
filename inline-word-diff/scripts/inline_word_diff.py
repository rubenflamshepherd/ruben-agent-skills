#!/usr/bin/env python3
"""Print the changed sentences between two versions of prose as Markdown, with removed words struck through and
added words in bold."""

import argparse
import re
from difflib import SequenceMatcher
from pathlib import Path

# Two changes with at most this many unchanged words between them are shown as one changed phrase.
MERGE_GAP_WORDS = 2
SENTENCE_END = (".", "!", "?")


def tokens(text):
    return re.findall(r"\w+|\s+|[^\w\s]", text)


def changes(before, after):
    """Return the unchanged runs and changes that turn one token list into the other, as [removed, added] pairs;
    an unchanged run has None as its removed tokens."""
    steps = []
    for kind, start, end, new_start, new_end in SequenceMatcher(None, before, after, autojunk=False).get_opcodes():
        if kind == "equal":
            steps.append([None, before[start:end]])
        else:
            steps.append([before[start:end], after[new_start:new_end]])
    return steps


def joins_changes(gap):
    words = sum(token[0].isalnum() or token[0] == "_" for token in gap)
    ends_sentence = any(token in SENTENCE_END or "\n" in token for token in gap)
    return words <= MERGE_GAP_WORDS and not ends_sentence


def merged(steps):
    """Fold each short unchanged run between two changes into one change that holds all three."""
    result = []
    for step in steps:
        if step[0] is not None and len(result) >= 2 and result[-1][0] is None and result[-2][0] is not None \
                and joins_changes(result[-1][1]):
            gap = result.pop()[1]
            result[-1] = [result[-1][0] + gap + step[0], result[-1][1] + gap + step[1]]
        else:
            result.append(step)
    return result


def marked(removed, added):
    """Render a change, keeping the whitespace around it outside the Markdown markers."""
    removed, added = "".join(removed), "".join(added)
    outer = added if added.strip() else removed
    lead = outer[: len(outer) - len(outer.lstrip())]
    trail = outer[len(outer.rstrip()):]
    parts = [mark + " ".join(text.split()) + mark for mark, text in (("~~", removed), ("**", added)) if text.strip()]
    return lead + " ".join(parts) + trail


def render(before, after):
    """Return the changed sentences as Markdown block quotes; sentences next to each other share a quote."""
    sentences, current, changed, new_block = [], [], False, True

    def close(starts_block):
        nonlocal current, changed, new_block
        if "".join(current).strip():
            sentences.append(("".join(current).strip(), changed, new_block))
            new_block = starts_block
        elif starts_block:
            new_block = True
        current, changed = [], False

    for removed, added in merged(changes(tokens(before.strip()), tokens(after.strip()))):
        if removed is not None:
            current.append(marked(removed, added))
            changed = True
            continue
        for token in added:
            if token.isspace() and ("\n" in token or (current and current[-1] in SENTENCE_END)):
                close("\n" in token)
            else:
                current.append(token)
    close(False)

    blocks, previous_kept = [], False
    for text, is_changed, starts_block in sentences:
        if is_changed and previous_kept and not starts_block:
            blocks[-1] += " " + text
        elif is_changed:
            blocks.append(text)
        previous_kept = is_changed
    return "\n\n".join(f"> {block}" for block in blocks)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path, help="File holding the text as it is.")
    parser.add_argument("after", type=Path, help="File holding the text as proposed.")
    arguments = parser.parse_args(argv)
    diff = render(arguments.before.read_text(encoding="utf-8"), arguments.after.read_text(encoding="utf-8"))
    if diff:
        print(diff)


if __name__ == "__main__":
    main()
