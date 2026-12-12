"""Safe static Python syntax & structure analyzer.

Arbitrary code execution via subprocess is intentionally disabled because a
local subprocess with an AST blacklist does not provide OS-level sandboxing.
"""

from __future__ import annotations

import ast
from typing import Any


EXECUTION_ENABLED = False
MAX_CODE_LENGTH = 4000


def analyze_python_code(code: str) -> dict[str, Any]:
    """Parse Python code with ast.parse and summarize structure without executing it."""
    if not isinstance(code, str) or not code.strip():
        return {"ok": False, "error": "Enter some Python code to analyze.", "summary": None}
    if len(code) > MAX_CODE_LENGTH:
        return {"ok": False, "error": f"Code exceeds the {MAX_CODE_LENGTH}-character limit.", "summary": None}

    try:
        tree = ast.parse(code)
    except SyntaxError as error:
        return {
            "ok": False,
            "error": f"SyntaxError on line {error.lineno}: {error.msg}",
            "summary": None,
        }

    functions = [node.name for node in ast.walk(tree) if isinstance(node, ast.FunctionDef)]
    classes = [node.name for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]
    imports: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            imports.extend(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports.append(node.module)
    loops = sum(1 for node in ast.walk(tree) if isinstance(node, (ast.For, ast.While)))
    conditions = sum(1 for node in ast.walk(tree) if isinstance(node, ast.If))

    return {
        "ok": True,
        "error": None,
        "summary": {
            "lines": len(code.splitlines()),
            "functions": functions,
            "classes": classes,
            "imports": sorted(set(imports)),
            "loops": loops,
            "conditions": conditions,
        },
    }


def run_python_snippet(code: str, timeout: float = 0.0) -> dict[str, Any]:
    """Arbitrary execution is disabled because no OS-level sandbox is available."""
    return {
        "ok": False,
        "stdout": "",
        "stderr": (
            "Arbitrary code execution is disabled for security (a local subprocess is not "
            "an OS-level sandbox). Use the Syntax Analyzer or Output Prediction game instead."
        ),
    }
