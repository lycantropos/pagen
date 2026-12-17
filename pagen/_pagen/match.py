from __future__ import annotations

from collections.abc import Sequence
from typing import ClassVar, Self, TypeAlias, TypeGuard, TypeVar, final

from typing_extensions import override

from .utils import ensure_type


@final
class LookaheadMatch:
    characters: ClassVar[str] = ''
    characters_count: ClassVar[int] = 0

    @override
    def __init_subclass__(cls, /) -> None:
        raise TypeError(
            f'type {LookaheadMatch.__qualname__!r} '
            'is not an acceptable base type'
        )

    @override
    def __eq__(self, other: object, /) -> bool:
        return isinstance(other, LookaheadMatch) or NotImplemented

    @override
    def __repr__(self, /) -> str:
        return f'{type(self).__qualname__}()'


@final
class MatchLeaf:
    @property
    def characters(self, /) -> str:
        return self._characters

    @property
    def characters_count(self, /) -> int:
        return len(self._characters)

    __slots__ = ('_characters',)

    @override
    def __init_subclass__(cls, /) -> None:
        raise TypeError(
            f'type {MatchLeaf.__qualname__!r} is not an acceptable base type'
        )

    def __new__(cls, /, *, characters: str) -> Self:
        characters = ensure_type(characters, (str,))
        self = super().__new__(cls)
        self._characters = characters
        return self

    _characters: str

    @override
    def __eq__(self, other: object, /) -> bool:
        return (
            self._characters == other._characters
            if isinstance(other, MatchLeaf)
            else NotImplemented
        )

    @override
    def __repr__(self, /) -> str:
        return f'{type(self).__qualname__}(characters={self._characters!r})'


@final
class MatchTree:
    MIN_CHILDREN_COUNT: ClassVar[int] = 1

    @property
    def characters(self, /) -> str:
        return ''.join(child.characters for child in self._children)

    @property
    def characters_count(self, /) -> int:
        return sum(child.characters_count for child in self._children)

    @property
    def children(self, /) -> Sequence[MatchTreeChild]:
        return self._children

    __slots__ = ('_children',)

    @override
    def __init_subclass__(cls, /) -> None:
        raise TypeError(
            f'type {MatchTree.__qualname__!r} is not an acceptable base type'
        )

    def __new__(cls, /, *, children: Sequence[MatchTreeChild]) -> Self:
        if len(children) < cls.MIN_CHILDREN_COUNT:
            raise ValueError(
                f'Expected at least {cls.MIN_CHILDREN_COUNT!r} children, '
                f'but got {children!r}.'
            )
        if (
            len(
                invalid_children := [
                    child
                    for child in children
                    if not is_match_tree_child(child)
                ]
            )
            > 0
        ):
            raise TypeError(
                f'All children must have type {MatchTreeChild}, '
                f'but got {invalid_children!r}.'
            )
        self = super().__new__(cls)
        self._children = children
        return self

    _children: Sequence[MatchTreeChild]

    @override
    def __eq__(self, other: object, /) -> bool:
        return (
            self._children == other._children
            if isinstance(other, MatchTree)
            else NotImplemented
        )

    @override
    def __repr__(self, /) -> str:
        return f'{type(self).__qualname__}(children={self.children!r})'


@final
class RuleMatch:
    @property
    def characters(self, /) -> str:
        return self._match.characters

    @property
    def characters_count(self, /) -> int:
        return self._match.characters_count

    @property
    def match(self, /) -> AnyMatch:
        return self._match

    @property
    def rule_name(self, /) -> str:
        return self._rule_name

    __slots__ = '_match', '_rule_name'

    @override
    def __init_subclass__(cls, /) -> None:
        raise TypeError(
            f'type {RuleMatch.__qualname__!r} is not an acceptable base type'
        )

    def __new__(cls, rule_name: str, /, *, match: AnyMatch) -> Self:
        rule_name = ensure_type(rule_name, (str,))
        match = ensure_type(
            match, (LookaheadMatch, MatchLeaf, MatchTree, RuleMatch)
        )
        self = super().__new__(cls)
        self._match, self._rule_name = match, rule_name
        return self

    _match: AnyMatch
    _rule_name: str

    @override
    def __eq__(self, other: object, /) -> bool:
        return (
            (
                self._rule_name == other._rule_name
                and self._match == other._match
            )
            if isinstance(other, RuleMatch)
            else NotImplemented
        )

    @override
    def __repr__(self, /) -> str:
        return (
            f'{type(self).__qualname__}'
            '('
            f'rule_name={self._rule_name!r}, match={self._match!r}'
            ')'
        )


AnyMatch: TypeAlias = LookaheadMatch | MatchLeaf | MatchTree | RuleMatch
MatchTreeChild: TypeAlias = MatchLeaf | MatchTree | RuleMatch
MatchT_co = TypeVar(
    'MatchT_co',
    LookaheadMatch,
    MatchLeaf,
    MatchTree,
    LookaheadMatch | MatchTree,
    MatchTreeChild,
    AnyMatch,
    RuleMatch,
    covariant=True,
)


def is_match_tree_child(value: AnyMatch, /) -> TypeGuard[MatchTreeChild]:
    return isinstance(value, MatchLeaf | MatchTree) or (
        isinstance(value, RuleMatch) and is_match_tree_child(value.match)
    )
