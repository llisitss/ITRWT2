from datetime import UTC, datetime, timedelta

import pytest

from blog.auth_token import AuthToken
from blog.http.actions.posts.delete_post import DeletePost
from blog.http.auth.bearer_token_authentication import BearerTokenAuthentication
from blog.person.name import Name
from blog.post import Post
from blog.repositories.users.in_memory import InMemoryUsersRepository
from blog.user import User
from blog.uuid import UUID
from tests.fakes import InMemoryAuthTokensRepository, InMemoryPostsRepository
from tests.http.helpers import make_request

AUTHOR_AUTH = {"Authorization": "Bearer author"}
OTHER_AUTH = {"Authorization": "Bearer other"}


def make_action(
    posts: InMemoryPostsRepository,
) -> tuple[DeletePost, Post]:
    users = InMemoryUsersRepository()
    author = User.create_from("author", "secret", Name("Author", "Authorov"))
    other = User.create_from("other", "secret", Name("Other", "Otherov"))
    users.save(author)
    users.save(other)

    tokens = InMemoryAuthTokensRepository()
    tokens.save(AuthToken("author", author.uuid, datetime.now(UTC) + timedelta(days=1)))
    tokens.save(AuthToken("other", other.uuid, datetime.now(UTC) + timedelta(days=1)))
    authentication = BearerTokenAuthentication(tokens, users)

    post = Post(UUID.random(), author.uuid, "Title", "Text")
    posts.save(post)
    return DeletePost(posts, authentication), post


def test_it_deletes_post_for_author() -> None:
    posts = InMemoryPostsRepository()
    action, post = make_action(posts)

    response = action.handle(
        make_request(
            "DELETE",
            "/posts/delete",
            query=f"uuid={post.uuid}",
            headers=AUTHOR_AUTH,
        )
    )

    assert response.status == 200
    assert post.uuid not in posts.posts


def test_it_returns_403_for_another_user() -> None:
    posts = InMemoryPostsRepository()
    action, post = make_action(posts)

    response = action.handle(
        make_request(
            "DELETE",
            "/posts/delete",
            query=f"uuid={post.uuid}",
            headers=OTHER_AUTH,
        )
    )

    assert response.status == 403
    assert post.uuid in posts.posts


@pytest.mark.parametrize("headers", [{}, {"Authorization": "Bearer bad"}])
def test_it_returns_401_without_valid_token(headers: dict[str, str]) -> None:
    posts = InMemoryPostsRepository()
    action, post = make_action(posts)

    response = action.handle(
        make_request(
            "DELETE",
            "/posts/delete",
            query=f"uuid={post.uuid}",
            headers=headers,
        )
    )

    assert response.status == 401


def test_it_returns_404_for_missing_post() -> None:
    action, _ = make_action(InMemoryPostsRepository())

    response = action.handle(
        make_request(
            "DELETE",
            "/posts/delete",
            query=f"uuid={UUID.random()}",
            headers=AUTHOR_AUTH,
        )
    )

    assert response.status == 404


@pytest.mark.parametrize("query", ["", "uuid=not-a-uuid"])
def test_it_returns_400_for_invalid_uuid(query: str) -> None:
    action, _ = make_action(InMemoryPostsRepository())

    response = action.handle(
        make_request("DELETE", "/posts/delete", query=query, headers=AUTHOR_AUTH)
    )

    assert response.status == 400