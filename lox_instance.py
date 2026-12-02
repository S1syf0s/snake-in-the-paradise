from runtime_error import RunTimeError

class LoxInstance:

    def __init__(self, klass):

        self._klass = klass
        self._fields = {}
    
    def get(self, name):

        if name.lexeme in self._fields:
            return self._fields[name.lexeme]
        
        method = self._klass.find_method(name.lexeme)
        
        if method is not None:
            
            return method.bind(self)

        raise RunTimeError(name, f"Undefined property {name.lexeme}")
    
    def set(self, name, value):

        self._fields[name.lexeme] = value

    def __str__(self):

        return self._klass._name + " instance"
