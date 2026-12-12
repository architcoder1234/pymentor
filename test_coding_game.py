"""Unit tests for the safe output-prediction coding game."""

import tempfile
import unittest
from pathlib import Path

import chat_storage
from coding_game import GAME_LEVELS, evaluate_level, get_rank


class CodingGameTests(unittest.TestCase):
    def test_correct_prediction_clears_level(self):
        level = GAME_LEVELS[0]
        result = evaluate_level(level, "4321")
        self.assertTrue(result["passed"])

    def test_wrong_prediction_reports_expected_output(self):
        level = GAME_LEVELS[0]
        result = evaluate_level(level, "1234")
        self.assertFalse(result["passed"])
        self.assertEqual(result["expected"], "4321")

    def test_rank_progression(self):
        self.assertEqual(get_rank(0), "Rookie Coder")
        self.assertEqual(get_rank(200), "Loop Ninja")
        self.assertEqual(get_rank(950), "Python Legend")

    def test_all_10_levels_and_sqlite_progress(self):
        self.assertEqual(len(GAME_LEVELS), 10)
        with tempfile.TemporaryDirectory() as tmp_dir:
            db = Path(tmp_dir) / "game.sqlite3"
            chat_storage.save_game_solve("lvl-1-reverse", 50, db_path=db)
            chat_storage.save_game_solve("lvl-1-reverse", 50, db_path=db)
            self.assertEqual(chat_storage.load_solved_levels(db_path=db), {"lvl-1-reverse": 50})
            chat_storage.reset_game_progress(db_path=db)
            self.assertEqual(chat_storage.load_solved_levels(db_path=db), {})


if __name__ == "__main__":
    unittest.main(verbosity=2)
