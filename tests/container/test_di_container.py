import pytest

from blog.container.di_container import DIContainer
from blog.exceptions import NotFoundException
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.repositories.users.interface import UsersRepository
from blog.repositories.users.sqlite import SqliteUsersRepository
from blog.container.fixtures import (
    A,
    B,
    SomeClassWithParameter,
    SomeClassWithoutDependencies,
    SomeClassDependingOnAnother,
    SomeClassWithStringAnnotation,
    SomeClassWithDefault,
    SomeClassWithUnannotatedParameter,
    SomeClassWithDefaultInCycle,
)


def test_it_throws_an_exception_if_cannot_resolve_type() -> None:
    container = DIContainer()

    with pytest.raises(
        NotFoundException,
        match="Cannot resolve type: blog.repositories.users.interface.UsersRepository",
    ):
        container.get(UsersRepository)


def test_it_does_not_resolve_builtin_types() -> None:
    container = DIContainer()

    with pytest.raises(NotFoundException, match="Cannot resolve type: builtins.int"):
        container.get(SomeClassWithParameter)


def test_it_resolves_class_without_dependencies() -> None:
    container = DIContainer()

    assert isinstance(container.get(SomeClassWithoutDependencies), SomeClassWithoutDependencies)


def test_it_resolves_class_by_contract() -> None:
    container = DIContainer()
    container.bind(UsersRepository, InMemoryUsersRepository)

    assert isinstance(container.get(UsersRepository), InMemoryUsersRepository)


def test_it_returns_predefined_object() -> None:
    container = DIContainer()
    predefined = SomeClassWithParameter(12)
    container.bind(SomeClassWithParameter, predefined)

    assert container.get(SomeClassWithParameter) is predefined


def test_it_resolves_class_with_dependencies() -> None:
    container = DIContainer()
    value = 12
    container.bind(SomeClassWithParameter, SomeClassWithParameter(value))

    obj = container.get(SomeClassDependingOnAnother)

    assert isinstance(obj.one, SomeClassWithoutDependencies)
    assert obj.two.value == value


def test_it_resolves_string_annotations() -> None:
    container = DIContainer()

    obj = container.get(SomeClassWithStringAnnotation)

    assert isinstance(obj.dependency, SomeClassWithoutDependencies)


def test_it_uses_default_value_when_type_cannot_be_resolved() -> None:
    container = DIContainer()

    assert container.get(SomeClassWithDefault).value == 5


def test_it_reports_whether_it_has_type() -> None:
    container = DIContainer()

    assert container.has(SomeClassWithoutDependencies) is True
    assert container.has(UsersRepository) is False


def test_it_throws_an_exception_on_circular_dependency() -> None:
    container = DIContainer()

    with pytest.raises(NotFoundException, match="Circular dependency: A -> B -> A"):
        container.get(A)


def test_it_can_resolve_another_class_after_circular_dependency() -> None:
    container = DIContainer()

    with pytest.raises(NotFoundException, match="Circular dependency"):
        container.get(A)

    obj = container.get(SomeClassWithoutDependencies)

    assert isinstance(obj, SomeClassWithoutDependencies)


def test_it_reports_no_type_for_circular_dependency() -> None:
    container = DIContainer()

    assert container.has(A) is False
    assert container.has(B) is False


def test_it_returns_the_same_object_for_singleton() -> None:
    container = DIContainer()
    container.singleton(UsersRepository, InMemoryUsersRepository)

    assert container.get(UsersRepository) is container.get(UsersRepository)


def test_it_returns_different_objects_for_usual_bind() -> None:
    container = DIContainer()
    container.bind(UsersRepository, InMemoryUsersRepository)

    assert container.get(UsersRepository) is not container.get(UsersRepository)


def test_it_reports_has_for_bound_interface() -> None:
    container = DIContainer()
    container.bind(UsersRepository, InMemoryUsersRepository)

    assert container.has(UsersRepository) is True


# has строит объекты, а не только проверяет наличие привязки
def test_it_reports_no_has_for_bound_class_that_cannot_be_built() -> None:
    container = DIContainer()
    container.bind(UsersRepository, SomeClassWithUnannotatedParameter)

    assert container.has(UsersRepository) is False


def test_it_throws_not_found_for_sqlite_connection_without_bind() -> None:
    container = DIContainer()

    with pytest.raises(NotFoundException, match="Cannot resolve type: sqlite3.Connection"):
        container.get(SqliteUsersRepository)


def test_it_throws_an_exception_on_cycle_with_default_value() -> None:
    container = DIContainer()

    with pytest.raises(NotFoundException, match="Circular dependency"):
        container.get(SomeClassWithDefaultInCycle)
