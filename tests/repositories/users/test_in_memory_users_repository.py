import pytest

from blog.exceptions import UserNotFoundException
from blog.person.name import Name
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.user import User
from blog.uuid import UUID


def test_it_saves_and_finds_user_by_uuid() -> None:
    repository = InMemoryUsersRepository()
    user = User(UUID.random(), "ivan", Name("ivan", "ivanov"))

    repository.save(user)

    assert repository.get(user.uuid) == user


def test_it_find_user_by_username() -> None:
    repository = InMemoryUsersRepository()
    user = User(UUID.random(), "petr", Name("petr", "petrov"))

    repository.save(user)

    assert repository.get_by_username("petr") == user


def test_it_throws_an_exception_when_user_not_found_by_username() -> None:
    repository = InMemoryUsersRepository()

    # match ищет сообщение через re.search, поэтому текст нужно экранировать, если в нём
    # есть регулярные мета-символы. Здесь экранировать нечего: username из букв и цифр,
    # а дефис и точка вне символьного класса мета-символами не являются.
    with pytest.raises(UserNotFoundException, match="User not found: nobody"):
        repository.get_by_username("nobody")


def test_it_throws_an_exception_when_user_not_found_by_uuid() -> None:
    repository = InMemoryUsersRepository()
    uuid = UUID("11111111-1111-4111-8111-111111111111")

    with pytest.raises(UserNotFoundException, match=f"User not found: {uuid}"):
        repository.get(uuid)
