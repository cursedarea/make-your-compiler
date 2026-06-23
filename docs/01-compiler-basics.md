# 01 — Compiler Basics

Before writing any code, understand what you're actually building.

## What a compiler does

A compiler is a program that translates source code written in one language into another form —
machine code, bytecode, or another language. Every compiler, no matter how complex (GCC, LLVM, V8, rustc),
breaks the job into the same pipeline:

```
┌──────────┐    ┌─────────┐    ┌────────┐    ┌─────────┐    ┌──────────┐
│  Source  │ →  │  Lexer  │ →  │ Parser │ →  │ Codegen │ →  │ Run / VM │
│   text   │    │(tokens) │    │ (AST)  │    │(bytecode)│   │ (output) │
└──────────┘    └─────────┘    └────────┘    └─────────┘    └──────────┘
```

### Stage 1 — Lexer (Tokenizer / Scanner)
Reads raw text character by character and groups it into **tokens**: the smallest meaningful units.
`let x = 5 + 3;` becomes tokens like `LET`, `IDENT(x)`, `EQUALS`, `NUMBER(5)`, `PLUS`, `NUMBER(3)`, `SEMI`.
This throws away whitespace and comments and catches things like unterminated strings.

### Stage 2 — Parser
Reads the token stream and checks it against the language's **grammar** (its rules of valid sentence
structure), building an **Abstract Syntax Tree (AST)** — a tree representing the program's structure.
`x = 5 + 3` becomes a tree: `Assign(x, BinOp(+, 5, 3))`. This is where syntax errors are caught
("expected ';' but found '}'").

### Stage 3 — Semantic Analysis (optional but important)
Walks the AST checking things the grammar can't express: is this variable declared before use?
Do these types match? Many simple compilers (including this one) fold lightweight checks into codegen
rather than having a separate pass — real compilers (e.g. for typed languages) usually have a dedicated phase.

### Stage 4 — Code Generation
Walks the AST and emits output — either real machine instructions, or (much simpler, and what we do here)
**bytecode** for a small virtual machine. Bytecode generation is the standard way to learn this stage
because you don't need to know any real CPU's instruction set.

### Stage 5 — Execution
Either the generated machine code runs directly on the CPU, or — in our case — a small **interpreter loop
(the VM)** reads the bytecode instructions one at a time and executes them on a stack.

## Why bytecode + a VM, not real machine code?

Generating x86 or ARM machine code directly is a rabbit hole of calling conventions, registers, and OS
ABI details that has nothing to do with learning how compilers work. A stack-based bytecode VM (the same
approach Python, the JVM, and the CLR use internally) teaches you the *real* codegen and execution model
with none of that overhead. Once you understand this pipeline, retargeting to real machine code, or to
LLVM IR, is a matter of swapping Stage 4 and 5 — Stages 1–3 barely change.

## The pipeline in this repo, concretely

| Stage | File | Input | Output |
|---|---|---|---|
| Lexer | `src/lexer.py` | raw `.mini` source string | list of `Token` objects |
| Parser | `src/parser.py` | list of tokens | AST (`Program` node tree from `ast_nodes.py`) |
| Codegen | `src/codegen.py` | AST | list of bytecode instructions |
| VM | `src/vm.py` | bytecode instructions | program output (side effects of `print`) |

Read `docs/02` onward to build each one.
