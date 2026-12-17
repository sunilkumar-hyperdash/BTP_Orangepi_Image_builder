from typing import Iterable, List, TypeVar, Union, Callable, Any, Dict

T = TypeVar('T')


def flatten(a_list: List[T]) -> List[T]:
    return [item for sublist in a_list for item in sublist]


def unique(a_list: Iterable,
           preserve_order: bool = False,
           unique_by: Union[None, Callable[[Any], Any]] = None) -> List:
    if not preserve_order and unique_by is None:
        return list(set(a_list))
    else:
        if unique_by is None:
            def unique_by(x):
                return x
        seen = set()
        seen_add = seen.add
        return [x for x in a_list if not (unique_by(x) in seen or seen_add(unique_by(x)))]


_marker = object()


def first(iterable: Iterable[T], default=_marker, condition=lambda x: True) -> T:
    """
    Returns the first item in the `iterable` that
    satisfies the `condition`.

    If the condition is not given, returns the first item of
    the iterable.

    If the `default` argument is given and the iterable is empty,
    or if it has no items matching the condition, the `default` argument
    is returned.

    The `default` argument being None is the same as it not being given.

    Raises `StopIteration` if no item satisfying the condition is found
    and default is not given.

    >>> first( (1,2,3), condition=lambda x: x % 2 == 0)
    2
    >>> first(range(3, 100))
    3
    >>> first( () )
    Traceback (most recent call last):
    ...
    StopIteration
    >>> first([], default=1)
    1
    >>> first([], default=1, condition=lambda x: x % 2 == 0)
    Traceback (most recent call last):
    ...
    StopIteration
    >>> first([1,3,5], default=1, condition=lambda x: x % 2 == 0)
    1
    """
    try:
        return next(x for x in iterable if condition(x))
    except StopIteration:
        if default is not _marker:
            return default
        else:
            raise


K = TypeVar('K')
V = TypeVar('V')


def group_by(iterable: Iterable, grouping_function: Callable[[Any], K]) -> Dict[K, List[V]]:
    items = [item for item in iterable]
    keys = {grouping_function(value) for value in items}
    grouped = {}
    for key in keys:
        grouped[key] = [value for value in items if key == grouping_function(value)]
    return grouped
