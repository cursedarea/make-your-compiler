# 09 — Next Steps: Extending MiniLang

Once the base pipeline works end-to-end, these are ordered by difficulty:

1. **Functions** — add `func name(params) { ... }` and call expressions. Requires a call stack
   (return addresses) in the VM, and a symbol table with scoping in codegen (local vs global vars).
2. **Strings** — add a `STRING` token type, string literals, and string `+` for concatenation.
3. **Floats** — extend the lexer to recognize decimal points, and decide how your VM stack stores
   mixed int/float values.
4. **Arrays/lists** — new AST nodes for indexing (`a[0]`), new opcodes (`NEW_ARRAY`, `INDEX_GET`,
   `INDEX_SET`).
5. **A real type system** — add a semantic analysis pass (Stage 3 from `docs/01`) that walks the AST
   before codegen and rejects type mismatches.
6. **Better error messages** — track column numbers in addition to line numbers, and print the
   offending source line with a `^` pointer, the way modern compilers (rustc, clang) do.
7. **Compile to real machine code or LLVM IR** — once you're comfortable with this pipeline, look at
   `llvmlite` (Python bindings for LLVM) as a drop-in replacement for `codegen.py` + `vm.py`: instead
   of emitting your own bytecode, you emit LLVM IR and let LLVM's existing backend produce real
   machine code for your CPU.
8. **A REPL** — wrap the pipeline in a loop that reads one line at a time, useful for quick testing
   without writing `.mini` files.

## Further reading

- *Crafting Interpreters* by Robert Nystrom — free online, covers this exact tree-walking-interpreter
  and bytecode-VM approach in much more depth, in both Java and C.
- *Writing A Compiler In Go* by Thorsten Ball — same architecture, different host language, also
  covers closures and a more complete object system.
- The LLVM Kaleidoscope tutorial — once you want to target real machine code instead of a toy VM.
