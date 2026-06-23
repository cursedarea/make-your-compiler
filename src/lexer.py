"""
Stage 1: Lexer
Turns MiniLang source text into a flat list of Token objects.
"""

KEYWORDS = {"let", "print", "if", "else", "while"}

# Multi-character operators must be checked before their single-character prefixes.
TWO_CHAR_OPS = {
    "==": "EQ",
    "!=": "NEQ",
    ">=": "GTE",
    "<=": "LTE",
}

ONE_CHAR_OPS = {
    "+": "PLUS",
    "-": "MINUS",
    "*": "STAR",
    "/": "SLASH",
    "=": "ASSIGN",
    ">": "GT",
    "<": "LT",
    "(": "LPAREN",
    ")": "RPAREN",
    "{": "LBRACE",
    "}": "RBRACE",
    ";": "SEMI",
}


class Token:
    def __init__(self, type_, value, line):
        self.type = type_
        self.value = value
        self.line = line

    def __repr__(self):
        return f"Token({self.type}, {self.value!r}, line={self.line})"

    def __eq__(self, other):
        return (
            isinstance(other, Token)
            and self.type == other.type
            and self.value == other.value
        )


class LexerError(Exception):
    pass


class Lexer:
    def __init__(self, source):
        self.source = source
        self.pos = 0
        self.line = 1
        self.tokens = []

    def peek(self, offset=0):
        idx = self.pos + offset
        if idx < len(self.source):
            return self.source[idx]
        return ""

    def advance(self):
        ch = self.source[self.pos]
        self.pos += 1
        if ch == "\n":
            self.line += 1
        return ch

    def tokenize(self):
        while self.pos < len(self.source):
            ch = self.peek()

            if ch in " \t\r\n":
                self.advance()
                continue

            if ch == "#":  # comment to end of line
                while self.pos < len(self.source) and self.peek() != "\n":
                    self.advance()
                continue

            if ch.isdigit():
                self._read_number()
                continue

            if ch.isalpha() or ch == "_":
                self._read_identifier_or_keyword()
                continue

            two = self.source[self.pos:self.pos + 2]
            if two in TWO_CHAR_OPS:
                line = self.line
                self.advance()
                self.advance()
                self.tokens.append(Token(TWO_CHAR_OPS[two], two, line))
                continue

            if ch == "!":
                # reserved for future unary-not; not part of MiniLang v1 grammar
                raise LexerError(f"Unexpected character '!' on line {self.line}")

            if ch in ONE_CHAR_OPS:
                line = self.line
                self.advance()
                self.tokens.append(Token(ONE_CHAR_OPS[ch], ch, line))
                continue

            raise LexerError(f"Unrecognized character {ch!r} on line {self.line}")

        self.tokens.append(Token("EOF", None, self.line))
        return self.tokens

    def _read_number(self):
        start_line = self.line
        start = self.pos
        while self.pos < len(self.source) and self.peek().isdigit():
            self.advance()
        text = self.source[start:self.pos]
        self.tokens.append(Token("NUMBER", int(text), start_line))

    def _read_identifier_or_keyword(self):
        start_line = self.line
        start = self.pos
        while self.pos < len(self.source) and (self.peek().isalnum() or self.peek() == "_"):
            self.advance()
        text = self.source[start:self.pos]
        if text in KEYWORDS:
            self.tokens.append(Token(text.upper(), text, start_line))
        else:
            self.tokens.append(Token("IDENT", text, start_line))
