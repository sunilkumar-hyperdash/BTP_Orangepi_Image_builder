# Deprecated: Use SerializesWithType
class SerializesToClassType:
    def serialize(self):
        return {**self.__dict__, 'class_type': self.__class__.__name__}
