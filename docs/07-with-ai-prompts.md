# 07 — With AI: The Actual Prompts, Stage by Stage

These are templates for the prompts you'd send an AI assistant for each stage. Adapt the language name,
grammar, and instruction set to your own project. The full log of what was actually used to build this
repo's compiler is in `prompts/ai_prompts_used.md`.

## Stage 1 — Lexer prompt template

```
I'm building a lexer in Python for a small language called <LANG>.
Token types needed: <list keywords, operators, literal types>.
Requirements:
- Track line numbers on every token.
- Handle multi-character operators (==, !=, >=, <=) correctly — don't match the single-char
  version first.
- Read full identifiers before checking against the keyword list.
- Raise a clear error with line number on unrecognized characters.
- Return a flat list of Token objects, ending with an EOF token.

Also write a small test script with 5 example input strings and their expected token output,
so I can verify it.
```

## Stage 2 — Parser/AST prompt template

```
Here is the grammar for <LANG> in EBNF:
<paste full grammar>

Write:
1. AST node classes (plain dataclasses, no logic) for each rule that produces a node.
2. A recursive-descent parser class that takes the token list from this Lexer (paste Token class)
   and returns the root AST node.
3. Use precedence climbing for expressions exactly per the grammar's nesting (don't add or remove
   precedence levels).
4. Raise SyntaxError with line number when the current token doesn't match what's expected.

Also write 5 test programs exercising different precedence/nesting and show the resulting AST
structure for each, so I can check operator precedence is correct before I trust it.
```

## Stage 3 — Codegen prompt template

```
Here are my AST node classes: <paste ast_nodes.py>
Here is my bytecode instruction set: <paste opcode table from docs/04>

Write a CodeGenerator class with a generate(ast) method that walks the AST and returns a flat
list of (opcode, operand) tuples.
For if/while, use the placeholder-then-patch technique: emit jump instructions with a placeholder
target, record their index, and patch the real target once it's known.
Show me, step by step in comments, how the jump targets get computed for one if/else example and
one while example — I want to verify the patching logic by hand before running anything.
```

## Stage 4 — VM prompt template

```
Here is my bytecode instruction set: <paste opcode table>

Write a stack-based VM class with a run(instructions) method: a fetch-execute loop using a program
counter, executing each opcode against a value stack and a variables dict.
Include a runtime error for division by zero and for popping from an empty stack (corrupted bytecode).
Also write a test that runs a manually-constructed instruction list (not from the compiler) for a
simple loop, so I can verify the VM in isolation.
```

## Stage 5 — Review prompt (use after every stage)

```
Review this code for bugs, specifically:
1. Off-by-one errors in any index arithmetic.
2. Operand order for non-commutative operations (subtraction, division, comparisons).
3. Cases this doesn't handle that the grammar/spec allows.
Don't fix anything yet — just list what you find with line references.
```

Asking for a *review-only* pass, separately from the generation pass, produces more careful answers
than asking the same model to both write and self-check in one go.

## Edge-case generation prompt (use before calling a stage "done")

```
Given this grammar/instruction set, list 10 edge-case test inputs that are easy to get wrong:
empty input, deeply nested expressions, operator at the very start/end, unmatched brackets, etc.
For each, tell me what the correct behavior should be.
```
