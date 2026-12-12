"""Repeatable checks for the lightweight retrieval engine."""

import tempfile
import unittest
from pathlib import Path

from chatbot_engine import PythonQABot, load_knowledge_base


class ChatbotEngineTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.bot = PythonQABot()

    def test_known_function_question(self):
        result = self.bot.answer("What does a Python function do?")
        self.assertEqual(result["entry"]["topic"], "Functions")

    def test_function_paraphrase_uses_alias(self):
        result = self.bot.answer("How can I write reusable logic with parameters?")
        self.assertEqual(result["entry"]["topic"], "Functions")

    def test_collection_paraphrase(self):
        result = self.bot.answer("When should I choose a list over a tuple?")
        self.assertEqual(result["entry"]["topic"], "Lists, tuples, sets and dictionaries")

    def test_operator_symbols(self):
        result = self.bot.answer("What is the difference between == and is?")
        self.assertEqual(result["entry"]["id"], "equality-identity-001")

    def test_broad_python_question_routes_to_introduction(self):
        result = self.bot.answer("Explain Python")
        self.assertEqual(result["entry"]["topic"], "Python introduction")

    def test_low_confidence_question_is_rejected(self):
        result = self.bot.answer("How do I make it faster?")
        self.assertIsNone(result["entry"])

    def test_unrelated_question_is_rejected(self):
        result = self.bot.answer("What is quantum gravity?")
        self.assertIsNone(result["entry"])

    def test_empty_question_is_rejected(self):
        result = self.bot.answer("  ")
        self.assertIsNone(result["entry"])

    def test_spelling_variation_matches_topic(self):
        result = self.bot.answer("What does a funtion do in python?")
        self.assertIsNotNone(result["entry"])
        self.assertEqual(result["entry"]["topic"], "Functions")

    def test_invalid_knowledge_base_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            bad = Path(tmp) / "bad.json"
            bad.write_text("{not valid json", encoding="utf-8")
            with self.assertRaises(ValueError):
                load_knowledge_base(bad)


if __name__ == "__main__":
    unittest.main(verbosity=2)
