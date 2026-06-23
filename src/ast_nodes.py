"""
AST node definitions. Plain data holders, no logic — kept separate so the parser
and codegen stages stay cleanly decoupled.
"""

from dataclasses import dataclass, field
from typing import List, Optional


@dataclass
class Program:
    statements: List["Stmt"] = field(default_factory=list)


# --- Statements ---

@dataclass
class Let:
    name: str
    expr: "Expr"
    line: int = 0


@dataclass
class Assign:
    name: str
    expr: "Expr"
    line: int = 0


@dataclass
class Print:
    expr: "Expr"
    line: int = 0


@dataclass
class If:
    condition: "Expr"
    then_block: List["Stmt"]
    else_block: Optional[List["Stmt"]]
    line: int = 0


@dataclass
class While:
    condition: "Expr"
    body: List["Stmt"]
    line: int = 0


# --- Expressions ---

@dataclass
class Number:
    value: int
    line: int = 0


@dataclass
class Var:
    name: str
    line: int = 0


@dataclass
class BinOp:
    op: str  # one of: + - * / == != > < >= <=
    left: "Expr"
    right: "Expr"
    line: int = 0


Stmt = (Let, Assign, Print, If, While)
Expr = (Number, Var, BinOp)
