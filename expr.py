from dataclasses import dataclass
from snake_token import Token

class Expr:
    pass

@dataclass(eq=False)
class Assing(Expr):
    name: Token
    value: Expr

@dataclass
class Binary(Expr):
    left: Expr
    operator: Token
    right: Expr

@dataclass
class Call(Expr):
    callee: Expr
    paren: Token
    arguments: list[expr]

@dataclass
class Get(Expr):
    objectt: Expr
    name: Token

@dataclass
class Grouping(Expr):
    expression: Expr

@dataclass
class Literal(Expr):
    value: object

@dataclass
class Logical(Expr):
    left: Expr
    operator: Token
    right: Expr

@dataclass(eq=False)
class Super(Expr):
    keyword: Token
    method: Token

@dataclass
class Set(Expr):
    objectt: Expr
    name: Token
    value: Expr

@dataclass(eq=False)
class This(Expr):
    keyword: Token

@dataclass
class Conditional(Expr):
    condition: Expr
    then_branch: Expr
    else_branch: Expr

@dataclass
class Unary(Expr):
    operator: Token
    right: Expr

@dataclass(eq=False)
class Variable(Expr):
    name: Token

