# 05 — Without AI: Putting It All Together

## Step 1 — Write the glue script

`compiler.py` should do nothing but wire the stages together and handle the CLI:

```python
source = open(sys.argv[1]).read()
tokens = Lexer(source).tokenize()
ast = Parser(tokens).parse()
instructions = CodeGenerator().generate(ast)
VM().run(instructions)
```

Keep this file thin. If you find yourself adding real logic here instead of in one of the four
stage files, that logic belongs in the stage, not the glue.

## Step 2 — Build a test program library

Write `.mini` example programs that exercise each feature: arithmetic, comparisons, `if/else`,
`while`, nested blocks. This repo's `examples/` folder has three; add your own as you extend
the language.

## Step 3 — Write automated tests

For each example, hand-compute the expected output, then assert the VM's actual printed output
matches. See `tests/test_compiler.py` for the pattern: capture stdout, run the pipeline, compare.

## Step 4 — Add error handling at each boundary

- Lexer: unterminated tokens, unrecognized characters → raise with line number.
- Parser: unexpected token → raise with line number and what was expected.
- Codegen: reference to undeclared variable → raise (or, if you want to learn semantic analysis,
  add a separate pass that checks all variable uses against declarations before codegen runs).
- VM: division by zero → raise a clear runtime error rather than crashing with a Python traceback.

## Step 5 — Profile what you actually understand

After finishing, go back through `src/` without looking at the docs and explain out loud (or in
writing) what every function does and why. If there's a stage you can't explain, that's the one
to rebuild from scratch a second time — the goal of the "without AI" track is durable understanding,
not just a working binary.

## Common bugs to watch for

- Off-by-one errors in jump-patching (patching to the wrong instruction index).
- Forgetting operand order for non-commutative ops (`SUB`, `DIV`) — for `a - b`, push `a` then `b`,
  and `SUB` must compute `a - b`, not `b - a`.
- Mutating a shared "current variables" dict across recursive calls when implementing scoping
  (not an issue in MiniLang since it has no functions, but matters the moment you add them).
