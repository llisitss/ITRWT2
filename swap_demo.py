from blog.person.name import Name
from blog.repositories.users.interface import UsersRepository
from blog.user import User
from blog.uuid import UUID

# Интерфейс UsersRepository гарантирует, что весь остальной код скрипта не зависит от
# реализации: он вызывает только абстрактные методы save и get_by_username, поэтому смена
# хранилища — это одна строка выбора репозитория.


def build_in_memory_repository() -> UsersRepository:
    from blog.repositories.users.in_memory import InMemoryUsersRepository

    return InMemoryUsersRepository()


def build_sqlite_repository() -> UsersRepository:
    import sqlite3

    from blog.repositories.users.sqlite import SqliteUsersRepository
    from init_db import create_schema

    connection = sqlite3.connect("blog.sqlite")
    create_schema(connection)
    return SqliteUsersRepository(connection)


users_repository = build_in_memory_repository()

first_user = User(UUID.random(), "alice", Name("Алиса", "Петрова"))
second_user = User(UUID.random(), "bob", Name("Борис", "Сидоров"))

users_repository.save(first_user)
users_repository.save(second_user)

for username in ("alice", "bob"):
    print(users_repository.get_by_username(username))
