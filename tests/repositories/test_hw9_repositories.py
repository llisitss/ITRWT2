import sqlite3
from datetime import UTC, datetime, timedelta

import pytest

from blog.auth_token import AuthToken
from blog.exceptions import AuthTokenRepositoryException, PostNotFoundException
from blog.post import Post
from blog.repositories.auth_tokens.sqlite import SqliteAuthTokensRepository
from blog.repositories.posts.sqlite import SqlitePostsRepository
from blog.uuid import UUID
from init_db import create_schema


def make_connections() -> tuple[sqlite3.Connection, sqlite3.Connection]:
    tokens_connection = sqlite3.connect(":memory:")
    posts_connection = sqlite3.connect(":memory:")
    create_schema(tokens_connection)
    create_schema(posts_connection)
    return tokens_connection, posts_connection


def test_sqlite_auth_token_delete() -> None:
    tokens_connection, _ = make_connections()
    repository = SqliteAuthTokensRepository(tokens_connection)
    token = AuthToken("abc", UUID.random(), datetime.now(UTC) + timedelta(days=1))
    repository.save(token)

    repository.delete("abc")

    with pytest.raises(AuthTokenRepositoryException, match="Cannot find token: abc"):
        repository.get("abc")


def test_sqlite_posts_get_and_delete() -> None:
    _, posts_connection = make_connections()
    repository = SqlitePostsRepository(posts_connection)
    post = Post(UUID.random(), UUID.random(), "Title", "Text")
    repository.save(post)

    assert repository.get(post.uuid) == post
    repository.delete(post.uuid)

    with pytest.raises(PostNotFoundException, match=f"Post not found: {post.uuid}"):
        repository.get(post.uuid)


def test_sqlite_delete_missing_post() -> None:
    _, posts_connection = make_connections()
    repository = SqlitePostsRepository(posts_connection)
    uuid = UUID.random()

    with pytest.raises(PostNotFoundException, match=f"Post not found: {uuid}"):
        repository.delete(uuid)