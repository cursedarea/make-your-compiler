# 🍒 MiniLang Compiler — Build Your Own Compiler (With AI & Without AI)

[![Tests](https://github.com/cursedarea/make-your-compiler/actions/workflows/ci.yml/badge.svg)](https://github.com/cursedarea/make-your-compiler/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Playground](https://img.shields.io/badge/%F0%9F%8E%AE%20playground-live-ff4d6d.svg)](https://cursedarea.github.io/make-your-compiler/playground/)

A complete, working compiler for a tiny language called **MiniLang**, built from scratch in Python.
This repo doubles as a **teaching guide**: it shows the exact steps to build a compiler *manually*
(understanding every line yourself) and the exact steps to build the same compiler *with AI assistance*
(using prompts effectively, while still verifying and understanding the output).

```
source code  →  Lexer  →  Tokens  →  Parser  →  AST  →  Codegen  →  Bytecode  →  VM  →  Output
```

## 🖥️ Demo

![MiniLang compiler running hello.mini and fib.mini](docs/demo.svg)

## 🎮 Browser Playground

Try MiniLang right in your browser — no install needed:
**[Open the MiniLang Playground →](https://cursedarea.github.io/make-your-compiler/playground/)**

The playground ([`docs/playground/`](docs/playground/)) is the same lexer → parser → codegen → VM pipeline ported to JavaScript, so it runs entirely client-side.

## Why this exists

Most "build a compiler" tutorials are either too academic (dragon book theory, no runnable code)
or too shallow (a calculator that adds two numbers). This repo gives you a **real, runnable pipeline**
with all five classic compiler stages, plus two parallel guides:

| Track | Folder | What it teaches |
|---|---|---|
| 🛠️ Without AI | `docs/02-*.md` to `docs/05-*.md` | How to design and hand-write each stage yourself |
| 🤖 With AI | `docs/06-*.md` to `docs/08-*.md` | How to use AI tools to generate, review, and harden each stage |

The actual compiler code in `src/` is the same either way — the **process** of building it is what differs.

## Repo structure

```
make-your-compiler/
├── README.md                  ← you are here
├── LICENSE
├── .gitignore
├── docs/
│   ├── index.html                     Docs landing page (GitHub Pages)
│   ├── playground/                    Browser playground (HTML + JS port of the compiler)
│   │   ├── index.html
│   │   └── minilang.js
│   ├── demo.svg                       Terminal demo preview (real output)
│   ├── 01-compiler-basics.md          What a compiler actually is, the 5 stages
│   ├── 02-without-ai-lexer.md         Hand-writing the lexer
│   ├── 03-without-ai-parser-ast.md    Hand-writing the parser + AST
│   ├── 04-without-ai-codegen-vm.md    Hand-writing the bytecode compiler + VM
│   ├── 05-without-ai-putting-together.md   Wiring it all together + testing
│   ├── 06-with-ai-overview.md         Strategy for using AI to build a compiler
│   ├── 07-with-ai-prompts.md          The actual prompts, stage by stage
│   ├── 08-with-ai-testing-debugging.md  How to verify AI-generated compiler code
│   └── 09-next-steps.md               Where to go from here (functions, types, LLVM, etc.)
├── src/
│   ├── lexer.py        Stage 1: source text → tokens
│   ├── ast_nodes.py     AST node definitions
│   ├── parser.py        Stage 2: tokens → AST
│   ├── codegen.py       Stage 3: AST → bytecode
│   ├── vm.py            Stage 4: bytecode → execution
│   └── compiler.py      Glue: ties all stages together, CLI entry point
├── examples/
│   ├── hello.mini
│   ├── loop.mini
│   └── fib.mini
├── prompts/
│   └── ai_prompts_used.md   Exact prompt log used to build this with an AI assistant
└── tests/
    └── test_compiler.py
```

## Quick start

```bash
git clone https://github.com/cursedarea/make-your-compiler.git
cd make-your-compiler
python3 src/compiler.py examples/hello.mini
```

Expected output:
```
5
8
```

## The language: MiniLang

A tiny C-like language, just enough to exercise every compiler stage:

```c
let x = 5;
let y = x + 3;
print y;

if (y > 5) {
    print 1;
} else {
    print 0;
}

while (x > 0) {
    print x;
    x = x - 1;
}
```

Supported: integer arithmetic (`+ - * /`), comparisons (`> < == >= <= !=`), variables (`let`, assignment),
`print`, `if/else`, `while`. No functions yet — see `docs/09-next-steps.md` for how to extend it.

## How to use this repo

1. Read `docs/01-compiler-basics.md` first, regardless of which track you pick.
2. Pick a track (or do both — that's the point):
   - Want to deeply understand compilers? Follow `docs/02` → `05`, writing the code yourself before looking at `src/`.
   - Want to see how to use AI effectively as a force-multiplier? Follow `docs/06` → `08` and read `prompts/ai_prompts_used.md`.
3. Run the tests: `python3 -m pytest tests/` (or `python3 tests/test_compiler.py` if you don't have pytest).
4. Push this to your own GitHub repo (see below).

## Pushing this to your GitHub

```bash
cd make-your-compiler
git init
git add .
git commit -m "Initial commit: MiniLang compiler + build guide"
git branch -M main
git remote add origin https://github.com/<your-username>/<your-repo-name>.git
git push -u origin main
```

## License

MIT — see `LICENSE`. Use this for learning, teaching, or as a starting point for your own language.
