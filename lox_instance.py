
class LoxInstance:

    def __init__(self, klass):

        self._klass = klass

    def __str__(self):

        return self._klass._name + " instance"
