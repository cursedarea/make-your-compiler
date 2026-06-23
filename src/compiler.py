"""
Glue script: wires the four pipeline stages together and provides a CLI entry point.

Usage:
    python3 compiler.py path/to/program.mini
"""

import sys

from lexer import Lexer, LexerError
from parser import Parser, ParseError
from codegen import CodeGenerator, CodeGenError
from vm import VM, VMError


def compile_and_run(source):
    tokens = Lexer(source).tokenize()
    ast = Parser(tokens).parse()
    instructions = CodeGenerator().generate(ast)
    VM().run(instructions)


def main():
    if len(sys.argv) != 2:
        print("Usage: python3 compiler.py <file.mini>")
        sys.exit(1)

    path = sys.argv[1]
    with open(path, "r") as f:
        source = f.read()

    try:
        compile_and_run(source)
    except (LexerError, ParseError, CodeGenError, VMError) as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
