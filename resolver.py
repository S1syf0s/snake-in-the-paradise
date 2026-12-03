from enum import Enum, auto

from interpreter import Interpreter
from expr import *
from stmt import *

import __main__

class FunctionType(Enum):

    NONE = auto()
    INITIALIZER = auto()
    FUNCTION = auto()
    METHOD = auto()

class ClassType(Enum):

    NONE = auto()
    CLASS = auto()
    SUBCLASS = auto()

class Resolver:

    def __init__(self, interpreter: Interpreter):

        self._interpreter = interpreter
        self._scopes = [] 
        self._current_function = FunctionType.NONE 
        self._current_class = ClassType.NONE

    def resolve(self, statements):

        for statement in statements:
            self._resolve_stmt(statement)

    def _resolve_stmt(self, statement): 
        
        match statement:

            case Block(statements):

                self._begin_scope()
                
                for statement in statements:
                    self._resolve_stmt(statement)

                self._end_scope()
        
            case Class(name, superclass, methods):
                
                enclosing_class = self._current_class
                self._current_class = ClassType.CLASS 

                self._declare(name)
                self._define(name)
                
                if superclass is not None and name.lexeme == superclass.name.lexeme:
                    
                    __main__.Snake.error(superclass.name, "A class can't inherit from itself")

                if superclass is not None:
                    
                    self._current_class = ClassType.SUBCLASS
                    self._resolve_stmt(superclass)
                
                if superclass is not None:
                    
                    self._begin_scope()
                    self._scopes[-1]["super"] = True

                self._begin_scope()
                self._scopes[-1]["this"] = True

                for method in methods:
                    
                    declaration = FunctionType.METHOD
                    
                    if method.name.lexeme == "init":
                        
                        declaration = FunctionType.INITIALIZER

                    self._resolve_function(method, declaration)
                
                self._end_scope()
                
                if superclass is not None:

                    self._end_scope()

                self._current_class = enclosing_class

            case Expression(expression):

                self._resolve_expr(expression)
            
            case If(condition, then_branch, else_branch):

                self._resolve_expr(condition)
                self._resolve_stmt(then_branch)
                
                if else_branch is not None:

                    self._resolve_stmt(else_branch)
            
            case Print(expression):

                self._resolve_expr(expression)

            case Return(keyword, value):
                
                if self._current_function == FunctionType.NONE:

                    __main__.Snake.error(keyword, "Can't return from top-level code")
                
                if value is not None:
                    
                    if self._current_function == FunctionType.INITIALIZER:

                        __main__.Snake.error(keyword, "Can't return a value from an initializer")

                    self._resolve_expr(value)
            
            case While(condition, body):

                self._resolve_expr(condition)
                self._resolve_stmt(body)

            case Var(name, initializer):

                self._declare(name)
                
                if initializer is not None:
                    
                    self._resolve_expr(initializer)
                    
                self._define(name)
            
            case Function(name, params, body):

                self._declare(name)
                self._define(name)
                self._resolve_function(statement, FunctionType.FUNCTION)

        return None

    def _resolve_expr(self, expr):
        
        match expr:

            case Variable(name):

                if len(self._scopes) != 0 and self._scopes[-1].get(name.lexeme) is False:

                    __main__.Snake.error(name, "Can't read local variable in its own initializer")
                    
                self._resolve_local(expr, name)
                
            case Assing(name, value):

                self._resolve_expr(value)
                self._resolve_local(expr, name)
                
            case Binary(left, operator, right):

                self._resolve_expr(left)
                self._resolve_expr(right)
            
            case Call(callee, paren, arguments):

                self._resolve_expr(callee)
                
                for argument in arguments:
                    self._resolve_expr(argument)
            
            case Get(objectt, name):
                
                self._resolve_expr(objectt)

            case Grouping(expression):

                self._resolve_expr(expression)

            case Literal(value):

                return None

            case Logical(left, operator, right):

                self._resolve_expr(left)
                self._resolve_expr(right)
            
            case Set(objectt, name, value):

                self._resolve_expr(value)
                self._resolve_expr(objectt)
            
            case Super(keyword, method):
                
                if self._current_class == ClassType.NONE:

                    __main__.Snake.error(keyword, "Cant't use 'super' outside of a class")
                
                elif self._current_class is not ClassType.SUBCLASS:

                    __main__.Snake.error(keyword, "Can't use 'super' in a class with no superclass")

                self._resolve_local(expr, keyword)

            case This(keyword):
                
                if self._current_class == ClassType.NONE:

                    __main__.Snake.error(keyword, "Can't use 'this' outside of a class")

                self._resolve_local(expr, keyword)

            case Conditional(condition, then_branch, else_branch):

                self._resolve_expr(condition)
                self._resolve_expr(then_branch)
                self._resolve_expr(else_branch)
            
            case Unary(operator, right):

                self._resolve_expr(right)

    def _begin_scope(self):
        
        self._scopes.append({})

    def _end_scope(self):

        self._scopes.pop()
        
    def _declare(self, name):

        if len(self._scopes) == 0:
            return

        scope = self._scopes[-1]
        
        if name.lexeme in scope:

            __main__.Snake.error(name, "Already variable with this name in this scope")

        scope[name.lexeme] = False

    def _define(self, name):

        if len(self._scopes) == 0:
            return

        self._scopes[-1][name.lexeme] = True
        
    def _resolve_local(self, expr, name):

        for i in range(len(self._scopes) - 1, -1, -1):
            
            if name.lexeme in self._scopes[i]:
                self._interpreter._resolve(expr, len(self._scopes) - 1 - i)
                return
    
    def _resolve_function(self, function, function_type):

        self._begin_scope()

        enclosing_function = self._current_function
        self._current_function = function_type 

        for param in function.params:

            self._declare(param)
            self._define(param)
        
        for statement in function.body:
            
            self._resolve_stmt(statement)
    
        self._current_function = enclosing_function
        self._end_scope()


