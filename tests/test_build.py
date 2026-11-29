"""Focused parser checks; run with python -m unittest discover -s tests."""
import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location("emoji_build", Path(__file__).resolve().parents[1] / "scripts/build.py")
build = importlib.util.module_from_spec(spec)
spec.loader.exec_module(build)


class Spellings(unittest.TestCase):
    def test_aliases_and_names(self):
        self.assertEqual({"+1"}, build.spellings("+1"))
        self.assertEqual({"-1"}, build.spellings("-1"))
        for name in ("woman technologist", "woman_technologist", "woman-technologist"):
            self.assertEqual({"woman", "technologist"}, build.spellings(name))
        self.assertEqual({"cote", "d", "ivoire"}, build.spellings("Côte d’Ivoire"))
        self.assertNotIn("", build.spellings("✨"))
        self.assertTrue(all("\0" not in code for code in build.spellings("bad\0code")))

    def test_shipped_hash_keycaps(self):
        root = Path(__file__).resolve().parents[1]
        for name in ("emoji", "emoji-data", "unicode-emoji", "cldr"):
            text = (root / f"lua/flash-any/tables/{name}.tsv").read_text()
            for form in ("#️⃣", "#⃣"):
                self.assertIn(form + "\t", text)

    def test_function_words_only_survive_without_content_words(self):
        codes = build.spellings("a face and the eye of a person")
        self.assertTrue({"face", "eye", "person"} <= codes)
        self.assertTrue({"a", "and", "the", "of"}.isdisjoint(codes))
        self.assertEqual({"face", "eye", "person"}, codes)
        self.assertEqual({"a"}, build.spellings("A"))
        self.assertTrue({"and", "the"} <= build.spellings("and the"))
        self.assertNotIn("with", build.spellings("face_with_hand"))
        self.assertIn("up", build.spellings("backhand index pointing up"))

    def test_number_words_add_digits_without_replacing_names(self):
        for word, number in (("zero", "0"), ("one", "1"), ("two", "2"), ("ten", "10"), ("twelve", "12"), ("thirty", "30")):
            self.assertTrue({word, number} <= build.spellings(word))
        self.assertEqual({"1", "30", "one", "thirty"}, build.spellings("one thirty"))
        self.assertNotIn("1", build.spellings("someone"))
        self.assertNotIn("2", build.spellings("twosome"))

    def test_shipped_codes_are_single_words_or_symbol_shortcuts(self):
        root = Path(__file__).resolve().parents[1]
        for path in (root / "lua/flash-any/tables").glob("*.tsv"):
            for row in path.read_text().splitlines():
                _, code = row.split("\t")
                self.assertNotIn("_", code)
                self.assertFalse(any(char.isspace() for char in code))

    def test_skin_metadata_is_removed_without_dropping_hand_keywords(self):
        root = Path(__file__).resolve().parents[1]
        codes = {}
        for row in (root / "lua/flash-any/tables/emoji.tsv").read_text().splitlines():
            text, code = row.split("\t")
            codes.setdefault(text, set()).add(code)
        for tone in ("", "🏻", "🏼", "🏽", "🏾", "🏿"):
            self.assertEqual(set(), {code for code in codes["👍" + tone] if code.isdigit()})
            self.assertEqual(set(), {code for code in codes["👎" + tone] if code.isdigit()})
            self.assertEqual({"5"}, {code for code in codes["✋" + tone] if code.isdigit()})
            self.assertIn("+1", codes["👍" + tone])
            self.assertIn("-1", codes["👎" + tone])
            if tone:
                self.assertFalse(any(code.isdigit() for code in codes[tone]))


if __name__ == "__main__":
    unittest.main()
