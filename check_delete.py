import sqlite3

from blog.exceptions import UserNotFoundException
from blog.person.name import Name
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.repositories.users.interface import UsersRepository
from blog.repositories.users.sqlite import SqliteUsersRepository
from blog.user import User
from blog.uuid import UUID
from init_db import create_schema


def check_delete(users_repository: UsersRepository, label: str) -> None:
    user = User(UUID.random(), f"delete_check_{label}", Name("Проверка", "Удаления"))
    users_repository.save(user)
    users_repository.delete(user.uuid)

    try:
        users_repository.get(user.uuid)
    except UserNotFoundException as error:
        print(f"{label}: get после delete -> {error}")
    else:
        raise AssertionError(f"{label}: user is still present after delete")

    try:
        users_repository.delete(UUID.random())
    except UserNotFoundException as error:
        print(f"{label}: delete несуществующего uuid -> {error}")
    else:
        raise AssertionError(f"{label}: delete of missing uuid did not raise")


connection = sqlite3.connect(":memory:")
create_schema(connection)

check_delete(InMemoryUsersRepository(), "InMemory")
check_delete(SqliteUsersRepository(connection), "Sqlite")
connection.close()
