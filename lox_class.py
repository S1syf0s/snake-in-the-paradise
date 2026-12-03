from lox_callable import LoxCallable
from lox_instance import LoxInstance

class LoxClass(LoxCallable):

    def __init__(self, name, superclass, methods):

        self._name = name
        self._methods = methods
        self._superclass = superclass
    
    def find_method(self, name):

        if name in self._methods:
            
            return self._methods[name]
        
        if self._superclass is not None:

            return self._superclass.find_method(name)

        return None

    def call(self, interpreter, arguments):

        instance = LoxInstance(self)
        initializer = self.find_method("init")
    
        if initializer is not None:
            
            initializer.bind(instance).call(interpreter, arguments)

        return instance

    def arity(self):
        
        initializer = self.find_method("init")

        if initializer is None:

            return 0

        return initializer.arity()

    def __str__(self):

        return self._name
