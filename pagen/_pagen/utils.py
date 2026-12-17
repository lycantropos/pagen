import inspect
from collections.abc import Iterable, Sequence
from typing import TypeVar, overload

from typing_extensions import TypeIs

import pagen

_T = TypeVar('_T')


def to_package_non_abstract_subclasses(cls: type[_T], /) -> Iterable[type[_T]]:
    for subclass in cls.__subclasses__():
        yield from to_package_non_abstract_subclasses(subclass)
        if inspect.isabstract(subclass):
            continue
        if subclass.__module__ == pagen.__name__:
            continue
        yield subclass


def ensure_sequence_of_type(
    value: object, /, types: tuple[type[_T], ...]
) -> Sequence[_T]:
    if not _is_sequence(value):
        raise TypeError(value)
    if not _is_sequence_of_type(value, types):
        raise TypeError(
            [element for element in value if not isinstance(element, types)]
        )
    return value


_T1 = TypeVar('_T1')
_T2 = TypeVar('_T2')
_T3 = TypeVar('_T3')
_T4 = TypeVar('_T4')


@overload
def ensure_type(value: object, types: tuple[type[_T]], /) -> _T: ...


@overload
def ensure_type(
    value: object, types: tuple[type[_T1], type[_T2]], /
) -> _T1 | _T2: ...


@overload
def ensure_type(
    value: object, types: tuple[type[_T1], type[_T2], type[_T3]], /
) -> _T1 | _T2 | _T3: ...


@overload
def ensure_type(
    value: object, types: tuple[type[_T1], type[_T2], type[_T3], type[_T4]], /
) -> _T1 | _T2 | _T3 | _T4: ...


def ensure_type(value: object, types: tuple[type[_T], ...], /) -> _T:
    if not isinstance(value, types):
        raise TypeError(value)
    return value


def _is_sequence(value: object, /) -> TypeIs[Sequence[object]]:
    return isinstance(value, Sequence)


def _is_sequence_of_type(
    value: Sequence[object], types: tuple[type[_T], ...], /
) -> TypeIs[Sequence[_T]]:
    return all(isinstance(element, types) for element in value)
