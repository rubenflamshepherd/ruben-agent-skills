import importlib.util
import io
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "inline-word-diff/scripts/inline_word_diff.py"


def load_script():
    spec = importlib.util.spec_from_file_location("inline_word_diff", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class InlineWordDiffTests(unittest.TestCase):
    def setUp(self):
        self.render = load_script().render

    def test_strikes_removed_words_and_bolds_added_ones(self):
        self.assertEqual(
            self.render("Pin the task to a commit.", "Pin the task to its version."),
            "> Pin the task to ~~a commit~~ **its version**.",
        )

    def test_keeps_punctuation_outside_a_change_it_is_not_part_of(self):
        self.assertEqual(
            self.render("It is the identifier.", "It is the identifier, so it exists when saved."),
            "> It is the identifier**, so it exists when saved**.",
        )

    def test_a_removal_with_nothing_added_leaves_one_space(self):
        self.assertEqual(
            self.render("Publish and commit the keys.", "Publish the keys."),
            "> Publish ~~and commit~~ the keys.",
        )

    def test_changes_a_few_words_apart_become_one_phrase(self):
        self.assertEqual(
            self.render(
                "The framework uses the full Git commit SHA as the identifier.",
                "The framework uses a SHA-256 digest of the content as the identifier.",
            ),
            "> The framework uses ~~the full Git commit SHA~~ **a SHA-256 digest of the content** as the identifier.",
        )

    def test_changes_further_apart_stay_separate(self):
        self.assertEqual(
            self.render(
                "A later commit corrects only its answer key and the new SHA names it.",
                "A later change corrects only its answer key and the new digest names it.",
            ),
            "> A later ~~commit~~ **change** corrects only its answer key and the new ~~SHA~~ **digest** names it.",
        )

    def test_changes_in_neighbouring_sentences_stay_separate(self):
        self.assertEqual(
            self.render("It was red. Now it is old.", "It was blue. Now it is new."),
            "> It was ~~red~~ **blue**. Now it is ~~old~~ **new**.",
        )

    def test_leaves_out_unchanged_sentences_and_separates_what_they_split(self):
        before = "First stays. Second is old. Third stays. Fourth stays too.\n\nFifth is old."
        after = "First stays. Second is new. Third stays. Fourth stays too.\n\nFifth is new."
        self.assertEqual(
            self.render(before, after),
            "> Second is ~~old~~ **new**.\n\n> Fifth is ~~old~~ **new**.",
        )

    def test_identical_text_has_no_diff(self):
        self.assertEqual(self.render("Same.", "Same."), "")

    def test_command_reads_the_two_files(self):
        module = load_script()
        with tempfile.TemporaryDirectory() as directory:
            before, after = Path(directory) / "before.txt", Path(directory) / "after.txt"
            before.write_text("Use a commit.\n")
            after.write_text("Use a digest.\n")
            output = io.StringIO()
            with redirect_stdout(output):
                module.main([str(before), str(after)])
        self.assertEqual(output.getvalue(), "> Use a ~~commit~~ **digest**.\n")


if __name__ == "__main__":
    unittest.main()
