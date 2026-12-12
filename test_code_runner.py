"""Unit tests for the safe static code analyzer and disabled execution."""

import unittest

from code_runner import EXECUTION_ENABLED, analyze_python_code, run_python_snippet


class CodeRunnerSecurityTests(unittest.TestCase):
    def test_arbitrary_execution_is_disabled(self):
        self.assertFalse(EXECUTION_ENABLED)
        res = run_python_snippet("print('should not run')")
        self.assertFalse(res["ok"])
        self.assertIn("disabled", res["stderr"].lower())

    def test_static_analyzer_parses_valid_code(self):
        res = analyze_python_code("def add(a, b):\n    return a + b\n")
        self.assertTrue(res["ok"])
        self.assertEqual(res["summary"]["functions"], ["add"])

    def test_static_analyzer_reports_syntax_errors(self):
        res = analyze_python_code("for i in range(3)\n    print(i)")
        self.assertFalse(res["ok"])
        self.assertIn("SyntaxError", res["error"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
