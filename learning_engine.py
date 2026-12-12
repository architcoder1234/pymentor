"""Roadmap, simple adaptive topic recommender, error guide, and daily challenges."""
# TODO: move DAILY_CHALLENGES to a separate json file if this grows much bigger

from __future__ import annotations

import ast
from datetime import date
import re
from typing import Any


LEARNING_ROADMAP: list[dict[str, Any]] = [
    {"step": 1, "name": "Basics", "kb_topic": "Python introduction", "prereqs": [], "level": "beginner"},
    {"step": 2, "name": "Variables & Data Types", "kb_topic": "Variables and data types", "prereqs": ["Basics"], "level": "beginner"},
    {"step": 3, "name": "Operators", "kb_topic": "Operators", "prereqs": ["Variables & Data Types"], "level": "beginner"},
    {"step": 4, "name": "Conditions", "kb_topic": "Conditions", "prereqs": ["Operators"], "level": "beginner"},
    {"step": 5, "name": "Loops", "kb_topic": "Loops", "prereqs": ["Conditions"], "level": "beginner"},
    {"step": 6, "name": "Strings", "kb_topic": "Strings", "prereqs": ["Variables & Data Types"], "level": "beginner"},
    {"step": 7, "name": "Lists", "kb_topic": "Lists, tuples, sets and dictionaries", "prereqs": ["Loops"], "level": "beginner"},
    {"step": 8, "name": "Tuples", "kb_topic": "Lists, tuples, sets and dictionaries", "prereqs": ["Lists"], "level": "beginner"},
    {"step": 9, "name": "Dictionaries", "kb_topic": "Lists, tuples, sets and dictionaries", "prereqs": ["Lists"], "level": "intermediate"},
    {"step": 10, "name": "Functions", "kb_topic": "Functions", "prereqs": ["Loops"], "level": "intermediate"},
    {"step": 11, "name": "OOP", "kb_topic": "Object-oriented programming", "prereqs": ["Functions"], "level": "intermediate"},
    {"step": 12, "name": "File Handling", "kb_topic": "File handling", "prereqs": ["Strings"], "level": "intermediate"},
    {"step": 13, "name": "Exceptions", "kb_topic": "Exception handling", "prereqs": ["Conditions"], "level": "intermediate"},
    {"step": 14, "name": "Modules", "kb_topic": "Modules and packages", "prereqs": ["Functions"], "level": "intermediate"},
]

_ERROR_GUIDE: dict[str, dict[str, str]] = {
    "SyntaxError": {
        "meaning": "Python could not parse the code structure before running it.",
        "reason": "Missing colon `:`, unclosed parenthesis/quote, or invalid keyword placement.",
        "fix": "Check the line number in the traceback (and the line just above it) for missing `:` or brackets.",
        "example": "# Wrong: if x > 5\n# Fix:\nif x > 5:\n    print('ok')",
    },
    "IndentationError": {
        "meaning": "Code block indentation is inconsistent or missing.",
        "reason": "Forgot to indent after `if`, `for`, `def`, or mixed tabs and spaces.",
        "fix": "Use 4 spaces consistently for every block inside `:`, and never mix tabs with spaces.",
        "example": "def greet():\n    print('Hello')  # indented 4 spaces",
    },
    "NameError": {
        "meaning": "A variable or function name is used before it was defined.",
        "reason": "Typo in variable name, forgot quotes around a string, or used a local variable outside its function.",
        "fix": "Verify spelling and ensure the variable is assigned before it is read.",
        "example": "score = 10\nprint(score)  # not 'scroe'",
    },
    "TypeError": {
        "meaning": "An operation or function received a value of an incompatible type.",
        "reason": "Adding `str + int`, indexing an integer, or passing the wrong number of arguments.",
        "fix": "Convert types explicitly (`str(x)`, `int(x)`) or check function parameter counts.",
        "example": "age = 20\nprint('Age: ' + str(age))",
    },
    "IndexError": {
        "meaning": "Tried to access a sequence index that does not exist.",
        "reason": "Off-by-one loop index or accessing `items[0]` on an empty list.",
        "fix": "Check `len(items)` before indexing or iterate directly with `for item in items:`.",
        "example": "items = [10, 20]\nif items:\n    print(items[-1])",
    },
    "KeyError": {
        "meaning": "The requested dictionary key is not present.",
        "reason": "Misspelled key or assumed a key always exists in parsed JSON/dict data.",
        "fix": "Use `my_dict.get(key, default)` or check `if key in my_dict:` first.",
        "example": "scores = {'Asha': 90}\nprint(scores.get('Raj', 0))",
    },
    "ValueError": {
        "meaning": "The type is right, but the value itself is invalid for the operation.",
        "reason": "Calling `int('abc')` or unpacking the wrong number of items.",
        "fix": "Validate input or wrap conversion in `try ... except ValueError:`.",
        "example": "try:\n    n = int('42')\nexcept ValueError:\n    n = 0",
    },
    "ZeroDivisionError": {
        "meaning": "Attempted to divide or take modulo by zero.",
        "reason": "Denominator evaluated to `0` (e.g., empty list length `sum(x) / len(x)`).",
        "fix": "Check `if denom != 0:` before dividing.",
        "example": "avg = total / count if count > 0 else 0",
    },
    "AttributeError": {
        "meaning": "The object does not have the requested method or attribute.",
        "reason": "Variable is `None` unexpectedly or has a different type (e.g., calling `.append()` on a tuple).",
        "fix": "Check `type(obj)` and ensure functions return a value instead of `None`.",
        "example": "nums = [1, 2]\nnums.append(3)  # list, not tuple",
    },
    "ModuleNotFoundError": {
        "meaning": "Python cannot find the module or package you tried to import.",
        "reason": "The package is not installed in the active `.venv`, or the module name is misspelled.",
        "fix": "Activate your `.venv` and run `pip install <package>`, or check the spelling.",
        "example": "# In PowerShell:\n# .\\.venv\\Scripts\\Activate.ps1\n# pip install requests",
    },
    "ImportError": {
        "meaning": "The module was found, but a specific name could not be imported from it.",
        "reason": "Typo in `from module import name`, or circular imports between two files.",
        "fix": "Verify the exported function/class name inside the target module.",
        "example": "from math import sqrt  # not squareroot",
    },
    "FileNotFoundError": {
        "meaning": "Python could not find the file at the given path.",
        "reason": "Wrong working directory or misspelled filename.",
        "fix": "Use `Path(__file__).with_name('data.txt')` or check `Path.cwd()`.",
        "example": "from pathlib import Path\np = Path('notes.txt')\nif p.is_file():\n    print(p.read_text())",
    },
    "RecursionError": {
        "meaning": "A recursive function called itself too many times without stopping.",
        "reason": "Missing base case or the recursive step never reaches the base case.",
        "fix": "Add a clear base case (`if n <= 1: return 1`) and move toward it on every call.",
        "example": "def fact(n):\n    if n <= 1: return 1\n    return n * fact(n - 1)",
    },
    "UnboundLocalError": {
        "meaning": "A local variable inside a function was read before it was assigned.",
        "reason": "Assigning to a variable inside a function makes it local to the whole function.",
        "fix": "Initialize the variable inside the function or pass it as a parameter and return it.",
        "example": "def inc(count):\n    return count + 1",
    },
}

DAILY_CHALLENGES: list[dict[str, Any]] = [
    {
        "id": "daily-1",
        "title": "Dictionary Frequency Update",
        "topic": "Dictionaries",
        "difficulty": "beginner",
        "problem": "Trace how `.get()` updates character counts in a dictionary.",
        "code": "counts = {}\nfor ch in 'aba':\n    counts[ch] = counts.get(ch, 0) + 1\nprint(counts['a'], counts['b'])",
        "example_input": "String `'aba'`",
        "expected_output": "2 1",
        "hint": "`'a'` appears twice and `'b'` appears once.",
        "explanation": "On each iteration, `counts.get(ch, 0)` starts at 0 if unseen and increments by 1.",
    },
    {
        "id": "daily-2",
        "title": "Slice & Step",
        "topic": "Strings",
        "difficulty": "beginner",
        "problem": "Predict the substring selected by step slicing.",
        "code": "word = 'PYTHON'\nprint(word[1:5:2])",
        "example_input": "String `'PYTHON'`",
        "expected_output": "YH",
        "hint": "Start at index 1 (`'Y'`), stop before 5, step by 2.",
        "explanation": "Indices 1 and 3 in `'PYTHON'` are `'Y'` and `'H'`.",
    },
    {
        "id": "daily-3",
        "title": "Mutable Default / List Aliasing",
        "topic": "Lists",
        "difficulty": "intermediate",
        "problem": "Determine what happens when two names reference the same list vs. a copy.",
        "code": "a = [1, 2]\nb = a\nb.append(3)\nprint(len(a), a == b)",
        "example_input": "`a = [1, 2]`",
        "expected_output": "3 True",
        "hint": "`b = a` does not copy the list; both names point to the same object.",
        "explanation": "Appending to `b` mutates the shared list, so `len(a)` becomes `3` and `a == b` is `True`.",
    },
    {
        "id": "daily-4",
        "title": "Closure & Decorator Return",
        "topic": "Functions",
        "difficulty": "advanced",
        "problem": "Trace the return value of a wrapped function.",
        "code": "def add_one(fn):\n    def inner(x):\n        return fn(x) + 1\n    return inner\n\n@add_one\ndef double(x):\n    return x * 2\n\nprint(double(4))",
        "example_input": "`double(4)`",
        "expected_output": "9",
        "hint": "`double(4)` returns `8`, then `add_one` adds `1`.",
        "explanation": "`fn(4)` computes `4 * 2 = 8`, and `inner` returns `8 + 1 = 9`.",
    },
]


def recommend_weak_topics(quiz_stats: list[dict], unresolved_mistakes: list[dict]) -> list[dict[str, Any]]:
    """Transparent, rule-based topic recommendations from quiz accuracy and open mistakes."""
    by_topic: dict[str, dict[str, int]] = {}
    for row in quiz_stats:
        topic = row["topic"]
        bucket = by_topic.setdefault(topic, {"attempts": 0, "wrong": 0, "mistakes": 0})
        bucket["attempts"] += 1
        if not row["is_correct"]:
            bucket["wrong"] += 1

    for m in unresolved_mistakes:
        topic = m["topic"]
        bucket = by_topic.setdefault(topic, {"attempts": 0, "wrong": 0, "mistakes": 0})
        bucket["mistakes"] += 1

    recommendations = []
    for topic, stats in by_topic.items():
        wrong_rate = (stats["wrong"] / stats["attempts"]) if stats["attempts"] else 0.0
        priority = round(wrong_rate * 2.0 + stats["mistakes"], 2)
        if priority > 0:
            recommendations.append({
                "topic": topic,
                "priority": priority,
                "reason": (
                    f"{stats['wrong']}/{stats['attempts']} quiz misses and "
                    f"{stats['mistakes']} unresolved mistake(s)."
                ),
            })
    recommendations.sort(key=lambda item: item["priority"], reverse=True)
    return recommendations


def explain_python_error(text: str) -> dict[str, str]:
    """Explain a pasted Python traceback or inspect pasted code safely via ast.parse."""
    if not isinstance(text, str) or not text.strip():
        raise ValueError("Paste a Python error message or code snippet first.")

    # 1. Check for known Python exception names in pasted traceback/message.
    for err_name, info in _ERROR_GUIDE.items():
        if re.search(rf"\b{err_name}\b", text):
            line_match = re.search(r"line\s+(\d+)", text, re.IGNORECASE)
            location = f"Line {line_match.group(1)} mentioned in traceback." if line_match else "Check the bottom frame of the traceback."
            return {
                "error_type": err_name,
                "meaning": info["meaning"],
                "common_reason": info["reason"],
                "location": location,
                "possible_fix": info["fix"],
                "example": info["example"],
            }

    # 2. Otherwise parse pasted text safely with ast.parse (never executes code).
    try:
        ast.parse(text)
        return {
            "error_type": "No Syntax Error Detected",
            "meaning": "The pasted code has valid Python syntax (checked with ast.parse).",
            "common_reason": "If it fails at runtime, paste the full traceback (e.g., NameError, KeyError, TypeError).",
            "location": "All lines parsed cleanly.",
            "possible_fix": "Run the code in VS Code and paste the resulting exception message here for a targeted diagnosis.",
            "example": "# Paste the last line of your traceback, e.g.:\n# KeyError: 'score'",
        }
    except IndentationError as err:
        info = _ERROR_GUIDE["IndentationError"]
        return {
            "error_type": "IndentationError",
            "meaning": info["meaning"],
            "common_reason": info["reason"],
            "location": f"Line {err.lineno}: {err.msg}",
            "possible_fix": info["fix"],
            "example": info["example"],
        }
    except SyntaxError as err:
        info = _ERROR_GUIDE["SyntaxError"]
        assign_in_cond = bool(re.search(r"\b(?:if|elif|while)\b[^:\n]*[^=!<>]=[^=]", text))
        fix_msg = (
            "It looks like `=` (assignment) was used inside an `if`/`while` condition instead of `==` (comparison)."
            if assign_in_cond
            else info["fix"]
        )
        return {
            "error_type": "SyntaxError",
            "meaning": info["meaning"],
            "common_reason": info["reason"],
            "location": f"Line {err.lineno}: {err.msg}",
            "possible_fix": fix_msg,
            "example": info["example"],
        }


def compute_topic_mastery(quiz_stats: list[dict], open_mistakes: list[dict]) -> dict[str, dict[str, Any]]:
    """Classify each practiced topic as Mastered, In Progress, or Needs Practice."""
    stats_by_topic: dict[str, dict[str, int]] = {}
    for row in quiz_stats:
        t = row["topic"]
        b = stats_by_topic.setdefault(t, {"attempts": 0, "correct": 0, "open_mistakes": 0})
        b["attempts"] += 1
        if row["is_correct"]:
            b["correct"] += 1
    for m in open_mistakes:
        t = m["topic"]
        b = stats_by_topic.setdefault(t, {"attempts": 0, "correct": 0, "open_mistakes": 0})
        b["open_mistakes"] += 1

    mastery: dict[str, dict[str, Any]] = {}
    for topic, b in stats_by_topic.items():
        acc = (b["correct"] / b["attempts"]) if b["attempts"] else 0.0
        if b["attempts"] >= 1 and acc >= 0.8 and b["open_mistakes"] == 0:
            status = "Mastered"
        elif b["open_mistakes"] > 0 or (b["attempts"] > 0 and acc < 0.6):
            status = "Needs Practice"
        else:
            status = "In Progress"
        mastery[topic] = {
            "status": status,
            "accuracy": round(acc * 100, 1),
            "attempts": b["attempts"],
            "open_mistakes": b["open_mistakes"],
        }
    return mastery


def get_featured_daily_challenge(day_ordinal: int | None = None) -> dict[str, Any]:
    """Deterministically pick Today's Challenge from DAILY_CHALLENGES."""
    idx = (day_ordinal if day_ordinal is not None else date.today().toordinal()) % len(DAILY_CHALLENGES)
    return DAILY_CHALLENGES[idx]
