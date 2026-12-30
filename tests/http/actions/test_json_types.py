from datetime import UTC, datetime, timedelta

import pytest

from blog.auth_token import AuthToken
from blog.http.actions.auth.login import Login
from blog.http.actions.posts.create_post import CreatePost
from blog.http.actions.users.create_user import CreateUser
from blog.http.auth.bearer_token_authentication import BearerTokenAuthentication
from blog.http.auth.json_body_password_authentication import JsonBodyPasswordAuthentication
from blog.person.name import Name
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.user import User
from tests.fakes import InMemoryAuthTokensRepository, InMemoryPostsRepository
from tests.http.helpers import make_request


def make_login() -> Login:
    users = InMemoryUsersRepository()
    users.save(User.create_from("ivan", "secret", Name("Ivan", "Ivanov")))
    return Login(JsonBodyPasswordAuthentication(users), InMemoryAuthTokensRepository())


def make_create_post() -> CreatePost:
    users = InMemoryUsersRepository()
    user = User.create_from("ivan", "secret", Name("Ivan", "Ivanov"))
    users.save(user)
    tokens = InMemoryAuthTokensRepository()
    tokens.save(AuthToken("good", user.uuid, datetime.now(UTC) + timedelta(days=1)))
    return CreatePost(InMemoryPostsRepository(), BearerTokenAuthentication(tokens, users))


@pytest.mark.parametrize(
    ("field", "value"),
    [("username", 123), ("password", True), ("first_name", ["Ivan"]), ("last_name", {})],
)
def test_create_user_rejects_non_string_fields(field: str, value: object) -> None:
    body = {
        "username": "ivan",
        "password": "secret",
        "first_name": "Ivan",
        "last_name": "Ivanov",
    }
    body[field] = value

    response = CreateUser(InMemoryUsersRepository()).handle(
        make_request("POST", "/users/create", body=body)
    )

    assert response.status == 400
    assert f"Field must be a string: {field}" in response.body().decode()


def test_create_user_rejects_empty_string() -> None:
    response = CreateUser(InMemoryUsersRepository()).handle(
        make_request(
            "POST",
            "/users/create",
            body={
                "username": "ivan",
                "password": "",
                "first_name": "Ivan",
                "last_name": "Ivanov",
            },
        )
    )

    assert response.status == 400
    assert "Empty field: password" in response.body().decode()


@pytest.mark.parametrize("value", [123, True, ["secret"], ""])
def test_login_rejects_invalid_password(value: object) -> None:
    response = make_login().handle(
        make_request(
            "POST",
            "/login",
            body={"username": "ivan", "password": value},
        )
    )

    assert response.status == 400


@pytest.mark.parametrize("value", [123, True, ["Title"], ""])
def test_create_post_rejects_invalid_title(value: object) -> None:
    response = make_create_post().handle(
        make_request(
            "POST",
            "/posts/create",
            body={"title": value, "text": "Text"},
            headers={"Authorization": "Bearer good"},
        )
    )

    assert response.status == 400