"""Safe output-prediction coding game (no arbitrary code execution)."""

from __future__ import annotations

from typing import Any


GAME_LEVELS: list[dict[str, Any]] = [
    {
        "id": "lvl-1-reverse",
        "number": 1,
        "title": "Level 1: String & List Slicing",
        "topic": "Strings & Slicing",
        "difficulty": "Beginner",
        "xp": 50,
        "code": "num = '1234'\nprint(num[::-1])",
        "question": "What exact output does this code print?",
        "expected_output": "4321",
        "hint": "A slice step of -1 reads the string backwards.",
        "explanation": "`num[::-1]` reverses `'1234'` into `'4321'`.",
    },
    {
        "id": "lvl-2-even-odd",
        "number": 2,
        "title": "Level 2: List Filtering",
        "topic": "Lists & Loops",
        "difficulty": "Beginner",
        "xp": 75,
        "code": "nums = [1, 2, 3, 4]\nevens = [n for n in nums if n % 2 == 0]\nprint(evens)",
        "question": "What exact output does this code print?",
        "expected_output": "[2, 4]",
        "hint": "Only numbers where `n % 2 == 0` are kept in the list.",
        "explanation": "2 and 4 are even, so `[2, 4]` is printed.",
    },
    {
        "id": "lvl-3-equality",
        "number": 3,
        "title": "Level 3: Value vs Identity",
        "topic": "Operators",
        "difficulty": "Beginner",
        "xp": 75,
        "code": "a = [1, 2]\nb = [1, 2]\nprint(a == b, a is b)",
        "question": "What exact output does this code print?",
        "expected_output": "True False",
        "hint": "`==` compares values; `is` checks if both variables point to the same object.",
        "explanation": "`a` and `b` have equal contents (`True`), but are two separate list objects (`False`).",
    },
    {
        "id": "lvl-4-sets",
        "number": 4,
        "title": "Level 4: Set Intersection",
        "topic": "Sets",
        "difficulty": "Intermediate",
        "xp": 100,
        "code": "a = {'python', 'sql', 'git'}\nb = {'git', 'docker'}\nprint(sorted(a & b))",
        "question": "What exact output does this code print?",
        "expected_output": "['git']",
        "hint": "`&` computes the intersection of two sets.",
        "explanation": "Only `'git'` appears in both sets, and `sorted(...)` returns `['git']`.",
    },
    {
        "id": "lvl-5-dict",
        "number": 5,
        "title": "Level 5: Safe Dictionary Lookup",
        "topic": "Dictionaries",
        "difficulty": "Intermediate",
        "xp": 100,
        "code": "scores = {'Asha': 90}\nprint(scores.get('Raj', 0) + 5)",
        "question": "What exact output does this code print?",
        "expected_output": "5",
        "hint": "`.get('Raj', 0)` returns `0` when `'Raj'` is missing.",
        "explanation": "`scores.get('Raj', 0)` evaluates to `0`, so `0 + 5` prints `5`.",
    },
    {
        "id": "lvl-6-recursion",
        "number": 6,
        "title": "Level 6: Recursion Trace",
        "topic": "Recursion",
        "difficulty": "Intermediate",
        "xp": 100,
        "code": "def fact(n):\n    if n <= 1:\n        return 1\n    return n * fact(n - 1)\n\nprint(fact(4))",
        "question": "What exact output does this code print?",
        "expected_output": "24",
        "hint": "Compute `4 * 3 * 2 * 1`.",
        "explanation": "`fact(4)` = `4 * 3 * 2 * 1` = `24`.",
    },
    {
        "id": "lvl-7-try-finally",
        "number": 7,
        "title": "Level 7: Exception Flow",
        "topic": "Exception handling",
        "difficulty": "Intermediate",
        "xp": 125,
        "code": "try:\n    x = 10 // 0\nexcept ZeroDivisionError:\n    print('caught', end=' ')\nfinally:\n    print('done')",
        "question": "What exact output does this code print?",
        "expected_output": "caught done",
        "hint": "`except` handles the ZeroDivisionError, and `finally` always runs.",
        "explanation": "`except` prints `'caught '` and `finally` prints `'done'`.",
    },
    {
        "id": "lvl-8-lambda",
        "number": 8,
        "title": "Level 8: Lambda Sorting",
        "topic": "Functions",
        "difficulty": "Advanced",
        "xp": 125,
        "code": "items = [('A', 3), ('B', 1), ('C', 2)]\nprint(min(items, key=lambda x: x[1])[0])",
        "question": "What exact output does this code print?",
        "expected_output": "B",
        "hint": "`min` compares by `x[1]` (the second item in each tuple).",
        "explanation": "The smallest second element is `1` (`('B', 1)`), and `[0]` selects `'B'`.",
    },
    {
        "id": "lvl-9-generator",
        "number": 9,
        "title": "Level 9: Generator Yield",
        "topic": "Generators",
        "difficulty": "Advanced",
        "xp": 150,
        "code": "def evens():\n    for i in range(0, 6, 2):\n        yield i\n\nprint(list(evens()))",
        "question": "What exact output does this code print?",
        "expected_output": "[0, 2, 4]",
        "hint": "`range(0, 6, 2)` steps by 2 starting at 0 and stopping before 6.",
        "explanation": "`list(evens())` collects `0`, `2`, and `4` into `[0, 2, 4]`.",
    },
    {
        "id": "lvl-10-oop",
        "number": 10,
        "title": "Boss Level: Inheritance & Overriding",
        "topic": "OOP & Inheritance",
        "difficulty": "Boss",
        "xp": 200,
        "code": "class A:\n    def tag(self): return 'A'\n\nclass B(A):\n    def tag(self): return super().tag() + 'B'\n\nprint(B().tag())",
        "question": "What exact output does this code print?",
        "expected_output": "AB",
        "hint": "`super().tag()` calls `A.tag(self)`, which returns `'A'`.",
        "explanation": "`super().tag()` returns `'A'`, and `'A' + 'B'` prints `AB`.",
    },
]


def get_rank(xp: int) -> str:
    if xp >= 950:
        return "Python Legend"
    if xp >= 700:
        return "Grandmaster Architect"
    if xp >= 450:
        return "Pythonista"
    if xp >= 200:
        return "Loop Ninja"
    if xp >= 50:
        return "Script Apprentice"
    return "Rookie Coder"


def evaluate_level(level: dict[str, Any], user_prediction: str) -> dict[str, Any]:
    """Deterministically verify the user's predicted output without executing arbitrary code."""
    cleaned_user = (user_prediction or "").strip()
    expected = level["expected_output"].strip()
    passed = cleaned_user == expected
    return {
        "passed": passed,
        "expected": expected,
        "explanation": level["explanation"],
    }
