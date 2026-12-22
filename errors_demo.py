import sqlite3
import subprocess
import sys

from blog.exceptions import UserNotFoundException
from blog.person.name import Name
from blog.repositories.users.interface import UsersRepository
from blog.repositories.users.sqlite import SqliteUsersRepository
from blog.user import User
from blog.uuid import UUID
from init_db import create_schema


class RepositoryWithoutCommit(SqliteUsersRepository):
    def save(self, user: User) -> None:
        self._connection.execute(
            """
            INSERT INTO users (uuid, username, first_name, last_name)
            VALUES (:uuid, :username, :first_name, :last_name)
            """,
            {
                "uuid": str(user.uuid),
                "username": user.username,
                "first_name": user.name.first_name,
                "last_name": user.name.last_name,
            },
        )


def make_user(username: str) -> User:
    return User(UUID.random(), username, Name("Проверка", "Теста"))


def show_missing_commit() -> None:
    print("1) забытый commit()")
    connection = sqlite3.connect("errors_demo.sqlite")
    create_schema(connection)
    RepositoryWithoutCommit(connection).save(make_user("petr"))

    other = sqlite3.connect("errors_demo.sqlite")
    try:
        SqliteUsersRepository(other).get_by_username("petr")
    except UserNotFoundException as error:
        print(f"{type(error).__name__}: {error}")
    other.close()
    connection.close()


def show_duplicate_username() -> None:
    print("2) повторный username")
    connection = sqlite3.connect(":memory:")
    create_schema(connection)
    repository = SqliteUsersRepository(connection)
    repository.save(make_user("ivan"))

    try:
        repository.save(make_user("ivan"))
    except sqlite3.IntegrityError as error:
        print(f"{type(error).__name__}: {error}")
    connection.close()


def show_run_from_subfolder() -> None:
    print("3) запуск python blog/uuid.py вместо запуска из корня")
    result = subprocess.run(
        [sys.executable, "blog/uuid.py"],
        check=False,
        capture_output=True,
        text=True,
    )
    print((result.stdout + result.stderr).strip())


def show_missing_table() -> None:
    print("4) запрос к базе, где ещё нет таблицы")
    connection = sqlite3.connect(":memory:")
    try:
        connection.execute("SELECT uuid, username, first_name, last_name FROM users")
    except sqlite3.OperationalError as error:
        print(f"{type(error).__name__}: {error}")
    connection.close()


def show_interface_instance() -> None:
    print("5) создание экземпляра интерфейса")
    try:
        UsersRepository()
    except TypeError as error:
        print(f"{type(error).__name__}: {error}")


if __name__ == "__main__":
    show_missing_commit()
    show_duplicate_username()
    show_run_from_subfolder()
    show_missing_table()
    show_interface_instance()
