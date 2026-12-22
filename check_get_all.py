import sqlite3

from blog.person.name import Name
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.repositories.users.interface import UsersRepository
from blog.repositories.users.sqlite import SqliteUsersRepository
from blog.user import User
from blog.uuid import UUID
from init_db import create_schema


def check_get_all(users_repository: UsersRepository, label: str) -> None:
    print(f"{label}: пустой репозиторий -> {users_repository.get_all()}")

    first_user = User(UUID.random(), f"get_all_first_{label}", Name("Проверка", "Первый"))
    second_user = User(UUID.random(), f"get_all_second_{label}", Name("Проверка", "Второй"))
    users_repository.save(first_user)
    users_repository.save(second_user)

    users = users_repository.get_all()
    print(f"{label}: get_all -> {[str(user) for user in users]}")

    users.append(User(UUID.random(), f"get_all_extra_{label}", Name("Проверка", "Лишний")))
    if len(users_repository.get_all()) != 2:
        raise AssertionError(f"{label}: returned list is the internal repository state")


connection = sqlite3.connect(":memory:")
create_schema(connection)

check_get_all(InMemoryUsersRepository(), "InMemory")
check_get_all(SqliteUsersRepository(connection), "Sqlite")
connection.close()
