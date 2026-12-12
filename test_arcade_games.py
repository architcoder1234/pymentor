"""Tests for PyMentor's Python Arcade games and UI rendering."""

import unittest
from streamlit.testing.v1 import AppTest

from arcade_games import (
    BLITZ_CARDS,
    BUG_HUNT_LEVELS,
    ESCAPE_MISSIONS,
    OUTPUT_ARCADE_CARDS,
    PYWORDLE_LEVELS,
    SCRAMBLE_PUZZLES,
    evaluate_bug_hunt,
    evaluate_scramble,
    score_pywordle_guess,
)


class ArcadeLogicTests(unittest.TestCase):
    def test_bug_hunt_pass_and_fail(self):
        lvl = BUG_HUNT_LEVELS[0]
        ok = evaluate_bug_hunt(lvl, lvl["bug_line"], lvl["correct_fix"])
        self.assertTrue(ok["passed"])

        bad_line = evaluate_bug_hunt(lvl, 1, lvl["correct_fix"])
        self.assertFalse(bad_line["passed"])
        self.assertFalse(bad_line["line_ok"])

        bad_fix = evaluate_bug_hunt(lvl, lvl["bug_line"], "wrong")
        self.assertFalse(bad_fix["passed"])
        self.assertFalse(bad_fix["fix_ok"])

    def test_scramble_evaluation(self):
        puz = SCRAMBLE_PUZZLES[0]
        self.assertTrue(evaluate_scramble(puz, puz["correct_lines"]))
        self.assertFalse(evaluate_scramble(puz, puz["shuffled_lines"]))

    def test_pywordle_scoring(self):
        exact = score_pywordle_guess("WHILE", "while")
        self.assertEqual([s for _, s in exact], ["green"] * 5)

        mixed = score_pywordle_guess("CLASS", "SALSA")
        # S(yellow), A(yellow), L(yellow), S(green), A(gray - only one A in CLASS)
        self.assertEqual([s for _, s in mixed], ["yellow", "yellow", "yellow", "green", "gray"])

    def test_all_games_have_multiple_levels(self):
        self.assertGreaterEqual(len(BUG_HUNT_LEVELS), 8)
        self.assertEqual({lv["difficulty"] for lv in BUG_HUNT_LEVELS}, {"Beginner", "Intermediate", "Advanced"})
        self.assertEqual({c["level"] for c in OUTPUT_ARCADE_CARDS}, {"Level 1: Beginner", "Level 2: Intermediate", "Level 3: Advanced"})
        self.assertGreaterEqual(len(SCRAMBLE_PUZZLES), 6)
        self.assertEqual({p["difficulty"] for p in SCRAMBLE_PUZZLES}, {"Beginner", "Intermediate", "Advanced"})
        self.assertEqual({c["level"] for c in BLITZ_CARDS}, {"Level 1: Beginner", "Level 2: Intermediate", "Level 3: Advanced"})
        self.assertEqual(len(ESCAPE_MISSIONS), 3)
        self.assertEqual(len(PYWORDLE_LEVELS), 3)

    def test_python_arcade_page_renders(self):
        at = AppTest.from_file("app.py", default_timeout=15)
        at.run()
        self.assertFalse(at.exception)
        at.sidebar.radio(key="pymentor_nav").set_value("Python Arcade").run()
        self.assertFalse(at.exception)
        self.assertTrue(any("Python Arcade" in s.value for s in at.subheader))


if __name__ == "__main__":
    unittest.main()
