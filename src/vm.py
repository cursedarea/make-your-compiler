"""
Stage 4: Virtual machine
A simple stack-based fetch-execute loop that runs the bytecode emitted by codegen.py.
"""


class VMError(Exception):
    pass


class VM:
    def __init__(self):
        self.stack = []
        self.variables = {}

    def _pop(self):
        if not self.stack:
            raise VMError("Stack underflow — corrupted bytecode or compiler bug")
        return self.stack.pop()

    def run(self, instructions):
        pc = 0
        while pc < len(instructions):
            op, operand = instructions[pc]

            if op == "PUSH":
                self.stack.append(operand)

            elif op == "LOAD":
                if operand not in self.variables:
                    raise VMError(f"Undefined variable: {operand}")
                self.stack.append(self.variables[operand])

            elif op == "STORE":
                self.variables[operand] = self._pop()

            elif op == "ADD":
                b, a = self._pop(), self._pop()
                self.stack.append(a + b)
            elif op == "SUB":
                b, a = self._pop(), self._pop()
                self.stack.append(a - b)
            elif op == "MUL":
                b, a = self._pop(), self._pop()
                self.stack.append(a * b)
            elif op == "DIV":
                b, a = self._pop(), self._pop()
                if b == 0:
                    raise VMError("Division by zero")
                self.stack.append(a // b)

            elif op == "GT":
                b, a = self._pop(), self._pop()
                self.stack.append(1 if a > b else 0)
            elif op == "LT":
                b, a = self._pop(), self._pop()
                self.stack.append(1 if a < b else 0)
            elif op == "EQ":
                b, a = self._pop(), self._pop()
                self.stack.append(1 if a == b else 0)
            elif op == "NEQ":
                b, a = self._pop(), self._pop()
                self.stack.append(1 if a != b else 0)
            elif op == "GTE":
                b, a = self._pop(), self._pop()
                self.stack.append(1 if a >= b else 0)
            elif op == "LTE":
                b, a = self._pop(), self._pop()
                self.stack.append(1 if a <= b else 0)

            elif op == "PRINT":
                print(self._pop())

            elif op == "JMP":
                pc = operand
                continue

            elif op == "JMP_IF_FALSE":
                value = self._pop()
                if not value:
                    pc = operand
                    continue

            elif op == "HALT":
                return

            else:
                raise VMError(f"Unknown opcode: {op}")

            pc += 1
