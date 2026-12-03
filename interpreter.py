import time

from expr import *
from snake_token import Token
from token_type import TokenType
from runtime_error import RunTimeError
from stmt import *
from environment import Environment
from lox_callable import LoxCallable
from lox_function import LoxFunction
from return_lox import ReturnException
from lox_class import LoxClass
from lox_instance import LoxInstance

import __main__

class Clock(LoxCallable):

    def arity(self):
       
        return 0

    def call(self, interpreter, arguments):

        return time.time()

    def __str__(self):

        return "<native fn>"

class BreakException(Exception):
    pass

class Interpreter:
    
    def __init__(self):

        self._globals = Environment()
        self._environment = self._globals 
        
        self._globals.define("clock", Clock())
        self._locals = {} 

    def interpret(self, statements: list[Stmt], repl: bool = False):

        try:
            for statement in statements:
                
                if repl and isinstance(statement, Expression):

                    value = self.evaluate(statement.expression)
                    
                    if value is not None:
                        
                        print(self._stringify(value))

                else:
                    self._execute(statement)

        except RunTimeError as error:
            __main__.Snake.runtime_error(error)

    def evaluate(self, expr: Expr):

        match expr:

            case Literal(value):

                return value
            
            case Logical(left, operator, right):
                
                left = self.evaluate(left)

                if operator.token_type == TokenType.OR:

                    if self._is_truthy(left):

                        return left

                else:

                    if not self._is_truthy(left):

                        return left

                return self.evaluate(right)

            case Set(objectt, name, value):

                object1 = self.evaluate(objectt)
                
                if not isinstance(object1, LoxInstance):

                    raise RunTimeError(name, "Only instances have fields")
                
                value = self.evaluate(value)
                
                object1.set(name, value)
                return value

            case Super(keyword, method):

                distance = self._locals[expr]
                superclass = self._environment.get_at(distance, "super")
                
                objectt = self._environment.get_at(distance - 1, "this")

                method = superclass.find_method(method.lexeme)
                
                if method is None:

                    raise RunTimeError(method, f"Undefined property {method.lexeme}")

                return method.bind(objectt)

            case This(keyword):

                return self._look_up_variable(keyword, expr)

            case Conditional(condition, then_branch, else_branch):

                condition = self.evaluate(condition)
                
                if self._is_truthy(condition):
                    
                    return self.evaluate(then_branch)
                
                else:

                    return self.evaluate(else_branch)

            case Grouping(expression):

                return self.evaluate(expression)
            
            case Unary(operator, right):
                
                right = self.evaluate(right)
            
                match operator.token_type:

                    case TokenType.MINUS:
                        
                        self._check_number_operand(operator, right)
                        return -(float(right))
                    
                    case TokenType.BANG:
                         
                        return not self._is_truthy(right)
            
            case Variable(name):

                return self._look_up_variable(name, expr)

            case Assing(name, value):

                value = self.evaluate(value)
                
                distance = self._locals.get(expr)

                if distance is not None:

                    self._environment.assign_at(distance, name, value)
                
                else:
                    
                    self._globals.assign(name, value)
                
                return value

            case Binary(left, operator, right):
                
                if operator.token_type == TokenType.COMMA:

                    self.evaluate(left)
                    return self.evaluate(right)

                left = self.evaluate(left)
                right = self.evaluate(right)

                match operator.token_type:
                    
                    case TokenType.GREATER:
                        
                        self._check_number_operands(operator, left, right)
                        return float(left) > float(right)

                    case TokenType.GREATER_EQUAL:
                        
                        self._check_number_operands(operator, left, right)
                        return float(left) >= float(right)
                    
                    case TokenType.LESS:

                        self._check_number_operands(operator, left, right)
                        return float(left) < float(right)

                    case TokenType.LESS_EQUAL:

                        self._check_number_operands(operator, left, right)
                        return float(left) <= float(right)
                    
                    case TokenType.BANG_EQUAL:

                        return not self._is_equal(left, right) 

                    case TokenType.EQUAL_EQUAL:

                        return self._is_equal(left, right)

                    case TokenType.MINUS:

                        self._check_number_operands(operator, left, right)
                        return float(left) - float(right)

                    case TokenType.PLUS:
                        
                        if isinstance(left, float) and isinstance(right, float):
                            
                            return float(left) + float(right)

                        if isinstance(left, str) and isinstance(right, str):

                            return left + right
                        
                        if isinstance(left, str) and isinstance(right, float):

                            string = left + str(right)
                            
                            if string.endswith("0"):

                                return string[:-2]
                            
                            return string

                        if isinstance(left, float) and isinstance(right, str):
                            
                            left_string = str(left)

                            if left_string.endswith("0"):

                                left_string = left_string[:-2]

                            string = left_string + right
                            
                            return string

                        raise RunTimeError(operator, "Operands must be two numbers or two strings")

                    case TokenType.SLASH:

                        self._check_number_operands(operator, left, right)
                        
                        if right == 0:

                            raise RunTimeError(operator, "Division by zero")

                        return float(left) / float(right)

                    case TokenType.STAR:

                        self._check_number_operands(operator, left, right)
                        return float(left) * float(right)
                
                return None 
            
            case Call(callee, paren, arguments):

                callee = self.evaluate(callee)
                
                evaluated_arguments = []
                
                for argument in arguments:

                    evaluated_arguments.append(self.evaluate(argument))
                
                if not isinstance(callee, LoxCallable):

                    raise RunTimeError(paren, "Can only call functions and classes")
                
                if len(evaluated_arguments) != callee.arity():

                    raise RunTimeError(paren, f"Expected {callee.arity()} arguments but got {len(evaluated_arguments)}")

                return callee.call(self, evaluated_arguments)
            
            case Get(objectt, name):

                object1 = self.evaluate(objectt)
                
                if isinstance(object1, LoxInstance):

                    return object1.get(name) 

                raise RunTimeError(name, "Only instances have properties")
    
    def _execute(self, stmt: Stmt):

        match stmt:
            
            case Break(keyword):

                raise BreakException()

            case Expression(expression):

                self.evaluate(expression)

            case Print(expression):
                
                value = self.evaluate(expression)
                print(self._stringify(value))

            case Return(keyword, value):

                evaluated_value = None

                if value is not None:

                    evaluated_value = self.evaluate(value)
                    
                raise ReturnException(evaluated_value)

            case Var(name, initializer):
                
                value = None

                if initializer is not None:
                    
                    value = self.evaluate(initializer)
                
                self._environment.define(name.lexeme, value)
                
                return None
            
            case Function(name, params, body):

                function = LoxFunction(stmt, self._environment, False)
                self._environment.define(name.lexeme, function)

            case While(condition, body):
                
                try:
                    while (self._is_truthy(self.evaluate(condition))):

                        self._execute(body)
                
                except BreakException:
                    return None 

                return None

            case Block(statements):

                self.execute_block(statements, Environment(self._environment))
                return None

            case Class(name, superclass, methods):
                
                superclass_value = None
                
                if superclass is not None:
                    
                    superclass_value = self.evaluate(superclass)

                    if not isinstance(superclass_value, LoxClass):

                        raise RunTimeError(superclass.name, "Superclass must be a class")

                self._environment.define(name.lexeme, None)
                
                if superclass is not None:

                    self._environment = Environment(self._environment)
                    self._environment.define("super", superclass_value)

                methods1 = {}

                for method in methods:

                    function = LoxFunction(method, self._environment, method.name.lexeme == "init")
                    methods1[method.name.lexeme] = function
                
                klass = LoxClass(name.lexeme, superclass_value, methods1)
                
                if superclass is not None:

                    self._environment = self._environment._enclosing

                self._environment.assign(name, klass)
                return None
    
            case If(condition, then_branch, else_branch):

                if self._is_truthy(self.evaluate(condition)):
                    
                    self._execute(then_branch)

                elif else_branch is not None:

                    self._execute(else_branch)

                return None
    
    def _resolve(self, expr, depth):

        self._locals[expr] = depth

    def _look_up_variable(self, name, expr):

        distance = self._locals.get(expr)

        if distance is not None:

            return self._environment.get_at(distance, name.lexeme)

        else:
            return self._globals.get(name)

    def execute_block(self, statements, environment):

        previous = self._environment

        try:
            self._environment = environment

            for statement in statements:

                self._execute(statement)
                
        finally:
            self._environment = previous

    def _is_truthy(self, value: object):

        if value is None:

            return False

        if isinstance(value, bool):

            return value

        return True
    
    def _is_equal(self, left: object, right: object):

        if left is None and right is None:

            return True
        
        if left is None:

            return False
        
        return left == right
    
    def _check_number_operand(self, operator: Token, operand: object):

        if isinstance(operand, float):

            return

        raise RunTimeError(operator, "Operand must be a number")

    def _check_number_operands(self, operator: Token, left: object, right: object):

        if isinstance(left, float) and isinstance(right, float):

            return

        raise RunTimeError(operator, "Operands must be numbers")
    
    def _stringify(self, obj: object):

        if obj == None:
            return "nil"
        
        if isinstance(obj, bool):

            return str(obj).lower()

        if isinstance(obj, float):
            
            text = str(obj)
            
            if text.endswith("0"):
                text = text[:-2]
            
            return text 

        return str(obj)


