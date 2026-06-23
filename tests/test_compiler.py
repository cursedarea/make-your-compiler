"""
Tests for the MiniLang compiler pipeline.
Run with: python3 -m pytest tests/
Or standalone: python3 tests/test_compiler.py
"""

import io
import os
import sys
import contextlib

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from lexer import Lexer
from parser import Parser
from codegen import CodeGenerator
from vm import VM


def run_source(source):
    """Compile and run MiniLang source, capturing printed output as a list of ints."""
    tokens = Lexer(source).tokenize()
    ast = Parser(tokens).parse()
    instructions = CodeGenerator().generate(ast)
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        VM().run(instructions)
    return [int(line) for line in buf.getvalue().splitlines() if line.strip()]


def test_arithmetic():
    assert run_source("print 2 + 3 * 4;") == [14]
    assert run_source("print (2 + 3) * 4;") == [20]
    assert run_source("print 10 - 2 - 3;") == [5]


def test_variables():
    assert run_source("let x = 5; let y = x + 3; print y;") == [8]


def test_reassignment():
    assert run_source("let x = 1; x = x + 1; x = x + 1; print x;") == [3]


def test_comparisons():
    assert run_source("print 3 > 2;") == [1]
    assert run_source("print 3 < 2;") == [0]
    assert run_source("print 3 == 3;") == [1]
    assert run_source("print 3 != 3;") == [0]


def test_if_else_true_branch():
    assert run_source("if (1 > 0) { print 1; } else { print 0; }") == [1]


def test_if_else_false_branch():
    assert run_source("if (0 > 1) { print 1; } else { print 0; }") == [0]


def test_if_without_else():
    assert run_source("if (1 > 0) { print 99; }") == [99]
    assert run_source("if (0 > 1) { print 99; }") == []


def test_while_loop():
    src = "let x = 3; while (x > 0) { print x; x = x - 1; }"
    assert run_source(src) == [3, 2, 1]


def test_nested_if_in_while():
    src = """
    let x = 5;
    while (x > 0) {
        if (x == 3) {
            print 999;
        } else {
            print x;
        }
        x = x - 1;
    }
    """
    assert run_source(src) == [5, 4, 999, 2, 1]


def test_division_truncates():
    assert run_source("print 7 / 2;") == [3]


def test_example_files_run_without_error():
    examples_dir = os.path.join(os.path.dirname(__file__), "..", "examples")
    for filename in os.listdir(examples_dir):
        if filename.endswith(".mini"):
            with open(os.path.join(examples_dir, filename)) as f:
                source = f.read()
            run_source(source)  # should not raise


if __name__ == "__main__":
    # Allow running without pytest installed.
    test_fns = [v for k, v in list(globals().items()) if k.startswith("test_")]
    passed, failed = 0, 0
    for fn in test_fns:
        try:
            fn()
            passed += 1
            print(f"PASS: {fn.__name__}")
        except AssertionError as e:
            failed += 1
            print(f"FAIL: {fn.__name__}: {e}")
    print(f"\n{passed} passed, {failed} failed")
    sys.exit(1 if failed else 0)
