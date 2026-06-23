# 03 — Without AI: Hand-Writing the Parser + AST

Goal: turn the token list into a tree that represents the program's structure.

## Step 1 — Write the grammar first, on paper

Before any code, write down the grammar in a simple notation (EBNF-style). For MiniLang:

```
program     := statement*
statement   := letStmt | printStmt | ifStmt | whileStmt | assignStmt
letStmt     := "let" IDENT "=" expr ";"
printStmt   := "print" expr ";"
ifStmt      := "if" "(" expr ")" block ("else" block)?
whileStmt   := "while" "(" expr ")" block
assignStmt  := IDENT "=" expr ";"
block       := "{" statement* "}"
expr        := comparison
comparison  := term (("==" | "!=" | ">" | "<" | ">=" | "<=") term)*
term        := factor (("+" | "-") factor)*
factor      := primary (("*" | "/") primary)*
primary     := NUMBER | IDENT | "(" expr ")"
```

This grammar already encodes operator precedence: `expr` calls `comparison`, which calls `term`
(handles `+ -`), which calls `factor` (handles `* /`), which calls `primary`. Lower-precedence
operations wrap higher-precedence ones — this is the standard trick for precedence climbing
without needing a table-driven parser.

## Step 2 — Define your AST node types first

In `ast_nodes.py`, define one small class per grammar rule that produces a node: `Let`, `Print`, `If`,
`While`, `Assign`, `BinOp`, `Number`, `Var`. Keep them as plain data holders (no logic) — this keeps
the parser and codegen stages cleanly separated.

## Step 3 — Write a recursive-descent parser, one rule at a time

Each grammar rule becomes one method. The pattern is mechanical:

```python
def comparison(self):
    left = self.term()
    while self.current().type in ("EQ", "NEQ", "GT", "LT", "GTE", "LTE"):
        op = self.advance()
        right = self.term()
        left = BinOp(op, left, right)
    return left
```

Build it bottom-up: write and test `primary()` first (numbers, identifiers, parens), then `factor()`,
then `term()`, then `comparison()`, then statements, then `program()`. Testing each layer before
moving to the next means bugs are localized to one method.

## Step 4 — Implement `expect()` / error recovery

You need a helper that checks the current token matches what the grammar expects, and raises a clear
syntax error (with line number) if not:

```python
def expect(self, token_type):
    if self.current().type != token_type:
        raise SyntaxError(f"Expected {token_type}, got {self.current().type} on line {self.current().line}")
    return self.advance()
```

Every `letStmt`, `printStmt`, etc. should call `expect()` for the literal tokens in the grammar
(`"let"`, `";"`, `"("`, etc.) — this is what catches malformed programs.

## Step 5 — Test against increasingly complex programs

Start with `let x = 5;`, then `print x + 3;`, then nested `if`/`while`, then a program combining
everything. Print the AST (a simple `repr` per node helps) and verify it matches what you'd expect
on paper from the grammar.

## What to look at

Compare your parser against `src/parser.py` and your node definitions against `src/ast_nodes.py`.
