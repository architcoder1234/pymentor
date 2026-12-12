"""Comprehensive tests for PyMentor adaptive learning, mistake notebook, error explainer, and roadmap."""

import tempfile
import unittest
from pathlib import Path

import chat_storage
from learning_engine import (
    DAILY_CHALLENGES,
    LEARNING_ROADMAP,
    compute_topic_mastery,
    explain_python_error,
    get_featured_daily_challenge,
    recommend_weak_topics,
)


class PyMentorFeatureTests(unittest.TestCase):
    def test_mistake_notebook_and_adaptive_recommendations(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "pymentor.sqlite3"
            chat_storage.save_quiz_attempt("q1", "Functions", "beginner", False, db_path=db)
            chat_storage.save_quiz_attempt("q2", "Loops", "beginner", True, db_path=db)
            chat_storage.save_mistake(
                "Which keyword defines a function?",
                "func",
                "def",
                "Use def.",
                "Functions",
                "beginner",
                db_path=db,
            )
            stats = chat_storage.load_quiz_stats(db_path=db)
            mistakes = chat_storage.load_mistakes(db_path=db)
            self.assertEqual(len(stats), 2)
            self.assertEqual(len(mistakes), 1)

            recs = recommend_weak_topics(stats, mistakes)
            self.assertEqual(recs[0]["topic"], "Functions")

            mastery = compute_topic_mastery(stats, mistakes)
            self.assertEqual(mastery["Loops"]["status"], "Mastered")
            self.assertEqual(mastery["Functions"]["status"], "Needs Practice")

            chat_storage.mark_mistake_resolved(mistakes[0]["id"], db_path=db)
            self.assertEqual(chat_storage.load_mistakes(db_path=db), [])

    def test_error_explainer_handles_tracebacks_syntax_and_invalid_inputs(self):
        with self.assertRaises(ValueError):
            explain_python_error("   ")

        res1 = explain_python_error("Traceback: File 'a.py', line 7\nKeyError: 'name'")
        self.assertEqual(res1["error_type"], "KeyError")
        self.assertIn("Line 7", res1["location"])

        res2 = explain_python_error("ModuleNotFoundError: No module named 'plotly'")
        self.assertEqual(res2["error_type"], "ModuleNotFoundError")

        res3 = explain_python_error("if x = 5:\n    print(x)")
        self.assertEqual(res3["error_type"], "SyntaxError")
        self.assertIn("==", res3["possible_fix"])

        res4 = explain_python_error("x = 1 + 2")
        self.assertEqual(res4["error_type"], "No Syntax Error Detected")

    def test_roadmap_and_daily_challenges_deterministic(self):
        self.assertEqual(len(LEARNING_ROADMAP), 14)
        self.assertTrue(len(DAILY_CHALLENGES) >= 4)
        c1 = get_featured_daily_challenge(day_ordinal=10)
        c2 = get_featured_daily_challenge(day_ordinal=10)
        self.assertEqual(c1["id"], c2["id"])

    def test_daily_challenge_sqlite_completion(self):
        with tempfile.TemporaryDirectory() as tmp:
            db = Path(tmp) / "daily.sqlite3"
            chat_storage.save_daily_challenge("daily-1", db_path=db)
            self.assertIn("daily-1", chat_storage.load_completed_challenges(db_path=db))


if __name__ == "__main__":
    unittest.main(verbosity=2)
