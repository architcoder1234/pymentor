"""Game data and pure evaluation helpers for PyMentor's Python Arcade."""

from __future__ import annotations

from typing import Any


BUG_HUNT_LEVELS: list[dict[str, Any]] = [
    {
        "id": "bughunt-1",
        "level": 1,
        "title": "Level 1: Assignment vs Comparison",
        "topic": "Conditions",
        "difficulty": "Beginner",
        "xp": 40,
        "lines": [
            "score = 85",
            "if score = 85:",
            "    print('Exact match!')",
        ],
        "bug_line": 2,
        "options": [
            "if score == 85:",
            "if score := 85:",
            "if score equals 85:",
        ],
        "correct_fix": "if score == 85:",
        "explanation": "`=` assigns a value, while `==` checks equality inside an `if` condition.",
    },
    {
        "id": "bughunt-2",
        "level": 2,
        "title": "Level 2: Off-by-One Loop",
        "topic": "Loops",
        "difficulty": "Beginner",
        "xp": 45,
        "lines": [
            "nums = [10, 20, 30]",
            "for i in range(len(nums) + 1):",
            "    print(nums[i])",
        ],
        "bug_line": 2,
        "options": [
            "for i in range(len(nums)):",
            "for i in range(1, len(nums) + 1):",
            "for i in nums + 1:",
        ],
        "correct_fix": "for i in range(len(nums)):",
        "explanation": "`range(len(nums) + 1)` reaches index 3, which raises `IndexError` on a 3-item list.",
    },
    {
        "id": "bughunt-3",
        "level": 3,
        "title": "Level 3: Unsafe Dictionary Key",
        "topic": "Lists, tuples, sets and dictionaries",
        "difficulty": "Beginner",
        "xp": 45,
        "lines": [
            "marks = {'Asha': 92}",
            "raj_score = marks['Raj']",
            "print(raj_score)",
        ],
        "bug_line": 2,
        "options": [
            "raj_score = marks.get('Raj', 0)",
            "raj_score = marks('Raj')",
            "raj_score = marks.pop('Raj')",
        ],
        "correct_fix": "raj_score = marks.get('Raj', 0)",
        "explanation": "Direct indexing `marks['Raj']` raises `KeyError` when `'Raj'` is missing; `.get('Raj', 0)` is safe.",
    },
    {
        "id": "bughunt-4",
        "level": 4,
        "title": "Level 4: Mutable Default Argument",
        "topic": "Functions",
        "difficulty": "Intermediate",
        "xp": 60,
        "lines": [
            "def add_tag(tag, tags=[]):",
            "    tags.append(tag)",
            "    return tags",
        ],
        "bug_line": 1,
        "options": [
            "def add_tag(tag, tags=None):",
            "def add_tag(tag, tags=()):",
            "def add_tag(tag, tags=set()):",
        ],
        "correct_fix": "def add_tag(tag, tags=None):",
        "explanation": "Default list `[]` is shared across all calls. Use `tags=None` and create a fresh list inside.",
    },
    {
        "id": "bughunt-5",
        "level": 5,
        "title": "Level 5: Missing Return in Recursion",
        "topic": "Functions",
        "difficulty": "Intermediate",
        "xp": 65,
        "lines": [
            "def countdown_sum(n):",
            "    if n <= 0:",
            "        return 0",
            "    n + countdown_sum(n - 1)",
        ],
        "bug_line": 4,
        "options": [
            "    return n + countdown_sum(n - 1)",
            "    print(n + countdown_sum(n - 1))",
            "    yield n + countdown_sum(n - 1)",
        ],
        "correct_fix": "    return n + countdown_sum(n - 1)",
        "explanation": "Without `return`, the recursive step returns `None` and causes a `TypeError` on addition.",
    },
    {
        "id": "bughunt-6",
        "level": 6,
        "title": "Level 6: Mutating List While Looping",
        "topic": "Loops",
        "difficulty": "Intermediate",
        "xp": 70,
        "lines": [
            "nums = [1, 2, 3, 4]",
            "for n in nums:",
            "    if n % 2 == 0:",
            "        nums.remove(n)",
        ],
        "bug_line": 2,
        "options": [
            "for n in nums[:]:",
            "for n in range(nums):",
            "for n in set(nums + 1):",
        ],
        "correct_fix": "for n in nums[:]:",
        "explanation": "Iterating over a shallow copy `nums[:]` avoids skipping elements when removing items.",
    },
    {
        "id": "bughunt-7",
        "level": 7,
        "title": "Level 7: Late Binding in Lambda Loop",
        "topic": "Functions",
        "difficulty": "Advanced",
        "xp": 85,
        "lines": [
            "funcs = []",
            "for i in range(3):",
            "    funcs.append(lambda: i)",
            "print([f() for f in funcs])",
        ],
        "bug_line": 3,
        "options": [
            "    funcs.append(lambda i=i: i)",
            "    funcs.append(lambda: i + 1)",
            "    funcs.append(def(): return i)",
        ],
        "correct_fix": "    funcs.append(lambda i=i: i)",
        "explanation": "Default arg `i=i` captures the current loop value instead of all lambdas reading the final `i` (`2`).",
    },
    {
        "id": "bughunt-8",
        "level": 8,
        "title": "Level 8: Shallow Copy Nested List",
        "topic": "Lists, tuples, sets and dictionaries",
        "difficulty": "Advanced",
        "xp": 90,
        "lines": [
            "import copy",
            "grid = [[1, 2], [3, 4]]",
            "clone = grid.copy()",
            "clone[0][0] = 99",
        ],
        "bug_line": 3,
        "options": [
            "clone = copy.deepcopy(grid)",
            "clone = list(grid)",
            "clone = grid[:]",
        ],
        "correct_fix": "clone = copy.deepcopy(grid)",
        "explanation": "`.copy()` and `[:]` only copy the outer list; `copy.deepcopy(grid)` clones inner lists too.",
    },
]


OUTPUT_ARCADE_CARDS: list[dict[str, Any]] = [
    {
        "id": "out-1",
        "level": "Level 1: Beginner",
        "title": "Slice Step",
        "code": "word = 'PYTHON'\nprint(word[1:5:2])",
        "options": ["YH", "YTO", "PT", "HN"],
        "answer": "YH",
        "explanation": "Indices 1 ('Y') and 3 ('H') are selected before stopping at index 5.",
    },
    {
        "id": "out-2",
        "level": "Level 1: Beginner",
        "title": "Boolean Short-Circuit",
        "code": "x = 0 or 'PyMentor'\nprint(x)",
        "options": ["0", "True", "PyMentor", "False"],
        "answer": "PyMentor",
        "explanation": "`0` is falsy, so `or` returns the right-hand truthy value `'PyMentor'`.",
    },
    {
        "id": "out-3",
        "level": "Level 1: Beginner",
        "title": "String Multiplication",
        "code": "print('Py' * 2 + '!')",
        "options": ["PyPy!", "Py2!", "Error", "Py!Py!"],
        "answer": "PyPy!",
        "explanation": "`'Py' * 2` repeats the string twice (`'PyPy'`), then `+ '!'` appends `'!'`.",
    },
    {
        "id": "out-4",
        "level": "Level 2: Intermediate",
        "title": "Shared List Reference",
        "code": "a = [1, 2]\nb = a\nb.append(3)\nprint(len(a))",
        "options": ["2", "3", "1", "Error"],
        "answer": "3",
        "explanation": "`b = a` copies the reference, not the list, so appending to `b` mutates `a` too.",
    },
    {
        "id": "out-5",
        "level": "Level 2: Intermediate",
        "title": "Dict Comprehension",
        "code": "d = {k: k * 2 for k in [1, 2, 3]}\nprint(d[2])",
        "options": ["2", "4", "6", "KeyError"],
        "answer": "4",
        "explanation": "Key `2` maps to `2 * 2`, which is `4`.",
    },
    {
        "id": "out-6",
        "level": "Level 2: Intermediate",
        "title": "Tuple Unpacking",
        "code": "a, *b = [10, 20, 30, 40]\nprint(len(b))",
        "options": ["1", "2", "3", "4"],
        "answer": "3",
        "explanation": "`a` gets `10`, and `*b` collects the remaining 3 items `[20, 30, 40]`.",
    },
    {
        "id": "out-7",
        "level": "Level 3: Advanced",
        "title": "Loop Else Clause",
        "code": "for i in range(3):\n    if i == 5:\n        break\nelse:\n    print('clean')",
        "options": ["clean", "5", "Nothing", "Error"],
        "answer": "clean",
        "explanation": "A `for ... else` block runs whenever the loop finishes without hitting `break`.",
    },
    {
        "id": "out-8",
        "level": "Level 3: Advanced",
        "title": "Generator Exhaustion",
        "code": "g = (x for x in [1, 2])\nprint(sum(g), sum(g))",
        "options": ["3 3", "3 0", "0 0", "Error"],
        "answer": "3 0",
        "explanation": "A generator can only be consumed once; the second `sum(g)` sees an empty iterator (`0`).",
    },
    {
        "id": "out-9",
        "level": "Level 3: Advanced",
        "title": "Chained Comparison",
        "code": "print(1 < 2 < 3, 1 < 3 < 2)",
        "options": ["True False", "True True", "False False", "Error"],
        "answer": "True False",
        "explanation": "Python chains comparisons: `1 < 2 and 2 < 3` is `True`, while `1 < 3 and 3 < 2` is `False`.",
    },
]


SCRAMBLE_PUZZLES: list[dict[str, Any]] = [
    {
        "id": "scramble-1",
        "level": 1,
        "difficulty": "Beginner",
        "title": "Level 1: Palindrome Checker",
        "goal": "Order the lines to check if a string reads the same backwards.",
        "xp": 50,
        "correct_lines": [
            "def is_palindrome(text):",
            "    cleaned = text.lower().strip()",
            "    return cleaned == cleaned[::-1]",
        ],
        "shuffled_lines": [
            "    return cleaned == cleaned[::-1]",
            "def is_palindrome(text):",
            "    cleaned = text.lower().strip()",
        ],
    },
    {
        "id": "scramble-2",
        "level": 2,
        "difficulty": "Beginner",
        "title": "Level 2: Safe Division",
        "goal": "Order the lines to divide two numbers safely without crashing on zero.",
        "xp": 55,
        "correct_lines": [
            "def safe_divide(a, b):",
            "    if b == 0:",
            "        return 0",
            "    return a / b",
        ],
        "shuffled_lines": [
            "        return 0",
            "    return a / b",
            "def safe_divide(a, b):",
            "    if b == 0:",
        ],
    },
    {
        "id": "scramble-3",
        "level": 3,
        "difficulty": "Intermediate",
        "title": "Level 3: Count Vowels",
        "goal": "Order the lines to count vowels in a word.",
        "xp": 60,
        "correct_lines": [
            "def count_vowels(word):",
            "    total = 0",
            "    for ch in word.lower():",
            "        if ch in 'aeiou':",
            "            total += 1",
            "    return total",
        ],
        "shuffled_lines": [
            "    for ch in word.lower():",
            "    return total",
            "def count_vowels(word):",
            "            total += 1",
            "    total = 0",
            "        if ch in 'aeiou':",
        ],
    },
    {
        "id": "scramble-4",
        "level": 4,
        "difficulty": "Intermediate",
        "title": "Level 4: Word Frequency Counter",
        "goal": "Order the lines to count how many times each word appears.",
        "xp": 70,
        "correct_lines": [
            "def word_counts(words):",
            "    counts = {}",
            "    for w in words:",
            "        counts[w] = counts.get(w, 0) + 1",
            "    return counts",
        ],
        "shuffled_lines": [
            "    for w in words:",
            "    return counts",
            "        counts[w] = counts.get(w, 0) + 1",
            "def word_counts(words):",
            "    counts = {}",
        ],
    },
    {
        "id": "scramble-5",
        "level": 5,
        "difficulty": "Advanced",
        "title": "Level 5: Flatten Nested List",
        "goal": "Order the lines to flatten a 2D list into a single 1D list.",
        "xp": 80,
        "correct_lines": [
            "def flatten(matrix):",
            "    result = []",
            "    for row in matrix:",
            "        result.extend(row)",
            "    return result",
        ],
        "shuffled_lines": [
            "        result.extend(row)",
            "def flatten(matrix):",
            "    return result",
            "    for row in matrix:",
            "    result = []",
        ],
    },
    {
        "id": "scramble-6",
        "level": 6,
        "difficulty": "Advanced",
        "title": "Level 6: Simple Decorator",
        "goal": "Order the lines to build a decorator that logs before calling `fn`.",
        "xp": 95,
        "correct_lines": [
            "def log_call(fn):",
            "    def wrapper(*args, **kwargs):",
            "        print('Calling', fn.__name__)",
            "        return fn(*args, **kwargs)",
            "    return wrapper",
        ],
        "shuffled_lines": [
            "        return fn(*args, **kwargs)",
            "    return wrapper",
            "def log_call(fn):",
            "        print('Calling', fn.__name__)",
            "    def wrapper(*args, **kwargs):",
        ],
    },
]


BLITZ_CARDS: list[dict[str, Any]] = [
    {"id": "blitz-1", "level": "Level 1: Beginner", "prompt": "Define a function: `___ greet(name):`", "answer": "def"},
    {"id": "blitz-2", "level": "Level 1: Beginner", "prompt": "Check membership: `if 'a' ___ 'cat':`", "answer": "in"},
    {"id": "blitz-3", "level": "Level 1: Beginner", "prompt": "Branch after `if`: `___ x > 0:`", "answer": "elif"},
    {"id": "blitz-4", "level": "Level 1: Beginner", "prompt": "Exit a loop early: `if found: ___`", "answer": "break"},
    {"id": "blitz-5", "level": "Level 1: Beginner", "prompt": "Empty placeholder block: `def todo(): ___`", "answer": "pass"},
    {"id": "blitz-6", "level": "Level 2: Intermediate", "prompt": "Anonymous 1-line function: `sq = ___ x: x * x`", "answer": "lambda"},
    {"id": "blitz-7", "level": "Level 2: Intermediate", "prompt": "Handle an error block: `try: ... ___ ValueError:`", "answer": "except"},
    {"id": "blitz-8", "level": "Level 2: Intermediate", "prompt": "Reverse a list with slicing: `nums[___]`", "answer": "::-1"},
    {"id": "blitz-9", "level": "Level 2: Intermediate", "prompt": "Get index and value in a loop: `for i, v in ___(items):`", "answer": "enumerate"},
    {"id": "blitz-10", "level": "Level 2: Intermediate", "prompt": "Open a file safely: `___ open('a.txt') as f:`", "answer": "with"},
    {"id": "blitz-11", "level": "Level 3: Advanced", "prompt": "Produce values lazily from a generator: `___ item`", "answer": "yield"},
    {"id": "blitz-12", "level": "Level 3: Advanced", "prompt": "Trigger a custom exception: `___ ValueError('bad')`", "answer": "raise"},
    {"id": "blitz-13", "level": "Level 3: Advanced", "prompt": "Modify an outer-scope non-global variable: `___ count`", "answer": "nonlocal"},
    {"id": "blitz-14", "level": "Level 3: Advanced", "prompt": "Call parent class constructor: `___().__init__()`", "answer": "super"},
    {"id": "blitz-15", "level": "Level 3: Advanced", "prompt": "Declare a coroutine function: `___ def fetch():`", "answer": "async"},
]


ESCAPE_MISSIONS: dict[str, dict[str, Any]] = {
    "Level 1: Rookie Server": {
        "id": "escape-level-1",
        "xp": 100,
        "stages": [
            {
                "stage": 1,
                "door": "Door 1: Authentication Gate",
                "story": "The server terminal asks for a valid Python condition to unlock the badge reader.",
                "question": "Which expression checks if `pin` is BOTH an `int` AND equal to `4242`?",
                "options": [
                    "isinstance(pin, int) and pin == 4242",
                    "type(pin) = int & pin = 4242",
                    "pin is int or pin == 4242",
                ],
                "answer": "isinstance(pin, int) and pin == 4242",
                "explanation": "`isinstance(pin, int)` checks the type and `==` compares the value.",
            },
            {
                "stage": 2,
                "door": "Door 2: Loop Vault",
                "story": "A keypad displays: `total = 0; for i in range(1, 5): total += i`.",
                "question": "What code unlocks the vault?",
                "options": ["10", "15", "6", "4"],
                "answer": "10",
                "explanation": "`range(1, 5)` yields `1, 2, 3, 4`, whose sum is `10`.",
            },
            {
                "stage": 3,
                "door": "Door 3: Data Structure Maze",
                "story": "You need to remove duplicate firewall IPs and check membership in O(1) time.",
                "question": "Which Python data structure fits best?",
                "options": ["set", "list", "tuple", "str"],
                "answer": "set",
                "explanation": "A `set` stores unique items and supports O(1) average-time `in` lookups.",
            },
            {
                "stage": 4,
                "door": "Door 4: Final Boss — Exception Override",
                "story": "The core server is about to crash on missing config keys!",
                "question": "Which snippet safely reads `config['port']` with fallback `8501`?",
                "options": [
                    "config.get('port', 8501)",
                    "config['port' or 8501]",
                    "config.find('port', 8501)",
                ],
                "answer": "config.get('port', 8501)",
                "explanation": "`dict.get(key, default)` returns `8501` instead of raising `KeyError`.",
            },
        ],
    },
    "Level 2: Core Database": {
        "id": "escape-level-2",
        "xp": 140,
        "stages": [
            {
                "stage": 1,
                "door": "Door 1: File Lock",
                "story": "A log file stayed locked after an exception in legacy code.",
                "question": "Which statement guarantees the file closes even if an error occurs?",
                "options": [
                    "with open('db.log') as f:",
                    "f = open('db.log'); f.close()",
                    "open('db.log', auto_close=True)",
                ],
                "answer": "with open('db.log') as f:",
                "explanation": "A `with` context manager automatically closes the file on exit or exception.",
            },
            {
                "stage": 2,
                "door": "Door 2: Tuple Shield",
                "story": "Database coordinates `(lat, lon)` must never be modified accidentally.",
                "question": "Which type enforces immutability?",
                "options": ["tuple", "list", "dict", "set"],
                "answer": "tuple",
                "explanation": "Tuples cannot be mutated after creation.",
            },
            {
                "stage": 3,
                "door": "Door 3: Comprehension Gate",
                "story": "Filter `[1, -2, 3, -4]` to keep only positive squares.",
                "question": "Which list comprehension produces `[1, 9]`?",
                "options": [
                    "[x * x for x in nums if x > 0]",
                    "[x * x if x > 0 for x in nums]",
                    "[for x in nums: x * x if x > 0]",
                ],
                "answer": "[x * x for x in nums if x > 0]",
                "explanation": "Filter `if` goes at the end of a comprehension when excluding items.",
            },
            {
                "stage": 4,
                "door": "Door 4: Final Boss — Unpacking",
                "story": "The database returns `(200, 'OK', {'rows': 5})`.",
                "question": "How do you capture `status` and ignore the rest cleanly?",
                "options": [
                    "status, *_ = response",
                    "status = response.pop(0)",
                    "status, _ = response",
                ],
                "answer": "status, *_ = response",
                "explanation": "`*_` absorbs any remaining elements during tuple unpacking.",
            },
        ],
    },
    "Level 3: Production Kernel": {
        "id": "escape-level-3",
        "xp": 180,
        "stages": [
            {
                "stage": 1,
                "door": "Door 1: Memory Leak",
                "story": "Loading 10 million rows at once crashed RAM.",
                "question": "What keyword lets a function stream one row at a time?",
                "options": ["yield", "return", "break", "async"],
                "answer": "yield",
                "explanation": "`yield` creates a lazy generator instead of building the full list in memory.",
            },
            {
                "stage": 2,
                "door": "Door 2: Sorting Key",
                "story": "Sort `users = [{'name': 'A', 'age': 30}, {'name': 'B', 'age': 20}]` by age.",
                "question": "Which call sorts ascending by `age`?",
                "options": [
                    "sorted(users, key=lambda u: u['age'])",
                    "users.sort('age')",
                    "sorted(users, by='age')",
                ],
                "answer": "sorted(users, key=lambda u: u['age'])",
                "explanation": "`sorted(..., key=...)` extracts the comparison value for each dictionary.",
            },
            {
                "stage": 3,
                "door": "Door 3: Try / Else / Finally",
                "story": "You only want to commit a transaction if NO exception happened in `try`.",
                "question": "Which block runs only when `try` succeeds without raising?",
                "options": ["else", "finally", "except", "ensure"],
                "answer": "else",
                "explanation": "In `try/except/else/finally`, `else` runs only if `try` had no exceptions.",
            },
            {
                "stage": 4,
                "door": "Door 4: Final Boss — Equality Trap",
                "story": "Two separate config dicts have identical keys and values.",
                "question": "What does `d1 == d2, d1 is d2` evaluate to?",
                "options": ["(True, False)", "(True, True)", "(False, False)", "(False, True)"],
                "answer": "(True, False)",
                "explanation": "`==` checks value equality (`True`), while `is` checks object identity (`False`).",
            },
        ],
    },
}

# Backwards-compatible alias for Level 1 stages
ESCAPE_STAGES: list[dict[str, Any]] = ESCAPE_MISSIONS["Level 1: Rookie Server"]["stages"]


PYWORDLE_LEVELS: dict[str, list[str]] = {
    "Level 1: Basics": ["WHILE", "PRINT", "BREAK", "RANGE", "FALSE"],
    "Level 2: OOP & Data": ["CLASS", "TUPLE", "SUPER", "SLICE", "INDEX"],
    "Level 3: Advanced": ["YIELD", "ASYNC", "AWAIT", "RAISE", "MATCH"],
}

PYWORDLE_WORDS: list[str] = [w for words in PYWORDLE_LEVELS.values() for w in words]


def evaluate_bug_hunt(level: dict[str, Any], picked_line: int, picked_fix: str) -> dict[str, Any]:
    """Check whether both the buggy line and fix match."""
    line_ok = int(picked_line) == int(level["bug_line"])
    fix_ok = picked_fix.strip() == level["correct_fix"]
    passed = line_ok and fix_ok
    return {
        "passed": passed,
        "line_ok": line_ok,
        "fix_ok": fix_ok,
        "explanation": level["explanation"],
    }


def evaluate_scramble(puzzle: dict[str, Any], current_lines: list[str]) -> bool:
    """Return True if the reordered lines match the target solution."""
    return list(current_lines) == list(puzzle["correct_lines"])


def score_pywordle_guess(secret: str, guess: str) -> list[tuple[str, str]]:
    """Return per-letter Wordle status ('green', 'yellow', 'gray') for a 5-letter guess."""
    secret = secret.upper()
    guess = guess.upper()
    statuses = ["gray"] * len(secret)
    remaining: dict[str, int] = {}

    for i, ch in enumerate(secret):
        if i < len(guess) and guess[i] == ch:
            statuses[i] = "green"
        else:
            remaining[ch] = remaining.get(ch, 0) + 1

    for i, ch in enumerate(guess):
        if i < len(secret) and statuses[i] == "gray" and remaining.get(ch, 0) > 0:
            statuses[i] = "yellow"
            remaining[ch] -= 1

    return [(guess[i], statuses[i]) for i in range(min(len(guess), len(secret)))]
