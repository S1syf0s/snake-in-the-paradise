from lox_callable import LoxCallable
from environment import Environment
from return_lox import ReturnException

class LoxFunction(LoxCallable):

    def __init__(self, declaration, closure):

        self._declaration = declaration
        self._closure = closure 
    
    def bind(self, instance):

        environment = Environment(self._closure)
        environment.define("this", instance)
        
        return LoxFunction(self._declaration, environment)

    def call(self, interpreter, arguments):
        
        environment = Environment(self._closure)

        for i in range(len(self._declaration.params)):
 
            environment.define(self._declaration.params[i].lexeme, arguments[i])
        
        try:
            
            interpreter.execute_block(self._declaration.body, environment)

        except ReturnException as return_value:
            
            return return_value.value

        return None
        
    def arity(self):

        return len(self._declaration.params)

    def __str__(self):

        return f"<fn {self._declaration.name.lexeme}>" 
