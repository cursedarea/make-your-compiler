"""
Stage 3: Code generator
Walks the AST and emits a flat list of (opcode, operand) bytecode instructions
for the stack-based VM in vm.py.

Instruction set:
    PUSH n            push constant n
    LOAD name         push value of variable name
    STORE name        pop top, store into variable name
    ADD/SUB/MUL/DIV   pop b, pop a, push (a op b)
    GT/LT/EQ/NEQ/GTE/LTE  pop b, pop a, push 1/0 for (a op b)
    PRINT             pop top, print it
    JMP addr          unconditional jump to instruction index addr
    JMP_IF_FALSE addr pop top; if falsy, jump to addr
    HALT              stop execution
"""

from ast_nodes import Let, Assign, Print, If, While, Number, Var, BinOp

BIN_OPS = {
    "+": "ADD", "-": "SUB", "*": "MUL", "/": "DIV",
    "==": "EQ", "!=": "NEQ", ">": "GT", "<": "LT", ">=": "GTE", "<=": "LTE",
}


class CodeGenError(Exception):
    pass


class CodeGenerator:
    def __init__(self):
        self.instructions = []

    def emit(self, op, operand=None):
        self.instructions.append((op, operand))
        return len(self.instructions) - 1  # index of the instruction just emitted

    def generate(self, program):
        for stmt in program.statements:
            self.compile_stmt(stmt)
        self.emit("HALT")
        return self.instructions

    # --- statements ---

    def compile_stmt(self, node):
        if isinstance(node, Let):
            self.compile_expr(node.expr)
            self.emit("STORE", node.name)
        elif isinstance(node, Assign):
            self.compile_expr(node.expr)
            self.emit("STORE", node.name)
        elif isinstance(node, Print):
            self.compile_expr(node.expr)
            self.emit("PRINT")
        elif isinstance(node, If):
            self._compile_if(node)
        elif isinstance(node, While):
            self._compile_while(node)
        else:
            raise CodeGenError(f"Unknown statement node: {node}")

    def _compile_if(self, node):
        self.compile_expr(node.condition)
        # Placeholder: we don't yet know where the else/end is.
        jmp_if_false_idx = self.emit("JMP_IF_FALSE", None)

        for stmt in node.then_block:
            self.compile_stmt(stmt)

        if node.else_block is not None:
            # Jump over the else block at the end of the then-block.
            jmp_end_idx = self.emit("JMP", None)
            else_start = len(self.instructions)
            self.instructions[jmp_if_false_idx] = ("JMP_IF_FALSE", else_start)

            for stmt in node.else_block:
                self.compile_stmt(stmt)

            end = len(self.instructions)
            self.instructions[jmp_end_idx] = ("JMP", end)
        else:
            end = len(self.instructions)
            self.instructions[jmp_if_false_idx] = ("JMP_IF_FALSE", end)

    def _compile_while(self, node):
        condition_start = len(self.instructions)
        self.compile_expr(node.condition)
        jmp_if_false_idx = self.emit("JMP_IF_FALSE", None)

        for stmt in node.body:
            self.compile_stmt(stmt)

        self.emit("JMP", condition_start)
        end = len(self.instructions)
        self.instructions[jmp_if_false_idx] = ("JMP_IF_FALSE", end)

    # --- expressions ---

    def compile_expr(self, node):
        if isinstance(node, Number):
            self.emit("PUSH", node.value)
        elif isinstance(node, Var):
            self.emit("LOAD", node.name)
        elif isinstance(node, BinOp):
            # Push left first, then right — operand order matters for
            # non-commutative ops (SUB, DIV, and all comparisons).
            self.compile_expr(node.left)
            self.compile_expr(node.right)
            opcode = BIN_OPS.get(node.op)
            if opcode is None:
                raise CodeGenError(f"Unknown operator: {node.op}")
            self.emit(opcode)
        else:
            raise CodeGenError(f"Unknown expression node: {node}")
