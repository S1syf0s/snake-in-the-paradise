from runtime_error import RunTimeError

class Environment:

    def __init__(self, enclosing=None):
        
        self._values = {}
        self._enclosing = enclosing

    def get(self, name: object):

        if name.lexeme in self._values:
            
            if self._values[name.lexeme] is None:

                raise RunTimeError(name, f"Trying to access uninitialized variable '{name.lexeme}'")

            return self._values[name.lexeme]
        
        if self._enclosing is not None:
            
            return self._enclosing.get(name)

        raise RunTimeError(name, f"Undefined variable '{name.lexeme}'")
    
    def assign(self, name: object, value: object):

        if name.lexeme in self._values:

            self._values[name.lexeme] = value
            return
        
        if self._enclosing is not None:

            self._enclosing.assign(name, value)
            return

        raise RunTimeError(name, f"Undefined variable '{name.lexeme}'")


    def define(self, name: str, value: object):

        self._values[name] = value

    def get_at(self, distance, name):

        return self.ancestor(distance)._values.get(name)
    
    def assign_at(self, distance, name, value):

        self.ancestor(distance)._values[name.lexeme] = value

    def ancestor(self, distance):

        environment = self
        
        for i in range(distance):
            environment = environment._enclosing

        return environment


