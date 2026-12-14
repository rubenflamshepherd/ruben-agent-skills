---
name: inline-word-diff
description: Show a change to prose as an inline word-level diff, with removed words struck through and added words in bold, generated from the exact before and after text. Use whenever showing the user a proposed or completed wording change to a spec, document, README, instruction file, copy, or message, especially when asking them to approve it.
---

# Show a wording change as an inline diff

1. Write the text as it is to one file and the text as proposed to another, in a temporary directory outside the repository. Include whole paragraphs, not just the changed words. For a change already made, take the earlier text from Git, for example `git show HEAD:<path>`.
2. Run [scripts/inline_word_diff.py](scripts/inline_word_diff.py) with the two file paths. Resolve the script path relative to this `SKILL.md`.
3. Paste its output into the response unedited. It prints only the sentences that changed, as Markdown block quotes, with `~~removed~~` and `**added**` words. Do not write the diff by hand or adjust it; if it reads badly, change the proposed text and run it again.
4. When the user approves, apply the edit from the same proposed text the diff was generated from, so the text applied is the text approved.

Label each diff with its file and section when showing several. Use a code diff, not this skill, for code and for structured data such as JSON or YAML.
