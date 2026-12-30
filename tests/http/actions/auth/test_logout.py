import json
from datetime import UTC, datetime, timedelta

from blog.auth_token import AuthToken
from blog.http.actions.auth.logout import Logout
from blog.http.actions.posts.create_post import CreatePost
from blog.http.auth.bearer_token_authentication import BearerTokenAuthentication
from blog.person.name import Name
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.user import User
from tests.fakes import InMemoryAuthTokensRepository, InMemoryPostsRepository
from tests.http.helpers import make_request

AUTH = {"Authorization": "Bearer good"}


def make_logout(
    tokens: InMemoryAuthTokensRepository,
) -> tuple[Logout, InMemoryUsersRepository]:
    users = InMemoryUsersRepository()
    user = User.create_from("ivan", "secret", Name("Ivan", "Ivanov"))
    users.save(user)
    tokens.save(AuthToken("good", user.uuid, datetime.now(UTC) + timedelta(days=1)))
    authentication = BearerTokenAuthentication(tokens, users)
    return Logout(tokens, authentication), users


def test_it_deletes_token_and_invalidates_post_creation() -> None:
    tokens = InMemoryAuthTokensRepository()
    action, users = make_logout(tokens)

    response = action.handle(make_request("POST", "/logout", headers=AUTH))

    assert response.status == 200
    assert json.loads(response.body())["success"] is True
    assert "good" not in tokens.tokens

    create_post = CreatePost(
        InMemoryPostsRepository(),
        BearerTokenAuthentication(tokens, users),
    )
    post_response = create_post.handle(
        make_request(
            "POST",
            "/posts/create",
            body={"title": "T", "text": "X"},
            headers=AUTH,
        )
    )
    assert post_response.status == 401
    assert json.loads(post_response.body())["reason"] == "Bad token: [good]"


def test_it_returns_401_without_token() -> None:
    action, _ = make_logout(InMemoryAuthTokensRepository())

    response = action.handle(make_request("POST", "/logout"))

    assert response.status == 401


def test_it_returns_401_for_invalid_token() -> None:
    action, _ = make_logout(InMemoryAuthTokensRepository())

    response = action.handle(
        make_request("POST", "/logout", headers={"Authorization": "Bearer bad"})
    )

    assert response.status == 401


def test_it_returns_401_on_repeated_logout() -> None:
    action, _ = make_logout(InMemoryAuthTokensRepository())
    request = make_request("POST", "/logout", headers=AUTH)

    assert action.handle(request).status == 200
    response = action.handle(request)

    assert response.status == 401