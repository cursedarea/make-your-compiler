"""
Stage 2: Parser
Recursive-descent parser implementing this grammar:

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
"""

from ast_nodes import Program, Let, Assign, Print, If, While, Number, Var, BinOp

COMPARISON_OPS = {"EQ": "==", "NEQ": "!=", "GT": ">", "LT": "<", "GTE": ">=", "LTE": "<="}
TERM_OPS = {"PLUS": "+", "MINUS": "-"}
FACTOR_OPS = {"STAR": "*", "SLASH": "/"}


class ParseError(Exception):
    pass


class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    def current(self):
        return self.tokens[self.pos]

    def advance(self):
        tok = self.tokens[self.pos]
        self.pos += 1
        return tok

    def expect(self, type_):
        if self.current().type != type_:
            raise ParseError(
                f"Expected {type_}, got {self.current().type} on line {self.current().line}"
            )
        return self.advance()

    def parse(self):
        statements = []
        while self.current().type != "EOF":
            statements.append(self.statement())
        return Program(statements)

    # --- statements ---

    def statement(self):
        t = self.current().type
        if t == "LET":
            return self.let_stmt()
        if t == "PRINT":
            return self.print_stmt()
        if t == "IF":
            return self.if_stmt()
        if t == "WHILE":
            return self.while_stmt()
        if t == "IDENT":
            return self.assign_stmt()
        raise ParseError(f"Unexpected token {t} on line {self.current().line}")

    def let_stmt(self):
        line = self.current().line
        self.expect("LET")
        name = self.expect("IDENT").value
        self.expect("ASSIGN")
        expr = self.expr()
        self.expect("SEMI")
        return Let(name, expr, line)

    def assign_stmt(self):
        line = self.current().line
        name = self.expect("IDENT").value
        self.expect("ASSIGN")
        expr = self.expr()
        self.expect("SEMI")
        return Assign(name, expr, line)

    def print_stmt(self):
        line = self.current().line
        self.expect("PRINT")
        expr = self.expr()
        self.expect("SEMI")
        return Print(expr, line)

    def if_stmt(self):
        line = self.current().line
        self.expect("IF")
        self.expect("LPAREN")
        condition = self.expr()
        self.expect("RPAREN")
        then_block = self.block()
        else_block = None
        if self.current().type == "ELSE":
            self.advance()
            else_block = self.block()
        return If(condition, then_block, else_block, line)

    def while_stmt(self):
        line = self.current().line
        self.expect("WHILE")
        self.expect("LPAREN")
        condition = self.expr()
        self.expect("RPAREN")
        body = self.block()
        return While(condition, body, line)

    def block(self):
        self.expect("LBRACE")
        statements = []
        while self.current().type != "RBRACE":
            statements.append(self.statement())
        self.expect("RBRACE")
        return statements

    # --- expressions (precedence climbing) ---

    def expr(self):
        return self.comparison()

    def comparison(self):
        left = self.term()
        while self.current().type in COMPARISON_OPS:
            line = self.current().type
            op_tok = self.advance()
            right = self.term()
            left = BinOp(COMPARISON_OPS[op_tok.type], left, right, op_tok.line)
        return left

    def term(self):
        left = self.factor()
        while self.current().type in TERM_OPS:
            op_tok = self.advance()
            right = self.factor()
            left = BinOp(TERM_OPS[op_tok.type], left, right, op_tok.line)
        return left

    def factor(self):
        left = self.primary()
        while self.current().type in FACTOR_OPS:
            op_tok = self.advance()
            right = self.primary()
            left = BinOp(FACTOR_OPS[op_tok.type], left, right, op_tok.line)
        return left

    def primary(self):
        tok = self.current()
        if tok.type == "NUMBER":
            self.advance()
            return Number(tok.value, tok.line)
        if tok.type == "IDENT":
            self.advance()
            return Var(tok.value, tok.line)
        if tok.type == "LPAREN":
            self.advance()
            e = self.expr()
            self.expect("RPAREN")
            return e
        raise ParseError(f"Unexpected token {tok.type} on line {tok.line}")
