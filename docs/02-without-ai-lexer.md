# 02 — Without AI: Hand-Writing the Lexer

Goal: turn a string like `"let x = 5 + 3;"` into a flat list of tokens.

## Step 1 — Define your token types

Before writing any scanning logic, list every kind of token your language needs. For MiniLang:

- Keywords: `let`, `print`, `if`, `else`, `while`
- Identifiers: `x`, `count`, `total`
- Numbers: `5`, `42`
- Operators: `+ - * / = == != > < >= <= ! ( ) { } ;`

Write these down as an enum or a set of string constants first. Skipping this step is the #1 reason
hand-written lexers get messy — you end up inventing token kinds halfway through the parser.

## Step 2 — Decide your scanning strategy

The simplest correct approach is a single `pos` index into the source string, plus a loop that:

1. Skips whitespace.
2. Looks at the character at `pos`.
3. Decides what kind of token starts here based on that one character (digit → number, letter → identifier/keyword, `+`/`-`/etc → operator).
4. Consumes as many characters as belong to that token (e.g. keep reading digits for a number).
5. Appends a `Token` and advances `pos` past what it consumed.
6. Repeats until `pos` reaches the end, then appends an `EOF` token.

## Step 3 — Handle multi-character operators correctly

A classic bug: scanning `=` greedily without checking the next character also matches the first
character of `==`. Always check longer operators first: when you see `=`, peek at the next character —
if it's also `=`, consume both and emit `EQ`; otherwise emit `ASSIGN` for the single `=`.

## Step 4 — Distinguish keywords from identifiers

Read a full identifier (letters/digits/underscore) first, *then* check if that string matches a keyword
list (`let`, `if`, `else`, `while`, `print`). If it matches, emit a keyword token; otherwise emit `IDENT`.
Never try to detect keywords character-by-character — read the whole word, then look it up.

## Step 5 — Track line numbers

Every token should carry the line number it came from. This costs almost nothing to add at this stage
and saves enormous pain later when reporting syntax errors ("unexpected token on line 14").

## Step 6 — Test the lexer in isolation

Before writing the parser, write a tiny script that just prints the token list for a few sample programs
and eyeball it. Catching lexer bugs here is far easier than debugging them through parser error messages.

```python
from lexer import Lexer
tokens = Lexer("let x = 5 + 3;").tokenize()
for t in tokens:
    print(t)
```

## What to look at

Once you've written your own version, compare it against `src/lexer.py` in this repo. Don't copy it
before trying — the value is in writing the character-by-character logic yourself at least once.
