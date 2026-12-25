import inspect
from typing import Any, get_type_hints

from blog.exceptions import CircularDependencyException, NotFoundException


class DIContainer:
    def __init__(self) -> None:
        self._resolves: dict[type, Any] = {}
        self._singletons: dict[type, type] = {}
        self._instances: dict[type, Any] = {}
        self._stack: list[type] = []

    def bind(self, type_: type, resolver: type | object) -> None:
        self._resolves[type_] = resolver

    def singleton(self, type_: type, cls: type) -> None:
        """Привязывает type_ к одному объекту, собранному из cls один раз."""

        self._singletons[type_] = cls

    def get[T](self, type_: type[T]) -> T:
        if type_ in self._singletons:
            if type_ not in self._instances:
                self._instances[type_] = self.get(self._singletons[type_])
            return self._instances[type_]

        return self._create(type_)

    def has(self, type_: type) -> bool:
        try:
            self.get(type_)
        except NotFoundException:
            return False
        return True

    def _create[T](self, type_: type[T]) -> T:
        if type_ in self._stack:
            raise NotFoundException(f"Circular dependency: {self._chain(type_)}")

        self._stack.append(type_)

        try:
            if type_ in self._resolves:
                resolver = self._resolves[type_]
                if isinstance(resolver, type):
                    return self.get(resolver)
                return resolver

            if not self._can_create(type_):
                raise NotFoundException(f"Cannot resolve type: {self._type_name(type_)}")

            constructor = type_.__init__
            if constructor is object.__init__:
                return type_()

            hints = get_type_hints(constructor)
            arguments: dict[str, Any] = {}

            for name, parameter in inspect.signature(constructor).parameters.items():
                if name == "self" or parameter.kind in (
                    parameter.VAR_POSITIONAL,
                    parameter.VAR_KEYWORD,
                ):
                    continue

                if name not in hints:
                    raise NotFoundException(
                        f"Cannot resolve parameter without type hint: {type_.__qualname__}.{name}"
                    )

                if hints[name] in self._stack:
                    raise CircularDependencyException(
                        f"Circular dependency: {self._chain(hints[name])}"
                    )

                try:
                    arguments[name] = self.get(hints[name])
                except CircularDependencyException:
                    raise
                except NotFoundException:
                    if parameter.default is parameter.empty:
                        raise

            return type_(**arguments)
        finally:
            self._stack.pop()

    def _chain(self, type_: type) -> str:
        return " -> ".join(item.__qualname__ for item in (*self._stack, type_))

    @staticmethod
    def _can_create(type_: object) -> bool:
        if (
            not isinstance(type_, type)
            or type_.__module__ == "builtins"
            or inspect.isabstract(type_)
        ):
            return False
        return type_.__init__ is object.__init__ or inspect.isfunction(type_.__init__)

    @staticmethod
    def _type_name(type_: object) -> str:
        if isinstance(type_, type):
            return f"{type_.__module__}.{type_.__qualname__}"
        return repr(type_)
