# 06 — With AI: Strategy for Building a Compiler With AI Assistance

The goal of this track is not "paste one prompt, get a compiler." It's using AI the way an experienced
engineer would use a very fast pair-programmer: one stage at a time, with you reviewing and testing
every piece before moving to the next. Compilers are unusually easy to silently get wrong (off-by-one
jump targets, wrong operator precedence) because broken code can still run, just produce wrong answers —
so verification matters more here than in most domains.

## Core principles

1. **Decompose before you prompt.** Use the same five-stage breakdown from `docs/01`. Never ask for
   "a compiler for this language" in one shot — ask for the lexer, review it, then the parser, etc.
2. **Give the AI the grammar, not just examples.** Write the EBNF grammar yourself first (see
   `docs/03-without-ai-parser-ast.md` Step 1) and hand it to the AI as ground truth. This eliminates an
   entire category of ambiguity bugs where the AI guesses at precedence or associativity.
3. **Ask for tests alongside code, every time.** A prompt for a lexer should always also ask for a
   small test harness with 5–10 example inputs and expected token lists.
4. **Review every diff like a colleague's PR.** Read line by line. If you can't explain why a line of
   generated code is there, ask the AI to explain it before accepting it — don't just trust it because
   it runs.
5. **Use AI for the tedious parts, write the tricky parts yourself (or rewrite after).** Token
   definitions and the VM's fetch-execute loop are mechanical — great for AI. Jump-patching logic for
   `if`/`while` is the part most likely to have subtle bugs — review it with extra scrutiny, or write
   it yourself and ask AI only to review.
6. **Keep a prompt log.** `prompts/ai_prompts_used.md` in this repo is exactly that: the real prompts
   used stage by stage, plus what had to be corrected. Keeping this log makes the process repeatable
   and is genuinely useful documentation for anyone reading your repo later.

## A realistic workflow

```
1. Write the grammar by hand (15 min, see docs/03)
2. Prompt AI: "write a lexer for this grammar" + paste grammar + token list
3. Review output, run it against 5 manual test cases
4. Prompt AI: "write a recursive-descent parser for this grammar, given this Token class" + paste lexer
5. Review output — check precedence is correct by testing `2 + 3 * 4` parses as `2 + (3 * 4)`
6. Prompt AI: "write a bytecode compiler for this AST, using this instruction set" + paste AST classes
7. Manually trace through the jump-patching logic for one if/else and one while example
8. Prompt AI: "write a stack-based VM that executes this instruction set" + paste opcode list
9. Wire stages together yourself (glue code is simple enough not to need AI)
10. Ask AI to generate edge-case tests you might not have thought of (empty programs, deeply
    nested expressions, division by zero)
```

## What AI is good at here

- Boilerplate: token classes, AST node classes, the VM's instruction dispatch table.
- Generating test cases and edge cases you might not think of yourself.
- Explaining unfamiliar algorithms (e.g. "explain precedence climbing with an example").
- Catching certain classes of bugs when you paste code and ask "review this for bugs."

## What AI is unreliable at here

- Getting jump-target arithmetic right on the first try for nested control flow (test it).
- Knowing the exact precedence/associativity you intend unless you give it the grammar explicitly.
- Recognizing when generated code looks plausible but produces wrong output for some specific input —
  this is exactly why every stage needs its own tests before you move to the next.

Continue to `docs/07-with-ai-prompts.md` for the literal prompts used to build this repo's compiler,
and `docs/08-with-ai-testing-debugging.md` for how to verify AI output systematically.
