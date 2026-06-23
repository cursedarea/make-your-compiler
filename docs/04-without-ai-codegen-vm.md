# 04 — Without AI: Hand-Writing the Bytecode Compiler + VM

Goal: walk the AST and emit instructions a tiny virtual machine can execute.

## Step 1 — Design the instruction set first

List every operation your VM needs to support, before writing the codegen walker:

| Opcode | Meaning |
|---|---|
| `PUSH n` | push constant `n` onto the stack |
| `LOAD name` | push the value of variable `name` |
| `STORE name` | pop top of stack, store into variable `name` |
| `ADD` `SUB` `MUL` `DIV` | pop two, push result |
| `GT` `LT` `EQ` `NEQ` `GTE` `LTE` | pop two, push 1/0 |
| `PRINT` | pop top, print it |
| `JMP addr` | unconditional jump to instruction index `addr` |
| `JMP_IF_FALSE addr` | pop top; if falsy, jump to `addr` |
| `HALT` | stop execution |

This is a deliberately small, stack-based instruction set — the same family as JVM bytecode and
CPython bytecode, just far smaller.

## Step 2 — Walk the AST recursively, one node type at a time

Codegen is a tree walk where each node type knows how to emit itself:

- `Number(5)` → emit `PUSH 5`
- `Var(x)` → emit `LOAD x`
- `BinOp(+, left, right)` → emit codegen for `left`, then `right`, then `ADD`
- `Let(x, expr)` → emit codegen for `expr`, then `STORE x`
- `Print(expr)` → emit codegen for `expr`, then `PRINT`

Write a `compile_expr(node)` and `compile_stmt(node)` pair of functions that dispatch on node type
(a dict of `type(node) -> handler` or an `if/elif` chain both work fine at this scale).

## Step 3 — Handle control flow with placeholder jumps

This is the trickiest part for first-time compiler writers. For `if`:

1. Compile the condition expression.
2. Emit `JMP_IF_FALSE` with a placeholder address (you don't know the else-branch's start yet).
3. Compile the "then" block.
4. Emit `JMP` past the else block (another placeholder).
5. **Patch** the `JMP_IF_FALSE` placeholder to point at the current instruction index (start of else).
6. Compile the "else" block (if any).
7. Patch the `JMP` placeholder to point past the else block.

For `while`: remember the index where the condition starts, compile condition, `JMP_IF_FALSE` past
the loop body (patched after), compile the body, then an unconditional `JMP` back to the condition's
start index.

The pattern of "emit a placeholder, remember its index, patch it once you know the real target" is
the single most important technique in this stage — it appears in every real compiler's backend.

## Step 4 — Write the VM as a simple fetch-execute loop

```python
def run(self, instructions):
    pc = 0
    stack = []
    while pc < len(instructions):
        instr = instructions[pc]
        op = instr[0]
        if op == "PUSH":
            stack.append(instr[1])
        elif op == "ADD":
            b, a = stack.pop(), stack.pop()
            stack.append(a + b)
        elif op == "JMP":
            pc = instr[1]
            continue
        # ... etc
        pc += 1
```

`pc` (program counter) tracks which instruction runs next; jumps just reassign `pc` instead of
incrementing it. The `stack` holds intermediate values exactly the way the codegen stage assumed.

## Step 5 — Test stage by stage

Test codegen output (print the instruction list) before wiring it into the VM. Then test the VM
against hand-written instruction lists before connecting it to your codegen. Only after both work
independently, run the full pipeline end-to-end.

## What to look at

Compare against `src/codegen.py` and `src/vm.py`.
