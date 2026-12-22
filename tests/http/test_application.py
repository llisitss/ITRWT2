import json
from collections.abc import Callable

from wsgiref.util import setup_testing_defaults

import http_server


def make_environ(
    method: str,
    path: str,
    query: str = "",
) -> dict[str, object]:
    environ: dict[str, object] = {
        "REQUEST_METHOD": method,
        "PATH_INFO": path,
        "QUERY_STRING": query,
    }
    setup_testing_defaults(environ)
    return environ


def make_start_response() -> tuple[
    list[tuple[str, dict[str, str]]],
    Callable[[str, list[tuple[str, str]], BaseException | None], Callable[[bytes], None]],
]:
    captured: list[tuple[str, dict[str, str]]] = []

    def start_response(
        status: str,
        headers: list[tuple[str, str]],
        exc_info: BaseException | None = None,
    ) -> Callable[[bytes], None]:
        captured.append((status, dict(headers)))

        def write(chunk: bytes) -> None:
            return None

        return write

    return captured, start_response


# Побочный эффект импорта http_server: на уровне модуля открывается соединение с
# blog.sqlite и создаются действия, привязанные к этому репозиторию. Поэтому тест,
# который вызывает action, уже не изолирован — он читает и меняет реальную базу файла
# (delete-тест удалил бы пользователя из blog.sqlite, а не из тестового хранилища).
# Способ изоляции: выносить маршруты в функцию-фабрику build_routes(users_repository),
# передавать репозиторий в application как параметр и в тесте подставлять
# InMemoryUsersRepository, тогда импорт http_server не создаёт соединение с базой.
def test_it_returns_404_for_unknown_route() -> None:
    captured, start_response = make_start_response()

    body = http_server.application(make_environ("GET", "/nothing"), start_response)

    assert captured[0][0] == "404 Not Found"
    assert captured[0][1]["Content-Type"] == "application/json; charset=utf-8"
    assert json.loads(b"".join(body)) == {
        "success": False,
        "reason": "Route not found: GET /nothing",
    }


def test_it_returns_405_with_allow_header_when_path_exists_for_other_method() -> None:
    captured, start_response = make_start_response()

    body = http_server.application(
        make_environ("POST", "/users/show", query="username=ivan"),
        start_response,
    )

    assert captured[0][0] == "405 Method Not Allowed"
    assert captured[0][1]["Allow"] == "GET"
    assert json.loads(b"".join(body)) == {
        "success": False,
        "reason": "Method not allowed: POST",
    }


def test_it_still_returns_404_for_path_without_any_method() -> None:
    captured, start_response = make_start_response()

    http_server.application(make_environ("POST", "/nothing"), start_response)

    assert captured[0][0] == "404 Not Found"
    assert "Allow" not in captured[0][1]
