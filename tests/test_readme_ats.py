"""Offline checks for the ATS entries in the project catalog."""

from pathlib import Path
import re
import unittest


README = Path(__file__).resolve().parents[1] / "README.adoc"
SECTION_HEADING = re.compile(r"^={2,}[ \t]+(.+?)[ \t]*$", re.MULTILINE)


class ReadmeAtsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = README.read_text(encoding="utf-8")
        sections = SECTION_HEADING.split(cls.source)[1:]
        cls.sections = dict(zip(sections[::2], sections[1::2]))

    def entry(self, section, label, target):
        # An entry ends at a blank line or the next top-level bullet.
        pattern = re.compile(
            rf"^\* (https?://[^\s\[]+)\[{re.escape(label)}\]"
            r"(.*(?:\n(?!\* |[ \t]*$)[^\n]+)*)",
            re.MULTILINE,
        )
        self.assertIn(section, self.sections)
        matches = list(pattern.finditer(self.sections[section]))
        self.assertEqual(len(matches), 1, f"Expected one {label} entry in {section}")
        self.assertEqual(matches[0].group(1), target)
        self.assertEqual(
            len(list(pattern.finditer(self.source))),
            1,
            f"{label} should only have one top-level entry in the catalog",
        )
        return matches[0].group(2)

    def ats_entry(self):
        return self.entry("Languages", "ATS", "https://www.ats-lang.org/")

    def test_ats_entry_explains_types_and_proof_erasure(self):
        entry = self.ats_entry()
        description = " ".join(entry.split("\n** ", 1)[0].split())
        for detail in ("dependent types", "linear types", "`dataprop`", "`prfun`"):
            with self.subTest(detail=detail):
                self.assertIn(detail, description)
        self.assertRegex(description, r"\berased after type[- ]checking\b")

    def test_book_and_successor_links_are_nested_under_ats(self):
        links = re.findall(
            r"^\*\* (https?://[^\s\[]+)\[([^\]\n]+)\]",
            self.ats_entry(),
            re.MULTILINE,
        )
        resources = (
            (
                "Introduction to Programming in ATS",
                "ats-lang.github.io/FROZEN000/DOCUMENT/INT2PROGINATS/"
                "HTML/INT2PROGINATS-BOOK-onechunk.html",
            ),
            ("ATS3 (ATS-Xanadu)", "github.com/githwxi/ATS-Xanadu"),
        )
        for label, target in resources:
            with self.subTest(resource=label):
                self.assertEqual(
                    [url.split("://", 1)[1] for url, name in links if name == label],
                    [target],
                )

    def test_extsolve_entry_documents_solver_inputs_and_outputs(self):
        entry = self.entry(
            "Program verifiers",
            "ATS-extsolve",
            "https://github.com/githwxi/ATS-Postiats/tree/master/contrib/ATS-extsolve-z3",
        )
        description = " ".join(entry.split())
        for detail in (
            "`patsopt -tc --constraint-export`",
            "`patsolve_z3`",
            "`patsolve_smt2`",
            "Z3",
            "SMT-LIB 2",
        ):
            with self.subTest(detail=detail):
                self.assertIn(detail, description)

    def test_extsolve_review_note_states_scope_of_verification(self):
        section = " ".join(self.sections["Program verifiers"].split())
        self.assertRegex(
            section,
            r"\bATS-extsolve entry was reviewed\b[^.]*\bupstream source tree\b"
            r"[^.]*\bATS2 was not built or run\b",
        )


if __name__ == "__main__":
    unittest.main()
