from typing import Type, Union


def is_a_union(a_type: Type) -> bool:
    return a_type is Union \
           or hasattr(a_type, '__origin__') \
           and a_type.__origin__ is Union
