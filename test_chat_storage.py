"""Unit tests for SQLite chat history persistence."""

import tempfile
import unittest
from pathlib import Path

import chat_storage


class ChatStorageTests(unittest.TestCase):
    def test_save_load_and_clear_messages(self):
        with tempfile.TemporaryDirectory() as tmp_dir:
            db_path = Path(tmp_dir) / "test_history.sqlite3"
            chat_storage.save_message(role="user", content="What is a tuple?", db_path=db_path)
            chat_storage.save_message(
                role="assistant",
                content="A tuple is an immutable sequence.",
                topic="Lists, tuples, sets and dictionaries",
                difficulty="beginner",
                matched_question="When should I use a list, tuple, set, or dictionary?",
                score=0.72,
                example="point = (3, 4)",
                practice="Create a tuple of 3 coordinates.",
                db_path=db_path,
            )

            loaded = chat_storage.load_messages(db_path=db_path)
            self.assertEqual(len(loaded), 2)
            self.assertEqual(loaded[0]["role"], "user")
            self.assertEqual(loaded[1]["topic"], "Lists, tuples, sets and dictionaries")
            self.assertEqual(loaded[1]["example"], "point = (3, 4)")

            chat_storage.clear_messages(db_path=db_path)
            self.assertEqual(chat_storage.load_messages(db_path=db_path), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
